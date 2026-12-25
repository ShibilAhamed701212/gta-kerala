// Runtime loader & feature merger for the verified Kochi 4-zone geospatial database.
// Preserves verbatim OSM originalAttributes and separates inferred attributes with confidence.
// Pure ES module: Node + browser compatible (optional fetchFn / decompression).

import { polygonArea } from './world-geometry.js';

const { min, max, abs, hypot } = Math;

let metaCache = null;
const bundleCache = new Map();
let taluksMetaCache = null;
const talukBundleCache = new Map();

export async function loadKochiZonesMeta(baseUrl = './assets/maps/kochi/') {
  if (metaCache) return metaCache;
  try {
    const res = await fetch(baseUrl + 'zones-meta.json');
    if (!res.ok) return null;
    metaCache = await res.json();
    return metaCache;
  } catch {
    return null;
  }
}

export async function loadTaluksMeta(baseUrl = './assets/maps/taluks/') {
  if (taluksMetaCache) return taluksMetaCache;
  try {
    const res = await fetch(baseUrl + 'taluks-meta.json');
    if (!res.ok) return null;
    taluksMetaCache = await res.json();
    return taluksMetaCache;
  } catch {
    return null;
  }
}

export function findOverlappingTaluks(taluksMeta, bboxS, bboxW, bboxN, bboxE) {
  if (!taluksMeta?.taluks) return [];
  return taluksMeta.taluks.filter(z => {
    const [s, w, n, e] = z.bbox;
    return !(e < bboxW || w > bboxE || n < bboxS || s > bboxN);
  });
}

export async function loadTalukBundle(talukId, baseUrl = './assets/maps/taluks/') {
  if (talukBundleCache.has(talukId)) return talukBundleCache.get(talukId);
  const p = (async () => {
    const res = await fetch(`${baseUrl}${talukId}.bin`);
    if (!res.ok) throw new Error(`Taluk DB ${talukId} ${res.status}`);
    if (typeof DecompressionStream !== 'undefined' && res.body) {
      return await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json();
    }
    return await res.json();
  })().catch(err => {
    console.warn('Taluk bundle unavailable:', talukId, err.message);
    return null;
  });
  // Keep cache bounded (~24 taluk bundles)
  if (talukBundleCache.size >= 24) {
    const oldest = talukBundleCache.keys().next().value;
    talukBundleCache.delete(oldest);
  }
  talukBundleCache.set(talukId, p);
  return p;
}

export function findOverlappingZones(zonesMeta, bboxS, bboxW, bboxN, bboxE) {
  if (!zonesMeta?.zones) return [];
  return zonesMeta.zones.filter(z => {
    const [s, w, n, e] = z.bbox;
    return !(e < bboxW || w > bboxE || n < bboxS || s > bboxN);
  });
}

export async function loadZoneBundle(zoneId, baseUrl = './assets/maps/kochi/') {
  if (bundleCache.has(zoneId)) return bundleCache.get(zoneId);
  const p = (async () => {
    const res = await fetch(`${baseUrl}${zoneId}.bin`);
    if (!res.ok) throw new Error(`Kochi DB ${zoneId} ${res.status}`);
    let json;
    if (typeof DecompressionStream !== 'undefined' && res.body) {
      json = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json();
    } else {
      json = await res.json();
    }
    return json;
  })().catch(err => {
    console.warn('Kochi zone bundle unavailable:', zoneId, err.message);
    return null;
  });
  bundleCache.set(zoneId, p);
  return p;
}

/**
 * Infer missing building height/levels/roof attributes ONLY when absent from verified OSM tags.
 * Never overwrites originalAttributes. Stores inferred fields in `building.inferred`.
 */
