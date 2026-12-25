// Verified Kerala District / Taluk / Settlement / Kochi Zone Locality Resolver.
// Pure ES module: works in both Node validation scripts and browser runtime.

import { haversineMeters } from './geo-coords.js';

function pointInRing(lon, lat, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const xi = ring[i][0], yi = ring[i][1];
    const xj = ring[j][0], yj = ring[j][1];
    if ((yi > lat) !== (yj > lat) && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function pointInPolygons(lon, lat, polys) {
  for (const poly of polys) {
    if (!pointInRing(lon, lat, poly[0])) continue;
    let inHole = false;
    for (let h = 1; h < poly.length; h++) {
      if (pointInRing(lon, lat, poly[h])) {
        inHole = true;
        break;
      }
    }
    if (!inHole) return true;
  }
  return false;
}

function normalizeFeatures(boundariesGeoJson) {
  if (!boundariesGeoJson?.features) return [];
  return boundariesGeoJson.features.map(f => {
    const g = f.geometry;
    const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
    let w = Infinity, s = Infinity, e = -Infinity, n = -Infinity;
    for (const poly of polys) {
      for (const [lon, lat] of poly[0]) {
        if (lon < w) w = lon;
        if (lon > e) e = lon;
        if (lat < s) s = lat;
        if (lat > n) n = lat;
      }
    }
    return { p: f.properties, polys, w, s, e, n };
  });
}

function indexSettlements(settlements) {
  // Grid at ~0.05 deg (~5.5 km) for instant nearest-locality lookup
  const step = 0.05;
  const grid = new Map();
  if (!Array.isArray(settlements)) return { grid, step };
  for (const row of settlements) {
    const [name, district, taluk, lon, lat] = row;
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) continue;
    const gx = Math.floor(lon / step);
    const gy = Math.floor(lat / step);
    const key = `${gx},${gy}`;
    let arr = grid.get(key);
    if (!arr) {
      arr = [];
      grid.set(key, arr);
    }
    arr.push({ name, district, taluk, lon, lat });
  }
  return { grid, step };
}

export function createLocalityResolver({ boundariesGeoJson = null, settlements = [], kochiZones = [], profiles = null } = {}) {
  const features = normalizeFeatures(boundariesGeoJson);
  const districts = features.filter(f => !f.p.t);
  const taluks = features.filter(f => !!f.p.t);
  const { grid, step } = indexSettlements(settlements);
  const zones = Array.isArray(kochiZones) ? kochiZones : (kochiZones?.zones || []);

  function findZone(lat, lon) {
    for (const z of zones) {
      const [s, w, n, e] = z.bbox;
      if (lat >= s && lat <= n && lon >= w && lon <= e) return z;
    }
    return null;
  }

  function findAdmin(list, lat, lon) {
    for (const f of list) {
      if (lon < f.w || lon > f.e || lat < f.s || lat > f.n) continue;
      if (pointInPolygons(lon, lat, f.polys)) return f.p;
    }
    return null;
  }

  function nearestSettlement(lat, lon, maxDistM = 8000) {
    const gx = Math.floor(lon / step);
    const gy = Math.floor(lat / step);
    let best = null;
    let bestD = maxDistM;
    for (let dx = -1; dx <= 1; dx++) {
      for (let dy = -1; dy <= 1; dy++) {
        const arr = grid.get(`${gx + dx},${gy + dy}`);
        if (!arr) continue;
        for (const s of arr) {
          const d = haversineMeters(lat, lon, s.lat, s.lon);
          if (d < bestD) {
            bestD = d;
            best = s;
          }
        }
      }
    }
    return best ? { ...best, distM: Math.round(bestD) } : null;
  }

  function resolve(lat, lon) {
    const zone = findZone(lat, lon);
    const talukHit = findAdmin(taluks, lat, lon);
    const districtHit = talukHit ? null : findAdmin(districts, lat, lon);
    const district = talukHit?.d || districtHit?.d || (zone ? 'Ernakulam' : null);
    const taluk = talukHit?.t || (zone ? 'Kochi' : null);
    const approxBoundary = Boolean(talukHit?.approx || districtHit?.approx);
    const inKerala = Boolean(district);
    const local = nearestSettlement(lat, lon, 6000);

    let displayTitle = 'Beyond Kerala';
    if (zone) displayTitle = zone.name;
    else if (local && local.distM < 2500) displayTitle = local.name;
    else if (taluk) displayTitle = taluk;
    else if (district) displayTitle = district;

    const parts = [];
    if (district) parts.push(`${district} district`);
    if (taluk && taluk !== displayTitle) parts.push(`${taluk} taluk`);
    if (approxBoundary) parts.push('≈ approx boundary');
    const displaySubtitle = parts.join(' · ') || 'Outside Kerala boundary';

    const talukProfile = (district && taluk && profiles?.taluks?.[`${district}::${taluk}`]) || null;
    const districtProfile = (district && profiles?.districts?.[district]) || null;
    const archetype = talukProfile?.archetype || districtProfile?.archetype || null;
    const archInfo = (archetype && profiles?.archetypes?.[archetype]) || null;

    const districtIdentity = districtProfile ? {
      tagline: districtProfile.tagline || null,
      landmark: districtProfile.landmark || null,
      signSlots: Array.isArray(districtProfile.signSlots) ? districtProfile.signSlots : null,
      accentHex: districtProfile.accentHex || null,
    } : null;

    return {
      inKerala,
      district,
      taluk,
      approxBoundary,
      locality: local?.name || null,
      localityDistM: local?.distM ?? null,
      zoneId: zone?.id || null,
      zoneName: zone?.name || null,
      zoneCharacter: zone?.character || archetype || null,
      archetype,
      archetypeLabel: archInfo?.label || null,
      lookSummary: archInfo?.lookSummary || null,
      districtIdentity,
      talukProfile,
      displayTitle,
      displaySubtitle,
    };
  }

  function resolveZoneId(lat, lon) {
    return findZone(lat, lon)?.id || null;
  }

  return { resolve, resolveZoneId, zones, profiles };
}

/**
 * Browser loader fetching local repository JSON assets relative to baseUrl.
 */
export async function loadLocalityResolver(baseUrl = './assets/maps/') {
  const safeJson = url => fetch(url).then(r => (r.ok ? r.json() : null)).catch(() => null);
  const [boundariesGeoJson, settlements, kochiMeta, profiles] = await Promise.all([
    safeJson(baseUrl + 'kerala.geojson'),
    safeJson(baseUrl + 'settlements.json'),
    safeJson(baseUrl + 'kochi/zones-meta.json'),
    safeJson(baseUrl + 'kerala-profiles.json'),
  ]);
  return createLocalityResolver({
    boundariesGeoJson,
    settlements: settlements || [],
    kochiZones: kochiMeta?.zones || [],
    profiles,
  });
}
