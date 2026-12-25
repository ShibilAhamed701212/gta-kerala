// kerala-characters/glb-character-system.js
// Professional Sculpted Full-Body Humanoid GLB Character & Mocap Animation Pipeline.
// Uses real Ready Player Me humanoid rigs (Wolf3D_* sculpted anatomy, hands, fingers, hair,
// folded PBR clothing w/ baked normal/roughness maps) + official RPM mocap GLB animations.

import { GLTFLoader } from '../vendor/three/loaders/GLTFLoader.js';
import { DRACOLoader } from '../vendor/three/loaders/DRACOLoader.js';
import * as SkeletonUtils from '../vendor/three/utils/SkeletonUtils.js';

export const KERALA_GLB_PRESETS = [
  {
    id: 'sera_hero',
    name: 'Sera · Kochi Street Legend',
    ml: 'സെറ (ഹീറോ)',
    role: 'Flagship GTA Hero (Sculpted GLB)',
    model: 'models/rpm_male_street.glb',
    gender: 'm',
    height: 1.82,
    skinHex: '#b87d56',
    hairHex: '#111012',
    topMode: 'sera_crimson_black',
    bottomHex: '#1c1d21',
    bottomShade: 0.34,
    shoeMode: 'sera_red_black',
    glasses: true,
    chain: false,
    watch: true,
    description: 'Full-body sculpted humanoid GLB styled in Sera’s crimson-and-black streetwear jacket, matte-black trousers, red/black sneakers, dark hair, watch & bone-mounted sunglasses, driven by official motion-capture animations.',
    dialogue: ['കൊച്ചി ഇന്ന് നമ്മുടെയാണ്!', 'വണ്ടി എടുക്ക്, പോകാം!', 'പ്രശ്നം വേണോ, അതോ വഴി മാറണോ?'],
  },
  {
    id: 'sera_alt',
    name: 'Sera · Preview Sculpt GLB',
    ml: 'സെറ (ആൾട്ട്)',
    role: 'Hero Alt Rig (Sculpted GLB)',
    model: 'models/rpm_male_preview.glb',
    gender: 'm',
    height: 1.82,
    skinHex: '#b87d56',
    hairHex: '#111012',
    topMode: 'sera_crimson_black',
    bottomHex: '#1c1d21',
    bottomShade: 0.34,
    shoeMode: 'sera_red_black',
    glasses: true,
    chain: false,
    watch: true,
    description: 'Alternate sculpted full-body male GLB rig styled in Sera’s black-and-crimson streetwear palette with full mocap blending.',
    dialogue: ['നമസ്കാരം കൊച്ചി!', 'റെഡിയാണോ?'],
  },
  {
    id: 'si_rajesh',
    name: 'SI Rajesh · Kerala Police',
    ml: 'എസ്.ഐ. രാജേഷ്',
    role: 'Kerala Police (Sculpted GLB)',
    model: 'models/rpm_male_street.glb',
    gender: 'm',
    height: 1.83,
    skinHex: '#a56e4b',
    hairHex: '#141210',
    topMode: 'solid_tint',
    topHex: '#a89062',
    bottomHex: '#7e6a46',
    bottomShade: 0.92,
    shoeMode: 'boot_black',
    glasses: true,
    chain: false,
    watch: true,
    description: 'Sculpted humanoid GLB styled in authentic Kerala Police khaki uniform, dark khaki trousers, glossy black boots & sunglasses.',
    dialogue: ['ലൈസൻസ് എവിടെ?', 'വേഗത കുറച്ച് ഓടിക്കൂ!', 'ഇവിടെ പ്രശ്നമൊന്നും ഉണ്ടാക്കല്ലേ!'],
  },
  {
    id: 'akhil_student',
    name: 'Akhil · Kochi Student',
    ml: 'അഖിൽ',
    role: 'College Student (Sculpted GLB)',
    model: 'models/rpm_male_preview.glb',
    gender: 'm',
    height: 1.79,
    skinHex: '#be845d',
    hairHex: '#171312',
    topMode: 'solid_tint',
    topHex: '#dfd6c2',
    bottomHex: '#3f4938',
    bottomShade: 0.85,
    shoeMode: 'sneaker_grey',
    glasses: false,
    chain: false,
    watch: true,
    description: 'Sculpted college student in cream streetwear top, olive trousers & grey sneakers with smooth mocap locomotion.',
    dialogue: ['കോളേജിൽ ലേറ്റായി!', 'ചായ കുടിച്ചിട്ട് പോകാം!'],
  },
  {
    id: 'jithu_football',
    name: 'Jithu · Footballer',
    ml: 'ജിത്തു',
    role: 'Local Footballer (Sculpted GLB)',
    model: 'models/rpm_male_street.glb',
    gender: 'm',
    height: 1.80,
    skinHex: '#9d6844',
    hairHex: '#131010',
    topMode: 'solid_tint',
    topHex: '#bd2127',
    bottomHex: '#f0eadb',
    bottomShade: 1.15,
    shoeMode: 'sera_red_black',
    glasses: false,
    chain: false,
    watch: false,
    description: 'Athletic sculpted Kerala local footballer in bright crimson jersey, cream bottoms & red/black sneakers.',
    dialogue: ['വൈകിട്ട് സെവൻസ് കളിക്കാൻ വാ!', 'ഇന്ന് നമ്മൾ ജയിക്കും!'],
  },
  {
    id: 'maya_kerala',
    name: 'Maya · Kochi Resident',
    ml: 'മായ',
    role: 'Local Resident (Sculpted GLB)',
    model: 'models/rpm_female_aurora.glb',
    gender: 'f',
    height: 1.67,
    skinHex: '#c28862',
    hairHex: '#120f0f',
    topMode: 'solid_tint',
    topHex: '#7c1e26',
    bottomHex: '#efe5d0',
    bottomShade: 1.05,
    shoeMode: 'boot_black',
    glasses: false,
    chain: false,
    watch: false,
    description: 'Professionally sculpted female humanoid GLB (Aurora rig) styled with warm South Indian complexion, jet-black hair, deep maroon top, cream-gold bottoms & feminine mocap animations.',
    dialogue: ['സുഖമാണോ?', 'മഴ വരുന്നുണ്ടെന്ന് തോന്നുന്നു!', 'കൊച്ചിയിൽ ഇന്ന് നല്ല തിരക്കാണല്ലോ.'],
  },
];

