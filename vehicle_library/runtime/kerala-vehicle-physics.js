// vehicle_library/runtime/kerala-vehicle-physics.js
// Unified Rapier3D 0.14.0 WASM DynamicRayCastVehicleController physics engine.
// Fixed 60 Hz timestep + interpolation, vehicle-specific handling (4w/3w/2w),
// Auto/Manual gearbox, torque curve, fuel, surface traction, & rain grip coupling.

import RAPIER from '../../vendor/rapier/rapier.es.js';

export const FIXED_DT = 1 / 60;

export const SURFACE_PROFILES = {
  asphalt:     { name: 'Asphalt',     grip: 1.00, drag: 0.012, bump: 0.00 },
  concrete:    { name: 'Concrete',    grip: 0.95, drag: 0.014, bump: 0.00 },
  wet_asphalt: { name: 'Wet Asphalt', grip: 0.62, drag: 0.018, bump: 0.00 },
  gravel:      { name: 'Gravel',      grip: 0.68, drag: 0.032, bump: 0.04 },
  mud:         { name: 'Mud',         grip: 0.45, drag: 0.065, bump: 0.06 },
};

let rapierReady = null;
export function initRapier() {
  if (!rapierReady) rapierReady = RAPIER.init().then(() => RAPIER);
  return rapierReady;
}

export class KeralaVehiclePhysicsWorld {
  constructor(THREE, opts = {}) {
    this.T = THREE;
    this.getGroundY = opts.getGroundY || (() => 0);
    this.getSurfaceType = opts.getSurfaceType || (() => 'asphalt');
    this.world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    this.groundBody = null;
    this.groundCollider = null;
    this.groundCenter = { x: 1e9, z: 1e9 };
    this.obstacleColliders = [];
    this.vehicles = [];
    this.accum = 0;
  }

  // Stream a lightweight 44x44 Rapier heightfield patch centered on active vehicle (covers 132m x 132m!)
  syncGroundAround(cx, cz) {
    const step = 3.0;
    const cells = 44;
    const size = cells * step;
    if (Math.hypot(cx - this.groundCenter.x, cz - this.groundCenter.z) < 28) return;
    this.groundCenter = { x: cx, z: cz };

    if (this.groundCollider) {
      this.world.removeCollider(this.groundCollider, false);
      this.groundCollider = null;
    }
    if (!this.groundBody) {
      this.groundBody = this.world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
    }
    const nrows = cells;
    const ncols = cells;
    const heights = new Float32Array((nrows + 1) * (ncols + 1));
    // Rapier heightfield is indexed column-major: h[j * (nrows + 1) + i] at x=(i/nrows - 0.5)*size, z=(j/ncols - 0.5)*size
    for (let j = 0; j <= ncols; j++) {
      const z = cz + (j / ncols - 0.5) * size;
      for (let i = 0; i <= nrows; i++) {
        const x = cx + (i / nrows - 0.5) * size;
        heights[j * (nrows + 1) + i] = this.getGroundY(x, z);
      }
    }
    const desc = RAPIER.ColliderDesc.heightfield(nrows, ncols, heights, { x: size, y: 1.0, z: size })
      .setTranslation(cx, 0, cz)
      .setFriction(1.0)
      .setRestitution(0.05);
    this.groundCollider = this.world.createCollider(desc, this.groundBody);
  }

  // Register static box colliders (speed bumps, walls, buildings, cones)
  setStaticBoxes(boxes = []) {
    for (const c of this.obstacleColliders) {
      this.world.removeCollider(c, true);
    }
    this.obstacleColliders = [];
    for (const b of boxes) {
      const rb = this.world.createRigidBody(
        RAPIER.RigidBodyDesc.fixed().setTranslation(b.x, b.y, b.z)
      );
      const col = this.world.createCollider(
        RAPIER.ColliderDesc.cuboid(b.hx, b.hy, b.hz)
          .setFriction(b.friction ?? 0.8)
          .setRestitution(b.restitution ?? 0.15),
        rb
      );
      if (b.rotY) {
        rb.setRotation({ x: 0, y: Math.sin(b.rotY * 0.5), z: 0, w: Math.cos(b.rotY * 0.5) }, true);
      }
      this.obstacleColliders.push(col);
    }
  }

