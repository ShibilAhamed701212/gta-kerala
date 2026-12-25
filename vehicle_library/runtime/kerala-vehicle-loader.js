// vehicle_library/runtime/kerala-vehicle-loader.js
// LRU asset cache, GLB loader, wheel steer/spin pivot rigging, light & siren updater.

import { GLTFLoader } from '../../vendor/three/loaders/GLTFLoader.js';
import { DRACOLoader } from '../../vendor/three/loaders/DRACOLoader.js';

export const VEHICLE_ASSET_VERSION = 'veh2';

export const VEHICLE_CATEGORIES = [
  { id: 'all', label: 'All Vehicles (56)' },
  { id: 'autos', label: 'Auto Rickshaws (6)' },
  { id: 'retro_cars', label: 'Retro Cars (9)' },
  { id: 'modern_cars', label: 'Modern Cars (10)' },
  { id: 'buses', label: 'Buses (7)' },
  { id: 'motorcycles', label: 'Motorcycles (8)' },
  { id: 'trucks', label: 'Trucks & Vans (8)' },
  { id: 'emergency', label: 'Emergency (4)' },
  { id: 'government', label: 'Government & Works (4)' },
];

export function disposeVehicleObject(root) {
  root.traverse(o => {
    if (o.isMesh) {
      o.geometry?.dispose?.();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) {
        if (!m) continue;
        for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) {
          m[k]?.dispose?.();
        }
        m.dispose?.();
      }
    }
  });
}

export class KeralaVehicleAssetCache {
  constructor(THREE, basePath = './vehicle_library/', maxCached = 16) {
    this.T = THREE;
    this.basePath = basePath.endsWith('/') ? basePath : basePath + '/';
    this.maxCached = maxCached;
    this.gltfLoader = new GLTFLoader();
    const draco = new DRACOLoader();
    draco.setDecoderPath(this.basePath + '../vendor/three/draco/');
    this.gltfLoader.setDRACOLoader(draco);
    this.manifestPromise = null;
    this.cache = new Map();
    this.lru = [];
  }

  async loadManifest() {
    if (!this.manifestPromise) {
      this.manifestPromise = fetch(this.basePath + `vehicle_manifest.json?v=${VEHICLE_ASSET_VERSION}`).then(r => {
        if (!r.ok) throw new Error('Vehicle manifest failed: ' + r.status);
        return r.json();
      });
    }
    return this.manifestPromise;
  }

  async getMeta(id) {
    const m = await this.loadManifest();
    return m.vehicles.find(v => v.id === id) || null;
  }

  loadRawGLB(relPath) {
    const url = this.basePath + relPath + `?v=${VEHICLE_ASSET_VERSION}`;
    if (this.cache.has(url)) {
      const i = this.lru.indexOf(url);
      if (i >= 0) { this.lru.splice(i, 1); this.lru.push(url); }
      return this.cache.get(url);
    }
    const p = new Promise((res, rej) => this.gltfLoader.load(url, res, undefined, rej));
    this.cache.set(url, p);
    this.lru.push(url);
    while (this.lru.length > this.maxCached) {
      const ev = this.lru.shift();
      const pr = this.cache.get(ev);
      this.cache.delete(ev);
      pr?.then(g => disposeVehicleObject(g.scene)).catch(() => {});
    }
    return p;
  }

