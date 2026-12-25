// Coordinate transformation, Mercator round-trip & tile-boundary seam validator.
import {
  GeoFrame,
  latLonToMercator,
  mercatorToLatLon,
  latLonToTileFloat,
  tileToLatLon,
  haversineMeters,
  checkTileSeamContinuity,
} from '../../src/geo-coords.js'

export function validateCoordinates(zonesMeta) {
  const zones = zonesMeta?.zones || []
  const errors = []
  let maxRoundTripM = 0
  let maxMercatorErrM = 0
  let maxTileSeamErrM = 0

  for (const z of zones) {
    const [lat, lon] = z.center
    // 1. WGS84 <-> EPSG:3857 round-trip
    const [mx, my] = latLonToMercator(lat, lon)
    const [rlat, rlon] = mercatorToLatLon(mx, my)
    const mErr = haversineMeters(lat, lon, rlat, rlon)
    if (mErr > maxMercatorErrM) maxMercatorErrM = mErr
    if (mErr > 0.001) errors.push(`${z.id}: Mercator round-trip error ${mErr.toFixed(6)} m`)

    // 2. Tile float round-trip
    for (const zoom of [11, 12, 14]) {
      const [tx, ty] = latLonToTileFloat(lat, lon, zoom)
      const [tlat, tlon] = tileToLatLon(tx, ty, zoom)
      const tErr = haversineMeters(lat, lon, tlat, tlon)
      if (tErr > maxRoundTripM) maxRoundTripM = tErr
      if (tErr > 0.001) errors.push(`${z.id} z${zoom}: tile round-trip error ${tErr.toFixed(6)} m`)
    }

    // 3. GeoFrame local metres <-> WGS84 round-trip across offsets
    const frame = new GeoFrame(lat, lon, 14)
    for (const [dx, dz] of [[0, 0], [250, -340], [-780, 620], [1150, 1150]]) {
      const [glat, glon] = frame.localToLatLon(dx, dz)
      const [lx, lz] = frame.latLonToLocal(glat, glon)
      const err = Math.hypot(lx - dx, lz - dz)
      if (err > maxRoundTripM) maxRoundTripM = err
      if (err > 0.001) errors.push(`${z.id}: GeoFrame round-trip error ${err.toFixed(6)} m at (${dx},${dz})`)
    }

    // 4. Tile boundary seam continuity
    const [tx, ty] = frame.localToTile(0, 0, 14)
    const seamErr = checkTileSeamContinuity(frame, tx, ty, 14)
    if (seamErr > maxTileSeamErrM) maxTileSeamErrM = seamErr
    if (seamErr > 1e-6) errors.push(`${z.id}: tile seam discontinuity ${seamErr} m`)
  }

  return {
    module: 'coordinates',
    passed: errors.length === 0,
    zonesChecked: zones.length,
    maxMercatorErrM: Number(maxMercatorErrM.toExponential(3)),
    maxRoundTripM: Number(maxRoundTripM.toExponential(3)),
    maxTileSeamErrM: Number(maxTileSeamErrM.toExponential(3)),
    errors,
  }
}
