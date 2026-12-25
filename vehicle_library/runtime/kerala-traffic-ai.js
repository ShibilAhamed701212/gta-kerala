// vehicle_library/runtime/kerala-traffic-ai.js
// Lightweight lane-following AI traffic using real CC0 Kerala GLB vehicles!
// Authentic Kerala mix: ~35% autos, ~22% bikes/scooters, ~20% cars, ~13% KSRTC/private buses, ~10% trucks/police.
// Distance LOD, frustum culling, gap braking, player yield, & enterable hijack/board support!

import { disposeVehicleObject } from './kerala-vehicle-loader.js';

const TRAFFIC_WEIGHTS = [
  ['auto_bajaj_re', 14], ['auto_bajaj_compact', 10], ['auto_piaggio_ape', 7], ['auto_kerala_classic', 4],
  ['moto_re_bullet', 6], ['moto_hero_splendor', 6], ['moto_honda_activa', 6], ['moto_bajaj_pulsar', 4],
  ['retro_ambassador_mk4', 6], ['retro_maruti_800', 5], ['mod_maruti_swift', 4], ['mod_mahindra_thar', 3], ['mod_tata_nano', 2],
  ['bus_ksrtc_fast', 6], ['bus_kerala_private', 4], ['bus_ksrtc_red_ordinary', 3],
  ['truck_tata_ace', 4], ['emerg_kerala_police_car', 3], ['truck_tata_407', 2], ['emerg_ambulance_108', 1],
];

function pickTrafficId() {
  const total = TRAFFIC_WEIGHTS.reduce((s, [, w]) => s + w, 0);
  let r = Math.random() * total;
  for (const [id, w] of TRAFFIC_WEIGHTS) {
    r -= w;
    if (r <= 0) return id;
  }
  return 'auto_bajaj_re';
}

function buildRoute(road, reverse = false) {
  const pts = road.loops[0];
  const points = reverse ? [...pts].reverse() : pts;
  let length = 0;
  const legs = [];
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1], b = points[i];
    const l = a.distanceTo(b);
    if (l < 0.05) continue;
    legs.push({ x: a.x, z: a.y, dx: (b.x - a.x) / l, dz: (b.y - a.y) / l, s: length, l });
    length += l;
  }
  function at(t, offset) {
    t = Math.min(length, Math.max(0, t));
    const p = legs.find(k => k.s + k.l >= t) || legs.at(-1);
    return {
      x: p.x + p.dx * (t - p.s) + p.dz * offset,
      z: p.z + p.dz * (t - p.s) - p.dx * offset,
      dx: p.dx, dz: p.dz,
    };
  }
  return { at, length, road, legs, reverse };
}

export class KeralaTrafficManager {
  constructor(THREE, opts) {
    this.T = THREE;
    this.scene = opts.scene;
    this.ground = opts.ground;
    this.player = opts.player;
    this.objects = opts.objects;
    this.bx = opts.bx;
    this.bz = opts.bz;
    this.blocked = opts.blocked;
    this.cam = opts.cam;
    this.cache = opts.cache;
    this.maxVehicles = opts.maxVehicles ?? 6;
    this.actors = [];
    this.usedRoads = new Set();
    this.loading = false;
    this.spawnTimer = 0.2;
    this.cycle = 0;
    this.frustum = new THREE.Frustum();
    this.projScreen = new THREE.Matrix4();
    this.sphere = new THREE.Sphere(new THREE.Vector3(), 4.5);
  }

  getCandidateRoads() {
    const roads = new Set();
    for (let i = this.bx(this.player.x) - 1; i <= this.bx(this.player.x) + 1; i++) {
      for (let j = this.bz(this.player.z) - 1; j <= this.bz(this.player.z) + 1; j++) {
        for (const o of this.objects(i, j)) {
          if (o.type === 'transportation' && o.drive && o.w >= 3.2) roads.add(o);
        }
      }
    }
    const cands = [];
    for (const o of roads) {
      const r = buildRoute(o, !o.one && this.cycle % 2 === 1);
      if (r.length < 28) continue;
      let near = 1e6, s = 0;
      for (const l of r.legs) {
        const a = Math.min(l.l, Math.max(0, (this.player.x - l.x) * l.dx + (this.player.z - l.z) * l.dz));
        const d = Math.hypot(l.x + a * l.dx - this.player.x, l.z + a * l.dz - this.player.z);
        if (d < near) { near = d; s = l.s + a; }
      }
      if (near < 140) cands.push({ r, s, near });
    }
    return cands.sort((a, b) => a.near - b.near);
  }

