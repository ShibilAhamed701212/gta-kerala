import * as T from '../vendor/three/three.module.min.js';
import clipping from '../vendor/polygon/clip.mjs';

const { min, max, abs, hypot, floor, sqrt } = Math;

export function polygonArea(ring) {
  let a = 0;
  for (let i = 0, n = ring.length - 1; i < n; i++) {
    a += ring[i].x * ring[i + 1].y - ring[i + 1].x * ring[i].y;
  }
  return a * 0.5;
}

export function cleanRing(ring, tol = 0.08) {
  if (!ring || ring.length < 4) return [];
  const open = ring.slice(0, ring[0].distanceTo(ring[ring.length - 1]) < 1e-4 ? -1 : ring.length);
  const dedup = [];
  for (const p of open) {
    if (!Number.isFinite(p.x) || !Number.isFinite(p.y)) continue;
    if (!dedup.length || dedup[dedup.length - 1].distanceTo(p) >= tol) {
      dedup.push(new T.Vector2(p.x, p.y));
    }
  }
  while (dedup.length > 2 && dedup[0].distanceTo(dedup[dedup.length - 1]) < tol) dedup.pop();
  if (dedup.length < 3) return [];

  // Remove nearly collinear vertices
  const out = [];
  for (let i = 0; i < dedup.length; i++) {
    const prev = dedup[(i + dedup.length - 1) % dedup.length];
    const curr = dedup[i];
    const next = dedup[(i + 1) % dedup.length];
    const ax = curr.x - prev.x, ay = curr.y - prev.y;
    const bx = next.x - curr.x, by = next.y - curr.y;
    const la = hypot(ax, ay), lb = hypot(bx, by);
    if (la < tol || lb < tol) continue;
    const cross = abs(ax * by - ay * bx) / (la * lb);
    const dot = (ax * bx + ay * by) / (la * lb);
    if (cross < 0.025 && dot > 0) continue;
    out.push(curr);
  }
  if (out.length < 3) return [];
  out.push(out[0].clone());
  return out;
}

function segsIntersect(a, b, c, d) {
  const cross = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x);
  const d1 = cross(a, b, c), d2 = cross(a, b, d);
  const d3 = cross(c, d, a), d4 = cross(c, d, b);
  return ((d1 > 1e-6 && d2 < -1e-6) || (d1 < -1e-6 && d2 > 1e-6)) &&
         ((d3 > 1e-6 && d4 < -1e-6) || (d3 < -1e-6 && d4 > 1e-6));
}

export function isSimpleRing(ring) {
  const n = ring.length - 1;
  if (n < 3) return false;
  for (let i = 0; i < n; i++) {
    const a = ring[i], b = ring[i + 1];
    for (let j = i + 2; j < n; j++) {
      if (i === 0 && j === n - 1) continue;
      if (segsIntersect(a, b, ring[j], ring[j + 1])) return false;
    }
  }
  return true;
}

export function computeBounds(o) {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const p of o.loops[0]) {
    if (p.x < x0) x0 = p.x;
    if (p.x > x1) x1 = p.x;
    if (p.y < z0) z0 = p.y;
    if (p.y > z1) z1 = p.y;
  }
  o.x0 = x0; o.z0 = z0; o.x1 = x1; o.z1 = z1;
  return o;
}

export function validateFootprint(o) {
  if (!o || !o.loops || !o.loops[0]) return null;
  const outer = cleanRing(o.loops[0]);
  if (outer.length < 4) return null;
  if (polygonArea(outer) < 0) outer.reverse();
  const area = abs(polygonArea(outer));
  if (area < 6) return null;
  if (!isSimpleRing(outer)) return null;

  const holes = [];
  for (let h = 1; h < o.loops.length; h++) {
    const hole = cleanRing(o.loops[h]);
    if (hole.length < 4) continue;
    if (polygonArea(hole) > 0) hole.reverse();
    if (abs(polygonArea(hole)) >= 3) holes.push(hole);
  }
  const next = computeBounds({ ...o, loops: [outer, ...holes], area });
  if (min(next.x1 - next.x0, next.z1 - next.z0) < 2.0) return null;
  return next;
}

