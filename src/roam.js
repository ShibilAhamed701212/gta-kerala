import { GeoFrame } from './geo-coords.js'
import { loadLocalityResolver } from './locality-resolver.js'
import {
  MultiZoomDEM, WATERWAY_WIDTHS, bufferPolylineToRing, computeWaterLevel,
  clipBuildingsAgainstWater, bridgeProfileBoost, terrainBiomeColor,
} from './terrain-hydro.js'
import {
  loadKochiZonesMeta, findOverlappingZones, loadZoneBundle,
  loadTaluksMeta, findOverlappingTaluks, loadTalukBundle,
  projectZoneBundle, deduplicateVectorBuildings,
} from './kochi-data.js?v=kerala78b'
import { emitVerifiedBarrier } from './parcels.js'
import { createLeafTexture, createKeralaVegetationAssets, vegetationProfile } from './vegetation.js'
import { validateFootprint, resolveBuildingOverlaps, classifyZoneAndTypology } from './world-geometry.js'
import { survey, current } from './survey.js'
import { streetNodes, orient, fittings } from './streetscape.js'
import { construct, architecturalMaterials } from './architecture.js'
import { decorate } from './furniture.js'
import { placeGlbDetails } from './glb-details.js?v=kerala78'
import { cameraPass, finishes } from './cinema.js'
import { climate } from './climate.js'
import { streetLife } from './street-life.js?v=kerala78'
import { createRoamDrivingSystem } from './roam-driving.js?v=veh31'
import { localRoads, bounds, corridor } from './roads.js'
import { populate, directory } from './places.js'
import * as T from '../vendor/three/three.module.min.js'
import { RGBELoader } from '../vendor/three/loaders/RGBELoader.js'
import {
  GLBAssetManager,
  KERALA_GLB_PRESETS,
  loadKeralaGLBCharacter,
  GLBCharacterController,
} from '../kerala-characters/glb-character-system.js'
import {
  Kerala100AssetCache,
  Kerala100NPCController,
  KERALA_CATEGORIES,
} from '../kerala_npc_library/runtime/kerala-npc-library.js?v=solid3'
import { VectorTile, classifyRings } from '../vendor/tiles/vector-tile.mjs'
import Pbf from '../vendor/tiles/pbf.mjs'

const $ = id => document.getElementById(id), args = new URLSearchParams(location.search)
const lat = +(args.get('lat') || 9.96580), lon = +(args.get('lon') || 76.24280)
const { sin, cos, PI, floor, hypot, min, max, abs } = Math, rad = PI / 180

const frame = new GeoFrame(lat, lon, 14)
const { X, Z, unit, cell } = frame
const geo = (x, z) => frame.localToLatLon(x, z)
const dem = new MultiZoomDEM(frame, { maxTiles: 72, zooms: [14, 12, 11] })

let yaw = Number(args.get('bearing') || 0) * rad, pitch = 0.135, distance = 4.1
let resolver = null, kochiZonesMeta = null, taluksMeta = null, activeZone = null
let activeLocality = { displayTitle: args.get('name') || 'Kerala', displaySubtitle: '', zoneId: null }
$('place').textContent = args.get('name') || 'Resolving location…'

const scene = new T.Scene(), cam = new T.PerspectiveCamera(61, 1, 0.055, 5600)
const renderer = new T.WebGLRenderer({ canvas: $('view'), antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: args.has('capture') })
if (!scene.environment) {
  new RGBELoader().load('./vehicle_library/textures/hdri/kloofendal_48d_partly_cloudy_puresky_1k.hdr', hdr => {
    try {
      const pmrem = new T.PMREMGenerator(renderer)
      pmrem.compileEquirectangularShader()
      scene.environment = pmrem.fromEquirectangular(hdr).texture
      hdr.dispose()
      pmrem.dispose()
    } catch (e) { console.warn('HDRI environment skipped:', e) }
  }, undefined, e => console.warn('HDRI load skipped:', e))
}
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap
renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.12

// Adaptive Dynamic Resolution Scaler (keeps integrated GPUs / 4 GB VRAM smooth)
let dprCap = args.has('lite') ? 0.86 : 1.35
function resize() {
  cam.aspect = innerWidth / innerHeight
  cam.updateProjectionMatrix()
  renderer.setPixelRatio(min(devicePixelRatio, dprCap, Math.sqrt(2300000 / max(1, innerWidth * innerHeight))))
  renderer.setSize(innerWidth, innerHeight, false)
}
onresize = resize; resize()

scene.background = new T.Color(0xf4dbaf)
scene.fog = new T.FogExp2(0xc5d1cc, 0.00295)
const sun = new T.DirectionalLight(0xffd59d, 3.35)
sun.castShadow = true; sun.shadow.mapSize.setScalar(args.has('lite') ? 1024 : 2048)
Object.assign(sun.shadow.camera, { near: 1, far: 155, left: -36, right: 36, top: 36, bottom: -36 })
sun.shadow.normalBias = 0.022; sun.shadow.bias = -0.00038
scene.add(sun, sun.target, new T.HemisphereLight(0xd3e8ff, 0xc69e75, 2.02))

