// Master World Audit Orchestrator — validates all 4 real Kochi zones across all 9 checks.
import fs from 'node:fs'
import zlib from 'node:zlib'
import { execFileSync } from 'node:child_process'
import { Vector2 } from '../../vendor/three/three.module.min.js'
import { GeoFrame } from '../../src/geo-coords.js'
import { localRoads, bounds, corridor } from '../../src/roads.js'
import { projectZoneBundle } from '../../src/kochi-data.js'
import {
  MultiZoomDEM, WATERWAY_WIDTHS, bufferPolylineToRing,
  computeWaterLevel, clipBuildingsAgainstWater, decodeTerrariumRGBA,
} from '../../src/terrain-hydro.js'
import {
  validateFootprint, resolveBuildingOverlaps, classifyZoneAndTypology,
} from '../../src/world-geometry.js'

import { validateCoordinates } from './coordinates.js'
import { validateTerrain } from './terrain.js'
import { validateBuildingFootprints } from './building-footprints.js'
import { validateBuildingFoundations } from './building-foundations.js'
import { validateBuildingCollisions } from './building-collisions.js'
import { validateRoadClearance } from './road-clearance.js'
import { validateWaterways } from './waterways.js'
import { validateArchitecture } from './architecture.js'
import { validateLocality } from './locality.js'

// Node polyfill for localRoads() fetch
globalThis.fetch = async path => new Response(fs.readFileSync(path))

const zonesMeta = JSON.parse(fs.readFileSync('assets/maps/kochi/zones-meta.json', 'utf8'))
const boundariesGeoJson = JSON.parse(fs.readFileSync('assets/maps/kerala.geojson', 'utf8'))
const settlements = JSON.parse(fs.readFileSync('assets/maps/settlements.json', 'utf8'))

// Decode real Terrarium z14 PNG tiles using Python Pillow helper (zero npm png packages needed!)
function decodePngToHeights(z, x, y) {
  const path = `assets/maps/kochi/dem_z14/${z}-${x}-${y}.png`
  if (!fs.existsSync(path)) return null
  const raw = execFileSync('python3', [
    '-c',
    `import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert('RGBA'); sys.stdout.buffer.write(im.tobytes())`,
    path,
  ], { maxBuffer: 2 ** 20 })
  return decodeTerrariumRGBA(new Uint8Array(raw))
}

const demTileCache = new Map()
const loadDem = (z, x, y) => {
  const k = `${z}/${x}/${y}`
  if (!demTileCache.has(k)) demTileCache.set(k, decodePngToHeights(z, x, y))
  return demTileCache.get(k)
}

console.log('=== GTA KERALA REAL-WORLD AUDIT (4 KOCHI REFERENCE ZONES) ===\n')