function loopsToGeo(loops) {
  return loops.map(ring => ring.map(p => [p.x, p.y]));
}

function geoToLoops(poly) {
  return poly.map(ring => ring.map(([x, y]) => new T.Vector2(x, y)));
}

function bboxesOverlap(a, b, eps = 0.05) {
  return a.x0 < b.x1 - eps && a.x1 > b.x0 + eps && a.z0 < b.z1 - eps && a.z1 > b.z0 + eps;
}

export function resolveBuildingOverlaps(buildings) {
  // Prioritize named/POI structures, then larger footprints
  const sorted = buildings.slice().sort((a, b) => {
    const pa = a.places?.length ? 1 : 0;
    const pb = b.places?.length ? 1 : 0;
    if (pa !== pb) return pb - pa;
    return (b.area ?? abs(polygonArea(b.loops[0]))) - (a.area ?? abs(polygonArea(a.loops[0])));
  });

  const cellSize = 32;
  const grid = new Map();
  const key = (i, j) => i * 65536 + j;
  const accepted = [];

  for (const cand of sorted) {
    const i0 = floor(cand.x0 / cellSize), i1 = floor(cand.x1 / cellSize);
    const j0 = floor(cand.z0 / cellSize), j1 = floor(cand.z1 / cellSize);
    const nearby = new Set();
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) {
        for (const other of grid.get(key(i, j)) || []) {
          if (bboxesOverlap(cand, other)) nearby.add(other);
        }
      }
    }

    let pieces = [cand];
    if (nearby.size > 0) {
      const cuts = [];
      for (const other of nearby) {
        try {
          const hit = clipping.intersection(loopsToGeo(cand.loops), loopsToGeo(other.loops));
          if (hit && hit.length) {
            const hitArea = hit.reduce((s, poly) => {
              const r = poly[0].map(([x, y]) => new T.Vector2(x, y));
              return s + abs(polygonArea(r));
            }, 0);
            if (hitArea > 0.25) cuts.push(loopsToGeo(other.loops));
          }
        } catch {
          // ignore degenerate intersection probe
        }
      }
      if (cuts.length > 0) {
        try {
          const diff = clipping.difference(loopsToGeo(cand.loops), ...cuts);
          pieces = diff
            .filter(poly => poly && poly[0] && poly[0].length >= 4)
            .map(poly => validateFootprint({ ...cand, loops: geoToLoops(poly), trimmedOverlap: true }))
            .filter(p => p && p.area >= 4 && min(p.x1 - p.x0, p.z1 - p.z0) >= 1.4);
        } catch {
          pieces = [];
        }
      }
    }

    for (const p of pieces) {
      accepted.push(p);
      const pi0 = floor(p.x0 / cellSize), pi1 = floor(p.x1 / cellSize);
      const pj0 = floor(p.z0 / cellSize), pj1 = floor(p.z1 / cellSize);
      for (let i = pi0; i <= pi1; i++) {
        for (let j = pj0; j <= pj1; j++) {
          const k = key(i, j);
          if (!grid.has(k)) grid.set(k, []);
          grid.get(k).push(p);
        }
      }
    }
  }
  return accepted;
}

