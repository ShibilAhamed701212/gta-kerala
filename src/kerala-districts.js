// GTA Kerala — All 14 Districts (KL-01..KL-14) Open-World Streamer & Tactical Map
// Uses compressed high-detail open-world coordinates (~1:100) for crisp WebGL Float32 precision
// and zero lag while tracking authentic real-world Kerala highway distances (km) & landmarks.

export const FACTIONS = {
  player: { name: 'Kochi Crew (You)', color: '#ffd24a', hex: 0xffd24a },
  harbour: { name: 'Harbour Syndicate', color: '#e63946', hex: 0x9b1f28 },
  malabar: { name: 'Malabar Riders', color: '#a855f7', hex: 0x6b21a8 },
  ghats: { name: 'Ghat Runners', color: '#14b8a6', hex: 0x0f766e },
};

export const COMMODITIES = {
  pepper: { name: 'Malabar Pepper', unit: 'bag' },
  cardamom: { name: 'Idukki Cardamom', unit: 'tin' },
  cashew: { name: 'Kollam Cashew', unit: 'box' },
  coir: { name: 'Alappuzha Coir', unit: 'bale' },
  tea: { name: 'Munnar Tea', unit: 'crate' },
  chips: { name: 'Banana Chips', unit: 'pack' },
};

// All 14 Official Districts of Kerala (South -> North)
export const KERALA_DISTRICTS = [
  { code: 'KL-01', name: 'Thiruvananthapuram', ml: 'തിരുവനന്തപുരം', tagline: 'Capital City & Padmanabhaswamy Heritage', map: [0.66, 0.92], world: [-175, 4, 245], km: 205, faction: 'harbour', biome: 'coast', landmark: 'gopuram', prices: { pepper: 120, cardamom: 175, cashew: 145, coir: 95, tea: 130, chips: 65 } },
  { code: 'KL-02', name: 'Kollam', ml: 'കൊല്ലം', tagline: 'Cashew Capital & Ashtamudi Harbour', map: [0.58, 0.83], world: [-190, 4, 185], km: 140, faction: 'harbour', biome: 'coast', landmark: 'lighthouse', prices: { pepper: 105, cardamom: 165, cashew: 62, coir: 78, tea: 125, chips: 58 } },
  { code: 'KL-03', name: 'Pathanamthitta', ml: 'പത്തനംതിട്ട', tagline: 'Sabarimala Pilgrim Hills & Forest', map: [0.70, 0.75], world: [380, 12, 35], km: 118, faction: 'ghats', biome: 'hills', landmark: 'sabarimala', prices: { pepper: 74, cardamom: 120, cashew: 135, coir: 98, tea: 98, chips: 52 } },
  { code: 'KL-04', name: 'Alappuzha', ml: 'ആലപ്പുഴ', tagline: 'Venice of the East & Backwaters', map: [0.49, 0.72], world: [-32, 4, 28], km: 55, faction: 'player', biome: 'backwater', landmark: 'pavilion', prices: { pepper: 98, cardamom: 155, cashew: 118, coir: 42, tea: 118, chips: 48 } },
  { code: 'KL-05', name: 'Kottayam', ml: 'കോട്ടയം', tagline: 'Rubber Estates & Vembanad Lakes', map: [0.60, 0.65], world: [120, 4, 140], km: 64, faction: 'ghats', biome: 'plains', landmark: 'cross', prices: { pepper: 85, cardamom: 132, cashew: 122, coir: 82, tea: 104, chips: 44 } },
  { code: 'KL-06', name: 'Idukki', ml: 'ഇടുക്കി', tagline: 'Arch Dam, Munnar Tea & Spice Hills', map: [0.76, 0.56], world: [305, 16, -135], km: 128, faction: 'ghats', biome: 'hills', landmark: 'dam', prices: { pepper: 68, cardamom: 65, cashew: 148, coir: 110, tea: 45, chips: 62 } },
  { code: 'KL-07', name: 'Ernakulam · Kochi', ml: 'എറണാകുളം · കൊച്ചി', tagline: 'Commercial Hub & Fort Kochi Harbour', map: [0.48, 0.54], world: [-104, 4.04, -18], km: 0, faction: 'player', biome: 'city', landmark: 'kochi_hub', prices: { pepper: 118, cardamom: 170, cashew: 140, coir: 92, tea: 128, chips: 56 } },
  { code: 'KL-08', name: 'Thrissur', ml: 'തൃശ്ശൂർ', tagline: 'Cultural Capital & Pooram Festival', map: [0.44, 0.43], world: [-125, 4, -125], km: 74, faction: 'harbour', biome: 'city', landmark: 'pooram', prices: { pepper: 102, cardamom: 152, cashew: 116, coir: 84, tea: 116, chips: 46 } },
  { code: 'KL-09', name: 'Palakkad', ml: 'പാലക്കാട്', tagline: 'Granary of Kerala & Stone Fort', map: [0.64, 0.38], world: [175, 4, -110], km: 132, faction: 'ghats', biome: 'plains', landmark: 'fort_palakkad', prices: { pepper: 94, cardamom: 138, cashew: 112, coir: 96, tea: 108, chips: 38 } },
  { code: 'KL-10', name: 'Malappuram', ml: 'മലപ്പുറം', tagline: 'Sevens Football Arena & Hills', map: [0.44, 0.29], world: [-150, 4, -210], km: 152, faction: 'malabar', biome: 'plains', landmark: 'football', prices: { pepper: 90, cardamom: 144, cashew: 108, coir: 88, tea: 112, chips: 42 } },
  { code: 'KL-11', name: 'Kozhikode', ml: 'കോഴിക്കോട്', tagline: 'Malabar Coast, SM Street & Halwa', map: [0.32, 0.23], world: [-225, 4, -155], km: 185, faction: 'malabar', biome: 'coast', landmark: 'kozhikode', prices: { pepper: 126, cardamom: 180, cashew: 136, coir: 98, tea: 134, chips: 50 } },
  { code: 'KL-12', name: 'Wayanad', ml: 'വയനാട്', tagline: 'Misty Ghat Pass & Pepper Forests', map: [0.50, 0.17], world: [260, 18, -260], km: 256, faction: 'ghats', biome: 'hills', landmark: 'wayanad', prices: { pepper: 55, cardamom: 78, cashew: 128, coir: 114, tea: 62, chips: 48 } },
  { code: 'KL-13', name: 'Kannur', ml: 'കണ്ണൂർ', tagline: 'Theyyam Heritage & St. Angelo Fort', map: [0.27, 0.12], world: [-250, 4, -250], km: 274, faction: 'malabar', biome: 'fort', landmark: 'kannur', prices: { pepper: 96, cardamom: 158, cashew: 92, coir: 86, tea: 122, chips: 44 } },
  { code: 'KL-14', name: 'Kasaragod', ml: 'കാസർഗോഡ്', tagline: 'Bekal Sea Fort & Northern Border', map: [0.20, 0.05], world: [-295, 4, -335], km: 358, faction: 'malabar', biome: 'fort', landmark: 'bekal', prices: { pepper: 108, cardamom: 162, cashew: 76, coir: 94, tea: 126, chips: 46 } },
];