  async instantiate(idOrMeta) {
    const meta = typeof idOrMeta === 'string' ? await this.getMeta(idOrMeta) : idOrMeta;
    if (!meta) throw new Error('Unknown vehicle: ' + idOrMeta);
    const gltf = await this.loadRawGLB(meta.model_path);
    const T = this.T;

    const root = new T.Group();
    root.name = `veh_${meta.id}`;
    const visual = new T.Group();
    visual.name = 'visual';
    const chassis = gltf.scene.clone(true);
    visual.add(chassis);
    root.add(visual);

    const wheels = [];
    const headlights = [];
    const taillights = [];
    const indicatorsL = [];
    const indicatorsR = [];
    const beacons = [];
    let camHood = null;
    let camDriver = null;
    let seatDriver = null;

    // Clone materials per-instance for lights so brake/indicator toggles stay local
    const wheelNodesByName = new Map();
    chassis.traverse(o => {
      if (o.isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
        const n = o.name || '';
        const pn = o.parent?.name || '';
        const check = n + ' ' + pn;
        if (check.includes('Light_Head')) {
          o.material = o.material.clone();
          headlights.push(o);
        } else if (check.includes('Light_Tail')) {
          o.material = o.material.clone();
          taillights.push(o);
        } else if (check.includes('Light_Ind_L')) {
          o.material = o.material.clone();
          indicatorsL.push(o);
        } else if (check.includes('Light_Ind_R')) {
          o.material = o.material.clone();
          indicatorsR.push(o);
        } else if (check.includes('Light_Beacon')) {
          o.material = o.material.clone();
          beacons.push(o);
        }
      }
      if (o.name?.startsWith('Wheel_')) wheelNodesByName.set(o.name, o);
      if (o.name === 'Cam_Hood') camHood = o;
      if (o.name === 'Cam_Driver') camDriver = o;
      if (o.name === 'Seat_Driver') seatDriver = o;
    });

    // Wrap each wheel node in steerPivot (yaw) -> spinPivot (pitch roll) to prevent gimbal lock!
    for (const wMeta of meta.wheels) {
      const node = wheelNodesByName.get(wMeta.name);
      if (!node || !node.parent) continue;
      const steerPivot = new T.Group();
      steerPivot.name = `steer_${wMeta.name}`;
      steerPivot.position.copy(node.position);
      const spinPivot = new T.Group();
      spinPivot.name = `spin_${wMeta.name}`;
      node.position.set(0, 0, 0);
      node.parent.add(steerPivot);
      steerPivot.add(spinPivot);
      spinPivot.add(node);
      wheels.push({
        meta: wMeta,
        steerPivot,
        spinPivot,
        basePos: new T.Vector3(wMeta.pos[0], wMeta.pos[1], wMeta.pos[2]),
      });
    }

    const setLights = ({ headlightsOn = true, braking = false, reverse = false, indL = false, indR = false, siren = false, time = 0 } = {}) => {
      const blink = Math.sin(time * 9.0) > 0;
      for (const h of headlights) {
        if (!h.material?.emissive) continue;
        h.material.emissive.setRGB(headlightsOn ? 1.0 : 0.12, headlightsOn ? 0.94 : 0.12, headlightsOn ? 0.72 : 0.10);
        h.material.emissiveIntensity = headlightsOn ? 2.2 : 0.1;
      }
      for (const t of taillights) {
        if (!t.material?.emissive) continue;
        t.material.emissive.setRGB(reverse ? 0.9 : 0.85, reverse ? 0.9 : 0.04, reverse ? 0.85 : 0.04);
        t.material.emissiveIntensity = braking ? 3.2 : (headlightsOn ? 1.1 : 0.25);
      }
      for (const il of indicatorsL) {
        if (!il.material?.emissive) continue;
        const on = indL && blink;
        il.material.emissive.setRGB(on ? 1.0 : 0, on ? 0.55 : 0, 0);
        il.material.emissiveIntensity = on ? 2.8 : 0;
      }
      for (const ir of indicatorsR) {
        if (!ir.material?.emissive) continue;
        const on = indR && blink;
        ir.material.emissive.setRGB(on ? 1.0 : 0, on ? 0.55 : 0, 0);
        ir.material.emissiveIntensity = on ? 2.8 : 0;
      }
      for (const b of beacons) {
        if (!b.material?.emissive) continue;
        const isRed = (b.name + (b.parent?.name || '')).includes('_R');
        const on = siren && ((Math.sin(time * 16.0) > 0) === isRed);
        b.material.emissiveIntensity = on ? 4.2 : 0.25;
      }
    };

    return { id: meta.id, meta, root, visual, chassis, wheels, headlights, taillights, indicatorsL, indicatorsR, beacons, camHood, camDriver, seatDriver, setLights };
  }
}
