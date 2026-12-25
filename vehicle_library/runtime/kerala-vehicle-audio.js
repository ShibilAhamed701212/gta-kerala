// vehicle_library/runtime/kerala-vehicle-audio.js
// Layered Web Audio API procedural engine & foley synthesizer (inspired by cconsta1/threejs_car_demo).
// 6 distinct Indian vehicle sound profiles: auto_2stroke, retro_car, modern_car, diesel_suv, diesel_bus, bullet_thumper, scooter_cvt.

const PROFILES = {
  auto_2stroke:   { type: 'sawtooth', baseHz: 46, mult: 2.3, lpf: 520, lfoHz: 14, gain: 0.11, hornHz: [420, 520] },
  retro_car:      { type: 'sawtooth', baseHz: 34, mult: 2.6, lpf: 420, lfoHz: 8,  gain: 0.12, hornHz: [360, 445] },
  modern_car:     { type: 'triangle', baseHz: 38, mult: 2.8, lpf: 620, lfoHz: 6,  gain: 0.10, hornHz: [410, 515] },
  diesel_suv:     { type: 'sawtooth', baseHz: 29, mult: 2.4, lpf: 360, lfoHz: 9,  gain: 0.13, hornHz: [340, 420] },
  diesel_bus:     { type: 'sawtooth', baseHz: 24, mult: 2.2, lpf: 290, lfoHz: 7,  gain: 0.16, hornHz: [280, 355] },
  bullet_thumper: { type: 'square',   baseHz: 28, mult: 2.1, lpf: 260, lfoHz: 9,  gain: 0.13, hornHz: [460, 560] },
  scooter_cvt:    { type: 'triangle', baseHz: 54, mult: 2.2, lpf: 780, lfoHz: 0,  gain: 0.08, hornHz: [480, 580] },
};

