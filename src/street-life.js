import * as T from '../vendor/three/three.module.min.js'
import {
  Kerala100AssetCache,
  Kerala100NPCController,
} from '../kerala_npc_library/runtime/kerala-npc-library.js?v=solid3'
import {
  KeralaVehicleAssetCache,
} from '../vehicle_library/runtime/kerala-vehicle-loader.js?v=veh3'

const { sin, cos, min, max, hypot, abs, PI } = Math

// Zone-authentic veh3.1 CC0 Indian vehicle pools (verified meshes; excludes modern-sedan stand-in retro_premier_padmini)
export const ZONE_VEHICLE_POOLS = {
  ernakulam_market: [
    'auto_bajaj_re', 'truck_tata_ace', 'moto_honda_activa', 'auto_bajaj_compact',
    'retro_ambassador_mk4', 'bus_ksrtc_fast', 'moto_hero_splendor', 'truck_delivery_van', 'retro_maruti_omni',
  ],
  mattancherry: [
    'auto_bajaj_re', 'truck_tata_ace', 'moto_honda_activa', 'auto_bajaj_compact',
    'retro_ambassador_mk4', 'bus_ksrtc_fast', 'moto_hero_splendor', 'truck_delivery_van', 'retro_maruti_omni',
  ],
  fort_kochi: [
    'moto_re_bullet', 'auto_bajaj_re', 'retro_ambassador_mk4', 'moto_bajaj_chetak',
    'mod_tata_nexon', 'bus_ksrtc_red_ordinary', 'mod_maruti_swift', 'auto_kerala_classic',
  ],
  panampilly_nagar: [
    'mod_tata_nexon', 'mod_mahindra_scorpio', 'mod_maruti_swift', 'moto_honda_activa',
    'auto_bajaj_re', 'bus_tata_lowfloor', 'retro_maruti_800', 'gov_official_sedan', 'emerg_kerala_police_suv',
  ],
  // 10 statewide Kerala regional archetype pools
  malabar_laterite_coast: [
    'auto_bajaj_re', 'auto_kerala_classic', 'bus_kerala_private', 'bus_ksrtc_red_ordinary',
    'moto_yamaha_rx100', 'moto_re_bullet', 'moto_honda_activa', 'mod_maruti_swift',
    'retro_ambassador_mk4', 'truck_tata_ace', 'emerg_kerala_police_suv',
  ],
  malabar_midland_town: [
    'auto_bajaj_re', 'auto_bajaj_compact', 'bus_kerala_private', 'bus_ksrtc_fast',
    'mod_tata_nexon', 'mod_mahindra_scorpio', 'mod_maruti_swift', 'moto_hero_splendor',
    'moto_honda_activa', 'moto_bajaj_pulsar', 'truck_tata_407', 'retro_maruti_omni',
  ],
  western_ghats_highland: [
    'mod_mahindra_bolero', 'mod_mahindra_thar', 'truck_mahindra_pickup', 'bus_ksrtc_red_ordinary',
    'bus_kerala_mini', 'auto_bajaj_re', 'moto_re_classic', 'moto_re_bullet',
    'mod_mahindra_scorpio', 'retro_tata_sierra', 'emerg_ambulance_108',
  ],
  foothill_plantation: [
    'mod_mahindra_bolero', 'truck_mahindra_pickup', 'bus_kerala_mini', 'bus_ksrtc_red_ordinary',
    'auto_bajaj_re', 'auto_piaggio_ape', 'moto_hero_splendor', 'moto_tvs_xl',
    'mod_maruti_alto', 'mod_tata_tiago', 'truck_tata_407',
  ],
  palakkad_plains: [
    'gov_kerala_tractor', 'auto_bajaj_re', 'bus_ksrtc_red_ordinary', 'bus_kerala_private',
    'moto_hero_splendor', 'moto_tvs_xl', 'retro_ambassador_mk4', 'mod_maruti_alto',
    'truck_ashok_leyland', 'truck_tata_407', 'retro_maruti_800',
  ],
  thrissur_cultural: [
    'bus_kerala_private', 'bus_ksrtc_fast', 'auto_bajaj_re', 'auto_electric_eauto',
    'mod_tata_nexon', 'mod_maruti_swift', 'moto_honda_activa', 'moto_re_bullet',
    'retro_ambassador_mk4', 'mod_hyundai_santro', 'emerg_kerala_police_car',
  ],
  backwater_lowland: [
    'auto_bajaj_re', 'auto_electric_eauto', 'bus_ksrtc_red_ordinary', 'bus_kerala_private',
    'moto_honda_activa', 'moto_hero_splendor', 'mod_maruti_alto', 'mod_tata_tiago',
    'truck_delivery_van', 'auto_cargo_ape', 'emerg_ambulance_108',
  ],
  central_travancore_villa: [
    'mod_tata_nexon', 'mod_mahindra_scorpio', 'mod_maruti_swift', 'bus_ksrtc_fast',
    'bus_kerala_school', 'auto_bajaj_re', 'moto_honda_activa', 'moto_re_classic',
    'mod_tata_tiago', 'gov_official_sedan', 'emerg_kerala_police_suv',
  ],
  kochi_metro_urban: [
    'mod_tata_nexon', 'mod_mahindra_scorpio', 'mod_maruti_swift', 'bus_tata_lowfloor',
    'bus_ksrtc_fast', 'auto_bajaj_re', 'auto_electric_eauto', 'moto_honda_activa',
    'truck_delivery_van', 'gov_official_sedan', 'emerg_kerala_police_suv',
  ],
  travancore_heritage_capital: [
    'gov_official_sedan', 'bus_tata_lowfloor', 'bus_ksrtc_fast', 'auto_bajaj_re',
    'auto_electric_eauto', 'mod_tata_nexon', 'mod_maruti_swift', 'moto_honda_activa',
    'moto_re_bullet', 'retro_ambassador_mk4', 'emerg_kerala_police_car',
  ],
  default: [
    'auto_bajaj_re', 'mod_tata_nexon', 'moto_re_bullet', 'bus_ksrtc_fast',
    'truck_tata_407', 'retro_ambassador_mk4', 'moto_hero_splendor', 'mod_mahindra_bolero',
    'auto_electric_eauto', 'bus_kerala_private', 'truck_ashok_leyland',
  ],
}

