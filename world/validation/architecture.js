// Architectural geometry integrity & inter-zone Kerala distinctness validator.
import { construct } from '../../src/architecture.js'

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

export function validateArchitecture(zoneDataList) {
  const errors = []
  const zones = []

  for (const zd of zoneDataList) {
    let missing = 0, badUV = 0, badSlots = 0, nonFinite = 0
    const stats = { total: 0, pitched: 0, flat: 0, byFamily: {} }

    for (const b of zd.buildings) {
      const batches = {
        wood: makeBatch(), walls: makeBatch(), masonry: makeBatch(), metal: makeBatch(),
        trim: makeBatch(), glass: makeBatch(), roof: makeBatch(), signs: makeBatch(),
      }
      const prevPitched = stats.pitched
      try {
        construct(b, batches, { ground: zd.ground, geo: zd.geo, clear: () => true, prop: () => {}, stats }, true)
      } catch (err) {
        nonFinite++
        errors.push(`${zd.zoneId} (${b.id}): ${err.message}`)
        continue
      }
      const thisPitched = stats.pitched > prevPitched
      if (batches.walls.n === 0 || batches.masonry.n === 0 || (thisPitched && batches.roof.n === 0)) missing++
      for (const bt of Object.values(batches)) if (bt.uv.length !== bt.n * 2) badUV++
      if (batches.masonry.slots.length !== batches.masonry.n) badSlots++
    }

    const total = Math.max(1, stats.total)
    const share = keys => keys.reduce((s, k) => s + (stats.byFamily[k] || 0), 0) / total
    const modernShare = share(['modern', 'modern_villa', 'flats'])
    const commercialShare = share(['shop', 'tea', 'bakery', 'market_hall', 'office', 'mall', 'kiosk', 'heritage_shophouse'])
    const heritageShare = share(['heritage_colonial', 'heritage_warehouse', 'heritage_shophouse', 'traditional', 'nalukettu', 'church', 'temple', 'mosque'])

    // Assert real inter-zone Kerala architectural distinctness
    if (zd.zoneId === 'panampilly_nagar' && modernShare < 0.50) {
      errors.push(`panampilly_nagar: expected >=50% modern/villa/flats, got ${(modernShare * 100).toFixed(1)}%`)
    }
    if (zd.zoneId === 'ernakulam_market' && commercialShare < 0.45) {
      errors.push(`ernakulam_market: expected >=45% commercial, got ${(commercialShare * 100).toFixed(1)}%`)
    }
    if (zd.zoneId === 'fort_kochi' && heritageShare < 0.55) {
      errors.push(`fort_kochi: expected >=55% heritage/traditional/institutional, got ${(heritageShare * 100).toFixed(1)}%`)
    }
    if (zd.zoneId === 'mattancherry' && heritageShare < 0.55) {
      errors.push(`mattancherry: expected >=55% heritage/traditional/shophouse, got ${(heritageShare * 100).toFixed(1)}%`)
    }
    if (missing > 0) errors.push(`${zd.zoneId}: ${missing} buildings missing required geometry components`)
    if (badUV > 0) errors.push(`${zd.zoneId}: ${badUV} UV length mismatches`)
    if (badSlots > 0) errors.push(`${zd.zoneId}: ${badSlots} masonry slot length mismatches`)

    zones.push({
      zoneId: zd.zoneId,
      buildings: stats.total,
      pitchedRoofs: stats.pitched,
      flatRoofs: stats.flat,
      modernSharePct: Number((modernShare * 100).toFixed(1)),
      commercialSharePct: Number((commercialShare * 100).toFixed(1)),
      heritageSharePct: Number((heritageShare * 100).toFixed(1)),
      missingComponents: missing,
      nonFinite,
      badUV,
      badSlots,
      byFamily: stats.byFamily,
    })
  }

  return {
    module: 'architecture',
    passed: errors.length === 0,
    zones,
    errors,
  }
}
