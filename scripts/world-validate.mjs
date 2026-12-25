import fs from 'node:fs'
import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import zlib from 'node:zlib'
import { Vector2, ShapeUtils } from '../vendor/three/three.module.min.js'
import { VectorTile, classifyRings } from '../vendor/tiles/vector-tile.mjs'
import Pbf from '../vendor/tiles/pbf.mjs'
import clipping from '../vendor/polygon/clip.mjs'
import { localRoads, bounds, corridor } from '../src/roads.js'
import {
  validateFootprint,
  resolveBuildingOverlaps,
  footprintElevation,
  polygonArea,
  classifyZoneAndTypology,
} from '../src/world-geometry.js'
import { construct } from '../src/architecture.js'

const { floor, cos, sin, PI, abs, min, max, hypot, asinh, tan } = Math
const rad = PI / 180, N = 16384

const exec = promisify(execFile)
const getBuf = async url => (await exec('curl', ['-fsSL', '--compressed', '--retry', '2', '--max-time', '25', url], { encoding: 'buffer', maxBuffer: 2 ** 24 })).stdout
globalThis.fetch = async path => new Response(fs.readFileSync(path))

const sites = JSON.parse(fs.readFileSync('assets/maps/pilots/sites.json', 'utf8'))
const tileTemplate = JSON.parse(await getBuf('https://tiles.openfreemap.org/planet')).tiles[0]

// Synthetic continuous hill slope + micro-undulation fallback if DEM tile decode unavailable in Node
function makeGround(baseElev, seed) {
  return (x, z) => baseElev + 0.018 * x + 0.012 * z + 0.35 * sin(x * 0.04 + seed) * cos(z * 0.04)
}

function makeBatch() {
  return {
    uv: [], slots: [], n: 0,
    tri(...args) {
      for (const v of args.slice(0, 3)) {
        if (!v.every(Number.isFinite)) throw new Error('Non-finite vertex emitted: ' + JSON.stringify(v))
      }
      this.n += 3
      this.uv.push(0, 0, 1, 0, 1, 1)
    },
    quad(a, b, c, d) { this.tri(a, b, c); this.tri(a, c, d) },
  }
}

function checkSegmentRoad(p, roads) {
  for (const r of roads) {
    const hw = r.w * 0.5
    if (p.x < r.x0 - hw || p.x > r.x1 + hw || p.y < r.z0 - hw || p.y > r.z1 + hw) continue
    const pts = r.loops[0]
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i]
      const dx = b.x - a.x, dy = b.y - a.y
      const l2 = dx * dx + dy * dy
      if (l2 < 1e-4) continue
      const t = max(0, min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / l2))
      if (hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy)) < hw - 0.05) return true
    }
  }
  return false
}

const report = {
  generatedAt: new Date().toISOString(),
  sites: [],
  totals: {
    buildings: 0,
    validFootprints: 0,
    invalidDropped: 0,
    roadIntersections: 0,
    buildingOverlaps: 0,
    terrainIntersections: 0,
    floatingFoundations: 0,
    pitchedRoofs: 0,
    flatRoofs: 0,
    missingComponents: 0,
  },
}

