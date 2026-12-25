// GTA Kerala — Complete San Andreas Systemic Logic Engine
// Adds Armor, Hunger/Energy, Driving/Combat/Stamina Skills, Criminal Rating,
// Interactive Kochi Services (Petrol Bunk, Pay 'n' Spray, Hospital, Police HQ, Thatukada),
// 4-Slot Weapons (Fists, Lathi, Stun Taser, Night Flare), 3-Wave Gang Territory Turf Wars,
// Auto/Taxi Fare Side Job, Vigilante Police Mode, Traffic Law Enforcement & 14-District Trade.

import { KERALA_DISTRICTS, COMMODITIES, FACTIONS } from './kerala-districts.js';

function waitAll() {
  return new Promise(resolve => {
    const check = () => {
      if (window.KERALA_API && window.KERALA_OW && window.KERALA_DISTRICTS_SYS) resolve();
      else setTimeout(check, 80);
    };
    check();
  });
}

const SERVICE_SPOTS = {
  petrol: { x: -135.2, z: 26, r: 4.8, cost: 50, name: 'Bharat Petrol Bunk' },
  spray: { x: -71.5, z: -18, r: 5.2, cost: 100, name: "Kochi Auto Works · Pay 'n' Spray" },
  hospital: { x: -71.2, z: 36, r: 4.6, cost: 150, name: 'Kochi General Hospital' },
  policeHQ: { x: -136.5, z: -64, r: 4.5, cost: 0, name: 'Kochi Central Police HQ' },
  food: { x: -138.0, z: 13, r: 3.4, cost: 0, name: "Leela's Thatukada" },
};

class KeralaSanAndreas {
  constructor() {
    this.api = window.KERALA_API;
    this.ow = window.KERALA_OW;
    this.dw = window.KERALA_DISTRICTS_SYS;
    this.T = this.api.T;

    this.state = {
      armor: 0,
      hunger: 100,
      drivingSkill: 1.0,
      combatSkill: 1.0,
      staminaSkill: 1.0,
      pendingTurfCash: 0,
      turfTimer: 0,
      taxiStreak: 0,
      cargo: { pepper: 0, cardamom: 0, cashew: 0, coir: 0, tea: 0, chips: 0 },
      food: { chai: 1, pazhampori: 1, biriyani: 0 },
      captured: ['KL-04', 'KL-07'],
    };
    try {
      const saved = JSON.parse(localStorage.getItem('kerala.sa.v1'));
      if (saved) Object.assign(this.state, saved);
    } catch {}
    for (const code of this.state.captured) this.dw.setFaction(code, 'player');

    this.weaponSlot = 1; // 1 Fists, 2 Lathi, 3 Stun Taser, 4 Night Flare
    this.taserBeam = null;
    this.taserTimer = 0;
    this.flareLight = null;
    this.turfWar = null;
    this.sideJob = null;
    this.enemyPool = [];
    this.redLightCD = 0;
  }

  save() {
    try { localStorage.setItem('kerala.sa.v1', JSON.stringify(this.state)); } catch {}
  }

  init() {
    this.buildTaserAndFlare();
    this.installHudExtensions();
    this.bindKeys();
    this.startLoop();
    window.KERALA_SA = this;
  }

  getDrivingMult() {
    return 1 + (this.state.drivingSkill - 1) * 0.045;
  }

  getRating() {
    const score = this.ow.meta.respect + this.api.life.cash * 0.15 + this.state.captured.length * 140;
    if (score >= 2200) return 'King of Kerala';
    if (score >= 1300) return 'Malabar Don';
    if (score >= 700) return 'Ernakulam Boss';
    if (score >= 300) return 'Backwater Hustler';
    return 'Kochi Street Rookie';
  }

  buildTaserAndFlare() {
    const T = this.T;
    this.taserBeam = new T.Mesh(
      new T.CylinderGeometry(0.025, 0.04, 9.0, 6).rotateX(Math.PI / 2),
      new T.MeshBasicMaterial({ color: 0x3ef0ff, transparent: true, opacity: 0.9 })
    );
    this.taserBeam.visible = false;
    this.api.scene.add(this.taserBeam);

    this.flareLight = new T.PointLight(0xffcb80, 0, 18, 1.3);
    this.api.scene.add(this.flareLight);
  }

