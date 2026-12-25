// kerala_npc_library/runtime/kerala-npc-library.js
// Runtime loader, LRU asset cache, shared 8-state mocap blending, occupation AI,
// 3-tier distance LOD, and frustum culling for PROJECT: KERALA 100.

import { GLTFLoader } from '../../vendor/three/loaders/GLTFLoader.js';
import { DRACOLoader } from '../../vendor/three/loaders/DRACOLoader.js';
import * as SkeletonUtils from '../../vendor/three/utils/SkeletonUtils.js';

export const K100_ASSET_VERSION = 'solid3';

const ANIM_STATE_FILES = {
  m: {
    idle: 'animations/M_Standing_Idle_001.glb',
    walk: 'animations/M_Walk_001.glb',
    run: 'animations/M_Run_001.glb',
    turn: 'animations/M_Walk_Strafe_Left_002.glb',
    talk: 'animations/M_Talking_Variations_001.glb',
    sit: 'animations/M_Sitting_Idle_001.glb',
    gesture: 'animations/M_Standing_Expressions_001.glb',
    look_around: 'animations/M_Standing_Idle_Variations_001.glb',
  },
  f: {
    idle: 'animations/F_Standing_Idle_001.glb',
    walk: 'animations/F_Walk_002.glb',
    run: 'animations/F_Run_001.glb',
    turn: 'animations/F_Walk_Strafe_Left_001.glb',
    talk: 'animations/F_Talking_Variations_001.glb',
    sit: 'animations/F_Sitting_Idle_001.glb',
    gesture: 'animations/F_Talking_Variations_003.glb',
    look_around: 'animations/F_Standing_Idle_Variations_001.glb',
  },
};

export const KERALA_CATEGORIES = [
  { id: 'all', label: 'All (100)' },
  { id: 'elders', label: 'Elders (10)' },
  { id: 'youth', label: 'Youth (15)' },
  { id: 'students', label: 'Students (10)' },
  { id: 'shopkeepers', label: 'Shopkeepers (8)' },
  { id: 'drivers', label: 'Drivers (8)' },
  { id: 'fishermen', label: 'Fishermen (8)' },
  { id: 'farmers', label: 'Farmers (8)' },
  { id: 'professionals', label: 'Professionals (8)' },
  { id: 'teachers_healthcare', label: 'Teachers & Health (6)' },
  { id: 'police', label: 'Police & Security (4)' },
  { id: 'workers', label: 'Workers (5)' },
  { id: 'children', label: 'Children & Teens (5)' },
  { id: 'community_figures', label: 'Community (5)' },
];

export const NPC_STATES = ['idle', 'walk', 'run', 'turn', 'talk', 'sit', 'gesture', 'look_around'];

function sanitizeClip(clip) {
  const c = clip.clone();
  c.tracks = c.tracks
    .filter(t => !t.name.startsWith('Armature.'))
    .map(t => {
      if (t.name === 'Hips.position') {
        const vals = t.values.slice();
        for (let i = 0; i < vals.length; i += 3) {
          vals[i] = 0;
          vals[i + 2] = 0;
        }
        const next = t.clone();
        next.values = vals;
        return next;
      }
      return t;
    });
  return c;
}

export function disposeObject3D(root) {
  root.traverse(o => {
    if (o.isMesh || o.isSkinnedMesh) {
      o.geometry?.dispose?.();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) {
        if (!m) continue;
        for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap']) {
          m[k]?.dispose?.();
        }
        m.dispose?.();
      }
    }
  });
}

export class Kerala100AssetCache {
  constructor(THREE, basePath = './kerala_npc_library/', maxCached = 24) {
    this.THREE = THREE;
    this.basePath = basePath.endsWith('/') ? basePath : basePath + '/';
    this.maxCached = maxCached;
    this.gltfLoader = new GLTFLoader();
    const draco = new DRACOLoader();
    draco.setDecoderPath(this.basePath + '../vendor/three/draco/');
    this.gltfLoader.setDRACOLoader(draco);
    this.manifestPromise = null;
    this.modelCache = new Map(); // url -> Promise<gltf>
    this.lru = [];
    this.animCache = new Map();  // 'm'|'f' -> Promise<Record<state, Clip>>
  }

  async loadManifest() {
    if (!this.manifestPromise) {
      this.manifestPromise = fetch(this.basePath + `manifests/kerala_100_manifest.json?v=${K100_ASSET_VERSION}`).then(r => {
        if (!r.ok) throw new Error('Kerala 100 manifest failed: ' + r.status);
        return r.json();
      });
    }
    return this.manifestPromise;
  }