const CAT_TO_KIND = {
  buses: 'ksrtc_bus',
  autos: 'auto',
  trucks: 'tempo',
  motorcycles: 'scooter',
}

const KIND_SPECS = {
  ksrtc_bus: { minRoadW: 6.8, maxSpeed: 8.4 },
  tempo:     { minRoadW: 5.0, maxSpeed: 7.4 },
  car:       { minRoadW: 4.8, maxSpeed: 9.2 },
  auto:      { minRoadW: 4.0, maxSpeed: 7.8 },
  scooter:   { minRoadW: 3.2, maxSpeed: 7.6 },
}

function pickVehicleIdForContext(idx, zoneId) {
  const pool = ZONE_VEHICLE_POOLS[zoneId] || ZONE_VEHICLE_POOLS.default
  return pool[idx % pool.length]
}

function pickNpcForZone(pool, zoneId) {
  if (!pool.length) return null
  const prefs = zoneId === 'ernakulam_market'
    ? /vendor|shop|merchant|market|tea|fish|baker|auto|trader|worker/i
    : zoneId === 'mattancherry'
      ? /merchant|spice|shop|vendor|artisan|tailor|tourist|heritage|elder/i
      : zoneId === 'fort_kochi'
        ? /artist|student|tourist|teacher|fisherman|nurse|officer|cafe|guide/i
        : zoneId === 'panampilly_nagar'
          ? /doctor|engineer|student|resident|teacher|lawyer|homemaker|office|jogger/i
          : zoneId === 'western_ghats_highland'
            ? /farmer|worker|guide|tourist|driver|ranger|teacher|shop|elder|vendor/i
            : zoneId === 'foothill_plantation'
              ? /farmer|plantation|worker|driver|shop|teacher|resident|elder|vendor/i
              : zoneId === 'backwater_lowland'
                ? /fisherman|boat|farmer|tourist|shop|vendor|teacher|homemaker|student|elder/i
                : zoneId === 'palakkad_plains'
                  ? /farmer|elder|teacher|priest|shop|vendor|worker|resident|student/i
                  : zoneId === 'malabar_laterite_coast'
                    ? /fisherman|merchant|trader|shop|vendor|baker|student|teacher|driver|elder/i
                    : zoneId === 'malabar_midland_town'
                      ? /merchant|shop|vendor|driver|student|engineer|homemaker|office|baker|trader/i
                      : zoneId === 'thrissur_cultural'
                        ? /teacher|artisan|artist|shop|merchant|student|resident|priest|doctor|vendor/i
                        : zoneId === 'central_travancore_villa'
                          ? /doctor|nurse|engineer|teacher|homemaker|resident|student|lawyer|office|bank/i
                          : zoneId === 'travancore_heritage_capital'
                            ? /officer|student|teacher|lawyer|doctor|merchant|tourist|shop|commuter|resident/i
                            : zoneId === 'kochi_metro_urban'
                              ? /engineer|office|student|doctor|commuter|shop|vendor|driver|lawyer|bank/i
                              : /.*/
  const matched = pool.filter(c => prefs.test([c.occupation, c.category, c.garment_type, c.name].join(' ')))
  const src = matched.length >= 6 ? matched : pool
  return src[Math.floor(Math.random() * src.length)]
}