  installHudExtensions() {
    const bar = document.getElementById('owBar');
    if (bar) {
      const mBtn = document.createElement('button');
      mBtn.id = 'owMap14';
      mBtn.textContent = '14 Districts';
      mBtn.title = 'All 14 Kerala Districts Map (M)';
      mBtn.onclick = () => this.dw.openKeralaMap();

      const sBtn = document.createElement('button');
      sBtn.id = 'owStats';
      sBtn.textContent = 'Stats & Jobs';
      sBtn.title = 'San Andreas Stats, Jobs & Trade (K)';
      sBtn.onclick = () => this.openStatsPanel();

      bar.prepend(mBtn, sBtn);
    }
  }

  selectWeapon(slot) {
    this.weaponSlot = slot;
    if (slot === 1) this.ow.setWeapon('fists', false);
    else if (slot === 2) this.ow.setWeapon('lathi', false);
    else this.ow.setWeapon('fists', false);
    const names = { 1: 'Fists [1]', 2: 'Lathi [2]', 3: 'Stun Taser [3]', 4: 'Night Flare [4]' };
    const wpEl = document.getElementById('gtaWeapon');
    if (wpEl) wpEl.textContent = names[slot] || 'Fists [1]';
    this.api.notify('Equipped · ' + names[slot]);
  }

  useActiveWeapon() {
    if (this.api.isDriving() || this.ow.inInterior) return;
    if (this.weaponSlot === 3) {
      // Stun Taser: glowing cyan electric arc up to 9m!
      const p = this.api.player.position;
      const yaw = this.api.getYaw();
      const fx = Math.sin(yaw), fz = -Math.cos(yaw);
      this.taserBeam.position.set(p.x + fx * 4.5, p.y + 1.25, p.z + fz * 4.5);
      this.taserBeam.rotation.y = -yaw;
      this.taserBeam.visible = true;
      this.taserTimer = 0.22;
      this.ow.audio.play('hit', 0.3);

      // Hit turf war enemies first
      let hit = false;
      if (this.turfWar) {
        for (const e of this.turfWar.enemies) {
          if (e.hp > 0 && e.root.position.distanceTo(p) < 9.5) {
            e.hp -= 55;
            e.stun = 3.0;
            hit = true;
          }
        }
      }
      if (!hit) {
        for (const n of this.api.citizens) {
          if (n.root.position.distanceTo(p) < 9.0) {
            n.flee = 10;
            n.hitFlash = 1.2;
            n.fleeDir = n.root.position.z >= p.z ? 1 : -1;
            this.api.report(n.role === 'Kerala Police' ? 2 : 1, 'Taser Assault');
            this.api.notify('⚡ Stunned! ' + n.name + ' fled!');
            hit = true;
            break;
          }
        }
      }
    } else if (this.weaponSlot === 4) {
      this.api.notify('Night Flare illuminating Kochi street!');
    } else {
      // Also hit turf war rivals on melee
      if (this.turfWar) {
        const p = this.api.player.position;
        const dmg = 34 + this.state.combatSkill * 6;
        for (const e of this.turfWar.enemies) {
          if (e.hp > 0 && e.root.position.distanceTo(p) < 2.8) {
            e.hp -= dmg;
            e.flash = 0.45;
            this.ow.audio.play('hit', 0.35);
            this.state.combatSkill = Math.min(10, this.state.combatSkill + 0.08);
            this.save();
          }
        }
      }
    }
  }

  onCrashDamage(spd) {
    const raw = Math.max(0, (spd - 4) * 2.2);
    if (this.state.armor > 0) {
      const ab = Math.min(this.state.armor, raw);
      this.state.armor -= ab;
      this.ow.health = Math.max(0, this.ow.health - (raw - ab));
    } else {
      this.ow.health = Math.max(0, this.ow.health - raw);
    }
    this.save();
    if (this.ow.health <= 0) this.triggerWasted();
  }

  triggerWasted() {
    this.ow.health = 100;
    this.state.hunger = Math.max(60, this.state.hunger);
    const bill = Math.min(this.api.life.cash, 80);
    this.api.life.cash -= bill;
    this.api.clearLaw();
    if (this.api.isDriving()) this.api.park();
    this.api.travel(7, true);
    this.api.setPlayerPos(-72, this.api.streetY + 0.05, 36); // Respawn at Kochi General Hospital!
    this.ow.failMission?.('Wasted');
    this.turfWar = null;
    this.clearEnemies();
    this.ow.showSplash('WASTED', `Kochi General Hospital · Medical bill −₹${bill}`, '#ff453a', 3.4);
    this.api.saveRun();
    this.save();
  }

