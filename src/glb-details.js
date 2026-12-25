// Instanced GLB Detail Asset Catalog & Loader for Statewide Kerala 3D Reconstruction.
// Exports pure GLB_ASSET_CATALOG metadata (safe in Node validation scripts) and
// placeGlbDetails(parent, items) for browser WebGL instancing.

export const GLB_ASSET_CATALOG = {
  // Boats & backwater watercraft
  boat:           { path: 'assets/vehicles/boats/Boat.glb',             mode: 'length', size: 4.8,  clampMat: true },
  sailboat:       { path: 'assets/vehicles/boats/BoatWSail.glb',        mode: 'length', size: 6.2,  clampMat: true },
  lifeboat:       { path: 'assets/vehicles/boats/Lifeboat.glb',         mode: 'length', size: 3.8,  clampMat: true },

  // Roadside infrastructure & signs
  traffic_light:  { path: 'assets/environment/roads/TrafficLight.glb',       mode: 'height', size: 5.6,  clampMat: false },
  lamp_single:    { path: 'assets/environment/roads/Streetlight_Single.glb', mode: 'height', size: 6.4,  clampMat: false },
  lamp_double:    { path: 'assets/environment/roads/Streetlight_Double.glb', mode: 'height', size: 6.6,  clampMat: false },
  sign_stop:      { path: 'assets/environment/props/Sign_Stop.glb',          mode: 'height', size: 2.4,  clampMat: false },
  sign_noparking: { path: 'assets/environment/props/Sign_NoParking.glb',     mode: 'height', size: 2.4,  clampMat: false },
  sign_warning:   { path: 'assets/environment/props/Sign_Triangle.glb',      mode: 'height', size: 2.3,  clampMat: false },
  sign_dir:       { path: 'assets/environment/props/Sign_1.glb',             mode: 'height', size: 2.5,  clampMat: false },

  // Terrain boulders & moss rocks (Western Ghats & foothills)
  moss_rock_1:    { path: 'assets/environment/terrain/Rock_Moss_1.glb', mode: 'width', size: 2.2, clampMat: true },
  moss_rock_2:    { path: 'assets/environment/terrain/Rock_Moss_3.glb', mode: 'width', size: 2.8, clampMat: true },
  moss_rock_3:    { path: 'assets/environment/terrain/Rock_Moss_5.glb', mode: 'width', size: 3.4, clampMat: true },
  rock_1:         { path: 'assets/environment/terrain/Rock_1.glb',      mode: 'width', size: 2.0, clampMat: true },
  rock_2:         { path: 'assets/environment/terrain/Rock_3.glb',      mode: 'width', size: 2.6, clampMat: true },

  // Crops & shrubs
  crop_paddy:     { path: 'assets/environment/vegetation/Wheat_1.glb',          mode: 'height', size: 1.15, clampMat: true },
  crop_spice:     { path: 'assets/environment/vegetation/BushBerries_Crop.glb', mode: 'height', size: 1.35, clampMat: true },
  bush_1:         { path: 'assets/environment/vegetation/Bush1.glb',            mode: 'height', size: 1.5,  clampMat: true },
  bush_3:         { path: 'assets/environment/vegetation/Bush3.glb',            mode: 'height', size: 1.8,  clampMat: true },

  // Rural & forest fauna
  cow:            { path: 'assets/environment/props/Cow.glb',  mode: 'height', size: 1.38, clampMat: true },
  bull:           { path: 'assets/environment/props/Bull.glb', mode: 'height', size: 1.44, clampMat: true },
  deer:           { path: 'assets/environment/props/Deer.glb', mode: 'height', size: 1.25, clampMat: true },
};

const assetCache = new Map();
let loaderPromise = null;

function getThreeAndLoader() {
  if (!loaderPromise) {
    loaderPromise = Promise.all([
      import('../vendor/three/three.module.min.js'),
      import('../vendor/three/loaders/GLTFLoader.js'),
    ]).then(([T, { GLTFLoader }]) => ({ T, loader: new GLTFLoader() }));
  }
  return loaderPromise;
}

