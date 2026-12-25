// vehicle_library/runtime/kerala-vehicle-loader.js (veh3)
// Memory-aware multi-LOD LRU cache (maxLod0=4, maxTraffic=14), HDRI clearcoat material enhancement,
// real extracted rotating/steering wheel rigs, headlight SpotLight/siren glow, wet-paint shader modulation,
// wireframe toggle, and live triangle/vertex/texture/VRAM telemetry.

import { GLTFLoader } from '../../vendor/three/loaders/GLTFLoader.js';
import { DRACOLoader } from '../../vendor/three/loaders/DRACOLoader.js';

export const VEHICLE_ASSET_VERSION = 'veh3';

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

export function inspectVehicleStats(root) {
  let tris = 0, verts = 0, meshes = 0, maxTex = 0, vramBytes = 0;
  const seenTex = new Set();
  root.traverse(o => {
    if (!o.isMesh) return;
    meshes++;
    const g = o.geometry;
    if (g?.attributes?.position) verts += g.attributes.position.count;
    if (g?.index) tris += Math.floor(g.index.count / 3);
    else if (g?.attributes?.position) tris += Math.floor(g.attributes.position.count / 3);
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of mats) {
      if (!m) continue;
      for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) {
        const tex = m[k];
        if (tex && tex.image && !seenTex.has(tex.uuid)) {
          seenTex.add(tex.uuid);
          const w = tex.image.width || 0, h = tex.image.height || 0;
          maxTex = Math.max(maxTex, w, h);
          vramBytes += w * h * 4 * 1.33; // RGBA + mipmaps
        }
      }
    }
  });
  return {
    tris, verts, meshes,
    texCount: seenTex.size,
    maxTexRes: maxTex ? `${maxTex}×${maxTex}` : 'none',
    vramMb: (vramBytes / (1024 * 1024)).toFixed(1),
  };
}

