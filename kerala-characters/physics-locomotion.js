// kerala-characters/physics-locomotion.js
// GTA: San Andreas-inspired Character Physics, Analytical 2-Bone Foot IK, 13-State Locomotion FSM,
// Damped Spring-Physics Ragdoll Knockdown & Push-Up Recovery, Dynamic Cloth & Living Crowd AI.

// Analytical 2-bone cosine-law IK solver returning hip & knee flexion angles
export function solveTwoBoneIK(dist, l1, l2) {
  const d = Math.max(0.08, Math.min(l1 + l2 - 0.004, dist));
  const cosHip = Math.max(-1, Math.min(1, (d * d + l1 * l1 - l2 * l2) / (2 * d * l1)));
  const cosKnee = Math.max(-1, Math.min(1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)));
  return {
    hipAngle: Math.acos(cosHip),
    kneeAngle: Math.PI - Math.acos(cosKnee),
  };
}

function dampAngle(cur, target, lambda, dt) {
  const diff = Math.atan2(Math.sin(target - cur), Math.cos(target - cur));
  return cur + diff * (1 - Math.exp(-lambda * dt));
}

function dampVal(cur, target, lambda, dt) {
  return cur + (target - cur) * (1 - Math.exp(-lambda * dt));
}

export class SanAndreasCharacterController {
  constructor(THREE, charData, opts = {}) {
    this.THREE = THREE;
    this.char = charData;
    this.j = charData.joints;
    this.def = charData.def;
    this.getGroundY = opts.getGroundY || (() => 0);

    // Kinematic / Physics state
    this.pos = charData.root.position;
    this.vel = new THREE.Vector3();
    this.yaw = opts.yaw ?? 0;
    this.yawVel = 0;
    this.bankRoll = 0;
    this.grounded = true;
    this.landSpringY = 0;
    this.landSpringV = 0;

    // Locomotion & FSM
    this.state = opts.initialState || 'idle';
    this.forcedState = null;
    this.phase = Math.random() * Math.PI * 2;
    this.stateTime = 0;
    this.comboStep = 0;
    this.comboTimer = 0;
    this.lookTarget = null;
    this.speech = '';
    this.speechTimer = 0;

    // Blinking
    this.blinkTimer = 1.5 + Math.random() * 3.5;
    this.blinkAmt = 0;

    // Secondary pendulum (pallu / braid / thorthu towel)
    this.secAngle = 0;
    this.secVel = 0;

    // Damped spring-physics ragdoll knockdown state
    this.ragdoll = {
      active: false,
      timer: 0,
      recovering: false,
      recProgress: 0,
      bodyPitch: 0,
      bodyPitchVel: 0,
      bodyRoll: 0,
      bodyRollVel: 0,
      impactDir: 1, // 1 = backward, -1 = forward
    };

    // Debug skeleton lines
    this._buildSkeletonOverlay();
  }

