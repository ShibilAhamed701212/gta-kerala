// kerala-characters/rig-builder.js
// 22-Joint Anatomical Humanoid Rig Builder + 10 Authentic Real-Kerala NPC Archetypes.
// Produces smooth high-segment organic lofted limbs, sculpted South Indian faces,
// dynamic vertex-deformable mundu/lungi/saree cloth, secondary chains (pallu/dupatta/bag),
// eyelids for blinking, jaw, hands with thumb + 4 fingers, and authentic Kerala attire.

import { createKeralaTextures, makeSkinMaterial } from './textures.js';

export const KERALA_ARCHETYPES = [
  {
    id: 'sera_hero',
    name: 'Sera · Kochi Street Legend',
    ml: 'സെറ (ഹീറോ)',
    role: 'Flagship GTA Hero',
    height: 1.82,
    build: 'athletic',
    gaitStyle: 'cool_swagger',
    walkSpeed: 1.58,
    runSpeed: 5.1,
    sprintSpeed: 7.8,
    skin: 0x9c6642,
    description: 'GTA-style streetwear hero: messy curly hair w/ pushed-up sunglasses, beard & cheek scar, open red/black dragon hoodie jacket over black tee & silver chain, tactical backpack, baggy cargo pants w/ swaying red straps & red/white high-top sneakers.',
    dialogue: ['കൊച്ചി ഇന്ന് നമ്മുടെയാണ്!', 'വണ്ടി എടുക്ക്, പോകാം!', 'പ്രശ്നം വേണോ, അതോ വഴി മാറണോ?'],
  },
  {
    id: 'achayan',
    name: 'Achayan · Village Elder',
    ml: 'അച്ചായൻ',
    role: 'Village Elder',
    height: 1.75,
    build: 'stocky',
    gaitStyle: 'hand_on_hip',
    walkSpeed: 1.05, runSpeed: 2.9, sprintSpeed: 4.2,
    skin: 0x825236,
    description: 'White-grey full beard & hair, white half-sleeve shirt, gold-bordered thorthu over shoulder, crisp white Kasavu mundu & sandals.',
    dialogue: ['മോനേ, എല്ലാം ശരിയാകും!', 'നല്ലൊരു ചായ കുടിച്ചാലോ?'],
  },
  {
    id: 'kannan',
    name: 'Kannan · Shop Owner',
    ml: 'കണ്ണൻ',
    role: 'Local Shop Owner',
    height: 1.78,
    build: 'broad',
    gaitStyle: 'arms_crossed',
    walkSpeed: 1.38, runSpeed: 4.1, sprintSpeed: 6.0,
    skin: 0x7a482c,
    description: 'Thick dark beard, charcoal button-down shirt w/ rolled sleeves & watch, knee-folded rust-maroon madakki kuthiya mundu & crossed-arms stance.',
    dialogue: ['കടയിൽ എല്ലാം ഉണ്ട്!', 'വേണ്ടത് പറഞ്ഞോളൂ!'],
  },
  {
    id: 'akhil',
    name: 'Akhil · College Student',
    ml: 'അഖിൽ',
    role: 'College Student',
    height: 1.80,
    build: 'athletic',
    gaitStyle: 'cool_swagger',
    walkSpeed: 1.54, runSpeed: 4.8, sprintSpeed: 7.2,
    skin: 0x915e3f,
    description: 'Messy curly hair, beige striped shirt, black wireless headphones around neck, backpack, olive cargo pants & grey sneakers.',
    dialogue: ['കോളേജിൽ ലേറ്റായി!', 'ഹെഡ്‌സെറ്റ് എടുത്തോ?'],
  },
  {
    id: 'devika',
    name: 'Devika · Student',
    ml: 'ദേവിക',
    role: 'Student',
    height: 1.63,
    build: 'female_slim',
    gaitStyle: 'hold_book',
    walkSpeed: 1.44, runSpeed: 4.2, sprintSpeed: 6.2,
    skin: 0x9b6847,
    description: 'Middle-parted long dark hair, cream floral block-printed kurti & salwar, blue college ID lanyard, backpack & cradled notebook.',
    dialogue: ['ഇന്ന് എക്സാം റിസൾട്ട് ഉണ്ട്!', 'നോട്ട്സ് റെഡിയാണോ?'],
  },
  {
    id: 'raghavan',
    name: 'Raghavan · Fisherman',
    ml: 'രാഘവൻ',
    role: 'Fisherman',
    height: 1.77,
    build: 'broad',
    gaitStyle: 'wide',
    walkSpeed: 1.40, runSpeed: 4.3, sprintSpeed: 6.5,
    skin: 0x623920,
    description: 'Weathered coastal skin, greying beard, salmon-pink plaid thorthu turban, faded grey shirt, blue checkered lungi & fishing net w/ cork floats.',
    dialogue: ['നല്ല കരിമീൻ കിട്ടിയിട്ടുണ്ട്!', 'കടലിൽ ഇന്ന് നല്ല കാറ്റാ!'],
  },
  {
    id: 'latha_teacher',
    name: 'Latha Teacher · Kasavu',
    ml: 'ലത ടീച്ചർ',
    role: 'School Teacher',
    height: 1.65,
    build: 'female_mature',
    gaitStyle: 'hands_clasped',
    walkSpeed: 1.28, runSpeed: 3.7, sprintSpeed: 5.4,
    skin: 0x966445,
    description: 'Forest-green saree blouse, cream Kerala Kasavu saree w/ wide gold border, white jasmine (mullappoo) on hair bun, gold chain & clasped hands.',
    dialogue: ['നമസ്കാരം കുട്ടികളേ!', 'പരീക്ഷയ്ക്ക് നന്നായി പഠിക്കൂ!'],
  },
  {
    id: 'jithu',
    name: 'Jithu · Footballer',
    ml: 'ജിത്തു',
    role: 'Local Footballer',
    height: 1.79,
    build: 'athletic',
    gaitStyle: 'swagger',
    walkSpeed: 1.56, runSpeed: 5.2, sprintSpeed: 7.7,
    skin: 0x76462b,
    description: 'Curly dark hair, young beard, bright red Kochi FC football jersey, knee-folded white Kasavu mundu & sandals.',
    dialogue: ['വൈകിട്ട് സെവൻസ് കളിക്കാൻ വാ!', 'ഇന്ന് നമ്മൾ ജയിക്കും!'],
  },
  {
    id: 'sajeev',
    name: 'Sajeev · Auto Driver',
    ml: 'സജീവ് (ഓട്ടോ)',
    role: 'Auto Driver',
    height: 1.74,
    build: 'stocky',
    gaitStyle: 'relaxed',
    walkSpeed: 1.38, runSpeed: 4.1, sprintSpeed: 6.0,
    skin: 0x7c4a2e,
    description: 'Thick mustache, authentic khaki auto-driver button-up shirt w/ pocket pen, striped thorthu towel over shoulder & khaki trousers.',
    dialogue: ['എങ്ങോട്ടാ പോകേണ്ടത്?', 'മീറ്റർ ഇട്ട് പോകാം സാറേ!'],
  },
  {
    id: 'arjun_kochi',
    name: 'Arjun · Kochi Street',
    ml: 'അർജുൻ',
    role: 'Hero · Street Local',
    height: 1.79,
    build: 'athletic',
    gaitStyle: 'swagger',
    walkSpeed: 1.55,
    runSpeed: 4.9,
    sprintSpeed: 7.4,
    skin: 0x855336,
    description: 'Rolled-sleeve charcoal linen shirt, gold-bordered Kerala Kasavu mundu, wavy dark hair, trimmed beard, wristwatch & sandals.',
    dialogue: ['നമസ്കാരം! എവിടെക്കാ?', 'കൊച്ചിയിൽ ഇന്ന് നല്ല തിരക്കാണ്!', 'ചായ കുടിച്ചിട്ട് പോകാം!'],
  },
  {
    id: 'si_rajesh',
    name: 'SI Rajesh · Kerala Police',
    ml: 'എസ്.ഐ. രാജേഷ്',
    role: 'Kerala Police',
    height: 1.82,
    build: 'broad',
    gaitStyle: 'march',
    walkSpeed: 1.48,
    runSpeed: 4.6,
    sprintSpeed: 6.8,
    skin: 0x7d4c2f,
    description: 'Authentic khaki twill uniform, twin pockets, red/navy epaulettes with brass rank stars, Sam Browne cross-belt, baton holster, peaked cap, mustache & aviators.',
    dialogue: ['ലൈസൻസ് എവിടെ?', 'വേഗത കുറച്ച് ഓടിക്കൂ!', 'ഇവിടെ പ്രശ്നമൊന്നും ഉണ്ടാക്കല്ലേ!'],
  },
  {
    id: 'constable_vineeth',
    name: 'Constable Vineeth · Traffic',
    ml: 'വിനീത് (ട്രാഫിക്)',
    role: 'Traffic Police',
    height: 1.77,
    build: 'athletic',
    gaitStyle: 'alert',
    walkSpeed: 1.5,
    runSpeed: 4.7,
    sprintSpeed: 7.0,
    skin: 0x8e5b3c,
    description: 'Crisp white shirt, navy uniform trousers, reflective lime-yellow Traffic Police vest, white peaked cap & whistle lanyard.',
    dialogue: ['സിഗ്നൽ നോക്കി പോകൂ!', 'സീബ്രാ ക്രോസ്സിംഗിൽ നിർത്തൂ!', 'ഹെൽമെറ്റ് എവിടെ?'],
  },
  {
    id: 'maya_chechi',
    name: 'Maya Chechi · Kasavu Saree',
    ml: 'മായ ചേച്ചി',
    role: 'Local Resident',
    height: 1.66,
    build: 'female',
    gaitStyle: 'grace',
    walkSpeed: 1.32,
    runSpeed: 3.9,
    sprintSpeed: 5.8,
    skin: 0x8c5a3d,
    description: 'Deep maroon fitted blouse, cream-white Kerala Kasavu saree with metallic gold zari border & draped pallu, bindi, gold jhumkas, bangles & kondai bun with jasmine (mullappoo).',
    dialogue: ['സുഖമാണോ മോനേ?', 'മഴ വരുന്നുണ്ടെന്ന് തോന്നുന്നു!', 'മാർക്കറ്റിൽ ഇന്ന് നല്ല തിരക്കാണല്ലോ.'],
  },
  {
    id: 'anjali_student',
    name: 'Anjali · Kochi Student',
    ml: 'അഞ്ജലി',
    role: 'College Student',
    height: 1.64,
    build: 'female_slim',
    gaitStyle: 'brisk',
    walkSpeed: 1.48,
    runSpeed: 4.4,
    sprintSpeed: 6.4,
    skin: 0x996747,
    description: 'Peacock-blue Kerala churidar/salwar kameez, flowing gold-edged dupatta scarf, long dark braid with ribbon, smartwatch & swinging sling bag.',
    dialogue: ['ബസ് പോയോ ചേട്ടാ?', 'കോളേജ് കഴിഞ്ഞു വരുന്ന വഴിയാ!', 'കൊച്ചി മെട്രോ എടുത്താൽ വേഗം എത്താം.'],
  },
  {
    id: 'suresh_auto',
    name: 'Suresh · Auto Driver',
    ml: 'സുരേഷ് (ഓട്ടോ)',
    role: 'Auto Driver',
    height: 1.73,
    build: 'stocky',
    gaitStyle: 'relaxed',
    walkSpeed: 1.38,
    runSpeed: 4.1,
    sprintSpeed: 6.0,
    skin: 0x734429,
    description: 'Light-khaki Kerala auto-driver uniform shirt (pen in pocket), knee-folded blue checkered Kerala lungi (kalli mundu), white thorthu towel on shoulder & dark mustache.',
    dialogue: ['ഓട്ടോ വേണോ സാറേ?', 'മീറ്റർ ഇട്ട് പോകാം!', 'ഫോർട്ട് കൊച്ചിയിലേക്ക് ₹120 ആകും.'],
  },
  {
    id: 'leela_chai',
    name: 'Leela Chechi · Thatukada',
    ml: 'ലീല ചേച്ചി',
    role: 'Tea Stall Owner',
    height: 1.61,
    build: 'female_mature',
    gaitStyle: 'busy',
    walkSpeed: 1.24,
    runSpeed: 3.6,
    sprintSpeed: 5.2,
    skin: 0x7d4c30,
    description: 'Vibrant terracotta cotton saree with gold border, matching blouse, gold chain, low bun with jasmine garland & warm expression.',
    dialogue: ['ചൂട് ചായയും പഴംപൊരിയും റെഡിയാ!', 'ഒരു സുലൈമാനി എടുക്കട്ടെ?', 'കഴിച്ചിട്ട് പോകൂ മോനേ!'],
  },
  {
    id: 'kuttan_boatman',
    name: 'Kuttan · Fisherman',
    ml: 'കുട്ടൻ (വള്ളക്കാരൻ)',
    role: 'Alappuzha Boatman',
    height: 1.76,
    build: 'lean',
    gaitStyle: 'wide',
    walkSpeed: 1.44,
    runSpeed: 4.5,
    sprintSpeed: 6.7,
    skin: 0x623920,
    description: 'Weathered coastal skin, sun-faded striped shirt, knotted white thorthu headband, folded maroon checkered Kerala lungi & muscular forearms.',
    dialogue: ['കായലിൽ ഇന്ന് നല്ല കാറ്റുണ്ട്!', 'ഫ്രഷ് കരിമീൻ വേണോ?', 'ആലപ്പുഴ വള്ളംകളി കണ്ടിട്ടുണ്ടോ?'],
  },
  {
    id: 'shaji_syndicate',
    name: 'Shaji · Harbour Syndicate',
    ml: 'ഷാജി (ഹാർബർ)',
    role: 'Gang Enforcer',
    height: 1.83,
    build: 'heavy',
    gaitStyle: 'heavy_strut',
    walkSpeed: 1.38,
    runSpeed: 4.3,
    sprintSpeed: 6.4,
    skin: 0x764528,
    description: 'Dark patterned open Kochi streetwear shirt, thick gold chain, indigo jeans, heavy leather boots, dark shades, thick beard & slicked-back hair.',
    dialogue: ['ഇത് ഞങ്ങളുടെ ഏരിയയാ!', 'കണ്ടുപിടിക്കാതെ നീങ്ങിക്കോ!', 'ഹാർബറിൽ കളി നടക്കില്ല!'],
  },
  {
    id: 'chacko_elder',
    name: 'Chacko Chettan · Elder',
    ml: 'ചാക്കോ ചേട്ടൻ',
    role: 'Kochi Elder',
    height: 1.70,
    build: 'elder',
    gaitStyle: 'elder',
    walkSpeed: 0.92,
    runSpeed: 2.6,
    sprintSpeed: 3.8,
    skin: 0x8f5d3e,
    description: 'Crisp white half-sleeve jubba, spotless gold-bordered Kasavu mundu, silver-grey hair & mustache, gold-rimmed spectacles & wooden walking cane (vadi).',
    dialogue: ['പഴയ കൊച്ചി ഓർമ്മ വരുന്നു...', 'പതുക്കെ പോകൂ മോനേ, നല്ല വെയിലാണ്!', 'എന്റെ ചെറുപ്പത്തിൽ ഈ റോഡ് ചെറുതായിരുന്നു.'],
  },
];

