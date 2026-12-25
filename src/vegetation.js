// Kerala Biome-Aware Vegetation & Landscape Engine
// Supports: coconut palms (2 curved variants), areca nut palms, banana clusters,
// rain trees (Fort Kochi avenues), mango/jackfruit shade trees, coastal shrubs,
// tea/rubber highland & midland plantations, garden ornamentals, and grass tufts.

const { sin, cos, PI, floor, hypot, min, max, abs, sqrt } = Math;

function makeRng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

export function createLeafTexture(T) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 512;
  const ctx = canvas.getContext('2d');
  const r = makeRng(411);
  for (let j = 0; j < 64; j++) {
    const a = r() * 6.283;
    const dist = 177 * sqrt(r());
    const x = 256 + cos(a) * dist;
    const y = 256 + sin(a) * dist;
    ctx.strokeStyle = '#3f341b';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(256, 300);
    ctx.lineTo(x, y);
    ctx.stroke();
    for (let i = 0; i < 42; i++) {
      const u = x + (r() - 0.5) * 90;
      const v = y + (r() - 0.5) * 90;
      const l = 10 + r() * 22;
      ctx.save();
      ctx.translate(u, v);
      ctx.rotate(r() * 6.283);
      const light = 13 + (512 - v) * 0.038 + r() * 21;
      ctx.fillStyle = `hsl(${78 + 26 * r()},41%,${light}%)`;
      ctx.beginPath();
      ctx.moveTo(-l * 0.5, 0);
      ctx.quadraticCurveTo(-l * 0.2, -l * 0.47, l * 0.5, 0);
      ctx.quadraticCurveTo(-l * 0.1, l * 0.48, -l * 0.5, 0);
      ctx.fill();
      ctx.strokeStyle = 'rgba(214,240,120,.25)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(-l * 0.5, 0);
      ctx.lineTo(l * 0.4, 0);
      ctx.stroke();
      ctx.restore();
    }
  }
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  return new T.MeshLambertMaterial({ map, side: T.DoubleSide, alphaTest: 0.28, vertexColors: true });
}

function buildGeometry(T, Batch, mat, fn) {
  const b = new Batch();
  fn(b);
  const g = new T.Group();
  b.add(g, mat);
  return g.children[0]?.geometry || new T.BufferGeometry();
}