  attach(actor, roads) {
    for (const { r, s } of roads) {
      const o = r.road;
      if (this.usedRoads.has(o)) continue;
      const hw = o.w * 0.5;
      if (actor.meta.dimensions.width > o.w * 0.72) continue;
      // Keep left-hand Indian traffic lane!
      const offset = o.w < 5 ? 0.55 : hw * 0.42;
      const t = Math.max(3, Math.min(r.length - 6, s - 28 + (this.actors.indexOf(actor) % 3) * 18));
      const p = r.at(t, offset);
      if (Math.hypot(p.x - this.player.x, p.z - this.player.z) < 12) continue;
      if (this.blocked(p.x, p.z, 0.9)) continue;
      actor.route = r;
      actor.t = t;
      actor.offset = offset;
      actor.speed = 0;
      actor.spin = 0;
      actor.terminal = false;
      actor.root.visible = true;
      actor.root.position.set(p.x, this.ground(p.x, p.z) + 0.09, p.z);
      actor.root.rotation.y = Math.atan2(p.dx, p.dz);
      this.usedRoads.add(o);
      return true;
    }
    return false;
  }

  connectNext(a) {
    const r = a.route, last = r.at(r.length, 0);
    let best = null, score = -1;
    const seen = new Set();
    for (let i = this.bx(last.x) - 1; i <= this.bx(last.x) + 1; i++) {
      for (let j = this.bz(last.z) - 1; j <= this.bz(last.z) + 1; j++) {
        for (const rd of this.objects(i, j)) {
          if (rd.drive && !this.usedRoads.has(rd)) seen.add(rd);
        }
      }
    }
    for (const rd of seen) {
      for (const rev of rd.one ? [false] : [false, true]) {
        const pts = rd.loops[0], p = rev ? pts.at(-1) : pts[0];
        if (Math.hypot(last.x - p.x, last.z - p.y) > 2.2) continue;
        const next = buildRoute(rd, rev);
        if (next.length < 8) continue;
        const st = next.at(0, 0), dot = last.dx * st.dx + last.dz * st.dz;
        if (dot > score && dot > -0.35) { best = next; score = dot; }
      }
    }
    if (!best) return false;
    this.usedRoads.delete(r.road);
    this.usedRoads.add(best.road);
    a.route = best;
    a.t = 0;
    a.offset = best.road.w < 5 ? 0.55 : best.road.w * 0.22;
    return true;
  }

  retire(a) {
    if (a.route) this.usedRoads.delete(a.route.road);
    a.route = null;
    a.root.visible = false;
  }

  removeActor(a) {
    this.retire(a);
    this.scene.remove(a.root);
    const i = this.actors.indexOf(a);
    if (i >= 0) this.actors.splice(i, 1);
  }

  nearest(pos, maxDist = 5.5) {
    let best = null, bd = maxDist;
    for (const a of this.actors) {
      if (!a.root.visible) continue;
      const d = a.root.position.distanceTo(pos);
      if (d < bd) { bd = d; best = a; }
    }
    return best;
  }

  collides(x, z, pad = 0.35) {
    for (const a of this.actors) {
      if (!a.root.visible) continue;
      const d = Math.max(a.meta.dimensions.width, a.meta.dimensions.length) * 0.45 + pad;
      if (Math.hypot(x - a.root.position.x, z - a.root.position.z) < d) return true;
    }
    return false;
  }

