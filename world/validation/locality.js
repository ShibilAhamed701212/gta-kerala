// Locality, district, taluk & Kochi zone resolution validator.
import { createLocalityResolver } from '../../src/locality-resolver.js'

const DISTRICT_HUBS = [
  ['Thiruvananthapuram', 8.4900, 76.9500],
  ['Kollam', 8.8860, 76.5910],
  ['Pathanamthitta', 9.2650, 76.7860],
  ['Alappuzha', 9.4981, 76.3388],
  ['Kottayam', 9.5910, 76.5220],
  ['Idukki', 9.8958, 76.7185],
  ['Ernakulam', 9.9780, 76.2810],
  ['Thrissur', 10.5240, 76.2145],
  ['Palakkad', 10.7720, 76.6550],
  ['Malappuram', 11.0430, 76.0700],
  ['Kozhikode', 11.2530, 75.7800],
  ['Wayanad', 11.6100, 76.0830],
  ['Kannur', 11.8745, 75.3715],
  ['Kasaragod', 12.5010, 74.9910],
]

export function validateLocality({ boundariesGeoJson, settlements, kochiZonesMeta }) {
  const resolver = createLocalityResolver({
    boundariesGeoJson,
    settlements,
    kochiZones: kochiZonesMeta?.zones || [],
  })
  const errors = []
  const zoneResults = []
  const hubResults = []

  for (const z of kochiZonesMeta?.zones || []) {
    const res = resolver.resolve(z.center[0], z.center[1])
    const ok = res.inKerala && res.district === z.district && res.zoneId === z.id && res.displayTitle === z.name
    if (!ok) errors.push(`Zone ${z.id} resolved incorrectly: ${JSON.stringify(res)}`)
    zoneResults.push({ zoneId: z.id, expected: z.name, resolved: res.displayTitle, district: res.district, taluk: res.taluk, ok })
  }

  for (const [expectedDist, lat, lon] of DISTRICT_HUBS) {
    const res = resolver.resolve(lat, lon)
    const ok = res.inKerala && res.district === expectedDist
    if (!ok) errors.push(`District hub ${expectedDist} resolved as ${res.district} (inKerala=${res.inKerala})`)
    hubResults.push({ expectedDist, resolvedDist: res.district, taluk: res.taluk, locality: res.locality, ok })
  }

  // Negative check: point in Arabian Sea must not claim Kerala land district
  const sea = resolver.resolve(9.96, 75.50)
  if (sea.inKerala) errors.push(`Arabian Sea point falsely resolved as inKerala: ${JSON.stringify(sea)}`)

  return {
    module: 'locality',
    passed: errors.length === 0,
    kochiZonesChecked: zoneResults.length,
    districtHubsChecked: hubResults.length,
    zoneResults,
    hubResults,
    errors,
  }
}