const ANIM_FILES = {
  m: {
    idle: 'anims/M_Standing_Idle_001.glb',
    walk: 'anims/M_Walk_001.glb',
    jog: 'anims/M_Jog_001.glb',
    run: 'anims/M_Run_001.glb',
    jump: 'anims/M_Run_Jump_001.glb',
    fall: 'anims/M_Falling_Idle_002.glb',
    crouch: 'anims/M_Crouch_Walk_003.glb',
    talk: 'anims/M_Talking_Variations_001.glb',
    express: 'anims/M_Standing_Expressions_001.glb',
  },
  f: {
    idle: 'anims/F_Standing_Idle_001.glb',
    walk: 'anims/F_Walk_002.glb',
    jog: 'anims/F_Walk_002.glb',
    run: 'anims/F_Run_001.glb',
    jump: 'anims/F_Run_Jump_001.glb',
    fall: 'anims/M_Falling_Idle_002.glb',
    crouch: 'anims/M_Crouch_Walk_003.glb',
    talk: 'anims/F_Talking_Variations_001.glb',
    express: 'anims/F_Talking_Variations_001.glb',
  },
};

function sanitizeClip(clip, keepVertical = false) {
  const c = clip.clone();
  c.tracks = c.tracks.filter(t => {
    // Strip root Armature scale/position drift and Hips X/Z translation so controller owns movement cleanly
    if (t.name.startsWith('Armature.')) return false;
    return true;
  }).map(t => {
    if (t.name === 'Hips.position') {
      const vals = t.values.slice();
      const baseY = vals[1];
      for (let i = 0; i < vals.length; i += 3) {
        vals[i] = 0;     // keep in-place X
        vals[i + 2] = 0; // keep in-place Z
        if (!keepVertical) vals[i + 1] = vals[i + 1]; // preserve natural bob/crouch/jump height
        else vals[i + 1] = baseY;
      }
      const next = t.clone();
      next.values = vals;
      return next;
    }
    return t;
  });
  return c;
}