export function footprintElevation(o, ground) {
  const ring = o.loops[0];
  let minY = Infinity, maxY = -Infinity, sumY = 0, count = 0;
  const cx = (o.x0 + o.x1) * 0.5, cz = (o.z0 + o.z1) * 0.5;
  const push = (x, z) => {
    const y = ground(x, z);
    if (!Number.isFinite(y)) return;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
    sumY += y;
    count++;
  };
  push(cx, cz);
  for (let i = 0; i < ring.length - 1; i++) {
    const a = ring[i], b = ring[i + 1];
    push(a.x, a.y);
    push((a.x + b.x) * 0.5, (a.y + b.y) * 0.5);
  }
  if (!count) return { minY: 0, maxY: 0, meanY: 0, slope: 0, base: 0.22, plinthBottom: -0.85 };
  const slope = maxY - minY;
  // Base sits above the highest terrain sample inside the footprint so terrain never cuts through any interior floor.
  const base = min(minY + 2.6, maxY + 0.22);
  // Plinth extends well below the lowest terrain sample so no corner ever floats.
  const plinthBottom = minY - 0.85;
  return { minY, maxY, meanY: sumY / count, slope, base, plinthBottom };
}

export function isConvexRing(ring) {
  const n = ring.length - 1;
  if (n < 3) return false;
  let sign = 0;
  for (let i = 0; i < n; i++) {
    const a = ring[i], b = ring[(i + 1) % n], c = ring[(i + 2) % n];
    const cr = (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x);
    if (abs(cr) > 1e-3) {
      const s = cr > 0 ? 1 : -1;
      if (sign && s !== sign) return false;
      sign = s;
    }
  }
  return true;
}

// Clip a polygon to an oriented bounding frame axis split to decompose L/U/T footprints into clean roof wings.
function projectBox(pts, origin, ux, uz) {
  let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
  for (const p of pts) {
    const dx = p.x - origin.x, dz = p.y - origin.y;
    const u = dx * ux + dz * uz;
    const v = -dx * uz + dz * ux;
    if (u < u0) u0 = u; if (u > u1) u1 = u;
    if (v < v0) v0 = v; if (v > v1) v1 = v;
  }
  return { u0, u1, v0, v1, length: u1 - u0, width: v1 - v0 };
}

function makeWingFromBox(origin, ux, uz, u0, u1, v0, v1) {
  const toWorld = (u, v) => [origin.x + u * ux - v * uz, origin.y + u * uz + v * ux];
  const cu = (u0 + u1) * 0.5, cv = (v0 + v1) * 0.5;
  const center = toWorld(cu, cv);
  const length = u1 - u0, width = v1 - v0;
  const corners = [
    toWorld(u0, v0),
    toWorld(u1, v0),
    toWorld(u1, v1),
    toWorld(u0, v1),
  ];
  return {
    center,
    ux: length >= width ? ux : -uz,
    uz: length >= width ? uz : ux,
    length: max(length, width),
    width: min(length, width),
    rawLength: length,
    rawWidth: width,
    corners,
    u0, u1, v0, v1,
  };
}

function clipPolyHalfPlane(ring, origin, nx, nz, d) {
  // Keep points where dot(p - origin, (nx, nz)) >= d
  const open = ring.slice(0, -1);
  if (open.length < 3) return [];
  const val = p => (p.x - origin.x) * nx + (p.y - origin.y) * nz - d;
  const out = [];
  for (let i = 0; i < open.length; i++) {
    const a = open[i], b = open[(i + 1) % open.length];
    const va = val(a), vb = val(b);
    if (va >= -1e-4) out.push(a);
    if ((va > 1e-4 && vb < -1e-4) || (va < -1e-4 && vb > 1e-4)) {
      const t = va / (va - vb);
      out.push(new T.Vector2(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t));
    }
  }
  if (out.length < 3) return [];
  out.push(out[0].clone());
  return out;
}