export function inferMissingAttributes(bld, { zoneCharacter = 'residential', neighborLevels = [] } = {}) {
  const orig = bld.originalAttributes || {};
  const inferred = {};
  let inferredAny = false;

  // Height / levels
  if (!bld.height && !bld.levels) {
    let estLevels = null;
    let method = '';
    const bt = (bld.building || 'yes').toLowerCase();
    const area = bld.areaM2 || bld.area || 90;

    if (bt === 'apartments') {
      estLevels = area > 400 ? 5 : 4;
      method = 'osm_type_apartments';
    } else if (bt === 'warehouse' || bt === 'industrial' || bt === 'shed') {
      estLevels = 1;
      method = 'osm_type_warehouse';
    } else if (bt === 'church' || bt === 'cathedral' || bt === 'mosque' || bt === 'temple' || bt === 'synagogue') {
      estLevels = 2;
      method = 'osm_type_religious';
    } else if (bt === 'school' || bt === 'college' || bt === 'university' || bt === 'hospital') {
      estLevels = area > 450 ? 3 : 2;
      method = 'osm_type_institutional';
    } else if (neighborLevels.length >= 2) {
      const sorted = neighborLevels.slice().sort((a, b) => a - b);
      estLevels = sorted[Math.floor(sorted.length * 0.5)];
      method = 'neighbor_median';
    } else if (zoneCharacter === 'dense_commercial') {
      estLevels = area > 260 ? 3 : 2;
      method = 'zone_commercial_prior';
    } else if (zoneCharacter === 'planned_residential') {
      estLevels = area > 280 ? 3 : 2;
      method = 'zone_planned_residential_prior';
    } else if (zoneCharacter === 'historic_trade') {
      estLevels = area > 350 ? 2 : 2;
      method = 'zone_historic_trade_prior';
    } else if (zoneCharacter === 'coastal_heritage') {
      estLevels = area > 320 ? 2 : 1;
      method = 'zone_coastal_heritage_prior';
    } else {
      estLevels = 1;
      method = 'kerala_default_prior';
    }
    inferred.levels = estLevels;
    inferred.height = bt === 'warehouse' ? 6.2 : bt === 'church' ? 9.5 : estLevels * 3.55;
    inferred.heightMethod = method;
    inferred.confidence = method === 'neighbor_median' ? 'medium' : 'low';
    inferredAny = true;
  }

  const effectiveH = bld.height || (bld.levels ? bld.levels * 3.55 : inferred.height || 5.2);
  const effectiveLevels = bld.levels || inferred.levels || max(1, Math.round(effectiveH / 3.55));

  // Roof shape if missing
  if (!bld.roofShape) {
    if (['coastal_heritage', 'historic_trade', 'malabar_laterite_coast', 'backwater_lowland', 'western_ghats_highland', 'foothill_plantation', 'palakkad_plains'].includes(zoneCharacter)) {
      inferred.roofShape = effectiveLevels <= 2 ? 'hipped' : 'gabled';
    } else if (['planned_residential', 'kochi_metro_urban', 'central_travancore_villa'].includes(zoneCharacter)) {
      inferred.roofShape = 'flat';
    } else {
      inferred.roofShape = effectiveLevels <= 2 ? 'hipped' : 'flat';
    }
    inferredAny = true;
  }

  bld.h = max(3.6, min(155, effectiveH));
  bld.effectiveLevels = effectiveLevels;
  bld.inferred = inferredAny ? inferred : null;
  bld.hasVerifiedHeight = Boolean(orig.height || orig['building:levels']);
  return bld;
}

/**
 * Convert a verified Kochi DB zone bundle into local GeoFrame-aligned objects
 * ready for insertion into tile spatial bins.
 */