export function createKeralaVegetationAssets(T, Batch, mats, leafMaterial) {
  const makeCoconut = (seed, lean = 0.04) => buildGeometry(T, Batch, mats.trim, b => {
    const r = makeRng(seed);
    // Curved ringed coconut trunk
    for (let j = 0; j < 16; j++) {
      const t0 = j, t1 = j + 1;
      const ox0 = lean * t0 * t0, ox1 = lean * t1 * t1;
      const rad0 = 0.24 - 0.006 * t0, rad1 = 0.24 - 0.006 * t1;
      const col = j % 2 ? 0x704f37 : 0x84644b;
      for (let i = 0; i < 8; i++) {
        const a0 = i * PI / 4, a1 = (i + 1) * PI / 4;
        b.quad(
          [ox0 + cos(a0) * rad0, t0 * 0.54 - 0.4, sin(a0) * rad0],
          [ox0 + cos(a1) * rad0, t0 * 0.54 - 0.4, sin(a1) * rad0],
          [ox1 + cos(a1) * rad1, t1 * 0.54 - 0.4, sin(a1) * rad1],
          [ox1 + cos(a0) * rad1, t1 * 0.54 - 0.4, sin(a0) * rad1],
          col,
        );
      }
    }
    const cx = lean * 256, cy = 8.24;
    // Cluster of green coconuts at crown base
    for (let c = 0; c < 4; c++) {
      const ca = c * PI * 0.5 + r() * 0.5;
      const px = cx + cos(ca) * 0.22, pz = sin(ca) * 0.22;
      b.tri([px, cy - 0.35, pz], [px + 0.14, cy - 0.15, pz], [px - 0.07, cy - 0.15, pz + 0.14], 0x5c7322);
    }
    // 18 arching pinnate fronds
    for (let i = 0; i < 18; i++) {
      const a = i * 2.39996;
      const cs = cos(a), sn = sin(a);
      const reach = 2.7 + r() * 1.7;
      const lift = 2.65 - i * 0.11;
      const v = (t, w, h = 0) => [cx + cs * (reach * t + 0.2) - sn * w, cy + lift * t * 2 - 3.9 * t * t + h, sn * (reach * t + 0.2) + cs * w];
      for (let j = 0; j < 14; j++) {
        const t = j / 14, u = t + 1 / 14;
        b.quad(v(t, -0.032), v(t, 0.032), v(u, 0.032), v(u, -0.032), 0x737b2f);
        for (const sign of [-1, 1]) {
          const w = sign * (0.24 + 0.46 * sin(PI * t)) * (0.76 + r() * 0.32);
          const col = [0x4c6b20, 0x30531f, 0x6e8c33, 0x28471c][floor(r() * 4)];
          const fall = 0.62 + 0.35 * r();
          b.quad(v(t, 0), v(u, 0), v(u + 0.03, w * 0.56, -abs(w) * 0.24), v(t + 0.04, w * 0.56, -abs(w) * 0.26), col);
          b.tri(v(t + 0.04, w * 0.56, -abs(w) * 0.26), v(u + 0.03, w * 0.56, -abs(w) * 0.24), v(t + 0.13, w, -abs(w) * fall), col);
        }
      }
    }
  });

  // Tall slender Kerala Areca nut palm (kavungu)
  const arecaGeo = buildGeometry(T, Batch, mats.trim, b => {
    const r = makeRng(809);
    for (let j = 0; j < 18; j++) {
      const y0 = j * 0.56 - 0.3, y1 = (j + 1) * 0.56 - 0.3;
      const rad = 0.105 - j * 0.0022;
      const col = j % 2 ? 0x6a6c59 : 0x565947;
      for (let i = 0; i < 6; i++) {
        const a0 = i * PI / 3, a1 = (i + 1) * PI / 3;
        b.quad([cos(a0) * rad, y0, sin(a0) * rad], [cos(a1) * rad, y0, sin(a1) * rad], [cos(a1) * rad, y1, sin(a1) * rad], [cos(a0) * rad, y1, sin(a0) * rad], col);
      }
    }
    const cy = 9.75;
    for (let i = 0; i < 11; i++) {
      const a = i * 2.4, cs = cos(a), sn = sin(a), reach = 1.65 + r() * 0.55;
      const v = (t, w) => [cs * reach * t - sn * w, cy + t * (1.8 - i * 0.12) - 2.3 * t * t, sn * reach * t + cs * w];
      for (let j = 0; j < 8; j++) {
        const t = j / 8, u = t + 0.125;
        for (const sgn of [-1, 1]) {
          const w = sgn * 0.28 * sin(PI * t);
          b.quad(v(t, 0), v(u, 0), v(u, w), v(t, w), i % 2 ? 0x4b6e24 : 0x3b5d1f);
        }
      }
    }
  });

  // Broadleaf shade trunk (mango/jackfruit)
  const makeTrunk = (seed, height, baseR, spread) => buildGeometry(T, Batch, mats.trim, b => {
    const limb = (start, end, r, R) => {
      const axis = end.clone().sub(start).normalize();
      const ref = abs(axis.z) < 0.9 ? new T.Vector3(0, 0, 1) : new T.Vector3(1, 0, 0);
      const u = axis.clone().cross(ref).normalize();
      const v = u.clone().cross(axis);
      const p = (a, k) => (k ? end : start).clone().addScaledVector(u, cos(a * PI / 4) * (k ? R : r)).addScaledVector(v, sin(a * PI / 4) * (k ? R : r)).toArray();
      for (let i = 0; i < 8; i++) b.quad(p(i, 0), p(i + 1, 0), p(i + 1, 1), p(i, 1), i % 3 ? 0x6c5440 : 0x594433, 1.8, true);
    };
    const vec = (x, y, z) => new T.Vector3(x, y, z);
    limb(vec(0, -0.45, 0), vec(0, height, 0), baseR, baseR * 0.38);
    for (let i = 0; i < 9; i++) {
      const a = i * 2.4, x = cos(a), z = sin(a), h = height * 0.45 + i * 0.26;
      const fork = vec(x * spread * 0.52, h + 0.95, z * spread * 0.52);
      limb(vec(0, h, 0), fork, baseR * 0.48, baseR * 0.28);
      limb(fork, vec(x * spread, h + 2.15, z * spread), baseR * 0.28, baseR * 0.11);
      limb(vec(0, 0.82, 0), vec(baseR * 2.5 * x, -0.18, baseR * 2.5 * z), baseR * 0.32, baseR * 0.52);
    }
  });

  const makeCanopy = (seed, count, rad, baseH, droop, tintScale = 1) => buildGeometry(T, Batch, leafMaterial, b => {
    const r = makeRng(seed);
    for (let i = 0; i < count; i++) {
      const a = i * 2.4;
      const s = count > 20 ? (1.15 + r() * 0.92) : 0.65;
      const dist = sqrt(r()) * rad;
      const x = cos(a) * dist, z = sin(a) * dist;
      const h = baseH - droop * dist * dist + r() * (count > 20 ? 1.45 : 0.25);
      const tilt = r() * 1.4 - 0.6;
      const rot = r() * 0.8 - 0.4;
      const v = (u, w) => [x + u * s * cos(a) - w * sin(a) * s * tilt, h + (w + u * rot) * s * 0.8, z + u * s * sin(a) + w * cos(a) * s * tilt];
      const tint = new T.Color().setScalar((0.54 + r() * 0.46) * tintScale);
      b.quad(v(-1, -1), v(1, -1), v(1, 1), v(-1, 1), tint);
      b.uv.splice(-12, 12, 0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1);
    }
  });

  // Kerala Banana Plant
  const bananaGeo = buildGeometry(T, Batch, mats.trim, b => {
    const r = makeRng(71);
    for (let i = 0; i < 9; i++) {
      const a = i * 2.4, cs = cos(a), sn = sin(a), l = 0.78 + r() * 0.82;
      const p = (t, w) => [cs * t * l - sn * w, 1.28 + t * (2.55 - i * 0.14) - 1.85 * t * t - abs(w) * 0.5, sn * t * l + cs * w];
      for (let j = 0; j < 8; j++) {
        const t = j / 8, u = t + 0.125;
        for (const sgn of [-1, 1]) {
          const W = tt => sgn * 0.22 * (max(0, sin(tt * PI)) ** 0.55);
          b.quad(p(t, 0), p(t, W(t)), p(u, W(u)), p(u, 0), sgn === 1 ? 0x456329 : 0x628534);
        }
      }
      const stem = (idx, y) => [0.095 * cos(idx * PI * 2 / 9), y, 0.095 * sin(idx * PI * 2 / 9)];
      b.quad(stem(i, -0.18), stem(i + 1, -0.18), stem(i + 1, 1.32), stem(i, 1.32), i % 2 ? 0x768344 : 0x4f5c29);
    }
  });

  // Grass clump
  const grassGeo = buildGeometry(T, Batch, mats.trim, b => {
    const r = makeRng(5);
    for (let i = 0; i < 42; i++) {
      const x = r() - 0.5, z = r() - 0.5, h = 0.09 + r() * 0.24;
      b.tri([x - 0.014, -0.06, z], [x + 0.014, -0.06, z + 0.025], [x + r() * 0.2 - 0.1, h, z + 0.08], i % 2 ? 0x728f29 : 0x425e20);
    }
  });

  const bark = mats.wood.clone();
  bark.color.setHex(0xdccbb2);

  return {
    bark,
    palmGeo: makeCoconut(214, 0.028),
    otherPalm: makeCoconut(2407, 0.045),
    arecaGeo,
    trunkGeo: makeTrunk(117, 6.8, 0.25, 1.68),
    broadGeo: makeCanopy(117, 28, 3.0, 7.85, 0.24, 1.0),
    rainTrunkGeo: makeTrunk(331, 7.6, 0.44, 3.85),
    rainCanopyGeo: makeCanopy(331, 40, 5.4, 9.2, 0.12, 0.94),
    teaGeo: makeCanopy(513, 6, 0.36, 0.36, 0.0, 1.04),
    bananaGeo,
    grassGeo,
    allGeos: null,
  };
}

