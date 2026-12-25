// kerala-characters/textures.js
// Procedural PBR CanvasTexture generator for authentic Kerala handloom, uniforms, skin & fabrics.
// Zero external downloads — cached per Three.js instance for crisp 60 FPS rendering.

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function makeCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

function makeWeaveNormal(THREE, size = 256, freq = 64, strength = 1.6, diag = false) {
  const c = makeCanvas(size, size);
  const g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const d = img.data;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = (x / size) * freq * Math.PI * 2;
      const v = (y / size) * freq * Math.PI * 2;
      const gx = diag ? Math.cos(u + v) * strength : Math.cos(u) * (0.5 + 0.5 * Math.sin(v)) * strength;
      const gy = diag ? Math.sin(u + v) * strength : Math.cos(v) * (0.5 + 0.5 * Math.sin(u)) * strength;
      const nx = Math.max(-1, Math.min(1, gx * 0.28));
      const ny = Math.max(-1, Math.min(1, gy * 0.28));
      const nz = Math.sqrt(Math.max(0.01, 1 - nx * nx - ny * ny));
      const idx = (y * size + x) * 4;
      d[idx] = Math.round((nx * 0.5 + 0.5) * 255);
      d[idx + 1] = Math.round((ny * 0.5 + 0.5) * 255);
      d[idx + 2] = Math.round((nz * 0.5 + 0.5) * 255);
      d[idx + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.NoColorSpace;
  return tex;
}

function finalizeColorTex(THREE, c, rx = 1, ry = 1) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

// 1. Kerala Kasavu Handloom (ivory cotton with rich metallic gold zari border bands)
function buildKasavuTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(101);
  g.fillStyle = '#f3ebda';
  g.fillRect(0, 0, S, S);
  // Subtle slub cotton weave
  for (let i = 0; i < S; i += 2) {
    g.fillStyle = i % 4 === 0 ? 'rgba(218,204,178,0.22)' : 'rgba(255,252,245,0.25)';
    g.fillRect(0, i, S, 1);
    g.fillStyle = 'rgba(210,196,170,0.14)';
    g.fillRect(i, 0, 1, S);
  }
  // Fine gold zari border bands at bottom hem (v ~ 0.85..0.98)
  const drawBorder = (y, h, col) => { g.fillStyle = col; g.fillRect(0, y, S, h); };
  drawBorder(420, 6, '#9c6218');
  drawBorder(426, 20, '#d8a238');
  drawBorder(446, 8, '#fae09a');
  drawBorder(454, 18, '#c88c24');
  drawBorder(472, 6, '#8f5814');
  // Subtle temple/dot motif inside zari border
  g.fillStyle = '#ffeab0';
  for (let x = 0; x < S; x += 16) {
    g.fillRect(x + 4, 434, 6, 4);
    g.fillRect(x + 10, 460, 4, 4);
    if (rng() > 0.7) { g.fillStyle = 'rgba(255,244,200,0.4)'; g.fillRect(x, 426, 2, 46); g.fillStyle = '#ffeab0'; }
  }
  return finalizeColorTex(THREE, c, 2, 1);
}

// 2. Kerala Checkered Lungi / Kalli Mundu
function buildLungiTex(THREE, base, stripe1, stripe2, seed) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(seed);
  g.fillStyle = base;
  g.fillRect(0, 0, S, S);
  const step = 32;
  for (let i = 0; i < S; i += step) {
    g.fillStyle = stripe1;
    g.fillRect(i, 0, 8, S);
    g.fillRect(0, i, S, 8);
    g.fillStyle = stripe2;
    g.fillRect(i + 16, 0, 4, S);
    g.fillRect(0, i + 16, S, 4);
  }
  for (let y = 0; y < S; y += 3) {
    if (rng() > 0.5) {
      g.fillStyle = 'rgba(255,255,255,0.06)';
      g.fillRect(0, y, S, 1);
    }
  }
  return finalizeColorTex(THREE, c, 3, 2);
}