function route(road, reverse) {
  const pts = road.loops[0], points = reverse ? [...pts].reverse() : pts
  let length = 0
  const legs = []
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1], b = points[i], l = a.distanceTo(b)
    if (l < 0.03) continue
    legs.push({ x: a.x, z: a.y, dx: (b.x - a.x) / l, dz: (b.y - a.y) / l, s: length, l })
    length += l
  }
  function at(t, offset) {
    t = min(length, max(0, t))
    const p = legs.find(k => k.s + k.l >= t) || legs.at(-1)
    return { x: p.x + p.dx * (t - p.s) + p.dz * offset, z: p.z + p.dz * (t - p.s) - p.dx * offset, dx: p.dx, dz: p.dz }
  }
  return { at, length, road, legs, reverse }
}

export function streetLife({ scene, ground, player, objects, bx, bz, blocked, climate, k100Cache, cam, getZoneId = () => null }) {
  const cache = k100Cache || new Kerala100AssetCache(T, './kerala_npc_library/', 24)
  const vehCache = new KeralaVehicleAssetCache(T, './vehicle_library/', 4, 16)
  const actors = [], used = new Set(), walked = new Set(), usedIds = new Set()
  let timer = 0, cycle = 0, spawningPed = false, spawningVeh = false, manifestPool = null, motorCount = 0
  let lastWet = -1, elapsed = 0
  const frustum = new T.Frustum(), projScreen = new T.Matrix4(), sphere = new T.Sphere(new T.Vector3(), 1.4)

  function paths() {
    const roads = new Set()
    for (let i = bx(player.x) - 1; i <= bx(player.x) + 1; i++) {
      for (let j = bz(player.z) - 1; j <= bz(player.z) + 1; j++) {
        for (const o of objects(i, j)) if (o.type === 'transportation' && o.w >= 2.8) roads.add(o)
      }
    }
    const candidates = []
    for (const o of roads) {
      const r = route(o, !o.one && cycle % 2 === 1)
      if (r.length < 20) continue
      let near = 1e6, s = 0
      for (const l of r.legs) {
        const a = min(l.l, max(0, (player.x - l.x) * l.dx + (player.z - l.z) * l.dz))
        const d = hypot(l.x + a * l.dx - player.x, l.z + a * l.dz - player.z)
        if (d < near) { near = d; s = l.s + a }
      }
      if (near < 130) candidates.push({ r, s, near })
    }
    return candidates.sort((a, b) => a.near - b.near)
  }

  function attach(actor, roads) {
    const pedIdx = actors.indexOf(actor)
    for (const { r, s } of roads) {
      const o = r.road
      if (actor.motor && (!o.drive || o.w < (actor.minRoadW || 4) || r.length < (actor.halfLen > 3 ? 60 : 34) || used.has(o))) continue
      if (!actor.motor && o.w < 3) continue
      const sideSign = pedIdx % 2 === 0 ? 1 : -1
      // Left-hand drive in India/Kerala
      const offset = actor.motor ? (o.w < 5 ? 0.72 : o.w * 0.23) : sideSign * (o.w / 2 + 0.68)
      const spread = actor.motor ? (-32 - ((pedIdx * 7) % 24)) : (6 + ((pedIdx * 9) % 36)) * (pedIdx % 4 < 2 ? 1 : -1)
      let t = max(2, min(r.length - 5, s + spread))
      if (!actor.motor && abs(t - s) < 5.5) t = max(1, min(r.length - 3, s + (spread >= 0 ? 9 : -9)))
      const p = r.at(t, offset)
      if (hypot(p.x - player.x, p.z - player.z) < (actor.motor ? 14 : 5.5) || blocked(p.x, p.z, actor.motor ? actor.halfWid : 0.22)) continue
      if (!actor.motor && actors.some(other => other !== actor && other.route && !other.motor && hypot(other.root.position.x - p.x, other.root.position.z - p.z) < 2.2)) continue
      actor.route = r; actor.t = t; actor.offset = offset; actor.speed = 0; actor.wait = 0; actor.terminal = false
      actor.root.visible = true
      actor.root.position.set(p.x, ground(p.x, p.z) + (actor.motor ? (0.09 + min((o.w || 6) * 0.5, 10) * 0.004) : 0.11), p.z)
      actor.root.rotation.y = Math.atan2(p.dx, p.dz)
      if (actor.ctrl) actor.ctrl.yaw = Math.atan2(p.dx, p.dz)
      if (actor.motor) used.add(o)
      return
    }
  }

  function retire(a) { (a.motor ? used : walked).delete(a.route.road); a.route = null; a.root.visible = false }

  function connect(a) {
    const r = a.route, last = r.at(r.length, 0)
    let candidate = null, score = -1
    const choices = new Set()
    for (let b = bx(last.x) - 1; b <= bx(last.x) + 1; b++) {
      for (let c = bz(last.z) - 1; c <= bz(last.z) + 1; c++) {
        for (const road of objects(b, c)) if (road.drive && road.w >= (a.minRoadW || 4) && !used.has(road)) choices.add(road)
      }
    }
    for (const road of choices) {
      for (const reverse of road.one ? [false] : [false, true]) {
        const pts = road.loops[0], p = reverse ? pts.at(-1) : pts[0]
        if (hypot(last.x - p.x, last.z - p.y) > 1.6) continue
        const next = route(road, reverse)
        if (next.length < 6) continue
        const start = next.at(0, 0), dot = last.dx * start.dx + last.dz * start.dz
        if (dot > score && dot > -0.35) { candidate = next; score = dot }
      }
    }
    if (!candidate) return false
    used.delete(r.road); used.add(candidate.road)
    a.route = candidate; a.t = 0; a.offset = candidate.road.w * 0.23
    return true
  }

  function update(dt) {
    elapsed += dt
    timer -= dt
    const wet = climate?.wet || 0
    if (timer <= 0) {
      timer = actors.length < 22 ? 0.32 : 1.1; cycle++
      const roads = paths()
      const zId = getZoneId()
      if (actors.length < 22 && roads.length > 0) {
        const wantMotor = motorCount < 8 && (actors.length % 3 === 0 || motorCount < 3)
        if (wantMotor && !spawningVeh) {
          spawningVeh = true
          const idx = motorCount++
          const vid = pickVehicleIdForContext(idx, zId)
          vehCache.instantiate(vid, { lod: 'lod1' }).then(inst => {
            const meta = inst.meta
            const dims = meta.dimensions || { width: 1.8, height: 1.5, length: 4.0 }
            const kind = CAT_TO_KIND[meta.category] || 'car'
            const spec = KIND_SPECS[kind] || KIND_SPECS.car
            inst.applyWetPaint(wet)
            inst.root.visible = false
            scene.add(inst.root)
            actors.push({
              root: inst.root,
              inst,
              id: meta.id,
              motor: true,
              kind,
              minRoadW: spec.minRoadW,
              halfLen: dims.length * 0.5,
              halfWid: dims.width * 0.5,
              halfH: dims.height * 0.5,
              maxSpeed: spec.maxSpeed,
              wheelR: meta.wheel_radius || 0.32,
              wheels: inst.wheels.map(w => w.spinPivot),
            })
          }).catch(e => {
            motorCount = max(0, motorCount - 1)
            console.warn('veh3.1 traffic spawn failed:', vid, e)
          }).finally(() => { spawningVeh = false })
        } else if (!wantMotor && !spawningPed) {
          spawningPed = true
          ;(manifestPool ? Promise.resolve(manifestPool) : cache.loadManifest().then(m => manifestPool = m.characters.slice())).then(pool => {
            const avail = pool.filter(c => !usedIds.has(c.id))
            const pick = pickNpcForZone(avail.length ? avail : pool, zId)
            if (!pick) return
            usedIds.add(pick.id)
            return cache.loadCharacter(pick).then(ch => {
              ch.root.traverse(o => { if (o.isMesh || o.isSkinnedMesh) { o.castShadow = true; o.receiveShadow = true } })
              const a = { root: ch.root, motor: false, meta: pick, ctrl: new Kerala100NPCController(T, ch, { getGroundY: (x, z) => ground(x, z) + 0.08 }) }
              scene.add(a.root); a.root.visible = false; actors.push(a)
            })
          }).catch(e => console.warn('Kerala100 pedestrian load failed:', e)).finally(() => { spawningPed = false })
        }
      }
      for (const a of actors) if (!a.route) attach(a, roads)
    }

    const wetChanged = abs(wet - lastWet) > 0.04
    if (wetChanged) lastWet = wet

    if (cam) {
      cam.updateMatrixWorld()
      projScreen.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)
      frustum.setFromProjectionMatrix(projScreen)
    }

    for (const a of actors) {
      if (!a.route) continue
      const r = a.route, p = a.root.position, dist = hypot(p.x - player.x, p.z - player.z)
      if (dist > 180) { retire(a); continue }

      if (cam) {
        sphere.center.set(p.x, p.y + (a.motor ? (a.halfH || 1.0) : 0.9), p.z)
        sphere.radius = a.motor ? max(1.8, (a.halfLen || 2.0) + 0.6) : 1.4
        const maxDraw = a.motor ? 155 : 115
        a.root.visible = dist < maxDraw && frustum.intersectsSphere(sphere)
        if (!a.root.visible) continue
        if (!a.motor && dist > 78) continue
        const cast = dist < (a.motor ? 48 : 30)
        if (a._cast !== cast) {
          a._cast = cast
          a.root.traverse(o => { if (o.isMesh || o.isSkinnedMesh) o.castShadow = cast })
        }
      }

      if (a.motor && r.length - a.t < 2.2 && !a.terminal) {
        if (connect(a)) continue
        a.terminal = true
      }

      const look = r.at(a.t + (a.motor ? 2.2 : 0.62), a.offset)
      const theta = Math.atan2(look.x - p.x, look.z - p.z)

      if (!a.motor) {
        const can = !(blocked(look.x, look.z, 0.24) || dist < 1.3)
        if (!can || a.t >= r.length - 0.6) {
          a.ctrl.update(dt, {})
          a.wait += dt
          if (a.wait > 1.4) { a.route = route(r.road, !r.reverse); a.t = r.length - a.t; a.offset = -a.offset; a.wait = 0 }
        } else {
          a.ctrl.update(dt, { moveX: sin(theta), moveZ: cos(theta) })
          const pace = a.meta?.age_group === 'senior' ? 1.15 : a.meta?.age_group === 'child' ? 1.65 : 1.42
          a.t += dt * pace
        }
        continue
      }

      const brake = wet * 1.8 + 1.8
      let stop = r.length - a.t - a.halfLen - 0.4
      const dx = sin(theta), dz = cos(theta)
      for (const other of [player, ...actors.filter(b => b !== a && b.route).map(b => b.root.position)]) {
        const u = other.x - p.x, v = other.z - p.z, L = u * dx + v * dz
        if (L > 0 && abs(u * dz - v * dx) < a.halfWid + 0.9) stop = min(stop, L - a.halfLen - 2.0)
      }
      if (blocked(look.x, look.z, a.halfWid * 0.9)) stop = 0
      const roadMax = min(a.maxSpeed || 8.5, r.road.w >= 7 ? 8.8 : 5.8)
      const speed = min(roadMax, Math.sqrt(max(0, stop) * 10 / brake))
      a.speed += max(-dt * 5.8, min(dt * 1.75, speed - a.speed))
      if (stop <= 0.06) a.speed = 0
      if (a.speed < 0.07) { a.wait += dt; if (a.wait > 5 && dist > 35) { retire(a); continue } } else a.wait = 0
      const travel = min(a.speed * dt, max(0, stop)); a.t += travel
      const next = r.at(a.t, a.offset)
      const d = hypot(next.x - p.x, next.z - p.z), f = min(1, travel / max(0.0001, d))
      const roadSurfaceY = ground(p.x, p.z) + 0.09 + min((r.road.w || 6) * 0.5, 10) * 0.004
      p.x += (next.x - p.x) * f; p.z += (next.z - p.z) * f; p.y = roadSurfaceY
      const delta = theta - a.root.rotation.y
      a.root.rotation.y += Math.atan2(sin(delta), cos(delta)) * min(1, dt * 5)
      a.root.rotation.order = 'YXZ'
      a.root.rotation.x = -Math.atan2(ground(p.x + dx, p.z + dz) - ground(p.x - dx, p.z - dz), 2)

      // Spin factory-separated GLB wheel pivots around local X axle (+Z forward -> positive X rotation rolls forward!)
      const wr = a.wheelR || 0.32
      for (const wheel of a.wheels) wheel.rotation.x += travel / wr
      if (a.inst) {
        if (wetChanged) a.inst.applyWetPaint(wet)
        a.inst.setLights({ headlightsOn: wet > 0.35, braking: a.speed < 0.3 && stop < 4, siren: !!a.inst.meta.has_siren, time: elapsed })
      }
    }
  }

  function collides(x, z) {
    return actors.some(a => {
      if (!a.route) return false
      const p = a.root.position, u = x - p.x, v = z - p.z, t = a.root.rotation.y
      return a.motor
        ? abs(u * cos(t) - v * sin(t)) < a.halfWid + 0.15 && abs(u * sin(t) + v * cos(t)) < a.halfLen + 0.15
        : hypot(u, v) < 0.52
    })
  }

  function draw(ctx) {
    for (const a of actors) if (a.route) {
      const p = a.root.position
      ctx.fillStyle = a.motor ? (a.kind === 'ksrtc_bus' ? '#e04038' : a.kind === 'auto' ? '#ffb128' : a.kind === 'tempo' ? '#4da8cf' : '#e8e8e0') : '#eaf3e1'
      ctx.beginPath(); ctx.arc(p.x, p.z, a.motor ? (a.kind === 'ksrtc_bus' ? 5.2 : 3.6) : 2.2, 0, 2 * PI); ctx.fill()
    }
  }

  function stats() {
    const active = actors.filter(a => a.route)
    const vehicles = {}
    const vehicleIds = []
    for (const a of active) {
      if (a.motor) {
        vehicles[a.kind] = (vehicles[a.kind] || 0) + 1
        vehicleIds.push(a.id)
      }
    }
    return { total: active.length, vehicles, vehicleIds, pedestrians: active.filter(a => !a.motor).length }
  }

  return { update, collides, draw, stats }
}
