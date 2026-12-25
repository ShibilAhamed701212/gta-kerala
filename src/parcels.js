// Parcel-Aware Plot Boundary, Compound Wall, Gate & Driveway Helper.
// Explicitly distinguishes verified OSM barriers from conservative inferred residential/institutional plots.
// Never presents inferred plots as official cadastral boundaries.

const { abs, min, max, hypot } = Math;

const MODERN_FAMILIES = new Set(['modern', 'modern_villa', 'flats', 'lodge']);
const TRAD_FAMILIES = new Set(['traditional', 'nalukettu', 'heritage_colonial', 'community']);
const INST_FAMILIES = new Set(['school', 'clinic', 'gov_office', 'temple', 'church', 'mosque']);
const COMMERCIAL_NO_WALL = new Set([
  'shop', 'tea', 'bakery', 'market_hall', 'mall', 'kiosk', 'heritage_shophouse', 'terminal', 'fuel', 'office',
]);

/**
 * Emit a verified OSM barrier polyline (wall / fence / retaining_wall) onto geometry batches.
 */
export function emitVerifiedBarrier(barrier, b, ground) {
  const pts = barrier.pts;
  if (!pts || pts.length < 2) return 0;
  const h = min(2.4, max(0.9, barrier.height || 1.35));
  const isRetaining = barrier.kind === 'retaining_wall';
  const isFence = barrier.kind === 'fence';
  const col = isRetaining ? 0x8f8271 : barrier.material === 'laterite' ? 0xa3543b : 0xddd2be;
  const slot = barrier.material === 'laterite' || isRetaining ? 1 : 2;
  let emitted = 0;
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], c = pts[i];
    const dx = c.x - a.x, dz = c.y - a.y, L = hypot(dx, dz);
    if (L < 0.35) continue;
    const ga = ground(a.x, a.y), gc = ground(c.x, c.y);
    const bot = min(ga, gc) - 0.35;
    const top = max(ga, gc) + h;
    const nx = (-dz / L) * (isFence ? 0.04 : 0.11);
    const nz = (dx / L) * (isFence ? 0.04 : 0.11);
    const batch = isFence ? b.metal : b.masonry;
    const p = (x, y, z) => [x, y, z];
    // Both faces + coping cap
    batch.quad(p(a.x + nx, bot, a.y + nz), p(c.x + nx, bot, c.y + nz), p(c.x + nx, top, c.y + nz), p(a.x + nx, top, a.y + nz), isFence ? 0x383a38 : col);
    batch.quad(p(c.x - nx, bot, c.y - nz), p(a.x - nx, bot, a.y - nz), p(a.x - nx, top, a.y - nz), p(c.x - nx, top, c.y - nz), isFence ? 0x383a38 : col);
    if (!isFence) {
      ;(batch.slots ??= []).push(slot, slot, slot, slot, slot, slot, slot, slot, slot, slot, slot, slot);
      b.walls.quad(p(a.x + nx * 1.25, top, a.y + nz * 1.25), p(c.x + nx * 1.25, top, c.y + nz * 1.25), p(c.x - nx * 1.25, top, c.y - nz * 1.25), p(a.x - nx * 1.25, top, a.y - nz * 1.25), 0xd8ccb5);
    }
    emitted++;
  }
  return emitted;
}

/**
 * Determine whether a building should receive a conservative inferred front compound wall,
 * gate, driveway, and yard marker (only when verified clearance exists behind road/sidewalk).
 */