// 3. Kerala Silk Saree Brocade
function buildSareeTex(THREE, bodyCol, borderCol, goldCol = '#dfb040', seed = 202) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(seed);
  g.fillStyle = bodyCol;
  g.fillRect(0, 0, S, S);
  // Subtle woven sheen lines
  for (let y = 0; y < S; y += 3) {
    g.fillStyle = `rgba(255,255,255,${(rng() * 0.045).toFixed(3)})`;
    g.fillRect(0, y, S, 1);
  }
  // Delicate gold diamond motifs scattered on silk body
  g.fillStyle = goldCol;
  g.globalAlpha = 0.28;
  for (let y = 32; y < 395; y += 44) {
    for (let x = (y % 88 === 32 ? 20 : 42); x < S; x += 48) {
      g.beginPath();
      g.moveTo(x, y - 5); g.lineTo(x + 5, y); g.lineTo(x, y + 5); g.lineTo(x - 5, y);
      g.closePath(); g.fill();
    }
  }
  g.globalAlpha = 1;
  // Rich border
  g.fillStyle = borderCol;
  g.fillRect(0, 412, S, 100);
  g.fillStyle = goldCol;
  g.fillRect(0, 412, S, 12);
  g.fillRect(0, 456, S, 8);
  g.fillRect(0, 488, S, 12);
  return finalizeColorTex(THREE, c, 2, 1);
}

// 4. Kerala Police Khaki Twill
function buildKhakiTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(303);
  g.fillStyle = '#9c8356';
  g.fillRect(0, 0, S, S);
  g.strokeStyle = 'rgba(72,56,34,0.16)';
  g.lineWidth = 2;
  for (let i = -S; i < S * 2; i += 6) {
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i + S, S); g.stroke();
  }
  for (let i = 0; i < 600; i++) {
    g.fillStyle = rng() > 0.5 ? 'rgba(255,245,215,0.06)' : 'rgba(40,30,18,0.07)';
    g.fillRect(rng() * S, rng() * S, 2, 2);
  }
  return finalizeColorTex(THREE, c, 2, 2);
}

// 5. Traffic Police High-Vis Vest
function buildTrafficVestTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.fillStyle = '#c8e61e';
  g.fillRect(0, 0, S, S);
  // Breathable mesh dots
  g.fillStyle = 'rgba(60,80,10,0.18)';
  for (let y = 0; y < S; y += 8) for (let x = 0; x < S; x += 8) g.fillRect(x, y, 2, 2);
  // Reflective silver strips
  g.fillStyle = '#e8f0f4';
  g.fillRect(0, 148, S, 22);
  g.fillRect(0, 200, S, 22);
  g.fillRect(46, 0, 20, 148);
  g.fillRect(190, 0, 20, 148);
  // Trim outline
  g.fillStyle = '#182430';
  g.fillRect(0, 0, S, 10);
  g.fillRect(0, 244, S, 12);
  return finalizeColorTex(THREE, c, 1, 1);
}

// 6. Kochi Linen / Striped / Print Shirts / Denim
function buildStripedShirtTex(THREE, base, stripe, seed = 404) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(seed);
  g.fillStyle = base;
  g.fillRect(0, 0, S, S);
  g.fillStyle = stripe;
  for (let x = 0; x < S; x += 24) g.fillRect(x, 0, 7, S);
  for (let i = 0; i < 400; i++) {
    g.fillStyle = 'rgba(255,255,255,0.04)';
    g.fillRect(rng() * S, rng() * S, 10, 1);
  }
  return finalizeColorTex(THREE, c, 2, 1);
}

function buildStreetPrintTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(505);
  g.fillStyle = '#1b2029';
  g.fillRect(0, 0, S, S);
  for (let i = 0; i < 90; i++) {
    const x = rng() * S, y = rng() * S, r = 6 + rng() * 14;
    g.fillStyle = i % 3 === 0 ? 'rgba(155,34,42,0.45)' : i % 3 === 1 ? 'rgba(218,165,58,0.32)' : 'rgba(56,92,102,0.35)';
    g.beginPath(); g.ellipse(x, y, r, r * 0.45, rng() * Math.PI, 0, Math.PI * 2); g.fill();
  }
  return finalizeColorTex(THREE, c, 2, 2);
}

function buildDenimTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  const rng = mulberry32(606);
  g.fillStyle = '#24344c';
  g.fillRect(0, 0, S, S);
  for (let i = -S; i < S * 2; i += 4) {
    g.strokeStyle = i % 8 === 0 ? 'rgba(120,148,188,0.14)' : 'rgba(14,22,36,0.18)';
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i + S, S); g.stroke();
  }
  for (let i = 0; i < 400; i++) {
    g.fillStyle = `rgba(180,200,225,${(rng() * 0.05).toFixed(3)})`;
    g.fillRect(rng() * S, rng() * S, 2, 6);
  }
  return finalizeColorTex(THREE, c, 2, 2);
}

// 7. Sera Flagship GTA Streetwear Hero Textures (512x512)
function buildSeraJacketPanelTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  // Deep charcoal-black matte techwear shell
  g.fillStyle = '#18181b';
  g.fillRect(0, 0, S, S);
  // Subtle ripstop weave
  g.strokeStyle = 'rgba(255,255,255,0.03)';
  g.lineWidth = 1;
  for (let i = 0; i < S; i += 16) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, S); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(S, i); g.stroke(); }
  // Bold crimson-red angular color-block panels
  g.fillStyle = '#b91f24';
  g.beginPath(); g.moveTo(0, 120); g.lineTo(240, 210); g.lineTo(185, 450); g.lineTo(0, 440); g.closePath(); g.fill();
  g.beginPath(); g.moveTo(S, 120); g.lineTo(S - 240, 210); g.lineTo(S - 185, 450); g.lineTo(S, 440); g.closePath(); g.fill();
  // Diagonal black techwear slash across red panels
  g.fillStyle = '#141417';
  g.beginPath(); g.moveTo(40, 190); g.lineTo(175, 290); g.lineTo(145, 325); g.lineTo(20, 225); g.closePath(); g.fill();
  g.beginPath(); g.moveTo(S - 40, 190); g.lineTo(S - 175, 290); g.lineTo(S - 145, 325); g.lineTo(S - 20, 225); g.closePath(); g.fill();
  // Lower ribbed crimson/black waist hem
  g.fillStyle = '#99181d';
  g.fillRect(0, 452, S, 60);
  g.strokeStyle = '#1a0a0c';
  g.lineWidth = 4;
  for (let x = 0; x < S; x += 14) { g.beginPath(); g.moveTo(x, 452); g.lineTo(x, 512); g.stroke(); }
  // Crisp seam stitching
  g.strokeStyle = 'rgba(0,0,0,0.65)';
  g.lineWidth = 3;
  g.strokeRect(2, 2, S - 4, 448);
  const t = finalizeColorTex(THREE, c, 1, 1);
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  return t;
}

function buildSeraDragonTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.clearRect(0, 0, S, S);
  // Crisp crimson coiled dragon emblem (inspired by reference right upper sleeve)
  g.fillStyle = '#c92328';
  g.strokeStyle = '#120809';
  g.lineWidth = 6;
  g.lineJoin = 'round';
  g.lineCap = 'round';
  // S-curved dragon torso
  g.beginPath();
  g.moveTo(290, 92);
  g.bezierCurveTo(130, 88, 92, 210, 210, 255);
  g.bezierCurveTo(335, 300, 355, 415, 195, 438);
  g.lineWidth = 46; g.strokeStyle = '#120809'; g.stroke();
  g.lineWidth = 34; g.strokeStyle = '#c92328'; g.stroke();
  // Spiny dorsal crest fins
  g.fillStyle = '#e03538';
  for (let i = 0; i < 8; i++) {
    const t = i / 7;
    const x = 235 + Math.sin(t * Math.PI * 2) * 90;
    const y = 115 + t * 295;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (i % 2 ? 32 : -32), y - 16); g.lineTo(x + (i % 2 ? 10 : -10), y + 18); g.closePath(); g.fill();
  }
  // Fierce horned dragon head
  g.fillStyle = '#d1282d';
  g.strokeStyle = '#120809';
  g.lineWidth = 5;
  g.beginPath();
  g.moveTo(260, 108); g.lineTo(355, 78); g.lineTo(385, 118); g.lineTo(342, 132);
  g.lineTo(372, 152); g.lineTo(295, 158); g.lineTo(248, 132); g.closePath();
  g.fill(); g.stroke();
  // Horns & whiskers
  g.lineWidth = 7; g.strokeStyle = '#c92328';
  g.beginPath(); g.moveTo(280, 96); g.lineTo(235, 42); g.stroke();
  g.beginPath(); g.moveTo(306, 92); g.lineTo(282, 34); g.stroke();
  // Fierce eye
  g.fillStyle = '#120809';
  g.beginPath(); g.ellipse(330, 110, 8, 5, -0.25, 0, Math.PI * 2); g.fill();
  // Curved claws
  g.lineWidth = 6; g.strokeStyle = '#e63a3e';
  for (const [cx, cy] of [[170, 265], [320, 345], [200, 412]]) {
    g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx - 28, cy + 20); g.stroke();
    g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx - 12, cy + 28); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function buildSeraCargoTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.fillStyle = '#1b1b1e';
  g.fillRect(0, 0, S, S);
  // Matte tactical ripstop microgrid
  g.strokeStyle = 'rgba(255,255,255,0.035)';
  g.lineWidth = 1;
  for (let i = 0; i < S; i += 14) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, S); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(S, i); g.stroke(); }
  // Knee panel seams
  g.strokeStyle = 'rgba(0,0,0,0.65)';
  g.lineWidth = 5;
  g.beginPath(); g.moveTo(0, 240); g.lineTo(S, 240); g.stroke();
  g.beginPath(); g.moveTo(0, 310); g.lineTo(S, 310); g.stroke();
  // Bold crimson diagonal slash accents matching reference art
  g.fillStyle = '#b91f24';
  g.beginPath(); g.moveTo(72, 165); g.lineTo(135, 130); g.lineTo(185, 225); g.lineTo(122, 260); g.closePath(); g.fill();
  g.beginPath(); g.moveTo(360, 325); g.lineTo(415, 290); g.lineTo(455, 380); g.lineTo(395, 415); g.closePath(); g.fill();
  return finalizeColorTex(THREE, c, 1, 1);
}

function buildSeraSneakerTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  // Clean white leather base
  g.fillStyle = '#f2ede4';
  g.fillRect(0, 0, S, S);
  // Crimson toe & heel leather overlays
  g.fillStyle = '#b01e23';
  g.fillRect(0, 0, 155, 360);
  g.fillRect(355, 40, 160, 320);
  // Red collar trim
  g.fillRect(145, 0, 240, 82);
  // Bold crisp black angled sport stripe on white quarter panel
  g.fillStyle = '#141416';
  g.beginPath();
  g.moveTo(190, 210); g.quadraticCurveTo(265, 265, 390, 165);
  g.lineTo(380, 145); g.quadraticCurveTo(265, 230, 210, 185); g.closePath(); g.fill();
  // White midsole
  g.fillStyle = '#f0ebe2';
  g.fillRect(0, 358, S, 96);
  g.strokeStyle = '#c8c0b4'; g.lineWidth = 4;
  g.beginPath(); g.moveTo(0, 404); g.lineTo(S, 404); g.stroke();
  // Red rubber outsole
  g.fillStyle = '#9e191d';
  g.fillRect(0, 454, S, 58);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

