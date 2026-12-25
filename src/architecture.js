import * as T from '../vendor/three/three.module.min.js'
import { footprintElevation, decomposeFootprintWings, isConvexRing } from './world-geometry.js'
import { buildInferredParcel } from './parcels.js'

const { min, max, hypot, abs, cos, sin, PI, floor, ceil } = Math

// 24-slot high-contrast bilingual Kerala commercial signboard atlas
const SIGN_DEFS = [
  { bg: '#5a2216', fg: '#fff3d4', br: '#e1bc79', ml: 'ചായക്കട', en: 'TEA STALL' },
  { bg: '#0f5c4a', fg: '#f4fffb', br: '#bfe9dc', ml: 'മരുന്നുകട', en: 'PHARMACY' },
  { bg: '#6e2128', fg: '#fff1d6', br: '#e7c17a', ml: 'ജനത സ്റ്റോർ', en: 'GROCERIES' },
  { bg: '#d49a1a', fg: '#23160a', br: '#6d410b', ml: 'സുഗന്ധദ്രവ്യങ്ങൾ', en: 'SPICES & TRADING' },
  { bg: '#7d2f18', fg: '#ffefd0', br: '#e6c177', ml: 'ബേക്കറി', en: 'BAKERY & CAFE' },
  { bg: '#1e3e6b', fg: '#eef5ff', br: '#d7be7e', ml: 'ടെക്സ്റ്റൈൽസ്', en: 'SILKS & TEXTILES' },
  { bg: '#1c2c38', fg: '#fef2d6', br: '#6bb0c9', ml: 'ഇലക്ട്രോണിക്സ്', en: 'ELECTRONICS' },
  { bg: '#8c3119', fg: '#fff4dc', br: '#f0c97e', ml: 'ഭക്ഷണശാല', en: 'RESTAURANT' },
  { bg: '#224739', fg: '#fff0cf', br: '#d9b574', ml: 'മലബാർ കഫേ', en: 'MALABAR CAFE' },
  { bg: '#453429', fg: '#ffefd2', br: '#cfb07a', ml: 'ഹാർഡ്‌വെയർ', en: 'HARDWARE' },
  { bg: '#611926', fg: '#ffe79e', br: '#e7c365', ml: 'ജ്വല്ലറി', en: 'JEWELLERS' },
  { bg: '#28455c', fg: '#f4f8fc', br: '#c8d6e0', ml: 'ബുക്ക് സ്റ്റാൾ', en: 'BOOK STALL' },
  { bg: '#144b57', fg: '#f2fcff', br: '#9ad3dc', ml: 'മത്സ്യ മാർക്കറ്റ്', en: 'FISH & FRESH' },
  { bg: '#1b634b', fg: '#ffffff', br: '#c7edd9', ml: 'മെഡിക്കൽസ്', en: 'MEDICALS' },
  { bg: '#a3441b', fg: '#fff5e0', br: '#f3d089', ml: 'സൂപ്പർമാർക്കറ്റ്', en: 'SUPERMARKET' },
  { bg: '#324861', fg: '#fff3da', br: '#d5b97d', ml: 'സ്റ്റേഷനറി', en: 'STATIONERY' },
  { bg: '#3e291d', fg: '#ffe9be', br: '#d9aa61', ml: 'പുരാവസ്തുക്കൾ', en: 'ANTIQUES & CRAFTS' },
  { bg: '#2c4c57', fg: '#f2fbff', br: '#d8b775', ml: 'കശ്മീരി ആർട്സ്', en: 'HERITAGE ART' },
  { bg: '#5a3922', fg: '#fff4da', br: '#e0bc78', ml: 'തേയില & സുഗന്ധം', en: 'TEA & PEPPER' },
  { bg: '#70201f', fg: '#fff4df', br: '#f0c97e', ml: 'ഏലക്ക & കുരുമുളക്', en: 'SPICE GODOWN' },
  { bg: '#174e47', fg: '#f2fffa', br: '#9ce0cf', ml: 'മൊബൈൽ ഷോപ്പ്', en: 'MOBILE & CARE' },
  { bg: '#4e274f', fg: '#fff2ff', br: '#e1b5df', ml: 'ഫാഷൻ ഹൗസ്', en: 'BOUTIQUE' },
  { bg: '#1d405c', fg: '#eef7ff', br: '#aacce6', ml: 'ഹോംസ്റ്റേ', en: 'HERITAGE STAY' },
  { bg: '#693c16', fg: '#fff6de', br: '#f0ca7d', ml: 'പച്ചക്കറി മാർക്കറ്റ്', en: 'FRESH PRODUCE' },
]

export function architecturalMaterials(loader) {
  const map = n => { const t = loader.load('assets/textures/streets/' + n + '.jpg'); t.anisotropy = 4; return t }
  const arm = map('arm'), diff = map('Diffuse'); diff.colorSpace = T.SRGBColorSpace
  const masonry = new T.MeshStandardMaterial({
    map: diff, normalMap: map('nor_gl'), roughnessMap: arm, metalnessMap: arm,
    metalness: 0.92, roughness: 0.94, aoMap: arm, side: T.DoubleSide, vertexColors: true,
  })
  masonry.onBeforeCompile = s => {
    s.vertexShader = 'attribute float slot; varying float atlasIndex; varying vec2 tileUV;\n' +
      s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\n atlasIndex=slot;tileUV=uv;')
    s.fragmentShader = 'varying float atlasIndex; varying vec2 tileUV;\n' +
      s.fragmentShader.replace('#include <map_fragment>', `
        float k=floor(atlasIndex+.5);
        vec2 tile=(vec2(mod(k,4.),1.-floor(k/4.))+.016+.968*fract(tileUV))/vec2(4.,2.);
        #define vMapUv tile
        #define vAoMapUv tile
        #define vNormalMapUv tile
        #define vMetalnessMapUv tile
        #define vRoughnessMapUv tile
        #include <map_fragment>`)
  }
  const metal = new T.MeshStandardMaterial({ side: T.DoubleSide, vertexColors: true, metalness: 0.36, roughness: 0.52 })

  const sheet = document.createElement('canvas'); sheet.width = 1024; sheet.height = 3072
  const ctx = sheet.getContext('2d')
  SIGN_DEFS.forEach((s, i) => {
    const y0 = i * 128
    ctx.fillStyle = s.bg
    ctx.fillRect(0, y0, 1024, 128)
    ctx.strokeStyle = s.br
    ctx.lineWidth = 5
    ctx.strokeRect(10, y0 + 10, 1004, 108)
    ctx.textAlign = 'center'
    ctx.fillStyle = s.fg
    ctx.font = 'bold 42px "Noto Sans Malayalam", system-ui, sans-serif'
    ctx.fillText(s.ml, 512, y0 + 58, 920)
    ctx.font = 'bold 34px system-ui, sans-serif'
    ctx.fillText(s.en, 512, y0 + 102, 920)
  })
  const print = new T.CanvasTexture(sheet)
  print.colorSpace = T.SRGBColorSpace
  print.anisotropy = 4
  const signs = new T.MeshStandardMaterial({
    map: print, side: T.DoubleSide, roughness: 0.58,
    emissive: 0x16120c, emissiveMap: print, emissiveIntensity: 0.18,
  })
  return { masonry, metal, signs }
}

// Authentic weathered Kerala plaster palettes by architectural family
const HERITAGE_WALLS = [0xe8c468, 0xf2ebdc, 0x7da4bd, 0xd8a399, 0xe6dac1, 0xc3cfc3, 0xdfb88f, 0xeed9b9]
const COLONIAL_WALLS = [0xf3ead8, 0xe9be5d, 0xd99e8e, 0x89aac0, 0xf5f0e6, 0xdfb47e, 0xcdd8c8]
const MATTANCHERRY_WALLS = [0xe5cb9f, 0xd9a882, 0xcabca1, 0x86a0aa, 0xeddcc0, 0xd28b6b, 0xe6d2b5]
const MODERN_VILLA_WALLS = [0xf4f2ed, 0xe6e1d7, 0xdcd6cb, 0xebe6de, 0xf1ece3, 0xd4cfc7]
const MODERN_ACCENTS = [0x4b5156, 0x8c563a, 0x2e4c49, 0x625a52, 0x3b4856]
const RESIDENTIAL_WALLS = [0xf2ead9, 0xe6d6bc, 0xead8c8, 0xd7ded4, 0xf0e5d1, 0xdcb9a1, 0xe4dcc6]
const ROOF_TERRACOTTA = [0xd46a44, 0xc65b36, 0xb84e2e, 0xd9734a, 0xc05633]