function waitDeps() {
  return new Promise(resolve => {
    const check = () => {
      if (window.KERALA_API && window.KERALA_OW) resolve();
      else setTimeout(check, 70);
    };
    check();
  });
}

function makeSignTexture(title, sub, bg = '#10285a', accent = '#ffd24a') {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = bg;
  g.fillRect(0, 0, 512, 128);
  g.strokeStyle = accent;
  g.lineWidth = 6;
  g.strokeRect(8, 8, 496, 112);
  g.fillStyle = '#ffffff';
  g.font = 'bold 34px sans-serif';
  g.textAlign = 'center';
  g.fillText(title, 256, 56, 470);
  g.fillStyle = accent;
  g.font = 'bold 26px sans-serif';
  g.fillText(sub, 256, 98, 470);
  return c;
}

class KeralaDistrictWorld {
  constructor() {
    this.api = window.KERALA_API;
    this.T = this.api.T;
    this.current = KERALA_DISTRICTS[6]; // KL-07 Ernakulam / Kochi
    this.chunks = new Map(); // code -> THREE.Group
    this.bannerTimer = 0;
    this.lastPos = new this.T.Vector3().copy(this.api.player.position);
    this.odometerKm = 0;
    this.selectedCode = 'KL-07';
    this.factionMap = {};
    for (const d of KERALA_DISTRICTS) this.factionMap[d.code] = d.faction;
  }