// Erase bright printed chest/back brand logos seamlessly by sampling surrounding fabric luminance.
function erasePrintedLogos(d, w, h) {
  const boxes = [
    // Front left chest (covers both rpm_male_street.glb & rpm_male_preview.glb)
    { u0: 0.29, u1: 0.47, v0: 0.34, v1: 0.60 },
    // Back upper center (covers rpm_male_preview.glb back logo)
    { u0: 0.63, u1: 0.91, v0: 0.34, v1: 0.56 },
  ];
  for (const b of boxes) {
    const x0 = Math.floor(b.u0 * w), x1 = Math.ceil(b.u1 * w);
    const y0 = Math.floor(b.v0 * h), y1 = Math.ceil(b.v1 * h);
    let rSum = 0, gSum = 0, bSum = 0, n = 0;
    const lumas = [];
    for (let y = y0; y < y1; y++) {
      for (let x = x0; x < x1; x++) {
        const i = (y * w + x) * 4;
        const lum = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
        if (lum > 0.04) lumas.push(lum);
      }
    }
    if (!lumas.length) continue;
    lumas.sort((a, c) => a - c);
    // Lower quartile accurately captures the underlying dark shirt fabric without logo bias
    const baseLum = lumas[Math.floor(lumas.length * 0.28)];
    for (let y = y0; y < y1; y++) {
      for (let x = x0; x < x1; x++) {
        const i = (y * w + x) * 4;
        const lum = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
        if (lum > 0.04 && lum < baseLum + 0.05) {
          rSum += d[i]; gSum += d[i + 1]; bSum += d[i + 2]; n++;
        }
      }
    }
    const avgR = n ? Math.round(rSum / n) : 44;
    const avgG = n ? Math.round(gSum / n) : 44;
    const avgB = n ? Math.round(bSum / n) : 52;
    const thresh = baseLum + 0.08;
    for (let y = y0; y < y1; y++) {
      for (let x = x0; x < x1; x++) {
        const i = (y * w + x) * 4;
        const lum = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
        if (lum > thresh) {
          d[i] = avgR;
          d[i + 1] = avgG;
          d[i + 2] = avgB;
        }
      }
    }
  }
}