export function buildInferredParcel({
  o, kind, L, seed, grade, free, box, panel, b, face, v,
}) {
  if (COMMERCIAL_NO_WALL.has(kind) || kind === 'heritage_warehouse' || kind === 'warehouse') {
    return null;
  }
  if (L < 5.4) return null;

  const isModern = MODERN_FAMILIES.has(kind);
  const isInst = INST_FAMILIES.has(kind);
  const isTrad = TRAD_FAMILIES.has(kind);
  if (!isModern && !isInst && !isTrad) return null;

  // Try setback distances from largest (Panampilly Nagar villa garden) down to compact urban plot
  const preferred = kind === 'modern_villa' || kind === 'school'
    ? [3.2, 2.5, 1.9, 1.35, 0.9]
    : [2.4, 1.85, 1.3, 0.9];
  const wallR = preferred.find(r => free(r, 0.42));
  if (!wallR || wallR < 0.85) return null;

  const iron = 0x2c2f30;
  const mid = L * 0.5;
  const gateHalf = min(kind === 'school' ? 2.1 : 1.55, L * 0.21);

  // Distinct Kerala wall language by architectural family
  const wallStyle = kind === 'temple'
    ? 'temple_striped'
    : isModern
      ? 'modern_concrete'
      : (seed % 2 === 0 ? 'laterite' : 'lime_plaster');
  const wallH = kind === 'temple' ? 1.55 : isModern ? 1.32 : isInst ? 1.48 : 1.16;
  const wallSlot = wallStyle === 'laterite' ? 1 : 2;
  const wallCol = wallStyle === 'laterite'
    ? 0xa4543c
    : wallStyle === 'modern_concrete'
      ? (seed % 2 === 0 ? 0xebe6dc : 0xd9d3c9)
      : 0xe7ddca;

  let wallsBuilt = 0;
  for (const [wa, wc] of [[0.12, mid - gateHalf], [mid + gateHalf, L - 0.12]]) {
    if (wc - wa < 0.85) continue;
    const ga = grade(wa, wallR), gc = grade(wc, wallR);
    if (abs(ga - gc) > 0.72) continue;
    const h = (ga + gc) * 0.5;
    const low = min(ga, gc) - 0.28;

    box('masonry', wa, wc, low, h + wallH, wallR - 0.16, wallR, wallCol, wallSlot);

    if (wallStyle === 'temple_striped') {
      // Iconic Kerala temple red-and-white vertical stripes on compound wall
      for (let sx = wa; sx < wc - 0.22; sx += 0.52) {
        const stripeCol = Math.floor((sx - wa) / 0.52) % 2 === 0 ? 0xb53924 : 0xf4eee0;
        panel('trim', sx, min(wc, sx + 0.50), h + 0.08, h + wallH - 0.04, wallR + 0.015, stripeCol);
      }
      box('roof', wa - 0.04, wc + 0.04, h + wallH, h + wallH + 0.15, wallR - 0.25, wallR + 0.09, 0xc75c36);
    } else if (wallStyle === 'modern_concrete') {
      // Modern Panampilly Nagar horizontal groove band + slatted dark steel privacy panel + crisp coping
      box('walls', wa, wc, h + wallH, h + wallH + 0.10, wallR - 0.22, wallR + 0.06, 0x45494c);
      if (wc - wa > 2.2) {
        const lx = wa + 0.55, rx = wc - 0.55;
        box('metal', lx, rx, h + wallH * 0.55, h + wallH * 0.86, wallR - 0.03, wallR + 0.03, 0x2c3032);
        for (let sl = lx + 0.12; sl < rx - 0.08; sl += 0.14) {
          panel('trim', sl, sl + 0.04, h + wallH * 0.58, h + wallH * 0.83, wallR + 0.035, 0x8b6745);
        }
      }
    } else {
      // Traditional rounded/sloped plaster coping cap
      box('walls', wa, wc, h + wallH, h + wallH + 0.10, wallR - 0.22, wallR + 0.06, 0xd8ccb5);
    }

    // Gate pillars with cap lamps on inner ends
    const innerPx = wa < mid ? wc : wa;
    const outerPx = wa < mid ? wa : wc;
    for (const px of [outerPx, innerPx]) {
      const pTop = h + wallH + (px === innerPx ? 0.46 : 0.22);
      const pCol = isModern ? 0x676b6d : 0xd0c2a8;
      box('walls', px - 0.16, px + 0.16, grade(px, wallR) - 0.22, pTop, wallR - 0.22, wallR + 0.07, pCol);
      box('masonry', px - 0.21, px + 0.21, pTop, pTop + 0.09, wallR - 0.27, wallR + 0.12, isModern ? 0x35393b : 0x9b8c78, 3);
      if (px === innerPx && (isModern || kind === 'heritage_colonial')) {
        // Warm globe/box gate pillar lantern
        box('trim', px - 0.09, px + 0.09, pTop + 0.09, pTop + 0.28, wallR - 0.15, wallR + 0.01, 0xffe4a8);
        box('metal', px - 0.11, px + 0.11, pTop + 0.28, pTop + 0.32, wallR - 0.17, wallR + 0.03, iron);
      }
    }

    // Metal gate leaf folded inward slightly along drive side
    const gx = innerPx;
    const leafDepth = min(gateHalf * 0.85, wallR - 0.22);
    if (leafDepth > 0.45) {
      const gCol = isModern ? 0x2a2f32 : 0x2f2822;
      for (const gt of [0.18, wallH * 0.88]) {
        box('metal', gx - 0.028, gx + 0.028, h + gt, h + gt + 0.055, wallR - leafDepth, wallR - 0.16, gCol);
      }
      const stepB = max(0.12, leafDepth / 6);
      for (let bz = wallR - 0.22; bz > wallR - leafDepth + 0.05; bz -= stepB) {
        box('metal', gx - 0.018, gx + 0.018, h + 0.22, h + wallH * 0.90, bz - 0.02, bz, gCol);
      }
    }
    wallsBuilt++;
  }

  // Interlock-paver driveway apron from building front through gate
  if (wallsBuilt > 0 && wallR >= 1.25 && face) {
    const dl = mid - gateHalf + 0.08, dr = mid + gateHalf - 0.08;
    const y0 = grade(mid, 0.25) + 0.045;
    const y1 = grade(mid, wallR + 0.35) + 0.045;
    const pSlot = isModern ? 5 : 3;
    const pCol = isModern ? 0xc8bfb0 : 0xc2aa8e;
    face('masonry', v(dl, y0, 0.06), v(dr, y0, 0.06), v(dr, y1, wallR + 0.45), v(dl, y1, wallR + 0.45), pCol, (dr - dl) / 1.4, (wallR + 0.4) / 1.4, pSlot);
  }

  // Side return walls connecting front wall back to building corners
  if (wallsBuilt > 0 && wallR >= 1.15) {
    for (const sx of [0.12, L - 0.12]) {
      const gh = (grade(sx, 0.12) + grade(sx, wallR)) * 0.5;
      box('masonry', sx - 0.11, sx + 0.11, min(grade(sx, 0.12), grade(sx, wallR)) - 0.22, gh + wallH * 0.92, 0.04, wallR - 0.16, wallCol, wallSlot);
    }
  }

  return {
    verified: false,
    inferred: true,
    setbackM: wallR,
    wallStyle,
    hasDriveway: wallR >= 1.25,
    hasGardenStrip: wallR >= 1.8 && (isModern || isTrad),
  };
}