// District-authentic statewide architectural palettes keyed by regional archetype
const REGIONAL_PALETTES = {
  malabar_laterite_coast: {
    walls: [0xefe5d6, 0xe6d2be, 0xd9b39d, 0xf4ece0, 0xdfb9a0, 0xe8d9c4],
    roofs: [0xb94c2c, 0xa84326, 0xc45332, 0x9f3f24],
    plinths: [0x9e4b36, 0x8c3f2e, 0xb35d42],
  },
  malabar_midland_town: {
    walls: [0xf1e9dc, 0xe8d9c5, 0xeddcc8, 0xdfd3c2, 0xe4ccb4, 0xf5efe6],
    roofs: [0xb94c2c, 0xaa472a, 0xc25736, 0x9c4128],
    plinths: [0x9e4b36, 0x8c3f2e, 0xb35d42],
  },
  western_ghats_highland: {
    walls: [0xe6e0d2, 0xd5cfc2, 0xc7c2b6, 0xede8dc, 0xdad3c4],
    roofs: [0x2f5241, 0x4a555e, 0x8c4a32, 0x3b4e43],
    plinths: [0x706c64, 0x625f58, 0x7d766b],
  },
  foothill_plantation: {
    walls: [0xe9e2d4, 0xdcd4c4, 0xcfc8b9, 0xf0eadf, 0xe1d5c1],
    roofs: [0x8c4a32, 0x4a555e, 0x2f5241, 0xa64e32],
    plinths: [0x7a6a5e, 0x8b5742, 0x6d6962],
  },
  palakkad_plains: {
    walls: [0xebd5a7, 0xe8c488, 0xf2e6cc, 0xdcb58a, 0xead4ad],
    roofs: [0xc65b36, 0xb84e2e, 0xd0683e, 0xaa4929],
    plinths: [0x9c6e4b, 0x8e6447, 0xa87752],
  },
  thrissur_cultural: {
    walls: [0xebd5a7, 0xf2e6cc, 0xe8c488, 0xe6d4b3, 0xf0e1c4],
    roofs: [0xc65b36, 0xb84e2e, 0xd46a44, 0xa9482a],
    plinths: [0x9f5d42, 0x8f6b53, 0xa65b41],
  },
  backwater_lowland: {
    walls: [0xf3f5f2, 0xddeae6, 0xd8e6ee, 0xf4ebd9, 0xe8f0ec],
    roofs: [0x9e3f28, 0xb24a2e, 0x8f3a24, 0xba5334],
    plinths: [0x7e7a72, 0x8a6d5c, 0x737069],
  },
  central_travancore_villa: {
    walls: [0xf5f3ee, 0xe3dfd6, 0xd6d2c9, 0xefece6, 0xdbd6cd],
    roofs: [0x4c5358, 0x9b4d35, 0x5c534c, 0xb35235],
    plinths: [0x7c766e, 0x6f6a63, 0x888178],
  },
  travancore_heritage_capital: {
    walls: [0xf5ecd6, 0xe8c98a, 0xd99679, 0xf0e4c8, 0xebd0a3],
    roofs: [0xb94c2c, 0xc95a35, 0xa84326, 0xd1653c],
    plinths: [0x9a5c44, 0x8d6c58, 0xa6644a],
  },
}
const SHOP_BAY_KINDS = ['tea', 'pharmacy', 'grocery', 'spices', 'textiles', 'bakery', 'restaurant', 'electronics']
const HERITAGE_SHOP_SLOTS = [16, 17, 18, 19, 3, 22, 0, 11]

const KNOWN_TYPOLOGIES = new Set([
  'traditional', 'nalukettu', 'modern', 'modern_villa', 'flats', 'shop', 'mall', 'tea', 'bakery',
  'market_hall', 'lodge', 'office', 'school', 'clinic', 'gov_office', 'community', 'temple',
  'church', 'mosque', 'warehouse', 'heritage_warehouse', 'heritage_colonial', 'heritage_shophouse',
  'terminal', 'fuel', 'kiosk',
])

export function family(o, seed) {
  if (o.typology && KNOWN_TYPOLOGIES.has(o.typology)) return o.typology
  const p = o.places?.[0], k = (p?.kind || o.kind || o.building || '').toLowerCase()
  if (/fuel|petrol/.test(k)) return 'fuel'
  if (/bus_station|terminal/.test(k)) return 'terminal'
  if (/church|cathedral|chapel/.test(k)) return 'church'
  if (/mosque/.test(k)) return 'mosque'
  if (/temple|shrine/.test(k)) return 'temple'
  if (/religio|worship|community/.test(k)) return 'community'
  if (/warehouse|industrial|factory|shed/.test(k)) return 'warehouse'
  if (/mall|department_store|supermarket/.test(k)) return 'mall'
  if (/office|bank/.test(k)) return 'office'
  const f = {
    Education: 'school',
    Food: 'tea',
    Health: 'clinic',
    Stay: 'lodge',
    Services: 'office',
    Shops: max(o.x1 - o.x0, o.z1 - o.z0) < 8 ? 'kiosk' : 'shop',
  }[p?.group]
  if (!p && o.area === 'industrial') return 'warehouse'
  if (!p && o.typology === 'institutional') return 'school'
  if (!p && (o.market || o.typology === 'commercial' || o.area === 'retail' || o.area === 'commercial') && seed % 6 !== 4) {
    return o.h > 11.5 ? 'office' : seed % 4 === 1 ? 'tea' : 'shop'
  }
  return f || (o.h >= 9.5 ? 'flats' : o.typology === 'coastal' ? 'traditional' : seed % 3 === 1 ? 'modern' : 'traditional')
}

// Local metre-space coordinate frame along edge A -> B. Positive z points outdoors.
export function facade(A, B, b) {
  const L = A.distanceTo(B)
  const ux = (B.x - A.x) / (L || 1), uz = (B.y - A.y) / (L || 1)
  const v = (x, y, z) => [A.x + x * ux + uz * z, y, A.y + x * uz - ux * z]

  function face(m, a, c, d, e, color, w, h, slot = 2) {
    const batch = b[m]
    if (!batch) return
    batch.quad(a, c, d, e, color)
    const uv = batch.uv
    uv.splice(uv.length - 12, 12, 0, 0, w, 0, w, h, 0, 0, w, h, 0, h)
    if (m === 'masonry') (batch.slots ??= []).push(slot, slot, slot, slot, slot, slot)
  }

  function panel(m, l, r, y, t, z, color, slot = 2) {
    if (r - l < 0.001 || t - y < 0.001) return
    const scale = m === 'glass' ? 1 : m === 'masonry' ? 2.25 : 3
    face(m, v(l, y, z), v(r, y, z), v(r, t, z), v(l, t, z), color,
      m === 'glass' ? 1 : (r - l) / scale,
      m === 'glass' ? 1 : (t - y) / scale, slot)
  }

  function box(m, l, r, y, t, a, z, color, slot = 2) {
    if (r - l < 0.001 || t - y < 0.001 || z - a < 0.001) return
    panel(m, l, r, y, t, z, color, slot)
    const w = (r - l) / 2, h = (t - y) / 2, d = (z - a) / 2
    for (const x of [l, r]) face(m, v(x, y, a), v(x, y, z), v(x, t, z), v(x, t, a), color, d, h, slot)
    for (const Y of [y, t]) face(m, v(l, Y, a), v(r, Y, a), v(r, Y, z), v(l, Y, z), color, w, d, slot)
    if (a !== 0) panel(m, l, r, y, t, a, color, slot)
  }

  function pipe(x, z, y, t, r, col, n = 8) {
    const p = (j, Y) => v(x + r * cos(j * 2 * PI / n), Y, z + r * sin(j * 2 * PI / n))
    for (let j = 0; j < n; j++) b.metal.quad(p(j, y), p(j + 1, y), p(j + 1, t), p(j, t), col)
  }

  function signBoard(l, r, y0, y1, z, slotIdx) {
    if (!b.signs || r - l < 0.5) return
    const k = ((slotIdx % SIGN_DEFS.length) + SIGN_DEFS.length) % SIGN_DEFS.length
    const v0 = 1 - (k + 1) / SIGN_DEFS.length + 0.0015
    const v1 = 1 - k / SIGN_DEFS.length - 0.0015
    box('metal', l, r, y0, y1, max(0, z - 0.14), z, 0x2c2b29)
    b.signs.quad(v(l + 0.03, y0 + 0.03, z + 0.008), v(r - 0.03, y0 + 0.03, z + 0.008), v(r - 0.03, y1 - 0.03, z + 0.008), v(l + 0.03, y1 - 0.03, z + 0.008), 0xffffff)
    b.signs.uv.splice(b.signs.uv.length - 12, 12, 1, v0, 0, v0, 0, v1, 1, v0, 0, v1, 1, v1)
  }

  return { L, v, box, panel, face, pipe, signBoard }
}