// Restyle a baked PBR diffuse map while preserving 100% of original fold/seam luminance detail!
function recolorTextureLuma(THREE, srcTex, mode, opts = {}) {
  if (!srcTex || !srcTex.image) return srcTex;
  const img = srcTex.image;
  const w = Math.min(1024, img.width || 512);
  const h = Math.min(1024, img.height || 512);
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d');
  g.drawImage(img, 0, 0, w, h);

  let data;
  try {
    data = g.getImageData(0, 0, w, h);
  } catch {
    return srcTex;
  }
  const d = data.data;
  const hexToRgb = hex => {
    const n = parseInt(hex.replace('#', ''), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };

  if (mode === 'sera_crimson_black' || (mode === 'solid_tint' && opts.eraseLogos)) {
    erasePrintedLogos(d, w, h);
  }

  if (mode === 'sera_crimson_black') {
    // Sleek tailored crimson-and-black streetwear palette (continuous panels, zero logo marks)
    for (let y = 0; y < h; y++) {
      const v = y / h;
      for (let x = 0; x < w; x++) {
        const u = x / w;
        const i = (y * w + x) * 4;
        const luma = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
        const shade = Math.max(0.24, Math.min(1.22, 0.36 + luma * 0.90));
        // Continuous crimson center chest/back panels & subtle lower hem trim (no belly cut)
        const inCrimsonPanel =
          (v > 0.30 && v < 0.92 && (Math.abs(u - 0.25) < 0.125 || Math.abs(u - 0.75) < 0.125)) ||
          (v > 0.91 && v < 0.96);
        if (inCrimsonPanel) {
          d[i] = Math.min(255, Math.round(192 * shade));
          d[i + 1] = Math.min(255, Math.round(30 * shade));
          d[i + 2] = Math.min(255, Math.round(36 * shade));
        } else {
          d[i] = Math.min(255, Math.round(28 * shade));
          d[i + 1] = Math.min(255, Math.round(29 * shade));
          d[i + 2] = Math.min(255, Math.round(34 * shade));
        }
      }
    }
  } else if (mode === 'sera_red_black') {
    for (let y = 0; y < h; y++) {
      const v = y / h;
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4;
        const luma = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
        const shade = Math.max(0.25, Math.min(1.2, 0.4 + luma * 0.85));
        if (luma > 0.68 || v > 0.84) {
          // Crisp white midsole & quarter accents
          d[i] = Math.min(255, Math.round(238 * shade));
          d[i + 1] = Math.min(255, Math.round(232 * shade));
          d[i + 2] = Math.min(255, Math.round(224 * shade));
        } else if (v > 0.30 && v < 0.78) {
          // Crimson overlays
          d[i] = Math.min(255, Math.round(188 * shade));
          d[i + 1] = Math.min(255, Math.round(28 * shade));
          d[i + 2] = Math.min(255, Math.round(34 * shade));
        } else {
          // Black leather trim & laces
          d[i] = Math.min(255, Math.round(28 * shade));
          d[i + 1] = Math.min(255, Math.round(28 * shade));
          d[i + 2] = Math.min(255, Math.round(32 * shade));
        }
      }
    }
  } else if (mode === 'solid_tint') {
    const [tr, tg, tb] = hexToRgb(opts.hex || '#888888');
    const mult = opts.shade ?? 1.0;
    for (let i = 0; i < d.length; i += 4) {
      const luma = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
      const shade = Math.max(0.18, Math.min(1.3, (0.35 + luma * 0.92) * mult));
      d[i] = Math.min(255, Math.round(tr * shade));
      d[i + 1] = Math.min(255, Math.round(tg * shade));
      d[i + 2] = Math.min(255, Math.round(tb * shade));
    }
  }

  g.putImageData(data, 0, 0);
  const out = new THREE.CanvasTexture(c);
  out.flipY = srcTex.flipY;
  out.wrapS = srcTex.wrapS;
  out.wrapT = srcTex.wrapT;
  out.colorSpace = THREE.SRGBColorSpace;
  out.anisotropy = 4;
  out.needsUpdate = true;
  return out;
}

export class GLBAssetManager {
  constructor(THREE, basePath = './') {
    this.THREE = THREE;
    this.basePath = basePath.endsWith('/') ? basePath : basePath + '/';
    this.gltfLoader = new GLTFLoader();
    const draco = new DRACOLoader();
    draco.setDecoderPath(this.basePath + '../vendor/three/draco/');
    this.gltfLoader.setDRACOLoader(draco);
    this.modelCache = new Map();
    this.animCache = new Map();
  }

  loadModel(relPath) {
    const url = this.basePath + relPath;
    if (this.modelCache.has(url)) return this.modelCache.get(url);
    const p = new Promise((resolve, reject) => {
      this.gltfLoader.load(url, resolve, undefined, reject);
    });
    this.modelCache.set(url, p);
    return p;
  }

  async loadAnimSet(gender = 'm') {
    const key = gender === 'f' ? 'f' : 'm';
    if (this.animCache.has(key)) return this.animCache.get(key);
    const map = ANIM_FILES[key];
    const entries = Object.entries(map);
    const clips = {};
    await Promise.all(
      entries.map(async ([state, rel]) => {
        try {
          const gltf = await this.loadModel(rel);
          if (gltf.animations && gltf.animations[0]) {
            clips[state] = sanitizeClip(gltf.animations[0]);
            clips[state].name = state;
          }
        } catch (err) {
          console.warn(`Failed loading anim ${rel}:`, err);
        }
      })
    );
    this.animCache.set(key, clips);
    return clips;
  }
}

