// src/roam-driving.js
// Unified Rapier3D Drivable Vehicle System & Garage (56) for the real 14-district OSM Kerala world (roam.html).

import {
  KeralaVehicleAssetCache,
  VEHICLE_CATEGORIES,
  disposeVehicleObject,
} from '../vehicle_library/runtime/kerala-vehicle-loader.js?v=veh3'
import {
  initRapier,
  KeralaVehiclePhysicsWorld,
} from '../vehicle_library/runtime/kerala-vehicle-physics.js'
import {
  KeralaVehicleCamera,
  CAMERA_LABELS,
} from '../vehicle_library/runtime/kerala-vehicle-camera.js'
import { KeralaVehicleAudio } from '../vehicle_library/runtime/kerala-vehicle-audio.js'

const { sin, cos, min, max, hypot, PI } = Math

function injectStyles() {
  if (document.getElementById('roamDrivingCss')) return
  const s = document.createElement('style')
  s.id = 'roamDrivingCss'
  s.textContent = `
    #garageBtn{background:#ffdfa4;color:#123b32;font-weight:650}
    #garageModal{position:fixed;inset:0;background:#061214b8;backdrop-filter:blur(8px);display:grid;place-items:center;z-index:20;padding:16px}
    #garageModal[hidden]{display:none}
    #garageCard{width:min(820px,96vw);max-height:84vh;background:#0b1d20f2;border:1px solid #ffffff30;border-radius:18px;box-shadow:0 20px 60px #000b;display:flex;flex-direction:column;overflow:hidden}
    #garageHead{display:flex;align-items:center;justify-content:space-between;padding:14px 18px;border-bottom:1px solid #ffffff1c;gap:12px}
    #garageHead h2{margin:0;font:600 20px/1.15 Georgia,serif;color:#ffe29b}
    #garageHead small{color:#9fc0b9;font-size:10px;letter-spacing:1.4px;text-transform:uppercase;display:block}
    #garageTools{display:flex;gap:8px;padding:10px 18px;border-bottom:1px solid #ffffff14;flex-wrap:wrap;align-items:center}
    #garageSearch{flex:1;min-width:180px;padding:9px 12px;border-radius:10px;border:1px solid #ffffff2b;background:#ffffff0d;color:#fff;font:inherit;outline:none}
    #garageCat{padding:9px 12px;border-radius:10px;border:1px solid #ffffff2b;background:#10292d;color:#fff;font:inherit}
    #garageList{padding:12px 18px 18px;overflow:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}
    .gRow{display:flex;flex-direction:column;align-items:flex-start;gap:4px;padding:11px 12px;border-radius:12px;border:1px solid #ffffff1f;background:#ffffff08;text-align:left;transition:background .15s,border-color .15s}
    .gRow:hover{background:#1b3e3a;border-color:#ffe29b88}
    .gRow.active{background:#234f47;border-color:#ffe29b}
    .gRow b{font-size:13px;color:#fff}
    .gRow span{font-size:11px;color:#a9c4bd;text-transform:capitalize}
    .gRow em{font-style:normal;font-size:10.5px;color:#ffe29b;font-weight:600}
    #drivePrompt{position:fixed;bottom:140px;left:50%;transform:translateX(-50%);background:#0a211ff0;border:1px solid #ffe29b88;color:#ffe8b8;padding:10px 20px;border-radius:999px;font-weight:600;font-size:13.5px;z-index:8;box-shadow:0 8px 28px #0008;cursor:pointer;pointer-events:auto}
    #drivePrompt[hidden]{display:none}
    #driveHud{position:fixed;bottom:28px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:14px;background:#08161aee;border:1px solid #ffffff2f;border-radius:16px;padding:10px 16px;z-index:9;backdrop-filter:blur(12px);box-shadow:0 12px 34px #000a;flex-wrap:wrap;justify-content:center;max-width:94vw}
    #driveHud[hidden]{display:none}
    .dStat{min-width:46px;text-align:center}
    .dStat b{display:block;font:700 21px/1.1 system-ui;color:#ffe29b;font-variant-numeric:tabular-nums}
    .dStat span{display:block;font-size:9px;letter-spacing:1.1px;text-transform:uppercase;color:#9eb8b4}
    #dRpmBar{width:96px;height:6px;background:#ffffff1c;border-radius:99px;overflow:hidden;margin-top:4px}
    #dRpmFill{height:100%;width:15%;background:linear-gradient(90deg,#3cd070,#ffd166,#ef476f)}
    .dBtns{display:flex;gap:5px;flex-wrap:wrap}
    .dBtns button{padding:7px 10px;border-radius:9px;font-size:11.5px;background:#ffffff12;border:1px solid #ffffff24}
    .dBtns button:hover{background:#234a45}
    .dBtns #driveExitBtn{background:#b83a2d;border-color:#ff7b6b66}
    #driveToast{position:fixed;top:84px;left:50%;transform:translateX(-50%);background:#0a211ff0;border:1px solid #ffe29b66;color:#ffe7b2;padding:7px 16px;border-radius:999px;font-size:12.5px;z-index:15;pointer-events:none}
    #driveToast[hidden]{display:none}
    @media(max-width:850px){#driveHud{bottom:18px;gap:9px;padding:8px 12px}#dRpmBar{width:64px}}
  `
  document.head.appendChild(s)
}