  loadGLB(relPath) {
    const sep = relPath.includes('?') ? '&' : '?';
    const url = this.basePath + relPath + `${sep}v=${K100_ASSET_VERSION}`;
    if (this.modelCache.has(url)) {
      const idx = this.lru.indexOf(url);
      if (idx >= 0) { this.lru.splice(idx, 1); this.lru.push(url); }
      return this.modelCache.get(url);
    }
    const p = new Promise((resolve, reject) => {
      this.gltfLoader.load(url, resolve, undefined, reject);
    });
    this.modelCache.set(url, p);
    this.lru.push(url);
    while (this.lru.length > this.maxCached) {
      const evictUrl = this.lru.shift();
      const prom = this.modelCache.get(evictUrl);
      this.modelCache.delete(evictUrl);
      prom?.then(gltf => disposeObject3D(gltf.scene)).catch(() => {});
    }
    return p;
  }

  loadAnimSet(gender = 'm') {
    const key = gender === 'f' ? 'f' : 'm';
    if (this.animCache.has(key)) return this.animCache.get(key);
    const p = (async () => {
      const map = ANIM_STATE_FILES[key];
      const clips = {};
      await Promise.all(
        Object.entries(map).map(async ([state, rel]) => {
          try {
            const url = this.basePath + rel + `?v=${K100_ASSET_VERSION}`;
            const gltf = await new Promise((res, rej) => this.gltfLoader.load(url, res, undefined, rej));
            if (gltf.animations?.[0]) {
              clips[state] = sanitizeClip(gltf.animations[0]);
              clips[state].name = state;
            }
          } catch (e) {
            console.warn(`Kerala100 anim load failed (${rel}):`, e);
          }
        })
      );
      return clips;
    })();
    this.animCache.set(key, p);
    return p;
  }

  async loadCharacter(metaOrId) {
    const manifest = await this.loadManifest();
    const meta = typeof metaOrId === 'string'
      ? manifest.characters.find(c => c.id === metaOrId)
      : metaOrId;
    if (!meta) throw new Error('Unknown Kerala 100 character: ' + metaOrId);
    const [gltf, clips] = await Promise.all([
      this.loadGLB(meta.model_file),
      this.loadAnimSet(meta.gender),
    ]);
    const wrapper = new this.THREE.Group();
    wrapper.name = `k100_${meta.id}`;
    const clone = SkeletonUtils.clone(gltf.scene);

    // Ensure feet sit accurately on y=0 and skinned meshes skip incorrect frustum cull boxes
    clone.traverse(o => {
      if (o.isMesh || o.isSkinnedMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
        if (o.isSkinnedMesh) o.frustumCulled = false;
      }
    });
    clone.updateMatrixWorld(true);
    const box = new this.THREE.Box3().setFromObject(clone);
    const center = new this.THREE.Vector3();
    box.getCenter(center);
    clone.position.x -= center.x;
    clone.position.z -= center.z;
    clone.position.y -= box.min.y;

    const morphMeshes = [];
    let headBone = null;
    clone.traverse(o => {
      if (o.morphTargetDictionary && o.morphTargetInfluences) morphMeshes.push(o);
      if (!headBone && o.isBone && o.name === 'Head') headBone = o;
    });

    wrapper.add(clone);
    return { id: meta.id, meta, preset: meta, root: wrapper, model: clone, clips, morphMeshes, headBone };
  }
}

export class Kerala100NPCController {
  constructor(THREE, charData, opts = {}) {
    this.THREE = THREE;
    this.char = charData;
    this.meta = charData.meta;
    this.preset = charData.meta;
    this.getGroundY = opts.getGroundY || (() => 0);

    this.pos = charData.root.position;
    this.vel = new THREE.Vector3();
    this.yaw = opts.yaw ?? 0;
    this.grounded = true;

    this.mixer = new THREE.AnimationMixer(charData.model);
    this.actions = {};
    for (const [state, clip] of Object.entries(charData.clips)) {
      this.actions[state] = this.mixer.clipAction(clip);
    }
    this.state = 'idle';
    this.forcedState = null;
    this.activeAction = null;
    this.playState('idle', 0.01);

    this.blinkTimer = 1.6 + Math.random() * 3.8;
    this.blinkAmt = 0;
    this.lookPhase = Math.random() * Math.PI * 2;
    this.speech = '';
    this.speechTimer = 0;
    this.lodAccum = 0;
    this.behaviourTimer = 2.0 + Math.random() * 5.0;
  }

  playState(name, fade = 0.22) {
    const next = this.actions[name] || this.actions.idle;
    if (!next || next === this.activeAction) return;
    if (this.activeAction) this.activeAction.fadeOut(fade);
    next.reset().setEffectiveTimeScale(1).setEffectiveWeight(1).fadeIn(fade).play();
    this.activeAction = next;
    this.state = name;
  }