  addVehicle(vehInst, spawnOpts = {}) {
    const v = new KeralaRaycastVehicle(this.T, this, vehInst, spawnOpts);
    this.vehicles.push(v);
    return v;
  }

  removeVehicle(veh) {
    const idx = this.vehicles.indexOf(veh);
    if (idx >= 0) this.vehicles.splice(idx, 1);
    veh?.dispose?.();
  }

  step(dt, wetness = 0) {
    const dtC = Math.min(0.05, Math.max(0.0, dt));
    this.accum += dtC;
    let substeps = 0;
    while (this.accum >= FIXED_DT && substeps < 4) {
      for (const v of this.vehicles) v.preStep(FIXED_DT, wetness);
      this.world.step();
      for (const v of this.vehicles) v.postStep(FIXED_DT);
      this.accum -= FIXED_DT;
      substeps++;
    }
    const alpha = Math.min(1, this.accum / FIXED_DT);
    for (const v of this.vehicles) v.syncVisuals(alpha);
  }
}

export class KeralaRaycastVehicle {
  constructor(THREE, physWorld, inst, opts = {}) {
    this.T = THREE;
    this.pw = physWorld;
    this.world = physWorld.world;
    this.inst = inst;
    this.meta = inst.meta;
    this.p = inst.meta.physics;

    const dims = inst.meta.dimensions;
    const hw = Math.max(0.32, dims.width * 0.46);
    const hl = Math.max(0.85, dims.length * 0.46);
    const hh = Math.max(0.28, (dims.height - this.p.wheelRadius) * 0.42);
    const chassisCenterY = this.p.wheelRadius + hh + 0.08;
    this.chassisCenterY = chassisCenterY;

    // Shift GLB visual inside root so chassis origin sits at Rapier body center
    inst.visual.position.set(0, -chassisCenterY, 0);

    const sx = opts.x ?? 0;
    const sz = opts.z ?? 0;
    const sy = (opts.y ?? physWorld.getGroundY(sx, sz)) + chassisCenterY + 0.25;
    const yaw = opts.yaw ?? 0;

    physWorld.syncGroundAround(sx, sz);

    const totalMass = Math.max(80, (inst.meta.mass_kg || 900) + (inst.meta.cargo_load_kg || 0));
    const isBike = this.p.wheelCount === 2;
    const isAuto = this.p.wheelCount === 3;

    const bodyDesc = RAPIER.RigidBodyDesc.dynamic()
      .setTranslation(sx, sy, sz)
      .setRotation({ x: 0, y: Math.sin(yaw * 0.5), z: 0, w: Math.cos(yaw * 0.5) })
      .setLinearDamping(0.08)
      .setAngularDamping(isBike ? 4.2 : isAuto ? 2.4 : 1.5)
      .setCanSleep(false);

    // Bikes stabilize roll/pitch cleanly with active angular lock on X/Z plus visual lean
    this.body = this.world.createRigidBody(bodyDesc);
    if (isBike) {
      this.body.setEnabledRotations(true, true, true, true);
    }

    const colDesc = RAPIER.ColliderDesc.cuboid(hw, hh, hl)
      .setMass(totalMass)
      .setFriction(0.35)
      .setRestitution(0.12);
    this.collider = this.world.createCollider(colDesc, this.body);

    // Create Rapier DynamicRayCastVehicleController (0.14.0 setter properties!)
    this.controller = this.world.createVehicleController(this.body);
    this.controller.indexUpAxis = 1;
    this.controller.setIndexForwardAxis = 2;

    const suspDir = { x: 0, y: -1, z: 0 };
    const axleDir = { x: -1, y: 0, z: 0 };

    this.wheelIndices = [];
    for (let i = 0; i < inst.wheels.length; i++) {
      const w = inst.wheels[i];
      // Connection point relative to rigid-body CoG (wheel rests at y = wr - chassisCenterY + rest)
      const cx = w.meta.pos[0];
      const cy = Math.max(-hh + 0.08, w.meta.pos[1] - chassisCenterY + this.p.suspensionRest * 0.85);
      const cz = w.meta.pos[2];
      this.controller.addWheel({ x: cx, y: cy, z: cz }, suspDir, axleDir, this.p.suspensionRest, w.meta.radius);
      this.controller.setWheelSuspensionStiffness(i, this.p.suspensionStiffness);
      this.controller.setWheelSuspensionCompression(i, this.p.suspensionCompression);
      this.controller.setWheelSuspensionRelaxation(i, this.p.suspensionRelaxation);
      this.controller.setWheelMaxSuspensionTravel(i, this.p.maxSuspensionTravel);
      this.controller.setWheelMaxSuspensionForce(i, this.p.maxSuspensionForce);
      this.controller.setWheelFrictionSlip(i, this.p.frictionSlip);
      this.controller.setWheelSideFrictionStiffness(i, this.p.sideFrictionStiffness);
      this.wheelIndices.push(i);
    }

    // Driving & Transmission state
    this.input = { throttle: 0, brake: 0, steer: 0, handbrake: 0 };
    this.gearMode = 'auto'; // 'auto' | 'manual'
    this.gear = 1; // -1 = R, 0 = N, 1..N
    this.automaticDirection = 1;
    this.rpm = this.p.idleRpm;
    this.speedMs = 0;
    this.speedKmh = 0;
    this.steerAngle = 0;
    this.fuelL = this.p.fuelCapacityL;
    this.surfaceKey = 'asphalt';
    this.slipAmount = 0;
    this.bikeLean = 0;
    this.autoRoll = 0;
    this.impactStrength = 0;
    this.prevSpeedVec = new THREE.Vector3();
    this.headlightsOn = true;
    this.indL = false;
    this.indR = false;
    this.sirenOn = !!inst.meta.has_siren && false;
    this.time = 0;

    // Interpolation state
    this.prevPos = new THREE.Vector3(sx, sy, sz);
    this.currPos = new THREE.Vector3(sx, sy, sz);
    this.prevQuat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
    this.currQuat = this.prevQuat.clone();
    this.syncVisuals(1);
  }

