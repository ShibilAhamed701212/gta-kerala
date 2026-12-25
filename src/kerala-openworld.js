// GTA Kerala — Authentic Open-World Systems, PBR Streaming, Drivable Ferrari GT,
// Kerala Characters, Real Missions, Melee Combat, & Police Pursuit Engine.

import {
  GLBAssetManager,
  loadKeralaGLBCharacter,
  GLBCharacterController,
} from '../kerala-characters/glb-character-system.js';
import {
  Kerala100WorldManager,
  KERALA_CATEGORIES,
} from '../kerala_npc_library/runtime/kerala-npc-library.js?v=solid3';
import {
  KeralaVehicleAssetCache,
  VEHICLE_CATEGORIES,
} from '../vehicle_library/runtime/kerala-vehicle-loader.js?v=veh3';
import { RGBELoader } from '../vendor/three/loaders/RGBELoader.js';

const AVATARS = [
  { id: 'sera_hero', name: 'Sera · Kochi Street Legend (Sculpted GLB)', glbPreset: 'sera_hero' },
  { id: 'sera_alt', name: 'Sera · Preview Sculpt (Sculpted GLB)', glbPreset: 'sera_alt' },
  { id: 'si_rajesh_glb', name: 'SI Rajesh · Kerala Police (Sculpted GLB)', glbPreset: 'si_rajesh' },
  { id: 'maya_glb', name: 'Maya · Kochi Resident (Sculpted GLB)', glbPreset: 'maya_kerala' },
  { id: 'hero_mundu', name: 'Arjun · Legacy Mundu Rig', preset: null },
];

const MALAYALAM_LINES = [
  'നമസ്കാരം! സുഖമാണോ? (Hello! How are you?)',
  'ചൂട് ചായയും പഴംപൊരിയും വേണോ? (Want hot chai and banana fritters?)',
  'മഴ വരുന്നുണ്ട്, സൂക്ഷിച്ച് വണ്ടി ഓടിക്കൂ! (Rain is coming, drive carefully!)',
  'കൊച്ചിയിലേക്ക് സ്വാഗതം! (Welcome to Kochi!)',
  'കേരള പോലീസ് ചെക്കിംഗ് ഉണ്ട്, വേഗത ശ്രദ്ധിക്കൂ! (Kerala Police check ahead, watch your speed!)',
  'ആലപ്പുഴ വള്ളംകളി കണ്ടിട്ടുണ്ടോ? (Have you seen the Alappuzha boat race?)',
];

function waitForAPI() {
  return new Promise(resolve => {
    const check = () => {
      if (window.KERALA_API && window.THREE_EXT && window.THREE_EXT.ready) resolve();
      else setTimeout(check, 60);
    };
    check();
  });
}

class CC0AudioPlayer {
  constructor() {
    this.paths = {
      step1: 'assets/audio/footsteps/tone-step-1.wav',
      step2: 'assets/audio/footsteps/tone-step-2.wav',
      thunder: 'assets/audio/weather/cinematic-thunder-big.wav',
      door: 'assets/audio/sfx/props-doorbell.wav',
      hit: 'assets/audio/sfx/impact-deep-firm.wav',
      ui: 'assets/audio/ambience/waterdrop-ui-click.wav',
      coin: 'assets/audio/sfx/money-coin-drop.wav',
      crowd: 'assets/audio/crowd/crowd-clapping.wav',
    };
    this.unlocked = false;
    window.addEventListener('pointerdown', () => (this.unlocked = true), { once: true, passive: true });
    window.addEventListener('keydown', () => (this.unlocked = true), { once: true, passive: true });
  }
  play(key, vol = 0.25) {
    const api = window.KERALA_API;
    if (!this.unlocked || !api || !api.gfx.soundOn) return;
    const url = this.paths[key];
    if (!url) return;
    try {
      const a = new Audio(url);
      a.volume = Math.max(0, Math.min(1, vol));
      a.play().catch(() => {});
    } catch {}
  }
}

class AssetStreamer {
  constructor(T, ext) {
    this.T = T;
    this.gltfLoader = new ext.GLTFLoader();
    const draco = new ext.DRACOLoader();
    draco.setDecoderPath('./vendor/three/draco/');
    this.gltfLoader.setDRACOLoader(draco);
    this.SkeletonUtils = ext.SkeletonUtils;
    this.texLoader = new T.TextureLoader();
    this.cache = new Map();
    this.texCache = new Map();
    this.streamedGroups = new Map();
    this.loadedCount = 0;
  }

  loadGLTF(url) {
    if (this.cache.has(url)) return this.cache.get(url);
    const p = new Promise((resolve, reject) => {
      this.gltfLoader.load(
        url,
        gltf => {
          this.loadedCount++;
          resolve(gltf);
        },
        undefined,
        err => reject(err)
      );
    });
    this.cache.set(url, p);
    return p;
  }

  loadTexture(url, isColor = true, repeatX = 1, repeatY = 1) {
    const key = `${url}|${isColor}|${repeatX}|${repeatY}`;
    if (this.texCache.has(key)) return this.texCache.get(key);
    const p = new Promise((resolve, reject) => {
      this.texLoader.load(
        url,
        t => {
          t.wrapS = t.wrapT = this.T.RepeatWrapping;
          t.repeat.set(repeatX, repeatY);
          t.anisotropy = 4;
          t.colorSpace = isColor ? this.T.SRGBColorSpace : this.T.NoColorSpace;
          t.needsUpdate = true;
          resolve(t);
        },
        undefined,
        err => reject(err)
      );
    });
    this.texCache.set(key, p);
    return p;
  }

  normalizeToHeight(obj, targetH) {
    obj.updateMatrixWorld(true);
    obj.traverse(o => {
      if (o.isSkinnedMesh && o.skeleton) o.skeleton.update();
    });
    const box = new this.T.Box3();
    const v = new this.T.Vector3();
    obj.traverse(o => {
      if (!(o.isMesh || o.isSkinnedMesh) || !o.geometry?.attributes?.position) return;
      const pos = o.geometry.attributes.position;
      const step = Math.max(1, Math.floor(pos.count / 600));
      for (let i = 0; i < pos.count; i += step) {
        v.fromBufferAttribute(pos, i);
        if (o.isSkinnedMesh && typeof o.applyBoneTransform === 'function') o.applyBoneTransform(i, v);
        v.applyMatrix4(o.matrixWorld);
        box.expandByPoint(v);
      }
    });
    if (box.isEmpty()) box.setFromObject(obj);
    const size = new this.T.Vector3();
    box.getSize(size);
    const s = targetH / Math.max(size.y, 0.001);
    obj.scale.multiplyScalar(s);
    obj.updateMatrixWorld(true);
    const c = new this.T.Vector3();
    box.getCenter(c);
    obj.position.x -= c.x * s;
    obj.position.z -= c.z * s;
    obj.position.y -= box.min.y * s;
    return obj;
  }

  prepMeshes(root, castShadow = true, layer3 = true) {
    root.traverse(o => {
      if (o.isMesh || o.isSkinnedMesh) {
        o.castShadow = castShadow;
        o.receiveShadow = true;
        if (layer3) o.layers.enable(3);
        o.layers.enable(1);
        if (o.isSkinnedMesh) o.frustumCulled = false;
      }
    });
  }
}

