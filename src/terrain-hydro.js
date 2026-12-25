// Multi-Zoom Terrarium DEM Sampler, Hydrology Surface Solver, and Road-Terrain Integration Helpers.
// Pure ES module core: zero mandatory DOM globals (browser Tile fetcher injected or optional).

import clipping from '../vendor/polygon/clip.mjs';
import { tileToLatLon } from './geo-coords.js';

const { floor, max, min, abs, hypot, sqrt, atan2, cos, sin, PI } = Math;

export const WATERWAY_WIDTHS = {
  river: 26,
  canal: 11,
  stream: 5,
  drain: 3.2,
  ditch: 2.2,
  coastline: 0,
};

/**
 * Decode an RGBA pixel array from a Mapzen Terrarium 256x256 PNG into Float32 elevations (metres).
 */
export function decodeTerrariumRGBA(rgba, out = new Float32Array(256 * 256)) {
  for (let k = 0; k < out.length; k++) {
    const h = rgba[4 * k] * 256 + rgba[4 * k + 1] + rgba[4 * k + 2] / 256 - 32768;
    out[k] = Number.isFinite(h) ? max(0, h) : 0;
  }
  return out;
}

/**
 * Multi-zoom Terrarium DEM pyramid with seamless cross-tile bilinear interpolation,
 * LRU memory cap, finite-difference normals, and fallback z14 -> z12 -> z11.
 */
export class MultiZoomDEM {
  constructor(frame, { maxTiles = 72, zooms = [14, 12, 11] } = {}) {
    this.frame = frame;
    this.maxTiles = maxTiles;
    this.zooms = zooms;
    // Map<string "z/x/y", Float32Array(65536)>
    this.tiles = new Map();
    this.pending = new Map();
    this.failed = new Set();
  }

  _key(z, x, y) {
    return `${z}/${x}/${y}`;
  }

  hasTile(z, x, y) {
    return this.tiles.has(this._key(z, x, y));
  }

  setTile(z, x, y, heights) {
    const k = this._key(z, x, y);
    if (this.tiles.has(k)) this.tiles.delete(k);
    this.tiles.set(k, heights);
    while (this.tiles.size > this.maxTiles) {
      const oldest = this.tiles.keys().next().value;
      this.tiles.delete(oldest);
    }
  }

  _touch(k, data) {
    this.tiles.delete(k);
    this.tiles.set(k, data);
    return data;
  }

  _sampleTilePixel(z, gx, gy) {
    const tx = gx >> 8;
    const ty = gy >> 8;
    const k = this._key(z, tx, ty);
    const data = this.tiles.get(k);
    if (!data) return null;
    const px = gx & 255;
    const py = gy & 255;
    return data[py * 256 + px];
  }

  _bilinearAtZoom(x, zPos, z) {
    const [fx, fy] = this.frame.localToTileFloat(x, zPos, z);
    const u = fx * 256 - 0.5;
    const v = fy * 256 - 0.5;
    const i = floor(u);
    const j = floor(v);
    const s = u - i;
    const t = v - j;
    const h00 = this._sampleTilePixel(z, i, j);
    if (h00 === null) return null;
    const h10 = this._sampleTilePixel(z, i + 1, j) ?? h00;
    const h01 = this._sampleTilePixel(z, i, j + 1) ?? h00;
    const h11 = this._sampleTilePixel(z, i + 1, j + 1) ?? h00;
    return (h00 * (1 - s) + h10 * s) * (1 - t) + (h01 * (1 - s) + h11 * s) * t;
  }

  /** Sample elevation (metres ASL) using finest available zoom (z14 -> z12 -> z11). */
  sample(x, zPos) {
    for (const z of this.zooms) {
      const h = this._bilinearAtZoom(x, zPos, z);
      if (h !== null) return h;
    }
    return 0;
  }

  /** Which DEM zoom level served (x, zPos) (0 if none loaded). */
  sourceZoomAt(x, zPos) {
    for (const z of this.zooms) {
      if (this._bilinearAtZoom(x, zPos, z) !== null) return z;
    }
    return 0;
  }

  /** Finite-difference surface unit normal [nx, ny, nz] in world coordinates. */
  normal(x, zPos, eps = 2.0) {
    const hL = this.sample(x - eps, zPos);
    const hR = this.sample(x + eps, zPos);
    const hD = this.sample(x, zPos - eps);
    const hU = this.sample(x, zPos + eps);
    const dx = (hL - hR) / (2 * eps);
    const dz = (hD - hU) / (2 * eps);
    const len = hypot(dx, 1, dz) || 1;
    return [dx / len, 1 / len, dz / len];
  }

  /** Slope magnitude (rise / run) at (x, zPos). */
  slope(x, zPos, eps = 2.0) {
    const [, ny] = this.normal(x, zPos, eps);
    return sqrt(max(0, 1 - ny * ny)) / max(0.01, ny);
  }

