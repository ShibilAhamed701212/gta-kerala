// Waterway consistency & building-submersion validator.
// Uses fast point-in-polygon pre-filter so multi-thousand-vertex harbor/backwater polygons validate cleanly in ms.
import { pointInWaterLoops } from '../../src/terrain-hydro.js'

export function validateWaterways(zoneDataList) {
  const errors = []
  const zones = []
  let totalSubmerged = 0

  for (const zd of zoneDataList) {
    let submerged = 0
    const badLevels = []
    for (const w of zd.waterBodies) {
      if (!Number.isFinite(w.waterLevel)) badLevels.push(w.id || 'unnamed')
    }
    for (const b of zd.buildings) {
      const outer = b.loops?.[0]
      if (!outer || !outer.length) continue
      let hitSub = false
      for (const w of zd.waterBodies) {
        if (w.kind === 'coastline') continue
        if (w.x0 > b.x1 || w.x1 < b.x0 || w.z0 > b.z1 || w.z1 < b.z0) continue
        if (!w.loops?.[0]) continue
        const cx = (b.x0 + b.x1) * 0.5, cz = (b.z0 + b.z1) * 0.5
        if (!pointInWaterLoops(cx, cz, w.loops)) continue
        let inCount = 1
        const total = outer.length
        for (let i = 0; i < outer.length - 1; i++) {
          if (pointInWaterLoops(outer[i].x, outer[i].y, w.loops)) inCount++
        }
        if (inCount / total > 0.65) { hitSub = true; break }
      }
      if (hitSub) submerged++
    }
    if (submerged > 0) errors.push(`${zd.zoneId}: ${submerged} buildings predominantly submerged in water`)
    if (badLevels.length > 0) errors.push(`${zd.zoneId}: ${badLevels.length} invalid water levels`)
    totalSubmerged += submerged
    zones.push({ zoneId: zd.zoneId, waterBodies: zd.waterBodies.length, submergedBuildings: submerged, badLevels: badLevels.length })
  }

  return {
    module: 'waterways',
    passed: errors.length === 0,
    totals: { totalSubmerged },
    zones,
    errors,
  }
}