const zoneDataList = []
for (const zm of zonesMeta.zones) {
  const zt0 = Date.now()
  const frame = new GeoFrame(zm.center[0], zm.center[1], 14)
  const dem = new MultiZoomDEM(frame, { maxTiles: 16, zooms: [14] })
  for (const tm of zm.dem?.tiles || []) {
    const h = loadDem(tm.z, tm.x, tm.y)
    if (h) dem.setTile(tm.z, tm.x, tm.y, h)
  }
  const ground = (x, z) => dem.sample(x, z)
  const geo = (x, z) => frame.localToLatLon(x, z)

  // Load verified gzipped Kochi zone bundle
  const gzBuf = fs.readFileSync(zm.bundleFile)
  const bundle = JSON.parse(zlib.gunzipSync(gzBuf).toString('utf8'))

  // Load local OSM roads covering the zone bbox
  const [s, w, n, e] = zm.bbox
  const [lx0, lz0] = frame.latLonToLocal(n, w)
  const [lx1, lz1] = frame.latLonToLocal(s, e)
  const [tx0, ty0] = frame.localToTile(lx0, lz0, 14)
  const [tx1, ty1] = frame.localToTile(lx1, lz1, 14)
  const roads = []
  for (let tx = tx0; tx <= tx1; tx++) {
    for (let ty = ty0; ty <= ty1; ty++) {
      const [ox, oz, size] = frame.tileOriginLocal(tx, ty, 14)
      const list = await localRoads(tx, ty, ox, oz, size)
      if (list) for (const r of list) roads.push(bounds(r))
    }
  }

  const proj = projectZoneBundle(bundle, frame, Vector2)
  const waterBodies = []
  for (const wp of proj.water) {
    wp.waterLevel = computeWaterLevel(wp, ground)
    waterBodies.push(wp)
  }
  for (const ww of proj.waterways) {
    const wwW = ww.width || WATERWAY_WIDTHS[ww.kind] || 0
    if (wwW > 0 && ww.pts.length >= 2) {
      const ringArr = bufferPolylineToRing(ww.pts, wwW * 0.5)
      if (ringArr) {
        const obj = bounds({ type: 'water', kind: ww.kind, loops: [ringArr.map(([px, pz]) => new Vector2(px, pz))], w: 0, verified: true, isWaterway: true })
        obj.waterLevel = computeWaterLevel(obj, ground)
        waterBodies.push(obj)
      }
    }
  }

  // Exact same geometry cleaning pipeline as src/roam.js
  const validRaw = proj.buildings.map(b => validateFootprint(b)).filter(Boolean)
  const clip = corridor(roads)
  const clipped = []
  for (const b of validRaw) {
    for (const part of clip(b)) {
      const v = validateFootprint(part)
      if (v) clipped.push({ ...v, originalAttributes: b.originalAttributes, inferred: b.inferred, verified: b.verified, source: b.source, hasVerifiedHeight: b.hasVerifiedHeight })
    }
  }
  const dry = clipBuildingsAgainstWater(clipped, waterBodies)
  const finalBuildings = resolveBuildingOverlaps(dry)

  // Attach POIs to containing buildings (same spatial join as runtime)
  for (const p of proj.pois) {
    const host = finalBuildings.find(b => p.x >= b.x0 && p.x <= b.x1 && p.z >= b.z0 && p.z <= b.z1)
    if (host) {
      const grp = /school|college/.test(p.kind || '') ? 'Education'
        : /restaurant|cafe|bakery/.test(p.kind || '') ? 'Food'
          : /hospital|clinic|pharmacy/.test(p.kind || '') ? 'Health'
            : p.shop ? 'Shops' : 'Services'
      ;(host.places ??= []).push({ name: p.name, kind: p.kind, group: grp })
    }
  }

  // Classify Kerala zone-aware typology
  for (const b of finalBuildings) {
    b.typology = classifyZoneAndTypology(b, {
      zoneId: zm.id,
      zoneCharacter: zm.character,
      zones: proj.landuse,
      roads,
      nearWater: waterBodies.length > 0,
    })
  }

  zoneDataList.push({ zoneId: zm.id, name: zm.name, frame, ground, geo, roads, waterBodies, buildings: finalBuildings })
  console.log(`  [loaded] ${zm.id}: ${finalBuildings.length} blds, ${roads.length} roads, ${waterBodies.length} water (${Date.now() - zt0} ms)`)
}

const runners = [
  ['coordinates', () => validateCoordinates(zonesMeta)],
  ['terrain', () => validateTerrain(zonesMeta, loadDem)],
  ['building-footprints', () => validateBuildingFootprints(zoneDataList)],
  ['building-foundations', () => validateBuildingFoundations(zoneDataList)],
  ['building-collisions', () => validateBuildingCollisions(zoneDataList)],
  ['road-clearance', () => validateRoadClearance(zoneDataList)],
  ['waterways', () => validateWaterways(zoneDataList)],
  ['architecture', () => validateArchitecture(zoneDataList)],
  ['locality', () => validateLocality({ boundariesGeoJson, settlements, kochiZonesMeta: zonesMeta })],
]
const checks = []
for (const [name, fn] of runners) {
  const ct0 = Date.now()
  const res = fn()
  console.log(`  [check] ${name.padEnd(22)} ${res.passed ? 'PASS' : 'FAIL'} (${Date.now() - ct0} ms)`)
  checks.push(res)
}

const passedCount = checks.filter(c => c.passed).length
const report = {
  generatedAt: new Date().toISOString(),
  zonesAudited: zonesMeta.zones.map(z => z.id),
  summary: { totalChecks: checks.length, passed: passedCount, failed: checks.length - passedCount },
  checks,
}

fs.writeFileSync('docs/world-audit-report.json', JSON.stringify(report, null, 2))

for (const c of checks) {
  console.log(`${c.passed ? 'PASS' : 'FAIL'}  ${c.module.padEnd(22)} ${c.errors.length ? '-> ' + c.errors.join(' | ') : ''}`)
}
console.log(`\nSummary: ${passedCount}/${checks.length} audit modules passed. Report saved to docs/world-audit-report.json`)
if (passedCount < checks.length) process.exit(1)