export function createRoamDrivingSystem({
  T, scene, cam, hero, contact, player,
  ground, footing, blocked, objects, bx, bz,
  getWet, getYaw, setYaw, keys,
}) {
  injectStyles()

  const vehCache = new KeralaVehicleAssetCache(T, './vehicle_library/', 4, 14)
  const audio = new KeralaVehicleAudio()
  const vehCam = new KeralaVehicleCamera(T, cam, {
    getGroundY: (x, z) => roadGroundY(x, z),
    isBlocked: (x, z) => blocked(x, z, 0.2),
  })

  let manifest = null
  let physWorld = null
  let rapierPromise = null
  let activeInst = null
  let activeVeh = null
  let driving = false
  let spawning = false
  let lastValidX = 0, lastValidZ = 0
  let toastTimer = null
  let savedFov = cam.fov || 61

  function roadGroundY(x, z) {
    // Match roam.js raised road deck: level = 0.09 + min(w/2, 10)*0.004 (~0.11m)
    let w = 0
    for (const o of objects(bx(x), bz(z))) {
      if (o.type === 'transportation' && o.w > w) w = o.w
    }
    return ground(x, z) + (w > 0 ? 0.09 + min(w * 0.5, 10) * 0.004 : 0.04)
  }

  function getSurfaceType(x, z) {
    const wet = getWet?.() || 0
    for (const o of objects(bx(x), bz(z))) {
      if (o.type === 'transportation' && o.drive) return wet > 0.35 ? 'wet_asphalt' : 'asphalt'
    }
    return wet > 0.45 ? 'mud' : 'gravel'
  }

  async function ensureReady() {
    if (!rapierPromise) {
      rapierPromise = (async () => {
        await initRapier()
        physWorld = new KeralaVehiclePhysicsWorld(T, {
          getGroundY: roadGroundY,
          getSurfaceType,
        })
        manifest = await vehCache.loadManifest()
        populateGarageFilters()
        renderGarageList()
      })()
    }
    return rapierPromise
  }

  // ---- Build UI (Garage 56 button, modal, enter prompt, speedometer HUD) ----
  const headerRight = document.querySelector('header > div:last-child')
  const garageBtn = document.createElement('button')
  garageBtn.id = 'garageBtn'
  garageBtn.textContent = 'Garage (56)'
  garageBtn.title = 'Spawn and drive any of the 56 Indian vehicles (veh3.1)'
  if (headerRight) headerRight.prepend(garageBtn, document.createTextNode(' '))

  const modal = document.createElement('div')
  modal.id = 'garageModal'
  modal.hidden = true
  modal.innerHTML = `
    <div id="garageCard">
      <div id="garageHead">
        <div>
          <small>GTA Kerala · CC0 1.0 · 3-Tier LOD · Rapier3D Physics</small>
          <h2>Garage (56 Indian Vehicles)</h2>
        </div>
        <div style="display:flex;gap:8px;align-items:center">
          <a class="pill" href="vehicle_library/showroom.html" style="padding:7px 13px;font-size:12px">Showroom ↗</a>
          <button id="garageClose" aria-label="Close garage" style="padding:4px 12px;font-size:20px">×</button>
        </div>
      </div>
      <div id="garageTools">
        <input id="garageSearch" placeholder="Search Baja RE, Nexon, Bullet, KSRTC, Ambassador…">
        <select id="garageCat"></select>
      </div>
      <div id="garageList"><div style="color:#a9c4bd;font-size:13px">Loading 56-vehicle catalog…</div></div>
    </div>
  `
  document.body.appendChild(modal)

  const promptEl = document.createElement('button')
  promptEl.id = 'drivePrompt'
  promptEl.hidden = true
  document.body.appendChild(promptEl)

  const hudEl = document.createElement('div')
  hudEl.id = 'driveHud'
  hudEl.hidden = true
  hudEl.innerHTML = `
    <div class="dStat"><b id="dSpeed">0</b><span>KM/H</span></div>
    <div class="dStat"><b id="dGear">D1</b><span id="dMode">AUTO</span></div>
    <div class="dStat"><b id="dRpm">900</b><div id="dRpmBar"><div id="dRpmFill"></div></div></div>
    <div class="dStat"><b id="dSurf" style="font-size:12.5px;text-transform:uppercase">asphalt</b><span>Surface</span></div>
    <div class="dStat"><b id="dFuel" style="font-size:15px">100%</b><span>Fuel</span></div>
    <div class="dStat"><b id="dCam" style="font-size:12px">Chase Cam</b><span>Cam</span></div>
    <div class="dBtns">
      <button id="dCamBtn" title="Cycle camera (C)">Cam (C)</button>
      <button id="dHornBtn" title="Horn (H)">Horn (H)</button>
      <button id="dGearBtn" title="Toggle Auto/Manual (T)">Auto (T)</button>
      <button id="dResetBtn" title="Reset upright (R)">Reset (R)</button>
      <button id="driveExitBtn" title="Exit vehicle (F)">Exit (F)</button>
    </div>
  `
  document.body.appendChild(hudEl)

  const toastEl = document.createElement('div')
  toastEl.id = 'driveToast'
  toastEl.hidden = true
  document.body.appendChild(toastEl)

  const $id = id => document.getElementById(id)

  function showToast(msg, ms = 2600) {
    toastEl.textContent = msg
    toastEl.hidden = false
    clearTimeout(toastTimer)
    toastTimer = setTimeout(() => { toastEl.hidden = true }, ms)
  }

  function populateGarageFilters() {
    const sel = $id('garageCat')
    if (!sel || !manifest || sel.options.length > 0) return
    for (const c of VEHICLE_CATEGORIES) {
      const o = document.createElement('option')
      o.value = c.id
      o.textContent = c.id === 'all' ? `All (${manifest.total_vehicles})` : `${c.label.split(' (')[0]} (${manifest.counts[c.id] || 0})`
      sel.appendChild(o)
    }
  }

  function renderGarageList() {
    const list = $id('garageList')
    if (!list || !manifest) return
    const q = ($id('garageSearch')?.value || '').trim().toLowerCase()
    const cat = $id('garageCat')?.value || 'all'
    list.innerHTML = ''
    for (const v of manifest.vehicles) {
      if (cat !== 'all' && v.category !== cat) continue
      if (q && ![v.id, v.name, v.category, v.profile].join(' ').toLowerCase().includes(q)) continue
      const b = document.createElement('button')
      b.className = 'gRow' + (activeInst?.meta?.id === v.id ? ' active' : '')
      b.innerHTML = `<b>${v.name}</b><span>${v.category.replaceAll('_', ' ')} · ${v.wheels.length}W · ${v.mass_kg} kg</span><em>Drive · ${v.physics.topSpeedKmh} km/h</em>`
      b.onclick = () => {
        closeGarage()
        spawnVehicle(v.id, { autoEnter: true })
      }
      list.appendChild(b)
    }
  }

  async function openGarage() {
    modal.hidden = false
    keys.clear()
    await ensureReady()
    renderGarageList()
    $id('garageSearch')?.focus()
  }

  function closeGarage() {
    modal.hidden = true
  }

  garageBtn.onclick = openGarage
  $id('garageClose').onclick = closeGarage
  modal.onclick = e => { if (e.target === modal) closeGarage() }
  $id('garageSearch').oninput = renderGarageList
  $id('garageCat').onchange = renderGarageList
  promptEl.onclick = () => enterVehicle()
  $id('driveExitBtn').onclick = () => exitVehicle()
  $id('dCamBtn').onclick = () => vehCam.cycleMode()
  $id('dHornBtn').onclick = () => audio.playHorn(activeVeh?.meta.audio_profile)
  $id('dGearBtn').onclick = () => {
    if (activeVeh) $id('dGearBtn').textContent = activeVeh.toggleGearMode() === 'auto' ? 'Auto (T)' : 'Manual (T)'
  }
  $id('dResetBtn').onclick = () => activeVeh?.resetUpright()

  function clearActiveVehicle() {
    if (activeVeh && physWorld) { physWorld.removeVehicle(activeVeh); activeVeh = null }
    if (activeInst) { scene.remove(activeInst.root); disposeVehicleObject(activeInst.root); activeInst = null }
    audio.silence()
  }

  function findClearSpawn(dist = 4.6) {
    const y = getYaw()
    // Forward from roam.js camera looking toward player is (sin(yaw), -cos(yaw))
    const fwdX = sin(y), fwdZ = -cos(y)
    const tries = [
      [player.x + fwdX * dist, player.z + fwdZ * dist],
      [player.x - fwdZ * 3.8, player.z + fwdX * 3.8],
      [player.x + fwdZ * 3.8, player.z - fwdX * 3.8],
      [player.x, player.z],
    ]
    for (const [tx, tz] of tries) {
      if (!blocked(tx, tz, 1.15)) return { x: tx, z: tz, yaw: Math.atan2(fwdX, fwdZ) }
    }
    return { x: player.x, z: player.z, yaw: Math.atan2(fwdX, fwdZ) }
  }

  async function spawnVehicle(id = 'auto_bajaj_re', { autoEnter = true } = {}) {
    if (spawning) return
    spawning = true
    showToast(`Loading ${id.replaceAll('_', ' ')}…`, 4000)
    try {
      await ensureReady()
      const inst = await vehCache.instantiate(id, { lod: 'lod0' })
      clearActiveVehicle()
      const sp = autoEnter && driving
        ? { x: player.x, z: player.z, yaw: Math.atan2(sin(getYaw()), -cos(getYaw())) }
        : findClearSpawn(4.6)
      inst.applyWetPaint(getWet?.() || 0)
      scene.add(inst.root)
      activeInst = inst
      activeVeh = physWorld.addVehicle(inst, { x: sp.x, z: sp.z, yaw: sp.yaw })
      lastValidX = sp.x; lastValidZ = sp.z
      if (autoEnter) {
        enterVehicle(true)
      } else {
        showToast(`${inst.meta.name} parked nearby — press F to drive`)
      }
      renderGarageList()
    } catch (e) {
      console.error('Failed to spawn vehicle:', id, e)
      showToast(`Could not load ${id}: ${e.message}`)
    } finally {
      spawning = false
    }
  }

  function enterVehicle(skipAudio = false) {
    if (!activeVeh) return
    driving = true
    savedFov = cam.fov || 61
    hero.root.visible = false
    contact.visible = false
    promptEl.hidden = true
    hudEl.hidden = false
    vehCam.initialized = false
    vehCam.setMode('chase')
    if (!skipAudio) audio.ensure()
    else try { audio.ensure() } catch {}
    showToast(`Driving ${activeVeh.meta.name} · WASD drive · C cam · F exit`)
  }

  function exitVehicle() {
    if (!driving || !activeVeh) return
    driving = false
    audio.silence()
    hudEl.hidden = true
    const t = activeVeh.body.translation()
    const q = activeVeh.body.rotation()
    const fwd = new T.Vector3(0, 0, 1).applyQuaternion(new T.Quaternion(q.x, q.y, q.z, q.w))
    const right = new T.Vector3(-fwd.z, 0, fwd.x).normalize()
    const halfW = (activeVeh.meta.dimensions?.width || 1.8) * 0.5
    // Right-hand-drive Kerala exit: try right door, then left door, then rear
    let ex = t.x + right.x * (halfW + 1.05), ez = t.z + right.z * (halfW + 1.05)
    if (blocked(ex, ez, 0.3)) { ex = t.x - right.x * (halfW + 1.05); ez = t.z - right.z * (halfW + 1.05) }
    if (blocked(ex, ez, 0.3)) { ex = t.x - fwd.x * 2.5; ez = t.z - fwd.z * 2.5 }
    player.set(ex, footing(ex, ez), ez)
    hero.root.visible = true
    contact.visible = true
    setYaw(Math.atan2(fwd.x, -fwd.z))
    cam.fov = savedFov
    cam.updateProjectionMatrix()
    showToast(`Exited ${activeVeh.meta.name} · Press F near it to drive again`)
  }

  function handleKeyDown(e) {
    if (e.code === 'Escape' && !modal.hidden) { closeGarage(); return true }
    if (!modal.hidden) return true
    if (e.code === 'KeyF' && !e.repeat) {
      if (driving) { exitVehicle(); return true }
      if (activeVeh) {
        const t = activeVeh.body.translation()
        if (hypot(t.x - player.x, t.z - player.z) < 5.5) { enterVehicle(); return true }
      }
      return false
    }
    if (!driving || !activeVeh) return false
    if (e.code === 'KeyC' && !e.repeat) { vehCam.cycleMode(); return true }
    if (e.code === 'KeyH' && !e.repeat) { audio.playHorn(activeVeh.meta.audio_profile); return true }
    if (e.code === 'KeyT' && !e.repeat) {
      $id('dGearBtn').textContent = activeVeh.toggleGearMode() === 'auto' ? 'Auto (T)' : 'Manual (T)'
      return true
    }
    if (e.code === 'KeyQ' && !e.repeat) { activeVeh.shiftDown(); return true }
    if (e.code === 'KeyE' && !e.repeat) { activeVeh.shiftUp(); return true }
    if (e.code === 'KeyR' && !e.repeat) { activeVeh.resetUpright(); return true }
    return false
  }

  function onPointerMove(dx, dy) {
    if (!driving) return false
    vehCam.onDrag(dx, dy)
    return true
  }

  function onWheel(deltaY) {
    if (!driving) return false
    vehCam.onWheel(deltaY)
    return true
  }

  function update(dt) {
    if (!driving || !activeVeh || !physWorld) return
    const wet = getWet?.() || 0
    activeVeh.setInput({
      throttle: (keys.has('KeyW') || keys.has('ArrowUp')) ? 1 : 0,
      brake: (keys.has('KeyS') || keys.has('ArrowDown')) ? 1 : 0,
      steer: ((keys.has('KeyD') || keys.has('ArrowRight')) ? 1 : 0) - ((keys.has('KeyA') || keys.has('ArrowLeft')) ? 1 : 0),
      handbrake: keys.has('Space') ? 1 : 0,
    })

    // Sync world terrain around vehicle & advance Rapier3D physics
    physWorld.step(dt, wet)

    // Simple building collision guard (prevents driving straight through OSM buildings)
    const t = activeVeh.body.translation()
    const halfW = (activeVeh.meta.dimensions?.width || 1.8) * 0.42
    if (blocked(t.x, t.z, halfW)) {
      activeVeh.body.setTranslation({ x: lastValidX, y: t.y, z: lastValidZ }, true)
      const v = activeVeh.body.linvel()
      activeVeh.body.setLinvel({ x: -v.x * 0.28, y: v.y, z: -v.z * 0.28 }, true)
    } else {
      lastValidX = t.x
      lastValidZ = t.z
    }

    const pos = activeVeh.body.translation()
    player.set(pos.x, roadGroundY(pos.x, pos.z), pos.z)
    activeInst?.applyWetPaint(wet)
    vehCam.update(dt, activeVeh)
    audio.update(activeVeh, dt, wet)

    // Update speedometer HUD
    $id('dSpeed').textContent = Math.round(activeVeh.speedKmh)
    $id('dGear').textContent = activeVeh.gear === -1 ? 'R' : activeVeh.gear === 0 ? 'N' : (activeVeh.gearMode === 'auto' ? 'D' : 'M') + activeVeh.gear
    $id('dMode').textContent = activeVeh.gearMode.toUpperCase()
    $id('dRpm').textContent = Math.round(activeVeh.rpm)
    const rn = min(100, max(5, ((activeVeh.rpm - activeVeh.p.idleRpm) / max(1, activeVeh.p.redlineRpm - activeVeh.p.idleRpm)) * 100))
    $id('dRpmFill').style.width = rn + '%'
    $id('dSurf').textContent = activeVeh.surfaceKey.replaceAll('_', ' ')
    $id('dFuel').textContent = Math.round((activeVeh.fuelL / activeVeh.p.fuelCapacityL) * 100) + '%'
    $id('dCam').textContent = CAMERA_LABELS[vehCam.mode]
  }

  function updateIdle(dt) {
    if (driving || !activeVeh || !physWorld) {
      promptEl.hidden = true
      return
    }
    activeVeh.setInput({ throttle: 0, brake: 1, steer: 0, handbrake: 1 })
    const t = activeVeh.body.translation()
    const d = hypot(t.x - player.x, t.z - player.z)
    // Keep nearby parked vehicle grounded on OSM road surface
    if (d < 45) {
      activeInst?.applyWetPaint(getWet?.() || 0)
      activeInst?.setLights({ headlightsOn: (getWet?.() || 0) > 0.35, braking: false, siren: !!activeInst?.meta?.has_siren, time: performance.now() * 0.001 })
    }
    if (d < 5.5) {
      promptEl.textContent = `[F] Drive ${activeVeh.meta.name}`
      promptEl.hidden = false
    } else {
      promptEl.hidden = true
    }
  }

  async function onWorldReady() {
    // Spawn starter Bajaj RE right beside the player without forcing entry!
    spawnVehicle('auto_bajaj_re', { autoEnter: false })
  }

  const api = {
    onWorldReady,
    spawnVehicle,
    enterVehicle,
    exitVehicle,
    openGarage,
    closeGarage,
    isDriving: () => driving,
    getActiveVehicleName: () => activeVeh?.meta?.name || '',
    handleKeyDown,
    onPointerMove,
    onWheel,
    update,
    updateIdle,
    getState: () => ({
      driving,
      vehicleId: activeVeh?.meta?.id || null,
      vehicleName: activeVeh?.meta?.name || null,
      speedKmh: activeVeh ? Math.round(activeVeh.speedKmh) : 0,
      gear: activeVeh?.gear ?? null,
      garageOpen: !modal.hidden,
      totalCatalog: manifest?.total_vehicles || 0,
    }),
  }
  window.__ROAM_DRIVING__ = api
  return api
}