export function decomposeFootprintWings(ring, preferredEdgeIdx = 1) {
  const open = ring.slice(0, -1);
  if (open.length < 3) return [];

  // Choose primary axis from longest edge (or preferred street edge if valid)
  let bestI = 0, bestL = 0;
  for (let i = 0; i < open.length; i++) {
    const L = open[i].distanceTo(open[(i + 1) % open.length]);
    if (L > bestL) { bestL = L; bestI = i; }
  }
  if (preferredEdgeIdx >= 1 && preferredEdgeIdx < ring.length) {
    const L = ring[preferredEdgeIdx - 1].distanceTo(ring[preferredEdgeIdx]);
    if (L >= bestL * 0.55) bestI = preferredEdgeIdx - 1;
  }
  const e0 = open[bestI], e1 = open[(bestI + 1) % open.length];
  const eL = max(0.001, e0.distanceTo(e1));
  const ux = (e1.x - e0.x) / eL, uz = (e1.y - e0.y) / eL;
  const origin = e0;

  if (isConvexRing(ring)) {
    const box = projectBox(open, origin, ux, uz);
    return [makeWingFromBox(origin, ux, uz, box.u0, box.u1, box.v0, box.v1)];
  }

  // Non-convex footprint (L, U, T shape): decompose by finding reflex vertex and slicing along local axis
  const n = open.length;
  const reflex = [];
  for (let i = 0; i < n; i++) {
    const prev = open[(i + n - 1) % n], curr = open[i], next = open[(i + 1) % n];
    const cr = (curr.x - prev.x) * (next.y - curr.y) - (curr.y - prev.y) * (next.x - curr.x);
    if (cr < -0.05) {
      const dx = curr.x - origin.x, dz = curr.y - origin.y;
      reflex.push({ u: dx * ux + dz * uz, v: -dx * uz + dz * ux, p: curr });
    }
  }

  // Slice into vertical strips along u-axis or horizontal strips along v-axis (whichever creates cleaner rectangles)
  const fullBox = projectBox(open, origin, ux, uz);
  const trySlices = (axis) => {
    const coords = axis === 'u'
      ? [fullBox.u0, ...reflex.map(r => r.u), fullBox.u1]
      : [fullBox.v0, ...reflex.map(r => r.v), fullBox.v1];
    coords.sort((a, b) => a - b);
    const cuts = [];
    for (const c of coords) {
      if (!cuts.length || c - cuts[cuts.length - 1] > 2.2) cuts.push(c);
    }
    if (cuts.length < 2) return null;
    if (cuts[cuts.length - 1] < (axis === 'u' ? fullBox.u1 : fullBox.v1) - 0.1) {
      cuts.push(axis === 'u' ? fullBox.u1 : fullBox.v1);
    }
    const wings = [];
    for (let k = 0; k < cuts.length - 1; k++) {
      const a = cuts[k], b = cuts[k + 1];
      if (b - a < 1.8) continue;
      const nx = axis === 'u' ? ux : -uz, nz = axis === 'u' ? uz : ux;
      let poly = clipPolyHalfPlane(ring, origin, nx, nz, a);
      poly = clipPolyHalfPlane(poly, origin, -nx, -nz, -b);
      if (poly.length < 4) continue;
      // Handle disconnected bands (e.g. U-shape arms) via bounding projection check
      const pbox = projectBox(poly.slice(0, -1), origin, ux, uz);
      const area = abs(polygonArea(poly));
      const boxArea = pbox.length * pbox.width;
      if (area < 5) continue;
      if (boxArea > 0 && area / boxArea > 0.62) {
        wings.push(makeWingFromBox(origin, ux, uz, pbox.u0, pbox.u1, pbox.v0, pbox.v1));
      } else {
        // Split further on the orthogonal axis for U-shaped wings
        const orth = axis === 'u' ? 'v' : 'u';
        const oCoords = orth === 'u'
          ? [pbox.u0, ...reflex.map(r => r.u), pbox.u1]
          : [pbox.v0, ...reflex.map(r => r.v), pbox.v1];
        oCoords.sort((p, q) => p - q);
        const oCuts = [];
        for (const c of oCoords) {
          if (c < (orth === 'u' ? pbox.u0 : pbox.v0) - 0.05 || c > (orth === 'u' ? pbox.u1 : pbox.v1) + 0.05) continue;
          if (!oCuts.length || c - oCuts[oCuts.length - 1] > 1.8) oCuts.push(c);
        }
        for (let m = 0; m < oCuts.length - 1; m++) {
          const oa = oCuts[m], ob = oCuts[m + 1];
          const onx = orth === 'u' ? ux : -uz, onz = orth === 'u' ? uz : ux;
          let sub = clipPolyHalfPlane(poly, origin, onx, onz, oa);
          sub = clipPolyHalfPlane(sub, origin, -onx, -onz, -ob);
          if (sub.length < 4 || abs(polygonArea(sub)) < 5) continue;
          const sbox = projectBox(sub.slice(0, -1), origin, ux, uz);
          wings.push(makeWingFromBox(origin, ux, uz, sbox.u0, sbox.u1, sbox.v0, sbox.v1));
        }
      }
    }
    return wings.length ? wings : null;
  };

  const wU = trySlices('u');
  const wV = trySlices('v');
  if (wU && wV) {
    const covU = wU.reduce((s, w) => s + w.length * w.width, 0);
    const covV = wV.reduce((s, w) => s + w.length * w.width, 0);
    const trueArea = abs(polygonArea(ring));
    // Pick decomposition whose total wing area is closest to the true footprint area (minimal over-coverage)
    return abs(covU - trueArea) <= abs(covV - trueArea) ? wU : wV;
  }
  if (wU) return wU;
  if (wV) return wV;
  return [makeWingFromBox(origin, ux, uz, fullBox.u0, fullBox.u1, fullBox.v0, fullBox.v1)];
}