export function projectZoneBundle(bundle, frame, Vector2Ctor, bboxFilter = null) {
  if (!bundle) return { buildings: [], waterways: [], water: [], landuse: [], barriers: [], pois: [] };
  const zoneId = bundle.zone?.id || bundle.id;
  const zoneChar = bundle.zone?.character || bundle.character;
  const inFilter = b => {
    if (!bboxFilter || !b) return true;
    const [s, w, n, e] = b;
    return !(e < bboxFilter.w || w > bboxFilter.e || n < bboxFilter.s || s > bboxFilter.n);
  };

  // Pre-collect verified neighbor building levels for spatial inference
  const levelSamples = [];
  for (const raw of bundle.buildings || []) {
    if (raw.levels) {
      const [s, w, n, e] = raw.bbox;
      const [cx, cz] = frame.latLonToLocal((s + n) * 0.5, (w + e) * 0.5);
      levelSamples.push({ x: cx, z: cz, levels: raw.levels });
    }
  }

  const buildings = [];
  for (const raw of bundle.buildings || []) {
    if (!inFilter(raw.bbox)) continue;
    const loops = raw.rings.map(ring => ring.map(([lon, lat]) => {
      const [x, z] = frame.latLonToLocal(lat, lon);
      return new Vector2Ctor(x, z);
    }));
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of loops[0]) {
      if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
      if (p.y < z0) z0 = p.y; if (p.y > z1) z1 = p.y;
    }
    const cx = (x0 + x1) * 0.5, cz = (z0 + z1) * 0.5;
    const neighborLevels = [];
    if (!raw.height && !raw.levels && levelSamples.length) {
      for (const ns of levelSamples) {
        if (hypot(ns.x - cx, ns.z - cz) <= 55) neighborLevels.push(ns.levels);
      }
    }
    const obj = {
      type: 'building',
      id: raw.id,
      zoneId,
      zoneCharacter: zoneChar,
      loops,
      x0, z0, x1, z1,
      w: 0,
      kind: raw.building || 'yes',
      building: raw.building || 'yes',
      levels: raw.levels,
      height: raw.height,
      roofShape: raw.roofShape,
      roofMaterial: raw.roofMaterial,
      wallMaterial: raw.wallMaterial,
      colour: raw.colour,
      heritage: raw.heritage,
      historic: raw.historic,
      religion: raw.religion,
      denomination: raw.denomination,
      amenity: raw.amenity,
      shop: raw.shop,
      tourism: raw.tourism,
      office: raw.office,
      craft: raw.craft,
      name: raw.name,
      nameMl: raw.nameMl,
      addr: raw.addr,
      areaM2: raw.areaM2 || abs(polygonArea(loops[0])),
      verified: true,
      source: 'OpenStreetMap',
      sourceDate: raw.sourceDate,
      confidence: raw.confidence,
      originalAttributes: raw.originalAttributes || {},
    };
    inferMissingAttributes(obj, { zoneCharacter: zoneChar, neighborLevels });
    buildings.push(obj);
  }

  const waterways = (bundle.waterways || []).map(ww => {
    const pts = ww.line.map(([lon, lat]) => {
      const [x, z] = frame.latLonToLocal(lat, lon);
      return new Vector2Ctor(x, z);
    });
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of pts) {
      if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
      if (p.y < z0) z0 = p.y; if (p.y > z1) z1 = p.y;
    }
    return { ...ww, type: 'waterway', zoneId, pts, x0, z0, x1, z1 };
  });

  const water = (bundle.water || []).filter(w => inFilter(w.bbox)).map(w => {
    const loops = w.rings.map(r => r.map(([lon, lat]) => {
      const [x, z] = frame.latLonToLocal(lat, lon);
      return new Vector2Ctor(x, z);
    }));
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of loops[0]) {
      if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
      if (p.y < z0) z0 = p.y; if (p.y > z1) z1 = p.y;
    }
    return { ...w, type: 'water', zoneId, loops, x0, z0, x1, z1, w: 0 };
  });

  const landuse = (bundle.landuse || []).filter(l => inFilter(l.bbox)).map(l => {
    const loops = l.rings.map(r => r.map(([lon, lat]) => {
      const [x, z] = frame.latLonToLocal(lat, lon);
      return { x, y: z };
    }));
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of loops[0]) {
      if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
      if (p.y < z0) z0 = p.y; if (p.y > z1) z1 = p.y;
    }
    return { ...l, type: 'landuse', zoneId, loops, x0, z0, x1, z1 };
  });

  const barriers = (bundle.barriers || []).map(br => {
    if (br.kind === 'gate' && br.pt) {
      const [x, z] = frame.latLonToLocal(br.pt[1], br.pt[0]);
      return { ...br, x, z };
    }
    const pts = (br.line || []).map(([lon, lat]) => {
      const [x, z] = frame.latLonToLocal(lat, lon);
      return new Vector2Ctor(x, z);
    });
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of pts) {
      if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
      if (p.y < z0) z0 = p.y; if (p.y > z1) z1 = p.y;
    }
    return { ...br, type: 'barrier', zoneId, pts, x0, z0, x1, z1 };
  });

  const pois = (bundle.pois || []).map(p => {
    const [x, z] = frame.latLonToLocal(p.pt[1], p.pt[0]);
    return { ...p, zoneId, x, z };
  });

  return { buildings, waterways, water, landuse, barriers, pois };
}

/**
 * Filter out lower-fidelity vector-tile buildings that duplicate a verified Kochi DB building.
 */
export function deduplicateVectorBuildings(vectorBuildings, verifiedBuildings) {
  if (!verifiedBuildings.length) return vectorBuildings;
  return vectorBuildings.filter(vb => {
    const cx = (vb.x0 + vb.x1) * 0.5, cz = (vb.z0 + vb.z1) * 0.5;
    for (const kb of verifiedBuildings) {
      if (kb.x1 < vb.x0 || kb.x0 > vb.x1 || kb.z1 < vb.z0 || kb.z0 > vb.z1) continue;
      // Centroid overlap or substantial bbox overlap
      if (cx >= kb.x0 && cx <= kb.x1 && cz >= kb.z0 && cz <= kb.z1) return false;
      const ix = max(0, min(vb.x1, kb.x1) - max(vb.x0, kb.x0));
      const iz = max(0, min(vb.z1, kb.z1) - max(vb.z0, kb.z0));
      const vArea = max(1, (vb.x1 - vb.x0) * (vb.z1 - vb.z0));
      if ((ix * iz) / vArea > 0.35) return false;
    }
    return true;
  });
}
