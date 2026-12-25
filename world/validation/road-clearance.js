// Building-to-road carriageway clearance validator (SpatialIndex accelerated).
import { SpatialIndex } from '../../src/spatial-index.js'

const { max, min, hypot, ceil } = Math

function hitsRoad(p, nearbyRoads) {
  for (const r of nearbyRoads) {
    const hw = r.w * 0.5
    if (p.x < r.x0 - hw || p.x > r.x1 + hw || p.y < r.z0 - hw || p.y > r.z1 + hw) continue
    const pts = r.loops[0]
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i]
      const dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy
      if (l2 < 1e-4) continue
      const t = max(0, min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / l2))
      if (hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy)) < hw - 0.05) return true
    }
  }
  return false
}

export function validateRoadClearance(zoneDataList) {
  const errors = []
  const zones = []
  let totalHits = 0

  for (const zd of zoneDataList) {
    const roadIdx = new SpatialIndex(32)
    for (const r of zd.roads) {
      const hw = r.w * 0.5
      roadIdx.insert(r, r.x0 - hw, r.z0 - hw, r.x1 + hw, r.z1 + hw)
    }
    let roadHits = 0
    for (const b of zd.buildings) {
      const nearbyRoads = roadIdx.queryBox(b.x0, b.z0, b.x1, b.z1)
      if (!nearbyRoads.length) continue
      let hit = false
      for (const ring of b.loops) {
        for (let i = 1; i < ring.length && !hit; i++) {
          const a = ring[i - 1], c = ring[i], n = max(1, ceil(a.distanceTo(c)))
          for (let t = 0; t <= n; t++) {
            const p = { x: a.x + (c.x - a.x) * (t / n), y: a.y + (c.y - a.y) * (t / n) }
            if (hitsRoad(p, nearbyRoads)) { hit = true; break }
          }
        }
      }
      if (hit) roadHits++
    }
    if (roadHits > 0) errors.push(`${zd.zoneId}: ${roadHits} building edges intersect mapped road carriageways`)
    totalHits += roadHits
    zones.push({ zoneId: zd.zoneId, roadsChecked: zd.roads.length, buildingsChecked: zd.buildings.length, roadIntersections: roadHits })
  }

  return {
    module: 'road-clearance',
    passed: errors.length === 0,
    totals: { totalRoadIntersections: totalHits },
    zones,
    errors,
  }
}