function roofTriAligned(batch, p0, p1, p2, color, scale = 1.65) {
  batch.tri(p0, p1, p2, color, scale)
  const dx = p1[0] - p0[0], dz = p1[2] - p0[2]
  const el = hypot(dx, dz) || 1
  const ux = dx / el, uz = dz / el
  const wx = p2[0] - p0[0], wy = p2[1] - p0[1], wz = p2[2] - p0[2]
  const u2 = (wx * ux + wz * uz) / scale
  const v2 = hypot(-wx * uz + wz * ux, wy) / scale
  const uv = batch.uv
  if (uv && uv.length >= 6) uv.splice(uv.length - 6, 6, 0, 0, el / scale, 0, u2, v2)
}

function roofQuadAligned(batch, p0, p1, p2, p3, color, scale = 1.65) {
  roofTriAligned(batch, p0, p1, p2, color, scale)
  const dx = p1[0] - p0[0], dz = p1[2] - p0[2]
  const el = hypot(dx, dz) || 1
  const ux = dx / el, uz = dz / el
  const proj = p => {
    const wx = p[0] - p0[0], wy = p[1] - p0[1], wz = p[2] - p0[2]
    return [(wx * ux + wz * uz) / scale, hypot(-wx * uz + wz * ux, wy) / scale]
  }
  const [u2, v2] = proj(p2), [u3, v3] = proj(p3)
  batch.tri(p0, p2, p3, color, scale)
  const uv = batch.uv
  if (uv && uv.length >= 6) uv.splice(uv.length - 6, 6, 0, 0, u2, v2, u3, v3)
}

// Build a single pitched Mangalore clay-tile or industrial roof wing with ridge cap, fascia, soffit, and gable walls.
function emitRoofWing(b, wing, top, opts) {
  const { hip = true, overhang = 0.62, roofColor = 0xc85d38, ridgeColor = 0x8f341b, wallTint = 0xf0e4cc, detail = true, industrial = false, warehouseHoist = false } = opts
  const { center, ux, uz, length, width } = wing
  const hl = length * 0.5 + overhang
  const hw = width * 0.5 + overhang
  const nx = -uz, nz = ux
  const rise = min(3.8, max(1.05, width * (industrial ? 0.21 : 0.30)))
  const eaveDrop = overhang * (rise / max(1.2, width * 0.5)) * 0.45
  const eaveY = top - eaveDrop
  const ridgeY = top + rise
  const pt = (u, y, v) => [center[0] + u * ux + v * nx, y, center[1] + u * uz + v * nz]

  const c0 = pt(-hl, eaveY, -hw)
  const c1 = pt(hl, eaveY, -hw)
  const c2 = pt(hl, eaveY, hw)
  const c3 = pt(-hl, eaveY, hw)

  const ridgeHalf = hip ? max(0.01, hl - hw * 0.90) : hl
  const r0 = pt(-ridgeHalf, ridgeY, 0)
  const r1 = pt(ridgeHalf, ridgeY, 0)

  roofQuadAligned(b.roof, c0, c1, r1, r0, roofColor, 1.45)
  roofQuadAligned(b.roof, c2, c3, r0, r1, roofColor, 1.45)

  if (hip) {
    roofTriAligned(b.roof, c1, c2, r1, roofColor, 1.45)
    roofTriAligned(b.roof, c3, c0, r0, roofColor, 1.45)
  } else {
    const wl = length * 0.5, ww = width * 0.5
    const g0 = pt(-wl, top, -ww), g1 = pt(-wl, top, ww), gr0 = pt(-wl, ridgeY - 0.04, 0)
    const g2 = pt(wl, top, -ww), g3 = pt(wl, top, ww), gr1 = pt(wl, ridgeY - 0.04, 0)
    b.walls.tri(g0, g1, gr0, wallTint)
    b.walls.tri(g2, gr1, g3, wallTint)
    if (detail) {
      for (const side of [-1, 1]) {
        const u = side * (hl - 0.04)
        const eA = pt(u, eaveY, -hw), eB = pt(u, eaveY, hw), rP = pt(u, ridgeY, 0)
        b.wood.quad(eA, rP, pt(u, ridgeY - 0.14, 0), pt(u, eaveY - 0.14, -hw), 0x5c3923, 2, true)
        b.wood.quad(eB, rP, pt(u, ridgeY - 0.14, 0), pt(u, eaveY - 0.14, hw), 0x5c3923, 2, true)
      }
      if (width >= 4.0) {
        const vu = wl + 0.03
        b.wood.quad(pt(vu, top + rise * 0.34, -0.48), pt(vu, top + rise * 0.34, 0.48), pt(vu, top + rise * 0.62, 0.48), pt(vu, top + rise * 0.62, -0.48), 0x3b2416, 1, true)
        b.wood.quad(pt(-vu, top + rise * 0.34, 0.48), pt(-vu, top + rise * 0.34, -0.48), pt(-vu, top + rise * 0.62, -0.48), pt(-vu, top + rise * 0.62, 0.48), 0x3b2416, 1, true)
      }
      if (warehouseHoist) {
        // Projecting teak spice-hoist beam at warehouse gable apex
        const hy = top + rise * 0.72
        b.wood.quad(pt(wl, hy, -0.09), pt(wl + 1.15, hy, -0.09), pt(wl + 1.15, hy + 0.16, -0.09), pt(wl, hy + 0.16, -0.09), 0x4d2e1a, 1, true)
        b.wood.quad(pt(wl, hy, 0.09), pt(wl + 1.15, hy, 0.09), pt(wl + 1.15, hy + 0.16, 0.09), pt(wl, hy + 0.16, 0.09), 0x4d2e1a, 1, true)
      }
    }
  }

  // Timber fascia + soffit underside
  const fasciaCol = industrial ? 0x67655e : 0x5f3c26
  const soffitCol = industrial ? 0x868176 : 0xa07853
  const eavePts = [c0, c1, c2, c3]
  for (let k = 0; k < 4; k++) {
    const a = eavePts[k], d = eavePts[(k + 1) % 4]
    b.wood.quad(a, d, [d[0], d[1] - 0.13, d[2]], [a[0], a[1] - 0.13, a[2]], fasciaCol, 2, true)
  }
  const w0 = pt(-length * 0.5, eaveY - 0.06, -width * 0.5)
  const w1 = pt(length * 0.5, eaveY - 0.06, -width * 0.5)
  const w2 = pt(length * 0.5, eaveY - 0.06, width * 0.5)
  const w3 = pt(-length * 0.5, eaveY - 0.06, width * 0.5)
  b.wood.quad(c0, c1, w1, w0, soffitCol, 2)
  b.wood.quad(c1, c2, w2, w1, soffitCol, 2)
  b.wood.quad(c2, c3, w3, w2, soffitCol, 2)
  b.wood.quad(c3, c0, w0, w3, soffitCol, 2)

  // Raised ridge cap & hip ridges
  if (detail) {
    const capW = 0.12, capH = 0.10
    const addRidge = (a, c) => {
      const dx = c[0] - a[0], dz = c[2] - a[2], L = hypot(dx, dz) || 1
      const rx = -dz / L * capW, rz = dx / L * capW
      b.trim.quad([a[0] - rx, a[1] + capH, a[2] - rz], [c[0] - rx, c[1] + capH, c[2] - rz],
        [c[0] + rx, c[1] + capH, c[2] + rz], [a[0] + rx, a[1] + capH, a[2] + rz], ridgeColor)
    }
    addRidge(r0, r1)
    if (hip) {
      addRidge(c0, r0); addRidge(c3, r0); addRidge(c1, r1); addRidge(c2, r1)
    }
  }
}