class KeralaOpenWorld {
  constructor() {
    this.api = window.KERALA_API;
    this.T = this.api.T;
    this.streamer = new AssetStreamer(this.T, window.THREE_EXT);
    this.audio = new CC0AudioPlayer();
    this.activeAvatar = localStorage.getItem('kerala.avatar.v3') || 'sera_hero';
    this.customHero = null;
    this.glbAssetMgr = new GLBAssetManager(this.T, './kerala-characters/');
    this.k100Mgr = new Kerala100WorldManager(this.T, this.api, './kerala_npc_library/');
    this.vehCache = new KeralaVehicleAssetCache(this.T, './vehicle_library/', 4, 14);
    this.glbHeroCtrl = null;
    this.glbHeroData = null;
    this.weapon = 'fists'; // 'fists' | 'lathi'
    this.health = 100;
    this.stamina = 100;
    this.attackTimer = 0;
    this.attackCooldown = 0;
    this.waveTimer = 0;
    this.crouching = false;
    this.splashTimer = 0;
    this.mixers = [];
    this.animals = [];
    this.districtLoaded = new Set();
    this.inInterior = false;
    this.savedOutdoorPos = null;
    this.savedFollow = 3.49;
    this.interiorGroup = null;
    this.ceilingFan = null;
    this.interiorBounds = { minX: -109.25, maxX: -98.75, minY: 300.28, maxY: 303.4, minZ: -4.25, maxZ: 4.25 };
    this.safeHouseDoor = new this.T.Vector3(-134.8, 4.06, -34);
    this.trafficLights = [];

    // Active Mission State Machine
    this.mission = null;
    this.missionWaypoint = null;
    this.beaconGroup = null;

    // Persistent progression
    this.meta = { respect: 120, safeHouseOwned: false, ferrariOwned: false, rushWins: 0, chaiWins: 0 };
    try {
      const saved = JSON.parse(localStorage.getItem('kerala.openworld.v2'));
      if (saved) Object.assign(this.meta, saved);
    } catch {}
    if (this.meta.ferrariOwned) this.api.life.owned = true;
  }

  saveMeta() {
    try { localStorage.setItem('kerala.openworld.v2', JSON.stringify(this.meta)); } catch {}
  }

  async init() {
    this.installUI();
    this.bindKeys();
    this.buildSafeHouseMarker();
    this.buildBeacon();
    this.applyAmbientCGPBR();
    this.applyHDRIEnvironment();
    this.bindDrivableFerrari();
    this.upgradeStreetVehiclesToGLB();
    this.loadDistrictAssets(this.api.getIdx());
    // Step clear of curb streetlight pole if initial Market Road spawn landed inside it
    if (this.api.getIdx() === 7 && this.api.player.position.x > -135.8 && this.api.player.position.x < -134.0) {
      this.api.player.position.x = -136.6;
    }
    if (this.activeAvatar !== 'hero_mundu') this.switchAvatar(this.activeAvatar, false);
    this.spawnKerala100Crowd();
    this.updateGtaHud();
    this.startLoop();
    window.KERALA_OW = this;
  }

  async spawnKerala100Crowd() {
    const spots = [
      { x: -136.4, z: 10.5, categories: ['shopkeepers', 'elders'], yaw: 1.5 },
      { x: -135.8, z: -4.2, categories: ['youth', 'students'], yaw: 0.4 },
      { x: -136.2, z: -18.5, categories: ['drivers', 'workers'], yaw: 1.9 },
      { x: -135.9, z: -31.0, categories: ['teachers_healthcare', 'professionals'], yaw: 0.8 },
      { x: -73.6, z: 8.0, categories: ['shopkeepers', 'farmers'], yaw: -1.6 },
      { x: -73.8, z: -8.5, categories: ['police'], yaw: -1.4 },
      { x: -74.0, z: -24.0, categories: ['community_figures', 'elders'], yaw: -1.8 },
      { x: -73.5, z: -42.0, categories: ['youth', 'children'], yaw: -1.5 },
      { x: -136.0, z: 24.0, categories: ['fishermen', 'farmers'], yaw: 1.3 },
      { x: -135.9, z: -48.0, categories: ['students', 'youth'], yaw: 1.7 },
      { x: -73.8, z: 22.0, categories: ['professionals', 'teachers_healthcare'], yaw: -1.3 },
      { x: -73.6, z: -58.0, categories: ['workers', 'drivers'], yaw: -1.5 },
    ];
    try {
      await this.k100Mgr.spawnDistrictCrowd(spots);
    } catch (e) {
      console.warn('Kerala 100 crowd spawn skipped:', e);
    }
  }

  // Bind offline Poly Haven CC0 Kerala daylight HDRI for realistic clearcoat vehicle reflections!
  async applyHDRIEnvironment() {
    try {
      const renderer = this.api.renderer;
      if (!renderer || !this.api.scene) return;
      const pmrem = new this.T.PMREMGenerator(renderer);
      pmrem.compileEquirectangularShader();
      const hdr = await new RGBELoader().loadAsync('./vehicle_library/textures/hdri/kloofendal_48d_partly_cloudy_puresky_1k.hdr');
      hdr.mapping = this.T.EquirectangularReflectionMapping;
      const rt = pmrem.fromEquirectangular(hdr);
      hdr.dispose();
      this.api.scene.environment = rt.texture;
    } catch (e) {
      console.warn('HDRI environment skipped:', e);
    }
  }

  // Bind real scanned ambientCG 1K-JPG PBR maps directly into active streetMat shader uniforms!
  async applyAmbientCGPBR() {
    try {
      const [aspN, aspR, pavN] = await Promise.all([
        this.streamer.loadTexture('assets/textures/asphalt/Asphalt012_1K-JPG_NormalGL.jpg', false, 1, 1),
        this.streamer.loadTexture('assets/textures/asphalt/Asphalt012_1K-JPG_Roughness.jpg', false, 1, 1),
        this.streamer.loadTexture('assets/textures/pavers/PavingStones092_1K-JPG_NormalGL.jpg', false, 1, 1),
      ]);
      const apply = () => {
        const u = this.api.getPbrUniforms?.();
        if (!u) {
          setTimeout(apply, 180);
          return;
        }
        if (u.asphaltNormal) u.asphaltNormal.value = aspN;
        if (u.asphaltRough) u.asphaltRough.value = aspR;
        if (u.paverNormal) u.paverNormal.value = pavN;
      };
      apply();
      // Preload plaster/wood/roof/grass/sand in parallel for Safe House & environment
      Promise.allSettled([
        this.streamer.loadTexture('assets/textures/plaster/Plaster001_1K-JPG_Color.jpg', true, 3, 2),
        this.streamer.loadTexture('assets/textures/wood/Wood099_Color.jpg', true, 4, 4),
        this.streamer.loadTexture('assets/textures/roof/RoofingTiles013A_Color.jpg', true, 1, 1),
      ]);
    } catch {}
  }

  // Replace ALL primitive box parkedAuto, compact, patrol, patrol2, and moving traffic vehicles with real veh3.1 CC0 Indian GLBs!
  async upgradeStreetVehiclesToGLB() {
    const heroSwaps = [
      [this.api.parkedAuto, 'auto_bajaj_re', 'lod0'],
      [this.api.compact, 'retro_ambassador_mk4', 'lod0'],
      [this.api.patrol, 'emerg_kerala_police_car', 'lod0'],
      [this.api.patrol2, 'emerg_kerala_police_suv', 'lod0'],
    ];
    for (const [car, vid, lod] of heroSwaps) {
      if (!car) continue;
      try {
        await this.applyCC0VehicleToSlot(car, vid, { lod });
      } catch (e) {
        console.warn('CC0 vehicle swap skipped:', vid, e);
      }
    }
    const trafficList = this.api.traffic || [];
    const autoIds = ['auto_bajaj_re', 'auto_bajaj_compact'];
    const sedanIds = ['mod_mahindra_scorpio', 'retro_maruti_omni', 'truck_delivery_van', 'mod_maruti_swift'];
    let autoIdx = 0, sedanIdx = 0;
    for (const car of trafficList) {
      if (!car) continue;
      const v = car.variant;
      const vid = v === 'bus' ? 'bus_ksrtc_fast'
        : v === 'auto' ? autoIds[autoIdx++ % autoIds.length]
        : v === 'sport' ? 'mod_tata_nexon'
        : sedanIds[sedanIdx++ % sedanIds.length];
      try {
        await this.applyCC0VehicleToSlot(car, vid, { lod: 'lod1' });
      } catch (e) {
        console.warn('CC0 traffic swap skipped:', vid, e);
      }
    }
  }