  clearEnemies() {
    for (const e of this.enemyPool) this.api.scene.remove(e.root);
    this.enemyPool = [];
  }

  // Real 3-Wave Gang Territory Turf War!
  startTurfWar(code) {
    const d = this.dw.getDistrict(code);
    const fac = this.dw.getFaction(code);
    if (fac === 'player') {
      this.api.notify(`${d.name} is already controlled by your crew!`);
      return;
    }
    this.clearEnemies();
    if (this.api.getIdx() !== 7) this.api.travel(7, true);
    this.turfWar = {
      code,
      name: d.name,
      faction: fac,
      wave: 1,
      maxWaves: 3,
      enemies: [],
    };
    this.spawnTurfWave();
    this.api.notify(`TURF WAR · ${d.name} — Defeat Wave 1/3!`);
  }

  spawnTurfWave() {
    if (!this.turfWar) return;
    const count = 2 + this.turfWar.wave;
    const fCol = FACTIONS[this.turfWar.faction]?.hex || 0x9b1f28;
    const p = this.api.player.position;
    for (let i = 0; i < count; i++) {
      const npc = this.api.buildKeralaHuman('casual_m', fCol);
      const ang = (i / count) * Math.PI * 2;
      npc.root.position.set(p.x + Math.cos(ang) * 9.5, this.api.streetY, p.z + Math.sin(ang) * 9.5);
      this.api.scene.add(npc.root);
      const rec = { ...npc, hp: 70 + this.turfWar.wave * 15, stun: 0, flash: 0, atkCD: 0.8 };
      this.turfWar.enemies.push(rec);
      this.enemyPool.push(rec);
    }
  }

  // Infinite Auto/Taxi Fare Side Job
  startTaxiJob() {
    const car = this.api.getDriving();
    if (!car || !['sedan', 'auto'].includes(car.variant)) {
      this.api.notify('Get into a Yellow Sedan or Auto-Rickshaw first!');
      return;
    }
    this.sideJob = {
      type: 'taxi',
      stage: 'pickup',
      pickup: { x: -130, z: 18 },
      dropoff: { x: -78, z: -48 },
      timer: 55,
    };
    this.api.notify('Taxi Fare · Pick up passenger at Market Road!');
  }

  // Infinite Vigilante Police Mode
  startVigilanteJob() {
    if (this.api.getIdx() !== 7) this.api.travel(7, true);
    const p = this.api.player.position;
    const rogue = this.api.buildKeralaHuman('casual_m', 0x222026);
    rogue.root.position.set(p.x + 4, this.api.streetY, p.z - 22);
    this.api.scene.add(rogue.root);
    this.sideJob = {
      type: 'vigilante',
      target: { ...rogue, hp: 100, dir: -1 },
      timer: 60,
    };
    this.enemyPool.push(this.sideJob.target);
    this.api.notify('Vigilante Dispatch · Intercept the fleeing suspect! (+₹200)');
  }

  checkServiceInteraction() {
    const p = this.api.player.position;
    const car = this.api.getDriving();

    // 1. Bharat Petrol Bunk
    if (Math.hypot(p.x - SERVICE_SPOTS.petrol.x, p.z - SERVICE_SPOTS.petrol.z) < SERVICE_SPOTS.petrol.r) {
      if (car && this.api.life.cash >= 50) {
        this.api.life.cash -= 50;
        car.fuel = 100;
        this.api.saveRun();
        this.api.notify('Bharat Petrol Bunk · Tank Filled 100% (−₹50)');
      } else this.api.notify('Bring a vehicle (₹50) to Bharat Petrol Bunk!');
      return true;
    }
    // 2. Pay 'n' Spray Garage
    if (Math.hypot(p.x - SERVICE_SPOTS.spray.x, p.z - SERVICE_SPOTS.spray.z) < SERVICE_SPOTS.spray.r) {
      if (car && this.api.life.cash >= 100) {
        this.api.life.cash -= 100;
        car.hp = 100;
        car.fuel = Math.min(100, (car.fuel || 0) + 25);
        this.api.clearLaw();
        this.api.saveRun();
        this.api.notify("Pay 'n' Spray · Repaired, Resprayed & Wanted Heat Cleared (−₹100)");
      } else this.api.notify("Bring a vehicle (₹100) to Pay 'n' Spray!");
      return true;
    }
    // 3. Kochi General Hospital (Medkit + Armor Vest)
    if (Math.hypot(p.x - SERVICE_SPOTS.hospital.x, p.z - SERVICE_SPOTS.hospital.z) < SERVICE_SPOTS.hospital.r) {
      if (this.api.life.cash >= 150) {
        this.api.life.cash -= 150;
        this.ow.health = 100;
        this.state.armor = 100;
        this.save();
        this.api.saveRun();
        this.api.notify('Kochi Hospital · Health 100% & Armor Vest Equipped (−₹150)');
      } else this.api.notify('Need ₹150 for Hospital Armor Vest & Medkit!');
      return true;
    }
    return false;
  }