  /** Async tile loader using browser fetch + createImageBitmap + Canvas. */
  async ensureTile(z, tx, ty, fetchFn = null) {
    const k = this._key(z, tx, ty);
    if (this.tiles.has(k) || this.failed.has(k)) return;
    if (this.pending.has(k)) return this.pending.get(k);
    const url = `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${tx}/${ty}.png`;
    const p = (async () => {
      try {
        const res = fetchFn
          ? await fetchFn(url)
          : await fetch(url, { signal: AbortSignal.timeout(18000) });
        if (!res.ok) throw new Error(`DEM ${res.status}`);
        const blob = await res.blob();
        const img = await createImageBitmap(blob);
        const c = document.createElement('canvas');
        c.width = c.height = 256;
        const ctx = c.getContext('2d', { willReadFrequently: true });
        ctx.drawImage(img, 0, 0);
        img.close();
        const rgba = ctx.getImageData(0, 0, 256, 256).data;
        this.setTile(z, tx, ty, decodeTerrariumRGBA(rgba));
      } catch {
        this.failed.add(k);
      } finally {
        this.pending.delete(k);
      }
    })();
    this.pending.set(k, p);
    return p;
  }

  /** Load z14 tiles within nearR, z12 within midR, z11 within farR around (x, zPos). */
  ensureAround(x, zPos, { nearR = 1100, midR = 2600, farR = 5200, fetchFn = null } = {}) {
    const jobs = [];
    const schedule = (z, r) => {
      if (!this.zooms.includes(z)) return;
      const [x0, y0] = this.frame.localToTile(x - r, zPos - r, z);
      const [x1, y1] = this.frame.localToTile(x + r, zPos + r, z);
      for (let tx = x0; tx <= x1; tx++) {
        for (let ty = y0; ty <= y1; ty++) {
          jobs.push(this.ensureTile(z, tx, ty, fetchFn));
        }
      }
    };
    schedule(14, nearR);
    schedule(12, midR);
    schedule(11, farR);
    return Promise.all(jobs);
  }
}

/**
 * Buffer an open polyline into a simple closed polygon ring [ [x,z], ... ] of half-width hw.
 */
export function bufferPolylineToRing(pts, hw) {
  if (!pts || pts.length < 2 || hw <= 0) return null;
  const left = [];
  const right = [];
  for (let i = 0; i < pts.length; i++) {
    const prev = pts[max(0, i - 1)];
    const next = pts[min(pts.length - 1, i + 1)];
    const dx = next.x - prev.x;
    const dz = next.y - prev.y;
    const len = hypot(dx, dz) || 1;
    const nx = -dz / len;
    const nz = dx / len;
    left.push([pts[i].x + nx * hw, pts[i].y + nz * hw]);
    right.push([pts[i].x - nx * hw, pts[i].y - nz * hw]);
  }
  const ring = [...left, ...right.reverse()];
  ring.push(ring[0].slice());
  return ring;
}

/**
 * Compute consistent flat water surface elevation for a water polygon or canal.
 * Coastal backwaters/harbors stay flat instead of tilting over coarse DEM noise!
 */
export function computeWaterLevel(waterObj, ground) {
  const samples = [];
  const ring = waterObj.loops?.[0];
  if (!ring || ring.length < 3) return 0.15;
  const step = max(1, floor(ring.length / 24));
  for (let i = 0; i < ring.length; i += step) {
    const p = ring[i];
    const h = ground(p.x, p.y);
    if (Number.isFinite(h)) samples.push(h);
  }
  if (!samples.length) return 0.15;
  samples.sort((a, b) => a - b);
  // Use lower quartile (25th percentile) so shoreline embankments don't lift water above sea level
  const q25 = samples[floor(samples.length * 0.25)];
  const median = samples[floor(samples.length * 0.5)];
  // In coastal Kerala (below ~15m), keep backwaters smoothly seated slightly below shoreline grade
  if (median <= 18) {
    return max(0.08, q25 - 0.18);
  }
  return max(0.1, q25 - 0.12);
}

function pointInRing2D(px, pz, ring) {
  let inside = false
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i], b = ring[j]
    const ax = a.x, ay = a.y, bx = b.x, by = b.y
    if ((ay > pz) !== (by > pz) && px < ((bx - ax) * (pz - ay)) / (by - ay) + ax) inside = !inside
  }
  return inside
}

export function pointInWaterLoops(px, pz, loops) {
  if (!loops || !loops[0] || !pointInRing2D(px, pz, loops[0])) return false
  for (let h = 1; h < loops.length; h++) {
    if (pointInRing2D(px, pz, loops[h])) return false
  }
  return true
}

/**
 * Fast point-sample check: returns true if a building centroid or any outer vertex
 * falls inside a water polygon (avoids running expensive polygon clipping against
 * huge 7,800-vertex Vembanad Lake / harbor polygons for dry land buildings!).
 */
function buildingTouchesWaterFast(b, w) {
  const outer = b.loops?.[0]
  if (!outer || !outer.length) return false
  if (pointInWaterLoops((b.x0 + b.x1) * 0.5, (b.z0 + b.z1) * 0.5, w.loops)) return true
  for (let i = 0; i < outer.length - 1; i++) {
    if (pointInWaterLoops(outer[i].x, outer[i].y, w.loops)) return true
  }
  return false
}