  _buildSkeletonOverlay() {
    const THREE = this.THREE;
    const g = this.char.skeletonHelperGroup;
    const dotGeo = new THREE.SphereGeometry(0.025, 8, 6);
    const dotMat = new THREE.MeshBasicMaterial({ color: 0x3ef0ff, depthTest: false, transparent: true, opacity: 0.9 });
    const boneMat = new THREE.LineBasicMaterial({ color: 0xffcf42, depthTest: false });
    const pairs = [
      ['pelvis', 'spineLower'], ['spineLower', 'chest'], ['chest', 'neck'], ['neck', 'head'],
      ['chest', 'shoulderL'], ['shoulderL', 'forearmL'], ['forearmL', 'handL'],
      ['chest', 'shoulderR'], ['shoulderR', 'forearmR'], ['forearmR', 'handR'],
      ['pelvis', 'thighL'], ['thighL', 'shinL'], ['shinL', 'footL'],
      ['pelvis', 'thighR'], ['thighR', 'shinR'], ['shinR', 'footR'],
    ];
    this._skelNodes = [];
    for (const [a, b] of pairs) {
      if (!this.j[a] || !this.j[b]) continue;
      const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]);
      const line = new THREE.Line(geo, boneMat);
      g.add(line);
      this._skelNodes.push({ a: this.j[a], b: this.j[b], line });
      const dot = new THREE.Mesh(dotGeo, dotMat);
      g.add(dot);
      this._skelNodes.push({ a: this.j[b], b: null, dot });
    }
  }

  setSkeletonVisible(v) {
    this.char.skeletonHelperGroup.visible = !!v;
  }

  setState(next) {
    this.forcedState = next;
    this.state = next;
    this.stateTime = 0;
    if (next === 'punch_combo') {
      this.comboStep = (this.comboStep % 3) + 1;
      this.comboTimer = 0.62;
    } else if (next === 'knockdown') {
      this.applyImpulse(-Math.sin(this.yaw) * 4.2, 3.2, -Math.cos(this.yaw) * 4.2, 1.0);
    } else if (next === 'jump' && this.grounded) {
      this.vel.y = 6.6;
      this.grounded = false;
    }
  }

  applyImpulse(ix, iy, iz, strength = 1.0) {
    this.vel.x += ix * strength;
    this.vel.y += iy * strength;
    this.vel.z += iz * strength;
    this.grounded = false;
    this.ragdoll.active = true;
    this.ragdoll.recovering = false;
    this.ragdoll.timer = 2.0;
    this.ragdoll.recProgress = 0;
    this.ragdoll.impactDir = 1;
    this.ragdoll.bodyPitchVel = -5.8 * strength;
    this.ragdoll.bodyRollVel = (Math.random() - 0.5) * 4.0;
    this.state = 'knockdown';
    this.forcedState = null;
  }

  triggerStagger(fromX, fromZ) {
    if (this.ragdoll.active) return;
    const dx = this.pos.x - fromX, dz = this.pos.z - fromZ;
    const len = Math.max(0.01, Math.hypot(dx, dz));
    this.vel.x += (dx / len) * 3.8;
    this.vel.z += (dz / len) * 3.8;
    this.state = 'stagger';
    this.stateTime = 0;
  }

  triggerComboHit() {
    if (this.ragdoll.active) return;
    this.state = 'punch_combo';
    this.forcedState = 'punch_combo';
    this.comboStep = (this.comboStep % 3) + 1;
    this.comboTimer = 0.56;
    this.stateTime = 0;
  }

  say(text, dur = 3.2) {
    this.speech = text;
    this.speechTimer = dur;
  }

  update(dt, input = null) {
    const dtC = Math.min(0.05, Math.max(0.001, dt));
    this.stateTime += dtC;
    if (this.speechTimer > 0) this.speechTimer = Math.max(0, this.speechTimer - dtC);

    // ===== RAGDOLL KNOCKDOWN & PUSH-UP RECOVERY =====
    if (this.ragdoll.active) {
      this._updateRagdoll(dtC);
      this._updateClothAndSecondary(dtC, 0);
      this._updateOverlay();
      return;
    }

    // ===== MOVEMENT PHYSICS & INERTIA =====
    const def = this.def;
    let moveX = 0, moveZ = 0, wantSprint = false, wantRun = false, wantCrouch = false;

    if (input) {
      moveX = input.moveX || 0;
      moveZ = input.moveZ || 0;
      wantSprint = !!input.sprint;
      wantRun = !!input.run;
      wantCrouch = !!input.crouch;
      if (input.jump && this.grounded) {
        this.vel.y = 6.6;
        this.grounded = false;
        this.state = 'jump';
        this.forcedState = null;
      }
      if (Math.hypot(moveX, moveZ) > 0.08 && this.forcedState !== 'punch_combo') {
        this.forcedState = null;
      }
    }

    const inputMag = Math.min(1, Math.hypot(moveX, moveZ));
    let targetSpeed = 0;
    if (inputMag > 0.05) {
      targetSpeed = wantCrouch ? 0.9 : wantSprint ? def.sprintSpeed : wantRun ? def.runSpeed : def.walkSpeed;
    } else if (this.forcedState === 'walk') targetSpeed = def.walkSpeed;
    else if (this.forcedState === 'run') targetSpeed = def.runSpeed;
    else if (this.forcedState === 'sprint') targetSpeed = def.sprintSpeed;
    else if (this.forcedState === 'flee') targetSpeed = def.sprintSpeed * 0.92;

    const dirX = inputMag > 0.05 ? moveX / inputMag : Math.sin(this.yaw);
    const dirZ = inputMag > 0.05 ? moveZ / inputMag : Math.cos(this.yaw);

    if (inputMag > 0.05) {
      const targetYaw = Math.atan2(dirX, dirZ);
      const prevYaw = this.yaw;
      this.yaw = dampAngle(this.yaw, targetYaw, wantSprint ? 10 : 8, dtC);
      this.yawVel = Math.atan2(Math.sin(this.yaw - prevYaw), Math.cos(this.yaw - prevYaw)) / dtC;
    } else {
      this.yawVel = dampVal(this.yawVel, 0, 8, dtC);
    }

    const accel = this.grounded ? (inputMag > 0.05 ? 16 : 11) : 4.5;
    const tx = inputMag > 0.05 ? dirX * targetSpeed * inputMag : 0;
    const tz = inputMag > 0.05 ? dirZ * targetSpeed * inputMag : 0;
    if (!input && this.forcedState === 'stagger') {
      this.vel.x = dampVal(this.vel.x, 0, 5, dtC);
      this.vel.z = dampVal(this.vel.z, 0, 5, dtC);
    } else {
      this.vel.x = dampVal(this.vel.x, tx, accel, dtC);
      this.vel.z = dampVal(this.vel.z, tz, accel, dtC);
    }

    // Gravity & Ground Collision + Landing Knee-Compression Spring
    this.vel.y -= 18 * dtC;
    this.pos.x += this.vel.x * dtC;
    this.pos.y += this.vel.y * dtC;
    this.pos.z += this.vel.z * dtC;

    const groundY = this.getGroundY(this.pos.x, this.pos.z);
    if (this.pos.y <= groundY) {
      if (!this.grounded && this.vel.y < -2.2) {
        this.landSpringV = Math.max(-1.6, this.vel.y * 0.14);
      }
      this.pos.y = groundY;
      this.vel.y = 0;
      this.grounded = true;
    } else if (this.pos.y > groundY + 0.12) {
      this.grounded = false;
    }

    // Spring-damper landing squash
    const springF = -110 * this.landSpringY - 14 * this.landSpringV;
    this.landSpringV += springF * dtC;
    this.landSpringY += this.landSpringV * dtC;

    const hSpeed = Math.hypot(this.vel.x, this.vel.z);

    // State selection
    if (this.comboTimer > 0) {
      this.comboTimer = Math.max(0, this.comboTimer - dtC);
      this.state = 'punch_combo';
      if (this.comboTimer === 0 && this.forcedState === 'punch_combo') this.forcedState = null;
    } else if (this.state === 'stagger' && this.stateTime < 0.55) {
      // stay staggering
    } else if (this.forcedState) {
      this.state = this.forcedState;
    } else if (!this.grounded) {
      this.state = this.vel.y > 0.5 ? 'jump' : 'fall';
    } else if (wantCrouch) {
      this.state = 'crouch';
    } else if (hSpeed > def.sprintSpeed * 0.8) {
      this.state = 'sprint';
    } else if (hSpeed > def.runSpeed * 0.6) {
      this.state = 'run';
    } else if (hSpeed > 0.15) {
      this.state = 'walk';
    } else {
      this.state = 'idle';
    }

    // Turn-rate torso banking roll
    const targetBank = Math.max(-0.22, Math.min(0.22, -this.yawVel * Math.min(1, (hSpeed || targetSpeed) / 5) * 0.08));
    this.bankRoll = dampVal(this.bankRoll, targetBank, 9, dtC);

    this.char.root.rotation.set(0, this.yaw, 0);

    // Advance gait phase smoothly
    const effSpeed = inputMag > 0.05 ? hSpeed : targetSpeed;
    this.phase += dtC * (effSpeed > 0.1 ? 3.2 + effSpeed * 1.65 : 1.7);

    // Apply pose for current state
    this._applyPose(dtC, effSpeed, groundY);
    this._updateFaceAndBlink(dtC);
    this._updateClothAndSecondary(dtC, effSpeed);
    this._updateOverlay();
  }

  _updateRagdoll(dt) {
    const r = this.ragdoll;
    this.vel.y -= 18 * dt;
    this.pos.x += this.vel.x * dt;
    this.pos.y += this.vel.y * dt;
    this.pos.z += this.vel.z * dt;
    this.vel.x *= Math.exp(-3.6 * dt);
    this.vel.z *= Math.exp(-3.6 * dt);

    const gy = this.getGroundY(this.pos.x, this.pos.z);
    if (this.pos.y < gy) {
      this.pos.y = gy;
      if (this.vel.y < -1.5) this.vel.y = -this.vel.y * 0.25;
      else this.vel.y = 0;
      this.vel.x *= Math.exp(-7 * dt);
      this.vel.z *= Math.exp(-7 * dt);
    }

    const j = this.j;
    if (!r.recovering) {
      // Damped rotational spring collapse onto the ground
      const targetPitch = -Math.PI * 0.49;
      r.bodyPitchVel += ((targetPitch - r.bodyPitch) * 28 - r.bodyPitchVel * 5.2) * dt;
      r.bodyPitch += r.bodyPitchVel * dt;
      r.bodyRollVel += ((0.14 - r.bodyRoll) * 18 - r.bodyRollVel * 5.0) * dt;
      r.bodyRoll += r.bodyRollVel * dt;

      // Grounded pelvis drop so body lies ON ground, never sinking below it
      const fallFrac = Math.max(0, Math.min(1, Math.abs(r.bodyPitch) / (Math.PI * 0.49)));
      j.pelvis.position.y = dampVal(j.pelvis.position.y, 0.92 - fallFrac * 0.78, 12, dt);
      j.pelvis.rotation.set(r.bodyPitch, 0, r.bodyRoll);
      j.spineLower.rotation.set(0.18 * fallFrac, 0.08 * Math.sin(this.stateTime * 3), 0);
      j.chest.rotation.set(0.12 * fallFrac, 0, 0);
      j.head.rotation.set(-0.22 * fallFrac, 0.25, 0);
      j.upperArmL.rotation.set(0.4, 0, -1.15);
      j.upperArmR.rotation.set(-0.3, 0, 1.25);
      j.forearmL.rotation.x = -0.7;
      j.forearmR.rotation.x = -0.5;
      j.thighL.rotation.set(-0.28, 0, -0.18);
      j.thighR.rotation.set(0.18, 0, 0.22);
      j.shinL.rotation.x = 0.55;
      j.shinR.rotation.x = 0.25;

      r.timer -= dt;
      if (r.timer <= 0 && Math.hypot(this.vel.x, this.vel.z) < 0.4) {
        r.recovering = true;
        r.recProgress = 0;
        this.state = 'get_up';
      }
    } else {
      // Smooth San Andreas push-up -> kneel -> stand recovery
      r.recProgress += dt * 0.85;
      const t = Math.min(1, r.recProgress);
      const ease = t * t * (3 - 2 * t);
      j.pelvis.position.y = 0.14 + ease * 0.78;
      j.pelvis.rotation.set((-Math.PI * 0.49) * (1 - ease), 0, r.bodyRoll * (1 - ease));
      j.spineLower.rotation.set(Math.sin(t * Math.PI) * 0.55, 0, 0);
      j.chest.rotation.set(Math.sin(t * Math.PI) * 0.25, 0, 0);
      j.head.rotation.set(0, 0, 0);
      j.upperArmL.rotation.set(Math.sin(t * Math.PI) * -0.9, 0, -0.15 - (1 - ease) * 0.6);
      j.upperArmR.rotation.set(Math.sin(t * Math.PI) * -0.9, 0, 0.15 + (1 - ease) * 0.6);
      j.forearmL.rotation.x = -0.35 - Math.sin(t * Math.PI) * 0.5;
      j.forearmR.rotation.x = -0.35 - Math.sin(t * Math.PI) * 0.5;
      j.thighL.rotation.set(Math.sin(t * Math.PI) * -0.85, 0, -0.05);
      j.thighR.rotation.set(Math.sin(t * Math.PI) * -0.35, 0, 0.05);
      j.shinL.rotation.x = Math.sin(t * Math.PI) * 1.1;
      j.shinR.rotation.x = Math.sin(t * Math.PI) * 0.9;

      if (t >= 1) {
        r.active = false;
        r.recovering = false;
        r.bodyPitch = 0;
        r.bodyRoll = 0;
        this.state = 'idle';
      }
    }
  }

  _applyPose(dt, effSpeed, groundY) {
    const j = this.j;
    const g = this.def.gaitStyle;
    const s = this.state;
    const ph = this.phase;
    const sinP = Math.sin(ph);
    const cosP = Math.cos(ph);

    // Default neutral targets
    let pelY = this.char.basePelvisY + this.landSpringY;
    let pelRX = 0, pelRY = 0, pelRZ = this.bankRoll;
    let spRX = 0, spRY = 0, chRX = 0, chRY = 0;
    let uALx = 0, uALz = -0.09, uARx = 0, uARz = 0.09;
    let fALx = -0.22, fARx = -0.22;
    let tLx = 0, tRx = 0, sLx = 0, sRx = 0, ftLx = 0, ftRx = 0;

    if (s === 'idle') {
      const br = Math.sin(ph * 0.85);
      const shift = Math.sin(ph * 0.35) * 0.015;
      j.pelvis.position.x = dampVal(j.pelvis.position.x, shift, 8, dt);
      pelRZ += shift * 1.4;
      chRX = br * 0.025 + (g === 'elder' ? 0.14 : g === 'cool_swagger' ? -0.04 : 0);
      pelRY = g === 'cool_swagger' ? 0.16 : g === 'swagger' || g === 'heavy_strut' ? 0.08 : 0;
      if (g === 'cool_swagger') {
        chRY = -0.10;
        uALz = -0.22; uARz = 0.22;
        uALx = 0.06; uARx = 0.06;
        fALx = -0.44; fARx = -0.44;
        tLx = -0.06; tRx = 0.05;
        j.head.rotation.x = -0.05 + br * 0.015;
      } else if (g === 'arms_crossed') {
        // Kannan Local Shop Owner signature crossed arms!
        uALx = -0.68; uARx = -0.68;
        uALz = 0.28; uARz = -0.28;
        fALx = -1.42; fARx = -1.36;
        tLx = -0.04; tRx = 0.04;
      } else if (g === 'hands_clasped') {
        // Latha Teacher serene clasped hands
        uALx = -0.42; uARx = -0.42;
        uALz = 0.18; uARz = -0.18;
        fALx = -0.88; fARx = -0.88;
      } else if (g === 'hand_on_hip') {
        // Achayan Village Elder classic hand on right hip
        uALz = -0.42; uALx = -0.15; fALx = -1.05;
        uARz = 0.12; fARx = -0.25;
      } else if (g === 'hold_book') {
        // Devika Student cradling notebook on left arm
        uARx = -0.55; fARx = -1.25; uARz = -0.10;
        uALx = -0.35; fALx = -0.78;
      } else {
        uALz = g === 'heavy_strut' ? -0.18 : -0.09;
        uARz = g === 'heavy_strut' ? 0.18 : 0.09;
        fALx = -0.24 + br * 0.03;
        fARx = -0.24 + br * 0.03;
      }
      if (this.char.cane) { uARx = -0.32; fARx = -0.58; }
    } else if (s === 'walk' || s === 'run' || s === 'sprint' || s === 'flee') {
      const isSpr = s === 'sprint' || s === 'flee';
      const isRun = s === 'run' || isSpr;
      const amp = g === 'grace' ? 0.42 : g === 'elder' ? 0.32 : isSpr ? 0.96 : isRun ? 0.72 : 0.50;
      const bob = Math.abs(sinP) * (isSpr ? 0.068 : isRun ? 0.048 : 0.028);
      pelY += bob;
      pelRY = sinP * (g === 'grace' ? 0.18 : g === 'swagger' ? 0.16 : 0.11);
      pelRZ += cosP * (g === 'grace' ? 0.085 : 0.048);
      chRY = -pelRY * 1.15;
      spRX = isSpr ? 0.24 : isRun ? 0.14 : g === 'elder' ? 0.18 : g === 'heavy_strut' ? -0.03 : 0.04;
      chRX = isSpr ? 0.12 : 0.03;

      // Analytical 2-bone IK stride + ground height foot-planting sampling!
      const fwdX = Math.sin(this.yaw), fwdZ = Math.cos(this.yaw);
      const sideX = Math.cos(this.yaw), sideZ = -Math.sin(this.yaw);
      const flX = this.pos.x + sideX * -0.1 + fwdX * sinP * 0.28;
      const flZ = this.pos.z + sideZ * -0.1 + fwdZ * sinP * 0.28;
      const frX = this.pos.x + sideX * 0.1 - fwdX * sinP * 0.28;
      const frZ = this.pos.z + sideZ * 0.1 - fwdZ * sinP * 0.28;
      const gL = this.getGroundY(flX, flZ) - groundY;
      const gR = this.getGroundY(frX, frZ) - groundY;
      const maxLeg = this.char.thighLen + this.char.shinLen;
      const liftL = Math.max(0, cosP) * (isSpr ? 0.16 : isRun ? 0.10 : 0.05) + Math.max(0, gL);
      const liftR = Math.max(0, -cosP) * (isSpr ? 0.16 : isRun ? 0.10 : 0.05) + Math.max(0, gR);
      const ikL = solveTwoBoneIK(maxLeg - liftL, this.char.thighLen, this.char.shinLen);
      const ikR = solveTwoBoneIK(maxLeg - liftR, this.char.thighLen, this.char.shinLen);

      tLx = -sinP * amp - ikL.hipAngle * 0.35;
      tRx = sinP * amp - ikR.hipAngle * 0.35;
      sLx = Math.max(0.04, ikL.kneeAngle * 0.9 + Math.max(0, cosP) * (isSpr ? 0.85 : isRun ? 0.55 : 0.28));
      sRx = Math.max(0.04, ikR.kneeAngle * 0.9 + Math.max(0, -cosP) * (isSpr ? 0.85 : isRun ? 0.55 : 0.28));
      ftLx = -tLx * 0.35 - sLx * 0.32;
      ftRx = -tRx * 0.35 - sRx * 0.32;

      const armSwing = isSpr ? 1.05 : isRun ? 0.82 : g === 'grace' ? 0.36 : 0.55;
      uALx = sinP * armSwing;
      uARx = -sinP * armSwing;
      uALz = g === 'heavy_strut' ? -0.18 : -0.10;
      uARz = g === 'heavy_strut' ? 0.18 : 0.10;
      fALx = -0.32 - Math.max(0, -sinP) * (isRun ? 0.95 : 0.38);
      fARx = -0.32 - Math.max(0, sinP) * (isRun ? 0.95 : 0.38);

      if (s === 'flee') {
        // Panicked raised forearms + glancing over shoulder
        fALx = -1.25; fARx = -1.25;
        j.head.rotation.y = Math.sin(ph * 0.5) * 0.55;
      }
      if (this.char.cane && s === 'walk') {
        uARx = -0.28 + sinP * 0.22;
        fARx = -0.58;
      }
    } else if (s === 'crouch') {
      pelY -= 0.28;
      spRX = 0.28; chRX = 0.12;
      tLx = -0.92; tRx = -0.82;
      sLx = 1.25; sRx = 1.20;
      ftLx = -0.35; ftRx = -0.35;
      uALx = -0.32; uARx = -0.32;
      fALx = -0.78; fARx = -0.78;
    } else if (s === 'jump' || s === 'fall') {
      const up = s === 'jump';
      tLx = up ? -0.55 : -0.30; tRx = up ? 0.28 : 0.18;
      sLx = up ? 0.78 : 0.45; sRx = up ? 0.35 : 0.22;
      uALx = up ? -0.85 : -1.25; uARx = up ? -0.65 : -1.15;
      uALz = -0.35; uARz = 0.35;
      fALx = -0.5; fARx = -0.5;
    } else if (s === 'punch_combo') {
      // 3-Hit GTA San Andreas Melee Combo: Jab -> Cross -> Spinning Haymaker / Kick
      const pT = 1 - Math.max(0, Math.min(1, this.comboTimer / 0.56));
      const punch = Math.sin(pT * Math.PI);
      if (this.comboStep === 1) {
        // Left Jab
        pelRY = -0.35 * punch; chRY = 0.42 * punch;
        uALx = -1.48 * punch; fALx = -0.2 + (1 - punch) * -0.95;
        uARx = -0.75; fARx = -1.35;
      } else if (this.comboStep === 2) {
        // Right Cross
        pelRY = 0.48 * punch; chRY = -0.52 * punch;
        uARx = -1.55 * punch; fARx = -0.15 + (1 - punch) * -0.95;
        uALx = -0.78; fALx = -1.35;
      } else {
        // Right Roundhouse Kick
        pelRX = -0.24 * punch; pelRZ = -0.22 * punch;
        tRx = -1.52 * punch; sRx = 0.18 * (1 - punch) + 0.08;
        uALx = -0.85; uARx = 0.35; fALx = -1.2; fARx = -0.9;
      }
      tLx = -0.24; tRx = this.comboStep === 3 ? tRx : 0.22;
    } else if (s === 'block') {
      pelY -= 0.06;
      uALx = -1.15; uARx = -1.15;
      uALz = 0.12; uARz = -0.12;
      fALx = -1.55; fARx = -1.55;
      chRX = 0.14;
    } else if (s === 'stagger') {
      const k = Math.sin(Math.min(1, this.stateTime / 0.55) * Math.PI);
      pelRX = -0.28 * k; spRX = -0.22 * k;
      uALx = -0.7 * k; uARx = -0.7 * k;
      uALz = -0.55 * k; uARz = 0.55 * k;
    } else if (s === 'talk') {
      const wave = Math.sin(ph * 1.4);
      // Authentic Malayali slight head nod + expressive hand gestures
      j.head.rotation.z = Math.sin(ph * 1.8) * 0.11;
      j.head.rotation.x = Math.sin(ph * 0.9) * 0.06;
      j.jaw.rotation.x = Math.abs(Math.sin(ph * 5.2)) * 0.14;
      uARx = -0.55 + wave * 0.22; fARx = -0.95 + Math.cos(ph * 1.6) * 0.25;
      uALx = -0.35 - wave * 0.15; fALx = -0.82;
    } else if (s === 'drive') {
      pelY = 0.62;
      tLx = -1.42; tRx = -1.42;
      sLx = 1.42; sRx = 1.42;
      uALx = -1.05; uARx = -1.05;
      fALx = -0.62; fARx = -0.62;
      uALz = -0.05; uARz = 0.05;
    } else if (s === 'traffic_direct') {
      // Constable Vineeth crisp traffic hand signals
      const cyc = Math.sin(ph * 1.1);
      uARx = -1.45; uARz = 0.22; fARx = -0.25 + cyc * 0.55;
      uALx = -0.95 + cyc * 0.25; uALz = -0.45; fALx = -0.55;
    }

    // Apply smoothly with exponential damping
    const k = 14;
    j.pelvis.position.y = dampVal(j.pelvis.position.y, pelY, k, dt);
    j.pelvis.rotation.set(
      dampVal(j.pelvis.rotation.x, pelRX, k, dt),
      dampVal(j.pelvis.rotation.y, pelRY, k, dt),
      dampVal(j.pelvis.rotation.z, pelRZ, k, dt)
    );
    j.spineLower.rotation.set(dampVal(j.spineLower.rotation.x, spRX, k, dt), dampVal(j.spineLower.rotation.y, spRY, k, dt), 0);
    j.chest.rotation.set(dampVal(j.chest.rotation.x, chRX, k, dt), dampVal(j.chest.rotation.y, chRY, k, dt), 0);
    j.upperArmL.rotation.set(dampVal(j.upperArmL.rotation.x, uALx, k, dt), 0, dampVal(j.upperArmL.rotation.z, uALz, k, dt));
    j.upperArmR.rotation.set(dampVal(j.upperArmR.rotation.x, uARx, k, dt), 0, dampVal(j.upperArmR.rotation.z, uARz, k, dt));
    j.forearmL.rotation.x = dampVal(j.forearmL.rotation.x, fALx, k, dt);
    j.forearmR.rotation.x = dampVal(j.forearmR.rotation.x, fARx, k, dt);
    j.thighL.rotation.x = dampVal(j.thighL.rotation.x, tLx, k, dt);
    j.thighR.rotation.x = dampVal(j.thighR.rotation.x, tRx, k, dt);
    j.shinL.rotation.x = dampVal(j.shinL.rotation.x, sLx, k, dt);
    j.shinR.rotation.x = dampVal(j.shinR.rotation.x, sRx, k, dt);
    j.footL.rotation.x = dampVal(j.footL.rotation.x, ftLx, k, dt);
    j.footR.rotation.x = dampVal(j.footR.rotation.x, ftRx, k, dt);
    if (s !== 'talk') {
      j.head.rotation.z = dampVal(j.head.rotation.z, 0, 8, dt);
      j.jaw.rotation.x = dampVal(j.jaw.rotation.x, 0, 10, dt);
    }
  }

  _updateFaceAndBlink(dt) {
    this.blinkTimer -= dt;
    if (this.blinkTimer <= 0) {
      this.blinkTimer = 2.6 + Math.random() * 4.2;
      this.blinkAmt = 1;
    }
    this.blinkAmt = Math.max(0, this.blinkAmt - dt * 8.5);
    const closed = Math.sin(this.blinkAmt * Math.PI);
    this.j.eyelidL.scale.y = 0.003 + closed * 0.011;
    this.j.eyelidR.scale.y = 0.003 + closed * 0.011;

    if (this.lookTarget && this.state !== 'flee' && this.state !== 'knockdown') {
      const dx = this.lookTarget.x - this.pos.x;
      const dz = this.lookTarget.z - this.pos.z;
      const targetRel = Math.atan2(dx, dz) - this.yaw;
      const clamped = Math.max(-0.65, Math.min(0.65, Math.atan2(Math.sin(targetRel), Math.cos(targetRel))));
      this.j.head.rotation.y = dampVal(this.j.head.rotation.y, clamped, 6, dt);
    } else if (this.state !== 'flee') {
      this.j.head.rotation.y = dampVal(this.j.head.rotation.y, 0, 5, dt);
    }
  }

  _updateClothAndSecondary(dt, effSpeed) {
    // Dynamic vertex-level mundu/lungi/saree drape driven by actual thigh & knee flexion (ZERO leg clipping!)
    if (this.char.cloth) {
      const { mesh, basePositions, yTop, yBot } = this.char.cloth;
      const at = mesh.geometry.attributes.position;
      const lTh = this.j.thighL.rotation.x, rTh = this.j.thighR.rotation.x;
      const lSh = this.j.shinL.rotation.x, rSh = this.j.shinR.rotation.x;
      // Forward excursion of each leg in pelvis local +Z (rotating -Y around X by -angle moves forward to +Z)
      const fwdL = Math.max(0, Math.sin(-lTh)) * 0.44 + Math.max(0, Math.sin(-(lTh + lSh))) * 0.40;
      const fwdR = Math.max(0, Math.sin(-rTh)) * 0.44 + Math.max(0, Math.sin(-(rTh + rSh))) * 0.40;
      const backL = Math.max(0, -Math.sin(-lTh)) * 0.44 + Math.max(0, -Math.sin(-(lTh + lSh))) * 0.40;
      const backR = Math.max(0, -Math.sin(-rTh)) * 0.44 + Math.max(0, -Math.sin(-(rTh + rSh))) * 0.40;
      const maxFwd = Math.max(fwdL, fwdR);
      const maxBack = Math.max(backL, backR);
      const wind = Math.sin(this.phase * 1.4) * Math.min(0.03, effSpeed * 0.005);
      const span = Math.max(0.01, yTop - yBot);
      for (let i = 0; i < at.count; i++) {
        const x = basePositions[i * 3];
        const y = basePositions[i * 3 + 1];
        const z = basePositions[i * 3 + 2];
        const t = Math.max(0, Math.min(1, (yTop - y) / span));
        const lr = Math.max(0, Math.min(1, (x + 0.09) / 0.18));
        const legFwd = fwdL * (1 - lr) + fwdR * lr;
        const legBack = backL * (1 - lr) + backR * lr;
        const pushZ = z >= 0
          ? Math.max(legFwd, maxFwd * 0.65) * Math.pow(t, 0.85) + (t * 0.045 * (maxFwd > 0.05 ? 1 : 0))
          : -(Math.max(legBack, maxBack * 0.65) * Math.pow(t, 0.85) + (t * 0.035 * (maxBack > 0.05 ? 1 : 0)));
        const sideFlare = (Math.abs(lTh - rTh) * 0.045) * t;
        at.setX(i, x + Math.sign(x) * sideFlare);
        at.setZ(i, z + pushZ - wind * t);
        at.setY(i, y + t * Math.max(maxFwd, maxBack) * 0.08);
      }
      at.needsUpdate = true;
    }

    // Spring-damper pendulum on saree pallu, Anjali's braid, or auto-driver's thorthu towel
    if (this.char.secondaryChain) {
      const target = Math.min(0.42, effSpeed * 0.055) + Math.sin(this.phase * 1.8) * 0.04;
      const force = (target - this.secAngle) * 42 - this.secVel * 6.2;
      this.secVel += force * dt;
      this.secAngle += this.secVel * dt;
      this.char.secondaryChain.rotation.x = this.secAngle;
    }

    // Spring-damper dangling tactical red cargo straps (Sera flagship hero)
    if (this.char.secondaryStraps) {
      const swayZ = Math.sin(this.phase * 1.6) * Math.min(0.28, 0.03 + effSpeed * 0.038);
      const swayX = Math.min(0.35, effSpeed * 0.05);
      this.char.secondaryStraps.forEach((st, i) => {
        const sgn = i === 0 ? -1 : 1;
        st.rotation.z = dampVal(st.rotation.z, sgn * swayZ * 0.65, 9, dt);
        st.rotation.x = dampVal(st.rotation.x, swayX * (i === 0 ? 1 : -0.8) + Math.sin(this.phase * 2.0 + i) * 0.04, 9, dt);
      });
    }
  }

  _updateOverlay() {
    if (!this.char.skeletonHelperGroup.visible) return;
    const THREE = this.THREE;
    const invRoot = new THREE.Matrix4().copy(this.char.root.matrixWorld).invert();
    const va = new THREE.Vector3(), vb = new THREE.Vector3();
    for (const node of this._skelNodes) {
      node.a.getWorldPosition(va).applyMatrix4(invRoot);
      if (node.b) {
        node.b.getWorldPosition(vb).applyMatrix4(invRoot);
        const p = node.line.geometry.attributes.position;
        p.setXYZ(0, va.x, va.y, va.z);
        p.setXYZ(1, vb.x, vb.y, vb.z);
        p.needsUpdate = true;
      } else if (node.dot) {
        node.dot.position.copy(va);
      }
    }
  }
}