export function construct(o, b, context, detail) {
  const { ground, geo, clear, prop, stats } = context
  const cx = (o.x0 + o.x1) * 0.5, cz = (o.z0 + o.z1) * 0.5
  const [lat, lon] = geo(cx, cz)
  const seed = abs(Math.imul(Math.round(lat * 1e5), 6971) ^ Math.round(lon * 1e5))

  const kind = family(o, seed)
  const nalukettu = kind === 'nalukettu'
  const colonial = kind === 'heritage_colonial'
  const heritageWare = kind === 'heritage_warehouse'
  const heritageShop = kind === 'heritage_shophouse'
  const temple = kind === 'temple'
  const church = kind === 'church'
  const mosque = kind === 'mosque'
  const trad = kind === 'traditional' || nalukettu || kind === 'community' || temple
  const school = kind === 'school'
  const clinic = kind === 'clinic'
  const govOffice = kind === 'gov_office'
  const institutional = school || clinic || govOffice
  const industrial = kind === 'warehouse' || heritageWare
  const marketHall = kind === 'market_hall'
  const shop = ['tea', 'bakery', 'kiosk', 'mall', 'shop', 'fuel', 'terminal', 'heritage_shophouse', 'market_hall'].includes(kind)
  const office = kind === 'office'
  const modernVilla = kind === 'modern_villa'
  const modern = kind === 'modern' || modernVilla || kind === 'flats' || kind === 'lodge'

  const ring = o.loops[0]
  const rawH = min(155, max(3.7, o.h || 5.2))
  const height = shop && !heritageShop && rawH < 4.5 && seed % 3 === 0 ? rawH + 2.8 : church ? max(rawH, 9.2) : rawH
  const floors = (industrial && !heritageWare) || marketHall ? 1 : max(1, min(33, Math.round(height / 3.55)))
  const story = height / floors

  // Terrain-aware foundation elevation
  const elev = footprintElevation(o, ground)
  const base = elev.base
  const low = elev.plinthBottom
  const top = base + height
  o._baseElev = base

  // Zone-authentic Kerala wall palettes (regional statewide palettes override generic fallbacks outside Kochi 4 zones)
  const regPal = REGIONAL_PALETTES[o.zoneCharacter] || null
  const tint = church
    ? 0xf5f1e8
    : mosque
      ? (seed % 2 ? 0xeef5ef : 0xf4f4ec)
      : temple
        ? 0xf3ead8
        : school
          ? (seed % 2 ? 0xf2e4c2 : 0xede0c5)
          : clinic
            ? 0xe8efea
            : colonial
              ? (regPal && (o.zoneCharacter === 'travancore_heritage_capital' || o.zoneCharacter === 'western_ghats_highland') ? regPal.walls[seed % regPal.walls.length] : COLONIAL_WALLS[seed % COLONIAL_WALLS.length])
              : heritageWare
                ? (seed % 2 ? 0xbd7353 : 0xdccab0)
                : heritageShop
                  ? (regPal ? regPal.walls[seed % regPal.walls.length] : MATTANCHERRY_WALLS[seed % MATTANCHERRY_WALLS.length])
                  : modernVilla || kind === 'modern' || kind === 'flats'
                    ? (regPal && ['central_travancore_villa', 'western_ghats_highland', 'malabar_laterite_coast', 'travancore_heritage_capital'].includes(o.zoneCharacter) ? regPal.walls[seed % regPal.walls.length] : MODERN_VILLA_WALLS[seed % MODERN_VILLA_WALLS.length])
                    : shop
                      ? (regPal ? regPal.walls[seed % regPal.walls.length] : HERITAGE_WALLS[seed % HERITAGE_WALLS.length])
                      : (regPal ? regPal.walls[seed % regPal.walls.length] : RESIDENTIAL_WALLS[seed % RESIDENTIAL_WALLS.length])

  const roofCol = (kind === 'warehouse' && !heritageWare)
    ? 0x8f9496
    : marketHall
      ? 0x5c727a
      : (regPal ? regPal.roofs[seed % regPal.roofs.length] : ROOF_TERRACOTTA[seed % ROOF_TERRACOTTA.length])
  const plinthBaseCol = regPal ? regPal.plinths[seed % regPal.plinths.length] : ((trad || heritageWare) ? 0xa65b41 : 0x8d8578)

  const districtAccentNum = o.districtAccent && /^#[0-9a-f]{6}$/i.test(o.districtAccent)
    ? parseInt(o.districtAccent.slice(1), 16)
    : null
  const accent = ({
    school: 0x1d4d63, clinic: 0x19705f, gov_office: 0x6e2a24, tea: 0x732d18, bakery: 0x8a4218,
    terminal: 0x355041, fuel: 0xb23824, office: 0x2a4554, lodge: 0x6f4033,
    community: 0x7b331d, temple: 0xa63922, church: 0x334d66, mosque: 0x146b4c,
    heritage_colonial: 0x3d4f43, heritage_warehouse: 0x5c3621, heritage_shophouse: 0x6e3522,
  })[kind] || (districtAccentNum && seed % 2 === 0 ? districtAccentNum : (modern ? MODERN_ACCENTS[seed % MODERN_ACCENTS.length] : [0x5c3e2e, 0x2d474a, 0x7d3421, 0x4b4238][seed % 4]))

  const loops = o.loops.map(q => q.slice())
  const faces = T.ShapeUtils.triangulateShape(loops[0], loops.slice(1))
  const pts = loops.flat()

  let main = o.front?.i || o.streetFace || 1
  if (!o.front && !o.streetFace) {
    for (let i = 2; i < ring.length; i++) {
      if (ring[i - 1].distanceTo(ring[i]) > ring[main - 1].distanceTo(ring[main])) main = i
    }
  }

  // Decide roof style based on verified roofShape tag first, then authentic family rules
  const spanX = o.x1 - o.x0, spanZ = o.z1 - o.z0
  const maxSpan = max(spanX, spanZ)
  const osmr = (o.roofShape || '').toLowerCase()
  const pitchedRoof = (
    osmr === 'hipped' || osmr === 'gabled' || osmr === 'pyramidal'
      ? true
      : osmr === 'flat'
        ? false
        : (trad || colonial || heritageWare || heritageShop || industrial || marketHall || school || church ||
           (clinic && floors <= 3) || (govOffice && floors <= 2) ||
           (shop && floors <= 2 && seed % 3 !== 2) || (kind === 'lodge' && floors <= 3))
  ) && !modernVilla && kind !== 'modern' && kind !== 'flats' && kind !== 'mosque'
    && loops.length === 1 && ring.length <= 20 && maxSpan < 82

  // Always emit solid top slab
  for (const f of faces) {
    b.walls.tri(...f.map(i => [pts[i].x, top, pts[i].y]), pitchedRoof ? 0x9c8b78 : 0xbcb5a6)
  }

  // Emit authentic pitched Mangalore clay-tile roof wings
  if (pitchedRoof) {
    const wings = decomposeFootprintWings(ring, main)
    const convex = isConvexRing(ring)
    const useHip = osmr === 'hipped' || school || colonial || temple || kind === 'community' || kind === 'lodge' || !convex || (trad && !heritageWare && seed % 2 === 0)
    const wingOpts = {
      hip: heritageWare || marketHall || church ? false : useHip,
      overhang: colonial ? 0.85 : temple ? 0.82 : school ? 0.74 : heritageWare ? 0.55 : industrial ? 0.45 : 0.64,
      roofColor: roofCol,
      ridgeColor: industrial && !heritageWare ? 0x5c5750 : temple ? 0xd4a438 : 0x8d341a,
      wallTint: tint,
      detail,
      industrial: industrial && !heritageWare,
      warehouseHoist: heritageWare && maxSpan >= 8,
    }
    let emittedWing = false
    for (const w of wings) {
      if (w.width < 1.8 || w.length < 2.2) continue
      emitRoofWing(b, w, top, { ...wingOpts, warehouseHoist: heritageWare && w.length >= 8 })
      emittedWing = true
    }
    if (!emittedWing) {
      // Fallback hipped wing from full bounding box so pitched roofs never omit roof geometry
      emitRoofWing(b, {
        center: [cx, cz],
        ux: spanX >= spanZ ? 1 : 0,
        uz: spanX >= spanZ ? 0 : 1,
        length: max(2.2, max(spanX, spanZ)),
        width: max(1.8, min(spanX, spanZ)),
      }, top, { ...wingOpts, hip: true, warehouseHoist: false })
    }
    // Second tiered clay-tile shrine roof for Kerala temples
    if (temple && wings.length) {
      const w0 = wings[0]
      const smallWing = { ...w0, length: w0.length * 0.58, width: w0.width * 0.58 }
      emitRoofWing(b, smallWing, top + 1.85, {
        hip: true, overhang: 0.55, roofColor: 0xbf4f2c, ridgeColor: 0xd9ad3c, wallTint: tint, detail,
      })
    }
  } else if (nalukettu && loops.length > 1) {
    // Inward-sloping courtyard clay-tile roof skirt around central nadumuttam hole
    const hole = loops[1]
    for (let i = 1; i < hole.length; i++) {
      const a = hole[i - 1], c = hole[i]
      const dx = c.x - a.x, dz = c.y - a.y, L = hypot(dx, dz) || 1
      const nx = dz / L, nz = -dx / L // outward into roof mass
      const eave = (p, d) => [p.x + nx * d, top + d * 0.42, p.y + nz * d]
      roofQuadAligned(b.roof, [a.x, top - 0.15, a.y], [c.x, top - 0.15, c.y], eave(c, 1.8), eave(a, 1.8), roofCol, 1.4)
      b.wood.quad([a.x, base, a.y], [a.x + 0.14, base, a.y + 0.14], [a.x + 0.14, top - 0.15, a.y + 0.14], [a.x, top - 0.15, a.y], 0x5c3721)
    }
  }

  // Distinct religious roof crowns (Church bell-tower gable + cross; Mosque central dome & corner minarets)
  if (church && detail && maxSpan >= 8) {
    const cx0 = cx, cz0 = cz, tTop = top + 4.4
    for (const [dx, dz] of [[-1.3, -1.3], [1.3, -1.3], [1.3, 1.3], [-1.3, 1.3]]) {
      b.walls.quad([cx0 + dx, top, cz0 + dz], [cx0 - dz, top, cz0 + dx], [cx0 - dz, tTop, cz0 + dx], [cx0 + dx, tTop, cz0 + dz], 0xf4eee0)
    }
    b.roof.tri([cx0 - 1.5, tTop, cz0 - 1.5], [cx0 + 1.5, tTop, cz0 - 1.5], [cx0, tTop + 2.4, cz0], 0xb84e2e)
    b.roof.tri([cx0 + 1.5, tTop, cz0 - 1.5], [cx0 + 1.5, tTop, cz0 + 1.5], [cx0, tTop + 2.4, cz0], 0xb84e2e)
    b.roof.tri([cx0 + 1.5, tTop, cz0 + 1.5], [cx0 - 1.5, tTop, cz0 + 1.5], [cx0, tTop + 2.4, cz0], 0xb84e2e)
    b.roof.tri([cx0 - 1.5, tTop, cz0 + 1.5], [cx0 - 1.5, tTop, cz0 - 1.5], [cx0, tTop + 2.4, cz0], 0xb84e2e)
    // Simple cross finial
    b.metal.quad([cx0 - 0.06, tTop + 2.4, cz0], [cx0 + 0.06, tTop + 2.4, cz0], [cx0 + 0.06, tTop + 3.6, cz0], [cx0 - 0.06, tTop + 3.6, cz0], 0xd9b86c)
    b.metal.quad([cx0 - 0.42, tTop + 3.1, cz0], [cx0 + 0.42, tTop + 3.1, cz0], [cx0 + 0.42, tTop + 3.22, cz0], [cx0 - 0.42, tTop + 3.22, cz0], 0xd9b86c)
  } else if (mosque && detail && maxSpan >= 6) {
    // Low-poly emerald-capped mosque dome at center
    const dR = min(3.2, min(spanX, spanZ) * 0.28)
    for (let i = 0; i < 12; i++) {
      const a0 = i * PI / 6, a1 = (i + 1) * PI / 6
      const p0 = [cx + cos(a0) * dR, top + 0.6, cz + sin(a0) * dR]
      const p1 = [cx + cos(a1) * dR, top + 0.6, cz + sin(a1) * dR]
      const m0 = [cx + cos(a0) * dR * 0.62, top + 0.6 + dR * 0.72, cz + sin(a0) * dR * 0.62]
      const m1 = [cx + cos(a1) * dR * 0.62, top + 0.6 + dR * 0.72, cz + sin(a1) * dR * 0.62]
      b.walls.quad(p0, p1, m1, m0, 0xf2f7f2)
      b.trim.tri(m0, m1, [cx, top + 0.6 + dR * 1.15, cz], 0x1e7d58)
    }
  }

  // Guarantee non-empty masonry attribute array on detailed pass even for degenerate/tiny edges
  if (stats) {
    stats.total = (stats.total || 0) + 1
    stats.pitched = (stats.pitched || 0) + (pitchedRoof ? 1 : 0)
    stats.flat = (stats.flat || 0) + (pitchedRoof ? 0 : 1)
    stats.byFamily = stats.byFamily || {}
    stats.byFamily[kind] = (stats.byFamily[kind] || 0) + 1
    stats.record?.({
      id: o.id || seed, kind, typology: o.typology || kind,
      base, low, top, minY: elev.minY, maxY: elev.maxY, slope: elev.slope,
      pitchedRoof, loops: o.loops, hasPlaces: !!o.places?.length,
      verified: !!o.verified,
      area: o.areaM2 || o.area || abs(T.ShapeUtils.area(ring)),
    })
  }

  let emittedMasonry = false
  for (const loop of o.loops) {
    for (let i = 1; i < loop.length; i++) {
      const a = loop[i - 1], c = loop[i]
      if (a.distanceTo(c) < 0.04) continue
      const { L, v, box, face, panel, pipe, signBoard } = facade(a, c, b)
      const front = loop === ring && main === i
      const depth = trad || colonial || institutional ? 0.24 : 0.18
      const grade = (x, z) => { const [X, , Z] = v(x, 0, z); return ground(X, Z) }
      const free = (r, margin = 0.22) => {
        for (let j = 0, n = max(2, ceil(L / 1.6)); j <= n; j++) {
          const [X, , Z] = v(0.12 + (L - 0.24) * j / n, 0, r)
          if (!clear(X, Z, margin, o)) return false
        }
        return true
      }

      // Low-detail LOD shell
      if (!detail) {
        panel('walls', 0, L, low, top + (pitchedRoof ? 0 : 0.72), 0, tint)
        if (L > 2.2) {
          const n = min(12, max(1, floor(L / 3.4)))
          for (let j = 0; j < min(floors, 14); j++) {
            for (let k = 0; k < n; k++) {
              const y = base + j * story
              panel('glass', (k + 0.22) * L / n, (k + 0.78) * L / n, y + 0.85, y + 2.2, 0.032, 0x263438)
            }
          }
        }
        continue
      }

      const ledge = front && L > 3 && free(1.38, 0.24) && free(0.62, 0.3) ? 1.32
        : front && L > 2.4 && free(0.72, 0.22) ? 0.68
          : free(0.45, 0.18) ? 0.40 : 0.12

      // Foundation / plinth extending below lowest terrain corner
      const plinthSlot = trad || heritageWare || (kind === 'tea' && seed % 2 === 0) ? 1 : (seed % 2 ? 3 : 2)
      box('masonry', 0, L, low, base, -0.02, 0.075, plinthBaseCol, plinthSlot)
      emittedMasonry = true
      if (elev.slope > 0.35) {
        box('masonry', 0, L, base - 0.12, base + 0.02, 0.04, min(0.18, ledge + 0.04), 0xc7bba6, 3)
      }

      // Parapet / cornice / terracotta band
      if (!pitchedRoof) {
        box('walls', 0, L, top, top + 0.80, -0.18, 0, tint)
        box('masonry', 0, L, top + 0.80, top + 0.89, -0.22, 0.06, modernVilla ? accent : 0xd8ccb5, 3)
        if (modern && L > 4.2) {
          // Contemporary horizontal architectural band / glass rail parapet
          box('metal', 0.35, L - 0.35, top + 0.99, top + 1.04, -0.06, 0.015, accent)
          for (let rx = 0.6; rx < L - 0.5; rx += 0.42) {
            panel('metal', rx - 0.015, rx + 0.015, top + 0.88, top + 1.01, -0.02, 0x2e3133)
          }
        }
      } else {
        box('wood', 0, L, top - 0.15, top, -0.02, min(0.16, ledge), 0x8a5c3c)
      }

      if (L < 1.95) { panel('walls', 0, L, base, top, 0, tint); continue }

      const isMultiShop = front && shop && !industrial && !marketHall && L >= 8.5
      const bayCount = isMultiShop ? max(2, min(6, Math.round(L / (heritageShop ? 4.4 : 5.4)))) : 1
      const bayW = L / bayCount

      // Raised shopfront veranda apron step
      if (front && shop && ledge > 0.34) {
        const m = ceil(L / 1.45)
        for (let k = 0; k < m; k++) {
          const sa = k * L / m, sc = (k + 1) * L / m
          const pt = (x, z) => v(x, grade(x, z) + 0.058, z)
          face('masonry', pt(sa, 0.048), pt(sc, 0.048), pt(sc, ledge), pt(sa, ledge), heritageShop ? 0xb59c7e : 0xc7b195, (sc - sa) / 1.6, ledge / 1.6, 5)
        }
      }

      for (let bi = 0; bi < bayCount; bi++) {
        const bl = bi * bayW, br = (bi + 1) * bayW, bw = br - bl
        const bSeed = seed + bi * 17
        const bayKind = isMultiShop ? SHOP_BAY_KINDS[(seed + bi) % SHOP_BAY_KINDS.length] : kind
        const bayTint = isMultiShop
          ? (heritageShop ? MATTANCHERRY_WALLS[(seed + bi * 3) % MATTANCHERRY_WALLS.length] : HERITAGE_WALLS[(seed + bi * 3) % HERITAGE_WALLS.length])
          : tint
        const bayAccent = isMultiShop
          ? [0x6e2418, 0x0f5c4a, 0x7d2930, 0x204068, 0x99581a, 0x2a5442][bSeed % 6]
          : accent
        const lateriteWall = (trad || heritageWare) && bSeed % 4 === 1
        const bayMasonry = (industrial && !heritageWare) || lateriteWall
        const wall = (l, r, y, t) => panel(bayMasonry ? 'masonry' : 'walls', l, r, y, t, 0, lateriteWall ? 0xb46244 : bayTint, lateriteWall ? 1 : 2)
        const frameMat = trad || colonial || heritageWare || heritageShop || bayKind === 'tea' || institutional ? 'wood' : 'metal'
        const frameCol = trad || colonial || heritageWare || heritageShop || bayKind === 'tea' ? 0x4b2c1a : 0x353a3d

        if (isMultiShop && bi > 0) {
          box('walls', bl - 0.12, bl + 0.12, base, top, -0.02, 0.12, heritageShop ? 0xc2b095 : 0xd8cdb8)
        }

        const ext = industrial ? 5.2 : office ? 2.5 : institutional ? 3.2 : colonial ? 3.4 : shop ? 3.05 : modernVilla ? 3.45 : 3.0 + (bSeed % 5) * 0.15
        const n = min(18, max(1, floor(bw / ext)))
        const step = bw / n

        for (let j = 0; j < floors; j++) {
          const y = base + j * story, upper = y + story
          const corridor = (institutional || colonial) && front && ledge > 0.95 && floors >= 1
          const balcony = j > 0 && ledge > 0.62 && !corridor && (kind === 'flats' || modernVilla || kind === 'modern' || kind === 'lodge' || heritageShop || (shop && bSeed % 2 === 0))
          const canopy = front && !j && (shop || office || modernVilla || kind === 'modern')
          const openH = min(story - 0.24, j === 0 && (shop || heritageWare) ? 2.62 : colonial ? 2.48 : 2.34)
          const doorIndex = floor(n / 2)

          for (let k = 0; k < n; k++) {
            const shopfront = front && !j && (shop || industrial)
            const door = front && k === doorIndex && (!j || balcony || corridor)
            const wide = shopfront || office || (modernVilla && j === 0 && k === 0 && n >= 2)
            const center = bl + (k + 0.5) * step
            const half = min(step * 0.5 - 0.22, wide ? step * 0.44 : door ? 0.62 : colonial ? 0.78 : trad ? 0.72 : 0.96)
            const l = center - half, r = center + half
            const bot = y + (door || shopfront ? 0 : office ? 0.48 : modernVilla ? 0.55 : colonial ? 0.62 : 0.84)
            const end = y + openH

            wall(bl + k * step, l, y, upper)
            wall(r, bl + (k + 1) * step, y, upper)
            wall(l, r, y, bot)
            wall(l, r, end, upper)

            const revealCol = trad || colonial ? 0xa38e73 : 0x999184
            const recD = shopfront && !industrial ? 0.68 : depth
            for (const x of [l, r]) face('walls', v(x, bot, 0), v(x, bot, -recD), v(x, end, -recD), v(x, end, 0), revealCol, recD / 3, (end - bot) / 3)
            for (const Y of [bot, end]) face('walls', v(l, Y, 0), v(r, Y, 0), v(r, Y, -recD), v(l, Y, -recD), revealCol, half * 0.65, recD / 3)

            const fw = 0.068
            for (const u of [l, r - fw]) box(frameMat, u, u + fw, bot, end, -recD, -recD + 0.08, frameCol)
            for (const Y of [bot, end - fw]) box(frameMat, l + fw, r - fw, Y, Y + fw, -recD, -recD + 0.08, frameCol)
            const faceZ = 0.025 - recD

            if (heritageWare && front && !j) {
              // Heavy arched/timber double spice-warehouse loading doors
              panel('wood', l + fw, r - fw, bot + fw, end - fw, faceZ, 0x5c361e)
              for (let plank = l + 0.25; plank < r - 0.15; plank += 0.24) {
                panel('wood', plank, plank + 0.028, bot + fw, end - fw, faceZ + 0.02, 0x3b2112)
              }
              box('metal', center - 0.08, center + 0.08, y + 1.05, y + 1.25, faceZ, faceZ + 0.05, 0x2a2926)
            } else if (heritageShop && shopfront) {
              // Mattancherry/Jew Town folding wooden-plank shop doors + warm antique/spice interior
              panel('walls', l + fw, r - fw, bot + fw, end - fw, faceZ, 0x563924)
              panel('trim', l + 0.18, r - 0.18, end - 0.18, end - 0.07, faceZ + 0.04, 0xffd98c)
              box('wood', l + fw, l + 0.34, bot + fw, end - fw, faceZ + 0.08, -0.05, 0x5d3921)
              box('wood', r - 0.34, r - fw, bot + fw, end - fw, faceZ + 0.08, -0.05, 0x5d3921)
            } else if (shopfront && (industrial || (bSeed + k) % 4 === 3)) {
              panel('masonry', l + fw, r - fw, bot + fw, end - fw, faceZ, 0x96a3a0, 4)
              for (let q = bot + 0.16; q < end - 0.08; q += 0.15) {
                panel('metal', l + fw, r - fw, q, q + 0.02, faceZ + 0.015, 0x454743)
              }
            } else if (shopfront) {
              const isPharm = bayKind === 'pharmacy'
              const isTea = bayKind === 'tea' || bayKind === 'bakery' || bayKind === 'restaurant'
              const isTextiles = bayKind === 'textiles' || bayKind === 'spices'
              const backCol = isPharm ? 0xdff5ef : isTea ? 0x5c3c22 : 0x483b2e
              panel('walls', l + fw, r - fw, bot + fw, end - fw, faceZ, backCol)
              panel('trim', l + 0.18, r - 0.18, end - 0.18, end - 0.07, faceZ + 0.05, isPharm ? 0xeaffff : 0xffdc96)
              for (let sh = 0; sh < 3; sh++) {
                const sy = y + 0.72 + sh * 0.44
                box('wood', l + 0.15, r - 0.15, sy, sy + 0.05, faceZ, faceZ + 0.18, isPharm ? 0xd3e6e0 : 0x6b4528)
              }
              if (isTea) {
                box('wood', l + 0.1, r - 0.1, y, y + 0.86, faceZ + 0.25, -0.08, 0x6e4222)
                for (let jj = 0; jj < 3; jj++) {
                  const jx = l + 0.35 + jj * min(0.45, (r - l - 0.7) / 3)
                  pipe(jx, -0.18, y + 0.86, y + 1.12, 0.065, 0xe8b95a, 7)
                }
              } else if (isTextiles) {
                const cloths = [0xc93b2e, 0xe8a427, 0x1d7074, 0xa82e66, 0x2c6e3b]
                const sw = (r - l - 0.32) / 5
                for (let ci = 0; ci < 5; ci++) {
                  const cx0 = l + 0.16 + ci * sw
                  panel('trim', cx0, cx0 + sw * 0.78, y + 0.72, end - 0.18, -0.08, cloths[(bSeed + ci) % 5])
                }
              } else {
                panel('glass', l + fw, r - fw, y + 0.28, end - fw, -0.12, isPharm ? 0x6ca89f : 0x3b5863)
                box('metal', l + fw, r - fw, y, y + 0.28, -0.15, -0.06, bayAccent)
              }
            } else if (door && !wide) {
              panel('wood', l + fw, r - fw, bot + fw, end - fw, faceZ, 0x7b4c2c)
              for (const t of [0.1, 0.54]) {
                for (const Y of [0.18, 1.08]) {
                  const x = l + 2 * half * t
                  box('wood', x, x + half * 0.70, y + Y, y + Y + (Y < 1 ? 0.72 : 1.04), faceZ, faceZ + 0.032, 0x57341e)
                }
              }
              box('metal', r - 0.16, r - 0.12, y + 0.90, y + 1.18, faceZ, faceZ + 0.08, 0xd8b062)
            } else {
              panel('glass', l + fw, r - fw, bot + fw, end - fw, faceZ, modernVilla ? 0x243b47 : 0x2e4a52)
              box(frameMat, center - 0.028, center + 0.028, bot + fw, end - fw, faceZ, faceZ + 0.072, frameCol)
              box(frameMat, l + fw, r - fw, end - 0.45, end - 0.40, faceZ + 0.07, faceZ + 0.10, frameCol)
              if (school || trad || clinic || colonial) {
                for (let gx = l + 0.19; gx < r - 0.1; gx += 0.18) {
                  panel('metal', gx, gx + 0.018, bot + fw, end - fw, faceZ + 0.11, 0x383430)
                }
              }
            }

            if (bot > y) box('masonry', l - 0.07, r + 0.07, bot - 0.085, bot, 0, 0.14, 0xd2c4ae, 3)

            // Louvered wooden janala shutters on traditional, colonial & heritage buildings
            if ((trad || colonial || heritageShop) && !door && ledge > 0.15 && step - (r - l) > 0.68) {
              const shutCol = colonial ? 0x38584a : 0x5e361e
              for (const edge of [l - 0.30, r + 0.02]) {
                box('wood', edge, edge + 0.28, bot, end, 0, 0.06, shutCol)
                for (let t = bot + 0.12; t < end - 0.05; t += 0.11) {
                  panel('wood', edge + 0.04, edge + 0.24, t, t + 0.05, 0.064, 0x2c1b10)
                }
              }
            }

            // Chajja sunshade
            if (!canopy && !corridor && ledge > 0.15 && !((trad || colonial) && front && j === 0)) {
              const proj = min(ledge, 0.50)
              box('masonry', l - 0.14, r + 0.14, end + 0.06, end + 0.14, 0, proj, 0xd6cbb6)
              if (trad || colonial || institutional) {
                face('roof', v(l - 0.15, end + 0.26, 0), v(r + 0.15, end + 0.26, 0), v(r + 0.15, end + 0.08, proj + 0.08), v(l - 0.15, end + 0.08, proj + 0.08), roofCol, (r - l) / 1.4, 0.45)
              } else {
                box('metal', l - 0.14, r + 0.14, end + 0.04, end + 0.14, proj, proj + 0.025, bayAccent)
              }
            }

            // Entry steps
            if (!j && door && bot < end) {
              const foot = grade(center, 0.75), rise = base - foot
              const levels = min(6, max(1, ceil(rise / 0.165)))
              const run = min(ledge + 0.12, 0.32 * levels)
              for (let s = 0; s < levels; s++) {
                const back = s * run / levels, z = (s + 1) * run / levels, Y = base - s * rise / levels
                box('masonry', l - 0.16, r + 0.16, min(grade(l, z), grade(r, z), Y) - 0.15, Y, back, z, 0xb8aa94, 3)
              }
            }
          }

          // Upper floor balcony (glass rail for modern villas/flats, carved wood for heritage shophouses)
          if (balcony) {
            const bm = 0.16, brd = min(ledge, heritageShop ? 0.92 : 1.08)
            const woodBal = heritageShop || (shop && bSeed % 2 === 1 && floors <= 2)
            box('masonry', bl + bm, br - bm, y - 0.18, y, 0, brd, modernVilla ? 0xe7e3dc : 0xe2d4bc, 5)
            if (modernVilla) {
              // Modern frameless glass balcony + charcoal handrail
              panel('glass', bl + bm, br - bm, y, y + 0.92, brd - 0.05, 0x3a6170)
              box('metal', bl + bm, br - bm, y + 0.92, y + 0.99, brd - 0.10, brd, 0x2c3032)
            } else if (woodBal) {
              for (let rx = bl + bm; rx < br - bm; rx += 0.22) {
                panel('wood', rx, rx + 0.045, y, y + 0.94, brd - 0.06, 0x5c361e)
              }
              box('wood', bl + bm, br - bm, y + 0.94, y + 1.0, brd - 0.11, brd, 0x452815)
            } else {
              for (let rx = bl + bm; rx < br - bm; rx += 0.24) {
                panel('metal', rx - 0.016, rx + 0.016, y, y + 0.96, brd - 0.05, 0x262422)
              }
              for (const t of [0.30, 0.96]) box('metal', bl + bm, br - bm, y + t, y + t + 0.045, brd - 0.09, brd, bayAccent)
            }
          }

          // Open colonnaded veranda/corridor (Fort Kochi colonial bungalows, schools, hospitals, govt offices)
          if (corridor) {
            const cr = min(ledge, 1.28)
            const slabBot = j === 0 ? min(grade(bl + 0.05, cr * 0.5), grade(br - 0.05, cr * 0.5), y) - 0.32 : y - 0.16
            box('masonry', bl + 0.05, br - 0.05, slabBot, y, 0, cr, 0xd8cbb4, 5)
            if (j > 0) {
              box('walls', bl + 0.05, br - 0.05, y, y + 0.88, cr - 0.14, cr, tint)
              box('masonry', bl + 0.05, br - 0.05, y + 0.88, y + 0.95, cr - 0.17, cr + 0.03, bayAccent, 3)
            }
            const cn = max(2, Math.round(bw / max(2.8, step)))
            for (let ck = 0; ck <= cn; ck++) {
              const cx0 = bl + 0.16 + (bw - 0.32) * ck / cn
              const cy0 = j === 0 ? grade(cx0, cr - 0.12) - 0.12 : y
              box('walls', cx0 - 0.13, cx0 + 0.13, cy0, upper - 0.14, cr - 0.26, cr, 0xf2eadb)
              box('masonry', cx0 - 0.16, cx0 + 0.16, cy0, cy0 + 0.36, cr - 0.29, cr + 0.03, bayAccent, 3)
            }
            face('roof', v(bl, upper - 0.02, 0), v(br, upper - 0.02, 0), v(br, upper - 0.36, cr + 0.18), v(bl, upper - 0.36, cr + 0.18), roofCol, bw / 1.5, 0.72)
          }

          // Canopy / modern car porch slab
          if (canopy) {
            const Y = y + 2.58, aw = min(ledge, modernVilla ? 1.28 : 1.15)
            if (bayKind === 'tea' || heritageShop || (shop && bSeed % 2 === 0)) {
              face('roof', v(bl + 0.04, Y + 0.28, 0), v(br - 0.04, Y + 0.28, 0), v(br - 0.04, Y - 0.18, aw + 0.12), v(bl + 0.04, Y - 0.18, aw + 0.12), roofCol, bw / 1.4, 0.75)
              box('wood', bl + 0.04, br - 0.04, Y - 0.26, Y - 0.18, aw - 0.04, aw + 0.12, 0x5c3820)
            } else {
              box('masonry', bl + 0.02, br - 0.02, Y - 0.12, Y, 0, aw, modernVilla ? 0xeae6de : 0xe2d5c1)
              box('metal', bl + 0.02, br - 0.02, Y - 0.16, Y, aw, aw + 0.05, bayAccent)
            }
          }

          if (j > 0 && L > 2 && !corridor) {
            box('walls', bl, br, y - 0.16, y - 0.05, 0, 0.068, modernVilla ? accent : 0xd8cdb8)
          }
        }

        // Bilingual Kerala signboards (heritage & district-identity slots!)
        if (front && shop && !o.places?.length && bw > 2.6 && story > 2.95) {
          const sw = min(bw - 0.35, 5.1)
          const mid = bl + bw * 0.5
          const dSlots = Array.isArray(o.districtSignSlots) && o.districtSignSlots.length ? o.districtSignSlots : null
          const slot = heritageShop
            ? HERITAGE_SHOP_SLOTS[(seed + bi) % HERITAGE_SHOP_SLOTS.length]
            : (dSlots && (seed + bi) % 3 !== 2)
              ? dSlots[(seed + bi) % dSlots.length]
              : (seed + bi * 3) % SIGN_DEFS.length
          signBoard(mid - sw * 0.5, mid + sw * 0.5, base + 2.68, base + 3.22, 0.22, slot)
        }

        // Shopfront props
        if (front && shop && ledge > 0.85 && bw > 4.2) {
          const angle = Math.atan2(v(0, 0, 1)[0] - v(0, 0, 0)[0], v(0, 0, 1)[2] - v(0, 0, 0)[2])
          const h = grade(bl + 0.85, 0.62) + 0.058
          if (bayKind === 'tea') {
            box('wood', bl + 0.34, bl + 1.48, h - 0.08, h + 0.80, 0.22, 0.86, 0x8f5d33)
            box('masonry', bl + 0.30, bl + 1.52, h + 0.80, h + 0.87, 0.19, 0.89, 0xefe1ca, 5)
            prop('fruit', v(bl + 0.72, h + 0.87, 0.52), angle)
            prop('chair', v(br - 0.82, h, 0.66), angle)
          } else if (bayKind === 'grocery' && bSeed % 2 === 0) {
            box('trim', bl + 0.32, bl + 0.92, h, h + 0.42, 0.25, 0.72, 0x266e50)
            prop('fruit', v(bl + 0.62, h + 0.42, 0.48), angle)
          }
        }
      }

      // Traditional house front sit-out veranda posts + clay-tile awning
      if (front && trad && ledge > 0.92) {
        const aw = min(ledge, 1.15), Y = base + story - 0.14
        face('roof', v(0.05, Y, 0), v(L - 0.05, Y, 0), v(L - 0.05, Y - aw * 0.42, aw), v(0.05, Y - aw * 0.42, aw), roofCol, L / 1.5, 0.72)
        box('wood', 0.05, L - 0.05, Y - aw * 0.42 - 0.11, Y - aw * 0.42, aw - 0.09, aw, 0x5c3721)
        const cn = max(2, Math.round(L / 3.1))
        for (let ck = 0; ck <= cn; ck++) {
          const cx0 = 0.22 + (L - 0.44) * ck / cn
          const cy0 = grade(cx0, aw - 0.16) - 0.12
          box('wood', cx0 - 0.085, cx0 + 0.085, cy0, Y - aw * 0.42, aw - 0.24, aw - 0.08, 0x875434)
          box('masonry', cx0 - 0.14, cx0 + 0.14, cy0, cy0 + 0.38, aw - 0.30, aw - 0.02, 0x7c6f62, 3)
        }
      }

      // Rainwater downpipe
      if (i % 2 === 1 && L > 3) {
        const r = min(0.11, max(0.03, ledge - 0.03))
        pipe(0.15, r, grade(0.15, r) - 0.12, top, 0.048, 0x757065)
        for (let Y = base + 0.58; Y < top - 0.14; Y += 2.6) pipe(0.15, r, Y, Y + 0.038, 0.062, 0x3b3630, 6)
        box('metal', 0, L, top - 0.095, top, 0, r + 0.054, 0x676056)
      }

      if (front && L > 3.6) {
        furnish({ L, v, box, panel, pipe, face, base, top, story, kind, trad, modern, modernVilla, shop, institutional, grade, free, accent, seed, ledge, prop, o, pitchedRoof, b })
      }
    }
  }

  // Fallback safeguard for tiny polygons (< 0.04m segments) so masonry slot invariants always hold
  if (detail && !emittedMasonry) {
    const a = ring[0], c = ring[1]
    if (a && c) {
      const f = facade(a, c, b)
      f.box('masonry', 0, max(0.2, f.L), low, base, -0.02, 0.06, plinthBaseCol, 2)
    }
  }
}

