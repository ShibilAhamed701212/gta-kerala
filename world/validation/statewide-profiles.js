#!/usr/bin/env node
// Statewide validation for all 14 Kerala districts, 78 taluks, 10 archetypes, and GLB assets.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import * as T from '../../vendor/three/three.module.min.js';
import { createLocalityResolver } from '../../src/locality-resolver.js';
import { GLB_ASSET_CATALOG } from '../../src/glb-details.js';
import { classifyZoneAndTypology } from '../../src/world-geometry.js';
import { vegetationProfile } from '../../src/vegetation.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const readJson = rel => JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));

function main() {
  const geojson = readJson('assets/maps/kerala.geojson');
  const settlements = readJson('assets/maps/settlements.json');
  const kochiMeta = readJson('assets/maps/kochi/zones-meta.json');
  const profiles = readJson('assets/maps/kerala-profiles.json');
  const vehManifest = readJson('vehicle_library/vehicle_manifest.json');

  const errors = [];
  const geoDistricts = new Set();
  const geoTaluks = new Set();
  for (const f of geojson.features) {
    const { d, t } = f.properties;
    if (d) geoDistricts.add(d);
    if (d && t) geoTaluks.add(`${d}::${t}`);
  }

  // 1. District & taluk completeness
  const profDistricts = new Set(Object.keys(profiles.districts || {}));
  const profTaluks = new Set(Object.keys(profiles.taluks || {}));
  if (profDistricts.size !== 14 || geoDistricts.size !== 14) {
    errors.push(`Expected 14 districts, got profile=${profDistricts.size}, geojson=${geoDistricts.size}`);
  }
  if (profTaluks.size !== 78 || geoTaluks.size !== 78) {
    errors.push(`Expected 78 taluks, got profile=${profTaluks.size}, geojson=${geoTaluks.size}`);
  }
  for (const tid of geoTaluks) {
    if (!profTaluks.has(tid)) errors.push(`Missing taluk profile: ${tid}`);
  }
  for (const tid of profTaluks) {
    if (!geoTaluks.has(tid)) errors.push(`Extra taluk profile not in geojson: ${tid}`);
  }

  // 2. Spawn coordinate resolution inside Kerala & matching district
  const resolver = createLocalityResolver({
    boundariesGeoJson: geojson,
    settlements,
    kochiZones: kochiMeta.zones || [],
    profiles,
  });

  let resolvedOk = 0;
  let districtMismatch = 0;
  for (const [tid, tp] of Object.entries(profiles.taluks)) {
    const r = resolver.resolve(tp.spawnLat, tp.spawnLon);
    if (!r.inKerala) {
      errors.push(`Spawn outside Kerala for ${tid}: (${tp.spawnLat}, ${tp.spawnLon})`);
      continue;
    }
    if (r.district !== tp.district) {
      districtMismatch++;
      errors.push(`Spawn district mismatch for ${tid}: resolved ${r.district}, expected ${tp.district}`);
      continue;
    }
    if (!r.archetype || !profiles.archetypes[r.archetype]) {
      errors.push(`Invalid archetype resolved for ${tid}: ${r.archetype}`);
      continue;
    }
    resolvedOk++;
  }

  // 3. GLB catalog file existence
  let glbChecked = 0;
  for (const [key, spec] of Object.entries(GLB_ASSET_CATALOG)) {
    const full = path.join(ROOT, spec.path);
    if (!fs.existsSync(full)) errors.push(`Missing GLB asset [${key}]: ${spec.path}`);
    else glbChecked++;
  }

  // 4. Vehicle pool IDs & GLB files
  const vehById = new Map(vehManifest.vehicles.map(v => [v.id, v]));
  let vehRefsChecked = 0;
  for (const [ak, arch] of Object.entries(profiles.archetypes)) {
    for (const vid of arch.vehiclePool || []) {
      const meta = vehById.get(vid);
      if (!meta) {
        errors.push(`Archetype ${ak} references unknown vehicle id: ${vid}`);
        continue;
      }
      const lod1 = meta.lods?.lod1?.path || meta.model_path;
      const full = path.join(ROOT, 'vehicle_library', lod1);
      if (!fs.existsSync(full)) errors.push(`Missing vehicle GLB [${vid}]: vehicle_library/${lod1}`);
      vehRefsChecked++;
    }
    for (const group of ['boats', 'rocks', 'crops', 'fauna', 'roadside']) {
      for (const gk of arch.glbSets?.[group] || []) {
        if (!GLB_ASSET_CATALOG[gk]) errors.push(`Archetype ${ak} glbSets.${group} references unknown key: ${gk}`);
      }
    }
  }

  // 5. Verify classifyZoneAndTypology & vegetationProfile across all 10 archetypes
  const sampleLoops = [[
    new T.Vector2(0, 0), new T.Vector2(14, 0), new T.Vector2(14, 12), new T.Vector2(0, 12), new T.Vector2(0, 0),
  ]];
  const archSummaries = {};
  for (const ak of Object.keys(profiles.archetypes)) {
    const types = new Set();
    for (let i = 0; i < 40; i++) {
      const bld = {
        loops: sampleLoops,
        x0: i * 17, z0: (i % 7) * 23, x1: i * 17 + 14, z1: (i % 7) * 23 + 12,
        area: 168, h: 4 + (i % 4) * 3, levels: 1 + (i % 3),
        originalAttributes: {},
      };
      types.add(classifyZoneAndTypology(bld, { zoneCharacter: ak, zones: [], roads: [], nearWater: ak === 'backwater_lowland' }));
    }
    const vp = vegetationProfile({ zoneCharacter: ak, elev: ak === 'western_ghats_highland' ? 950 : 12 });
    if (!Number.isFinite(vp.treeCount) || vp.treeCount <= 0) {
      errors.push(`Invalid vegetationProfile for ${ak}: ${JSON.stringify(vp)}`);
    }
    archSummaries[ak] = { typologies: [...types].sort(), treeCount: vp.treeCount, palmChance: vp.palmChance };
  }

  // 6. Validate all 78 statewide verified OSM taluk .bin bundles (if present)
  const taluksMetaPath = path.join(ROOT, 'assets/maps/taluks/taluks-meta.json');
  const bundleTotals = { bundles: 0, buildings: 0, water: 0, waterways: 0, barriers: 0, landuse: 0, pois: 0 };
  if (!fs.existsSync(taluksMetaPath)) {
    errors.push('Missing assets/maps/taluks/taluks-meta.json');
  } else {
    const tMeta = JSON.parse(fs.readFileSync(taluksMetaPath, 'utf8'));
    if ((tMeta.taluks || []).length !== 78) {
      errors.push(`Expected 78 taluk bundles in taluks-meta.json, got ${(tMeta.taluks || []).length}`);
    }
    for (const tm of tMeta.taluks || []) {
      const binPath = path.join(ROOT, 'assets/maps/taluks', `${tm.id}.bin`);
      if (!fs.existsSync(binPath)) {
        errors.push(`Missing taluk bundle file: ${tm.id}.bin`);
        continue;
      }
      try {
        const raw = zlib.gunzipSync(fs.readFileSync(binPath)).toString('utf8');
        const b = JSON.parse(raw);
        if (!Array.isArray(b.buildings) || !Array.isArray(b.pois) || !b.bbox || !b.character) {
          errors.push(`Invalid schema in taluk bundle ${tm.id}.bin`);
          continue;
        }
        bundleTotals.bundles++;
        bundleTotals.buildings += b.buildings.length;
        bundleTotals.water += (b.water || []).length;
        bundleTotals.waterways += (b.waterways || []).length;
        bundleTotals.barriers += (b.barriers || []).length;
        bundleTotals.landuse += (b.landuse || []).length;
        bundleTotals.pois += b.pois.length;
      } catch (e) {
        errors.push(`Corrupt gzip/JSON in ${tm.id}.bin: ${e.message}`);
      }
    }
  }

  const report = {
    ok: errors.length === 0,
    districts: profDistricts.size,
    taluks: profTaluks.size,
    archetypes: Object.keys(profiles.archetypes).length,
    spawnsResolvedOk: resolvedOk,
    districtMismatch,
    glbAssetsVerified: glbChecked,
    vehiclePoolRefsVerified: vehRefsChecked,
    statewideOsmBundles: bundleTotals,
    archSummaries,
    errors,
  };

  console.log(JSON.stringify(report, null, 2));
  if (errors.length) process.exit(1);
}

main();
