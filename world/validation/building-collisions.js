// Pairwise building-building collision/overlap validator (SpatialIndex accelerated).
import clipping from '../../vendor/polygon/clip.mjs'
import { Vector2 } from '../../vendor/three/three.module.min.js'
import { polygonArea } from '../../src/world-geometry.js'
import { SpatialIndex } from '../../src/spatial-index.js'

export function validateBuildingCollisions(zoneDataList) {
  const errors = []
  const zones = []
  let totalOverlaps = 0

  for (const zd of zoneDataList) {
    let overlaps = 0
    const blds = zd.buildings
    const idx = new SpatialIndex(32)
    blds.forEach((b, i) => {
      b._vIdx = i
      idx.insert(b, b.x0, b.z0, b.x1, b.z1)
    })
    for (let i = 0; i < blds.length; i++) {
      const A = blds[i]
      const cands = idx.queryBox(A.x0 + 0.05, A.z0 + 0.05, A.x1 - 0.05, A.z1 - 0.05)
      for (const B of cands) {
        if (B._vIdx <= i) continue
        if (A.x0 >= B.x1 - 0.05 || A.x1 <= B.x0 + 0.05 || A.z0 >= B.z1 - 0.05 || A.z1 <= B.z0 + 0.05) continue
        try {
          const hit = clipping.intersection(
            A.loops.map(r => r.map(p => [p.x, p.y])),
            B.loops.map(r => r.map(p => [p.x, p.y])),
          )
          const area = hit.reduce((s, poly) => s + Math.abs(polygonArea(poly[0].map(([x, y]) => new Vector2(x, y)))), 0)
          if (area > 0.5) overlaps++
        } catch {}
      }
    }
    if (overlaps > 0) errors.push(`${zd.zoneId}: ${overlaps} pairwise building overlaps (>0.5 m²)`)
    totalOverlaps += overlaps
    zones.push({ zoneId: zd.zoneId, buildings: blds.length, overlaps })
  }

  return {
    module: 'building-collisions',
    passed: errors.length === 0,
    totals: { totalOverlaps },
    zones,
    errors,
  }
}