function furnish({ L, v, box, panel, pipe, face, base: y, top, story, kind, trad, modern, modernVilla, shop, institutional, grade, free, accent, seed, ledge, prop, o, pitchedRoof, b }) {
  const iron = 0x353735
  // KSEB meter box
  box('metal', 0.28, 0.56, y + 1.22, y + 1.60, 0, 0.12, 0xa8a092)
  panel('glass', 0.32, 0.52, y + 1.38, y + 1.54, 0.123, 0x1e3034)
  pipe(0.41, 0.05, y + 1.60, y + 2.22, 0.019, iron, 5)

  // Flat terrace utilities: AC condenser, ribbed Sintex tank, dish antenna, solar PV panels
  if (!pitchedRoof && L > 5 && story > 3.1) {
    const t = y + story - 0.72
    if (!o.places?.length && !shop) {
      box('metal', 0.29, 1.15, t, t + 0.50, 0, 0.32, 0xc7c1b3)
      for (let j = 0; j < 7; j++) panel('metal', 0.35, 0.98, t + 0.045 + j * 0.06, t + 0.07 + j * 0.06, 0.323, iron)
    }
    if (!o.places?.length && L > 6 && o.loops.length === 1) {
      const X = L * 0.5
      if ([-0.86, 0.86].every(dx => [-0.77, -2.31].every(z => {
        const [x, , a] = v(X + dx, 0, z)
        return x > o.x0 && x < o.x1 && a > o.z0 && a < o.z1
      }))) {
        box('masonry', X - 0.78, X + 0.78, top, top + 0.16, -2.28, -0.72, 0xaba59a)
        pipe(X, -1.5, top + 0.16, top + 1.43, 0.63, 0x222628, 16)
        for (const h of [0.25, 0.61, 1.01, 1.32]) pipe(X, -1.5, top + h, top + h + 0.043, 0.65, 0x272b2e, 16)
        const lid = j => v(X + 0.63 * cos(j * PI / 8), top + 1.43, -1.5 + 0.63 * sin(j * PI / 8))
        for (let i = 0; i < 16; i++) b.metal.tri(lid(i), lid(i + 1), v(X, top + 1.51, -1.5), 0x1e2225)
      }
      // Rooftop solar PV array on modern Kerala homes & apartments
      if ((modernVilla || kind === 'flats' || (modern && seed % 2 === 0)) && L > 8) {
        const sx0 = max(1.0, L * 0.16), sx1 = min(sx0 + 3.2, L * 0.42)
        if (sx1 - sx0 > 1.2) {
          const sy0 = top + 0.35, sy1 = top + 0.92
          face('glass', v(sx0, sy0, -0.9), v(sx1, sy0, -0.9), v(sx1, sy1, -2.1), v(sx0, sy1, -2.1), 0x162d4c, 1, 1)
          box('metal', sx0, sx1, sy0 - 0.05, sy0, -0.95, -0.85, 0x9aa2a6)
          box('metal', sx0, sx0 + 0.06, top, sy0, -0.95, -0.88, 0x676e72)
          box('metal', sx1 - 0.06, sx1, top, sy0, -0.95, -0.88, 0x676e72)
        }
      }
      if (seed % 3 === 1) {
        pipe(1.25, -0.075, top + 0.76, top + 1.35, 0.026, iron)
        const rim = i => v(1.25 + 0.36 * cos(i * PI / 9), top + 1.45 + 0.29 * sin(i * PI / 9), 0.07 - 0.19 * sin(i * PI / 9))
        for (let i = 0; i < 18; i++) b.metal.tri(v(1.25, top + 1.36, -0.075), rim(i), rim(i + 1), 0xb8bcb6)
      }
    }
  }

  // Backing beam for OSM named place signboards
  if (o.places?.length) {
    box('metal', L * 0.04, L * 0.96, y + 2.58, y + min(3.45, story - 0.05), 0, 0.22, accent)
  }

  const angle = Math.atan2(v(0, 0, 1)[0] - v(0, 0, 0)[0], v(0, 0, 1)[2] - v(0, 0, 0)[2])
  const set = (type, x, r) => prop(type, v(x, grade(x, r) + (shop ? 0.058 : 0), r), angle)

  if (institutional && ledge >= 1.0 && L > 6) set('bench', L * 0.22, 0.56)

  // Parcel-aware compound walls, gates & driveways (explicitly marked inferred, zero on shops!)
  if (!o.hasVerifiedBarrier) {
    const parcel = buildInferredParcel({ o, kind, L, seed, grade, free, box, panel, b, face, v })
    if (parcel) o.parcel = parcel
  }
}