// 8. Draped Cloth-Fold Crease Normal Map + Authentic 8-Character Kerala Cast Textures
function buildClothFoldNormal(THREE, size = 256) {
  const c = makeCanvas(size, size);
  const g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const d = img.data;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = (x / size) * Math.PI * 2;
      const v = (y / size) * Math.PI * 2;
      const fx = Math.cos(u * 5 + Math.sin(v * 2) * 0.65) * 0.5 + Math.cos(u * 13 + v * 3) * 0.16;
      const fy = Math.cos(v * 6 + Math.sin(u * 3) * 0.5) * 0.35 + Math.sin(v * 14) * 0.10;
      const nx = Math.max(-1, Math.min(1, fx * 0.42));
      const ny = Math.max(-1, Math.min(1, fy * 0.38));
      const nz = Math.sqrt(Math.max(0.05, 1 - nx * nx - ny * ny));
      const idx = (y * size + x) * 4;
      d[idx] = Math.round((nx * 0.5 + 0.5) * 255);
      d[idx + 1] = Math.round((ny * 0.5 + 0.5) * 255);
      d[idx + 2] = Math.round((nz * 0.5 + 0.5) * 255);
      d[idx + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.NoColorSpace;
  return t;
}

function buildAkhilStripedTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.fillStyle = '#ddd3be'; g.fillRect(0, 0, S, S);
  for (let x = 0; x < S; x += 10) {
    g.fillStyle = x % 20 === 0 ? 'rgba(92,78,60,0.34)' : 'rgba(130,115,92,0.18)';
    g.fillRect(x, 0, 2, S);
  }
  return finalizeColorTex(THREE, c, 2, 1);
}

function buildDevikaKurtiTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.fillStyle = '#e7dac2'; g.fillRect(0, 0, S, S);
  // Subtle rust/maroon hand-block floral motifs
  for (let y = 38; y < 440; y += 64) {
    for (let x = (y % 128 === 38 ? 28 : 60); x < S; x += 68) {
      g.fillStyle = '#8b2f2d';
      g.beginPath(); g.arc(x, y, 7, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#ad4a3c';
      for (let p = 0; p < 5; p++) {
        const a = (p / 5) * Math.PI * 2;
        g.beginPath(); g.arc(x + Math.cos(a) * 11, y + Math.sin(a) * 11, 5, 0, Math.PI * 2); g.fill();
      }
      g.fillStyle = '#4e5c3a';
      g.fillRect(x - 2, y + 14, 4, 14);
    }
  }
  g.fillStyle = '#7e2926';
  g.fillRect(0, 456, S, 56);
  g.fillStyle = '#d9b56a';
  g.fillRect(0, 450, S, 6);
  g.fillRect(0, 496, S, 6);
  return finalizeColorTex(THREE, c, 2, 1);
}

function buildJithuJerseyTex(THREE) {
  const S = 512;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.fillStyle = '#b91c22'; g.fillRect(0, 0, S, S);
  // Subtle athletic mesh stripes
  g.fillStyle = 'rgba(0,0,0,0.08)';
  for (let x = 0; x < S; x += 18) g.fillRect(x, 0, 5, S);
  // White collar & shoulder accent trim
  g.fillStyle = '#f2f0ec'; g.fillRect(0, 0, S, 26);
  g.fillStyle = '#18181b'; g.fillRect(0, 26, S, 8);
  // Gold club crest on left chest
  g.fillStyle = '#f2b82e';
  g.beginPath(); g.arc(325, 138, 26, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#b91c22';
  g.beginPath(); g.arc(325, 138, 18, 0, Math.PI * 2); g.fill();
  // Crisp white team sponsor print across chest
  g.fillStyle = '#ffffff';
  g.font = 'bold 38px sans-serif';
  g.textAlign = 'center';
  g.fillText('KOCHI FC', 256, 240);
  g.font = 'bold 20px sans-serif';
  g.fillText('MALABAR UNITED', 256, 272);
  return finalizeColorTex(THREE, c, 1, 1);
}

function buildKannanMunduTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.fillStyle = '#8b2f26'; g.fillRect(0, 0, S, S);
  const rng = mulberry32(707);
  for (let y = 0; y < S; y += 3) {
    g.fillStyle = rng() > 0.5 ? 'rgba(255,215,190,0.06)' : 'rgba(28,8,6,0.12)';
    g.fillRect(0, y, S, 1);
  }
  g.fillStyle = '#5c1c16'; g.fillRect(0, 214, S, 24);
  g.fillStyle = '#d4a65a'; g.fillRect(0, 238, S, 6);
  return finalizeColorTex(THREE, c, 2, 1);
}