export class KeralaVehicleAssetCache {
  constructor(THREE, basePath = './vehicle_library/', maxLod0 = 4, maxTraffic = 14) {
    this.T = THREE;
    this.basePath = basePath.endsWith('/') ? basePath : basePath + '/';
    this.maxLod0 = maxLod0;
    this.maxTraffic = maxTraffic;
    this.gltfLoader = new GLTFLoader();
    const draco = new DRACOLoader();
    draco.setDecoderPath(this.basePath + '../vendor/three/draco/');
    this.gltfLoader.setDRACOLoader(draco);
    this.manifestPromise = null;
    this.cacheLod0 = new Map();
    this.lruLod0 = [];
    this.cacheTraffic = new Map();
    this.lruTraffic = [];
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

  loadRawGLB(relPath, lod = 'lod0') {
    const isHero = lod === 'lod0';
    const map = isHero ? this.cacheLod0 : this.cacheTraffic;
    const lru = isHero ? this.lruLod0 : this.lruTraffic;
    const cap = isHero ? this.maxLod0 : this.maxTraffic;
    const url = this.basePath + relPath + `?v=${VEHICLE_ASSET_VERSION}`;
    if (map.has(url)) {
      const i = lru.indexOf(url);
      if (i >= 0) { lru.splice(i, 1); lru.push(url); }
      return map.get(url);
    }
    const p = new Promise((res, rej) => this.gltfLoader.load(url, res, undefined, rej));
    map.set(url, p);
    lru.push(url);
    while (lru.length > cap) {
      const ev = lru.shift();
      const pr = map.get(ev);
      map.delete(ev);
      pr?.then(g => disposeVehicleObject(g.scene)).catch(() => {});
    }
    return p;
  }

  async instantiate(idOrMeta, opts = {}) {
    const t0 = performance.now();
    const lod = opts.lod || 'lod0';
    const meta = typeof idOrMeta === 'string' ? await this.getMeta(idOrMeta) : idOrMeta;
    if (!meta) throw new Error('Unknown vehicle: ' + idOrMeta);
    const lodInfo = meta.lods?.[lod] || meta.lods?.lod0 || { path: meta.model_path, size_kb: meta.stats?.size_kb || 0 };
    const gltf = await this.loadRawGLB(lodInfo.path, lod);
    const loadMs = Math.round(performance.now() - t0);
    const T = this.T;

    const root = new T.Group();
    root.name = `veh_${meta.id}_${lod}`;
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
    const bodyMats = [];
    const glassMats = [];
    const tyreMats = [];
    let camHood = null, camDriver = null, seatDriver = null;
    const wheelNodesByName = new Map();

    chassis.traverse(o => {
      if (o.isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
        const mn = o.material?.name || '';
        const n = o.name + ' ' + (o.parent?.name || '');
        if (mn.includes('BodyPaint')) {
          o.material = o.material.clone();
          o.material.envMapIntensity = 1.25;
          bodyMats.push({ mat: o.material, baseRough: o.material.roughness ?? 0.42, baseCC: o.material.clearcoatRoughness ?? 0.09 });
        } else if (mn.includes('Glass')) {
          o.material = o.material.clone();
          o.material.envMapIntensity = 0.82;
          o.material.opacity = 0.62;
          glassMats.push(o.material);
        } else if (mn.includes('TyreRubber') || mn.includes('FallbackTyre')) {
          o.material.envMapIntensity = 0.30;
          tyreMats.push(o.material);
        } else if (mn.includes('BrakeDisc') || mn.includes('FallbackRim')) {
          o.material.envMapIntensity = 1.65;
        }
        if (n.includes('Light_Head') && o.material) { o.material = o.material.clone(); headlights.push(o); }
        else if (n.includes('Light_Tail') && o.material) { o.material = o.material.clone(); taillights.push(o); }
        else if (n.includes('Light_Ind_L') && o.material) { o.material = o.material.clone(); indicatorsL.push(o); }
        else if (n.includes('Light_Ind_R') && o.material) { o.material = o.material.clone(); indicatorsR.push(o); }
        else if (n.includes('Light_Beacon') && o.material) { o.material = o.material.clone(); beacons.push(o); }
      }
      if (o.name?.startsWith('Wheel_')) wheelNodesByName.set(o.name, o);
      if (o.name === 'Cam_Hood') camHood = o;
      if (o.name === 'Cam_Driver') camDriver = o;
      if (o.name === 'Seat_Driver') seatDriver = o;
    });

    // Optional real dynamic SpotLight/PointLight glow for emergency sirens & hero headlights (LOD0 only!)
    const beaconLights = [];
    if (lod === 'lod0' && meta.has_siren) {
      const rL = new T.PointLight(0xff2020, 0, 8); rL.position.set(-0.22, meta.dimensions.height + 0.3, 0);
      const bL = new T.PointLight(0x2068ff, 0, 8); bL.position.set( 0.22, meta.dimensions.height + 0.3, 0);
      visual.add(rL, bL);
      beaconLights.push(rL, bL);
    }

    // Wrap each real extracted Wheel_* node in steerPivot (Y yaw) -> spinPivot (X roll)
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
        h.material.emissive.setRGB(headlightsOn ? 1.0 : 0.10, headlightsOn ? 0.94 : 0.10, headlightsOn ? 0.72 : 0.08);
        h.material.emissiveIntensity = headlightsOn ? 2.6 : 0.1;
      }
      for (const t of taillights) {
        if (!t.material?.emissive) continue;
        t.material.emissive.setRGB(reverse ? 0.92 : 0.88, reverse ? 0.92 : 0.04, reverse ? 0.90 : 0.04);
        t.material.emissiveIntensity = braking ? 3.8 : (headlightsOn ? 1.25 : 0.25);
      }
      for (const il of indicatorsL) {
        if (!il.material?.emissive) continue;
        const on = indL && blink;
        il.material.emissive.setRGB(on ? 1.0 : 0, on ? 0.55 : 0, 0);
        il.material.emissiveIntensity = on ? 3.0 : 0;
      }
      for (const ir of indicatorsR) {
        if (!ir.material?.emissive) continue;
        const on = indR && blink;
        ir.material.emissive.setRGB(on ? 1.0 : 0, on ? 0.55 : 0, 0);
        ir.material.emissiveIntensity = on ? 3.0 : 0;
      }
      for (const b of beacons) {
        if (!b.material?.emissive) continue;
        const isRed = (b.name + (b.parent?.name || '')).includes('_R');
        b.material.emissiveIntensity = siren && ((Math.sin(time * 16.0) > 0) === isRed) ? 4.2 : 0.25;
      }
      if (beaconLights.length === 2) {
        const flip = Math.sin(time * 16.0) > 0;
        beaconLights[0].intensity = siren && flip ? 5.5 : 0;
        beaconLights[1].intensity = siren && !flip ? 5.5 : 0;
      }
    };

    const applyWetPaint = (wetness = 0) => {
      const w = Math.max(0, Math.min(1, wetness));
      for (const bm of bodyMats) {
        bm.mat.roughness = Math.max(0.08, bm.baseRough * (1 - w * 0.45));
        if ('clearcoatRoughness' in bm.mat) bm.mat.clearcoatRoughness = Math.max(0.02, bm.baseCC * (1 - w * 0.72));
        bm.mat.envMapIntensity = 1.25 + w * 0.50;
      }
      for (const tm of tyreMats) tm.roughness = Math.max(0.35, 0.90 - w * 0.42);
    };

    const setWireframe = (on) => {
      chassis.traverse(o => {
        if (!o.isMesh) return;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        for (const m of mats) if (m) m.wireframe = !!on;
      });
    };

    const stats = { ...inspectVehicleStats(chassis), fileKb: lodInfo.size_kb || 0, lod, loadMs };
    return {
      id: meta.id, meta, lod, root, visual, chassis, wheels,
      headlights, taillights, indicatorsL, indicatorsR, beacons,
      camHood, camDriver, seatDriver, setLights, applyWetPaint, setWireframe, stats,
    };
  }
}