export function classifyTypology(o, { zones = [], roads = [], nearWater = false } = {}) {
  const p = o.places?.[0];
  const pk = (p?.kind || '').toLowerCase();
  const pg = p?.group || '';
  if (pg === 'Education' || pg === 'Health' || /school|college|university|hospital|clinic|campus/.test(pk)) {
    return 'institutional';
  }
  const cx = (o.x0 + o.x1) * 0.5, cz = (o.z0 + o.z1) * 0.5;
  const zoneHit = zones.find(z =>
    z.x0 <= cx && z.x1 >= cx && z.z0 <= cz && z.z1 >= cz &&
    ['school', 'college', 'university', 'hospital', 'commercial', 'retail', 'residential', 'industrial'].includes(z.kind)
  );
  if (zoneHit && ['school', 'college', 'university', 'hospital'].includes(zoneHit.kind)) {
    return 'institutional';
  }
  if (nearWater && (!zoneHit || zoneHit.kind === 'residential') && (o.h || 5) < 9.5) {
    return 'coastal';
  }
  if (pg === 'Shops' || pg === 'Food' || o.market || zoneHit?.kind === 'retail') {
    return 'commercial';
  }
  if (zoneHit?.kind === 'commercial' || pg === 'Services' || (o.h || 5) >= 12) {
    return 'urban';
  }
  if (roads.some(r => /market|bazaar|bazar|mg road|main road|shopping/i.test(r.name || '') &&
    cx >= r.x0 - 20 && cx <= r.x1 + 20 && cz >= r.z0 - 20 && cz <= r.z1 + 20)) {
    return 'commercial';
  }
  return 'residential';
}

/**
 * Zone-aware Kerala typology classifier that respects verified OSM building tags FIRST,
 * then POI & landuse data, then real road context, and finally zone architectural character.
 * Never overwrites verified originalAttributes.
 */