  async applyCC0VehicleToSlot(car, vid, { lod = 'lod0' } = {}) {
    const inst = await this.vehCache.instantiate(vid, { lod });
    // Remove previous custom GLB skin if switching repeatedly
    if (car._keralaGLB) {
      car.chassis.remove(car._keralaGLB);
      car._keralaGLB = null;
    }
    for (const child of car.chassis.children) {
      if (!car.beamCones?.includes(child) && !car.flares?.includes(child)) child.visible = false;
    }
    for (const w of car.wheels || []) {
      let p = w;
      while (p.parent && p.parent !== car.root) p = p.parent;
      if (p !== car.chassis) p.visible = false;
    }
    car.hideDriver = true;
    inst.root.position.set(0, -0.04, 0);
    car.chassis.add(inst.root);
    car._keralaGLB = inst.root;
    car.wheels = inst.wheels.map(w => w.spinPivot);
    car.frontSteers = inst.wheels.filter(w => w.meta.steer).map(w => w.steerPivot);
    inst.setLights({ headlightsOn: true, siren: !!inst.meta.has_siren, time: 0.2 });
    return inst;
  }

  // Replace boxy privateCar geometry with real photorealistic Draco ferrari.glb — 100% DRIVABLE!
  async bindDrivableFerrari() {
    const car = this.api.privateCar;
    if (!car) return;
    try {
      const gltf = await this.streamer.loadGLTF('assets/vehicles/cars/ferrari.glb');
      const ferrari = gltf.scene.clone(true);
      this.streamer.normalizeToHeight(ferrari, 1.24);
      this.streamer.prepMeshes(ferrari, true, true);

      // Hide old boxy procedural meshes on privateCar (keep beamCones & flares intact!)
      for (const child of car.chassis.children) {
        if (!car.beamCones.includes(child) && !car.flares.includes(child)) {
          child.visible = false;
        }
      }
      for (const w of car.wheels) {
        let p = w;
        while (p.parent && p.parent !== car.root) p = p.parent;
        if (p !== car.chassis) p.visible = false;
      }

      car.hideDriver = true;
      car.chassis.add(ferrari);

      // Wire real Ferrari wheel meshes into spin & front-steering arrays!
      const glbWheels = [];
      const glbFrontSteers = [];
      let glbSteerWheel = null;
      ferrari.traverse(o => {
        if (/^wheel_(fl|fr|rl|rr)$/.test(o.name)) {
          glbWheels.push(o);
          if (o.name === 'wheel_fl' || o.name === 'wheel_fr') {
            // Wrap front wheels inside steer pivot cleanly
            const piv = new this.T.Group();
            piv.position.copy(o.position);
            o.position.set(0, 0, 0);
            const parent = o.parent;
            if (parent) {
              parent.remove(o);
              piv.add(o);
              parent.add(piv);
              glbFrontSteers.push(piv);
            }
          }
        } else if (o.name === 'steering_wheel') {
          glbSteerWheel = o;
        }
      });
      if (glbWheels.length) car.wheels = glbWheels;
      if (glbFrontSteers.length) car.frontSteers = glbFrontSteers;
      if (glbSteerWheel) car.steeringWheel = glbSteerWheel;
      // Place prominently near Market Road spawn!
      this.api.placeCar(car, 52, 3.38);
      this.ferrariCar = car;
    } catch (e) {
      console.warn('Could not attach drivable Ferrari GLB:', e);
    }
  }

  async switchAvatar(id, notify = true) {
    const def = AVATARS.find(a => a.id === id) || AVATARS[0];
    this.activeAvatar = def.id;
    try { localStorage.setItem('kerala.avatar.v3', def.id); } catch {}
    const { player, body, pelvis, wraps, packGroup, packStraps } = this.api;

    if (this.customHero) {
      player.remove(this.customHero.root);
      this.customHero = null;
    }
    if (this.glbHeroData) {
      player.remove(this.glbHeroData.root);
      this.glbHeroData = null;
      this.glbHeroCtrl = null;
    }
    if (packGroup) packGroup.visible = false;
    if (packStraps) packStraps.visible = false;

    if (def.glbPreset || id.startsWith('krl_')) {
      try {
        const ch = id.startsWith('krl_')
          ? await this.k100Mgr.cache.loadCharacter(id)
          : await loadKeralaGLBCharacter(this.T, this.glbAssetMgr, def.glbPreset);
        ch.root.traverse(o => {
          if (o.isMesh || o.isSkinnedMesh) {
            o.layers.enable(3);
            o.layers.enable(1);
          }
        });
        ch.root.rotation.y = Math.PI; // face forward (-Z) away from chase camera
        player.add(ch.root);
        this.glbHeroData = ch;
        this.glbHeroCtrl = new GLBCharacterController(this.T, ch, { getGroundY: () => 0 });
        this.glbHeroCtrl.pos = new this.T.Vector3(0, 0, 0); // local offset inside player
        this.glbHeroCtrl.yaw = Math.PI;
        body.visible = false;
        pelvis.visible = false;
        wraps.forEach(([o]) => (o.visible = false));
        if (this.api.lathiMesh) this.api.lathiMesh.visible = false;
        if (notify) {
          this.audio.play('ui', 0.25);
          this.api.notify('Character · ' + (ch.meta?.name || def.name));
        }
      } catch (e) {
        console.warn('GLB avatar load failed, keeping fallback:', e);
        body.visible = true;
        pelvis.visible = true;
        wraps.forEach(([o]) => (o.visible = true));
      }
      return;
    }

    if (!def.preset) {
      body.visible = true;
      pelvis.visible = true;
      wraps.forEach(([o]) => (o.visible = true));
      this.setWeapon(this.weapon, false);
      if (notify) {
        this.audio.play('ui', 0.25);
        this.api.notify('Avatar · ' + def.name);
      }
      return;
    }

    const built = this.api.buildKeralaHuman(def.preset);
    built.root.rotation.y = Math.PI;
    player.add(built.root);
    this.customHero = built;
    body.visible = false;
    pelvis.visible = false;
    wraps.forEach(([o]) => (o.visible = false));
    if (notify) {
      this.audio.play('ui', 0.25);
      this.api.notify('Avatar · ' + def.name);
    }
  }

  setWeapon(w, notify = true) {
    this.weapon = w === 'lathi' ? 'lathi' : 'fists';
    if (this.api.lathiMesh) this.api.lathiMesh.visible = this.weapon === 'lathi' && !this.customHero;
    if (notify) this.api.notify(this.weapon === 'lathi' ? 'Equipped · Kerala Police Lathi' : 'Equipped · Fists');
    this.updateGtaHud();
  }