function normalizeMaterial(mat, clampMat) {
  if (!mat) return mat;
  const m = mat.clone();
  if (clampMat) {
    if (typeof m.roughness === 'number') m.roughness = Math.max(m.roughness, 0.55);
    if (typeof m.metalness === 'number') m.metalness = Math.min(m.metalness, 0.3);
  }
  // Avoid washed-out specular response on un-textured GLBs
  if ('envMapIntensity' in m) m.envMapIntensity = Math.min(m.envMapIntensity ?? 1, clampMat ? 0.45 : 0.75);
  return m;
}

function loadNormalizedAsset(key) {
  const spec = GLB_ASSET_CATALOG[key];
  if (!spec) return Promise.reject(new Error(`Unknown GLB detail asset: ${key}`));
  if (assetCache.has(key)) return assetCache.get(key);

  const p = getThreeAndLoader().then(({ T, loader }) =>
    loader.loadAsync(spec.path).then(({ scene }) => {
      scene.updateMatrixWorld(true);
      const meshes = [];
      scene.traverse(o => {
        if (o.isMesh && o.geometry?.attributes?.position?.count > 0) meshes.push(o);
      });
      if (!meshes.length) throw new Error(`GLB has no renderable meshes: ${spec.path}`);

      const combinedBox = new T.Box3();
      const bakedParts = [];
      for (const m of meshes) {
        const g = m.geometry.clone();
        g.applyMatrix4(m.matrixWorld);
        g.computeBoundingBox();
        if (g.boundingBox) combinedBox.union(g.boundingBox);
        const mat = Array.isArray(m.material)
          ? normalizeMaterial(m.material[0], spec.clampMat)
          : normalizeMaterial(m.material, spec.clampMat);
        bakedParts.push({ geo: g, mat });
      }

      const center = combinedBox.getCenter(new T.Vector3());
      const size = combinedBox.getSize(new T.Vector3());
      const denom = spec.mode === 'height'
        ? Math.max(size.y, 1e-4)
        : spec.mode === 'length'
          ? Math.max(size.x, size.z, 1e-4)
          : Math.max(size.x, size.z, 1e-4);
      const s = spec.size / denom;

      // Normalize so base sits at y = 0 and centered on x/z
      for (const part of bakedParts) {
        part.geo.translate(-center.x, -combinedBox.min.y, -center.z);
        part.geo.scale(s, s, s);
        if (!part.geo.attributes.normal) part.geo.computeVertexNormals();
      }
      return bakedParts;
    })
  );

  assetCache.set(key, p);
  return p;
}

/**
 * Instantiate GLB detail props into a chunk group using shared normalized geometries/materials.
 * Each created InstancedMesh sets userData.sharedAsset = true so chunk disposal must NOT dispose
 * its shared geometry or material.
 *
 * @param {THREE.Group} parent
 * @param {Record<string, Array<[number[], number, number?]>>} items
 */
export function placeGlbDetails(parent, items) {
  if (!parent || !items) return;
  const keys = Object.keys(items);
  if (!keys.length) return;

  getThreeAndLoader().then(({ T }) => {
    const dummy = new T.Object3D();
    for (const key of keys) {
      const entries = items[key];
      if (!entries || !entries.length || !GLB_ASSET_CATALOG[key]) continue;
      loadNormalizedAsset(key).then(parts => {
        if (!parent.parent) return;
        for (const { geo, mat } of parts) {
          const im = new T.InstancedMesh(geo, mat, entries.length);
          im.userData.sharedAsset = true;
          im.castShadow = true;
          im.receiveShadow = true;
          for (let i = 0; i < entries.length; i++) {
            const [pos, yaw = 0, scale = 1] = entries[i];
            dummy.position.set(pos[0], pos[1], pos[2]);
            dummy.rotation.set(0, yaw, 0);
            dummy.scale.setScalar(scale);
            dummy.updateMatrix();
            im.setMatrixAt(i, dummy.matrix);
          }
          im.instanceMatrix.needsUpdate = true;
          im.computeBoundingSphere();
          parent.add(im);
        }
      }).catch(e => console.warn('[glb-details]', key, e?.message || e));
    }
  }).catch(() => {});
}