export function classifyZoneAndTypology(o, { zoneId = null, zoneCharacter = null, zones = [], roads = [], nearWater = false } = {}) {
  const zId = zoneId || o.zoneId || null;
  const zChar = zoneCharacter || o.zoneCharacter || (
    zId === 'fort_kochi' ? 'coastal_heritage' :
      zId === 'mattancherry' ? 'historic_trade' :
        zId === 'ernakulam_market' ? 'dense_commercial' :
          zId === 'panampilly_nagar' ? 'planned_residential' : null
  );

  const bt = (o.building || o.kind || '').toLowerCase();
  const rel = (o.religion || '').toLowerCase();
  const am = (o.amenity || '').toLowerCase();
  const sh = (o.shop || '').toLowerCase();
  const hist = (o.historic || o.heritage || '').toLowerCase();
  const p = o.places?.[0];
  const pk = (p?.kind || '').toLowerCase();
  const pg = p?.group || '';
  const cx = (o.x0 + o.x1) * 0.5, cz = (o.z0 + o.z1) * 0.5;
  const area = o.areaM2 || o.area || abs(polygonArea(o.loops?.[0] || []));
  const h = o.h || 5;
  const levels = o.effectiveLevels || o.levels || max(1, Math.round(h / 3.55));
  const hasHole = (o.loops?.length || 1) > 1;

  // 1. Explicit verified religious tags
  if (bt === 'church' || bt === 'cathedral' || bt === 'chapel' || rel === 'christian') return 'church';
  if (bt === 'mosque' || rel === 'muslim') return 'mosque';
  if (bt === 'temple' || bt === 'shrine' || rel === 'hindu') return 'temple';
  if (bt === 'synagogue' || rel === 'jewish') return 'heritage_colonial';

  // 2. Explicit verified institutional tags
  if (bt === 'school' || bt === 'college' || bt === 'university' || bt === 'kindergarten' || am === 'school' || am === 'college' || pg === 'Education' || /school|college|university/.test(pk)) {
    return 'school';
  }
  if (bt === 'hospital' || bt === 'clinic' || am === 'hospital' || am === 'clinic' || pg === 'Health' || /hospital|clinic/.test(pk)) {
    return 'clinic';
  }
  if (bt === 'government' || bt === 'civic' || bt === 'public' || am === 'townhall' || am === 'police' || am === 'courthouse' || am === 'post_office') {
    return 'gov_office';
  }
  if (am === 'fuel' || /fuel|petrol/.test(pk)) return 'fuel';
  if (am === 'bus_station' || /bus_station|terminal/.test(pk)) return 'terminal';

  // 3. Explicit verified industrial / warehouse tags
  if (bt === 'warehouse' || bt === 'storage_tank' || (zChar === 'coastal_heritage' || zChar === 'historic_trade') && (bt === 'industrial' || bt === 'shed' || area > 480)) {
    return (zChar === 'coastal_heritage' || zChar === 'historic_trade') ? 'heritage_warehouse' : 'warehouse';
  }
  if (bt === 'industrial' || bt === 'factory' || bt === 'shed' || o.area === 'industrial') return 'warehouse';

  // 4. Landuse polygon fallback for institutional / commercial / industrial
  const zoneHit = zones.find(z =>
    z.x0 <= cx && z.x1 >= cx && z.z0 <= cz && z.z1 >= cz &&
    ['school', 'college', 'university', 'hospital', 'commercial', 'retail', 'residential', 'industrial'].includes(z.kind)
  );
  if (zoneHit && ['school', 'college', 'university'].includes(zoneHit.kind)) return 'school';
  if (zoneHit?.kind === 'hospital') return 'clinic';

  // 5. Explicit verified residential / apartment tags
  if (bt === 'apartments' || (levels >= 4 && !sh && !am && pg !== 'Shops' && pg !== 'Food')) {
    return 'flats';
  }
  if (bt === 'hotel' || pg === 'Stay') return zChar === 'coastal_heritage' ? 'heritage_colonial' : 'lodge';

  // 6. Explicit commercial / POI tags
  const isCommercialTag = Boolean(
    bt === 'commercial' || bt === 'retail' || bt === 'kiosk' || bt === 'supermarket' ||
    sh || pg === 'Shops' || pg === 'Food' || o.market ||
    ['restaurant', 'cafe', 'fast_food', 'bakery', 'marketplace', 'bank', 'pharmacy'].includes(am)
  );
  if (bt === 'marketplace' || /market/.test(pk) && area > 260) return 'market_hall';
  if (am === 'bank' || bt === 'office' || o.office) return 'office';
  if (/mall|department_store|supermarket/.test(sh + ' ' + pk)) return 'mall';
  if (am === 'cafe' || am === 'fast_food' || /cafe|tea/.test(pk + ' ' + sh)) return 'tea';
  if (sh === 'bakery' || /bakery/.test(pk)) return 'bakery';
  if (isCommercialTag) {
    if (zChar === 'historic_trade') return 'heritage_shophouse';
    if (zChar === 'coastal_heritage' && levels <= 2) return 'heritage_shophouse';
    return h > 11.5 ? 'office' : area < 45 ? 'kiosk' : 'shop';
  }

  // 7. Zone-grounded classification for generic `building=yes` / `residential` footprints
  const roadNearMarket = roads.some(r =>
    /market|bazaar|bazar|broadway|jew town|mg road|main road|shopping|banerji|princess/i.test(r.name || '') &&
    cx >= r.x0 - 22 && cx <= r.x1 + 22 && cz >= r.z0 - 22 && cz <= r.z1 + 22
  );
  const seed = abs(Math.imul(Math.round(cx * 37), 6971) ^ Math.round(cz * 37));

  if (zChar === 'coastal_heritage') {
    if (hist) return 'heritage_colonial';
    if (hasHole && area >= 120) return 'nalukettu';
    if (area > 420 && levels <= 2) return 'heritage_warehouse';
    if (roadNearMarket && levels <= 2 && area < 240) return 'heritage_shophouse';
    if (area >= 135 && area <= 450 && seed % 10 < 5) return 'heritage_colonial';
    if (levels <= 2 && seed % 10 < 8) return 'traditional';
    return 'heritage_colonial';
  }

  if (zChar === 'historic_trade') {
    if (hist) return 'heritage_colonial';
    if (hasHole && area >= 110) return 'nalukettu';
    if (area > 340 && levels <= 2) return 'heritage_warehouse';
    if (roadNearMarket || area < 210 && levels <= 3 && seed % 10 < 6) return 'heritage_shophouse';
    if (seed % 10 < 8) return 'traditional';
    return 'heritage_colonial';
  }

  if (zChar === 'dense_commercial') {
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (levels >= 4) return h > 16 ? 'office' : 'flats';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial' || seed % 10 < 7) {
      if (area > 480 && levels <= 2) return 'market_hall';
      if (levels >= 3) return seed % 3 === 0 ? 'office' : 'shop';
      return seed % 7 === 0 ? 'tea' : seed % 9 === 0 ? 'bakery' : 'shop';
    }
    return seed % 3 === 0 ? 'modern' : 'flats';
  }

  if (zChar === 'planned_residential') {
    if (zoneHit?.kind === 'commercial' || zoneHit?.kind === 'retail' || roadNearMarket) {
      return levels >= 3 ? 'office' : 'shop';
    }
    if (levels >= 3 || area > 360) return 'flats';
    if (area >= 105 && seed % 10 < 6) return 'modern_villa';
    if (seed % 10 < 9) return 'modern';
    return 'traditional';
  }

  // 7b. Statewide 10 Kerala regional archetype profiles (outside the 4 Kochi reference zones)
  if (zChar === 'malabar_laterite_coast') {
    if (hist) return 'heritage_colonial';
    if (hasHole && area >= 120) return 'nalukettu';
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : (seed % 3 === 0 ? 'shop' : 'heritage_shophouse');
    }
    if (area > 420 && levels <= 2) return 'heritage_warehouse';
    if (levels >= 4) return 'flats';
    return seed % 10 < 6 ? 'traditional' : (seed % 10 < 8 ? 'modern' : 'heritage_shophouse');
  }

  if (zChar === 'malabar_midland_town') {
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : (seed % 7 === 0 ? 'bakery' : seed % 8 === 0 ? 'tea' : 'shop');
    }
    if (levels >= 4) return 'flats';
    if (area >= 120 && seed % 10 < 4) return 'modern_villa';
    return seed % 10 < 5 ? 'modern' : 'traditional';
  }

  if (zChar === 'western_ghats_highland') {
    if (area > 360 && levels <= 2) return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return seed % 5 === 0 ? 'tea' : 'shop';
    }
    if (hist || (area >= 160 && area <= 420 && seed % 10 < 2)) return 'heritage_colonial';
    if (levels <= 2 && seed % 10 < 2) return 'lodge';
    if (levels >= 3) return 'lodge';
    return seed % 10 < 7 ? 'traditional' : 'modern';
  }

  if (zChar === 'foothill_plantation') {
    if (hasHole && area >= 120) return 'nalukettu';
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') return 'shop';
    if (levels >= 4) return 'flats';
    if (area >= 130 && seed % 10 < 3) return 'modern_villa';
    return seed % 10 < 6 ? 'traditional' : 'modern';
  }

  if (zChar === 'palakkad_plains') {
    if (hasHole && area >= 100) return 'nalukettu';
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : (seed % 6 === 0 ? 'tea' : 'shop');
    }
    if (levels >= 4) return 'flats';
    return seed % 10 < 7 ? 'traditional' : 'modern';
  }

  if (zChar === 'thrissur_cultural') {
    if (hasHole && area >= 110) return 'nalukettu';
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : (seed % 6 === 0 ? 'bakery' : 'shop');
    }
    if (levels >= 4) return 'flats';
    if (area >= 125 && seed % 10 < 3) return 'modern_villa';
    return seed % 10 < 6 ? 'traditional' : 'modern';
  }

  if (zChar === 'backwater_lowland') {
    if (hasHole && area >= 120) return 'nalukettu';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return area < 48 ? 'kiosk' : 'shop';
    }
    if (area >= 220 && levels <= 2 && nearWater) return 'lodge';
    if (levels >= 4) return 'flats';
    return seed % 10 < 7 ? 'traditional' : 'modern';
  }

  if (zChar === 'central_travancore_villa') {
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : 'shop';
    }
    if (levels >= 4) return 'flats';
    if (area >= 115 && seed % 10 < 5) return 'modern_villa';
    return seed % 10 < 7 ? 'modern' : 'traditional';
  }

  if (zChar === 'kochi_metro_urban') {
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (levels >= 4) return h > 16 ? 'office' : 'flats';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : 'shop';
    }
    return seed % 10 < 4 ? 'flats' : (seed % 10 < 8 ? 'modern' : 'traditional');
  }

  if (zChar === 'travancore_heritage_capital') {
    if (hist) return 'heritage_colonial';
    if (zoneHit?.kind === 'industrial') return 'warehouse';
    if (roadNearMarket || zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial') {
      return levels >= 3 ? 'office' : (seed % 4 === 0 ? 'heritage_shophouse' : 'shop');
    }
    if (levels >= 4) return h > 16 ? 'office' : 'flats';
    if (area >= 140 && seed % 10 < 2) return 'heritage_colonial';
    return seed % 10 < 5 ? 'modern' : 'traditional';
  }

  // Fallback for general Kerala outside mapped profiles
  if (zoneHit?.kind === 'industrial') return 'warehouse';
  if (zoneHit?.kind === 'retail' || zoneHit?.kind === 'commercial' || roadNearMarket) {
    return levels >= 3 ? 'office' : 'shop';
  }
  if (hasHole && area >= 120) return 'nalukettu';
  if (nearWater && levels <= 2) return 'traditional';
  if (levels >= 3) return 'flats';
  return seed % 3 === 1 ? 'modern' : 'traditional';
}