// Build proportions tuned per body archetype (7.5–7.9 realistic heads tall)
function getBuildDims(build) {
  switch (build) {
    case 'broad': return { shoulder: 0.222, chestW: 0.215, chestD: 0.132, waistW: 0.165, hipW: 0.168, armR: 1.12, legR: 1.08, bust: false };
    case 'heavy': return { shoulder: 0.232, chestW: 0.228, chestD: 0.148, waistW: 0.194, hipW: 0.184, armR: 1.2, legR: 1.15, bust: false };
    case 'stocky': return { shoulder: 0.212, chestW: 0.206, chestD: 0.138, waistW: 0.180, hipW: 0.172, armR: 1.08, legR: 1.06, bust: false };
    case 'lean': return { shoulder: 0.204, chestW: 0.196, chestD: 0.118, waistW: 0.148, hipW: 0.154, armR: 0.96, legR: 0.94, bust: false };
    case 'elder': return { shoulder: 0.194, chestW: 0.186, chestD: 0.124, waistW: 0.164, hipW: 0.160, armR: 0.9, legR: 0.92, bust: false };
    case 'female': return { shoulder: 0.176, chestW: 0.168, chestD: 0.116, waistW: 0.126, hipW: 0.172, armR: 0.86, legR: 0.96, bust: true };
    case 'female_slim': return { shoulder: 0.168, chestW: 0.158, chestD: 0.106, waistW: 0.116, hipW: 0.158, armR: 0.80, legR: 0.90, bust: true };
    case 'female_mature': return { shoulder: 0.182, chestW: 0.178, chestD: 0.126, waistW: 0.146, hipW: 0.184, armR: 0.92, legR: 1.0, bust: true };
    default: return { shoulder: 0.208, chestW: 0.202, chestD: 0.122, waistW: 0.152, hipW: 0.160, armR: 1.0, legR: 1.0, bust: false };
  }
}

// Smooth organic anatomical loft (sorted ascending by y so normals always face outward!)
function loftAnat(THREE, parent, mat, rings, segs = 22, capBot = false, capTop = false) {
  const sorted = rings.slice().sort((a, b) => a[0] - b[0]);
  const pos = [];
  const uv = [];
  const idx = [];
  const nRings = sorted.length;
  const yMin = sorted[0][0];
  const ySpan = Math.max(0.001, sorted[nRings - 1][0] - yMin);

  for (let r = 0; r < nRings; r++) {
    const [y, rx, rz, ox = 0, oz = 0, pinchF = 0, pinchB = 0] = sorted[r];
    const vCoord = 1 - (y - yMin) / ySpan;
    for (let s = 0; s <= segs; s++) {
      const a = (s / segs) * Math.PI * 2;
      const sx = Math.sin(a), cz = Math.cos(a);
      let zr = rz;
      if (cz > 0 && pinchF) zr *= 1 - pinchF * cz;
      if (cz < 0 && pinchB) zr *= 1 - pinchB * (-cz);
      pos.push(ox + sx * rx, y, oz + cz * zr);
      uv.push(s / segs, vCoord);
    }
  }
  const stride = segs + 1;
  for (let r = 0; r < nRings - 1; r++) {
    for (let s = 0; s < segs; s++) {
      const a = r * stride + s;
      const b = a + 1;
      const c = a + stride;
      const d = c + 1;
      idx.push(a, b, d, a, d, c);
    }
  }
  if (capBot) {
    const [y, , , ox = 0, oz = 0] = sorted[0];
    const ci = pos.length / 3;
    pos.push(ox, y, oz); uv.push(0.5, 1);
    for (let s = 0; s < segs; s++) idx.push(ci, s + 1, s);
  }
  if (capTop) {
    const [y, , , ox = 0, oz = 0] = sorted[nRings - 1];
    const ci = pos.length / 3;
    const base = (nRings - 1) * stride;
    pos.push(ox, y, oz); uv.push(0.5, 0);
    for (let s = 0; s < segs; s++) idx.push(ci, base + s, base + s + 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function tube(THREE, parent, mat, radius, pts, tubularSegs = 12, radialSegs = 8) {
  const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], p[2])));
  const geo = new THREE.TubeGeometry(curve, tubularSegs, radius, radialSegs, false);
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