function attachAccessories(THREE, root, preset) {
  const findBone = name => {
    let found = null;
    root.traverse(o => { if (!found && o.isBone && o.name === name) found = o; });
    return found;
  };
  const headBone = findBone('Head');
  const spine2Bone = findBone('Spine2') || findBone('Neck');
  const rightForeArm = findBone('RightForeArm');

  const darkGlass = new THREE.MeshStandardMaterial({ color: 0x090b10, roughness: 0.08, metalness: 0.94 });
  const silver = new THREE.MeshStandardMaterial({ color: 0xd9e0e6, roughness: 0.18, metalness: 0.95 });
  const gunmetal = new THREE.MeshStandardMaterial({ color: 0x26292e, roughness: 0.34, metalness: 0.7 });

  if (preset.glasses && headBone) {
    // Sleek sculpted rounded wayfarer sunglasses seated squarely on the nose bridge
    const sg = new THREE.Group();
    sg.name = 'acc_sunglasses';
    sg.position.set(0, 0.076, 0.118);

    const makeRoundedRect = (w, h, r) => {
      const sh = new THREE.Shape();
      const hw = w / 2, hh = h / 2;
      sh.moveTo(-hw + r, -hh);
      sh.lineTo(hw - r, -hh);
      sh.quadraticCurveTo(hw, -hh, hw, -hh + r * 1.15);
      sh.lineTo(hw, hh - r * 0.65);
      sh.quadraticCurveTo(hw, hh, hw - r * 0.8, hh);
      sh.lineTo(-hw + r * 0.8, hh);
      sh.quadraticCurveTo(-hw, hh, -hw, hh - r * 0.65);
      sh.lineTo(-hw, -hh + r * 1.15);
      sh.quadraticCurveTo(-hw, -hh, -hw + r, -hh);
      return sh;
    };

    const lensGeo = new THREE.ExtrudeGeometry(makeRoundedRect(0.044, 0.025, 0.008), {
      depth: 0.003, bevelEnabled: true, bevelThickness: 0.0012, bevelSize: 0.001, bevelSegments: 2,
    });
    const frameGeo = new THREE.ExtrudeGeometry(makeRoundedRect(0.051, 0.031, 0.009), {
      depth: 0.004, bevelEnabled: true, bevelThickness: 0.0015, bevelSize: 0.0012, bevelSegments: 2,
    });
    const tintedLens = new THREE.MeshStandardMaterial({
      color: 0x101824, roughness: 0.05, metalness: 0.82, transparent: true, opacity: 0.90,
    });

    for (const s of [-1, 1]) {
      const lensGroup = new THREE.Group();
      lensGroup.position.set(s * 0.031, 0, 0);
      lensGroup.rotation.y = s * -0.10; // subtle wraparound curve following cheekbones

      const frame = new THREE.Mesh(frameGeo, gunmetal);
      frame.position.set(0, 0, -0.003);
      lensGroup.add(frame);

      const lens = new THREE.Mesh(lensGeo, tintedLens);
      lens.position.set(0, 0, -0.0005);
      lensGroup.add(lens);

      // Tiny silver corner hinge rivet
      const rivet = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.0028, 0.002), silver);
      rivet.position.set(s * 0.022, 0.009, 0.003);
      lensGroup.add(rivet);

      sg.add(lensGroup);

      // Slim sculpted temple arms hugging back to the ears
      const arm = new THREE.Mesh(new THREE.BoxGeometry(0.0042, 0.0048, 0.118), gunmetal);
      arm.position.set(s * 0.058, 0.007, -0.060);
      arm.rotation.y = s * -0.06;
      sg.add(arm);
    }

    // Crisp metallic double nose bridge clearly visible from front & close-up
    const topBar = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.0032, 0.0045), silver);
    topBar.position.set(0, 0.011, 0.0045);
    sg.add(topBar);
    const noseBridge = new THREE.Mesh(new THREE.BoxGeometry(0.017, 0.0038, 0.0045), silver);
    noseBridge.position.set(0, 0.003, 0.0055);
    sg.add(noseBridge);

    headBone.add(sg);
  }

  if (preset.chain && spine2Bone) {
    // 3D draped silver chain hugging outside the neck base and resting cleanly over the upper chest
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0.0, 0.196, -0.086),
      new THREE.Vector3(0.068, 0.186, -0.048),
      new THREE.Vector3(0.074, 0.168, 0.030),
      new THREE.Vector3(0.052, 0.136, 0.104),
      new THREE.Vector3(0.0, 0.110, 0.128),
      new THREE.Vector3(-0.052, 0.136, 0.104),
      new THREE.Vector3(-0.074, 0.168, 0.030),
      new THREE.Vector3(-0.068, 0.186, -0.048),
    ], true);
    const ch = new THREE.Mesh(new THREE.TubeGeometry(curve, 48, 0.0042, 8, true), silver);
    ch.name = 'acc_chain';
    spine2Bone.add(ch);
  }

  if (preset.watch && rightForeArm) {
    const wg = new THREE.Group();
    wg.name = 'acc_watch';
    wg.position.set(0, 0.22, 0);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.031, 0.031, 0.016, 16), gunmetal);
    wg.add(band);
    const face = new THREE.Mesh(new THREE.CylinderGeometry(0.017, 0.017, 0.010, 14).rotateX(Math.PI / 2), darkGlass);
    face.position.set(0, 0, 0.028);
    wg.add(face);
    rightForeArm.add(wg);
  }
}

