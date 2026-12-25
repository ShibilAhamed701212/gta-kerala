// Fast 2D Uniform-Grid Spatial Index (pure ES module, Node + browser compatible).
// Provides O(1) amortized insertion, box queries, radius queries, and nearest-item search.

const { floor, max, min, hypot } = Math;

export class SpatialIndex {
  constructor(cellSize = 32) {
    this.cellSize = cellSize;
    this.cells = new Map();
    this.bounds = new Map(); // item -> [x0, z0, x1, z1]
    this.count = 0;
  }

  _key(i, j) {
    return `${i},${j}`;
  }

  clear() {
    this.cells.clear();
    this.bounds.clear();
    this.count = 0;
  }

  insert(item, x0, z0, x1 = x0, z1 = z0) {
    const cs = this.cellSize;
    const i0 = floor(min(x0, x1) / cs);
    const i1 = floor(max(x0, x1) / cs);
    const j0 = floor(min(z0, z1) / cs);
    const j1 = floor(max(z0, z1) / cs);
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) {
        const k = this._key(i, j);
        let arr = this.cells.get(k);
        if (!arr) {
          arr = [];
          this.cells.set(k, arr);
        }
        arr.push(item);
      }
    }
    this.bounds.set(item, [min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1)]);
    this.count++;
    return item;
  }

  queryBox(x0, z0, x1, z1, predicate = null) {
    const cs = this.cellSize;
    const loX = min(x0, x1), hiX = max(x0, x1);
    const loZ = min(z0, z1), hiZ = max(z0, z1);
    const i0 = floor(loX / cs), i1 = floor(hiX / cs);
    const j0 = floor(loZ / cs), j1 = floor(hiZ / cs);
    const seen = new Set();
    const out = [];
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) {
        const arr = this.cells.get(this._key(i, j));
        if (!arr) continue;
        for (let idx = 0; idx < arr.length; idx++) {
          const item = arr[idx];
          if (seen.has(item)) continue;
          seen.add(item);
          const b = this.bounds.get(item);
          if (b && (b[2] < loX || b[0] > hiX || b[3] < loZ || b[1] > hiZ)) continue;
          if (!predicate || predicate(item)) out.push(item);
        }
      }
    }
    return out;
  }

  queryRadius(x, z, r, predicate = null) {
    const cands = this.queryBox(x - r, z - r, x + r, z + r, predicate);
    const r2 = r * r;
    return cands.filter(item => {
      const b = this.bounds.get(item);
      if (!b) return false;
      const cx = max(b[0], min(x, b[2]));
      const cz = max(b[1], min(z, b[3]));
      return (x - cx) ** 2 + (z - cz) ** 2 <= r2;
    });
  }

  nearest(x, z, maxDist = 100, distFn = null) {
    const cands = this.queryBox(x - maxDist, z - maxDist, x + maxDist, z + maxDist);
    let best = null;
    let bestD = maxDist;
    for (const item of cands) {
      let d;
      if (distFn) {
        d = distFn(item, x, z);
      } else {
        const b = this.bounds.get(item);
        const cx = (b[0] + b[2]) * 0.5;
        const cz = (b[1] + b[3]) * 0.5;
        d = hypot(x - cx, z - cz);
      }
      if (d < bestD) {
        bestD = d;
        best = item;
      }
    }
    return best ? { item: best, dist: bestD } : null;
  }
}
