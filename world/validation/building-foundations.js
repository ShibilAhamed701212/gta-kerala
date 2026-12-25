// Building-ground contact & foundation plinth grounding validator.
import { footprintElevation } from '../../src/world-geometry.js'

export function validateBuildingFoundations(zoneDataList) {
  const errors = []
  const zones = []
  let totalFloating = 0, totalTerrainCuts = 0

  for (const zd of zoneDataList) {
    let floating = 0, terrainCuts = 0, maxSlope = 0
    for (const b of zd.buildings) {
      const elev = footprintElevation(b, zd.ground)
      if (elev.plinthBottom > elev.minY + 0.01) floating++
      if (elev.base < elev.maxY - 0.01 && elev.slope < 2.38) terrainCuts++
      if (elev.slope > maxSlope) maxSlope = elev.slope
    }
    if (floating > 0) errors.push(`${zd.zoneId}: ${floating} floating foundations`)
    if (terrainCuts > 0) errors.push(`${zd.zoneId}: ${terrainCuts} terrain-cutting bases`)
    totalFloating += floating
    totalTerrainCuts += terrainCuts
    zones.push({ zoneId: zd.zoneId, checked: zd.buildings.length, floating, terrainCuts, maxSlopeM: Number(maxSlope.toFixed(2)) })
  }

  return {
    module: 'building-foundations',
    passed: errors.length === 0,
    totals: { totalFloating, totalTerrainCuts },
    zones,
    errors,
  }
}