export function applyCharacterStyle(THREE, clone, preset) {
  const morphMeshes = [];
  clone.traverse(o => {
    if (!o.isMesh && !o.isSkinnedMesh) return;
    o.castShadow = true;
    o.receiveShadow = true;
    if (o.isSkinnedMesh) o.frustumCulled = false;

    if (o.morphTargetDictionary && o.morphTargetInfluences) {
      morphMeshes.push(o);
    }

    const oldMat = o.material;
    if (!oldMat) return;
    const mat = oldMat.clone();
    const n = (o.name || '').toLowerCase();
    const mn = (mat.name || '').toLowerCase();

    if (n.includes('outfit_top') || mn.includes('outfit_top')) {
      if (mat.map) {
        mat.map = recolorTextureLuma(THREE, mat.map, preset.topMode || 'sera_crimson_black', { hex: preset.topHex, eraseLogos: true });
        mat.color.setHex(0xffffff);
      } else if (preset.topHex) {
        mat.color.set(preset.topHex);
      }
      mat.roughness = 0.68;
      mat.envMapIntensity = 0.9;
    } else if (n.includes('outfit_bottom') || mn.includes('outfit_bottom')) {
      if (mat.map) {
        mat.map = recolorTextureLuma(THREE, mat.map, 'solid_tint', { hex: preset.bottomHex || '#1c1d21', shade: preset.bottomShade ?? 0.5 });
        mat.color.setHex(0xffffff);
      } else {
        mat.color.set(preset.bottomHex || '#1c1d21');
      }
      mat.roughness = 0.80;
    } else if (n.includes('footwear') || mn.includes('footwear')) {
      if (mat.map) {
        const sm = preset.shoeMode === 'boot_black'
          ? recolorTextureLuma(THREE, mat.map, 'solid_tint', { hex: '#141518', shade: 0.4 })
          : preset.shoeMode === 'sneaker_grey'
            ? recolorTextureLuma(THREE, mat.map, 'solid_tint', { hex: '#c8cacd', shade: 1.0 })
            : recolorTextureLuma(THREE, mat.map, 'sera_red_black');
        mat.map = sm;
        mat.color.setHex(0xffffff);
      }
      mat.roughness = preset.shoeMode === 'boot_black' ? 0.34 : 0.52;
    } else if (n.includes('hair') || mn.includes('hair')) {
      mat.color.set(preset.hairHex || '#111012');
      mat.roughness = 0.48;
      mat.envMapIntensity = 0.85;
    } else if (n.includes('head') || n.includes('body') || mn.includes('skin')) {
      // Warm South Indian / Kerala skin tint while preserving baked pores/features/brows/lips!
      mat.color.set(preset.skinHex || '#b87d56');
      mat.roughness = 0.54;
      mat.envMapIntensity = 0.72;
    } else if (n.includes('eye')) {
      mat.roughness = 0.08;
      mat.envMapIntensity = 1.2;
    } else if (n.includes('glasses')) {
      if (preset.glasses === false) { o.visible = false; }
      else { mat.color.setHex(0x0c0e12); mat.roughness = 0.1; mat.metalness = 0.9; }
    }

    mat.needsUpdate = true;
    o.material = mat;
  });

  attachAccessories(THREE, clone, preset);
  return morphMeshes;
}