  setState(name) {
    this.forcedState = name;
    this.playState(name, 0.22);
  }

  say(text, dur = 3.2) {
    this.speech = text;
    this.speechTimer = dur;
    if (!this.forcedState) this.playState('talk', 0.2);
  }

  update(dt, input = null) {
    const dtC = Math.min(0.05, Math.max(0.001, dt));
    if (this.speechTimer > 0) this.speechTimer = Math.max(0, this.speechTimer - dtC);

    let mx = 0, mz = 0, sprint = false, run = false;
    if (input) {
      mx = input.moveX || 0;
      mz = input.moveZ || 0;
      sprint = !!input.sprint;
      run = !!input.run;
      if (Math.hypot(mx, mz) > 0.08) this.forcedState = null;
    }

    const mag = Math.min(1, Math.hypot(mx, mz));
    const speed = mag > 0.05 ? (sprint ? 5.6 : run ? 3.5 : 1.48) : 0;
    if (mag > 0.05) {
      const targetYaw = Math.atan2(mx, mz);
      const diff = Math.atan2(Math.sin(targetYaw - this.yaw), Math.cos(targetYaw - this.yaw));
      this.yaw += diff * (1 - Math.exp(-8.5 * dtC));
    }

    const tx = mag > 0.05 ? (mx / mag) * speed : 0;
    const tz = mag > 0.05 ? (mz / mag) * speed : 0;
    this.vel.x += (tx - this.vel.x) * (1 - Math.exp(-11 * dtC));
    this.vel.z += (tz - this.vel.z) * (1 - Math.exp(-11 * dtC));
    this.pos.x += this.vel.x * dtC;
    this.pos.z += this.vel.z * dtC;
    this.pos.y = this.getGroundY(this.pos.x, this.pos.z);
    this.char.root.rotation.y = this.yaw;

    const hSpeed = Math.hypot(this.vel.x, this.vel.z);
    if (!this.forcedState) {
      if (hSpeed > 3.6) this.playState('run', 0.2);
      else if (hSpeed > 0.22) this.playState('walk', 0.22);
      else if (this.speechTimer > 0) this.playState('talk', 0.2);
      else if (!['idle', 'sit', 'gesture', 'look_around', 'turn'].includes(this.state)) {
        this.playState('idle', 0.25);
      }
    }

    // Morph-target natural blinking
    this.blinkTimer -= dtC;
    if (this.blinkTimer <= 0) {
      this.blinkTimer = 2.4 + Math.random() * 4.2;
      this.blinkAmt = 1;
    }
    this.blinkAmt = Math.max(0, this.blinkAmt - dtC * 8);
    const bv = Math.sin(this.blinkAmt * Math.PI);
    for (const m of this.char.morphMeshes) {
      const d = m.morphTargetDictionary;
      if (d.eyesClosed !== undefined) m.morphTargetInfluences[d.eyesClosed] = bv;
      if (d.eyeBlinkLeft !== undefined) m.morphTargetInfluences[d.eyeBlinkLeft] = bv;
      if (d.eyeBlinkRight !== undefined) m.morphTargetInfluences[d.eyeBlinkRight] = bv;
      if (d.mouthSmile !== undefined) m.morphTargetInfluences[d.mouthSmile] = 0.14;
    }

    this.mixer.update(dtC);

    // Subtle procedural head scan during look_around state
    if (this.state === 'look_around' && this.char.headBone) {
      this.lookPhase += dtC * 1.4;
      this.char.headBone.rotation.y += Math.sin(this.lookPhase) * 0.28;
    }
  }
}

export async function loadKerala100Playable(THREE, cache, id, opts = {}) {
  const ch = await cache.loadCharacter(id);
  const ctrl = new Kerala100NPCController(THREE, ch, opts);
  return { char: ch, ctrl };
}

// Occupation-based district spawning with 3-tier distance LOD + frustum culling
export class Kerala100WorldManager {
  constructor(THREE, api, basePath = './kerala_npc_library/') {
    this.T = THREE;
    this.api = api;
    this.cache = new Kerala100AssetCache(THREE, basePath, 24);
    this.group = new THREE.Group();
    this.group.name = 'kerala_100_crowd';
    this.npcs = [];
    this.usedIds = new Set();
    this.frustum = new THREE.Frustum();
    this.projScreen = new THREE.Matrix4();
    this.sphere = new THREE.Sphere(new THREE.Vector3(), 1.3);
    this.stats = { active: 0, visible: 0, culled: 0, lod0: 0, lod1: 0, lod2: 0 };
    if (api?.scene) api.scene.add(this.group);
  }

  async spawnDistrictCrowd(spots) {
    const manifest = await this.cache.loadManifest();
    const pool = manifest.characters.slice();
    // Shuffle deterministically-random so spawned NPCs are always diverse and never identical
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }

    const picked = [];
    const seenCats = new Set();
    for (const spot of spots) {
      // Prefer category matching spot.categories AND unique character ID
      let idx = pool.findIndex(c => !this.usedIds.has(c.id) && (!spot.categories || spot.categories.includes(c.category)) && !seenCats.has(c.category));
      if (idx < 0) idx = pool.findIndex(c => !this.usedIds.has(c.id) && (!spot.categories || spot.categories.includes(c.category)));
      if (idx < 0) idx = pool.findIndex(c => !this.usedIds.has(c.id));
      if (idx < 0) break;
      const meta = pool[idx];
      this.usedIds.add(meta.id);
      seenCats.add(meta.category);
      picked.push({ meta, spot });
    }

    for (const { meta, spot } of picked) {
      try {
        const ch = await this.cache.loadCharacter(meta);
        const y = this.api.surface ? this.api.surface(spot.x, spot.z) : (spot.y || 0);
        ch.root.position.set(spot.x, y, spot.z);
        ch.root.traverse(o => {
          if (o.isMesh || o.isSkinnedMesh) {
            o.layers.enable(3);
            o.layers.enable(1);
          }
        });
        const ctrl = new Kerala100NPCController(this.T, ch, {
          yaw: spot.yaw ?? Math.random() * Math.PI * 2,
          getGroundY: (x, z) => (this.api.surface ? this.api.surface(x, z) : (spot.y || 0)),
        });
        // Pick initial occupation-appropriate behaviour
        const state = spot.state || (['shopkeeper', 'elder', 'community_figure'].includes(meta.behaviour_category) ? 'idle' : 'look_around');
        ctrl.setState(state);
        this.group.add(ch.root);
        this.npcs.push({ meta, ch, ctrl, spot, homeX: spot.x, homeZ: spot.z, angle: Math.random() * Math.PI * 2 });
      } catch (e) {
        console.warn('Kerala100 spawn skipped:', meta.id, e);
      }
    }
    this.stats.active = this.npcs.length;
    return this.npcs.length;
  }

  update(dt, cam, playerPos) {
    if (!this.npcs.length || !cam) return;
    cam.updateMatrixWorld();
    this.projScreen.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.projScreen);

    let visible = 0, culled = 0, lod0 = 0, lod1 = 0, lod2 = 0;
    for (const n of this.npcs) {
      const p = n.ch.root.position;
      const dist = playerPos ? p.distanceTo(playerPos) : p.distanceTo(cam.position);
      if (dist > 110) {
        n.ch.root.visible = false;
        culled++; lod2++;
        continue;
      }
      this.sphere.center.set(p.x, p.y + 0.9, p.z);
      const inView = this.frustum.intersectsSphere(this.sphere);
      if (!inView) {
        n.ch.root.visible = false;
        culled++;
        continue;
      }
      n.ch.root.visible = true;
      visible++;

      // Distance LOD tiers
      if (dist > 75) {
        lod2++;
        continue; // paused animation pose
      }
      const shadows = dist < 32;
      if (n.lastShadows !== shadows) {
        n.lastShadows = shadows;
        n.ch.root.traverse(o => { if (o.isMesh || o.isSkinnedMesh) o.castShadow = shadows; });
      }
      if (dist < 32) {
        lod0++;
        n.ctrl.update(dt);
      } else {
        lod1++;
        n.ctrl.lodAccum += dt;
        if (n.ctrl.lodAccum >= 1 / 15) {
          n.ctrl.update(n.ctrl.lodAccum);
          n.ctrl.lodAccum = 0;
        }
      }

      // Gentle occupation-based idle/gesture/look_around cycle
      n.ctrl.behaviourTimer -= dt;
      if (n.ctrl.behaviourTimer <= 0) {
        n.ctrl.behaviourTimer = 4.5 + Math.random() * 5.5;
        const bc = n.meta.behaviour_category;
        const pick = bc === 'shopkeeper' ? ['idle', 'talk', 'gesture', 'look_around']
          : bc === 'police' ? ['idle', 'look_around', 'gesture']
          : bc === 'elder' ? ['idle', 'look_around', 'sit']
          : ['idle', 'look_around', 'talk', 'gesture'];
        n.ctrl.setState(pick[Math.floor(Math.random() * pick.length)]);
      }
    }
    this.stats = { active: this.npcs.length, visible, culled, lod0, lod1, lod2 };
  }

  nearest(pos, maxDist = 3.2) {
    let best = null, bd = maxDist;
    for (const n of this.npcs) {
      if (!n.ch.root.visible) continue;
      const d = n.ch.root.position.distanceTo(pos);
      if (d < bd) { bd = d; best = n; }
    }
    return best;
  }
}