function ellipsoid(THREE, parent, mat, x, y, z, rx, ry, rz, segs = 16) {
  const g = new THREE.SphereGeometry(1, segs, Math.max(8, Math.floor(segs * 0.75)));
  const m = new THREE.Mesh(g, mat);
  m.position.set(x, y, z);
  m.scale.set(rx, ry, rz);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

// Dynamic vertex-deformable pleated cloth cylinder (mundu, lungi, saree skirt)
function buildClothSkirt(THREE, parent, mat, yTop, yBot, rxTop, rzTop, rxBot, rzBot, pleats = 9) {
  const segsR = 32, segsY = 14;
  const pos = [], uv = [], idx = [];
  for (let iy = 0; iy <= segsY; iy++) {
    const t = iy / segsY; // 0 = top, 1 = bottom
    const y = yTop + (yBot - yTop) * t;
    const rx = rxTop + (rxBot - rxTop) * t;
    const rz = rzTop + (rzBot - rzTop) * t;
    for (let ix = 0; ix <= segsR; ix++) {
      const a = (ix / segsR) * Math.PI * 2;
      const pleat = Math.sin(a * pleats) * 0.008 * (0.2 + 0.8 * t);
      pos.push(Math.sin(a) * (rx + pleat), y, Math.cos(a) * (rz + pleat));
      uv.push(ix / segsR, 1 - t); // v=0 bottom zari border, v=1 top waist
    }
  }
  const stride = segsR + 1;
  for (let iy = 0; iy < segsY; iy++) {
    for (let ix = 0; ix < segsR; ix++) {
      const a = iy * stride + ix;
      idx.push(a, a + stride, a + 1, a + 1, a + stride, a + stride + 1);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const matDouble = mat.clone();
  matDouble.side = THREE.DoubleSide;
  const mesh = new THREE.Mesh(geo, matDouble);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return { mesh, basePositions: geo.attributes.position.array.slice(), yTop, yBot };
}

// Dedicated high-detail flagship GTA streetwear hero rig matching reference artwork
function buildHeroSera(THREE, def) {
  const tex = createKeralaTextures(THREE);
  const scale = def.height / 1.80;

  const skinMat = makeSkinMaterial(THREE, def.skin, { roughness: 0.50 });
  const hairMat = new THREE.MeshStandardMaterial({ color: 0x100e0e, roughness: 0.44, metalness: 0.08 });
  const eyeSclera = new THREE.MeshStandardMaterial({ color: 0xf4f0ea, roughness: 0.25 });
  const eyeIris = new THREE.MeshStandardMaterial({ color: 0x17100a, roughness: 0.06, metalness: 0.1 });
  const lipMat = new THREE.MeshStandardMaterial({ color: 0x723d2d, roughness: 0.46 });
  const scarMat = new THREE.MeshStandardMaterial({ color: 0x753c28, roughness: 0.7 });
  const teeMat = new THREE.MeshStandardMaterial({ color: 0x151518, roughness: 0.86, normalMap: tex.fabricNormal, normalScale: new THREE.Vector2(0.22, 0.22) });
  const jacketBlack = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.62, normalMap: tex.twillNormal, normalScale: new THREE.Vector2(0.28, 0.28) });
  const jacketRed = new THREE.MeshStandardMaterial({ color: 0xb91f24, roughness: 0.56, normalMap: tex.twillNormal, normalScale: new THREE.Vector2(0.25, 0.25) });
  const jacketPanelMat = new THREE.MeshStandardMaterial({ map: tex.seraJacketPanel, roughness: 0.58, normalMap: tex.twillNormal, normalScale: new THREE.Vector2(0.24, 0.24), side: THREE.DoubleSide });
  const dragonPatchMat = new THREE.MeshStandardMaterial({ map: tex.seraDragon, transparent: true, alphaTest: 0.15, roughness: 0.48, side: THREE.DoubleSide });
  const cargoMat = new THREE.MeshStandardMaterial({ map: tex.seraCargo, roughness: 0.78, normalMap: tex.twillNormal, normalScale: new THREE.Vector2(0.32, 0.32) });
  const strapRedMat = new THREE.MeshStandardMaterial({ color: 0xc22227, roughness: 0.62, side: THREE.DoubleSide });
  const packMat = new THREE.MeshStandardMaterial({ color: 0x222021, roughness: 0.72 });
  const silverMat = new THREE.MeshStandardMaterial({ color: 0xd8dee4, roughness: 0.2, metalness: 0.94 });
  const gunmetalMat = new THREE.MeshStandardMaterial({ color: 0x2c2f34, roughness: 0.32, metalness: 0.65 });
  const glassDarkMat = new THREE.MeshStandardMaterial({ color: 0x090b0f, roughness: 0.06, metalness: 0.94 });
  const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf2ede4, roughness: 0.52 });
  const redLeatherMat = new THREE.MeshStandardMaterial({ color: 0xb21e23, roughness: 0.44 });
  const outsoleMat = new THREE.MeshStandardMaterial({ color: 0x99181d, roughness: 0.85 });

  // 22-joint skeleton hierarchy (identical interface to all other NPCs)
  const root = new THREE.Group();
  root.name = 'char_sera_hero';
  root.scale.setScalar(scale);

  const pelvis = new THREE.Group(); pelvis.name = 'pelvis'; pelvis.position.set(0, 0.92, 0); root.add(pelvis);
  const spineLower = new THREE.Group(); spineLower.name = 'spineLower'; spineLower.position.set(0, 0.08, 0); pelvis.add(spineLower);
  const chest = new THREE.Group(); chest.name = 'chest'; chest.position.set(0, 0.18, 0); spineLower.add(chest);
  const neck = new THREE.Group(); neck.name = 'neck'; neck.position.set(0, 0.29, 0); chest.add(neck);
  const head = new THREE.Group(); head.name = 'head'; head.position.set(0, 0.11, 0); neck.add(head);

  // Pelvis / Cargo waistband
  loftAnat(THREE, pelvis, cargoMat, [
    [-0.09, 0.184, 0.132],
    [0.01, 0.188, 0.136],
    [0.09, 0.172, 0.122],
  ], 24, true, false);
  // Belt trim + silver buckle
  loftAnat(THREE, pelvis, jacketBlack, [[0.035, 0.178, 0.128], [0.075, 0.178, 0.128]], 22, false, false);
  const bkl = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.038, 0.018), silverMat);
  bkl.position.set(0, 0.055, 0.132); pelvis.add(bkl);

  // Inner fitted matte-black crewneck T-shirt torso
  loftAnat(THREE, spineLower, teeMat, [
    [-0.02, 0.156, 0.112],
    [0.10, 0.164, 0.118],
    [0.20, 0.184, 0.124],
  ], 24, false, false);
  loftAnat(THREE, chest, teeMat, [
    [-0.02, 0.182, 0.122],
    [0.08, 0.204, 0.132, 0, 0.008],
    [0.20, 0.214, 0.124, 0, 0.004],
    [0.27, 0.164, 0.092],
    [0.30, 0.078, 0.070],
  ], 24, false, true);

  // Metallic silver curb chain resting naturally over collar/upper chest
  const chainLinks = 26;
  const linkGeo = new THREE.TorusGeometry(0.010, 0.0038, 6, 12);
  for (let i = 0; i < chainLinks; i++) {
    const t = (i / (chainLinks - 1)) - 0.5;
    const ang = t * Math.PI * 1.18;
    const lk = new THREE.Mesh(linkGeo, silverMat);
    lk.position.set(Math.sin(ang) * 0.098, 0.278 - Math.cos(ang) * 0.068, Math.cos(ang) * 0.092 + 0.034);
    lk.rotation.set(Math.PI * 0.36, ang, (i % 2) * 0.7);
    chest.add(lk);
  }

  // ===== OPEN LAYERED RED/BLACK TECHWEAR HOODIE JACKET =====
  // Outer back & side jacket shell (open at the front so black tee + chain show cleanly!)
  function addJacketShell(parent, yTop, yBot, rx, rz, openHalfAng) {
    const segsR = 28, segsY = 10;
    const pos = [], uv = [], idx = [];
    for (let iy = 0; iy <= segsY; iy++) {
      const t = iy / segsY;
      const y = yTop + (yBot - yTop) * t;
      const flare = 1 + 0.09 * Math.sin(t * Math.PI * 0.85) + 0.04 * t;
      for (let ix = 0; ix <= segsR; ix++) {
        // Angle sweeps around the back from +openHalfAng to 2*PI - openHalfAng
        const u = ix / segsR;
        const a = openHalfAng + u * (Math.PI * 2 - openHalfAng * 2);
        pos.push(Math.sin(a) * rx * flare, y, Math.cos(a) * rz * flare);
        uv.push(u, 1 - t);
      }
    }
    const stride = segsR + 1;
    for (let iy = 0; iy < segsY; iy++) {
      for (let ix = 0; ix < segsR; ix++) {
        const a = iy * stride + ix;
        idx.push(a, a + stride, a + 1, a + 1, a + stride, a + stride + 1);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, jacketPanelMat);
    m.castShadow = true; m.receiveShadow = true;
    parent.add(m);
  }
  addJacketShell(chest, 0.275, -0.225, 0.228, 0.148, 0.42);

  // Turned-out crimson-red collar lapels & metallic silver zipper teeth strips along both front edges
  for (const s of [-1, 1]) {
    // Open lapel fold
    const lapel = new THREE.Mesh(new THREE.BoxGeometry(0.056, 0.18, 0.018), jacketRed);
    lapel.position.set(s * 0.118, 0.195, 0.146);
    lapel.rotation.set(-0.22, -s * 0.45, -s * 0.24);
    lapel.castShadow = true;
    chest.add(lapel);
    // High stand-up collar side wall
    const colWall = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.095, 0.11), jacketBlack);
    colWall.position.set(s * 0.112, 0.305, 0.018);
    colWall.rotation.z = -s * 0.22;
    chest.add(colWall);
    // Silver zipper track running down open front edge
    const zip = new THREE.Mesh(new THREE.BoxGeometry(0.011, 0.48, 0.010), silverMat);
    zip.position.set(s * 0.096, 0.015, 0.156);
    zip.rotation.z = s * 0.03;
    chest.add(zip);
  }

  // Draped Hoodie resting cleanly BEHIND neck & upper back (never wrapping chin!)
  const hoodOuter = new THREE.Mesh(new THREE.TorusGeometry(0.112, 0.044, 12, 22, Math.PI * 1.0), jacketBlack);
  hoodOuter.position.set(0, 0.262, -0.105);
  hoodOuter.rotation.set(Math.PI * 0.44, 0, Math.PI * -0.02);
  hoodOuter.scale.set(1.06, 0.92, 0.78);
  hoodOuter.castShadow = true;
  chest.add(hoodOuter);
  const hoodInner = new THREE.Mesh(new THREE.TorusGeometry(0.095, 0.026, 10, 20, Math.PI * 0.96), jacketRed);
  hoodInner.position.set(0, 0.268, -0.095);
  hoodInner.rotation.set(Math.PI * 0.44, 0, 0);
  chest.add(hoodInner);

  // Compact Black Tactical Backpack + Right-Shoulder Strap & Silver Adjuster Buckle
  const pack = new THREE.Group();
  pack.position.set(0, 0.04, -0.195);
  chest.add(pack);
  const packBody = new THREE.Mesh(new THREE.BoxGeometry(0.27, 0.36, 0.12), packMat);
  packBody.castShadow = true;
  pack.add(packBody);
  const packPocket = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.18, 0.05), gunmetalMat);
  packPocket.position.set(0, -0.06, -0.075);
  pack.add(packPocket);
  // Right-shoulder backpack strap + silver buckle (visible from front just like reference art!)
  tube(THREE, chest, packMat, 0.020, [
    [-0.145, -0.16, 0.155],
    [-0.162, 0.10, 0.156],
    [-0.142, 0.292, 0.03],
    [-0.128, 0.16, -0.16],
    [-0.115, -0.14, -0.18],
  ], 14, 6);
  const strapBuckle = new THREE.Mesh(new THREE.BoxGeometry(0.046, 0.034, 0.018), silverMat);
  strapBuckle.position.set(-0.158, 0.125, 0.168);
  strapBuckle.rotation.z = -0.1;
  chest.add(strapBuckle);

  // ===== NECK, SCULPTED HEAD, BEARD, SCAR, MESSY CURLY HAIR & SUNGLASSES =====
  loftAnat(THREE, neck, skinMat, [
    [-0.02, 0.064, 0.064],
    [0.05, 0.059, 0.060],
    [0.11, 0.061, 0.062],
  ], 20, false, false);

  loftAnat(THREE, head, skinMat, [
    [-0.092, 0.034, 0.038, 0, 0.038],
    [-0.066, 0.060, 0.068, 0, 0.020],
    [-0.022, 0.074, 0.090, 0, 0.004],
    [0.026, 0.078, 0.102, 0, -0.002],
    [0.074, 0.075, 0.098, 0, -0.006],
    [0.110, 0.056, 0.076, 0, -0.008],
  ], 24, true, true);

  const jaw = new THREE.Group(); jaw.name = 'jaw'; jaw.position.set(0, -0.042, 0.062); head.add(jaw);
  ellipsoid(THREE, jaw, lipMat, 0, -0.004, 0.035, 0.022, 0.006, 0.008, 12);
  ellipsoid(THREE, head, lipMat, 0, -0.034, 0.098, 0.021, 0.005, 0.007, 12);

  // Trimmed jawline beard + clean mustache matching reference
  loftAnat(THREE, head, hairMat, [
    [-0.095, 0.036, 0.040, 0, 0.040],
    [-0.072, 0.062, 0.070, 0, 0.024, 0, 0.45],
    [-0.048, 0.074, 0.082, 0, 0.012, 0, 0.65],
  ], 22, true, false);
  tube(THREE, head, hairMat, 0.0075, [[-0.031, -0.031, 0.092], [0, -0.025, 0.100], [0.031, -0.031, 0.092]], 8, 6);

  // Nose, ears, small black ear stud & subtle right-cheek scar
  tube(THREE, head, skinMat, 0.0095, [[0, 0.040, 0.092], [0, 0.006, 0.115], [0, -0.011, 0.114]], 8, 6);
  ellipsoid(THREE, head, skinMat, 0, -0.013, 0.110, 0.014, 0.011, 0.014, 10);
  for (const s of [-1, 1]) ellipsoid(THREE, head, skinMat, s * 0.079, 0.006, 0, 0.011, 0.026, 0.016, 10);
  ellipsoid(THREE, head, gunmetalMat, -0.084, -0.010, 0.006, 0.005, 0.005, 0.005, 8);
  const scar = new THREE.Mesh(new THREE.BoxGeometry(0.024, 0.003, 0.004), scarMat);
  scar.position.set(-0.046, -0.002, 0.088); scar.rotation.set(0, -0.5, 0.42); head.add(scar);

  // Eyes, blinking eyelids & bold arched brows
  const eyeL = new THREE.Group(), eyeR = new THREE.Group();
  const eyelidL = ellipsoid(THREE, head, skinMat, -0.029, 0.024, 0.093, 0.013, 0.003, 0.007, 10);
  const eyelidR = ellipsoid(THREE, head, skinMat, 0.029, 0.024, 0.093, 0.013, 0.003, 0.007, 10);
  [[-1, eyeL], [1, eyeR]].forEach(([s, eg]) => {
    eg.position.set(s * 0.029, 0.015, 0.089); head.add(eg);
    ellipsoid(THREE, eg, eyeSclera, 0, 0, 0, 0.009, 0.0085, 0.007, 10);
    ellipsoid(THREE, eg, eyeIris, 0, 0, 0.005, 0.0055, 0.0055, 0.004, 10);
    tube(THREE, head, hairMat, 0.0058, [[s * 0.012, 0.036, 0.094], [s * 0.030, 0.043, 0.097], [s * 0.049, 0.035, 0.086]], 6, 5);
  });

  // Full voluminous messy wavy/curly jet-black hair INCLUDING back nape coverage!
  const crown = new THREE.Mesh(new THREE.SphereGeometry(0.096, 24, 18), hairMat);
  crown.position.set(0, 0.046, -0.016);
  crown.scale.set(0.98, 0.96, 1.16);
  head.add(crown);
  const nape = new THREE.Mesh(new THREE.SphereGeometry(0.082, 18, 14), hairMat);
  nape.position.set(0, -0.008, -0.046);
  nape.scale.set(0.96, 1.05, 0.88);
  head.add(nape);
  for (let i = 0; i < 42; i++) {
    const row = Math.floor(i / 14);
    const col = i % 14;
    const ang = (col / 13 - 0.5) * Math.PI * 1.95;
    const rBase = 0.086 - row * 0.010;
    const y0 = 0.032 + row * 0.024;
    const sx = Math.sin(ang) * rBase;
    const sz = Math.cos(ang) * rBase * 1.12 - 0.016;
    const curl = (i % 2 ? 1 : -1) * 0.022;
    tube(THREE, head, hairMat, 0.014 + (i % 3) * 0.003, [
      [sx * 0.82, y0 + 0.045, sz * 0.82],
      [sx + curl * 0.4, y0 + 0.026, sz + curl * 0.3],
      [sx * 1.16 - curl * 0.5, y0 - 0.018 - row * 0.005, sz * 1.10],
    ], 6, 5);
  }

  // Glossy black sunglasses pushed UP with brighter silver rims for clear contrast!
  const sgGroup = new THREE.Group();
  sgGroup.position.set(0, 0.106, 0.088);
  sgGroup.rotation.x = -0.46;
  head.add(sgGroup);
  for (const s of [-1, 1]) {
    const lens = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.032, 0.012), glassDarkMat);
    lens.position.set(s * 0.032, 0, 0.003);
    sgGroup.add(lens);
    const frame = new THREE.Mesh(new THREE.BoxGeometry(0.054, 0.038, 0.009), silverMat);
    frame.position.set(s * 0.032, 0, -0.002);
    sgGroup.add(frame);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.007, 0.007, 0.11), silverMat);
    arm.position.set(s * 0.058, 0.008, -0.055);
    sgGroup.add(arm);
  }
  const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.007, 0.009), silverMat);
  bridge.position.set(0, 0.006, 0.004);
  sgGroup.add(bridge);

  // ===== ARMS: Blouson jacket sleeves + crimson dragon emblem (right arm!) + black sports watch =====
  const shoulderL = new THREE.Group(), shoulderR = new THREE.Group();
  const upperArmL = new THREE.Group(), upperArmR = new THREE.Group();
  const forearmL = new THREE.Group(), forearmR = new THREE.Group();
  const handL = new THREE.Group(), handR = new THREE.Group();

  [
    [-1, shoulderL, upperArmL, forearmL, handL],
    [1, shoulderR, upperArmR, forearmR, handR],
  ].forEach(([s, sh, ua, fa, ha]) => {
    sh.position.set(s * 0.214, 0.215, 0); chest.add(sh);
    ua.position.set(0, 0, 0); sh.add(ua);
    // Rounded jacket shoulder + crimson accent strip
    ellipsoid(THREE, ua, jacketBlack, 0, -0.015, 0, 0.072, 0.068, 0.074, 16);
    ellipsoid(THREE, ua, jacketRed, s * 0.018, 0.022, 0, 0.054, 0.030, 0.064, 12);
    loftAnat(THREE, ua, jacketBlack, [
      [-0.27, 0.068, 0.070],
      [-0.14, 0.074, 0.076],
      [0.01, 0.068, 0.070],
    ], 20, false, true);

    // Coiled CRIMSON DRAGON graphic mounted seamlessly onto the RIGHT outer upper sleeve (viewer's left!)
    if (s < 0) {
      const drgGeo = new THREE.CylinderGeometry(0.077, 0.074, 0.22, 18, 1, true, -Math.PI * 0.92, Math.PI * 0.84);
      const drg = new THREE.Mesh(drgGeo, dragonPatchMat);
      drg.position.set(0, -0.125, 0);
      drg.rotation.y = Math.PI * 0.02;
      ua.add(drg);
    }

    fa.position.set(0, -0.27, 0); ua.add(fa);
    // Blouson forearm sleeve tapering to red/black ribbed cuff
    loftAnat(THREE, fa, jacketBlack, [
      [-0.21, 0.054, 0.056],
      [-0.10, 0.066, 0.068],
      [0.01, 0.066, 0.068],
    ], 18, true, true);
    loftAnat(THREE, fa, jacketRed, [
      [-0.225, 0.046, 0.048],
      [-0.195, 0.052, 0.054],
    ], 18, false, false);
    // Exposed wrist
    loftAnat(THREE, fa, skinMat, [
      [-0.255, 0.029, 0.027],
      [-0.215, 0.036, 0.035],
    ], 14, true, false);

    // Matte-black sports watch on RIGHT wrist (viewer's left)
    if (s < 0) {
      const wBand = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.018, 16), gunmetalMat);
      wBand.position.y = -0.232; fa.add(wBand);
      const wFace = new THREE.Mesh(new THREE.CylinderGeometry(0.020, 0.020, 0.012, 16).rotateZ(Math.PI / 2), glassDarkMat);
      wFace.position.set(-0.033, -0.232, 0); fa.add(wFace);
      const wBezel = new THREE.Mesh(new THREE.TorusGeometry(0.020, 0.003, 6, 16).rotateY(Math.PI / 2), silverMat);
      wBezel.position.set(-0.038, -0.232, 0); fa.add(wBezel);
    }

    ha.position.set(0, -0.25, 0); fa.add(ha);
    ellipsoid(THREE, ha, skinMat, 0, -0.028, 0.004, 0.021, 0.044, 0.037, 12);
    tube(THREE, ha, skinMat, 0.0075, [[0, -0.020, 0.030], [0, -0.052, 0.042], [0, -0.068, 0.044]], 5, 5);
    for (let f = 0; f < 4; f++) {
      const fz = -0.018 + f * 0.013;
      const fl = [0.040, 0.048, 0.044, 0.035][f];
      tube(THREE, ha, skinMat, 0.006, [[0, -0.060, fz], [-s * 0.006, -0.060 - fl * 0.55, fz], [-s * 0.010, -0.060 - fl, fz]], 4, 4);
    }
  });

  // ===== LEGS: Baggy Tactical Cargo Pants + 3D Pockets + Swaying Red Straps + Red/White High-Top Sneakers =====
  const thighL = new THREE.Group(), thighR = new THREE.Group();
  const shinL = new THREE.Group(), shinR = new THREE.Group();
  const footL = new THREE.Group(), footR = new THREE.Group();
  const secondaryStraps = [];

  [
    [-1, thighL, shinL, footL],
    [1, thighR, shinR, footR],
  ].forEach(([s, th, sh, ft]) => {
    th.position.set(s * 0.102, -0.02, 0); pelvis.add(th);
    // Baggy relaxed upper cargo leg
    loftAnat(THREE, th, cargoMat, [
      [-0.44, 0.088, 0.092],
      [-0.22, 0.104, 0.108],
      [0.03, 0.098, 0.104],
    ], 20, false, false);

    // Oversized 3D box cargo pocket + crimson flap + silver buckle + dangling red tactical strap!
    const pkt = new THREE.Mesh(new THREE.BoxGeometry(0.056, 0.21, 0.145), jacketBlack);
    pkt.position.set(s * 0.104, -0.22, 0.012);
    pkt.castShadow = true;
    th.add(pkt);
    const flap = new THREE.Mesh(new THREE.BoxGeometry(0.062, 0.052, 0.152), jacketRed);
    flap.position.set(s * 0.106, -0.118, 0.012);
    th.add(flap);
    const pBkl = new THREE.Mesh(new THREE.BoxGeometry(0.016, 0.032, 0.036), silverMat);
    pBkl.position.set(s * 0.135, -0.18, 0.012);
    th.add(pBkl);
    // Swaying red tactical strap pivot
    const strapPiv = new THREE.Group();
    strapPiv.position.set(s * 0.132, -0.145, 0.012);
    th.add(strapPiv);
    const strapMesh = new THREE.Mesh(new THREE.BoxGeometry(0.010, 0.28, 0.030), strapRedMat);
    strapMesh.position.set(0, -0.14, 0);
    strapPiv.add(strapMesh);
    const sClip = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.034, 0.036), gunmetalMat);
    sClip.position.set(0, -0.26, 0);
    strapPiv.add(sClip);
    secondaryStraps.push(strapPiv);

    // Lower cargo leg with seamless matte-black knee cap + stacked ankle bunching right over sneakers
    sh.position.set(0, -0.44, 0); th.add(sh);
    ellipsoid(THREE, sh, jacketBlack, 0, 0, 0, 0.088, 0.088, 0.090, 14);
    loftAnat(THREE, sh, cargoMat, [
      [-0.37, 0.072, 0.076],
      [-0.28, 0.088, 0.092], // slight stacked bunching crease
      [-0.14, 0.082, 0.086],
      [0.02, 0.086, 0.090],
    ], 20, true, false);
    // Subtle crimson ankle piping
    loftAnat(THREE, sh, jacketRed, [[-0.34, 0.078, 0.082], [-0.31, 0.081, 0.085]], 18, false, false);

    // Iconic Sculpted RED / WHITE / BLACK High-Top Sneaker
    ft.position.set(0, -0.40, 0); sh.add(ft);
    const shoeGrp = new THREE.Group();
    shoeGrp.position.set(0, -0.01, 0.038);
    ft.add(shoeGrp);
    // Crimson rubber outsole
    const outsole = new THREE.Mesh(new THREE.BoxGeometry(0.104, 0.016, 0.258), outsoleMat);
    outsole.position.set(0, -0.062, 0.004); shoeGrp.add(outsole);
    // Crisp flat white midsole
    const midsole = new THREE.Mesh(new THREE.BoxGeometry(0.102, 0.028, 0.254), whiteMat);
    midsole.position.set(0, -0.042, 0.004); shoeGrp.add(midsole);
    // White leather quarter panel
    const upper = new THREE.Mesh(new THREE.BoxGeometry(0.094, 0.072, 0.220), whiteMat);
    upper.position.set(0, 0.004, -0.006); shoeGrp.add(upper);
    // Crimson red toe cap overlay
    const toeCap = new THREE.Mesh(new THREE.BoxGeometry(0.098, 0.042, 0.086), redLeatherMat);
    toeCap.position.set(0, -0.008, 0.076); shoeGrp.add(toeCap);
    // Crimson red heel counter & high-top ankle collar
    const heel = new THREE.Mesh(new THREE.BoxGeometry(0.098, 0.118, 0.084), redLeatherMat);
    heel.position.set(0, 0.028, -0.078); shoeGrp.add(heel);
    const collar = new THREE.Mesh(new THREE.BoxGeometry(0.096, 0.046, 0.118), redLeatherMat);
    collar.position.set(0, 0.068, -0.042); shoeGrp.add(collar);
    // Bold crisp black angled sport stripe on both sides
    for (const xs of [-1, 1]) {
      const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.022, 0.125), jacketBlack);
      stripe.position.set(xs * 0.048, 0.008, 0.004);
      stripe.rotation.x = 0.22;
      shoeGrp.add(stripe);
    }
    // Black tongue & crisscrossed laces
    const tongue = new THREE.Mesh(new THREE.BoxGeometry(0.062, 0.078, 0.018), jacketBlack);
    tongue.position.set(0, 0.048, 0.022); tongue.rotation.x = -0.3; shoeGrp.add(tongue);
    for (let l = 0; l < 4; l++) {
      const lace = new THREE.Mesh(new THREE.BoxGeometry(0.068, 0.008, 0.012), jacketBlack);
      lace.position.set(0, 0.020 + l * 0.015, 0.056 - l * 0.016);
      shoeGrp.add(lace);
    }
  });

  const skeletonHelperGroup = new THREE.Group();
  skeletonHelperGroup.visible = false;
  root.add(skeletonHelperGroup);

  const joints = {
    root, pelvis, spineLower, chest, neck, head, jaw, eyeL, eyeR, eyelidL, eyelidR,
    shoulderL, shoulderR, upperArmL, upperArmR, forearmL, forearmR, handL, handR,
    thighL, thighR, shinL, shinR, footL, footR,
  };

  return {
    id: def.id,
    def,
    root,
    joints,
    cloth: null,
    secondaryChain: null,
    secondaryStraps,
    cane: null,
    skeletonHelperGroup,
    thighLen: 0.44 * scale,
    shinLen: 0.40 * scale,
    footOffset: 0.07 * scale,
    basePelvisY: 0.92,
    scale,
  };
}