export async function loadKeralaGLBCharacter(THREE, assetMgr, presetId = 'sera_hero') {
  const preset = KERALA_GLB_PRESETS.find(p => p.id === presetId) || KERALA_GLB_PRESETS[0];
  const [gltf, clips] = await Promise.all([
    assetMgr.loadModel(preset.model),
    assetMgr.loadAnimSet(preset.gender),
  ]);

  const wrapper = new THREE.Group();
  wrapper.name = `glb_char_${preset.id}`;
  const clone = SkeletonUtils.clone(gltf.scene);

  // Measure true height and scale cleanly to target height with feet on y=0
  clone.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(clone);
  const size = new THREE.Vector3();
  box.getSize(size);
  const s = preset.height / Math.max(0.01, size.y);
  clone.scale.multiplyScalar(s);
  clone.updateMatrixWorld(true);
  const box2 = new THREE.Box3().setFromObject(clone);
  const center = new THREE.Vector3();
  box2.getCenter(center);
  clone.position.x -= center.x;
  clone.position.z -= center.z;
  clone.position.y -= box2.min.y;

  const morphMeshes = applyCharacterStyle(THREE, clone, preset);
  wrapper.add(clone);

  return { id: preset.id, preset, root: wrapper, model: clone, clips, morphMeshes };
}

export class GLBCharacterController {
  constructor(THREE, charData, opts = {}) {
    this.THREE = THREE;
    this.char = charData;
    this.preset = charData.preset;
    this.getGroundY = opts.getGroundY || (() => 0);

    this.pos = charData.root.position;
    this.vel = new THREE.Vector3();
    this.yaw = opts.yaw ?? 0;
    this.grounded = true;

    this.mixer = new THREE.AnimationMixer(charData.model);
    this.actions = {};
    for (const [state, clip] of Object.entries(charData.clips)) {
      const act = this.mixer.clipAction(clip);
      if (state === 'jump') {
        act.setLoop(THREE.LoopOnce, 1);
        act.clampWhenFinished = true;
      }
      this.actions[state] = act;
    }

    this.state = 'idle';
    this.forcedState = null;
    this.activeAction = null;
    this.playState('idle', 0.01);

    this.blinkTimer = 1.8 + Math.random() * 3.5;
    this.blinkAmt = 0;
    this.speech = '';
    this.speechTimer = 0;
  }

  playState(name, fade = 0.22) {
    const next = this.actions[name] || this.actions.idle;
    if (!next || next === this.activeAction) return;
    if (this.activeAction) {
      this.activeAction.fadeOut(fade);
    }
    next.reset().setEffectiveTimeScale(1).setEffectiveWeight(1).fadeIn(fade).play();
    this.activeAction = next;
    this.state = name;
  }

  setState(name) {
    this.forcedState = name;
    this.playState(name, 0.2);
    if (name === 'jump' && this.grounded) {
      this.vel.y = 6.2;
      this.grounded = false;
    }
  }

  say(text, dur = 3.2) {
    this.speech = text;
    this.speechTimer = dur;
    if (this.forcedState === null && this.state === 'idle') this.playState('talk', 0.2);
  }