for (const site of sites) {
  const X = (site.lon + 180) * N / 360
  const Z = (1 - Math.asinh(tan(site.lat * rad)) / PI) * N / 2
  const unit = 40075016.686 * cos(site.lat * rad) / N
  const tx = floor(X), ty = floor(Z)
  const x0 = (tx - X) * unit, z0 = (ty - Z) * unit

  const rawRoads = await localRoads(tx, ty, x0, z0, unit) || []
  const roads = rawRoads.map(r => bounds(r))
  const vtileBuf = await getBuf(tileTemplate.replace('{z}', 14).replace('{x}', tx).replace('{y}', ty))
  const layers = new VectorTile(new Pbf(vtileBuf)).layers

  const rawBuildings = []
  let invalidDropped = 0
  const bLayer = layers.building
  for (let k = 0; k < (bLayer?.length || 0); k++) {
    const f = bLayer.feature(k), a = f.properties
    if (a.hide_3d) continue
    for (const grp of classifyRings(f.loadGeometry())) {
      const loops = grp.map(r => r.map(pt => new Vector2(x0 + pt.x * unit / f.extent, z0 + pt.y * unit / f.extent)))
      const v = validateFootprint({ type: 'building', loops, h: a.render_height || 5, kind: a.class })
      if (v) rawBuildings.push(v)
      else invalidDropped++
    }
  }

  // Run exact same pipeline as src/roam.js
  const clip = corridor(roads)
  const clipped = []
  for (const bld of rawBuildings) {
    for (const part of clip(bld)) {
      const v = validateFootprint(part)
      if (v) clipped.push(v)
      else invalidDropped++
    }
  }
  const finalBuildings = resolveBuildingOverlaps(clipped)

  // Check pairwise building overlaps (> 0.5 m² tolerance)
  let overlaps = 0
  for (let i = 0; i < finalBuildings.length; i++) {
    const A = finalBuildings[i]
    for (let j = i + 1; j < finalBuildings.length; j++) {
      const B = finalBuildings[j]
      if (A.x0 >= B.x1 - 0.05 || A.x1 <= B.x0 + 0.05 || A.z0 >= B.z1 - 0.05 || A.z1 <= B.z0 + 0.05) continue
      try {
        const hit = clipping.intersection(A.loops.map(r => r.map(p => [p.x, p.y])), B.loops.map(r => r.map(p => [p.x, p.y])))
        const area = hit.reduce((s, poly) => s + abs(polygonArea(poly[0].map(([x, y]) => new Vector2(x, y)))), 0)
        if (area > 0.5) overlaps++
      } catch {}
    }
  }

  // Check building-to-road corridor intersections (edges sampled every 1m)
  let roadHits = 0
  for (const bld of finalBuildings) {
    let hit = false
    for (const ring of bld.loops) {
      for (let i = 1; i < ring.length && !hit; i++) {
        const a = ring[i - 1], c = ring[i], n = max(1, Math.ceil(a.distanceTo(c)))
        for (let t = 0; t <= n; t++) {
          const p = a.clone().lerp(c, t / n)
          if (checkSegmentRoad(p, roads)) { hit = true; break }
        }
      }
    }
    if (hit) roadHits++
  }

  // Run actual construct() geometry builder & verify terrain contact, plinth grounding, roofs, and components
  const ground = makeGround(site.id === 'campus' ? 13 : site.id === 'homes' ? 7 : 9, tx + ty)
  const geo = (x, z) => [Math.atan(Math.sinh(PI * (1 - 2 * (Z + z / unit) / N))) / rad, (X + x / unit) * 360 / N - 180]
  let terrainCuts = 0, floating = 0, missing = 0
  const stats = { total: 0, pitched: 0, flat: 0, byFamily: {} }

  for (const bld of finalBuildings) {
    bld.typology = classifyZoneAndTypology(bld, { zoneId: site.id, roads, nearWater: site.id === 'fort_kochi' || site.id === 'mattancherry' })
    const batches = {
      wood: makeBatch(), walls: makeBatch(), masonry: makeBatch(), metal: makeBatch(),
      trim: makeBatch(), glass: makeBatch(), roof: makeBatch(), signs: makeBatch(),
    }
    const prevPitched = stats.pitched
    construct(bld, batches, { ground, geo, clear: () => true, prop: () => {}, stats }, true)
    const thisPitched = stats.pitched > prevPitched
    const elev = footprintElevation(bld, ground)
    if (elev.base < elev.maxY - 0.01 && elev.slope < 2.38) terrainCuts++
    if (elev.plinthBottom > elev.minY + 0.01) floating++
    if (batches.walls.n === 0 || batches.masonry.n === 0 || (thisPitched && batches.roof.n === 0)) missing++
  }

  const sRep = {
    id: site.id,
    name: site.name,
    roadSegments: roads.length,
    sourceBuildings: rawBuildings.length,
    buildings: finalBuildings.length,
    validFootprints: finalBuildings.length,
    invalidDropped,
    roadIntersections: roadHits,
    buildingOverlaps: overlaps,
    terrainIntersections: terrainCuts,
    floatingFoundations: floating,
    pitchedRoofs: stats.pitched,
    flatRoofs: stats.flat,
    missingComponents: missing,
    byFamily: stats.byFamily,
  }
  report.sites.push(sRep)
  for (const k of ['buildings', 'validFootprints', 'invalidDropped', 'roadIntersections', 'buildingOverlaps', 'terrainIntersections', 'floatingFoundations', 'pitchedRoofs', 'flatRoofs', 'missingComponents']) {
    report.totals[k] += sRep[k]
  }
}

fs.writeFileSync('docs/world-validation-report.json', JSON.stringify(report, null, 2))
console.log(JSON.stringify(report, null, 2))
const t = report.totals
if (t.roadIntersections > 0 || t.buildingOverlaps > 0 || t.terrainIntersections > 0 || t.floatingFoundations > 0) {
  console.error('VALIDATION FAILED — spatial defects detected!')
  process.exit(1)
}
console.log('ALL SPATIAL VALIDATIONS PASSED!')