  init() {
    this.buildKochiServices();
    this.ensureChunk('KL-07');
    this.bindMapTriggers();
    this.updateDistrictBadge();
    this.startLoop();
    window.KERALA_DISTRICTS_SYS = this;
  }

  setFaction(code, faction) {
    this.factionMap[code] = faction;
  }

  getFaction(code) {
    return this.factionMap[code] || 'harbour';
  }

  getDistrict(code) {
    return KERALA_DISTRICTS.find(d => d.code === code) || this.current;
  }

  signMesh(w, h, title, sub, bg, accent) {
    const tex = new this.T.CanvasTexture(makeSignTexture(title, sub, bg, accent));
    tex.colorSpace = this.T.SRGBColorSpace;
    return new this.T.Mesh(
      new this.T.PlaneGeometry(w, h),
      new this.T.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffe4a8, emissiveIntensity: 0.25, roughness: 0.35, side: this.T.DoubleSide })
    );
  }

  // Real interactive Kochi service buildings right along Market Road (KL-07)
  buildKochiServices() {
    const T = this.T;
    const grp = new T.Group();
    grp.name = 'kochi_services_kl07';
    const box = (w, h, d, col, x, y, z, r = 0.6) => {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshStandardMaterial({ color: col, roughness: r }));
      m.position.set(x, y, z);
      m.castShadow = true;
      m.receiveShadow = true;
      grp.add(m);
      return m;
    };

    // 1. Bharat Petrol Bunk (-133, 4.04, 26)
    const pb = new T.Group();
    pb.position.set(-139.2, 4.04, 26);
    grp.add(pb);
    const pCanopy = new T.Mesh(new T.BoxGeometry(6.8, 0.55, 8.2), new T.MeshStandardMaterial({ color: 0x0e4a8c, roughness: 0.42 }));
    pCanopy.position.set(1.2, 4.3, 0);
    pCanopy.castShadow = true;
    const pStripe = new T.Mesh(new T.BoxGeometry(6.9, 0.18, 8.3), new T.MeshStandardMaterial({ color: 0xffd21c, roughness: 0.35 }));
    pStripe.position.set(1.2, 4.05, 0);
    pb.add(pCanopy, pStripe);
    for (const [px, pz] of [[3.8, -3.4], [3.8, 3.4], [-1.4, -3.4], [-1.4, 3.4]]) {
      const col = new T.Mesh(new T.CylinderGeometry(0.18, 0.2, 4.1, 10), new T.MeshStandardMaterial({ color: 0xe6e8ea, roughness: 0.4 }));
      col.position.set(px, 2.05, pz);
      pb.add(col);
    }
    for (const pz of [-1.8, 1.8]) {
      const pump = new T.Mesh(new T.BoxGeometry(0.75, 1.65, 0.52), new T.MeshStandardMaterial({ color: 0xd93829, roughness: 0.4 }));
      pump.position.set(1.2, 0.85, pz);
      pb.add(pump);
    }
    const pSign = this.signMesh(5.6, 1.15, 'BHARAT PETROL', 'ഭാരത് പെട്രോൾ  ·  [E] Refuel ₹50', '#0e4a8c', '#ffd21c');
    pSign.position.set(4.65, 4.32, 0);
    pSign.rotation.y = Math.PI / 2;
    pb.add(pSign);

    // 2. Kochi Auto Works — Pay 'n' Spray Garage (-74, 4.04, -18)
    const gar = new T.Group();
    gar.position.set(-67.2, 4.04, -18);
    grp.add(gar);
    const gBody = new T.Mesh(new T.BoxGeometry(7.2, 4.4, 8.8), new T.MeshStandardMaterial({ color: 0x243442, roughness: 0.7 }));
    gBody.position.set(0, 2.2, 0);
    gBody.castShadow = true;
    gar.add(gBody);
    const gBay = new T.Mesh(new T.BoxGeometry(0.25, 3.2, 4.8), new T.MeshStandardMaterial({ color: 0x0b1116, roughness: 0.9 }));
    gBay.position.set(-3.55, 1.6, 0);
    gar.add(gBay);
    const gSign = this.signMesh(6.0, 1.35, "PAY 'N' SPRAY", 'കൊച്ചി ഓട്ടോ വർക്സ്  ·  [E] ₹100', '#183a5a', '#ffcf42');
    gSign.position.set(-3.68, 4.0, 0);
    gSign.rotation.y = -Math.PI / 2;
    gar.add(gSign);

    // 3. Kochi General Hospital (-73, 4.04, 36)
    const hosp = new T.Group();
    hosp.position.set(-66.5, 4.04, 36);
    grp.add(hosp);
    const hBody = new T.Mesh(new T.BoxGeometry(7.8, 6.2, 9.6), new T.MeshStandardMaterial({ color: 0xf1f3f0, roughness: 0.75 }));
    hBody.position.set(0, 3.1, 0);
    hBody.castShadow = true;
    hosp.add(hBody);
    const hCrossMat = new T.MeshStandardMaterial({ color: 0xd92626, emissive: 0xd92626, emissiveIntensity: 0.35 });
    const hCrossV = new T.Mesh(new T.BoxGeometry(0.22, 1.4, 0.42), hCrossMat);
    hCrossV.position.set(-3.92, 4.6, 0);
    const hCrossH = new T.Mesh(new T.BoxGeometry(0.22, 0.42, 1.4), hCrossMat);
    hCrossH.position.set(-3.92, 4.6, 0);
    hosp.add(hCrossV, hCrossH);
    const hSign = this.signMesh(6.2, 1.25, 'GENERAL HOSPITAL', 'ജനറൽ ആശുപത്രി · [E] Armor ₹150', '#f4f6f4', '#d92626');
    hSign.position.set(-3.98, 2.8, 0);
    hSign.rotation.y = -Math.PI / 2;
    hosp.add(hSign);

    // 4. Kochi Central Police Station (-135, 4.04, -64)
    const ps = new T.Group();
    ps.position.set(-140.5, 4.04, -64);
    grp.add(ps);
    const psBody = new T.Mesh(new T.BoxGeometry(7.4, 5.2, 9.0), new T.MeshStandardMaterial({ color: 0xe6dbc5, roughness: 0.78 }));
    psBody.position.set(0, 2.6, 0);
    psBody.castShadow = true;
    const psTrim = new T.Mesh(new T.BoxGeometry(7.6, 0.6, 9.2), new T.MeshStandardMaterial({ color: 0x10285a, roughness: 0.45 }));
    psTrim.position.set(0, 5.0, 0);
    ps.add(psBody, psTrim);
    const psSign = this.signMesh(6.2, 1.35, 'KERALA POLICE HQ', 'കൊച്ചി പോലീസ് സ്റ്റേഷൻ · KL-07', '#10285a', '#ffcf42');
    psSign.position.set(3.78, 3.8, 0);
    psSign.rotation.y = Math.PI / 2;
    ps.add(psSign);

    this.api.scene.add(grp);
    this.servicesGroup = grp;
  }

  // Lazily build authentic highway welcome arch + unique 3D landmark for each Kerala district
  ensureChunk(code) {
    if (this.chunks.has(code)) return this.chunks.get(code);
    const d = this.getDistrict(code);
    const T = this.T;
    const g = new T.Group();
    g.name = `district_chunk_${code}`;
    const [wx, wy, wz] = d.world;
    const groundY = Math.max(wy, this.api.surface(wx, wz) || wy);
    g.position.set(wx, groundY, wz);

    // Bilingual highway welcome arch for every non-home district
    if (code !== 'KL-07') {
      const arch = new T.Group();
      const pilMat = new T.MeshStandardMaterial({ color: 0x3b4048, roughness: 0.5, metalness: 0.4 });
      for (const s of [-1, 1]) {
        const p = new T.Mesh(new T.CylinderGeometry(0.28, 0.34, 7.6, 10), pilMat);
        p.position.set(s * 6.5, 3.8, 0);
        arch.add(p);
      }
      const board = this.signMesh(13.2, 2.5, `${d.code} · ${d.name.toUpperCase()}`, d.ml, '#10285a', '#ffd24a');
      board.position.set(0, 7.4, 0);
      arch.add(board);
      g.add(arch);
    }

    // Distinct 3D regional landmark per district
    const mkBox = (w, h, d2, col, x, y, z) => {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d2), new T.MeshStandardMaterial({ color: col, roughness: 0.65 }));
      m.position.set(x, y, z);
      m.castShadow = true;
      g.add(m);
      return m;
    };

    if (d.landmark === 'gopuram') {
      for (let i = 0; i < 6; i++) mkBox(10 - i * 1.4, 2.1, 6 - i * 0.7, 0xd8a740, 14, 1.05 + i * 2.1, -8);
    } else if (d.landmark === 'lighthouse') {
      for (let i = 0; i < 6; i++) {
        const seg = new T.Mesh(new T.CylinderGeometry(1.1 - i * 0.08, 1.2 - i * 0.08, 3.2, 14), new T.MeshStandardMaterial({ color: i % 2 ? 0xf2f0eb : 0xc4221a, roughness: 0.5 }));
        seg.position.set(14, 1.6 + i * 3.2, -10);
        g.add(seg);
      }
      const lamp = new T.Mesh(new T.SphereGeometry(0.9, 12, 10), new T.MeshBasicMaterial({ color: 0xffe488 }));
      lamp.position.set(14, 20.5, -10);
      g.add(lamp);
    } else if (d.landmark === 'sabarimala') {
      for (let i = 0; i < 12; i++) mkBox(5.5, 0.45, 0.9, 0xc8a24a, 0, i * 0.45, -12 - i * 0.9);
      const pole = new T.Mesh(new T.CylinderGeometry(0.22, 0.3, 12, 10), new T.MeshStandardMaterial({ color: 0xf2c84b, metalness: 0.85, roughness: 0.25 }));
      pole.position.set(0, 11, -24);
      g.add(pole);
    } else if (d.landmark === 'dam') {
      mkBox(28, 14, 4.5, 0x7b8085, 16, 7, -18);
    } else if (d.landmark === 'pooram') {
      const colors = [0xd62828, 0xf77f00, 0x2a9d8f, 0x7209b7, 0xffbe0b];
      for (let i = 0; i < 5; i++) {
        const u = new T.Mesh(new T.ConeGeometry(2.2, 1.2, 16), new T.MeshStandardMaterial({ color: colors[i], roughness: 0.5 }));
        u.position.set(-10 + i * 5, 5.2, -14);
        g.add(u);
        mkBox(0.18, 5, 0.18, 0x3b2416, -10 + i * 5, 2.5, -14);
      }
    } else if (d.landmark === 'fort_palakkad' || d.landmark === 'kannur' || d.landmark === 'bekal') {
      const fCol = d.landmark === 'bekal' ? 0x8d553b : 0x7a4b34;
      mkBox(22, 6.2, 3.0, fCol, 12, 3.1, -16);
      const bast = new T.Mesh(new T.CylinderGeometry(4.2, 4.8, 7.6, 16), new T.MeshStandardMaterial({ color: fCol, roughness: 0.8 }));
      bast.position.set(22, 3.8, -16);
      g.add(bast);
    } else if (d.landmark === 'football') {
      mkBox(24, 0.15, 16, 0x2e7d32, 14, 0.08, -18);
      for (const s of [-1, 1]) mkBox(0.2, 9, 0.2, 0xc8ccd0, 14 + s * 13, 4.5, -26);
      for (const s of [-1, 1]) {
        const fl = new T.Mesh(new T.BoxGeometry(2.2, 0.7, 0.4), new T.MeshBasicMaterial({ color: 0xfff3cc }));
        fl.position.set(14 + s * 13, 9.2, -26);
        g.add(fl);
      }
    } else if (d.landmark === 'kozhikode' || d.landmark === 'pavilion' || d.landmark === 'wayanad') {
      mkBox(12, 0.5, 8, 0x7c5132, 14, 2.8, -14);
      for (const sx of [-5, 5]) for (const sz of [-3, 3]) mkBox(0.4, 3.2, 0.4, 0x4a2f1d, 14 + sx, 1.4, -14 + sz);
      mkBox(13, 0.9, 9, 0x9b2c20, 14, 5.2, -14);
    } else if (d.landmark === 'cross') {
      mkBox(0.8, 8.5, 0.8, 0xe8e4dc, 14, 4.25, -14);
      mkBox(4.2, 0.8, 0.8, 0xe8e4dc, 14, 6.2, -14);
    }

    this.api.scene.add(g);
    this.chunks.set(code, g);
    return g;
  }

  travelToDistrict(code) {
    const d = this.getDistrict(code);
    this.closeKeralaMap();
    if (window.KERALA_OW?.inInterior) window.KERALA_OW.toggleInterior();
    this.ensureChunk(code);
    if (code === 'KL-07') {
      this.api.travel(7, true);
    } else if (code === 'KL-04') {
      this.api.travel(0, true);
    } else if (code === 'KL-06') {
      this.api.travel(1, true);
    } else if (code === 'KL-03') {
      this.api.travel(6, true);
    } else if (code === 'KL-11') {
      this.api.travel(4, true);
    } else {
      const [wx, wy, wz] = d.world;
      const sy = Math.max(wy, this.api.surface(wx, wz) || wy);
      this.api.setPlayerPos?.(wx, sy + 0.1, wz + 12);
      this.api.setYawPitch?.(0, -0.06);
    }
    this.enterDistrict(d);
  }

  enterDistrict(d) {
    this.current = d;
    this.selectedCode = d.code;
    this.updateDistrictBadge();
    const el = document.getElementById('districtBanner');
    if (el) {
      document.getElementById('dBanTitle').textContent = `${d.code} · ${d.name.toUpperCase()}`;
      document.getElementById('dBanSub').textContent = `${d.ml}  ·  ${d.tagline}  ·  ${d.km} km from Kochi`;
      el.hidden = false;
      this.bannerTimer = 3.8;
    }
  }

  updateDistrictBadge() {
    const b = document.getElementById('gtaDist');
    if (b) b.textContent = `${this.current.code} · ${this.current.name.toUpperCase()}`;
  }

  bindMapTriggers() {
    const worldBtn = document.getElementById('world');
    if (worldBtn) {
      worldBtn.onclick = e => {
        e.preventDefault();
        e.stopPropagation();
        this.openKeralaMap();
      };
    }
    window.addEventListener('keydown', e => {
      if (e.repeat) return;
      if (e.code === 'Escape') {
        this.closeKeralaMap();
      }
    });
  }

  closeKeralaMap() {
    const m = document.getElementById('keralaMapModal');
    if (m) m.hidden = true;
  }

  openKeralaMap() {
    const modal = document.getElementById('keralaMapModal');
    if (!modal) return;
    if (!modal.hidden) {
      this.closeKeralaMap();
      return;
    }
    const sel = this.getDistrict(this.selectedCode);
    const fac = FACTIONS[this.getFaction(sel.code)] || FACTIONS.harbour;
    const priceRows = Object.entries(COMMODITIES)
      .map(([k, info]) => `<div style="display:flex;justify-content:space-between;padding:2px 0;border-bottom:1px solid #ffffff12;font-size:12px"><span>${info.name}</span><b style="color:#8ee8ff">₹${sel.prices[k]}</b></div>`)
      .join('');

    modal.hidden = false;
    modal.innerHTML = `
      <div id="kMapCard">
        <canvas id="kMapCanvas" width="420" height="580"></canvas>
        <div id="kMapSide">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <small style="color:#8ee8ff;font-weight:700;letter-spacing:.08em">ALL 14 DISTRICTS · ${Math.round(this.odometerKm)} KM</small>
            <button id="kMapClose" style="width:28px;height:28px;border-radius:50%;background:#ffffff18">✕</button>
          </div>
          <h2>${sel.code} · ${sel.name}</h2>
          <div style="color:#ffd270;font-size:14px;margin-bottom:4px">${sel.ml}</div>
          <p style="font-size:12px;color:#cfe2db;margin:0 0 8px">${sel.tagline}</p>
          <div style="font-size:12px;margin-bottom:10px">
            <div>Distance from Kochi: <b>${sel.km} km</b></div>
            <div>Territory: <b style="color:${fac.color}">● ${fac.name}</b></div>
          </div>
          <div style="font-size:11px;color:#9cb8b0;letter-spacing:.06em;margin:8px 0 4px">LOCAL MARKET PRICES</div>
          ${priceRows}
          <button class="kBtn" id="kTravel">Travel to ${sel.name}</button>
          <button class="kBtn" id="kGPS">Set GPS Waypoint</button>
          <button class="kBtn" id="kTurf" ${this.getFaction(sel.code) === 'player' ? 'disabled' : ''}>${this.getFaction(sel.code) === 'player' ? 'Territory Controlled ✓' : 'Launch Turf War (+₹400)'}</button>
          <button class="kBtn" id="kTrade">Open Commodity Trade</button>
          <p style="font-size:10px;color:#8ca49d;margin:10px 0 0">Scale note: compressed high-detail Kerala open-world coordinates with authentic highway odometer distances across all 14 districts.</p>
        </div>
      </div>`;

    this.drawKeralaCanvas();
    document.getElementById('kMapClose').onclick = () => this.closeKeralaMap();
    document.getElementById('kTravel').onclick = () => this.travelToDistrict(sel.code);
    document.getElementById('kGPS').onclick = () => {
      if (window.KERALA_OW) {
        window.KERALA_OW.missionWaypoint = { x: sel.world[0], z: sel.world[2], color: '#44d8ff' };
      }
      this.api.notify(`GPS locked → ${sel.code} ${sel.name} (${sel.km} km)`);
      this.closeKeralaMap();
    };
    document.getElementById('kTurf').onclick = () => {
      this.closeKeralaMap();
      window.KERALA_SA?.startTurfWar?.(sel.code);
    };
    document.getElementById('kTrade').onclick = () => {
      this.closeKeralaMap();
      window.KERALA_SA?.openTradeMarket?.(sel.code);
    };

    const canvas = document.getElementById('kMapCanvas');
    canvas.onclick = e => {
      const r = canvas.getBoundingClientRect();
      const nx = (e.clientX - r.left) / r.width;
      const ny = (e.clientY - r.top) / r.height;
      let best = null, bd = 0.09;
      for (const d of KERALA_DISTRICTS) {
        const dist = Math.hypot(d.map[0] - nx, d.map[1] - ny);
        if (dist < bd) { bd = dist; best = d; }
      }
      if (best) {
        this.selectedCode = best.code;
        this.closeKeralaMap();
        this.openKeralaMap();
      }
    };
  }

  drawKeralaCanvas() {
    const c = document.getElementById('kMapCanvas');
    if (!c) return;
    const g = c.getContext('2d');
    const W = c.width, H = c.height;
    g.fillStyle = '#0c2c38';
    g.fillRect(0, 0, W, H);

    // Subtle Arabian Sea wave grid
    g.strokeStyle = '#ffffff0d';
    g.lineWidth = 1;
    for (let y = 0; y < H; y += 36) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }

    // Stylized authentic Kerala state landmass silhouette (narrow north-to-south coastal strip)
    g.beginPath();
    g.moveTo(W * 0.16, H * 0.04);
    g.lineTo(W * 0.34, H * 0.03);
    g.lineTo(W * 0.58, H * 0.14);
    g.lineTo(W * 0.72, H * 0.32);
    g.lineTo(W * 0.85, H * 0.52);
    g.lineTo(W * 0.80, H * 0.74);
    g.lineTo(W * 0.74, H * 0.95);
    g.lineTo(W * 0.60, H * 0.96);
    g.lineTo(W * 0.44, H * 0.74);
    g.lineTo(W * 0.42, H * 0.54);
    g.lineTo(W * 0.28, H * 0.24);
    g.closePath();
    const lg = g.createLinearGradient(0, 0, W, H);
    lg.addColorStop(0, '#1f4d36');
    lg.addColorStop(0.5, '#2b613c');
    lg.addColorStop(1, '#1d4a34');
    g.fillStyle = lg;
    g.fill();
    g.strokeStyle = '#d4c49488';
    g.lineWidth = 2;
    g.stroke();

    // Draw NH-66 Coastal Highway spine connecting south -> north districts
    const nh = ['KL-01', 'KL-02', 'KL-04', 'KL-07', 'KL-08', 'KL-10', 'KL-11', 'KL-13', 'KL-14'];
    g.strokeStyle = '#ffd27088';
    g.lineWidth = 3;
    g.beginPath();
    nh.forEach((code, i) => {
      const d = this.getDistrict(code);
      const px = d.map[0] * W, py = d.map[1] * H;
      if (i === 0) g.moveTo(px, py);
      else g.lineTo(px, py);
    });
    g.stroke();

    // Draw all 14 District nodes with territory ownership rings
    for (const d of KERALA_DISTRICTS) {
      const px = d.map[0] * W, py = d.map[1] * H;
      const fac = FACTIONS[this.getFaction(d.code)] || FACTIONS.harbour;
      const isSel = d.code === this.selectedCode;
      const isCur = d.code === this.current.code;

      if (isSel) {
        g.beginPath();
        g.arc(px, py, 16, 0, Math.PI * 2);
        g.strokeStyle = '#ffffff';
        g.lineWidth = 2;
        g.stroke();
      }
      g.beginPath();
      g.arc(px, py, isCur ? 10 : 8, 0, Math.PI * 2);
      g.fillStyle = fac.color;
      g.fill();
      g.strokeStyle = '#0c1512';
      g.lineWidth = 2;
      g.stroke();

      g.fillStyle = '#ffffff';
      g.font = isSel || isCur ? 'bold 11px sans-serif' : '10px sans-serif';
      g.textAlign = 'left';
      g.fillText(`${d.code} ${d.name.split(' ')[0]}`, px + 13, py + 4);
    }

    // Legend
    let ly = 22;
    g.font = 'bold 11px sans-serif';
    for (const f of Object.values(FACTIONS)) {
      g.fillStyle = f.color;
      g.beginPath();
      g.arc(20, ly - 3, 5, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = '#e6f2ec';
      g.fillText(f.name, 30, ly);
      ly += 17;
    }
  }

  startLoop() {
    let last = performance.now();
    const tick = now => {
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;

      if (this.bannerTimer > 0) {
        this.bannerTimer = Math.max(0, this.bannerTimer - dt);
        if (this.bannerTimer === 0) {
          const el = document.getElementById('districtBanner');
          if (el) el.hidden = true;
        }
      }

      // Highway odometer & dynamic chunk visibility streaming
      const p = this.api.player.position;
      const moveD = p.distanceTo(this.lastPos);
      if (moveD > 0.05 && moveD < 15 && !window.KERALA_OW?.inInterior) {
        this.odometerKm += moveD * 0.025;
      }
      this.lastPos.copy(p);

      // Hide non-nearby district chunks to keep VRAM & draw calls minimal
      for (const [code, g] of this.chunks) {
        if (window.KERALA_OW?.inInterior) { g.visible = false; continue; }
        g.visible = p.distanceTo(g.position) < 280 || code === this.current.code;
      }
      if (this.servicesGroup) this.servicesGroup.visible = !window.KERALA_OW?.inInterior && this.api.getIdx() === 7;

      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}

waitDeps().then(() => {
  const dw = new KeralaDistrictWorld();
  dw.init();
});