  update(dt, input = null) {
    const dtC = Math.min(0.05, Math.max(0.001, dt));
    if (this.speechTimer > 0) this.speechTimer = Math.max(0, this.speechTimer - dtC);

    let mx = 0, mz = 0, sprint = false, run = false, crouch = false;
    if (input) {
      mx = input.moveX || 0;
      mz = input.moveZ || 0;
      sprint = !!input.sprint;
      run = !!input.run;
      crouch = !!input.crouch;
      if (input.jump && this.grounded) {
        this.vel.y = 6.2;
        this.grounded = false;
        this.forcedState = null;
        this.playState('jump', 0.12);
      }
      if (Math.hypot(mx, mz) > 0.08) this.forcedState = null;
    }

    const mag = Math.min(1, Math.hypot(mx, mz));
    const speed = mag > 0.05 ? (crouch ? 1.15 : sprint ? 6.2 : run ? 3.8 : 1.55) : 0;
    if (mag > 0.05) {
      const targetYaw = Math.atan2(mx, mz);
      const diff = Math.atan2(Math.sin(targetYaw - this.yaw), Math.cos(targetYaw - this.yaw));
      this.yaw += diff * (1 - Math.exp(-9 * dtC));
    }

    const tx = mag > 0.05 ? (mx / mag) * speed : 0;
    const tz = mag > 0.05 ? (mz / mag) * speed : 0;
    this.vel.x += (tx - this.vel.x) * (1 - Math.exp(-12 * dtC));
    this.vel.z += (tz - this.vel.z) * (1 - Math.exp(-12 * dtC));
    this.vel.y -= 17 * dtC;

    this.pos.x += this.vel.x * dtC;
    this.pos.y += this.vel.y * dtC;
    this.pos.z += this.vel.z * dtC;

    const gy = this.getGroundY(this.pos.x, this.pos.z);
    if (this.pos.y <= gy) {
      this.pos.y = gy;
      this.vel.y = 0;
      this.grounded = true;
    }

    this.char.root.rotation.y = this.yaw;

    const hSpeed = Math.hypot(this.vel.x, this.vel.z);
    if (!this.forcedState) {
      if (!this.grounded) this.playState(this.vel.y > 0.4 ? 'jump' : 'fall', 0.15);
      else if (crouch) this.playState('crouch', 0.2);
      else if (hSpeed > 4.6) this.playState('run', 0.2);
      else if (hSpeed > 2.6) this.playState('jog', 0.22);
      else if (hSpeed > 0.2) this.playState('walk', 0.22);
      else if (this.speechTimer <= 0) this.playState('idle', 0.26);
    }

    // Morph-target natural blinking
    this.blinkTimer -= dtC;
    if (this.blinkTimer <= 0) {
      this.blinkTimer = 2.4 + Math.random() * 4.0;
      this.blinkAmt = 1;
    }
    this.blinkAmt = Math.max(0, this.blinkAmt - dtC * 8);
    const bv = Math.sin(this.blinkAmt * Math.PI);
    for (const m of this.char.morphMeshes) {
      const dict = m.morphTargetDictionary;
      if (dict.eyesClosed !== undefined) m.morphTargetInfluences[dict.eyesClosed] = bv;
      if (dict.eyeBlinkLeft !== undefined) m.morphTargetInfluences[dict.eyeBlinkLeft] = bv;
      if (dict.eyeBlinkRight !== undefined) m.morphTargetInfluences[dict.eyeBlinkRight] = bv;
      if (dict.mouthSmile !== undefined) m.morphTargetInfluences[dict.mouthSmile] = 0.18;
    }

    this.mixer.update(dtC);
  }
}

export class GLBCrowdManager {
  constructor(controllers, bounds = { minX: -7.5, maxX: 7.5, minZ: -7.5, maxZ: 7.5 }) {
    this.npcs = controllers;
    this.bounds = bounds;
    this.targets = new Map();
    this.chatTimer = 3.0;
    for (const c of controllers) this.targets.set(c, this._spot());
  }
  _spot() {
    return {
      x: this.bounds.minX + Math.random() * (this.bounds.maxX - this.bounds.minX),
      z: this.bounds.minZ + Math.random() * (this.bounds.maxZ - this.bounds.minZ),
    };
  }
  update(dt, playerCtrl = null) {
    this.chatTimer -= dt;
    if (this.chatTimer <= 0 && this.npcs.length) {
      this.chatTimer = 5.0 + Math.random() * 3.5;
      const pick = this.npcs[Math.floor(Math.random() * this.npcs.length)];
      const line = pick.preset.dialogue[Math.floor(Math.random() * pick.preset.dialogue.length)];
      pick.say(line, 3.2);
    }
    for (const c of this.npcs) {
      if (c === playerCtrl) continue;
      let goal = this.targets.get(c);
      if (!goal || Math.hypot(goal.x - c.pos.x, goal.z - c.pos.z) < 0.7) {
        goal = this._spot();
        this.targets.set(c, goal);
      }
      let dx = goal.x - c.pos.x, dz = goal.z - c.pos.z;
      const d = Math.max(0.01, Math.hypot(dx, dz));
      dx /= d; dz /= d;
      for (const o of this.npcs) {
        if (o === c) continue;
        const rx = c.pos.x - o.pos.x, rz = c.pos.z - o.pos.z;
        const rd = Math.hypot(rx, rz);
        if (rd > 0.01 && rd < 1.35) { dx += (rx / rd) * 1.4; dz += (rz / rd) * 1.4; }
      }
      c.update(dt, { moveX: dx, moveZ: dz });
    }
  }
}