const sky = new T.Mesh(new T.SphereGeometry(4600, 44, 32), new T.ShaderMaterial({
  side: T.BackSide, depthWrite: false,
  vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 p;
  float hash(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.54);}
  float noise(vec2 v){vec2 a=floor(v),b=fract(v);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
  void main(){vec3 d=normalize(p);float h=max(d.y,0.0001);vec2 q=d.xz/(h+.07)*1.9;
  float n=0.;float w=.56;for(int i=0;i<5;i++){n+=noise(q)*w;q=q*2.15+5.3;w*=.48;}
  float l=max(0.0001,dot(d,normalize(vec3(-48.,43.,-33.))));
  vec3 c=mix(vec3(1.38,1.08,.81),vec3(.048,.22,.47),pow(h,.27));
  c=mix(c,vec3(1.22,1.13,1.01),smoothstep(.48,.73,n)*smoothstep(.015,.17,h)*.8);
  c+=vec3(1.,.65,.28)*(.65*pow(l,12.)+2.*pow(l,320.)+10.*pow(l,4400.));gl_FragColor=vec4(clamp(c,vec3(0.),vec3(6.)),1.);}`,
}))
scene.add(sky)

const glbMgr = new GLBAssetManager(T, './kerala-characters/')
const k100Cache = new Kerala100AssetCache(T, './kerala_npc_library/', 24)
const hero = { root: new T.Group() }, player = hero.root.position
scene.add(hero.root)
let ctrl = null
let activeAvatar = localStorage.getItem('kerala.avatar.v3') || 'sera_hero'
let heroLoadSeq = 0

async function setHeroAvatar(presetId) {
  const seq = ++heroLoadSeq
  const isK100 = presetId.startsWith('krl_')
  const ch = isK100
    ? await k100Cache.loadCharacter(presetId)
    : await loadKeralaGLBCharacter(T, glbMgr, KERALA_GLB_PRESETS.some(p => p.id === presetId) ? presetId : 'sera_hero')
  if (seq !== heroLoadSeq) return
  while (hero.root.children.length) hero.root.remove(hero.root.children[0])
  ch.root.traverse(o => { if (o.isMesh || o.isSkinnedMesh) { o.castShadow = true; o.receiveShadow = true } })
  hero.root.add(ch.root)
  const prevYaw = ctrl?.yaw ?? (PI - yaw)
  const prevVel = ctrl?.vel?.clone() || new T.Vector3()
  ctrl = isK100
    ? new Kerala100NPCController(T, { ...ch, root: hero.root }, { getGroundY: footing, yaw: prevYaw })
    : new GLBCharacterController(T, { ...ch, root: hero.root }, { getGroundY: footing, yaw: prevYaw })
  ctrl.vel.copy(prevVel)
  activeAvatar = ch.id
  try { localStorage.setItem('kerala.avatar.v3', activeAvatar) } catch {}
  const btn = $('avatarBtn')
  if (btn) {
    const nm = (ch.meta?.name || ch.preset?.name || 'Sera').split('·')[0].trim()
    btn.textContent = 'Avatar · ' + nm
    btn.title = (ch.meta?.name || ch.preset?.name) + ' (click to pick from Kerala 100)'
  }
}

// Statewide Kerala Explorer: 4 Kochi Reference Zones + 14 Districts / 78 Taluks
if ($('zones')) {
  $('zones').onclick = () => {
    let menu = $('zonesMenu')
    if (menu) { menu.hidden = !menu.hidden; return }
    menu = document.createElement('section'); menu.id = 'zonesMenu'
    menu.style.cssText = 'position:fixed;top:76px;right:3vw;width:min(360px,94vw);max-height:78vh;display:flex;flex-direction:column;gap:8px;background:#0a211ff2;color:#fff;border:1px solid #ffffff38;border-radius:16px;padding:14px;z-index:11;box-shadow:0 12px 44px #0008;backdrop-filter:blur(14px)'
    menu.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><div><small style="color:#ffd88c">KERALA · 14 DISTRICTS · 78 TALUKS</small></div><button id="zClose" style="padding:2px 8px">×</button></div>
    <input id="zSearch" placeholder="Search district, taluk, town or biome…" style="padding:8px 10px;border-radius:8px;border:1px solid #fff3;background:#ffffff12;color:#fff;font:inherit">
    <div id="zBody" style="overflow-y:auto;display:flex;flex-direction:column;gap:6px;padding-right:2px"></div>`
    document.body.appendChild(menu)
    $('zClose').onclick = () => menu.hidden = true

    const kZones = kochiZonesMeta?.zones || [
      { id: 'fort_kochi', name: 'Fort Kochi', center: [9.96580, 76.24280], bearing: 15 },
      { id: 'mattancherry', name: 'Mattancherry & Jew Town', center: [9.95770, 76.25980], bearing: 180 },
      { id: 'ernakulam_market', name: 'Ernakulam Market & Broadway', center: [9.97592, 76.28046], bearing: 166 },
      { id: 'panampilly_nagar', name: 'Panampilly Nagar', center: [9.96000, 76.29500], bearing: 102 },
    ]
    const profiles = resolver?.profiles || null

    const paint = () => {
      const q = ($('zSearch').value || '').trim().toLowerCase()
      const body = $('zBody'); body.innerHTML = ''

      const matchedKZones = kZones.filter(z => !q || `${z.name} ${z.character || ''} kochi`.toLowerCase().includes(q))
      if (matchedKZones.length) {
        const hdr = document.createElement('small')
        hdr.style.cssText = 'color:#9fd8c9;margin:2px 0 0;font-size:10px'
        hdr.textContent = 'KOCHI HIGH-DETAIL REFERENCE ZONES'
        body.appendChild(hdr)
        for (const z of matchedKZones) {
          const a = document.createElement('a')
          a.href = `roam.html?lat=${z.center[0]}&lon=${z.center[1]}&bearing=${z.bearing || 0}&name=${encodeURIComponent(z.name)}`
          a.style.cssText = 'display:block;padding:8px 10px;border-radius:10px;border:1px solid #ffffff1c;background:' + (activeZone?.id === z.id ? '#2e594d' : '#12302c')
          a.innerHTML = `<b>${z.name}</b><br><span style="font-size:11px;color:#c3d4cd">${(z.character || '').replaceAll('_', ' ')}${z.stats ? ` · ${z.stats.buildings} mapped blds` : ''}</span>`
          body.appendChild(a)
        }
      }

      if (profiles?.districts && profiles?.taluks) {
        const hdr = document.createElement('small')
        hdr.style.cssText = 'color:#9fd8c9;margin:8px 0 0;font-size:10px'
        hdr.textContent = 'STATEWIDE DISTRICTS & SUBDISTRICTS (TALUKS)'
        body.appendChild(hdr)
        for (const dName of Object.keys(profiles.districts)) {
          const dInfo = profiles.districts[dName]
          const dArch = profiles.archetypes?.[dInfo.archetype]
          const tEntries = (dInfo.taluks || []).map(tid => profiles.taluks[tid]).filter(Boolean).filter(t => {
            if (!q) return true
            const tArch = profiles.archetypes?.[t.archetype]
            return `${dName} ${t.taluk} ${t.spawnName} ${t.archetype} ${tArch?.label || ''} ${tArch?.lookSummary || ''}`.toLowerCase().includes(q)
          })
          if (!tEntries.length) continue
          const det = document.createElement('details')
          det.open = Boolean(q) || activeLocality?.district === dName
          det.style.cssText = 'border:1px solid #ffffff1c;border-radius:10px;background:#0f2b28;padding:4px 8px'
          const sum = document.createElement('summary')
          sum.style.cssText = 'cursor:pointer;padding:5px 2px;font-weight:600;list-style:none;display:flex;justify-content:space-between;align-items:center'
          sum.innerHTML = `<span>${dName} <span style="font-weight:400;font-size:11px;color:#9fc0b7">(${tEntries.length})</span></span><span style="font-size:10px;color:#ffd88c">${dArch?.label || ''}</span>`
          det.appendChild(sum)
          if (dInfo.tagline) {
            const tagEl = document.createElement('div')
            tagEl.style.cssText = 'font-size:10px;color:#c7dcd5;padding:1px 2px 5px;line-height:1.35;border-left:2px solid ' + (dInfo.accentHex || '#ffd88c') + ';padding-left:6px;margin-bottom:3px'
            tagEl.textContent = dInfo.tagline
            det.appendChild(tagEl)
          }
          for (const t of tEntries) {
            const tArch = profiles.archetypes?.[t.archetype]
            const isHere = activeLocality?.district === t.district && activeLocality?.taluk === t.taluk
            const a = document.createElement('a')
            a.href = `roam.html?lat=${t.spawnLat}&lon=${t.spawnLon}&name=${encodeURIComponent(t.spawnName)}`
            a.style.cssText = 'display:block;padding:6px 8px;border-radius:8px;margin:4px 0;border:1px solid #ffffff12;background:' + (isHere ? '#2e594d' : '#153834')
            a.innerHTML = `<b>${t.taluk}</b> <span style="font-size:11px;color:#d6e3dd">· ${t.spawnName}</span><br><span style="font-size:10px;color:#b4cac1">${tArch?.label || t.archetype}</span>`
            det.appendChild(a)
          }
          body.appendChild(det)
        }
      }
    }
    $('zSearch').oninput = paint
    paint()
  }
}

// Kerala 100 Character Picker Modal
const hdrRight = document.querySelector('header > div:last-child')
if (hdrRight && !$('avatarBtn')) {
  const btn = document.createElement('button')
  btn.id = 'avatarBtn'; btn.textContent = 'Avatar · Sera'
  btn.onclick = async () => {
    let modal = $('k100Picker')
    if (modal) { modal.hidden = !modal.hidden; return }
    modal = document.createElement('section'); modal.id = 'k100Picker'
    modal.style.cssText = 'position:fixed;top:76px;left:3vw;width:min(380px,92vw);max-height:76vh;overflow:hidden;display:flex;flex-direction:column;gap:8px;background:#0a211ff2;color:#fff;border:1px solid #ffffff38;border-radius:18px;padding:16px;z-index:10;box-shadow:0 12px 48px #0008;backdrop-filter:blur(14px)'
    modal.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><div><small style="color:#ffd88c">SCULPTED GLB CAST</small><h2 style="margin:2px 0;font:20px Georgia">Kerala 100 Picker</h2></div><button id="k100Close" style="padding:4px 10px">×</button></div>
    <input id="k100Search" placeholder="Search name, occupation, outfit…" style="padding:8px 10px;border-radius:8px;border:1px solid #fff3;background:#ffffff12;color:#fff">
    <select id="k100Cat" style="padding:7px;border-radius:8px;border:1px solid #fff3;background:#102b28;color:#fff"></select>
    <div id="k100List" style="overflow-y:auto;display:flex;flex-direction:column;gap:4px;padding-right:2px"></div>`
    document.body.appendChild(modal)
    $('k100Close').onclick = () => modal.hidden = true
    for (const c of KERALA_CATEGORIES) { const o = document.createElement('option'); o.value = c.id; o.textContent = c.label; $('k100Cat').appendChild(o) }
    const m = await k100Cache.loadManifest()
    const paint = () => {
      const cat = $('k100Cat').value, q = $('k100Search').value.trim().toLowerCase()
      const list = $('k100List'); list.innerHTML = ''
      const addBtn = (id, label, sub) => {
        const b = document.createElement('button'); b.style.cssText = 'text-align:left;border-radius:8px;padding:8px 10px;background:' + (activeAvatar === id ? '#733126' : '#14332f') + ';border:1px solid #ffffff20'
        b.innerHTML = `<b>${label}</b><br><span style="font-size:11px;color:#cbd8d2">${sub}</span>`
        b.onclick = () => { setHeroAvatar(id); modal.hidden = true }
        list.appendChild(b)
      }
      if (cat === 'all' && !q) for (const p of KERALA_GLB_PRESETS) addBtn(p.id, p.name, p.role)
      for (const c of m.characters) {
        if (cat !== 'all' && c.category !== cat) continue
        if (q && ![c.id, c.name, c.occupation, c.garment_type, c.category].join(' ').toLowerCase().includes(q)) continue
        addBtn(c.id, `${c.id} · ${c.name}`, `${c.occupation} · ${c.garment_type.replaceAll('_', ' ')}`)
      }
    }
    $('k100Cat').onchange = paint; $('k100Search').oninput = paint; paint()
  }
  hdrRight.prepend(btn, document.createTextNode(' '))
}

const maps = new Map(), chunks = new Map(), pending = new Map()
const statsGlobal = { verifiedBuildings: 0, vectorBuildings: 0, barriers: 0, waterways: 0, typologies: {} }

async function fetchData(url) {
  const r = await fetch(url, { signal: AbortSignal.timeout(18000) })
  if (!r.ok) throw Error('Map service ' + r.status)
  return r
}

function ground(x, z) { return dem.sample(x, z) }

function footing(x, z) {
  const obs = objects(bx(x), bz(z))
  const road = obs.find(o => o.w && touches(o, x, z, o.w / 2 + 0.12))
  if (road) {
    let lift = 0.09 + min(road.w / 2, 10) * 0.004
    if (road.bridge) lift += 0.65
    return ground(x, z) + lift
  }
  const sidewalk = obs.some(o => o.w >= 5 && touches(o, x, z, o.w / 2 + 1.39))
  return ground(x, z) + (sidewalk ? 0.157 : 0)
}

function around(x, z, d, fn) {
  const jobs = [dem.ensureAround(x, z, { nearR: 1100, midR: 2600, farR: 5200, fetchFn: fetchData })]
  for (let i = floor(X + (x - d) / unit); i <= floor(X + (x + d) / unit); i++)
    for (let j = floor(Z + (z - d) / unit); j <= floor(Z + (z + d) / unit); j++) jobs.push(fn(i, j))
  return Promise.all(jobs)
}

const widths = { motorway: 12, trunk: 10, primary: 9, secondary: 8, tertiary: 7.4, minor: 5.8, service: 4.4, track: 3.4, path: 1.9 }
let template

function loadTile(i, j) {
  const key = i + ',' + j
  if (maps.has(key)) return
  if (pending.has(key)) return pending.get(key)
  const promise = (async () => {
    const [tx0, tz0, tSize] = frame.tileOriginLocal(i, j, 14)
    const [tileN, tileW] = frame.localToLatLon(tx0, tz0)
    const [tileS, tileE] = frame.localToLatLon(tx0 + tSize, tz0 + tSize)
    const tileBbox = { s: tileS, w: tileW, n: tileN, e: tileE }

    const localData = localRoads(i, j, tx0, tz0, tSize)
    const ovZones = kochiZonesMeta ? findOverlappingZones(kochiZonesMeta, tileS, tileW, tileN, tileE) : []
    const ovTaluks = (!ovZones.length && taluksMeta) ? findOverlappingTaluks(taluksMeta, tileS, tileW, tileN, tileE) : []
    const kochiPromise = Promise.all([
      ...ovZones.map(z => loadZoneBundle(z.id)),
      ...ovTaluks.map(t => loadTalukBundle(t.id)),
    ])
    const res = await fetchData(template.replace('{z}', 14).replace('{x}', i).replace('{y}', j))
    const layers = new VectorTile(new Pbf(new Uint8Array(await res.arrayBuffer()))).layers
    const bins = new Map()
    const roads = await localData
    const roadList = roads || []
    const vectorBuildings = []
    const waterBodies = []
    const barriersList = []

    function insert(obj) {
      const { x0, x1, z0, z1 } = obj, pad = obj.w ? obj.w / 2 + 4 : 1
      for (let b = max(0, floor((x0 - pad) / cell + 16 * (X - i))); b <= min(15, floor((x1 + pad) / cell + 16 * (X - i))); b++)
        for (let c = max(0, floor((z0 - pad) / cell + 16 * (Z - j))); c <= min(15, floor((z1 + pad) / cell + 16 * (Z - j))); c++) {
          const id = b * 16 + c; if (!bins.has(id)) bins.set(id, []); bins.get(id).push(obj)
        }
    }

    // 1. Verified Kochi 4-zone Overpass DB features (priority over vector tiles!)
    const verifiedBuildings = []
    const kochiLanduse = []
    const kochiPois = []
    for (const bundle of await kochiPromise) {
      if (!bundle) continue
      const proj = projectZoneBundle(bundle, frame, T.Vector2, tileBbox)
      for (const bld of proj.buildings) {
        const valid = validateFootprint(bld)
        if (valid) {
          verifiedBuildings.push({ ...valid, originalAttributes: bld.originalAttributes, inferred: bld.inferred })
          statsGlobal.verifiedBuildings++
        }
      }
      for (const w of proj.water) {
        w.waterLevel = computeWaterLevel(w, ground)
        waterBodies.push(w)
        insert(w)
      }
      for (const ww of proj.waterways) {
        const wwW = ww.width || WATERWAY_WIDTHS[ww.kind] || 0
        if (wwW > 0 && ww.pts.length >= 2) {
          const ringArr = bufferPolylineToRing(ww.pts, wwW * 0.5)
          if (ringArr) {
            const loop = ringArr.map(([px, pz]) => new T.Vector2(px, pz))
            const obj = bounds({ type: 'water', kind: ww.kind, loops: [loop], w: 0, verified: true, isWaterway: true })
            obj.waterLevel = computeWaterLevel(obj, ground)
            waterBodies.push(obj)
            insert(obj)
            statsGlobal.waterways++
          }
        }
      }
      for (const br of proj.barriers) {
        if (br.type === 'barrier') {
          barriersList.push(br)
          insert(br)
          statsGlobal.barriers++
        }
      }
      kochiLanduse.push(...proj.landuse)
      kochiPois.push(...proj.pois)
    }

    // 2. OpenFreeMap vector tile fallback features
    for (const type of ['building', 'water', 'transportation']) {
      if (type === 'transportation' && roads) continue
      const layer = layers[type]
      for (let k = 0; k < (layer?.length || 0); k++) {
        const f = layer.feature(k), a = f.properties, w = widths[a.class]
        if (type === 'transportation' && (!w || f.type !== 2 || a.brunnel === 'tunnel') || type === 'building' && a.hide_3d) continue
        const rings = f.loadGeometry()
        for (const group of type === 'transportation' ? rings.map(r => [r]) : classifyRings(rings)) {
          let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity
          const loops = group.map(r => r.map(pt => {
            const [x, z] = frame.tileToLocal(i, j, pt.x, pt.y, f.extent, 14)
            x0 = min(x, x0); x1 = max(x, x1); z0 = min(z, z0); z1 = max(z, z1)
            return new T.Vector2(x, z)
          }))
          const obj = { type, loops, x0, z0, x1, z1, w: type === 'transportation' ? w : 0, kind: a.class || a.type, h: a.render_height || 5, bridge: a.brunnel === 'bridge', verified: false }
          if (type === 'building' && (x1 - x0 < 1 || z1 - z0 < 1)) continue
          if (type === 'building') {
            const valid = validateFootprint(obj)
            if (valid) vectorBuildings.push(valid)
          } else if (type === 'transportation') {
            roadList.push({ ...obj, kind: a.class, source: 'Class estimate', one: !!a.oneway, lanes: w >= 7 ? 2 : 1, drive: w >= 4 })
          } else {
            obj.waterLevel = computeWaterLevel(obj, ground)
            waterBodies.push(obj)
            insert(obj)
          }
        }
      }
    }

    // 3. Merge verified Kochi DB buildings with non-overlapping OpenFreeMap fallback buildings
    const dedupVec = deduplicateVectorBuildings(vectorBuildings, verifiedBuildings)
    statsGlobal.vectorBuildings += dedupVec.length
    const allBuildings = [...verifiedBuildings, ...dedupVec]

    // 4. Clip against road corridors AND water bodies, then resolve building-building overlaps
    const clip = corridor(roadList)
    const clippedBuildings = []
    for (const obj of allBuildings) {
      for (const part of clip(obj)) {
        const valid = validateFootprint(part)
        if (valid) clippedBuildings.push(valid)
      }
    }
    const dryBuildings = clipBuildingsAgainstWater(clippedBuildings, waterBodies)
    const cleanBuildings = resolveBuildingOverlaps(dryBuildings)
    for (const cb of cleanBuildings) insert(cb)
    for (const o of roadList) insert(bounds(o))

    // 5. Populate POIs & landuse (vector tiles + verified Kochi DB landuse & POIs)
    populate(layers, bins, tx0, tz0, tSize, touches, segment)
    for (const lu of kochiLanduse) {
      for (let bi = max(0, floor((lu.x0 - tx0) * 16 / tSize)); bi <= min(15, floor((lu.x1 - tx0) * 16 / tSize)); bi++)
        for (let bj = max(0, floor((lu.z0 - tz0) * 16 / tSize)); bj <= min(15, floor((lu.z1 - tz0) * 16 / tSize)); bj++) {
          const bid = 16 * bi + bj
          if (!bins.zones.has(bid)) bins.zones.set(bid, [])
          bins.zones.get(bid).unshift(lu)
        }
    }
    for (const kp of kochiPois) {
      if (kp.x < tx0 || kp.x >= tx0 + tSize || kp.z < tz0 || kp.z >= tz0 + tSize) continue
      const exists = bins.places.some(p => hypot(p.x - kp.x, p.z - kp.z) < 8 && p.name.toLowerCase() === kp.name.toLowerCase())
      if (!exists) {
        const grp = /school|college|university/.test(kp.kind || '') ? 'Education'
          : /restaurant|cafe|bakery|fast_food/.test(kp.kind || '') ? 'Food'
            : /hospital|clinic|pharmacy/.test(kp.kind || '') ? 'Health'
              : /hotel|guest_house|hostel/.test(kp.kind || '') ? 'Stay'
                : kp.shop ? 'Shops' : 'Services'
        const placeObj = { name: kp.name, local: kp.nameMl || kp.name, kind: kp.kind || 'poi', group: grp, x: kp.x, z: kp.z, verified: true }
        bins.places.push(placeObj)
        // Attach directly to containing verified building
        const bi = floor((kp.x - tx0) * 16 / tSize), bj = floor((kp.z - tz0) * 16 / tSize)
        const host = (bins.get(bi * 16 + bj) || []).find(o => o.type === 'building' && touches(o, kp.x, kp.z, 0))
        if (host) {
          placeObj.house = host
          ;(host.places ??= []).push(placeObj)
        }
      }
    }

    await streetNodes(bins, key, tx0, tz0, tSize)
    const [tileMidLat, tileMidLon] = frame.localToLatLon(tx0 + tSize * 0.5, tz0 + tSize * 0.5)
    const tileLoc = resolver ? resolver.resolve(tileMidLat, tileMidLon) : null
    bins.zoneId = ovZones[0]?.id || null
    bins.zoneCharacter = ovZones[0]?.character || ovTaluks[0]?.character || tileLoc?.archetype || null
    bins.archetype = tileLoc?.archetype || ovTaluks[0]?.character || null
    bins.districtSignSlots = tileLoc?.districtIdentity?.signSlots || null
    bins.districtAccent = tileLoc?.districtIdentity?.accentHex || null
    maps.set(key, bins)
  })().finally(() => pending.delete(key))
  pending.set(key, promise); return promise
}

function objects(b, c) { return maps.get((b >> 4) + ',' + (c >> 4))?.get((b & 15) * 16 + (c & 15)) || [] }
const bx = x => frame.cellX(x), bz = z => frame.cellZ(z)

function segment(x, z, a, b) {
  const dx = b.x - a.x, dz = b.y - a.y, t = max(0, min(1, ((x - a.x) * dx + (z - a.y) * dz) / (dx * dx + dz * dz || 1)))
  return [a.x + dx * t, b.y - dz * (1 - t)]
}

function touches(o, x, z, r) {
  if (!o.loops) return false
  if (x < o.x0 - r || x > o.x1 + r || z < o.z0 - r || z > o.z1 + r) return false
  let inside = false
  for (const ring of o.loops) for (let i = 1; i < ring.length; i++) {
    const a = ring[i - 1], b = ring[i]
    if (o.type !== 'transportation' && (a.y > z) !== (b.y > z) && x < (b.x - a.x) * (z - a.y) / (b.y - a.y) + a.x) inside = !inside
    if (r > 0) { const [u, v] = segment(x, z, a, b); if ((x - u) ** 2 + (z - v) ** 2 < r * r) return true }
  }
  return inside
}

function blocked(x, z, r = 0.48) {
  const b = bx(x), c = bz(z), obs = objects(b, c)
  if (!maps.has((b >> 4) + ',' + (c >> 4))) return true
  if (obs.some(o => o.type === 'building' && touches(o, x, z, r))) return true
  if (obs.some(o => o.fences?.some(([a, b]) => { const [u, v] = segment(x, z, a, b); return hypot(u - x, v - z) < r + 0.16 }))) return true
  if (obs.some(o => o.poles?.some(p => hypot(p.x - x, p.z - z) < r + 0.105))) return true
  if (obs.some(o => o.type === 'water' && touches(o, x, z, r)) && !obs.some(o => o.bridge && touches(o, x, z, o.w / 2))) return true
  return chunks.get(b + ',' + c)?.trees.some(t => hypot(t.x - x, t.z - z) < r + 0.19)
}

let spawn
function findSpawn() {
  let best = 185
  for (let b = bx(0) - 2; b <= bx(0) + 2; b++) for (let c = bz(0) - 2; c <= bz(0) + 2; c++)
    for (const o of objects(b, c)) {
      if (o.type !== 'transportation') continue
      const ring = o.loops[0]
      for (let i = 1; i < ring.length; i++) {
        const a = ring[i - 1], d = ring[i], [x, z] = segment(0, 0, a, d), score = hypot(x, z) + max(0, 6 - o.w) * 6
        if (score < best && !blocked(x, z, 1)) {
          let angle = Math.atan2(d.x - a.x, a.y - d.y)
          if (cos(angle - yaw) < 0) angle += PI
          spawn = { x, z, angle }; best = score
        }
      }
    }
  if (args.has('poi')) {
    const poi = [...maps.values()].flatMap(m => m.places || []).find(p => p.name === args.get('name') && hypot(p.x, p.z) < 3)
    if (poi) {
      const f = poi.house?.front
      if (f) {
        for (const dist of [9, 7, 5, 4, 12, 3]) for (const s of [0, -2, 2, -4, 4]) {
          const x = f.x + dist * f.nx + s * f.nz, z = f.z + dist * f.nz - s * f.nx
          if (blocked(x, z, 0.85) || blocked(x + 4 * f.nx, z + 4 * f.nz, 0.5)) continue
          if ([0.2, 0.4, 0.6, 0.8].some(t => blocked(f.x + (x - f.x) * t, f.z + (z - f.z) * t, 0.25))) continue
          spawn = { x, z, angle: Math.atan2(f.x - x, z - f.z) }
          return
        }
      }
      if (spawn) spawn.angle = Math.atan2(poi.x - spawn.x, spawn.z - poi.z)
    }
  }
  if (!spawn) for (let r = 0; r < 680 && !spawn; r += 6) for (let a = 0; a < 6.28; a += 0.12) {
    const x = r * cos(a), z = r * sin(a); if (!blocked(x, z, 1)) { spawn = { x, z, angle: yaw }; break }
  }
  if (!spawn) throw Error('No dry landing nearby. Select land on the map.')
}

const tex = new T.TextureLoader()
function surface(path, color = 0xffffff, rough = 1.0, useRoughMap = true) {
  const map = tex.load('assets/textures/' + path + '_Color.jpg')
  map.wrapS = map.wrapT = T.RepeatWrapping; map.colorSpace = T.SRGBColorSpace; map.anisotropy = 4
  const normalMap = tex.load('assets/textures/' + path + '_NormalGL.jpg')
  normalMap.wrapS = normalMap.wrapT = T.RepeatWrapping
  const opts = { map, color, normalMap, normalScale: new T.Vector2(0.68, 0.68), roughness: rough, metalness: 0, side: T.DoubleSide, vertexColors: true }
  if (useRoughMap) {
    const roughnessMap = tex.load('assets/textures/' + path + '_Roughness.jpg')
    roughnessMap.wrapS = roughnessMap.wrapT = T.RepeatWrapping
    opts.roughnessMap = roughnessMap
  }
  return new T.MeshStandardMaterial(opts)
}

const mats = {
  grass: surface('grass/Grass004', 0xb0b87f, 0.98, false),
  street: surface('asphalt/Asphalt012_1K-JPG', 0xffffff, 0.94),
  walls: surface('plaster/Plaster001_1K-JPG', 0xfcfaf4, 0.94),
  roof: surface('roof/RoofingTiles013A', 0xe6926a, 0.84),
  trim: new T.MeshLambertMaterial({ side: T.DoubleSide, vertexColors: true }),
  lake: new T.MeshPhongMaterial({ color: 0x1d6870, side: T.DoubleSide, shininess: 92, specular: 0xffe4aa, vertexColors: true, transparent: true, opacity: 0.93 }),
  sand: surface('sand/Ground054', 0xf3d6ab, 0.98, false),
  rock: surface('rock/Ground111', 0xb9a087, 0.98, false),
  pavers: surface('pavers/PavingStones092_1K-JPG', 0xd8967c, 0.98, false),
  wood: surface('wood/Wood099', 0x956339, 0.88),
  glass: new T.MeshStandardMaterial({ roughness: 0.16, metalness: 0.25, vertexColors: true, side: T.DoubleSide }),
}
Object.assign(mats, architecturalMaterials(tex))
const wetSurface = finishes(mats), draw = cameraPass(renderer, cam, scene)

// Upgraded Kerala Backwater & Coastal Water Shader (dual-wave normal + Fresnel sky reflection)
const waveTime = { value: 0 }
mats.lake.onBeforeCompile = shader => {
  shader.uniforms.waveTime = waveTime
  shader.fragmentShader = 'uniform float waveTime;\n' + shader.fragmentShader
    .replace('#include <normal_fragment_maps>', `
      #include <normal_fragment_maps>
      vec2 wp=vViewPosition.xy+.6*vViewPosition.zz;
      float w1=.058*sin(wp.x*4.2+wp.y*1.4+waveTime*1.35)+.038*sin(wp.y*3.1-waveTime*1.1);
      float w2=.029*cos(wp.y*8.6+wp.x*2.7+waveTime*2.1);
      normal=normalize(normal+vec3(w1+w2,.034*cos(wp.y*6.2+waveTime*1.5),.016));
    `)
    .replace('#include <dithering_fragment>', `
      float fresBase=clamp(1.-max(0.,dot(normal,normalize(vViewPosition))),0.0001,1.);
      float fres=pow(fresBase,3.2);
      gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.56,.72,.80),fres*.46);
      #include <dithering_fragment>
    `)
}

class Batch {
  constructor() { this.p = []; this.uv = []; this.c = [] }
  tri(a, b, c, color, scale = 4, wall = false) {
    const col = new T.Color(color)
    for (const v of [a, b, c]) {
      this.p.push(...v); this.c.push(col.r, col.g, col.b)
      this.uv.push((v[0] + (wall ? v[2] * 0.73 : 0)) / scale, (wall ? v[1] : v[2]) / scale)
    }
  }
  quad(a, b, c, d, color = 0xffffff, scale = 4, wall = false) { this.tri(a, b, c, color, scale, wall); this.tri(a, c, d, color, scale, wall) }
  add(group, mat, shadow = false) {
    if (!this.p.length) return
    const g = new T.BufferGeometry()
    for (const [key, arr, n] of [['position', this.p, 3], ['color', this.c, 3], ['uv', this.uv, 2]]) g.setAttribute(key, new T.Float32BufferAttribute(arr, n))
    if (this.slots) g.setAttribute('slot', new T.Float32BufferAttribute(this.slots, 1))
    g.computeVertexNormals(); const m = new T.Mesh(g, mat); m.receiveShadow = true; m.castShadow = shadow; group.add(m)
  }
}

// 3-tier LOD biome-shaded terrain rings (near 3m, mid 12m, far 48m)
function terrain(x, z, n, step, dropY, receiveShadow) {
  const g = new T.PlaneGeometry(n * step, n * step, n, n).rotateX(-PI / 2)
  const p = g.attributes.position, uv = g.attributes.uv, colors = []
  const isUrban = Boolean(activeZone)
  for (let i = 0; i < p.count; i++) {
    const a = p.getX(i) + x, b = p.getZ(i) + z, h = ground(a, b)
    const sl = dropY > 1 ? 0.1 : dem.slope(a, b, 3.0)
    p.setXYZ(i, a, h - dropY, b); uv.setXY(i, a / 5, b / 5)
    colors.push(...terrainBiomeColor(a, b, h, sl, isUrban))
  }
  g.setAttribute('color', new T.Float32BufferAttribute(colors, 3)); g.computeVertexNormals()
  const mesh = new T.Mesh(g, mats.grass); mesh.receiveShadow = receiveShadow; scene.add(mesh); return mesh
}

let landNear, landMid, landFar
function recenter() {
  for (const m of [landNear, landMid, landFar]) if (m) { scene.remove(m); m.geometry.dispose() }
  const x = Math.round(player.x / 100) * 100, z = Math.round(player.z / 100) * 100
  landNear = terrain(x, z, 180, 3, 0.055, true)
  landMid = terrain(x, z, 150, 12, 0.42, true)
  landFar = terrain(x, z, 160, 48, 3.8, false)
  landNear.userData = { x, z }
}

function build(o, batches, prop) {
  const { walls, roof, trim, street, lake, pavers, glass, wood, masonry } = batches
  if (o.type === 'barrier') {
    emitVerifiedBarrier(o, { masonry, walls, metal: batches.metal }, ground)
    return
  }
  if (!o.loops || !o.loops[0]) return
  const ring = o.loops[0]
  if (o.type === 'transportation') {
    o.poles = []
    for (let i = 1; i < ring.length; i++) {
      const a = ring[i - 1], b = ring[i], dx = b.x - a.x, dz = b.y - a.y, len = hypot(dx, dz)
      if (len < 0.02) continue
      const isBridge = Boolean(o.bridge && len > 6)
      const bridgeLift = t => isBridge ? bridgeProfileBoost(t, len, 1.25) : 0
      const point = (t, r, h) => {
        const x = a.x + dx * t - dz / len * r, z = a.y + dz * t + dx / len * r
        return [x, ground(x, z) + bridgeLift(t) + h, z]
      }
      // KSEB concrete poles, cross-arms, streetlights & sagging cables
      if (o.w >= 4.5 && len > 13) {
        const side = o.w * 0.5 + 1.18, n = Math.ceil(len / 29)
        const at = (k, r, h) => point(k / n, side + r, h)
        for (let j = 0; j <= n; j++) {
          const [x, , z] = at(j, 0, 0)
          if (objects(bx(x), bz(z)).some(item => item !== o && item.w && touches(item, x, z, item.w * 0.5 + 0.35))) continue
          if (o.poles.some(p => hypot(p.x - x, p.z - z) < 8)) continue
          o.poles.push({ x, z })
          for (let pa = 0; pa < 6; pa++) {
            const pole = (k, y) => [x + 0.091 * cos(k * PI / 3), ground(x, z) + bridgeLift(j / n) + y, z + 0.091 * sin(k * PI / 3)]
            trim.quad(pole(pa, -0.3), pole(pa + 1, -0.3), pole(pa + 1, 7.1), pole(pa, 7.1), 0x847d6f)
            trim.quad(pole(pa, 0.28), pole(pa + 1, 0.28), pole(pa + 1, 0.92), pole(pa, 0.92), 0x242728)
          }
          trim.quad(at(j, -0.8, 6.77), at(j, 0.8, 6.77), at(j, 0.8, 6.87), at(j, -0.8, 6.87), 0x47372d)
          trim.quad(at(j, 0, 5.5), at(j, -1.6, 6.04), at(j, -1.6, 6.12), at(j, 0, 5.59), 0x686f68)
          trim.quad(at(j, -1.45, 6.02), at(j, -2.13, 6.02), at(j, -2.13, 6.16), at(j, -1.45, 6.16), 0xc7ba97)
          if (j === n) continue
          for (const offset of [-0.68, 0, 0.68]) {
            const pA = at(j, offset, 6.93), pB = at(j + 1, offset, 6.93)
            const wire = (t, h) => [pA[0] + (pB[0] - pA[0]) * t, pA[1] + (pB[1] - pA[1]) * t - 0.45 * sin(t * PI) + h, pA[2] + (pB[2] - pA[2]) * t]
            for (let k = 0; k < 6; k++) trim.quad(wire(k / 6, 0), wire((k + 1) / 6, 0), wire((k + 1) / 6, 0.024), wire(k / 6, 0.024), 0x201f21)
          }
        }
      }
      const n = Math.ceil(len / 3), w = o.w / 2, level = 0.09 + min(w, 10) * 0.004
      if (i >= 1) {
        const arc = j => { const u = a.x + w * cos(j * PI / 7), v = a.y + w * sin(j * PI / 7); return [u, ground(u, v) + level + 0.007, v] }
        for (let j = 0; j < 14; j++) street.tri(point(0, 0, level + 0.007), arc(j), arc(j + 1), o.unpaved || o.w < 3 ? 0xe3bc82 : 0xffffff)
      }
      for (let k = 0; k < n; k++) {
        const t = k / n, u = (k + 1) / n
        function strip(mat, l, r, h, color, from = t, to = u) { mat.quad(point(from, l, h), point(to, l, h), point(to, r, h), point(from, r, h), color) }
        strip(street, -w, w, level, o.unpaved || o.w < 3 ? 0xe3bc82 : 0xffffff, t - 0.13 / n, u + 0.13 / n)

        // Road embankment / retaining skirt so roads NEVER float over slopes or DEM noise
        for (const sign of [-1, 1]) {
          trim.quad(point(t, sign * w, level), point(u, sign * w, level), point(u, sign * w, -0.78), point(t, sign * w, -0.78), 0x6c655c)
        }
        // Bridge deck underside + support piers every ~14 m
        if (isBridge) {
          strip(trim, -w - 1.4, w + 1.4, level - 0.48, 0x7c7870, t, u)
          if (k > 0 && k < n - 1 && (k * 3) % 14 < 3) {
            const [px, py, pz] = point(t, 0, 0)
            for (const ps of [-w * 0.65, w * 0.65]) {
              const [sx, , sz] = point(t, ps, 0)
              trim.quad([sx - 0.45, ground(sx, sz) - 3.5, sz], [sx + 0.45, ground(sx, sz) - 3.5, sz], [sx + 0.45, py + level - 0.45, sz], [sx - 0.45, py + level - 0.45, sz], 0x827d75)
              trim.quad([sx, ground(sx, sz) - 3.5, sz - 0.45], [sx, ground(sx, sz) - 3.5, sz + 0.45], [sx, py + level - 0.45, sz + 0.45], [sx, py + level - 0.45, sz - 0.45], 0x757068)
            }
          }
        }

        const mx = a.x + dx * (t + u) * 0.5, mz = a.y + dz * (t + u) * 0.5
        const junction = objects(bx(mx), bz(mz)).some(q => q !== o && q.w >= 3 && touches(q, mx, mz, q.w / 2 + 1.65))
        if (junction) continue
        for (const sign of [-1, 1]) {
          strip(trim, sign * w, sign * (w + 0.32), 0.012, 0x946542)
          if (w >= 2.5) {
            const curb = sign * (w + 0.15), edge = sign * (w + 1.4)
            const [px, , pz] = point((t + u) / 2, edge, 0)
            const conflict = objects(bx(px), bz(pz)).some(q => q !== o && q.w && touches(q, px, pz, q.w / 2 + 0.21))
            if (conflict) continue
            strip(pavers, curb, edge, 0.157, 0xe8ddc9)
            strip(trim, sign * w, curb, 0.166, 0xb6afa0)
            for (const [r, Y, h] of [[sign * w, 0.166, 0.01], [edge, 0.157, -0.78], [curb, 0.166, 0.157]]) {
              trim.quad(point(t, r, Y), point(u, r, Y), point(u, r, h), point(t, r, h), 0x877f72)
            }
            if (o.bridge) {
              if (k === 0 && len > 7 && sign === 1 && o.w >= 7) prop('barrier', point(0, edge + 0.36, 0.012), -Math.atan2(dz, dx))
              const r = edge - sign * 0.09
              trim.quad(point(t, r, 0.68), point(u, r, 0.68), point(u, r, 0.98), point(t, r, 0.98), 0x989893)
              trim.quad(point(t, r, 0.15), point(t + 0.05 / n, r, 0.15), point(t + 0.05 / n, r, 1.04), point(t, r, 1.04), 0x645f57)
            }
            if (k % 6 === 2) {
              strip(trim, sign * (w + 0.19), sign * (w + 0.54), 0.164, 0x343735, t, t + 0.28 / n)
              for (let slot = 0; slot < 7; slot++) strip(trim, sign * (w + 0.2), sign * (w + 0.53), 0.167, 0x777168, t + 0.04 * slot / n, t + (0.04 * slot + 0.012) / n)
            }
            if (k % 11 === 4 && sign === 1 && w >= 2.8) {
              const [mx0, , mz0] = point((t + u) * 0.5, w - 0.82, 0), my0 = ground(mx0, mz0) + bridgeLift((t + u) * 0.5) + level + 0.015
              for (let mj = 0; mj < 10; mj++) {
                const a0 = mj * PI / 5, a1 = (mj + 1) * PI / 5
                trim.tri([mx0, my0, mz0], [mx0 + 0.34 * cos(a0), my0, mz0 + 0.34 * sin(a0)], [mx0 + 0.34 * cos(a1), my0, mz0 + 0.34 * sin(a1)], 0x2e3133)
              }
            }
          }
          if (w >= 3) strip(trim, sign * (w - 0.21), sign * (w - 0.11), level + 0.022, 0xebe2c4)
        }
        if (o.lanes >= 2 && k % 2 === 0) for (let lane = 1; lane < o.lanes; lane++) {
          const r = w * (lane * 2 / o.lanes - 1)
          strip(trim, r - 0.06, r + 0.06, level + 0.026, 0xfff0cd, t, t + 0.73 / n)
        }
      }
    }
    return
  }
  if (o.type === 'water') {
    const loops = o.loops.map(loop => loop.slice())
    const faces = T.ShapeUtils.triangulateShape(loops[0], loops.slice(1))
    const points = loops.flat()
    const wLevel = o.waterLevel ?? computeWaterLevel(o, ground)
    for (const face of faces) {
      lake.tri(...face.map(i => [points[i].x, wLevel, points[i].y]), 0xffffff)
    }
    // Stone shoreline retaining wall along canals/wharves where bank rises above water
    const edgeLoop = loops[0]
    for (let i = 1; i < edgeLoop.length; i++) {
      const a = edgeLoop[i - 1], c = edgeLoop[i]
      if (a.distanceTo(c) < 0.8) continue
      const ga = ground(a.x, a.y), gc = ground(c.x, c.y)
      if (max(ga, gc) - wLevel > 0.32) {
        trim.quad([a.x, wLevel - 0.45, a.y], [c.x, wLevel - 0.45, c.y], [c.x, max(gc, wLevel + 0.12), c.y], [a.x, max(ga, wLevel + 0.12), a.y], 0x8a7d6c)
      }
    }
  }
}

function clear(x, z, r, except) {
  return !objects(bx(x), bz(z)).some(o => o !== except && o.loops && touches(o, x, z, r + (o.w ? o.w * 0.5 + 0.42 : 0)))
}
function release(group) {
  group.removeFromParent()
  group.traverse(m => { if (m.isInstancedMesh) m.dispose(); else if (!m.userData?.sharedAsset) m.geometry?.dispose() })
}
function facades(block, near) {
  const group = new T.Group(), items = {}
  const bat = Object.fromEntries(['signs', 'walls', 'trim', 'glass', 'wood', 'masonry', 'metal', 'roof'].map(key => [key, new Batch()]))
  const prop = (type, p, a) => (items[type] ??= []).push([p, a])
  for (const o of block.houses) {
    o.fences = []
    construct(o, bat, { ground, geo, clear, prop }, near)
  }
  for (const [key, b] of Object.entries(bat)) b.add(group, mats[key], key !== 'glass')
  if (block.mesh) release(block.mesh)
  block.parent.add(group); block.mesh = group; block.near = near
  decorate(group, items)
}
function blocksFor(obs, group, id) {
  const blocks = new Map()
  for (const o of obs) {
    if (o.type !== 'building' || owned.has(o)) continue
    const x = (o.x0 + o.x1) / 2, z = (o.z0 + o.z1) / 2, u = (floor(x / 48) + 0.5) * 48, v = (floor(z / 48) + 0.5) * 48
    const key = u + ',' + v
    if (!blocks.has(key)) blocks.set(key, { x: u, z: v, parent: group, houses: [], radius: 0 })
    const block = blocks.get(key)
    block.houses.push(o); block.radius = max(block.radius, min(100, hypot(o.x1 - o.x0, o.z1 - o.z0) / 2))
    owned.set(o, id)
  }
  for (const block of blocks.values()) facades(block, hypot(block.x - player.x, block.z - player.z) < 118 + block.radius)
  return [...blocks.values()]
}

function rng(seed) { return () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296 } }
const leafMaterial = createLeafTexture(T)
const vegAssets = createKeralaVegetationAssets(T, Batch, mats, leafMaterial)
const { bark, palmGeo, otherPalm, arecaGeo, trunkGeo, broadGeo, rainTrunkGeo, rainCanopyGeo, teaGeo, bananaGeo, grassGeo } = vegAssets
const VEG_GEO_SET = new Set([palmGeo, otherPalm, arecaGeo, trunkGeo, broadGeo, rainTrunkGeo, rainCanopyGeo, teaGeo, bananaGeo, grassGeo])

function instance(group, geometry, items) {
  if (!items.length) return
  const mat = (geometry === trunkGeo || geometry === rainTrunkGeo)
    ? bark
    : (geometry === teaGeo || geometry === broadGeo || geometry === rainCanopyGeo) ? leafMaterial : mats.trim
  const mesh = new T.InstancedMesh(geometry, mat, items.length), o = new T.Object3D()
  items.forEach(({ x, z, size, angle }, i) => {
    o.position.set(x, ground(x, z), z); o.rotation.y = angle; o.scale.setScalar(size); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix)
  })
  mesh.castShadow = geometry !== grassGeo; mesh.receiveShadow = true; group.add(mesh)
}

const owned = new Map()
function addCell(b, c) {
  const id = b + ',' + c
  if (chunks.has(id) || !maps.has((b >> 4) + ',' + (c >> 4))) return
  const tileData = maps.get((b >> 4) + ',' + (c >> 4))
  const group = new T.Group(), obs = objects(b, c), trees = [], tufts = [], highTrees = [], rainTrees = [], palms = [], arecas = [], shrubs = [], bananas = [], rand = rng(b * 397 + c)
  const batches = Object.fromEntries(['metal', 'pavers', 'glass', 'wood', 'walls', 'roof', 'trim', 'street', 'lake', 'masonry'].map(k => [k, new Batch()]))
  const items = {}, prop = (type, p, a) => (items[type] ??= []).push([p, a])
  const glbItems = {}, glbProp = (type, p, a = 0, s = 1) => (glbItems[type] ??= []).push([p, a, s])
  const points = tileData.features?.get((b & 15) * 16 + (c & 15)) || []
  fittings(points, batches, obs, { segment, ground, clear, prop, glbProp })
  const cellZones = tileData.zones?.get((b & 15) * 16 + (c & 15)) || []
  const cellRoads = obs.filter(q => q.w >= 2.8)
  const hasWater = obs.some(q => q.type === 'water')
  for (const o of obs) if (o.type === 'building' && !owned.has(o)) {
    orient(o, obs, segment)
    const x = (o.x0 + o.x1) / 2, z = (o.z0 + o.z1) / 2
    o.zoneCharacter = o.zoneCharacter || tileData.zoneCharacter || tileData.archetype || null
    o.districtSignSlots = tileData.districtSignSlots || null
    o.districtAccent = tileData.districtAccent || null
    o.area = cellZones.find(t => ['commercial', 'retail', 'industrial'].includes(t.kind) && touches(t, x, z, 0))?.kind
    o.typology = classifyZoneAndTypology(o, {
      zoneId: o.zoneId || tileData.zoneId,
      zoneCharacter: o.zoneCharacter,
      zones: cellZones,
      roads: cellRoads,
      nearWater: hasWater,
    })
    statsGlobal.typologies[o.typology] = (statsGlobal.typologies[o.typology] || 0) + 1
  }
  const blocks = blocksFor(obs, group, id)
  for (const o of obs) if (o.type !== 'building' && !owned.has(o)) { build(o, batches, prop); owned.set(o, id) }
  for (const [key, batch] of Object.entries(batches)) batch.add(group, mats[key], ['walls', 'roof', 'trim', 'masonry'].includes(key))

  const [x0, z0] = frame.cellOrigin(b, c)
  const zones = tileData.zones?.get((b & 15) * 16 + (c & 15)) || []
  const landAt = (x, z) => zones.find(o => touches(o, x, z, 0))?.kind
  const uses = Array.from({ length: 256 }, (_, i) => landAt(x0 + (i % 16 + 0.5) * cell / 16, z0 + (floor(i / 16) + 0.5) * cell / 16))
  const use = (x, z) => uses[(floor((x - x0) * 16 / cell) & 15) + 16 * (floor((z - z0) * 16 / cell) & 15)]

  const patches = {}
  const surfaces = { sand: 'sand', beach: 'sand', rock: 'rock', quarry: 'rock', bare_rock: 'rock', parking: 'street', bus_station: 'street', industrial: 'pavers', school: 'pavers', hospital: 'pavers', retail: 'pavers', commercial: 'pavers', railway: 'rock', farmland: 'grass', wood: 'grass', pitch: 'grass', park: 'grass' }
  if (zones.some(o => surfaces[o.kind])) {
    const step = cell / 32
    const pt = (i, j) => { const x = x0 + i * step, z = z0 + j * step; return [x, ground(x, z) - 0.016, z] }
    for (let j = 0; j < 32; j++) for (let i = 0; i < 32; i++) {
      const kind = landAt(x0 + (i + 0.5) * step, z0 + (j + 0.5) * step), key = surfaces[kind]
      if (!key) continue
      const tint = kind === 'wood' ? 0x718465 : kind === 'farmland' ? 0xe3cb84 : key === 'grass' ? 0xa9c592 : key === 'pavers' ? 0xd7cbbc : 0xffffff
      const batch = patches[key] ??= new Batch()
      batch.quad(pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1), tint, 5)
    }
    for (const [key, patch] of Object.entries(patches)) patch.add(group, mats[key])
  }

  // Biome & Kochi-zone aware Kerala vegetation placement
  const cellElev = ground(x0 + cell * 0.5, z0 + cell * 0.5)
  const vp = vegetationProfile({ zoneCharacter: tileData.zoneCharacter, elev: cellElev })
  for (let i = 0; i < 920; i++) {
    const x = x0 + rand() * cell, z = z0 + rand() * cell
    const kind = use(x, z)
    const isRes = kind === 'residential' || !kind
    const isInst = ['school', 'college', 'hospital'].includes(kind)
    const bldgPad = isRes ? 1.8 : 2.75
    if (hypot(x - spawn.x, z - spawn.z) < 2.4 || obs.some(o => o.loops && touches(o, x, z, o.w ? o.w * 0.5 + 1.85 : o.type === 'building' ? bldgPad : 1.75))) continue
    if (['pitch', 'stadium', 'industrial', 'playground', 'parking', 'bus_station', 'railway', 'sand', 'rock'].includes(kind)) continue
    const lp = vegetationProfile({ zoneCharacter: tileData.zoneCharacter, landuseKind: kind, elev: cellElev })
    if (i < lp.treeCount) {
      const item = { x, z, size: 0.72 + rand() * 0.78, angle: rand() * 6.28 }
      trees.push(item)
      const rv = rand()
      if (rv < lp.rainChance) rainTrees.push({ ...item, size: 0.85 + rand() * 0.45 })
      else if (rv < lp.rainChance + lp.palmChance) palms.push(item)
      else if (rv < lp.rainChance + lp.palmChance + lp.arecaChance) arecas.push({ ...item, size: 0.82 + rand() * 0.38 })
      else highTrees.push(item)
    } else if (i < lp.shrubLimit && !isInst) {
      const item = { x, z, size: 0.8 + rand() * 0.65, angle: rand() * 6.28 }
      if (rand() < lp.bananaChance && cellElev < 600) bananas.push(item)
      else shrubs.push(item)
    } else if (!isInst && rand() < lp.tuftDensity) {
      tufts.push({ x, z, size: 0.75 + rand() * 0.6, angle: rand() * 6.28 })
    }
  }
  if (cellElev > 620 && uses.includes('farmland')) {
    for (let j = 0; j < 36; j++) for (let i = 0; i < 67; i++) {
      const x = x0 + i * cell / 67, z = z0 + j * cell / 36 + 1.9 * sin(x * 0.072)
      if (use(x, z) !== 'farmland' || obs.some(o => o.w && touches(o, x, z, o.w * 0.5 + 1.86))) continue
      shrubs.push({ x, z, angle: rand() * PI, size: 1.15 + rand() * 0.32 })
    }
  }
  instance(group, bananaGeo, bananas)
  instance(group, palmGeo, palms.filter((_, i) => i % 2))
  instance(group, otherPalm, palms.filter((_, i) => i % 2 === 0))
  instance(group, arecaGeo, arecas)
  instance(group, trunkGeo, highTrees); instance(group, broadGeo, highTrees)
  instance(group, rainTrunkGeo, rainTrees); instance(group, rainCanopyGeo, rainTrees)
  instance(group, teaGeo, shrubs)
  instance(group, grassGeo, tufts)
  // Statewide regional GLB detail placement (boats, moss rocks, crops/shrubs, roadside signs, rural fauna)
  const archKey = tileData.zoneCharacter || tileData.archetype || null
  const archSpec = resolver?.profiles?.archetypes?.[archKey] || null
  const isHighland = archKey === 'western_ghats_highland' || archKey === 'foothill_plantation' || cellElev > 180
  const isWaterRegion = ['backwater_lowland', 'coastal_heritage', 'malabar_laterite_coast', 'travancore_heritage_capital', 'kochi_metro_urban'].includes(archKey)
  const isAgriRegion = ['palakkad_plains', 'backwater_lowland', 'western_ghats_highland', 'foothill_plantation', 'thrissur_cultural', 'malabar_midland_town'].includes(archKey)
  const isFaunaRegion = ['palakkad_plains', 'western_ghats_highland', 'foothill_plantation', 'malabar_midland_town', 'thrissur_cultural'].includes(archKey)

  // 1. Real watercraft GLBs on wide water bodies
  if (hasWater) {
    const boatPool = archSpec?.glbSets?.boats?.length ? archSpec.glbSets.boats : (isWaterRegion ? ['boat', 'sailboat', 'lifeboat'] : ['boat'])
    let boatCount = 0
    const waterList = obs.filter(q => q.type === 'water' && q.loops?.[0])
    for (const wObj of waterList) {
      if (boatCount >= 3) break
      const bw = wObj.x1 - wObj.x0, bd = wObj.z1 - wObj.z0
      if (bw * bd < 400) continue
      const wx0 = max(x0 + 4, wObj.x0 + 3), wx1 = min(x0 + cell - 4, wObj.x1 - 3)
      const wz0 = max(z0 + 4, wObj.z0 + 3), wz1 = min(z0 + cell - 4, wObj.z1 - 3)
      if (wx1 <= wx0 || wz1 <= wz0) continue
      const wLevel = wObj.waterLevel ?? computeWaterLevel(wObj, ground)
      for (let t = 0; t < 12 && boatCount < 3; t++) {
        const bxPos = wx0 + rand() * (wx1 - wx0), bzPos = wz0 + rand() * (wz1 - wz0)
        if (!touches(wObj, bxPos, bzPos, 0)) continue
        if (cellRoads.some(r => touches(r, bxPos, bzPos, r.w * 0.5 + 4))) continue
        const bKey = boatPool[floor(rand() * boatPool.length)]
        glbProp(bKey, [bxPos, wLevel + 0.02, bzPos], rand() * PI * 2, 0.92 + rand() * 0.28)
        boatCount++
      }
    }
  }

  // 2. Highland & slope moss rocks / boulders
  const rockPool = archSpec?.glbSets?.rocks?.length ? archSpec.glbSets.rocks : (isHighland ? ['moss_rock_1', 'moss_rock_2', 'rock_1'] : [])
  if (rockPool.length && (isHighland || rand() < 0.45)) {
    const rockTarget = isHighland ? 6 : 2
    let rockCount = 0
    for (let t = 0; t < 40 && rockCount < rockTarget; t++) {
      const rx = x0 + 2 + rand() * (cell - 4), rz = z0 + 2 + rand() * (cell - 4)
      const slope = hypot(ground(rx + 2, rz) - ground(rx - 2, rz), ground(rx, rz + 2) - ground(rx, rz - 2)) * 0.25
      if (!isHighland && slope < 0.16) continue
      if (hypot(rx - spawn.x, rz - spawn.z) < 5) continue
      if (obs.some(o => o.loops && touches(o, rx, rz, o.w ? o.w * 0.5 + 2.5 : 2.8))) continue
      const rKey = rockPool[floor(rand() * rockPool.length)]
      glbProp(rKey, [rx, ground(rx, rz) - 0.18, rz], rand() * PI * 2, 0.72 + rand() * 0.75)
      rockCount++
    }
  }

  // 3. Regional crop patches & shrubs on clear rural/farmland landuse
  const cropPool = archSpec?.glbSets?.crops?.length ? archSpec.glbSets.crops : (isAgriRegion ? ['bush_1', 'crop_paddy'] : ['bush_1'])
  let cropCount = 0
  for (let t = 0; t < 44 && cropCount < (isAgriRegion ? 10 : 4); t++) {
    const cx = x0 + 2 + rand() * (cell - 4), cz = z0 + 2 + rand() * (cell - 4)
    const kind = use(cx, cz)
    const ruralPatch = kind === 'farmland' || kind === 'meadow' || kind === 'orchard' || kind === 'wood' || kind === 'forest'
    if (!ruralPatch && (!isAgriRegion || (kind && kind !== 'residential' && kind !== 'park'))) continue
    if (hypot(cx - spawn.x, cz - spawn.z) < 4) continue
    if (obs.some(o => o.loops && touches(o, cx, cz, o.w ? o.w * 0.5 + 2.2 : 2.6))) continue
    const cKey = ruralPatch && cropPool.includes('crop_paddy') && kind === 'farmland'
      ? 'crop_paddy'
      : cropPool[floor(rand() * cropPool.length)]
    glbProp(cKey, [cx, ground(cx, cz) - 0.04, cz], rand() * PI * 2, 0.8 + rand() * 0.5)
    cropCount++
  }

  // 4. Roadside warning/stop GLB sign on major road edge if no OSM node already placed one
  if (cellRoads.length && points.length < 2 && rand() < 0.55) {
    const road = cellRoads.find(r => r.drive && r.w >= 5 && r.loops?.[0]?.length >= 2)
    if (road) {
      const pts = road.loops[0], mid = floor(pts.length / 2)
      const pa = pts[max(0, mid - 1)], pb = pts[min(pts.length - 1, mid)]
      const dx = pb.x - pa.x, dz = pb.y - pa.y, l = hypot(dx, dz) || 1
      const sx = (pa.x + pb.x) * 0.5 - (dz / l) * (road.w * 0.5 + 1.1)
      const sz = (pa.y + pb.y) * 0.5 + (dx / l) * (road.w * 0.5 + 1.1)
      if (sx > x0 + 2 && sx < x0 + cell - 2 && sz > z0 + 2 && sz < z0 + cell - 2 && clear(sx, sz, 0.6)) {
        const sKey = rand() < 0.5 ? 'sign_warning' : 'sign_stop'
        glbProp(sKey, [sx, ground(sx, sz), sz], Math.atan2(dz, -dx), 1)
      }
    }
  }

  // 5. Sparse rural & forest GLB fauna away from roads
  const faunaPool = archSpec?.glbSets?.fauna?.length ? archSpec.glbSets.fauna : (isFaunaRegion ? ['cow'] : [])
  if (faunaPool.length && rand() < 0.42) {
    let fCount = 0
    for (let t = 0; t < 24 && fCount < 2; t++) {
      const fx = x0 + 4 + rand() * (cell - 8), fz = z0 + 4 + rand() * (cell - 8)
      const kind = use(fx, fz)
      if (kind && !['farmland', 'meadow', 'park', 'wood', 'forest', 'grass'].includes(kind)) continue
      if (hypot(fx - spawn.x, fz - spawn.z) < 7) continue
      if (obs.some(o => o.loops && touches(o, fx, fz, o.w ? o.w * 0.5 + 4.5 : 4.2))) continue
      const fKey = (kind === 'wood' || kind === 'forest') && faunaPool.includes('deer')
        ? 'deer'
        : faunaPool[floor(rand() * faunaPool.length)]
      glbProp(fKey, [fx, ground(fx, fz), fz], rand() * PI * 2, 0.92 + rand() * 0.16)
      fCount++
    }
  }

  scene.add(group); decorate(group, items); placeGlbDetails(group, glbItems); chunks.set(id, { group, b, c, trees, obs, blocks })
}

function updateCells(all = false) {
  const B = bx(player.x), C = bz(player.z)
  for (const [key, o] of chunks) if (max(abs(o.b - B), abs(o.c - C)) > 6) {
    release(o.group)
    for (const obj of o.obs) if (owned.get(obj) === key) owned.delete(obj)
    chunks.delete(key)
  }
  for (let r = 0; r <= 4; r++) for (let b = B - r; b <= B + r; b++) for (let c = C - r; c <= C + r; c++)
    if (max(abs(b - B), abs(c - C)) === r && !chunks.has(b + ',' + c) && maps.has((b >> 4) + ',' + (c >> 4))) {
      addCell(b, c); if (!all && r > 1) return
    }
}

const keys = new Set(), taps = new Map(), view = $('view')
let jump = false, drag = null, sx = 0, sz = 0
function reset() {
  if (!spawn) return
  player.set(spawn.x, ground(spawn.x, spawn.z), spawn.z)
  yaw = spawn.angle
  if (ctrl) { ctrl.yaw = PI - yaw; ctrl.vel.set(0, 0, 0); ctrl.grounded = true }
  pitch = 0.19
}
$('reset').onclick = () => {
  if (!maps.has(floor(X + spawn.x / unit) + ',' + floor(Z + spawn.z / unit))) location.reload()
  else reset()
}
$('help').onclick = () => $('tips').hidden = !$('tips').hidden
onkeydown = e => {
  if (driving.handleKeyDown(e)) return
  if (e.code === 'Escape') { $('nearby').hidden = true; if ($('zonesMenu')) $('zonesMenu').hidden = true }
  if (e.target.tagName === 'INPUT') return
  if (e.metaKey || e.ctrlKey || e.altKey) return
  if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) jump = true }
  if (e.code === 'KeyR') $('reset').click()
  if (e.code === 'KeyM') $('atlas').click()
  if (e.code === 'Escape') $('tips').hidden = true
  keys.add(e.code); if (!e.repeat) taps.set(e.code, performance.now() + 110)
}
onkeyup = e => keys.delete(e.code)
onblur = () => { keys.clear(); taps.clear(); drag = null; sx = sz = 0 }
view.onpointerdown = e => { view.setPointerCapture(e.pointerId); drag = [e.clientX, e.clientY] }
view.onpointermove = e => {
  if (!drag) return
  if (driving.onPointerMove(e.clientX - drag[0], e.clientY - drag[1])) { drag = [e.clientX, e.clientY]; return }
  yaw += (e.clientX - drag[0]) * 0.005; pitch = max(-0.24, min(1.12, pitch + (e.clientY - drag[1]) * 0.004))
  drag = [e.clientX, e.clientY]
}
view.onlostpointercapture = () => drag = null
view.onwheel = e => { if (driving.onWheel(e.deltaY)) return; distance = max(1.7, min(120, distance + e.deltaY * 0.012)) }
view.oncontextmenu = e => e.preventDefault()
$('jump').onpointerdown = () => jump = true
const stick = $('stick')
function steer(e) {
  const rect = stick.getBoundingClientRect(), x = e.clientX - rect.left - 50, z = e.clientY - rect.top - 50, m = max(34, hypot(x, z))
  sx = x / m; sz = z / m; $('knob').style.transform = 'translate(' + sx * 32 + 'px,' + sz * 32 + 'px)'
}
stick.onpointerdown = e => { stick.setPointerCapture(e.pointerId); steer(e) }
stick.onpointermove = e => { if (stick.hasPointerCapture(e.pointerId)) steer(e) }
stick.onlostpointercapture = () => { sx = sz = 0; $('knob').style.transform = '' }

const mini = $('mini').getContext('2d')
const weather = climate({ scene, sky, sun, cam, mats, leafMaterial, player })
const contactCanvas = document.createElement('canvas'); contactCanvas.width = contactCanvas.height = 96
const cc = contactCanvas.getContext('2d'), fade = cc.createRadialGradient(48, 48, 0, 48, 48, 48)
fade.addColorStop(0, '#000b'); fade.addColorStop(1, '#0000')
cc.fillStyle = fade; cc.fillRect(0, 0, 96, 96)
const contact = new T.Mesh(new T.PlaneGeometry(1.1, 0.76).rotateX(-PI / 2), new T.MeshBasicMaterial({ map: new T.CanvasTexture(contactCanvas), transparent: true, depthWrite: false }))
scene.add(contact)

const life = streetLife({
  scene, ground, player, objects, bx, bz, blocked, climate: weather, k100Cache, cam,
  getZoneId: () => activeLocality?.zoneId || activeZone?.id || activeLocality?.archetype || null,
})
const driving = createRoamDrivingSystem({
  T, scene, cam, hero, contact, player, ground, footing, blocked, objects, bx, bz,
  getWet: () => weather.wet, getYaw: () => yaw, setYaw: v => { yaw = v }, keys,
})
const local = directory({ maps, player, ground, scene, geo, cam, mini })

let customCam = null
function hud() {
  const [pLat, pLon] = geo(player.x, player.z)
  if (resolver) {
    activeLocality = resolver.resolve(pLat, pLon)
    $('place').textContent = activeLocality.displayTitle
  }
  let best = 12, street = null
  for (const r of objects(bx(player.x), bz(player.z))) if (r.w) {
    const pts = r.loops[0]
    for (let j = 1; j < pts.length; j++) {
      const [x, z] = segment(player.x, player.z, pts[j - 1], pts[j]), d = hypot(x - player.x, z - player.z)
      if (d < best) { best = d; street = r }
    }
  }
  const demZ = dem.sourceZoomAt(player.x, player.z)
  const adminNote = activeLocality.district
    ? ` · ${activeLocality.taluk || activeLocality.district}${activeLocality.archetypeLabel && !activeLocality.zoneId ? ' · ' + activeLocality.archetypeLabel : ''}`
    : ''
  $('road').textContent = (street ? (street.name || street.kind.replaceAll('_', ' ')) + '  ·  ' + (street.source === 'OSM width' ? '' : '≈') + Number(street.w.toFixed(2)) + ' m' : 'Off road') + adminNote
  $('pos').textContent = `${pLat.toFixed(5)}° N  ${pLon.toFixed(5)}° E   /   ${Math.round(player.y)} m (DEM z${demZ || 11})`
  $('mode').textContent = driving.isDriving()
    ? 'DRIVING  /  ' + driving.getActiveVehicleName().toUpperCase()
    : (activeLocality.zoneId
        ? activeLocality.zoneName.toUpperCase() + '  /  '
        : (activeLocality.district ? activeLocality.district.toUpperCase() + '  /  ' : 'ON FOOT  /  '))
      + (ctrl ? ctrl.state : 'idle').replaceAll('_', ' ')
  $('atlas').href = 'world.html?v=settlements3#16.5/' + pLat.toFixed(7) + '/' + pLon.toFixed(7) + '/' + ((yaw / rad % 360 + 540) % 360 - 180).toFixed(1) + '/60'

  const m = mini; m.fillStyle = '#345640'; m.fillRect(0, 0, 300, 300)
  m.save(); m.translate(150, 150); m.scale(1.45, 1.45); m.translate(-player.x, -player.z)
  const seen = new Set()
  for (let i = bx(player.x) - 1; i <= bx(player.x) + 1; i++) for (let j = bz(player.z) - 1; j <= bz(player.z) + 1; j++) for (const o of objects(i, j)) {
    if (seen.has(o) || !o.loops) continue; seen.add(o)
    m.beginPath()
    for (const ring of o.loops) { m.moveTo(ring[0].x, ring[0].y); for (const p of ring) m.lineTo(p.x, p.y) }
    if (o.w) { m.lineWidth = o.w; m.strokeStyle = '#d6b984'; m.stroke() }
    else { m.fillStyle = o.type === 'water' ? '#256782' : '#859474'; m.fill('evenodd') }
  }
  local.draw(); life.draw(m); m.restore(); m.save(); m.translate(150, 150); m.rotate(yaw)
  m.fillStyle = 'white'; m.strokeStyle = '#132c28'; m.lineWidth = 3; m.beginPath(); m.moveTo(0, -20); m.lineTo(13, 15); m.lineTo(0, 9); m.lineTo(-13, 15); m.closePath(); m.fill(); m.stroke(); m.restore()
  m.fillStyle = 'white'; m.font = 'bold 23px system-ui'; m.fillText('N', 142, 29)
}

const key = (a, b) => +(keys.has(a) || keys.has(b) || taps.get(a) > performance.now() || taps.get(b) > performance.now())
function tick(dt) {
  yaw += (key('KeyE') - key('KeyQ')) * dt * 1.9
  if (!ctrl) return
  const x = key('KeyD', 'ArrowRight') - key('KeyA', 'ArrowLeft') + sx, z = key('KeyS', 'ArrowDown') - key('KeyW', 'ArrowUp') + sz, l = max(1, hypot(x, z))
  const a = player.x, b = player.z, y = ground(a, b)
  const dx = (x * cos(yaw) - z * sin(yaw)) / l, dz = (z * cos(yaw) + x * sin(yaw)) / l
  const grade = ground(a + dx, b + dz) - y, speed = max(0.31, 1 - max(0, grade) * 0.88 - weather.wet * 0.09)
  const oldX = ctrl.vel.x, oldZ = ctrl.vel.z
  ctrl.update(dt, { moveX: dx, moveZ: dz, sprint: key('ShiftLeft', 'ShiftRight'), run: hypot(sx, sz) > 0.85, crouch: key('KeyC'), jump })
  jump = false
  const slip = ctrl.grounded ? weather.wet * 0.46 : 0
  ctrl.vel.x += (oldX - ctrl.vel.x) * slip; ctrl.vel.z += (oldZ - ctrl.vel.z) * slip
  player.x = a + ctrl.vel.x * dt * speed; player.z = b + ctrl.vel.z * dt * speed
  if (life.collides(player.x, b) || blocked(player.x, b) || ground(player.x, b) - y > abs(player.x - a) * 0.85 + 0.003) { player.x = a; ctrl.vel.x = 0 }
  if (life.collides(player.x, player.z) || blocked(player.x, player.z) || ground(player.x, player.z) - ground(player.x, b) > abs(player.z - b) * 0.85 + 0.003) { player.z = b; ctrl.vel.z = 0 }
  if (ctrl.grounded) player.y = footing(player.x, player.z)
}

function withinFogRange(b, c, x, z) {
  const d = hypot((b + 0.5 - X * 16) * cell - x, (c + 0.5 - Z * 16) * cell - z)
  return d < min(820, 2.44 / scene.fog.density + 180)
}

let refresh = 0, last = 0, next = 0, streamAt = 0, arm = 4, frameCount = 0, dtAcc = 0
function renderFrame(now) {
  waveTime.value = now * 0.001
  let dt = max(0.0001, min(0.08, (now - last) / 1000)); last = now
  frameCount++; dtAcc += dt
  if (frameCount % 60 === 0 && dtAcc > 0) {
    const avgFps = 60 / dtAcc
    if (avgFps < 28 && dprCap > 0.78) { dprCap = max(0.75, dprCap * 0.88); resize() }
    else if (avgFps > 52 && dprCap < (args.has('lite') ? 0.9 : 1.35)) { dprCap = min(args.has('lite') ? 0.9 : 1.35, dprCap * 1.06); resize() }
    dtAcc = 0
  }
  if (driving.isDriving()) {
    driving.update(min(0.05, dt))
  } else {
    const steps = Math.ceil(dt / 0.017)
    for (let i = 0; i < steps; i++) tick(dt / steps)
    contact.position.set(player.x, footing(player.x, player.z) + 0.053, player.z)
    contact.material.opacity = max(0, 1 - abs(player.y - contact.position.y) * 0.65)
    if (customCam) {
      cam.position.set(...customCam.pos)
      cam.lookAt(...customCam.target)
      hero.root.visible = Boolean(customCam.showHero)
    } else {
      const { x, y, z } = player, dx = -sin(yaw) * cos(pitch), dz = cos(yaw) * cos(pitch)
      let maxArm = distance
      for (let t = 0.42; t < distance; t += 0.22) {
        const u = x + dx * t, v = z + dz * t
        if (ground(u, v) > y + 1.12 + t * sin(pitch) || objects(bx(u), bz(v)).some(o => o.type === 'building' && y + 1.12 + t * sin(pitch) < ground((o.x0 + o.x1) / 2, (o.z0 + o.z1) / 2) + o.h + 2.7 && touches(o, u, v, 0.2))) { maxArm = t - 0.2; break }
      }
      arm = min(maxArm, arm + dt * max(6, distance * 1.2))
      cam.position.set(x + arm * dx, y + 1.24 + arm * sin(pitch), z + arm * dz)
      cam.lookAt(x, y + 1.24, z); hero.root.visible = arm > 0.72
    }
    driving.updateIdle(min(0.05, dt))
  }
  survey(cam, hero, ground)
  sky.position.copy(cam.position); weather.update(dt); life.update(min(0.05, dt))
  if (now >= refresh) { local.refresh(); refresh = now + 850 }
  if (now >= next) { hud(); next = now + 135 }
  if (now >= streamAt) {
    streamAt = now + 6000
    around(player.x, player.z, 920, loadTile).catch(e => { console.warn(e.message); streamAt = now + 15000 })
    for (const key of maps.keys()) {
      const [i, j] = key.split(',').map(Number)
      if (abs(i + 0.5 - X - player.x / unit) > 1.7 || abs(j + 0.5 - Z - player.z / unit) > 1.7) maps.delete(key)
    }
    if (hypot(player.x - landNear.userData.x, player.z - landNear.userData.z) > 180) recenter()
  }
  updateCells()
  let updated = false
  for (const { group, b, c, blocks } of chunks.values()) {
    group.visible = withinFogRange(b, c, player.x, player.z)
    if (!updated) for (const block of blocks) {
      const d = hypot(block.x - player.x, block.z - player.z) - block.radius
      if (block.near ? d > 161 : d < 118) { facades(block, !block.near); updated = true; break }
    }
    const d = hypot((b + 0.5 - X * 16) * cell - player.x, (c + 0.5 - Z * 16) * cell - player.z)
    for (const m of group.children) if (m.isInstancedMesh) {
      if (!VEG_GEO_SET.has(m.geometry)) { m.visible = d < 205; continue }
      m.visible = d < (m.geometry === grassGeo ? 216 : m.geometry === teaGeo ? 370 : 710)
      m.castShadow = d < 180 && m.geometry !== grassGeo
    }
  }
  wetSurface.value = weather.wet; draw(); requestAnimationFrame(renderFrame)
}

// Debug & automated validation/screenshot API
window.__ROAM_DEBUG__ = {
  ready: false,
  getState: () => {
    const [pLat, pLon] = geo(player.x, player.z)
    return {
      lat: pLat, lon: pLon, y: player.y,
      placeHud: $('place').textContent,
      roadHud: $('road').textContent,
      locality: activeLocality,
      demZoom: dem.sourceZoomAt(player.x, player.z),
      chunks: chunks.size,
      maps: maps.size,
      life: life.stats(),
      stats: statsGlobal,
      info: { drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles, geometries: renderer.info.memory.geometries },
    }
  },
  setCameraShot: (pos, target, showHero = false) => {
    customCam = pos ? { pos: [pos[0], ground(pos[0], pos[2]) + pos[1], pos[2]], target: [target[0], ground(target[0], target[2]) + target[1], target[2]], showHero } : null
    if (customCam && pos[1] > 40) scene.fog.density = 0.0012
  },
  setDayClear: () => {
    const btnW = $('weather'), btnH = $('hour')
    if (btnW && !btnW.textContent.includes('Clear')) { btnW.click() }
    if (btnH && btnH.textContent === 'Cycle') { btnH.click() }
  },
  getCurrentShot: () => current,
  forceRender: () => { updateCells(); wetSurface.value = weather.wet; draw() },
  warmCells: (steps = 12) => { for (let i = 0; i < steps; i++) updateCells() },
  diag: () => ({
    player: player.toArray(),
    cam: cam.position.toArray(),
    camQuat: cam.quaternion.toArray(),
    spawn,
    groundAt0: ground(0, 0),
    groundAtPlayer: ground(player.x, player.z),
    sunColor: sun.color.toArray(),
    sunInt: sun.intensity,
    sunPos: sun.position.toArray(),
    fogColor: scene.fog.color.toArray(),
    fogDensity: scene.fog.density,
    wet: weather.wet,
    skyPos: sky.position.toArray(),
    rendererInfo: renderer.info.render,
    hemi: scene.children.find(x => x.isHemisphereLight)?.color.toArray(),
    hemiInt: scene.children.find(x => x.isHemisphereLight)?.intensity,
    waterLevels: [...maps.values()].flatMap(m => [...m.values()].flat()).filter(o => o.type === 'water').slice(0, 5).map(o => o.waterLevel),
    webglRenderer: renderer.getContext().getParameter(renderer.getContext().RENDERER),
  }),
}

async function start() {
  $('status').textContent = 'Loading Kerala geography & 78-taluk spatial DB…'
  const [info, locRes, kMeta, tMeta] = await Promise.all([
    fetchData('https://tiles.openfreemap.org/planet').then(r => r.json()),
    loadLocalityResolver('./assets/maps/'),
    loadKochiZonesMeta('./assets/maps/kochi/'),
    loadTaluksMeta('./assets/maps/taluks/'),
  ])
  template = info.tiles[0]
  resolver = locRes
  kochiZonesMeta = kMeta
  taluksMeta = tMeta
  activeLocality = resolver.resolve(lat, lon)
  activeZone = kMeta?.zones?.find(z => z.id === activeLocality.zoneId) || null
  $('place').textContent = activeLocality.displayTitle

  $('status').textContent = 'Streaming Terrarium z14 DEM, roads & footprints…'
  await Promise.all([around(0, 0, 920, loadTile), setHeroAvatar(activeAvatar)])
  findSpawn(); reset(); recenter(); updateCells();
  driving.onWorldReady()
  if (args.has('shot')) { for (let i = 0; i < 20; i++) updateCells() }
  local.refresh(); hud()
  window.__ROAM_DEBUG__.ready = true
  $('loading').hidden = true; last = performance.now(); requestAnimationFrame(renderFrame)
}

start().catch(err => {
  console.error(err); $('status').textContent = err.message
  const retry = document.createElement('button'); retry.textContent = 'Retry'; retry.onclick = () => location.reload(); $('loading').append(retry)
})
