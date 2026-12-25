// Building footprint validity, multipolygon/courtyard preservation & provenance validator.
import { isSimpleRing, polygonArea } from '../../src/world-geometry.js'

export function validateBuildingFootprints(zoneDataList) {
  const errors = []
  const zones = []
  let totalVerified = 0, totalWithHoles = 0, totalNonRect = 0, totalInvalid = 0

  for (const zd of zoneDataList) {
    let invalid = 0, nonRect = 0, withHoles = 0, missingProv = 0, verifiedHeight = 0, inferredCount = 0
    for (const b of zd.buildings) {
      const outer = b.loops?.[0]
      if (!outer || outer.length < 4 || !isSimpleRing(outer) || Math.abs(polygonArea(outer)) < 5) {
        invalid++
        continue
      }
      if (outer.length > 5) nonRect++
      if (b.loops.length > 1) withHoles++
      if (!b.id || !b.source || b.verified !== true || !b.originalAttributes) missingProv++
      if (b.hasVerifiedHeight) verifiedHeight++
      if (b.inferred) inferredCount++
    }
    if (invalid > 0) errors.push(`${zd.zoneId}: ${invalid} invalid final building footprints`)
    if (missingProv > 0) errors.push(`${zd.zoneId}: ${missingProv} buildings missing provenance metadata`)
    totalVerified += zd.buildings.length
    totalWithHoles += withHoles
    totalNonRect += nonRect
    totalInvalid += invalid
    zones.push({
      zoneId: zd.zoneId,
      buildings: zd.buildings.length,
      nonRectangularFootprints: nonRect,
      courtyardMultipolygons: withHoles,
      verifiedHeightCount: verifiedHeight,
      inferredAttrCount: inferredCount,
      invalidCount: invalid,
      missingProvenance: missingProv,
    })
  }

  return {
    module: 'building-footprints',
    passed: errors.length === 0,
    totals: { totalVerified, totalNonRect, totalWithHoles, totalInvalid },
    zones,
    errors,
  }
}