// ===== LIVING SAN ANDREAS CROWD AI =====
export class KeralaCrowdManager {
  constructor(controllers, bounds = { minX: -9.5, maxX: 9.5, minZ: -9.5, maxZ: 9.5 }) {
    this.npcs = controllers;
    this.bounds = bounds;
    this.chatCooldown = 3.5;
    this.panicCenter = null;
    this.panicTimer = 0;
    this.targets = new Map();
    for (const c of controllers) {
      this.targets.set(c, this._randomSpot());
    }
  }

  _randomSpot() {
    return {
      x: this.bounds.minX + Math.random() * (this.bounds.maxX - this.bounds.minX),
      z: this.bounds.minZ + Math.random() * (this.bounds.maxZ - this.bounds.minZ),
    };
  }

  reportDisturbance(x, z) {
    this.panicCenter = { x, z };
    this.panicTimer = 7.5;
    for (const c of this.npcs) {
      if (c.ragdoll.active) continue;
      if (c.def.role === 'Kerala Police' || c.def.role === 'Traffic Police') {
        c.say('അവിടെ നിൽക്കൂ! പോലീസ്!', 3.0);
        c.setState('run');
      } else if (Math.hypot(c.pos.x - x, c.pos.z - z) < 10) {
        c.say('അയ്യോ! പോലീസിനെ വിളിക്ക്!', 2.6);
        c.forcedState = 'flee';
      }
    }
  }