function buildNetTex(THREE) {
  const S = 256;
  const c = makeCanvas(S, S);
  const g = c.getContext('2d');
  g.clearRect(0, 0, S, S);
  g.strokeStyle = '#5c4632';
  g.lineWidth = 4;
  for (let i = -S; i < S * 2; i += 22) {
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i + S, S); g.stroke();
    g.beginPath(); g.moveTo(i + S, 0); g.lineTo(i, S); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(2, 3);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// 9. Soft Subsurface-Scattering (SSS) South Indian Skin Material
export function makeSkinMaterial(THREE, hexColor, opts = {}) {
  const m = new THREE.MeshStandardMaterial({
    color: hexColor,
    roughness: opts.roughness ?? 0.56,
    metalness: 0.0,
    envMapIntensity: 0.55,
  });
  m.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace(
      '#include <opaque_fragment>',
      `// Warm subsurface wrap-light tint for authentic South Indian skin
       vec3 viewN = normalize(normal);
       vec3 viewD = normalize(vViewPosition);
       float sssRim = pow(1.0 - max(dot(viewN, viewD), 0.0), 2.8);
       outgoingLight += diffuseColor.rgb * vec3(0.45, 0.16, 0.07) * (0.28 + sssRim * 0.42);
       #include <opaque_fragment>`
    );
  };
  m.customProgramCacheKey = () => `keralaSkinSSS_${hexColor.toString(16)}`;
  return m;
}

const _cache = new WeakMap();

export function createKeralaTextures(THREE) {
  if (_cache.has(THREE)) return _cache.get(THREE);
  const lib = {
    fabricNormal: makeWeaveNormal(THREE, 256, 48, 1.4, false),
    twillNormal: makeWeaveNormal(THREE, 256, 56, 1.6, true),
    clothFoldNormal: buildClothFoldNormal(THREE, 256),
    kasavu: buildKasavuTex(THREE),
    lungiBlue: buildLungiTex(THREE, '#1f4f78', 'rgba(240,244,248,0.45)', 'rgba(12,26,46,0.48)', 11),
    lungiMaroon: buildLungiTex(THREE, '#6e2128', 'rgba(242,226,196,0.38)', 'rgba(42,10,14,0.52)', 22),
    lungiGreen: buildLungiTex(THREE, '#215843', 'rgba(232,238,210,0.38)', 'rgba(14,34,26,0.50)', 33),
    policeKhaki: buildKhakiTex(THREE),
    trafficVest: buildTrafficVestTex(THREE),
    sareeMaroon: buildSareeTex(THREE, '#6c1b23', '#3b0e14', '#e3b342', 41),
    sareeEmerald: buildSareeTex(THREE, '#17543c', '#0e3626', '#e6bd54', 42),
    sareePeacock: buildSareeTex(THREE, '#1b4a6e', '#0f2d46', '#e6b84c', 43),
    sareeTerracotta: buildSareeTex(THREE, '#a8442a', '#632212', '#f0c45c', 44),
    stripedCoastal: buildStripedShirtTex(THREE, '#c9cfd6', '#3d5870', 51),
    streetPrint: buildStreetPrintTex(THREE),
    denim: buildDenimTex(THREE),
    seraJacketPanel: buildSeraJacketPanelTex(THREE),
    seraDragon: buildSeraDragonTex(THREE),
    seraCargo: buildSeraCargoTex(THREE),
    seraSneaker: buildSeraSneakerTex(THREE),
    akhilStriped: buildAkhilStripedTex(THREE),
    devikaKurti: buildDevikaKurtiTex(THREE),
    jithuJersey: buildJithuJerseyTex(THREE),
    kannanMundu: buildKannanMunduTex(THREE),
    raghavanNet: buildNetTex(THREE),
  };
  _cache.set(THREE, lib);
  return lib;
}