  async loadDistrictAssets(idx) {
    if (this.districtLoaded.has(idx)) return;
    this.districtLoaded.add(idx);
    const group = new this.T.Group();
    group.name = 'streamed_district_' + idx;
    this.api.scene.add(group);
    this.streamer.streamedGroups.set(idx, group);

    if (idx === 7) {
      // Market Road (Kochi): realistic street infrastructure & Indian cow — NO sci-fi soldiers or foreign dancers!
      await Promise.allSettled([
        this.spawnProp(group, 'assets/environment/roads/TrafficLight.glb', -131.5, 4.04, -22, 4.8, 0),
        this.spawnProp(group, 'assets/environment/roads/TrafficLight.glb', -131.5, 4.04, -56, 4.8, 0),
        this.spawnProp(group, 'assets/environment/roads/TrafficLight.glb', -76.5, 4.04, -56, 4.8, Math.PI),
        this.spawnProp(group, 'assets/environment/roads/TrafficLight.glb', -131.5, 4.04, 42, 4.8, 0),
        this.spawnProp(group, 'assets/environment/props/Sign_Stop.glb', -134.2, 4.04, 6, 2.4, Math.PI / 2),
        this.spawnProp(group, 'assets/environment/props/Sign_NoParking.glb', -73.8, 4.04, 18, 2.3, -Math.PI / 2),
        this.spawnAnimal(group, 'assets/environment/props/Cow.glb', -96, 4.04, 88, 1.45, 1.2),
      ]);
      for (const [tx, tz] of [[-131.5, -22], [-131.5, -56], [-76.5, -56], [-131.5, 42]]) {
        const bulb = new this.T.Mesh(
          new this.T.SphereGeometry(0.16, 10, 8),
          new this.T.MeshStandardMaterial({ color: 0x22ff44, emissive: 0x22ff44, emissiveIntensity: 3.5 })
        );
        bulb.position.set(tx, 8.2, tz);
        group.add(bulb);
        this.trafficLights.push(bulb);
      }
    } else if (idx === 0) {
      await Promise.allSettled([
        this.spawnProp(group, 'assets/vehicles/boats/BoatWSail.glb', -5, -0.05, -24, 5.5, 0.4),
        this.spawnProp(group, 'assets/vehicles/boats/Boat.glb', 18, -0.05, -18, 2.2, -0.8),
        this.spawnAnimal(group, 'assets/environment/props/Cow.glb', -37, this.api.surface(-37, 29), 29, 1.4, -0.6),
      ]);
    } else if (idx === 4) {
      await Promise.allSettled([
        this.spawnProp(group, 'assets/vehicles/boats/CruiseShip.glb', -235, -0.2, -160, 14.0, 0.2),
        this.spawnProp(group, 'assets/vehicles/boats/Lifeboat.glb', -195, -0.05, -150, 2.4, 1.1),
      ]);
    } else if (idx === 5) {
      await Promise.allSettled([
        this.spawnAnimal(group, 'assets/environment/props/Deer.glb', 344, this.api.surface(344, 412), 412, 1.35, 0.4),
        this.spawnAnimal(group, 'assets/environment/props/Deer.glb', 348, this.api.surface(348, 415), 415, 1.25, -0.5),
      ]);
    }
  }

  async spawnProp(parent, url, x, y, z, targetH, rotY = 0) {
    try {
      const gltf = await this.streamer.loadGLTF(url);
      const wrap = new this.T.Group();
      const obj = gltf.scene.clone(true);
      this.streamer.normalizeToHeight(obj, targetH);
      this.streamer.prepMeshes(obj, true, true);
      wrap.add(obj);
      wrap.position.set(x, y, z);
      wrap.rotation.y = rotY;
      parent.add(wrap);
      return wrap;
    } catch {}
  }

  async spawnAnimal(parent, url, x, y, z, height, rotY = 0) {
    try {
      const gltf = await this.streamer.loadGLTF(url);
      const wrap = new this.T.Group();
      const clone = this.streamer.SkeletonUtils.clone(gltf.scene);
      this.streamer.normalizeToHeight(clone, height);
      this.streamer.prepMeshes(clone, true, true);
      wrap.add(clone);
      wrap.position.set(x, y, z);
      wrap.rotation.y = rotY;
      parent.add(wrap);
      if (gltf.animations && gltf.animations.length) {
        const mixer = new this.T.AnimationMixer(clone);
        const idle = gltf.animations.find(a => /idle|graze|eat|walk/i.test(a.name)) || gltf.animations[0];
        mixer.clipAction(idle).play();
        this.mixers.push(mixer);
      }
      this.animals.push({ wrap, baseX: x, baseZ: z, phase: Math.random() * 6.28 });
    } catch {}
  }

  buildSafeHouseMarker() {
    const T = this.T;
    const g = new T.Group();
    g.position.copy(this.safeHouseDoor);
    const ring = new T.Mesh(
      new T.TorusGeometry(0.68, 0.055, 8, 28).rotateX(Math.PI / 2),
      new T.MeshBasicMaterial({ color: 0x5ce66d, transparent: true, opacity: 0.9 })
    );
    ring.position.y = 0.08;
    const col = new T.Mesh(
      new T.CylinderGeometry(0.62, 0.62, 2.2, 20, 1, true),
      new T.MeshBasicMaterial({ color: 0x5ce66d, transparent: true, opacity: 0.16, side: T.DoubleSide, depthWrite: false })
    );
    col.position.y = 1.1;
    g.add(ring, col);
    this.api.scene.add(g);
    this.doorMarker = g;
  }

  buildBeacon() {
    const T = this.T;
    const g = new T.Group();
    const ring = new T.Mesh(
      new T.TorusGeometry(2.2, 0.12, 10, 32).rotateX(Math.PI / 2),
      new T.MeshBasicMaterial({ color: 0xffd24a, transparent: true, opacity: 0.9 })
    );
    ring.position.y = 0.18;
    const cyl = new T.Mesh(
      new T.CylinderGeometry(2.1, 2.1, 14, 24, 1, true),
      new T.MeshBasicMaterial({ color: 0xffd24a, transparent: true, opacity: 0.16, side: T.DoubleSide, depthWrite: false })
    );
    cyl.position.y = 7.0;
    g.add(ring, cyl);
    g.visible = false;
    this.api.scene.add(g);
    this.beaconGroup = g;
    this.beaconRing = ring;
    this.beaconCyl = cyl;
  }

