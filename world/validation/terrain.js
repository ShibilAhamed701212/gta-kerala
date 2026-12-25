// Real DEM elevation, terrain normal, slope & coastal sanity validator.
import { GeoFrame } from '../../src/geo-coords.js'
import { MultiZoomDEM } from '../../src/terrain-hydro.js'

export function validateTerrain(zonesMeta, loadDemTileRGBA) {
  const zones = zonesMeta?.zones || []
  const errors = []
  const results = []

  for (const z of zones) {
    const [lat, lon] = z.center
    const frame = new GeoFrame(lat, lon, 14)
    const dem = new MultiZoomDEM(frame, { maxTiles: 16, zooms: [14] })
    const loadedTiles = []

    for (const tm of z.dem?.tiles || []) {
      const heights = loadDemTileRGBA(tm.z, tm.x, tm.y)
      if (heights) {
        dem.setTile(tm.z, tm.x, tm.y, heights)
        loadedTiles.push(`${tm.z}/${tm.x}/${tm.y}`)
      }
    }

    let minY = Infinity, maxY = -Infinity, sumY = 0, count = 0
    let maxSlope = 0, badNormals = 0

    for (let dx = -350; dx <= 350; dx += 50) {
      for (let dz = -350; dz <= 350; dz += 50) {
        const y = dem.sample(dx, dz)
        if (!Number.isFinite(y)) { errors.push(`${z.id}: non-finite elevation at (${dx},${dz})`); continue }
        minY = Math.min(minY, y)
        maxY = Math.max(maxY, y)
        sumY += y
        count++
        const [nx, ny, nz] = dem.normal(dx, dz, 2.0)
        const nLen = Math.hypot(nx, ny, nz)
        if (Math.abs(nLen - 1) > 1e-3 || ny <= 0) badNormals++
        const sl = dem.slope(dx, dz, 2.0)
        if (sl > maxSlope) maxSlope = sl
      }
    }

    const meanY = count ? sumY / count : 0
    // Kochi coastal sanity check: median elevation should be in [0, 30] m ASL
    if (meanY < -1 || meanY > 35) errors.push(`${z.id}: unexpected Kochi elevation mean ${meanY.toFixed(2)} m`)
    if (badNormals > 0) errors.push(`${z.id}: ${badNormals} invalid terrain normals`)
    if (!loadedTiles.length) errors.push(`${z.id}: no Terrarium z14 DEM tiles decoded`)

    results.push({
      zoneId: z.id,
      tilesLoaded: loadedTiles.length,
      minM: Number(minY.toFixed(2)),
      meanM: Number(meanY.toFixed(2)),
      maxM: Number(maxY.toFixed(2)),
      maxSlope: Number(maxSlope.toFixed(3)),
      badNormals,
    })
  }

  return {
    module: 'terrain',
    passed: errors.length === 0,
    zones: results,
    errors,
  }
}
