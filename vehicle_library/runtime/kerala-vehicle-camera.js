// vehicle_library/runtime/kerala-vehicle-camera.js
// 5-mode driving camera system: Chase, Close Chase, Hood, First-Person Driver, & Free Orbit.
// Speed-responsive FOV/pullback, obstacle collision prevention, and collision camera shake.

export const CAMERA_MODES = ['chase', 'close', 'hood', 'driver', 'free'];
export const CAMERA_LABELS = {
  chase: 'Chase Cam',
  close: 'Close Chase',
  hood: 'Hood Cam',
  driver: 'Driver FPV',
  free: 'Free Orbit',
};

export class KeralaVehicleCamera {
  constructor(THREE, cam, opts = {}) {
    this.T = THREE;
    this.cam = cam;
    this.mode = 'chase';
    this.getGroundY = opts.getGroundY || (() => 0);
    this.isBlocked = opts.isBlocked || (() => false);
    this.freeYaw = 0.55;
    this.freePitch = 0.24;
    this.freeDist = 7.5;
    this.shake = 0;
    this.currPos = new THREE.Vector3();
    this.currLook = new THREE.Vector3();
    this.initialized = false;
  }

  cycleMode() {
    const i = CAMERA_MODES.indexOf(this.mode);
    this.mode = CAMERA_MODES[(i + 1) % CAMERA_MODES.length];
    return this.mode;
  }

  setMode(m) {
    if (CAMERA_MODES.includes(m)) this.mode = m;
    return this.mode;
  }

  addShake(amt) {
    this.shake = Math.min(1.0, Math.max(this.shake, amt));
  }

  onDrag(dx, dy) {
    this.freeYaw -= dx * 0.006;
    this.freePitch = Math.max(0.05, Math.min(1.25, this.freePitch + dy * 0.005));
  }

  onWheel(deltaY) {
    this.freeDist = Math.max(2.6, Math.min(24, this.freeDist + deltaY * 0.008));
  }

  update(dt, veh) {
    if (!veh) return;
    const T = this.T;
    const root = veh.inst.root;
    const dims = veh.meta.dimensions;
    const speedRatio = Math.min(1, veh.speedKmh / 120);

    if (veh.impactStrength > 0.15) this.addShake(veh.impactStrength * 0.55);
    this.shake = Math.max(0, this.shake - dt * 3.4);

    // Dynamic FOV sensation of speed
    const targetFov = this.mode === 'chase' ? 58 + speedRatio * 14
      : this.mode === 'close' ? 62 + speedRatio * 12
      : this.mode === 'hood' ? 68
      : this.mode === 'driver' ? 72
      : 50;
    if (Math.abs(this.cam.fov - targetFov) > 0.05) {
      this.cam.fov += (targetFov - this.cam.fov) * (1 - Math.exp(-5.0 * dt));
      this.cam.updateProjectionMatrix();
    }

    const pos = root.position;
    const fwd = new T.Vector3(0, 0, 1).applyQuaternion(root.quaternion).normalize();
    const desiredPos = new T.Vector3();
    const desiredLook = new T.Vector3();

    if (this.mode === 'hood' && veh.inst.camHood) {
      veh.inst.camHood.getWorldPosition(desiredPos);
      desiredLook.copy(desiredPos).addScaledVector(fwd, 18);
      desiredLook.y -= 0.15;
    } else if (this.mode === 'driver' && veh.inst.camDriver) {
      veh.inst.camDriver.getWorldPosition(desiredPos);
      desiredLook.copy(desiredPos).addScaledVector(fwd, 16);
      desiredLook.y -= 0.05;
    } else if (this.mode === 'free') {
      const r = Math.max(this.freeDist, dims.length * 0.9);
      desiredPos.set(
        pos.x + Math.sin(this.freeYaw) * Math.cos(this.freePitch) * r,
        pos.y + Math.sin(this.freePitch) * r + 0.6,
        pos.z + Math.cos(this.freeYaw) * Math.cos(this.freePitch) * r
      );
      desiredLook.set(pos.x, pos.y + dims.height * 0.25, pos.z);
    } else {
      // Chase or Close Chase with speed-based pullback and turn lead
      const isClose = this.mode === 'close';
      const dist = isClose
        ? Math.max(3.6, dims.length * 1.15)
        : Math.max(4.8, dims.length * 1.48) + speedRatio * 1.8;
      const height = isClose ? dims.height * 0.72 + 1.0 : dims.height * 0.85 + 1.7;
      desiredPos.copy(pos).addScaledVector(fwd, -dist);
      desiredPos.y = Math.max(pos.y + height, this.getGroundY(desiredPos.x, desiredPos.z) + 0.9);
      // Ray step obstacle avoidance so chase camera never clips inside buildings
      for (let t = 0.25; t < 1.0; t += 0.12) {
        const sx = pos.x + (desiredPos.x - pos.x) * t;
        const sz = pos.z + (desiredPos.z - pos.z) * t;
        if (this.isBlocked(sx, sz, 0.35)) {
          desiredPos.set(sx, desiredPos.y, sz);
          break;
        }
      }
      desiredLook.copy(pos).addScaledVector(fwd, Math.max(2.5, dims.length * 0.6));
      desiredLook.y += dims.height * 0.22;
    }

    if (!this.initialized || this.mode === 'hood' || this.mode === 'driver') {
      this.currPos.copy(desiredPos);
      this.currLook.copy(desiredLook);
      this.initialized = true;
    } else {
      const k = 1 - Math.exp(-(this.mode === 'free' ? 12 : 7.5) * dt);
      this.currPos.lerp(desiredPos, k);
      this.currLook.lerp(desiredLook, 1 - Math.exp(-11 * dt));
    }

    // Apply collision shake impulse
    const sx = this.shake > 0.01 ? (Math.random() - 0.5) * this.shake * 0.22 : 0;
    const sy = this.shake > 0.01 ? (Math.random() - 0.5) * this.shake * 0.18 : 0;
    this.cam.position.set(this.currPos.x + sx, this.currPos.y + sy, this.currPos.z);
    this.cam.lookAt(this.currLook);
  }
}