  setInput(inp) {
    this.input.throttle = Math.max(0, Math.min(1, inp.throttle || 0));
    this.input.brake = Math.max(0, Math.min(1, inp.brake || 0));
    this.input.steer = Math.max(-1, Math.min(1, inp.steer || 0));
    this.input.handbrake = inp.handbrake ? 1 : 0;
  }

  toggleGearMode() {
    this.gearMode = this.gearMode === 'auto' ? 'manual' : 'auto';
    return this.gearMode;
  }

  shiftUp() {
    if (this.gearMode === 'manual') this.gear = Math.min(this.p.gearRatios.length, this.gear + 1);
  }

  shiftDown() {
    if (this.gearMode === 'manual') this.gear = Math.max(-1, this.gear - 1);
  }

  resetUpright() {
    const t = this.body.translation();
    const q = this.body.rotation();
    const euler = new this.T.Euler().setFromQuaternion(new this.T.Quaternion(q.x, q.y, q.z, q.w), 'YXZ');
    const upQ = new this.T.Quaternion().setFromAxisAngle(new this.T.Vector3(0, 1, 0), euler.y);
    this.body.setTranslation({ x: t.x, y: Math.max(t.y, this.pw.getGroundY(t.x, t.z)) + this.chassisCenterY + 0.5, z: t.z }, true);
    this.body.setRotation({ x: upQ.x, y: upQ.y, z: upQ.z, w: upQ.w }, true);
    this.body.setLinvel({ x: 0, y: 0, z: 0 }, true);
    this.body.setAngvel({ x: 0, y: 0, z: 0 }, true);
  }