/**
 * Zone- and landuse-aware vegetation density profile for authentic Kerala neighborhoods.
 */
export function vegetationProfile({ zoneCharacter = null, landuseKind = null, elev = 5 }) {
  if (elev > 620) {
    return { treeCount: 110, palmChance: 0.05, arecaChance: 0.04, rainChance: 0.02, bananaChance: 0.04, shrubLimit: 195, tuftDensity: 0.7 };
  }
  if (zoneCharacter === 'dense_commercial' || landuseKind === 'retail' || landuseKind === 'commercial') {
    return { treeCount: 10, palmChance: 0.25, arecaChance: 0.08, rainChance: 0.35, bananaChance: 0.02, shrubLimit: 18, tuftDensity: 0.15 };
  }
  if (zoneCharacter === 'historic_trade') {
    return { treeCount: 24, palmChance: 0.38, arecaChance: 0.12, rainChance: 0.24, bananaChance: 0.10, shrubLimit: 55, tuftDensity: 0.30 };
  }
  if (zoneCharacter === 'coastal_heritage') {
    return { treeCount: 68, palmChance: 0.48, arecaChance: 0.10, rainChance: 0.28, bananaChance: 0.08, shrubLimit: 120, tuftDensity: 0.55 };
  }
  if (zoneCharacter === 'planned_residential') {
    return { treeCount: 82, palmChance: 0.32, arecaChance: 0.20, rainChance: 0.16, bananaChance: 0.14, shrubLimit: 170, tuftDensity: 0.65 };
  }
  if (zoneCharacter === 'western_ghats_highland') {
    return { treeCount: 118, palmChance: 0.06, arecaChance: 0.06, rainChance: 0.05, bananaChance: 0.06, shrubLimit: 215, tuftDensity: 0.78 };
  }
  if (zoneCharacter === 'foothill_plantation') {
    return { treeCount: 108, palmChance: 0.20, arecaChance: 0.22, rainChance: 0.08, bananaChance: 0.16, shrubLimit: 195, tuftDensity: 0.72 };
  }
  if (zoneCharacter === 'backwater_lowland') {
    return { treeCount: 84, palmChance: 0.72, arecaChance: 0.06, rainChance: 0.06, bananaChance: 0.12, shrubLimit: 120, tuftDensity: 0.65 };
  }
  if (zoneCharacter === 'palakkad_plains') {
    return { treeCount: 44, palmChance: 0.44, arecaChance: 0.06, rainChance: 0.14, bananaChance: 0.08, shrubLimit: 95, tuftDensity: 0.55 };
  }
  if (zoneCharacter === 'thrissur_cultural') {
    return { treeCount: 72, palmChance: 0.48, arecaChance: 0.14, rainChance: 0.18, bananaChance: 0.14, shrubLimit: 145, tuftDensity: 0.62 };
  }
  if (zoneCharacter === 'malabar_laterite_coast') {
    return { treeCount: 74, palmChance: 0.56, arecaChance: 0.12, rainChance: 0.20, bananaChance: 0.10, shrubLimit: 135, tuftDensity: 0.58 };
  }
  if (zoneCharacter === 'malabar_midland_town') {
    return { treeCount: 68, palmChance: 0.34, arecaChance: 0.26, rainChance: 0.10, bananaChance: 0.16, shrubLimit: 150, tuftDensity: 0.60 };
  }
  if (zoneCharacter === 'central_travancore_villa') {
    return { treeCount: 86, palmChance: 0.32, arecaChance: 0.22, rainChance: 0.12, bananaChance: 0.18, shrubLimit: 170, tuftDensity: 0.68 };
  }
  if (zoneCharacter === 'kochi_metro_urban') {
    return { treeCount: 28, palmChance: 0.30, arecaChance: 0.08, rainChance: 0.32, bananaChance: 0.05, shrubLimit: 45, tuftDensity: 0.28 };
  }
  if (zoneCharacter === 'travancore_heritage_capital') {
    return { treeCount: 54, palmChance: 0.42, arecaChance: 0.10, rainChance: 0.28, bananaChance: 0.08, shrubLimit: 100, tuftDensity: 0.45 };
  }
  if (landuseKind === 'wood' || landuseKind === 'forest') {
    return { treeCount: 145, palmChance: 0.30, arecaChance: 0.18, rainChance: 0.12, bananaChance: 0.12, shrubLimit: 240, tuftDensity: 0.8 };
  }
  return { treeCount: 64, palmChance: 0.50, arecaChance: 0.14, rainChance: 0.10, bananaChance: 0.12, shrubLimit: 165, tuftDensity: 0.6 };
}