  openTradeMarket(code = null) {
    const d = this.dw.getDistrict(code || this.dw.current.code);
    const rows = Object.entries(COMMODITIES).map(([k, info]) => {
      const price = d.prices[k];
      const own = this.state.cargo[k] || 0;
      return `<div style="display:flex;align-items:center;gap:6px;padding:5px 0;border-bottom:1px solid #ffffff14;font-size:12px">
        <span style="flex:1">${info.name} <small>(${own})</small></span>
        <b style="color:#8ee8ff">₹${price}</b>
        <button class="item" style="width:auto;padding:4px 8px" data-buy="${k}">Buy</button>
        <button class="item" style="width:auto;padding:4px 8px" data-sell="${k}" ${own ? '' : 'disabled'}>Sell</button>
      </div>`;
    }).join('');
    this.api.openPanel(`<small>${d.code} · ${d.name.toUpperCase()} MARKET</small><h2>Kerala Trade Exchange</h2><p style="font-size:11px;margin:0 0 8px">Wallet ₹${this.api.life.cash} · Buy cheap in hills/backwaters, sell high in Kochi/Kozhikode!</p>${rows}<button class="item" id="saOpenMap" style="margin-top:10px">← Open 14-District Map</button>`);
    document.querySelectorAll('[data-buy]').forEach(b => {
      b.onclick = () => {
        const k = b.dataset.buy, pr = d.prices[k];
        if (this.api.life.cash >= pr) {
          this.api.life.cash -= pr;
          this.state.cargo[k] = (this.state.cargo[k] || 0) + 1;
          this.api.saveRun();
          this.save();
          this.openTradeMarket(d.code);
        } else this.api.notify('Not enough cash!');
      };
    });
    document.querySelectorAll('[data-sell]').forEach(b => {
      b.onclick = () => {
        const k = b.dataset.sell, pr = d.prices[k];
        if ((this.state.cargo[k] || 0) > 0) {
          this.api.life.cash += pr;
          this.state.cargo[k]--;
          this.ow.meta.respect += 8;
          this.api.saveRun();
          this.save();
          this.openTradeMarket(d.code);
        }
      };
    });
    document.getElementById('saOpenMap').onclick = () => { this.api.hidePanel(); this.dw.openKeralaMap(); };
  }

  openStatsPanel() {
    const html = `
      <small>CRIMINAL RATING · ${this.getRating().toUpperCase()}</small>
      <h2>San Andreas Stats &amp; Jobs</h2>
      <div style="font-size:12px;line-height:1.8;margin-bottom:10px">
        <div>Territories Controlled: <b>${this.state.captured.length} / 14 Districts</b></div>
        <div>Odometer Driven: <b>${this.dw.odometerKm.toFixed(1)} km</b></div>
        <div>Driving Skill: <b>${this.state.drivingSkill.toFixed(1)} / 10</b></div>
        <div>Combat Skill: <b>${this.state.combatSkill.toFixed(1)} / 10</b></div>
        <div>Stamina Skill: <b>${this.state.staminaSkill.toFixed(1)} / 10</b></div>
        <div>Hunger / Energy: <b>${Math.round(this.state.hunger)}%</b> · Armor: <b>${Math.round(this.state.armor)}%</b></div>
      </div>
      <button class="item" id="saEat">Eat Malabar Biriyani · ₹90 (Full HP + 100% Energy)</button>
      <button class="item" id="saCollect">Collect Turf Income · ₹${this.state.pendingTurfCash}</button>
      <button class="item" id="saTaxi">Start Auto/Taxi Fare Mode (CapsLock)</button>
      <button class="item" id="saVig">Start Vigilante Police Bounty (+₹200)</button>
      <button class="item" id="saTrade">14-District Commodity Trade</button>
      <button class="item" id="saTurf">Launch Harbour Turf War (+₹400)</button>`;
    this.api.openPanel(html);

    document.getElementById('saEat').onclick = () => {
      if (this.api.life.cash >= 90) {
        this.api.life.cash -= 90;
        this.ow.health = 100;
        this.state.hunger = 100;
        this.ow.stamina = 100;
        this.api.saveRun();
        this.save();
        this.api.notify('Malabar Biriyani! Health & Energy 100%');
        this.openStatsPanel();
      } else this.api.notify('Need ₹90 for Malabar Biriyani!');
    };
    document.getElementById('saCollect').onclick = () => {
      if (this.state.pendingTurfCash > 0) {
        this.api.life.cash += this.state.pendingTurfCash;
        this.api.notify(`Collected ₹${this.state.pendingTurfCash} Turf Income!`);
        this.state.pendingTurfCash = 0;
        this.api.saveRun();
        this.save();
        this.openStatsPanel();
      }
    };
    document.getElementById('saTaxi').onclick = () => { this.api.hidePanel(); this.startTaxiJob(); };
    document.getElementById('saVig').onclick = () => { this.api.hidePanel(); this.startVigilanteJob(); };
    document.getElementById('saTrade').onclick = () => this.openTradeMarket();
    document.getElementById('saTurf').onclick = () => { this.api.hidePanel(); this.startTurfWar('KL-08'); };
  }