  preStep(dt, wetness = 0) {
    this.time += dt;
    const t = this.body.translation();
    this.pw.syncGroundAround(t.x, t.z);

    // Surface detection + dynamic rain grip coupling!
    let surfKey = this.pw.getSurfaceType(t.x, t.z) || 'asphalt';
    if (wetness > 0.35 && surfKey === 'asphalt') surfKey = 'wet_asphalt';
    this.surfaceKey = surfKey;
    const surf = SURFACE_PROFILES[surfKey] || SURFACE_PROFILES.asphalt;
    const wetPenalty = 1.0 - Math.min(0.45, wetness * 0.32);

    const forwardSpeed = this.controller.currentVehicleSpeed();
    this.speedMs = forwardSpeed;
    this.speedKmh = Math.abs(forwardSpeed) * 3.6;

    // Resolve Auto/Manual drive & brake commands (inspired by san_verde resolveDriveCommandInputs)
    let throttleCmd = 0;
    let brakeCmd = 0;
    const fwdIn = this.input.throttle;
    const revIn = this.input.brake;

    if (this.gearMode === 'auto') {
      if (fwdIn > 0.01 && revIn <= 0.01) {
        if (forwardSpeed < -1.1) { brakeCmd = fwdIn; throttleCmd = 0; }
        else { this.automaticDirection = 1; throttleCmd = fwdIn; }
      } else if (revIn > 0.01 && fwdIn <= 0.01) {
        if (forwardSpeed > 1.1) { brakeCmd = revIn; throttleCmd = 0; }
        else { this.automaticDirection = -1; throttleCmd = revIn; }
      }
      if (this.automaticDirection < 0) {
        this.gear = -1;
      } else {
        const topMs = this.p.topSpeedKmh / 3.6;
        const nGears = this.p.gearRatios.length;
        const gIdx = Math.min(nGears, Math.max(1, Math.floor((this.speedKmh / Math.max(20, this.p.topSpeedKmh)) * nGears) + 1));
        this.gear = gIdx;
      }
    } else {
      if (this.gear === 0) { throttleCmd = 0; brakeCmd = revIn; }
      else if (this.gear > 0) { throttleCmd = fwdIn; brakeCmd = revIn; }
      else { throttleCmd = revIn; brakeCmd = fwdIn; }
    }

    // Out-of-fuel limp safeguard (only if user drives continuously for minutes)
    if (this.fuelL <= 0) throttleCmd = 0;
    else if (throttleCmd > 0.05) this.fuelL = Math.max(0, this.fuelL - dt * this.p.fuelBurnRate * (0.25 + throttleCmd * 0.75));

    // Engine RPM & torque curve
    const ratio = this.gear === -1 ? Math.abs(this.p.reverseRatio) : (this.gear > 0 ? this.p.gearRatios[this.gear - 1] : 0);
    const wheelRpm = (Math.abs(forwardSpeed) / (2 * Math.PI * this.p.wheelRadius)) * 60;
    const rawRpm = wheelRpm * ratio * this.p.finalDrive;
    const targetRpm = Math.max(
      this.p.idleRpm + throttleCmd * 1100,
      Math.min(this.p.redlineRpm, rawRpm || this.p.idleRpm + throttleCmd * 2600)
    );
    this.rpm += (targetRpm - this.rpm) * (1 - Math.exp(-8.5 * dt));

    // Smooth bell-shaped torque curve (strong mid-range torque!)
    const rpmNorm = (this.rpm - this.p.idleRpm) / Math.max(1, this.p.redlineRpm - this.p.idleRpm);
    const torqueMult = Math.max(0.42, 1.0 - 0.55 * (rpmNorm - 0.52) ** 2);

    const isReverse = this.gear === -1;
    const maxSpeedMs = (isReverse ? this.p.reverseSpeedKmh : this.p.topSpeedKmh) / 3.6;
    const speedLimiter = Math.abs(forwardSpeed) >= maxSpeedMs ? 0.0 : 1.0;

    // Gentle engine braking when off throttle
    let engineForce = 0;
    if (throttleCmd > 0.01 && speedLimiter > 0) {
      const gearBoost = Math.max(0.55, ratio / 2.2);
      engineForce = (isReverse ? -1 : 1) * this.p.maxEngineForce * throttleCmd * torqueMult * gearBoost;
    } else if (Math.abs(forwardSpeed) > 0.6 && brakeCmd < 0.05) {
      brakeCmd = 0.08;
    }

    // Speed-sensitive steering (sharp at city speeds, steady on highway!)
    const steerScale = 1.0 / (1.0 + (this.speedKmh / 62) ** 1.35);
    const targetSteer = -this.input.steer * this.p.maxSteerAngle * Math.max(0.28, steerScale);
    this.steerAngle += (targetSteer - this.steerAngle) * (1 - Math.exp(-9.5 * dt));

    // Apply per-wheel drive / steer / brake / traction
    const driveMode = this.p.driveWheels || 'rwd';
    const nW = this.inst.wheels.length;
    const driveIndices = nW === 2 ? [1]
      : nW === 3 ? [1, 2]
      : driveMode === 'awd' ? [0, 1, 2, 3]
      : driveMode === 'fwd' ? [0, 1]
      : [2, 3];

    const perWheelForce = engineForce / driveIndices.length;
    const gripEff = this.p.frictionSlip * surf.grip * wetPenalty;

    for (let i = 0; i < nW; i++) {
      const isSteer = this.p.steerWheels.includes(i);
      const isDrive = driveIndices.includes(i);
      const isRear = (nW === 4 && i >= 2) || (nW === 3 && i >= 1) || (nW === 2 && i === 1);
      this.controller.setWheelSteering(i, isSteer ? this.steerAngle : 0);
      this.controller.setWheelEngineForce(i, isDrive ? perWheelForce : 0);
      const brk = brakeCmd * this.p.maxBrakeForce + (this.input.handbrake && isRear ? this.p.handbrakeForce : 0);
      this.controller.setWheelBrake(i, brk);
      this.controller.setWheelFrictionSlip(i, (this.input.handbrake && isRear) ? gripEff * 0.42 : gripEff);
      this.controller.setWheelSideFrictionStiffness(i, this.p.sideFrictionStiffness * surf.grip * ((this.input.handbrake && isRear) ? 0.35 : 1.0));
    }

    // Surface rolling resistance drag
    const lv = this.body.linvel();
    const dragFactor = Math.max(0.85, 1.0 - surf.drag * dt * 2.5);
    this.body.setLinvel({ x: lv.x * dragFactor, y: lv.y, z: lv.z * dragFactor }, true);

    // Upright gyro stabilization for motorcycles/scooters & anti-tip assist for 3-wheel autos!
    const q = this.body.rotation();
    const tq = new this.T.Quaternion(q.x, q.y, q.z, q.w);
    const up = new this.T.Vector3(0, 1, 0).applyQuaternion(tq);
    const av = this.body.angvel();
    const isBike = this.p.wheelCount === 2;
    const isAuto = this.p.wheelCount === 3;
    if (isBike || (isAuto && up.y < 0.96) || up.y < 0.72) {
      const targetUp = new this.T.Vector3(0, 1, 0);
      const corr = new this.T.Vector3().crossVectors(up, targetUp);
      const kStab = isBike ? 0.85 : isAuto ? 0.55 : 0.45;
      this.body.setAngvel({
        x: av.x * (isBike ? 0.65 : 0.92) + corr.x * kStab * 12,
        y: av.y,
        z: av.z * (isBike ? 0.65 : 0.92) + corr.z * kStab * 12,
      }, true);
    }

    // Step Rapier raycast vehicle controller
    this.controller.updateVehicle(dt);

    // Track tyre slip for audio screech/spray & visual lean/roll
    let maxSlip = 0;
    for (let i = 0; i < nW; i++) {
      const si = Math.abs(this.controller.wheelSideImpulse(i));
      maxSlip = Math.max(maxSlip, si / Math.max(50, this.meta.mass_kg * 0.45));
    }
    this.slipAmount = Math.min(1, maxSlip + (this.input.handbrake && this.speedKmh > 12 ? 0.75 : 0));

    // Motorcycle smooth leaning & auto-rickshaw body roll feel
    const leanTarget = isBike
      ? -this.input.steer * (this.p.leanAngleMax || 0.44) * Math.min(1, this.speedKmh / 28)
      : 0;
    this.bikeLean += (leanTarget - this.bikeLean) * (1 - Math.exp(-7.5 * dt));

    const rollTarget = isAuto
      ? -this.input.steer * 0.14 * Math.min(1, this.speedKmh / 26)
      : 0;
    this.autoRoll += (rollTarget - this.autoRoll) * (1 - Math.exp(-6.5 * dt));
  }