export function createKeralaCharacter(THREE, archetypeId = 'sera_hero', opts = {}) {
  const def = KERALA_ARCHETYPES.find(a => a.id === archetypeId) || KERALA_ARCHETYPES[0];
  if (def.id === 'sera_hero') return buildHeroSera(THREE, def);
  const tex = createKeralaTextures(THREE);
  const d = getBuildDims(def.build);
  const isFemale = def.build.startsWith('female');
  const scale = def.height / 1.78;

  // Materials
  const skinMat = makeSkinMaterial(THREE, opts.skin ?? def.skin);
  const hairCol = (def.id === 'chacko_elder' || def.id === 'achayan') ? 0xbec0c4 : def.id === 'raghavan' ? 0x4b4642 : 0x110d0b;
  const hairMat = new THREE.MeshStandardMaterial({ color: hairCol, roughness: 0.42, metalness: 0.08 });
  const eyeSclera = new THREE.MeshStandardMaterial({ color: 0xf4f0ea, roughness: 0.25 });
  const eyeIris = new THREE.MeshStandardMaterial({ color: 0x1b120c, roughness: 0.06, metalness: 0.1 });
  const lipMat = new THREE.MeshStandardMaterial({ color: isFemale ? 0x823730 : 0x6b3a2b, roughness: 0.48 });
  const leatherDark = new THREE.MeshStandardMaterial({ color: 0x18130f, roughness: 0.32, metalness: 0.15 });
  const leatherBoot = new THREE.MeshStandardMaterial({ color: 0x111113, roughness: 0.22, metalness: 0.25 });
  const brassMat = new THREE.MeshStandardMaterial({ color: 0xdcb44e, roughness: 0.24, metalness: 0.88 });
  const goldMat = new THREE.MeshStandardMaterial({ color: 0xe3b43c, roughness: 0.2, metalness: 0.92 });
  const navyMat = new THREE.MeshStandardMaterial({ color: 0x152548, roughness: 0.65, normalMap: tex.twillNormal, normalScale: new THREE.Vector2(0.25, 0.25) });
  const redEpMat = new THREE.MeshStandardMaterial({ color: 0x9c1e1b, roughness: 0.55 });
  const jasmineMat = new THREE.MeshStandardMaterial({ color: 0xfaf7eb, roughness: 0.78 });
  const shadesMat = new THREE.MeshStandardMaterial({ color: 0x0b0e12, roughness: 0.08, metalness: 0.92 });

  const makeCloth = (col, map = null, norm = tex.clothFoldNormal, rough = 0.76, metal = 0.02) =>
    new THREE.MeshStandardMaterial({ color: col, map, normalMap: norm, normalScale: new THREE.Vector2(0.45, 0.45), roughness: rough, metalness: metal });

  // Archetype-specific outfits
  let shirtMat, lowerMat, shoeMat = leatherDark, hasSkirt = false, skirtYBot = 0.14, vestMat = null;
  if (def.id === 'achayan') {
    shirtMat = makeCloth(0xede7dc, null, tex.clothFoldNormal, 0.76);
    lowerMat = makeCloth(0xffffff, tex.kasavu, tex.clothFoldNormal, 0.74, 0.04);
    hasSkirt = true; skirtYBot = 0.11;
  } else if (def.id === 'kannan') {
    shirtMat = makeCloth(0x282b2e, null, tex.clothFoldNormal, 0.76);
    lowerMat = makeCloth(0xffffff, tex.kannanMundu, tex.clothFoldNormal, 0.78);
    hasSkirt = true; skirtYBot = 0.34;
  } else if (def.id === 'akhil') {
    shirtMat = makeCloth(0xffffff, tex.akhilStriped, tex.clothFoldNormal, 0.74);
    lowerMat = makeCloth(0x3a4332, null, tex.twillNormal, 0.80);
    shoeMat = new THREE.MeshStandardMaterial({ color: 0xbfc2c4, roughness: 0.65 });
  } else if (def.id === 'devika') {
    shirtMat = makeCloth(0xffffff, tex.devikaKurti, tex.clothFoldNormal, 0.68);
    lowerMat = makeCloth(0xe3d6be, null, tex.clothFoldNormal, 0.74);
  } else if (def.id === 'raghavan') {
    shirtMat = makeCloth(0x3e454a, null, tex.clothFoldNormal, 0.82);
    lowerMat = makeCloth(0xffffff, tex.lungiBlue, tex.clothFoldNormal, 0.80);
    hasSkirt = true; skirtYBot = 0.34;
  } else if (def.id === 'latha_teacher') {
    shirtMat = makeCloth(0x164a2e, null, tex.clothFoldNormal, 0.56);
    lowerMat = makeCloth(0xffffff, tex.kasavu, tex.clothFoldNormal, 0.62, 0.10);
    hasSkirt = true; skirtYBot = 0.07;
  } else if (def.id === 'jithu') {
    shirtMat = makeCloth(0xffffff, tex.jithuJersey, tex.fabricNormal, 0.58);
    lowerMat = makeCloth(0xffffff, tex.kasavu, tex.clothFoldNormal, 0.74, 0.04);
    hasSkirt = true; skirtYBot = 0.34;
  } else if (def.id === 'sajeev') {
    shirtMat = makeCloth(0x9a8356, tex.policeKhaki, tex.twillNormal, 0.74);
    lowerMat = makeCloth(0x7c6844, tex.policeKhaki, tex.twillNormal, 0.78);
  } else if (def.id === 'arjun_kochi') {
    shirtMat = makeCloth(0x202d38, null, tex.fabricNormal, 0.74);
    lowerMat = makeCloth(0xffffff, tex.kasavu, tex.fabricNormal, 0.72, 0.04);
    hasSkirt = true; skirtYBot = 0.13;
  } else if (def.id === 'si_rajesh') {
    shirtMat = makeCloth(0xffffff, tex.policeKhaki, tex.twillNormal, 0.68);
    lowerMat = makeCloth(0x8a7349, tex.policeKhaki, tex.twillNormal, 0.72);
    shoeMat = leatherBoot;
  } else if (def.id === 'constable_vineeth') {
    shirtMat = makeCloth(0xeef1f3, null, tex.twillNormal, 0.66);
    vestMat = new THREE.MeshStandardMaterial({ map: tex.trafficVest, roughness: 0.48, metalness: 0.15 });
    lowerMat = navyMat;
    shoeMat = leatherBoot;
  } else if (def.id === 'maya_chechi') {
    shirtMat = makeCloth(0x6e1a22, null, tex.fabricNormal, 0.52);
    lowerMat = makeCloth(0xffffff, tex.kasavu, tex.fabricNormal, 0.64, 0.08);
    hasSkirt = true; skirtYBot = 0.07;
  } else if (def.id === 'anjali_student') {
    shirtMat = makeCloth(0xffffff, tex.sareePeacock, tex.fabricNormal, 0.62);
    lowerMat = makeCloth(0xe6b84c, null, tex.fabricNormal, 0.68);
    hasSkirt = false;
  } else if (def.id === 'suresh_auto') {
    shirtMat = makeCloth(0xb29a6c, null, tex.twillNormal, 0.72);
    lowerMat = makeCloth(0xffffff, tex.lungiBlue, tex.fabricNormal, 0.76);
    hasSkirt = true; skirtYBot = 0.34; // Authentic knee-folded auto-driver lungi
  } else if (def.id === 'leela_chai') {
    shirtMat = makeCloth(0x7c2d1b, null, tex.fabricNormal, 0.68);
    lowerMat = makeCloth(0xffffff, tex.sareeTerracotta, tex.fabricNormal, 0.66, 0.05);
    hasSkirt = true; skirtYBot = 0.09;
  } else if (def.id === 'kuttan_boatman') {
    shirtMat = makeCloth(0xffffff, tex.stripedCoastal, tex.fabricNormal, 0.78);
    lowerMat = makeCloth(0xffffff, tex.lungiMaroon, tex.fabricNormal, 0.80);
    hasSkirt = true; skirtYBot = 0.36; // Folded fisherman lungi
  } else if (def.id === 'shaji_syndicate') {
    shirtMat = makeCloth(0xffffff, tex.streetPrint, tex.fabricNormal, 0.68);
    lowerMat = makeCloth(0xffffff, tex.denim, tex.twillNormal, 0.82);
    shoeMat = leatherBoot;
  } else {
    // chacko_elder
    shirtMat = makeCloth(0xf2efe8, null, tex.fabricNormal, 0.74);
    lowerMat = makeCloth(0xffffff, tex.kasavu, tex.fabricNormal, 0.72, 0.05);
    hasSkirt = true; skirtYBot = 0.12;
  }

  // ===== 22-JOINT SKELETAL HIERARCHY =====
  const root = new THREE.Group();
  root.name = `char_${def.id}`;
  root.scale.setScalar(scale);

  const pelvis = new THREE.Group(); pelvis.name = 'pelvis'; pelvis.position.set(0, 0.92, 0); root.add(pelvis);
  const spineLower = new THREE.Group(); spineLower.name = 'spineLower'; spineLower.position.set(0, 0.08, 0); pelvis.add(spineLower);
  const chest = new THREE.Group(); chest.name = 'chest'; chest.position.set(0, 0.18, 0); spineLower.add(chest);
  const neck = new THREE.Group(); neck.name = 'neck'; neck.position.set(0, 0.28, 0); chest.add(neck);
  const head = new THREE.Group(); head.name = 'head'; head.position.set(0, 0.11, 0); neck.add(head);

  // Pelvis mesh
  loftAnat(THREE, pelvis, hasSkirt ? lowerMat : lowerMat, [
    [-0.08, d.hipW * 0.92, 0.118],
    [0.01, d.hipW * 1.02, 0.126],
    [0.09, d.waistW * 1.02, 0.112],
  ], 22, true, false);

  // Lower spine + waist taper
  loftAnat(THREE, spineLower, shirtMat, [
    [-0.02, d.waistW * 0.98, 0.108],
    [0.10, d.waistW * 1.03, 0.114],
    [0.20, d.chestW * 0.90, d.chestD * 0.94],
  ], 22, false, false);

  // Chest / torso with organic pectoral/bust contour & collar
  const chestRings = [
    [-0.02, d.chestW * 0.88, d.chestD * 0.92],
    [0.08, d.chestW * 0.98, d.bust ? d.chestD * 1.14 : d.chestD * 1.06, 0, d.bust ? 0.016 : 0.008],
    [0.19, d.chestW * 1.04, d.chestD * 0.98, 0, 0.004],
    [0.26, d.shoulder * 0.84, 0.088],
    [0.30, 0.076, 0.068],
  ];
  loftAnat(THREE, chest, shirtMat, chestRings, 24, false, true);
  // Shirt collar ring
  loftAnat(THREE, chest, shirtMat, [[0.275, 0.078, 0.070], [0.308, 0.084, 0.076]], 20, false, false);

  // Traffic Police high-vis vest layer
  if (vestMat) {
    loftAnat(THREE, chest, vestMat, [
      [-0.06, d.waistW * 1.08, d.chestD * 1.02],
      [0.10, d.chestW * 1.04, d.chestD * 1.12],
      [0.23, d.chestW * 1.02, d.chestD * 1.02],
    ], 22, false, false);
  }

  // Churidar / kurta longer hem for Anjali & Devika
  if (def.id === 'anjali_student' || def.id === 'devika') {
    loftAnat(THREE, pelvis, shirtMat, [
      [-0.24, d.hipW * 1.24, 0.148],
      [-0.04, d.hipW * 1.08, 0.128],
      [0.10, d.waistW * 1.02, 0.114],
    ], 24, false, false);
  }

  // ===== Signature Props for the 8-Character Kerala Cast =====
  if (def.id === 'achayan') {
    // Gold-bordered white thorthu towel draped over right shoulder
    tube(THREE, chest, makeCloth(0xf4efe4), 0.036, [[-0.14, -0.08, 0.125], [-0.14, 0.25, 0.04], [-0.14, 0.25, -0.04], [-0.14, -0.10, -0.13]], 12, 8);
  } else if (def.id === 'akhil') {
    // Black wireless headphones around neck + olive cargo pockets + dark backpack
    const hp = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.015, 8, 20).rotateX(Math.PI * 0.45), new THREE.MeshStandardMaterial({ color: 0x16181c, roughness: 0.35 }));
    hp.position.set(0, 0.285, 0.015); chest.add(hp);
    for (const s of [-1, 1]) ellipsoid(THREE, chest, new THREE.MeshStandardMaterial({ color: 0x1c1e22, roughness: 0.3 }), s * 0.095, 0.265, 0.055, 0.022, 0.034, 0.032, 10);
    const abag = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.34, 0.11), new THREE.MeshStandardMaterial({ color: 0x202322, roughness: 0.78 }));
    abag.position.set(0, 0.06, -0.17); chest.add(abag);
    for (const s of [-1, 1]) tube(THREE, chest, new THREE.MeshStandardMaterial({ color: 0x202322 }), 0.016, [[s * 0.14, -0.12, 0.12], [s * 0.14, 0.26, 0.02], [s * 0.12, 0.08, -0.15]], 10, 6);
  } else if (def.id === 'devika') {
    // Blue college ID lanyard + backpack straps + grey notebook
    tube(THREE, chest, new THREE.MeshStandardMaterial({ color: 0x234e8c }), 0.008, [[-0.08, 0.28, 0.03], [0, 0.08, 0.142], [0.08, 0.28, 0.03]], 12, 6);
    const card = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.075, 0.008), new THREE.MeshStandardMaterial({ color: 0xf4f6f8 }));
    card.position.set(0, 0.04, 0.145); chest.add(card);
    const dbag = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.32, 0.10), new THREE.MeshStandardMaterial({ color: 0x1e2228, roughness: 0.78 }));
    dbag.position.set(0, 0.04, -0.16); chest.add(dbag);
    const book = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.23, 0.028), new THREE.MeshStandardMaterial({ color: 0x4b4e54, roughness: 0.7 }));
    book.position.set(0.12, -0.02, 0.18); book.rotation.set(0.35, -0.25, 0.18); chest.add(book);
  } else if (def.id === 'raghavan') {
    // Salmon-pink plaid turban + draped fishing net with orange-tan cork floats over right shoulder!
    const turb = new THREE.Mesh(new THREE.TorusGeometry(0.092, 0.032, 10, 22).rotateX(Math.PI / 2), makeCloth(0xc97b74));
    turb.position.set(0, 0.072, -0.006); head.add(turb);
    const netMat = new THREE.MeshStandardMaterial({ map: tex.raghavanNet, transparent: true, alphaTest: 0.12, side: THREE.DoubleSide, roughness: 0.88 });
    const netGrp = new THREE.Group(); netGrp.position.set(-0.20, 0.24, 0.02); chest.add(netGrp);
    const netTube = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.135, 0.78, 12, 4, true), netMat);
    netTube.position.set(-0.02, -0.34, 0.04); netTube.rotation.z = 0.16; netGrp.add(netTube);
    const corkMat = new THREE.MeshStandardMaterial({ color: 0xc2704a, roughness: 0.85 });
    for (let c = 0; c < 6; c++) {
      ellipsoid(THREE, netGrp, corkMat, -0.06 + (c % 2) * 0.08, -0.14 - c * 0.095, 0.09 + (c % 3) * 0.02, 0.026, 0.022, 0.026, 8);
    }
  } else if (def.id === 'sajeev') {
    // Auto-driver pocket pen + brown/red striped thorthu towel over right shoulder
    const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.085, 6), new THREE.MeshStandardMaterial({ color: 0x162447 }));
    pen.position.set(0.095, 0.155, 0.132); chest.add(pen);
    tube(THREE, chest, makeCloth(0x7c4832), 0.036, [[-0.14, -0.06, 0.132], [-0.14, 0.25, 0.04], [-0.14, 0.25, -0.04], [-0.14, -0.12, -0.13]], 12, 8);
  } else if (def.id === 'latha_teacher') {
    // Gold necklace chain
    const gn = new THREE.Mesh(new THREE.TorusGeometry(0.082, 0.0045, 6, 18).rotateX(Math.PI * 0.42), goldMat);
    gn.position.set(0, 0.252, 0.045); chest.add(gn);
  }
  if (def.id === 'achayan' || def.id === 'kannan') {
    // Full mature South Indian beard + mustache
    loftAnat(THREE, head, hairMat, [
      [-0.096, 0.038, 0.042, 0, 0.042],
      [-0.070, 0.064, 0.072, 0, 0.024, 0, 0.45],
      [-0.042, 0.076, 0.084, 0, 0.012, 0, 0.65],
    ], 22, true, false);
  } else if (def.id === 'raghavan' || def.id === 'akhil' || def.id === 'jithu') {
    loftAnat(THREE, head, hairMat, [
      [-0.092, 0.034, 0.038, 0, 0.040],
      [-0.068, 0.060, 0.068, 0, 0.022, 0, 0.45],
      [-0.046, 0.073, 0.078, 0, 0.012, 0, 0.65],
    ], 20, true, false);
  }

  // Neck
  loftAnat(THREE, neck, skinMat, [
    [-0.02, 0.060, 0.060],
    [0.05, 0.056, 0.058],
    [0.11, 0.058, 0.060],
  ], 18, false, false);

  // ===== SCULPTED SOUTH INDIAN HEAD, EYES, EYELIDS & JAW =====
  loftAnat(THREE, head, skinMat, [
    [-0.088, 0.032, 0.036, 0, 0.036],
    [-0.062, 0.058, 0.066, 0, 0.018],
    [-0.020, 0.072, 0.088, 0, 0.004],
    [0.026, 0.076, 0.100, 0, -0.002],
    [0.072, 0.074, 0.098, 0, -0.006],
    [0.108, 0.055, 0.076, 0, -0.008],
  ], 24, true, true);

  const jaw = new THREE.Group(); jaw.name = 'jaw'; jaw.position.set(0, -0.042, 0.062); head.add(jaw);
  ellipsoid(THREE, jaw, lipMat, 0, -0.004, 0.034, 0.022, 0.006, 0.008, 12);
  ellipsoid(THREE, head, lipMat, 0, -0.034, 0.097, 0.021, 0.005, 0.007, 12);

  // Sculpted nose & ears
  tube(THREE, head, skinMat, 0.009, [[0, 0.038, 0.090], [0, 0.004, 0.112], [0, -0.012, 0.112]], 8, 6);
  ellipsoid(THREE, head, skinMat, 0, -0.014, 0.108, 0.014, 0.011, 0.014, 10);
  for (const s of [-1, 1]) {
    ellipsoid(THREE, head, skinMat, s * 0.078, 0.004, 0, 0.011, 0.026, 0.015, 10);
  }

  // Eyes + blinking eyelids + arched eyebrows
  const eyeL = new THREE.Group(), eyeR = new THREE.Group();
  const eyelidL = ellipsoid(THREE, head, skinMat, -0.028, 0.024, 0.092, 0.013, 0.003, 0.007, 10);
  const eyelidR = ellipsoid(THREE, head, skinMat, 0.028, 0.024, 0.092, 0.013, 0.003, 0.007, 10);
  [[-1, eyeL], [1, eyeR]].forEach(([s, eg]) => {
    eg.position.set(s * 0.028, 0.015, 0.088); head.add(eg);
    ellipsoid(THREE, eg, eyeSclera, 0, 0, 0, 0.009, 0.0085, 0.007, 10);
    ellipsoid(THREE, eg, eyeIris, 0, 0, 0.005, 0.0055, 0.0055, 0.004, 10);
    tube(THREE, head, hairMat, 0.004, [[s * 0.014, 0.036, 0.091], [s * 0.029, 0.040, 0.093], [s * 0.045, 0.033, 0.085]], 6, 5);
  });

  // Hair cap — full rounded natural South Indian crown (no temple gaps or floating side horns)
  const hairCrown = new THREE.Mesh(new THREE.SphereGeometry(0.088, 22, 16, 0, Math.PI * 2, 0, Math.PI * 0.56), hairMat);
  hairCrown.position.set(0, 0.036, -0.008);
  hairCrown.scale.set(0.96, 1.06, 1.18);
  hairCrown.rotation.x = -0.26;
  head.add(hairCrown);
  loftAnat(THREE, head, hairMat, [
    [-0.032, 0.072, 0.076, 0, -0.036],
    [0.018, 0.081, 0.098, 0, -0.020],
    [0.068, 0.079, 0.096, 0, -0.012],
    [0.106, 0.056, 0.072, 0, -0.008],
  ], 24, false, true);

  // Authentic hair, facial hair, headgear & jewelry per archetype
  let secondaryChain = null;
  let cane = null;
  if (isFemale && def.id !== 'anjali_student') {
    // Low Malayali kondai bun + white jasmine (mullappoo) garland + bindi + gold jhumkas
    ellipsoid(THREE, head, hairMat, 0, 0.012, -0.106, 0.058, 0.056, 0.056, 14);
    for (let k = 0; k < 9; k++) {
      const a = (k / 8 - 0.5) * Math.PI * 1.15;
      ellipsoid(THREE, head, jasmineMat, Math.sin(a) * 0.058, 0.042 - Math.abs(k - 4) * 0.004, -0.096 - Math.cos(a) * 0.016, 0.013, 0.013, 0.012, 8);
    }
    ellipsoid(THREE, head, new THREE.MeshStandardMaterial({ color: 0xb91d1a }), 0, 0.028, 0.098, 0.007, 0.007, 0.003, 8);
    for (const s of [-1, 1]) ellipsoid(THREE, head, goldMat, s * 0.080, -0.026, 0.004, 0.010, 0.014, 0.010, 10);
  } else if (def.id === 'anjali_student') {
    // Long dark braid pendulum + ribbon
    const braid = new THREE.Group(); braid.position.set(0, 0.01, -0.088); head.add(braid);
    tube(THREE, braid, hairMat, 0.026, [[0, 0, 0], [0, -0.16, -0.03], [0, -0.34, -0.02], [0, -0.46, 0.0]], 12, 8);
    ellipsoid(THREE, braid, new THREE.MeshStandardMaterial({ color: 0xf4b62b }), 0, -0.42, -0.005, 0.028, 0.014, 0.018, 8);
    secondaryChain = braid;
    ellipsoid(THREE, head, new THREE.MeshStandardMaterial({ color: 0xb91d1a }), 0, 0.028, 0.098, 0.0055, 0.0055, 0.003, 8);
  } else if (def.id === 'si_rajesh' || def.id === 'constable_vineeth') {
    // Authentic Kerala Police / Traffic Police peaked cap
    const isTraffic = def.id === 'constable_vineeth';
    const capTopMat = isTraffic ? makeCloth(0xf0f2f4) : shirtMat;
    const capBandMat = isTraffic ? navyMat : navyMat;
    const cap = new THREE.Group(); cap.position.set(0, 0.098, 0.004); head.add(cap);
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.096, 0.084, 0.044, 24), capTopMat);
    crown.position.y = 0.026; cap.add(crown);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.084, 0.022, 24), capBandMat);
    band.position.y = 0.003; cap.add(band);
    const braid = new THREE.Mesh(new THREE.TorusGeometry(0.084, 0.0045, 8, 24).rotateX(Math.PI / 2), goldMat);
    braid.position.y = 0.006; cap.add(braid);
    const visor = new THREE.Mesh(new THREE.CylinderGeometry(0.090, 0.094, 0.008, 20, 1, false, -Math.PI * 0.38, Math.PI * 0.76), leatherBoot);
    visor.position.set(0, -0.006, 0.040); visor.rotation.x = 0.16; cap.add(visor);
    ellipsoid(THREE, cap, brassMat, 0, 0.024, 0.086, 0.015, 0.016, 0.008, 10);
    // Mustache
    tube(THREE, head, hairMat, 0.0085, [[-0.032, -0.032, 0.090], [0, -0.026, 0.098], [0.032, -0.032, 0.090]], 8, 6);
    if (!isTraffic) {
      // Aviator sunglasses
      for (const s of [-1, 1]) ellipsoid(THREE, head, shadesMat, s * 0.029, 0.014, 0.093, 0.022, 0.014, 0.008, 12);
      const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.028, 0.004, 0.004), brassMat);
      bridge.position.set(0, 0.020, 0.096); head.add(bridge);
    }
  } else {
    // South Indian wavy locks tucked flush along the crown & hairline
    for (let j = 0; j < 14; j++) {
      const a = ((j / 13) - 0.5) * Math.PI * 1.1;
      tube(THREE, head, hairMat, 0.011, [
        [Math.sin(a) * 0.068, 0.082, -Math.cos(a) * 0.068],
        [Math.sin(a) * 0.062, 0.114, -Math.cos(a) * 0.024],
        [Math.sin(a) * 0.048, 0.108, 0.048],
      ], 6, 5);
    }
    tube(THREE, head, hairMat, 0.0075, [[-0.030, -0.032, 0.090], [0, -0.028, 0.097], [0.030, -0.032, 0.090]], 8, 6);
    if (def.id === 'arjun_kochi' || def.id === 'shaji_syndicate') {
      loftAnat(THREE, head, hairMat, [
        [-0.092, 0.034, 0.038, 0, 0.038],
        [-0.068, 0.060, 0.068, 0, 0.022],
        [-0.040, 0.073, 0.080, 0, 0.010, 0, 0.35],
      ], 20, true, false);
    }
    if (def.id === 'shaji_syndicate') {
      for (const s of [-1, 1]) ellipsoid(THREE, head, shadesMat, s * 0.029, 0.014, 0.093, 0.023, 0.013, 0.007, 10);
      // Heavy gold chain
      const ch = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.009, 8, 20).rotateX(Math.PI * 0.42), goldMat);
      ch.position.set(0, 0.255, 0.048); chest.add(ch);
    }
    if (def.id === 'kuttan_boatman') {
      // Knotted white thorthu headband
      const hb = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.013, 8, 24).rotateX(Math.PI / 2), makeCloth(0xebe6d8));
      hb.position.set(0, 0.068, -0.004); head.add(hb);
    }
    if (def.id === 'chacko_elder') {
      // Gold-rimmed spectacles
      for (const s of [-1, 1]) {
        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.0022, 6, 16), goldMat);
        rim.position.set(s * 0.028, 0.015, 0.096); head.add(rim);
      }
      const br = new THREE.Mesh(new THREE.BoxGeometry(0.020, 0.0025, 0.003), goldMat);
      br.position.set(0, 0.015, 0.097); head.add(br);
    }
  }

  // Authentic Police uniform hardware (Sam Browne belt, pockets, epaulettes, rank stars, baton holster)
  if (def.id === 'si_rajesh') {
    loftAnat(THREE, spineLower, leatherDark, [[-0.025, d.waistW * 1.07, 0.122], [0.035, d.waistW * 1.07, 0.122]], 22, false, false);
    const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.056, 0.048, 0.020), brassMat);
    buckle.position.set(0, 0.005, 0.126); spineLower.add(buckle);
    tube(THREE, chest, leatherDark, 0.015, [[-0.14, -0.22, 0.150], [-0.04, 0.04, 0.168], [0.12, 0.25, 0.098], [0.14, 0.04, -0.148], [0.08, -0.22, -0.144]], 14, 6);
    for (const s of [-1, 1]) {
      const pocket = new THREE.Mesh(new THREE.BoxGeometry(0.090, 0.062, 0.020), lowerMat);
      pocket.position.set(s * 0.086, 0.125, 0.128); chest.add(pocket);
      const ep = new THREE.Mesh(new THREE.BoxGeometry(0.096, 0.018, 0.054), navyMat);
      ep.position.set(s * 0.165, 0.256, 0); chest.add(ep);
      const rStripe = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.020, 0.058), redEpMat);
      rStripe.position.set(s * 0.200, 0.258, 0); chest.add(rStripe);
      ellipsoid(THREE, chest, brassMat, s * 0.152, 0.270, 0, 0.009, 0.006, 0.009, 8);
      ellipsoid(THREE, chest, brassMat, s * 0.178, 0.270, 0, 0.009, 0.006, 0.009, 8);
    }
    const holster = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.34, 10), leatherDark);
    holster.position.set(-0.19, -0.14, 0.02); pelvis.add(holster);
  }

  // Secondary hanging saree pallu / dupatta / auto-driver thorthu towel / sling bag
  if (def.id === 'maya_chechi' || def.id === 'leela_chai' || def.id === 'latha_teacher') {
    const palluGrp = new THREE.Group(); palluGrp.position.set(-0.10, 0.23, 0.02); chest.add(palluGrp);
    tube(THREE, palluGrp, lowerMat, 0.046, [[0.24, -0.27, 0.12], [0.11, -0.05, 0.152], [0.0, 0.04, 0.045], [-0.02, -0.18, -0.135], [0.02, -0.42, -0.155]], 16, 8);
    secondaryChain = palluGrp;
  } else if (def.id === 'suresh_auto') {
    const towel = new THREE.Group(); towel.position.set(-0.14, 0.26, 0.01); chest.add(towel);
    tube(THREE, towel, makeCloth(0xf4f0e6), 0.038, [[0, 0, 0.09], [0, 0.03, 0], [0, -0.02, -0.11], [0, -0.24, -0.12]], 10, 8);
    secondaryChain = towel;
  }

  // ===== ARMS (shoulder -> upperArm -> forearm -> hand + thumb + 4 fingers) =====
  const shoulderL = new THREE.Group(), shoulderR = new THREE.Group();
  const upperArmL = new THREE.Group(), upperArmR = new THREE.Group();
  const forearmL = new THREE.Group(), forearmR = new THREE.Group();
  const handL = new THREE.Group(), handR = new THREE.Group();

  [
    [-1, shoulderL, upperArmL, forearmL, handL],
    [1, shoulderR, upperArmR, forearmR, handR],
  ].forEach(([s, sh, ua, fa, ha]) => {
    sh.position.set(s * d.shoulder * 0.90, 0.22, 0); chest.add(sh);
    ua.position.set(0, 0, 0); sh.add(ua);
    ellipsoid(THREE, ua, shirtMat, 0, -0.015, 0, 0.049 * d.armR, 0.044 * d.armR, 0.050 * d.armR, 14);
    // Sleeve
    const sleeveEnd = def.id === 'si_rajesh' ? -0.24 : -0.18;
    loftAnat(THREE, ua, shirtMat, [
      [sleeveEnd, 0.050 * d.armR, 0.052 * d.armR],
      [-0.08, 0.056 * d.armR, 0.058 * d.armR],
      [0.01, 0.054 * d.armR, 0.056 * d.armR],
    ], 18, false, true);
    loftAnat(THREE, ua, skinMat, [
      [-0.29, 0.044 * d.armR, 0.046 * d.armR],
      [sleeveEnd, 0.048 * d.armR, 0.050 * d.armR],
    ], 16, false, false);

    fa.position.set(0, -0.28, 0); ua.add(fa);
    ellipsoid(THREE, fa, skinMat, 0, 0, 0, 0.042 * d.armR, 0.043 * d.armR, 0.043 * d.armR, 12);
    loftAnat(THREE, fa, skinMat, [
      [-0.25, 0.027 * d.armR, 0.025 * d.armR],
      [-0.14, 0.038 * d.armR, 0.037 * d.armR],
      [0.0, 0.042 * d.armR, 0.043 * d.armR],
    ], 16, true, false);
    if (isFemale) {
      // Gold bangles on wrists
      for (const oy of [-0.21, -0.225]) {
        const bg = new THREE.Mesh(new THREE.TorusGeometry(0.031 * d.armR, 0.004, 6, 16).rotateX(Math.PI / 2), goldMat);
        bg.position.y = oy; fa.add(bg);
      }
    } else if (s < 0 && (def.id === 'arjun_kochi' || def.id === 'si_rajesh')) {
      const watch = new THREE.Mesh(new THREE.CylinderGeometry(0.032 * d.armR, 0.032 * d.armR, 0.018, 16), leatherDark);
      watch.position.y = -0.225; fa.add(watch);
    }

    ha.position.set(0, -0.25, 0); fa.add(ha);
    ellipsoid(THREE, ha, skinMat, 0, -0.028, 0.004, 0.020, 0.044, 0.036, 12);
    tube(THREE, ha, skinMat, 0.0075, [[0, -0.020, 0.030], [0, -0.052, 0.042], [0, -0.068, 0.044]], 5, 5);
    for (let f = 0; f < 4; f++) {
      const fz = -0.018 + f * 0.013;
      const fl = [0.040, 0.048, 0.044, 0.035][f];
      tube(THREE, ha, skinMat, 0.006, [[0, -0.060, fz], [-s * 0.006, -0.060 - fl * 0.55, fz], [-s * 0.010, -0.060 - fl, fz]], 4, 4);
    }
  });

  // Walking cane (vadi) for Chacko Chettan
  if (def.id === 'chacko_elder') {
    cane = new THREE.Group(); cane.position.set(0.02, -0.04, 0.04); handR.add(cane);
    const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.010, 0.86, 10), new THREE.MeshStandardMaterial({ color: 0x4a2e16, roughness: 0.5 }));
    stick.position.y = -0.43; cane.add(stick);
    tube(THREE, cane, new THREE.MeshStandardMaterial({ color: 0x3b2210 }), 0.014, [[0, 0, 0], [0, 0.05, 0.03], [0, 0.03, 0.08]], 6, 6);
  }

  // ===== LEGS (thigh -> shin -> foot) =====
  const thighL = new THREE.Group(), thighR = new THREE.Group();
  const shinL = new THREE.Group(), shinR = new THREE.Group();
  const footL = new THREE.Group(), footR = new THREE.Group();
  const legSkinMat = hasSkirt ? skinMat : lowerMat;

  [
    [-1, thighL, shinL, footL],
    [1, thighR, shinR, footR],
  ].forEach(([s, th, sh, ft]) => {
    th.position.set(s * 0.095, -0.02, 0); pelvis.add(th);
    loftAnat(THREE, th, hasSkirt ? lowerMat : lowerMat, [
      [-0.44, 0.056 * d.legR, 0.058 * d.legR],
      [-0.22, 0.074 * d.legR, 0.078 * d.legR],
      [0.02, 0.084 * d.legR, 0.088 * d.legR],
    ], 18, false, false);

    sh.position.set(0, -0.44, 0); th.add(sh);
    ellipsoid(THREE, sh, legSkinMat, 0, 0, 0, 0.052 * d.legR, 0.054 * d.legR, 0.054 * d.legR, 12);
    loftAnat(THREE, sh, legSkinMat, [
      [-0.39, 0.036 * d.legR, 0.040 * d.legR],
      [-0.20, 0.054 * d.legR, 0.060 * d.legR, 0, -0.008],
      [0.0, 0.052 * d.legR, 0.054 * d.legR],
    ], 18, false, false);

    ft.position.set(0, -0.40, 0); sh.add(ft);
    // Shoe / leather boot / Kerala strap sandal (no bare skin peeking through enclosed boots!)
    if (shoeMat === leatherBoot) {
      ellipsoid(THREE, ft, shoeMat, 0, -0.034, 0.042, 0.046, 0.034, 0.106, 12);
      loftAnat(THREE, ft, shoeMat, [
        [-0.068, 0.050, 0.122, 0, 0.044],
        [-0.028, 0.048, 0.110, 0, 0.034],
        [0.048, 0.045, 0.054, 0, 0.0],
      ], 16, true, true);
    } else {
      ellipsoid(THREE, ft, skinMat, 0, -0.034, 0.040, 0.042, 0.030, 0.098, 12);
      const sole = new THREE.Mesh(new THREE.BoxGeometry(0.092, 0.018, 0.225), shoeMat);
      sole.position.set(0, -0.062, 0.044); ft.add(sole);
      tube(THREE, ft, leatherDark, 0.009, [[-0.044, -0.046, 0.075], [0, -0.016, 0.082], [0.044, -0.046, 0.075]], 6, 5);
    }
  });

  // Dynamic pleated skirt / mundu / lungi / saree cloth mesh parented to PELVIS so it moves & ragdolls with the body!
  let cloth = null;
  if (hasSkirt) {
    cloth = buildClothSkirt(
      THREE, pelvis, lowerMat,
      0.03, skirtYBot - 0.92,
      d.waistW * 1.16, 0.148,
      d.hipW * 1.32, 0.186,
      def.id === 'suresh_auto' || def.id === 'kuttan_boatman' ? 7 : 10
    );
  }

  // Optional debug skeleton helper lines
  const skeletonHelperGroup = new THREE.Group();
  skeletonHelperGroup.visible = false;
  root.add(skeletonHelperGroup);
  const joints = {
    root, pelvis, spineLower, chest, neck, head, jaw, eyeL, eyeR, eyelidL, eyelidR,
    shoulderL, shoulderR, upperArmL, upperArmR, forearmL, forearmR, handL, handR,
    thighL, thighR, shinL, shinR, footL, footR,
  };

  return {
    id: def.id,
    def,
    root,
    joints,
    cloth,
    secondaryChain,
    cane,
    skeletonHelperGroup,
    thighLen: 0.44 * scale,
    shinLen: 0.40 * scale,
    footOffset: 0.07 * scale,
    basePelvisY: 0.92,
    scale,
  };
}