  update(dt, wetness = 0, time = 0) {
    this.spawnTimer -= dt;
    if (this.spawnTimer <= 0) {
      this.spawnTimer = this.actors.length < this.maxVehicles ? 0.55 : 2.0;
      this.cycle++;
      const roads = this.getCandidateRoads();
      if (this.actors.length < this.maxVehicles && roads.length > 0 && !this.loading) {
        this.loading = true;
        const vid = pickTrafficId();
        this.cache.instantiate(vid, { lod: 'lod1' }).then(inst => {
          this.scene.add(inst.root);
          inst.root.visible = false;
          const actor = {
            id: inst.id,
            inst,
            meta: inst.meta,
            root: inst.root,
            route: null,
            t: 0,
            offset: 0,
            speed: 0,
            spin: 0,
            terminal: false,
            cruise: Math.min(inst.meta.physics.topSpeedKmh / 3.6, inst.meta.category === 'buses' || inst.meta.category === 'trucks' ? 6.5 : 8.2),
          };
          this.actors.push(actor);
          this.attach(actor, roads);
        }).catch(e => console.warn('Traffic vehicle load skipped:', vid, e)).finally(() => { this.loading = false; });
      }
      for (const a of this.actors) if (!a.route) this.attach(a, roads);
    }

    if (this.cam) {
      this.cam.updateMatrixWorld();
      this.projScreen.multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse);
      this.frustum.setFromProjectionMatrix(this.projScreen);
    }

    for (const a of this.actors) {
      if (!a.route) continue;
      const p = a.root.position;
      const distPlayer = Math.hypot(p.x - this.player.x, p.z - this.player.z);
      if (distPlayer > 195) { this.retire(a); continue; }

      if (this.cam) {
        this.sphere.center.set(p.x, p.y + 1.2, p.z);
        a.root.visible = distPlayer < 145 && this.frustum.intersectsSphere(this.sphere);
        if (!a.root.visible) continue;
      }

      const r = a.route;
      if (r.length - a.t < 2.5 && !a.terminal) {
        if (this.connectNext(a)) continue;
        a.terminal = true;
      }

      // Check gap ahead for player & other traffic vehicles
      let blockedAhead = false;
      const fwd = r.at(a.t + Math.max(4.5, a.meta.dimensions.length * 0.9), a.offset);
      if (Math.hypot(fwd.x - this.player.x, fwd.z - this.player.z) < 4.5) blockedAhead = true;
      for (const o of this.actors) {
        if (o === a || !o.root.visible) continue;
        if (Math.hypot(fwd.x - o.root.position.x, fwd.z - o.root.position.z) < Math.max(4.8, (a.meta.dimensions.length + o.meta.dimensions.length) * 0.52)) {
          blockedAhead = true;
          break;
        }
      }
      const targetSpd = (blockedAhead || a.terminal && r.length - a.t < 2.8) ? 0 : a.cruise * (1 - wetness * 0.22);
      a.speed += (targetSpd - a.speed) * (1 - Math.exp(-(targetSpd < a.speed ? 4.5 : 1.8) * dt));
      a.t = Math.min(r.length, a.t + a.speed * dt);
      const cur = r.at(a.t, a.offset);
      const y = this.ground(cur.x, cur.z) + 0.09;
      p.set(cur.x, y, cur.z);
      const targetYaw = Math.atan2(cur.dx, cur.dz);
      const dy = Math.atan2(Math.sin(targetYaw - a.root.rotation.y), Math.cos(targetYaw - a.root.rotation.y));
      a.root.rotation.y += dy * (1 - Math.exp(-6.5 * dt));

      // Rotate all wheels proportionally & steer front wheels gently
      a.spin += (a.speed / Math.max(0.18, a.meta.wheel_radius)) * dt;
      for (const w of a.inst.wheels) {
        w.spinPivot.rotation.x = a.spin;
        if (w.meta.steer) w.steerPivot.rotation.y = Math.max(-0.4, Math.min(0.4, dy * 1.4));
      }
      a.inst.setLights({
        headlightsOn: true,
        braking: targetSpd < a.speed - 0.5 || a.speed < 0.3,
        siren: a.meta.has_siren && a.speed > 1.5,
        time,
      });
    }
  }

  draw(ctx) {
    for (const a of this.actors) {
      if (!a.root.visible) continue;
      ctx.fillStyle = a.meta.category === 'buses' ? '#e04f3e'
        : a.meta.category === 'autos' ? '#f5b82e'
        : a.meta.category === 'emergency' ? '#4f9eff'
        : '#eef2f5';
      ctx.fillRect(a.root.position.x - 1.5, a.root.position.z - 2.2, 3.0, 4.4);
    }
  }
}