  postStep(dt) {
    this.prevPos.copy(this.currPos);
    this.prevQuat.copy(this.currQuat);
    const t = this.body.translation();
    const r = this.body.rotation();
    this.currPos.set(t.x, t.y, t.z);
    this.currQuat.set(r.x, r.y, r.z, r.w);

    // Detect sudden collision delta for camera shake + impact sound
    const lv = this.body.linvel();
    const vNow = new this.T.Vector3(lv.x, lv.y, lv.z);
    const dv = vNow.distanceTo(this.prevSpeedVec);
    this.impactStrength = dv > 3.2 ? Math.min(1, (dv - 2.6) / 9.0) : this.impactStrength * Math.exp(-8 * dt);
    this.prevSpeedVec.copy(vNow);
  }

  syncVisuals(alpha) {
    this.inst.root.position.lerpVectors(this.prevPos, this.currPos, alpha);
    this.inst.root.quaternion.slerpQuaternions(this.prevQuat, this.currQuat, alpha);

    // Smooth visual lean (bikes) / extra body roll (3-wheel auto)
    this.inst.visual.rotation.z = this.bikeLean + this.autoRoll;

    // Sync live chassis visual height to exact Rapier wheel-ground contact (ZERO floating or sinking!)
    let sumY = 0, cntY = 0;
    for (let i = 0; i < this.inst.wheels.length; i++) {
      const w = this.inst.wheels[i];
      const suspLen = this.controller.wheelSuspensionLength(i) ?? this.p.suspensionRest;
      const steer = this.controller.wheelSteering(i) || 0;
      const rot = this.controller.wheelRotation(i) || 0;
      const conn = this.controller.wheelChassisConnectionPointCs(i);
      if (conn) {
        sumY += (conn.y - suspLen - w.meta.radius);
        cntY++;
        w.steerPivot.position.set(conn.x, conn.y - suspLen + this.chassisCenterY, conn.z);
      }
      w.steerPivot.rotation.y = steer;
      w.spinPivot.rotation.x = rot;
    }
    if (cntY > 0) this.inst.visual.position.y = sumY / cntY;

    // Update functional lights
    const braking = this.input.brake > 0.1 && this.gear >= 0 && this.speedMs > 0.5 || this.input.handbrake > 0;
    this.inst.setLights({
      headlightsOn: this.headlightsOn,
      braking,
      reverse: this.gear === -1,
      indL: this.indL,
      indR: this.indR,
      siren: this.sirenOn,
      time: this.time,
    });
  }

  dispose() {
    this.world.removeVehicleController(this.controller);
    this.world.removeRigidBody(this.body);
  }
}