  bindKeys() {
    window.addEventListener('keydown', e => {
      if (e.repeat) return;
      if (e.code === 'Digit1') this.selectWeapon(1);
      else if (e.code === 'Digit2') this.selectWeapon(2);
      else if (e.code === 'Digit3') this.selectWeapon(3);
      else if (e.code === 'Digit4') this.selectWeapon(4);
      else if (e.code === 'KeyG') this.useActiveWeapon();
      else if (e.code === 'KeyK') this.openStatsPanel();
      else if (e.code === 'CapsLock') this.startTaxiJob();
      else if (e.code === 'KeyE') this.checkServiceInteraction();
    });
  }

  startLoop() {
    let last = performance.now();
    const tick = now => {
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;

      // Update extra GTA bars (Armor & Hunger)
      const arEl = document.getElementById('arFill');
      const hgEl = document.getElementById('hgFill');
      if (arEl) arEl.style.width = `${Math.max(0, Math.min(100, this.state.armor))}%`;
      if (hgEl) hgEl.style.width = `${Math.max(0, Math.min(100, this.state.hunger))}%`;

      // Hunger drain & skill progression
      if (!this.ow.inInterior) {
        this.state.hunger = Math.max(0, this.state.hunger - dt * 0.25);
        if (this.api.isDriving() && Math.abs(this.api.getSpeed()) > 10) {
          this.state.drivingSkill = Math.min(10, this.state.drivingSkill + dt * 0.045);
        }
        if (this.api.isSprinting() && this.api.getPace() > 0.15) {
          this.state.staminaSkill = Math.min(10, this.state.staminaSkill + dt * 0.05);
        }
      }

      // Passive Turf Income every 60s
      this.state.turfTimer += dt;
      if (this.state.turfTimer >= 60) {
        this.state.turfTimer = 0;
        const inc = this.state.captured.length * 150;
        this.state.pendingTurfCash += inc;
        this.save();
      }

      // Taser & Night Flare effects
      if (this.taserTimer > 0) {
        this.taserTimer = Math.max(0, this.taserTimer - dt);
        if (this.taserTimer === 0 && this.taserBeam) this.taserBeam.visible = false;
      }
      if (this.flareLight) {
        const on = this.weaponSlot === 4 && !this.api.isDriving();
        this.flareLight.intensity = on ? 16 : 0;
        if (on) {
          const p = this.api.player.position;
          this.flareLight.position.set(p.x, p.y + 1.8, p.z);
        }
      }

      // Update active Turf War AI enemies
      if (this.turfWar) {
        const p = this.api.player.position;
        let alive = 0;
        for (const e of this.turfWar.enemies) {
          if (e.hp <= 0) { e.root.visible = false; continue; }
          alive++;
          if (e.stun > 0) { e.stun -= dt; continue; }
          const dx = p.x - e.root.position.x, dz = p.z - e.root.position.z;
          const dist = Math.hypot(dx, dz);
          if (dist > 1.45) {
            e.root.position.x += (dx / dist) * dt * 2.8;
            e.root.position.z += (dz / dist) * dt * 2.8;
            e.root.rotation.y = Math.atan2(dx, dz);
            const sw = Math.sin(now * 0.012) * 0.5;
            e.legs[0].rotation.x = sw; e.legs[1].rotation.x = -sw;
          } else {
            e.atkCD -= dt;
            if (e.atkCD <= 0) {
              e.atkCD = 1.1;
              if (this.state.armor > 0) this.state.armor = Math.max(0, this.state.armor - 9);
              else this.ow.health = Math.max(0, this.ow.health - 9);
              if (this.ow.health <= 0) { this.triggerWasted(); break; }
            }
          }
        }
        if (this.turfWar && alive === 0) {
          if (this.turfWar.wave < this.turfWar.maxWaves) {
            this.turfWar.wave++;
            this.spawnTurfWave();
            this.api.notify(`Wave ${this.turfWar.wave}/3 incoming!`);
          } else {
            const code = this.turfWar.code, nm = this.turfWar.name;
            this.dw.setFaction(code, 'player');
            if (!this.state.captured.includes(code)) this.state.captured.push(code);
            this.api.life.cash += 400;
            this.ow.meta.respect += 200;
            this.api.saveRun();
            this.ow.saveMeta();
            this.save();
            this.clearEnemies();
            this.turfWar = null;
            this.ow.showSplash('TERRITORY CAPTURED', `${nm} now belongs to Kochi Crew · +₹400 · +200 Respect`, '#5ce66d', 3.8);
          }
        }
      }

      // Update Taxi / Vigilante side job
      if (this.sideJob) {
        const p = this.api.player.position;
        this.sideJob.timer -= dt;
        if (this.sideJob.timer <= 0) {
          this.api.notify('Side job timed out!');
          if (this.sideJob.target) this.api.scene.remove(this.sideJob.target.root);
          this.sideJob = null;
        } else if (this.sideJob.type === 'taxi') {
          const wp = this.sideJob.stage === 'pickup' ? this.sideJob.pickup : this.sideJob.dropoff;
          this.ow.missionWaypoint = { x: wp.x, z: wp.z, color: '#44d8ff' };
          if (Math.hypot(p.x - wp.x, p.z - wp.z) < 6.5) {
            if (this.sideJob.stage === 'pickup') {
              this.sideJob.stage = 'dropoff';
              this.sideJob.timer = 50;
              this.api.notify('Passenger boarded! Drop off at Jose’s Junction!');
            } else {
              this.state.taxiStreak++;
              const fare = Math.round(140 * Math.min(2, 1 + (this.state.taxiStreak - 1) * 0.25));
              this.api.life.cash += fare;
              this.ow.meta.respect += 30;
              this.api.saveRun();
              this.ow.saveMeta();
              this.api.notify(`Taxi Fare Paid! +₹${fare} (Streak x${this.state.taxiStreak})`);
              this.sideJob = null;
              this.ow.missionWaypoint = null;
            }
          }
        } else if (this.sideJob.type === 'vigilante' && this.sideJob.target) {
          const t = this.sideJob.target;
          t.root.position.z += t.dir * dt * 2.4;
          if (t.root.position.z < -75 || t.root.position.z > 45) t.dir *= -1;
          this.ow.missionWaypoint = { x: t.root.position.x, z: t.root.position.z, color: '#ff453a' };
          if (t.root.position.distanceTo(p) < 3.2) {
            this.api.scene.remove(t.root);
            this.api.life.cash += 200;
            this.ow.meta.respect += 40;
            this.api.saveRun();
            this.ow.saveMeta();
            this.api.notify('Suspect Apprehended! +₹200 Bounty · +40 Respect');
            this.sideJob = null;
            this.ow.missionWaypoint = null;
          }
        }
      }

      // Red-light law check near SI Rajesh
      this.redLightCD = Math.max(0, this.redLightCD - dt);
      if (this.api.isDriving() && Math.abs(this.api.getSpeed()) > 5 && this.redLightCD <= 0) {
        const cycle = (now * 0.00025) % 3;
        const isRed = cycle >= 1.7;
        const p = this.api.player.position;
        if (isRed && Math.abs(p.z + 22) < 2.2) {
          const copNear = this.api.citizens.some(n => n.role === 'Kerala Police' && n.root.position.distanceTo(p) < 24);
          if (copNear) {
            this.redLightCD = 12;
            this.api.report(1, 'Red Light Violation');
          }
        }
      }

      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}

waitAll().then(() => {
  const sa = new KeralaSanAndreas();
  sa.init();
});