export class KeralaVehicleAudio {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.engOsc = null;
    this.subOsc = null;
    this.engFilter = null;
    this.engGain = null;
    this.lfo = null;
    this.lfoGain = null;
    this.tyreGain = null;
    this.tyreFilter = null;
    this.sirenOsc = null;
    this.sirenGain = null;
    this.activeProfile = 'modern_car';
    this.muted = false;
    this.lastGear = 1;
    this.lastIndTick = 0;
  }

  ensure() {
    if (this.ctx) {
      if (this.ctx.state === 'suspended') this.ctx.resume().catch(() => {});
      return true;
    }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return false;
    try {
      this.ctx = new AC();
      this.master = this.ctx.createGain();
      this.master.gain.value = 0.0;
      this.master.connect(this.ctx.destination);

      // Engine main + sub harmonic oscillator through lowpass filter
      this.engFilter = this.ctx.createBiquadFilter();
      this.engFilter.type = 'lowpass';
      this.engFilter.frequency.value = 420;
      this.engGain = this.ctx.createGain();
      this.engGain.gain.value = 0.08;
      this.engOsc = this.ctx.createOscillator();
      this.subOsc = this.ctx.createOscillator();
      this.subOsc.type = 'sine';
      this.engOsc.connect(this.engFilter);
      this.subOsc.connect(this.engFilter);
      this.engFilter.connect(this.engGain);
      this.engGain.connect(this.master);

      // Exhaust chug/thump LFO (Bullet dug-dug / Auto 2-stroke buzz!)
      this.lfo = this.ctx.createOscillator();
      this.lfoGain = this.ctx.createGain();
      this.lfoGain.gain.value = 0.02;
      this.lfo.connect(this.lfoGain);
      this.lfoGain.connect(this.engGain.gain);

      // Tyre scrub / rain spray filtered white noise
      const nbuf = this.ctx.createBuffer(1, this.ctx.sampleRate * 2, this.ctx.sampleRate);
      const data = nbuf.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      const noise = this.ctx.createBufferSource();
      noise.buffer = nbuf;
      noise.loop = true;
      this.tyreFilter = this.ctx.createBiquadFilter();
      this.tyreFilter.type = 'bandpass';
      this.tyreFilter.frequency.value = 900;
      this.tyreGain = this.ctx.createGain();
      this.tyreGain.gain.value = 0;
      noise.connect(this.tyreFilter);
      this.tyreFilter.connect(this.tyreGain);
      this.tyreGain.connect(this.master);

      // Emergency siren oscillator
      this.sirenOsc = this.ctx.createOscillator();
      this.sirenOsc.type = 'triangle';
      this.sirenGain = this.ctx.createGain();
      this.sirenGain.gain.value = 0;
      this.sirenOsc.connect(this.sirenGain);
      this.sirenGain.connect(this.master);

      this.engOsc.start();
      this.subOsc.start();
      this.lfo.start();
      noise.start();
      this.sirenOsc.start();
      return true;
    } catch {
      return false;
    }
  }

  setProfile(name) {
    this.activeProfile = PROFILES[name] ? name : 'modern_car';
    if (!this.engOsc) return;
    const pr = PROFILES[this.activeProfile];
    this.engOsc.type = pr.type;
  }

  update(veh, dt = 0.016, wetness = 0) {
    if (!this.ctx || !veh || this.muted) {
      if (this.master) this.master.gain.setTargetAtTime(0, this.ctx.currentTime, 0.08);
      return;
    }
    const now = this.ctx.currentTime;
    const pr = PROFILES[veh.meta.audio_profile] || PROFILES.modern_car;
    if (this.activeProfile !== veh.meta.audio_profile) this.setProfile(veh.meta.audio_profile);

    const rpmNorm = Math.max(0, Math.min(1, (veh.rpm - veh.p.idleRpm) / Math.max(1, veh.p.redlineRpm - veh.p.idleRpm)));
    const freq = pr.baseHz * (1 + rpmNorm * pr.mult);
    this.master.gain.setTargetAtTime(0.65, now, 0.08);
    this.engOsc.frequency.setTargetAtTime(freq, now, 0.04);
    this.subOsc.frequency.setTargetAtTime(freq * 0.5, now, 0.04);
    this.engFilter.frequency.setTargetAtTime(pr.lpf * (0.65 + rpmNorm * 1.4 + veh.input.throttle * 0.45), now, 0.05);
    this.engGain.gain.setTargetAtTime(pr.gain * (0.55 + veh.input.throttle * 0.55), now, 0.05);
    this.lfo.frequency.setTargetAtTime(pr.lfoHz * (0.7 + rpmNorm * 2.2), now, 0.05);
    this.lfoGain.gain.setTargetAtTime(pr.lfoHz > 0 ? pr.gain * 0.35 : 0, now, 0.05);

    // Gear-shift dip transient
    if (veh.gear !== this.lastGear) {
      this.lastGear = veh.gear;
      this.engGain.gain.setTargetAtTime(pr.gain * 0.25, now, 0.02);
    }

    // Tyre scrub + wet spray
    const slipVol = Math.min(0.18, veh.slipAmount * 0.14 + wetness * Math.min(1, veh.speedKmh / 60) * 0.08);
    this.tyreGain.gain.setTargetAtTime(slipVol, now, 0.05);
    this.tyreFilter.frequency.setTargetAtTime(wetness > 0.3 ? 1600 : 880, now, 0.08);

    // Siren wail for Police / 108 Ambulance / Fire Engine
    if (veh.sirenOn) {
      const wail = 620 + Math.sin(now * 6.0) * 260;
      this.sirenOsc.frequency.setTargetAtTime(wail, now, 0.02);
      this.sirenGain.gain.setTargetAtTime(0.09, now, 0.05);
    } else {
      this.sirenGain.gain.setTargetAtTime(0, now, 0.05);
    }

    // Indicator click
    if ((veh.indL || veh.indR) && now - this.lastIndTick > 0.55) {
      this.lastIndTick = now;
      this.playClick();
    }

    // Collision impact thud
    if (veh.impactStrength > 0.22) this.playImpact(veh.impactStrength);
  }

  playHorn(profileName = null) {
    if (!this.ensure()) return;
    const pr = PROFILES[profileName || this.activeProfile] || PROFILES.modern_car;
    const now = this.ctx.currentTime;
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(0.001, now);
    g.gain.exponentialRampToValueAtTime(0.16, now + 0.03);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.42);
    g.connect(this.ctx.destination);
    for (const hz of pr.hornHz) {
      const o = this.ctx.createOscillator();
      o.type = 'sawtooth';
      o.frequency.value = hz;
      o.connect(g);
      o.start(now);
      o.stop(now + 0.44);
    }
  }

  playClick() {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    const o = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    o.frequency.value = 1100;
    g.gain.setValueAtTime(0.05, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.04);
    o.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + 0.045);
  }

  playImpact(strength = 0.5) {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    const o = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(140, now);
    o.frequency.exponentialRampToValueAtTime(36, now + 0.22);
    g.gain.setValueAtTime(Math.min(0.28, strength * 0.30), now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.24);
    o.connect(g); g.connect(this.ctx.destination);
    o.start(now); o.stop(now + 0.25);
  }

  silence() {
    if (this.master && this.ctx) this.master.gain.setTargetAtTime(0, this.ctx.currentTime, 0.08);
  }
}