  update(dt, playerCtrl = null) {
    if (this.panicTimer > 0) {
      this.panicTimer -= dt;
      if (this.panicTimer <= 0) {
        this.panicCenter = null;
        for (const c of this.npcs) if (c.forcedState === 'flee') c.forcedState = null;
      }
    }

    this.chatCooldown -= dt;
    if (this.chatCooldown <= 0 && !this.panicCenter && this.npcs.length >= 2) {
      this.chatCooldown = 5.5 + Math.random() * 4;
      const a = this.npcs[Math.floor(Math.random() * this.npcs.length)];
      if (a && !a.ragdoll.active) {
        const line = a.def.dialogue[Math.floor(Math.random() * a.def.dialogue.length)];
        a.say(line, 3.2);
      }
    }

    for (const c of this.npcs) {
      if (c === playerCtrl || c.ragdoll.active) continue;

      let goal = this.targets.get(c);
      let isPolice = c.def.role === 'Kerala Police' || c.def.role === 'Traffic Police';

      if (this.panicCenter && !isPolice) {
        // Flee away from disturbance
        const dx = c.pos.x - this.panicCenter.x;
        const dz = c.pos.z - this.panicCenter.z;
        const len = Math.max(0.1, Math.hypot(dx, dz));
        c.update(dt, { moveX: dx / len, moveZ: dz / len, sprint: true });
        c.pos.x = Math.max(this.bounds.minX, Math.min(this.bounds.maxX, c.pos.x));
        c.pos.z = Math.max(this.bounds.minZ, Math.min(this.bounds.maxZ, c.pos.z));
        continue;
      }

      if (this.panicCenter && isPolice) {
        // Police converge on disturbance!
        const dx = this.panicCenter.x - c.pos.x;
        const dz = this.panicCenter.z - c.pos.z;
        const dist = Math.hypot(dx, dz);
        if (dist > 1.6) {
          c.update(dt, { moveX: dx / dist, moveZ: dz / dist, run: true });
        } else {
          c.forcedState = 'idle';
          c.lookTarget = this.panicCenter;
          c.update(dt, { moveX: 0, moveZ: 0 });
        }
        continue;
      }

      if (!goal || Math.hypot(goal.x - c.pos.x, goal.z - c.pos.z) < 0.8) {
        goal = this._randomSpot();
        this.targets.set(c, goal);
      }

      // Personal-space steering avoidance so NPCs never clip through each other
      let dx = goal.x - c.pos.x;
      let dz = goal.z - c.pos.z;
      const dist = Math.max(0.01, Math.hypot(dx, dz));
      dx /= dist; dz /= dist;

      for (const other of this.npcs) {
        if (other === c) continue;
        const rx = c.pos.x - other.pos.x;
        const rz = c.pos.z - other.pos.z;
        const rd = Math.hypot(rx, rz);
        if (rd > 0.01 && rd < 1.35) {
          const push = (1.35 - rd) * 1.4;
          dx += (rx / rd) * push;
          dz += (rz / rd) * push;
        }
      }
      if (playerCtrl) {
        const px = c.pos.x - playerCtrl.pos.x;
        const pz = c.pos.z - playerCtrl.pos.z;
        const pd = Math.hypot(px, pz);
        c.lookTarget = pd < 4.5 ? playerCtrl.pos : null;
        if (pd > 0.01 && pd < 1.15) {
          dx += (px / pd) * 1.8;
          dz += (pz / pd) * 1.8;
        }
      }

      c.forcedState = null;
      c.update(dt, { moveX: dx, moveZ: dz });
      c.pos.x = Math.max(this.bounds.minX, Math.min(this.bounds.maxX, c.pos.x));
      c.pos.z = Math.max(this.bounds.minZ, Math.min(this.bounds.maxZ, c.pos.z));
    }
  }
}