  async ensureInteriorBuilt() {
    if (this.interiorGroup) return;
    const T = this.T;
    const grp = new T.Group();
    grp.position.set(-104, 300, 0);

    // Real scanned ambientCG 1K PBR textures for authentic Kochi Safe House apartment!
    const [wdC, wdN, wdR, plC, plN, plR] = await Promise.all([
      this.streamer.loadTexture('assets/textures/wood/Wood099_Color.jpg', true, 4, 4).catch(() => null),
      this.streamer.loadTexture('assets/textures/wood/Wood099_NormalGL.jpg', false, 4, 4).catch(() => null),
      this.streamer.loadTexture('assets/textures/wood/Wood099_Roughness.jpg', false, 4, 4).catch(() => null),
      this.streamer.loadTexture('assets/textures/plaster/Plaster001_1K-JPG_Color.jpg', true, 3, 2).catch(() => null),
      this.streamer.loadTexture('assets/textures/plaster/Plaster001_1K-JPG_NormalGL.jpg', false, 3, 2).catch(() => null),
      this.streamer.loadTexture('assets/textures/plaster/Plaster001_1K-JPG_Roughness.jpg', false, 3, 2).catch(() => null),
    ]);

    const floorMat = new T.MeshStandardMaterial({
      color: wdC ? 0xb5865a : 0x7c5132,
      map: wdC,
      normalMap: wdN,
      normalScale: new T.Vector2(0.55, 0.55),
      roughnessMap: wdR,
      roughness: 0.52,
    });
    const wallMat = new T.MeshStandardMaterial({
      color: plC ? 0xf7eee0 : 0xeee4d2,
      map: plC,
      normalMap: plN,
      normalScale: new T.Vector2(0.45, 0.45),
      roughnessMap: plR,
      roughness: 0.86,
    });
    const trimMat = new T.MeshStandardMaterial({ color: 0x3b2416, roughness: 0.55 });
    const ceilMat = new T.MeshStandardMaterial({ color: 0xf4eee4, roughness: 0.92 });
    const mk = (w, h, d, m, x, y, z) => {
      const o = new T.Mesh(new T.BoxGeometry(w, h, d), m);
      o.position.set(x, y, z);
      o.receiveShadow = true;
      grp.add(o);
      return o;
    };

    mk(12, 0.2, 10, floorMat, 0, -0.1, 0);
    mk(12, 0.2, 10, ceilMat, 0, 3.8, 0);
    mk(12, 3.9, 0.25, wallMat, 0, 1.9, -5);
    mk(12, 3.9, 0.25, wallMat, 0, 1.9, 5);
    mk(0.25, 3.9, 10, wallMat, -6, 1.9, 0);
    mk(0.25, 3.9, 10, wallMat, 6, 1.9, 0);

    // Teakwood baseboards & crown molding
    mk(12, 0.16, 0.08, trimMat, 0, 0.08, -4.85);
    mk(12, 0.16, 0.08, trimMat, 0, 0.08, 4.85);
    mk(0.08, 0.16, 10, trimMat, -5.85, 0.08, 0);
    mk(0.08, 0.16, 10, trimMat, 5.85, 0.08, 0);
    mk(12, 0.12, 0.1, trimMat, 0, 3.68, -4.84);
    mk(12, 0.12, 0.1, trimMat, 0, 3.68, 4.84);

    // Kochi Balcony Window on north wall (-Z) with golden afternoon sunlight & curtains
    mk(2.8, 1.9, 0.08, new T.MeshStandardMaterial({ color: 0xffd58f, emissive: 0xffbe66, emissiveIntensity: 0.72, roughness: 0.2 }), -0.4, 2.0, -4.86);
    mk(2.96, 0.10, 0.14, trimMat, -0.4, 2.98, -4.82);
    mk(2.96, 0.12, 0.18, trimMat, -0.4, 1.02, -4.82);
    mk(0.10, 1.96, 0.14, trimMat, -1.86, 2.0, -4.82);
    mk(0.10, 1.96, 0.14, trimMat, 1.06, 2.0, -4.82);
    mk(0.06, 1.9, 0.12, trimMat, -0.4, 2.0, -4.82);
    const curtMat = new T.MeshStandardMaterial({ color: 0x7d2c28, roughness: 0.85 });
    mk(0.45, 2.25, 0.12, curtMat, -1.85, 1.9, -4.74);
    mk(0.45, 2.25, 0.12, curtMat, 1.05, 1.9, -4.74);

    // Traditional rotating Kerala ceiling fan
    const fan = new T.Group();
    fan.position.set(0, 3.35, -0.4);
    const rod = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.45, 10), trimMat);
    rod.position.y = 0.22;
    const hub = new T.Mesh(new T.CylinderGeometry(0.18, 0.16, 0.12, 16), trimMat);
    fan.add(rod, hub);
    for (let i = 0; i < 3; i++) {
      const blade = new T.Mesh(new T.BoxGeometry(1.15, 0.02, 0.15), trimMat);
      blade.position.set(Math.cos((i * Math.PI * 2) / 3) * 0.62, -0.02, Math.sin((i * Math.PI * 2) / 3) * 0.62);
      blade.rotation.y = -(i * Math.PI * 2) / 3;
      fan.add(blade);
    }
    grp.add(fan);
    this.ceilingFan = fan;

    // Warm golden pendant + ambient lamp lighting
    const roomLight = new T.PointLight(0xffdca6, 20, 20, 1.3);
    roomLight.position.set(-0.2, 3.1, -0.6);
    grp.add(roomLight);
    const winLight = new T.PointLight(0xffc97d, 10, 14, 1.4);
    winLight.position.set(-0.4, 2.0, -3.5);
    grp.add(winLight);

    const exitPad = new T.Mesh(
      new T.CylinderGeometry(0.65, 0.65, 0.1, 20),
      new T.MeshBasicMaterial({ color: 0x5ce66d, transparent: true, opacity: 0.5 })
    );
    exitPad.position.set(0, 0.05, 4.1);
    grp.add(exitPad);

    this.api.scene.add(grp);
    this.interiorGroup = grp;

    const items = [
      ['assets/interiors/Bed_King.glb', -3.6, 0, -2.9, 1.05, 0],
      ['assets/interiors/Couch_L.glb', 1.4, 0, -1.6, 0.96, 0],
      ['assets/interiors/Bookshelf.glb', -4.2, 0, -4.4, 2.2, 0],
      ['assets/interiors/Shelf_Large.glb', 3.2, 0, -4.4, 2.0, 0],
      ['assets/interiors/Chair_1.glb', -0.4, 0, 1.4, 0.92, Math.PI],
      ['assets/interiors/Chair_4.glb', 1.8, 0, 1.4, 0.92, Math.PI],
      ['assets/interiors/Kitchen_Cabinet1.glb', 4.6, 0, -1.5, 0.92, -Math.PI / 2],
      ['assets/interiors/Kitchen_Cabinet2.glb', 4.6, 0, 0.2, 0.92, -Math.PI / 2],
      ['assets/interiors/Kitchen_3Drawers.glb', 4.6, 0, 1.9, 0.92, -Math.PI / 2],
      ['assets/interiors/Houseplant_1.glb', -5.0, 0, 3.6, 1.4, 0],
      ['assets/interiors/Houseplant_1.glb', 5.0, 0, 3.6, 1.3, 1.2],
      ['assets/interiors/Light_Desk.glb', 4.6, 0.95, 0.2, 0.55, 0],
      ['assets/interiors/Door_7.glb', 0, 0, 4.82, 2.3, Math.PI],
    ];
    for (const [url, x, y, z, h, rY] of items) this.spawnProp(grp, url, x, y, z, h, rY);
  }

  async toggleInterior() {
    this.audio.play('door', 0.35);
    if (!this.inInterior) {
      await this.ensureInteriorBuilt();
      this.savedOutdoorPos = this.api.player.position.clone();
      if (this.api.getFollow) this.savedFollow = this.api.getFollow();
      this.inInterior = true;
      this.api.player.position.set(-104, 300.05, 1.8);
      this.api.setYawPitch?.(0, -0.08);
      this.api.setFollow?.(2.35);

      // Safe House gameplay perks: full heal + clear wanted level if out of police chase!
      this.health = 100;
      if (this.api.law.level > 0 && this.api.law.seen < 12) {
        this.api.clearLaw();
        this.api.notify('Safe House · Health 100% & Wanted Level Cleared!');
      } else {
        this.api.notify('Kochi Safe House · Health Restored 100% · Press E at door to exit');
      }
      this.updateGtaHud();
    } else {
      this.inInterior = false;
      if (this.savedOutdoorPos) this.api.player.position.copy(this.savedOutdoorPos);
      this.api.setFollow?.(this.savedFollow || 3.49);
      this.api.notify('Returned to Kochi Market Road');
    }
  }

  showSplash(title, sub, color = '#ffd666', duration = 3.2) {
    const el = document.getElementById('gtaSplash');
    if (!el) return;
    document.getElementById('spTitle').textContent = title;
    document.getElementById('spTitle').style.color = color;
    document.getElementById('spSub').textContent = sub;
    el.hidden = false;
    this.splashTimer = duration;
  }

  onBusted(cost) {
    this.failMission('Busted by Kerala Police');
    this.health = 100;
    this.stamina = 100;
    this.showSplash('BUSTED', `Kerala Police fined −₹${cost}`, '#ff453a', 3.4);
    this.updateGtaHud();
  }

  // Real playable GTA missions with 3D checkpoint beacons, live minimap GPS, and countdown timers!
  startMission(id) {
    this.api.hidePanel();
    if (this.api.getIdx() !== 7) this.api.travel(7, true);
    if (this.inInterior) this.toggleInterior();

    if (id === 'street_rush') {
      const pts = [
        { x: -130, z: -28 },
        { x: -130, z: -78 },
        { x: -78, z: -78 },
        { x: -78, z: 4 },
        { x: -130, z: 42 },
      ];
      this.mission = {
        id,
        title: 'Kochi Street Rush',
        step: 0,
        pts,
        timer: 75,
        reward: 350,
        respect: 80,
      };
      this.audio.play('ui', 0.35);
      this.api.notify('Mission Started · Get in any vehicle & race through 5 checkpoints!');
    } else if (id === 'ferrari_heist') {
      this.mission = {
        id,
        title: 'Grand Theft Ferrari',
        stage: 'steal',
        timer: 120,
        reward: 600,
        respect: 150,
      };
      this.audio.play('ui', 0.35);
      this.api.notify('Mission Started · Steal the red Ferrari GT & lose the Kerala Police!');
    } else if (id === 'chai_express') {
      this.mission = {
        id,
        title: 'Chai & Spice Express',
        stage: 'pickup',
        pickup: { x: -136, z: 12 },
        dropoff: { x: -73, z: -50 },
        timer: 90,
        reward: 220,
        respect: 55,
      };
      this.audio.play('ui', 0.35);
      this.api.notify('Mission Started · Pick up the spice parcel at Leela’s Chai Stall!');
    }
    this.updateMissionHUD(0);
  }

  completeMission() {
    if (!this.mission) return;
    const m = this.mission;
    this.api.life.cash += m.reward;
    this.meta.respect += m.respect;
    if (m.id === 'ferrari_heist') {
      this.meta.ferrariOwned = true;
      this.api.life.owned = true;
    } else if (m.id === 'street_rush') {
      this.meta.rushWins++;
    } else if (m.id === 'chai_express') {
      this.meta.chaiWins++;
    }
    this.api.saveRun();
    this.saveMeta();
    this.audio.play('crowd', 0.32);
    this.showSplash('MISSION PASSED', `${m.title} · +₹${m.reward} · +${m.respect} RESPECT`, '#ffd666', 3.8);
    this.mission = null;
    this.missionWaypoint = null;
    if (this.beaconGroup) this.beaconGroup.visible = false;
    const banner = document.getElementById('missionBanner');
    if (banner) banner.hidden = true;
    this.updateGtaHud();
  }

  failMission(reason) {
    if (!this.mission) return;
    const title = this.mission.title;
    this.showSplash('MISSION FAILED', `${title} · ${reason}`, '#ff453a', 3.2);
    this.mission = null;
    this.missionWaypoint = null;
    if (this.beaconGroup) this.beaconGroup.visible = false;
    const banner = document.getElementById('missionBanner');
    if (banner) banner.hidden = true;
  }

  updateMissionHUD(dt) {
    const banner = document.getElementById('missionBanner');
    if (!this.mission) {
      if (banner) banner.hidden = true;
      this.missionWaypoint = null;
      if (this.beaconGroup) this.beaconGroup.visible = false;
      return;
    }

    const m = this.mission;
    m.timer = Math.max(0, m.timer - dt);
    if (m.timer <= 0) {
      this.failMission('Time Expired');
      return;
    }

    const p = this.api.player.position;
    let objText = '';
    let wp = null;
    let col = '#ffd24a';

    if (m.id === 'street_rush') {
      if (!this.api.isDriving() && m.step === 0) {
        objText = 'Board any vehicle (Ferrari, Sedan, or Auto)';
        const fp = this.api.privateCar.root.position;
        wp = { x: fp.x, z: fp.z };
      } else {
        const pt = m.pts[m.step];
        objText = `Checkpoint ${m.step + 1}/${m.pts.length}`;
        wp = pt;
        if (Math.hypot(p.x - pt.x, p.z - pt.z) < 7.2) {
          this.audio.play('coin', 0.35);
          m.step++;
          if (m.step >= m.pts.length) {
            this.completeMission();
            return;
          }
          this.api.notify(`Checkpoint ${m.step}/${m.pts.length} cleared!`);
        }
      }
    } else if (m.id === 'ferrari_heist') {
      const carPos = this.api.privateCar.root.position;
      if (m.stage === 'steal') {
        objText = 'Steal the red Ferrari GT';
        wp = { x: carPos.x, z: carPos.z };
        col = '#ff453a';
        if (this.api.getDriving() === this.api.privateCar) {
          m.stage = 'escape';
          this.api.notify('Ferrari stolen! Outrun the Kerala Police or reach your Safe House!');
        }
      } else {
        objText = this.api.law.level > 0 ? 'Lose the Kerala Police!' : 'Ferrari Secured!';
        wp = { x: this.safeHouseDoor.x, z: this.safeHouseDoor.z };
        col = '#5ce66d';
        if (this.api.law.level === 0) {
          this.completeMission();
          return;
        }
      }
    } else if (m.id === 'chai_express') {
      if (m.stage === 'pickup') {
        objText = 'Pick up parcel at Leela’s Chai Stall';
        wp = m.pickup;
        if (Math.hypot(p.x - wp.x, p.z - wp.z) < 4.5) {
          this.audio.play('coin', 0.35);
          m.stage = 'dropoff';
          m.timer = 45;
          this.api.notify('Parcel collected! Race to Jose’s Dropoff (45s)!');
        }
      } else {
        objText = 'Deliver parcel to Jose’s Dropoff';
        wp = m.dropoff;
        col = '#44d8ff';
        if (Math.hypot(p.x - wp.x, p.z - wp.z) < 6.0) {
          this.completeMission();
          return;
        }
      }
    }

    if (wp) {
      this.missionWaypoint = { x: wp.x, z: wp.z, color: col };
      if (this.beaconGroup) {
        this.beaconGroup.visible = !this.inInterior;
        this.beaconGroup.position.set(wp.x, this.api.streetY, wp.z);
        this.beaconRing.material.color.set(col);
        this.beaconCyl.material.color.set(col);
        this.beaconRing.scale.setScalar(1 + Math.sin(performance.now() * 0.006) * 0.08);
      }
    }

    if (banner) {
      banner.hidden = false;
      document.getElementById('mTitle').textContent = m.title.toUpperCase();
      document.getElementById('mObj').textContent = objText;
      const dist = wp ? Math.round(Math.hypot(p.x - wp.x, p.z - wp.z)) : 0;
      document.getElementById('mDist').textContent = `${dist} m`;
      const secs = Math.ceil(m.timer);
      document.getElementById('mTimer').textContent = `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}`;
    }
  }

  performAttack() {
    if (this.api.isDriving() || this.attackCooldown > 0 || this.inInterior) return;
    this.attackTimer = 0.36;
    this.attackCooldown = 0.42;
    this.audio.play('hit', this.weapon === 'lathi' ? 0.36 : 0.25);

    const p = this.api.player.position;
    const range = this.weapon === 'lathi' ? 2.65 : 2.1;
    let hitNpc = null;
    for (const n of this.api.citizens) {
      if (n.root.position.distanceTo(p) <= range) {
        hitNpc = n;
        break;
      }
    }
    if (hitNpc) {
      hitNpc.hitFlash = 0.65;
      hitNpc.flee = 12;
      hitNpc.fleeDir = hitNpc.root.position.z >= p.z ? 1 : -1;
      const isCop = hitNpc.role === 'Kerala Police';
      this.api.life.cash += isCop ? 30 : 15;
      this.meta.respect += isCop ? 15 : 5;
      this.api.saveRun();
      this.saveMeta();
      this.audio.play('coin', 0.28);
      this.api.report(isCop ? 2 : 1, isCop ? 'Assaulting Kerala Police' : 'Street Assault');
      this.api.notify(
        isCop
          ? 'അയ്യോ! പോലീസിനെ അടിച്ചോ? ★★ Wanted! (+₹30)'
          : `അയ്യോ! പോലീസിനെ വിളിക്ക്! (+₹15)`
      );
      this.updateGtaHud();
    }
  }

  updateGtaHud() {
    const cashEl = document.getElementById('gtaCash');
    const hpEl = document.getElementById('hpFill');
    const stEl = document.getElementById('stFill');
    const repEl = document.getElementById('gtaRespect');
    const wpEl = document.getElementById('gtaWeapon');
    if (cashEl) cashEl.textContent = `₹${this.api.life.cash}`;
    if (hpEl) hpEl.style.width = `${Math.max(0, Math.min(100, this.health))}%`;
    if (stEl) stEl.style.width = `${Math.max(0, Math.min(100, this.stamina))}%`;
    if (repEl) repEl.textContent = `★ ${this.meta.respect}`;
    if (wpEl) wpEl.textContent = this.weapon === 'lathi' ? 'Lathi [2]' : 'Fists [1]';
  }

  installUI() {
    const style = document.createElement('style');
    style.textContent = `
      #owBar{display:flex;gap:3px;margin-top:4px;flex-wrap:wrap}
      #owBar button{background:#0e1612e0;padding:.5em .72em;font-size:.86em;border-radius:5px;color:#ffe29d;border:1px solid #ffd27044}
      #owBar button:hover{background:#212f25}
    `;
    document.head.appendChild(style);
    const journey = document.getElementById('journey');
    if (journey) {
      const bar = document.createElement('div');
      bar.id = 'owBar';
      bar.innerHTML = `<button id="owAvatars" title="Switch Kerala Character">Characters</button><button id="owGarage" title="Browse & Drive 56 Indian Vehicles">Garage (56)</button><button id="owMissions" title="Playable Missions (J)">Missions</button><button id="owEnter" title="Enter Kochi Safe House">Safe House</button>`;
      journey.appendChild(bar);
      document.getElementById('owGarage').onclick = () => this.openGaragePanel();
      document.getElementById('owAvatars').onclick = () => this.openAvatarPanel();
      document.getElementById('owMissions').onclick = () => this.openMissionsPanel();
      document.getElementById('owEnter').onclick = () => this.toggleInterior();
    }
  }

  async openAvatarPanel() {
    const html =
      `<small>AUTHENTIC KERALA CHARACTERS</small><h2>Choose Character</h2>` +
      AVATARS.map(a => `<button class="item ${this.activeAvatar === a.id ? 'active' : ''}" data-av="${a.id}">${a.name}</button>`).join('') +
      `<hr style="border:0;border-top:1px solid #ffffff22;margin:10px 0">` +
      `<small>KERALA 100 NPC LIBRARY (100 UNIQUE GLBs)</small>` +
      `<select id="k100OwCat" style="width:100%;margin:6px 0;padding:6px;border-radius:6px;background:#10221d;color:#fff;border:1px solid #fff3">${KERALA_CATEGORIES.map(c => `<option value="${c.id}">${c.label}</option>`).join('')}</select>` +
      `<div id="k100OwList" style="max-height:210px;overflow-y:auto;display:flex;flex-direction:column;gap:3px"></div>` +
      `<p><small>G / Click: Attack · 1/2: Fists/Lathi · E: Drive/Enter · J: Missions · T: Malayalam</small></p>`;
    this.api.openPanel(html);
    document.querySelectorAll('[data-av]').forEach(b => {
      b.onclick = () => {
        this.switchAvatar(b.dataset.av, true);
        this.openAvatarPanel();
      };
    });
    try {
      const m = await this.k100Mgr.cache.loadManifest();
      const catEl = document.getElementById('k100OwCat');
      const listEl = document.getElementById('k100OwList');
      const paint = () => {
        if (!catEl || !listEl) return;
        const cat = catEl.value;
        listEl.innerHTML = m.characters
          .filter(c => cat === 'all' || c.category === cat)
          .map(c => `<button class="item ${this.activeAvatar === c.id ? 'active' : ''}" data-k100="${c.id}">${c.id} · ${c.name} <small>${c.occupation}</small></button>`)
          .join('');
        listEl.querySelectorAll('[data-k100]').forEach(b => {
          b.onclick = () => { this.switchAvatar(b.dataset.k100, true); this.api.hidePanel(); };
        });
      };
      catEl.onchange = paint;
      paint();
    } catch {}
  }

  async openGaragePanel() {
    const html =
      `<small>CC0 1.0 · REAL-SCALE GLB FLEET</small><h2>Kerala Garage (56)</h2>` +
      `<a class="item" href="vehicle_library/showroom.html" style="display:block;text-align:center;background:#ffe3ab;color:#14322e;font-weight:600;margin-bottom:6px;text-decoration:none">Open Rapier3D Showroom & Test Track ↗</a>` +
      `<select id="owVehCat" style="width:100%;margin:4px 0 6px;padding:6px;border-radius:6px;background:#10221d;color:#fff;border:1px solid #fff3">${VEHICLE_CATEGORIES.map(c => `<option value="${c.id}">${c.label}</option>`).join('')}</select>` +
      `<div id="owVehList" style="max-height:240px;overflow-y:auto;display:flex;flex-direction:column;gap:3px"></div>`;
    this.api.openPanel(html);
    try {
      const m = await this.vehCache.loadManifest();
      const catEl = document.getElementById('owVehCat');
      const listEl = document.getElementById('owVehList');
      const paint = () => {
        const cat = catEl.value;
        listEl.innerHTML = m.vehicles
          .filter(v => cat === 'all' || v.category === cat)
          .map(v => `<button class="item" data-vid="${v.id}">${v.name} <small>${v.wheels.length}W · ${v.mass_kg}kg</small></button>`)
          .join('');
        listEl.querySelectorAll('[data-vid]').forEach(b => {
          b.onclick = async () => {
            const vid = b.dataset.vid;
            const slot = this.api.getDriving?.() || this.api.compact;
            if (slot) {
              await this.applyCC0VehicleToSlot(slot, vid);
              this.api.notify(`Loaded ${b.textContent.split(' ')[0]} — press E nearby to drive!`);
            }
            this.api.hidePanel();
          };
        });
      };
      catEl.onchange = paint;
      paint();
    } catch (e) {
      console.warn('Garage load failed:', e);
    }
  }

  openMissionsPanel() {
    const cash = this.api.life.cash;
    const html =
      `<small>RESPECT ★ ${this.meta.respect} · WALLET ₹${cash}</small><h2>Kochi Missions</h2>` +
      `<button class="item" id="mRush">Kochi Street Rush · 5 Checkpoints (+₹350)</button>` +
      `<button class="item" id="mFerrari">${this.meta.ferrariOwned ? 'Ferrari GT Owned ✓ (Replay Heist)' : 'Grand Theft Ferrari · Steal & Escape (+₹600)'}</button>` +
      `<button class="item" id="mChai">Chai &amp; Spice Express · Timed Delivery (+₹220)</button>` +
      `<button class="item" id="mSafe">${this.meta.safeHouseOwned ? 'Enter Kochi Safe House ✓' : 'Buy Safe House · ₹450'}</button>` +
      `<button class="item" id="mCancel" ${this.mission ? '' : 'disabled'}>Cancel Active Mission</button>` +
      `<p><small>Streamed GLB/PBR assets active: ${this.streamer.loadedCount}</small></p>`;
    this.api.openPanel(html);

    document.getElementById('mRush').onclick = () => this.startMission('street_rush');
    document.getElementById('mFerrari').onclick = () => this.startMission('ferrari_heist');
    document.getElementById('mChai').onclick = () => this.startMission('chai_express');
    document.getElementById('mSafe').onclick = () => {
      if (this.meta.safeHouseOwned) {
        this.api.hidePanel();
        this.toggleInterior();
        return;
      }
      if (this.api.life.cash >= 450) {
        this.api.life.cash -= 450;
        this.meta.safeHouseOwned = true;
        this.meta.respect += 100;
        this.api.saveRun();
        this.saveMeta();
        this.audio.play('crowd', 0.25);
        this.api.notify('Kochi Safe House purchased! +100 Respect');
        this.updateGtaHud();
        this.openMissionsPanel();
      } else this.api.notify('Need ₹450 — complete Kochi Street Rush or Chai Express!');
    };
    document.getElementById('mCancel').onclick = () => {
      this.failMission('Cancelled');
      this.api.hidePanel();
    };
  }

  bindKeys() {
    let downX = 0, downY = 0;
    window.addEventListener('pointerdown', e => {
      downX = e.clientX;
      downY = e.clientY;
    }, { passive: true });
    window.addEventListener('pointerup', e => {
      if (e.target?.id === 'view' && Math.hypot(e.clientX - downX, e.clientY - downY) < 6) {
        if (!this.api.isDriving() && document.getElementById('panel')?.hidden) this.performAttack();
      }
    }, { passive: true });

    window.addEventListener('keydown', e => {
      if (e.repeat) return;
      if (e.code === 'KeyG') {
        this.performAttack();
      } else if (e.code === 'Digit1') {
        this.setWeapon('fists', true);
      } else if (e.code === 'Digit2') {
        this.setWeapon('lathi', true);
      } else if (e.code === 'KeyJ') {
        this.openMissionsPanel();
      } else if (e.code === 'KeyT') {
        this.waveTimer = 1.4;
        const line = MALAYALAM_LINES[Math.floor(Math.random() * MALAYALAM_LINES.length)];
        this.api.notify(line);
      } else if (e.code === 'ControlLeft') {
        this.crouching = !this.crouching;
      } else if (e.code === 'KeyE') {
        if (this.inInterior && this.api.player.position.z > 2.8) {
          this.toggleInterior();
        } else if (!this.inInterior && this.api.player.position.distanceTo(this.safeHouseDoor) < 2.6) {
          this.toggleInterior();
        }
      }
    });
  }

  startLoop() {
    let last = performance.now();
    let hudTick = 0;
    const tick = now => {
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      const idx = this.api.getIdx();
      this.loadDistrictAssets(idx);

      if (this.splashTimer > 0) {
        this.splashTimer = Math.max(0, this.splashTimer - dt);
        if (this.splashTimer === 0) {
          const el = document.getElementById('gtaSplash');
          if (el) el.hidden = true;
        }
      }

      this.attackCooldown = Math.max(0, this.attackCooldown - dt);
      this.attackTimer = Math.max(0, this.attackTimer - dt);
      this.waveTimer = Math.max(0, this.waveTimer - dt);

      // Update stamina gently
      const sprinting = this.api.isSprinting() && this.api.getPace() > 0.12 && !this.api.isDriving();
      this.stamina = Math.max(0, Math.min(100, this.stamina + (sprinting ? -dt * 24 : dt * 16)));

      // Update streamed district visibility
      const camPos = this.api.cam.position;
      for (const [dId, grp] of this.streamer.streamedGroups) {
        if (this.inInterior) { grp.visible = false; continue; }
        grp.visible = dId === idx || (dId === 7 && camPos.distanceTo(new this.T.Vector3(-104, 4, -20)) < 210);
      }

      // Safe House interior updates
      if (this.interiorGroup) this.interiorGroup.visible = this.inInterior;
      if (this.inInterior) {
        const pp = this.api.player.position;
        pp.x = Math.max(-109.1, Math.min(-98.9, pp.x));
        pp.z = Math.max(-4.1, Math.min(4.1, pp.z));
        if (this.ceilingFan) this.ceilingFan.rotation.y += dt * 7.2;
      }
      if (this.doorMarker) {
        this.doorMarker.visible = !this.inInterior && idx === 7;
        this.doorMarker.rotation.y += dt * 1.1;
      }

      // Traffic light cycle
      if (this.trafficLights.length) {
        const cycle = (now * 0.00025) % 3;
        const col = cycle < 1.3 ? 0x22ff44 : cycle < 1.7 ? 0xffbb22 : 0xff2820;
        for (const b of this.trafficLights) {
          b.material.color.setHex(col);
          b.material.emissive.setHex(col);
        }
      }

      // Animate professional sculpted GLB Hero (AnimationMixer crossfade blending!)
      if (this.glbHeroCtrl) {
        const ctrl = this.glbHeroCtrl;
        const spd = this.api.getPace();
        const spr = this.api.isSprinting();
        if (this.waveTimer > 0) ctrl.playState('talk', 0.18);
        else if (this.crouching) ctrl.playState('crouch', 0.2);
        else if (spd > 0.15 && spr) ctrl.playState('run', 0.18);
        else if (spd > 0.08) ctrl.playState('walk', 0.2);
        else ctrl.playState('idle', 0.25);
        // Morph-target natural blinking
        ctrl.blinkTimer -= dt;
        if (ctrl.blinkTimer <= 0) { ctrl.blinkTimer = 2.4 + Math.random() * 4.0; ctrl.blinkAmt = 1; }
        ctrl.blinkAmt = Math.max(0, ctrl.blinkAmt - dt * 8);
        const bv = Math.sin(ctrl.blinkAmt * Math.PI);
        for (const m of ctrl.char.morphMeshes) {
          const d = m.morphTargetDictionary;
          if (d.eyesClosed !== undefined) m.morphTargetInfluences[d.eyesClosed] = bv;
          if (d.eyeBlinkLeft !== undefined) m.morphTargetInfluences[d.eyeBlinkLeft] = bv;
          if (d.eyeBlinkRight !== undefined) m.morphTargetInfluences[d.eyeBlinkRight] = bv;
        }
        ctrl.mixer.update(dt);
      } else if (this.customHero) {
        const spd = this.api.getPace();
        const phase = now * (this.api.isSprinting() ? 0.014 : 0.009);
        const swing = spd > 0.05 ? Math.sin(phase) * Math.min(0.6, spd * 0.85) : 0;
        const ch = this.customHero;
        ch.legs[0].rotation.x = swing;
        ch.legs[1].rotation.x = -swing;
        ch.arms[0].rotation.x = -swing * 0.8;
        ch.arms[1].rotation.x = this.attackTimer > 0 ? -1.45 * Math.sin((this.attackTimer / 0.36) * Math.PI) : swing * 0.8;
        ch.torso.position.y = spd > 0.05 ? Math.abs(Math.sin(phase)) * 0.028 : Math.sin(now * 0.002) * 0.008;
      } else if (this.attackTimer > 0 && this.api.arms?.[1]) {
        // Right-arm melee swing on default procedural Arjun hero
        this.api.arms[1].rotation.x = -1.55 * Math.sin((this.attackTimer / 0.36) * Math.PI);
      }

      for (const a of this.animals) {
        a.wrap.rotation.y = Math.sin(now * 0.0004 + a.phase) * 0.45;
      }
      for (const m of this.mixers) m.update(dt);
      if (this.k100Mgr && !this.inInterior) {
        this.k100Mgr.update(dt, this.api.cam, this.api.player?.position);
      }

      this.updateMissionHUD(dt);
      hudTick += dt;
      if (hudTick > 0.15) {
        hudTick = 0;
        this.updateGtaHud();
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}

waitForAPI().then(() => {
  const ow = new KeralaOpenWorld();
  ow.init();
});