/**
 * Clip building footprints against mapped water polygons so no building is submerged in water.
 */
export function clipBuildingsAgainstWater(buildings, waterBodies) {
  if (!waterBodies || !waterBodies.length || !buildings.length) return buildings;
  const out = [];
  for (const b of buildings) {
    const hits = [];
    for (const w of waterBodies) {
      if (w.kind === 'coastline') continue;
      if (w.x0 > b.x1 || w.x1 < b.x0 || w.z0 > b.z1 || w.z1 < b.z0) continue;
      if (!w.loops || !w.loops[0] || w.loops[0].length < 4) continue;
      if (!buildingTouchesWaterFast(b, w)) continue;
      hits.push(w);
    }
    if (!hits.length) {
      out.push(b);
      continue;
    }
    // Check ratio of vertices/interior points inside water (fast & immune to 7800-vertex clipper hangs)
    const outer = b.loops[0];
    const samples = [[(b.x0 + b.x1) * 0.5, (b.z0 + b.z1) * 0.5]];
    for (let i = 0; i < outer.length - 1; i++) {
      samples.push([outer[i].x, outer[i].y]);
      const nxt = outer[i + 1];
      samples.push([(outer[i].x + nxt.x) * 0.5, (outer[i].y + nxt.y) * 0.5]);
    }
    let inCount = 0;
    for (const [sx, sz] of samples) {
      if (hits.some(w => pointInWaterLoops(sx, sz, w.loops))) inCount++;
    }
    const frac = inCount / samples.length;
    if (frac > 0.65) {
      // Building lies predominantly inside mapped water — drop it
      continue;
    }
    // Only run exact polygon difference for manageable polygons (< 200 vertices)
    const smallHits = hits.filter(w => w.loops[0].length <= 200).map(w => w.loops.map(l => l.map(p => [p.x, p.y])));
    if (!smallHits.length) {
      out.push(b);
      continue;
    }
    try {
      const bGeo = b.loops.map(loop => loop.map(p => [p.x, p.y]));
      const diff = clipping.difference(bGeo, ...smallHits);
      if (diff && diff.length) {
        for (const poly of diff) {
          if (!poly[0] || poly[0].length < 4) continue;
          const ringPts = poly[0];
          let a = 0;
          for (let i = 0; i < ringPts.length - 1; i++) {
            a += ringPts[i][0] * ringPts[i + 1][1] - ringPts[i + 1][0] * ringPts[i][1];
          }
          if (abs(a * 0.5) >= 6) {
            const loops = poly.map(r => r.map(([x, y]) => ({
              x, y,
              clone() { return { ...this }; },
              equals(q) { return q && abs(x - q.x) < 1e-9 && abs(y - q.y) < 1e-9; },
              distanceTo(q) { return hypot(x - q.x, y - q.y); },
            })));
            let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
            for (const p of loops[0]) {
              if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
              if (p.y < z0) z0 = p.y; if (p.y > z1) z1 = p.y;
            }
            out.push({ ...b, loops, x0, z0, x1, z1, area: abs(a * 0.5), trimmedByWater: true });
          }
        }
      }
    } catch {
      out.push(b);
    }
  }
  return out;
}

/**
 * Compute smooth bridge deck elevation profile with parabolic lift over water crossings.
 */
export function bridgeProfileBoost(tNorm, totalLength, maxLift = 1.35) {
  if (totalLength < 10) return 0.35;
  const s = sin(max(0, min(1, tNorm)) * PI);
  return maxLift * (s ** 0.72);
}

/**
 * Biome-aware terrain vertex colour combining Kerala elevation zones, slope rockiness,
 * and coastal proximity.
 */
export function terrainBiomeColor(x, z, elev, slopeMag, nearUrban = false) {
  // High Western Ghats tea/montane forest (> 650m)
  if (elev > 650) {
    const steep = min(1, max(0, (slopeMag - 0.32) * 2.1));
    const r = 0.42 + steep * 0.28;
    const g = 0.56 - steep * 0.08;
    const b = 0.34 + steep * 0.14;
    return [r, g, b];
  }
  // Midlands laterite-green hills (80m - 650m)
  if (elev > 80) {
    const steep = min(1, max(0, (slopeMag - 0.28) * 2.0));
    const noise = 0.08 * sin(x * 0.05 + sin(z * 0.07)) + 0.05 * cos(z * 0.09);
    return [0.58 + steep * 0.22 + noise, 0.66 - steep * 0.14 + noise, 0.44 + noise * 0.5];
  }
  // Coastal lowlands (Kochi, Alappuzha, Varkala plains)
  const patch = 0.79 + 0.11 * sin(x * 0.056 + sin(z * 0.09)) + 0.07 * sin(z * 0.027) + 0.05 * cos(x * 0.13 + z * 0.29);
  if (nearUrban) {
    // Slightly muted sandy-loam/grass mix under dense urban neighborhoods
    return [patch * 0.90, patch * 0.89, patch * 0.80];
  }
  return [patch * 0.85, patch * 0.93, patch * 0.78];
}
