// Unified WGS84 / Web Mercator (EPSG:3857) / Local Metres / XYZ Tile Coordinate System.
// Pure ES module: zero DOM dependencies (shared by browser runtime and Node validation).

export const EARTH_RADIUS = 6378137.0;
export const EARTH_CIRC = 40075016.686;
export const DEG2RAD = Math.PI / 180;
export const RAD2DEG = 180 / Math.PI;
export const MAX_LAT = 85.05112878;

const clampLat = lat => Math.max(-MAX_LAT, Math.min(MAX_LAT, lat));

/**
 * Convert WGS84 (lat, lon) in degrees to Web Mercator EPSG:3857 (mx, my) in metres.
 */
export function latLonToMercator(lat, lon) {
  const phi = clampLat(lat) * DEG2RAD;
  const mx = lon * DEG2RAD * EARTH_RADIUS;
  const my = Math.log(Math.tan(Math.PI * 0.25 + phi * 0.5)) * EARTH_RADIUS;
  return [mx, my];
}

/**
 * Convert Web Mercator EPSG:3857 (mx, my) in metres to WGS84 [lat, lon] in degrees.
 */
export function mercatorToLatLon(mx, my) {
  const lon = (mx / EARTH_RADIUS) * RAD2DEG;
  const lat = (2 * Math.atan(Math.exp(my / EARTH_RADIUS)) - Math.PI * 0.5) * RAD2DEG;
  return [lat, lon];
}

/**
 * Convert WGS84 (lat, lon) to fractional XYZ Slippy Map tile coordinates [tx, ty] at zoom z.
 */
export function latLonToTileFloat(lat, lon, z = 14) {
  const n = 2 ** z;
  const phi = clampLat(lat) * DEG2RAD;
  const tx = ((lon + 180) / 360) * n;
  const ty = ((1 - Math.asinh(Math.tan(phi)) / Math.PI) * 0.5) * n;
  return [tx, ty];
}

/**
 * Convert fractional XYZ Slippy Map tile coordinates [tx, ty] at zoom z to WGS84 [lat, lon].
 */
export function tileToLatLon(tx, ty, z = 14) {
  const n = 2 ** z;
  const lon = (tx / n) * 360 - 180;
  const lat = Math.atan(Math.sinh(Math.PI * (1 - (2 * ty) / n))) * RAD2DEG;
  return [lat, lon];
}

/**
 * Ground resolution in metres per tile at a given latitude and zoom.
 */
export function tileSizeMeters(lat, z = 14) {
  return (EARTH_CIRC * Math.cos(clampLat(lat) * DEG2RAD)) / (2 ** z);
}

/**
 * Great-circle Haversine distance in metres between two WGS84 points.
 */
export function haversineMeters(lat1, lon1, lat2, lon2) {
  const R = 6371008.8;
  const dLat = (lat2 - lat1) * DEG2RAD;
  const dLon = (lon2 - lon1) * DEG2RAD;
  const a =
    Math.sin(dLat * 0.5) ** 2 +
    Math.cos(lat1 * DEG2RAD) * Math.cos(lat2 * DEG2RAD) * Math.sin(dLon * 0.5) ** 2;
  return 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(Math.max(0, 1 - a)));
}

/**
 * Local tangent-aligned Web Mercator metre frame anchored at (lat0, lon0).
 * +X points East, +Z points South (matching Three.js ground plane & Slippy tile Y).
 */
export class GeoFrame {
  constructor(lat0, lon0, baseZoom = 14) {
    this.lat0 = lat0;
    this.lon0 = lon0;
    this.baseZoom = baseZoom;
    this.N = 2 ** baseZoom;
    const [X, Z] = latLonToTileFloat(lat0, lon0, baseZoom);
    this.X = X;
    this.Z = Z;
    this.unit = (EARTH_CIRC * Math.cos(clampLat(lat0) * DEG2RAD)) / this.N;
    this.cell = this.unit / 16;
  }

  /** WGS84 [lat, lon] -> local [x, z] metres. */
  latLonToLocal(lat, lon) {
    const [tx, ty] = latLonToTileFloat(lat, lon, this.baseZoom);
    return [(tx - this.X) * this.unit, (ty - this.Z) * this.unit];
  }

  /** Local [x, z] metres -> WGS84 [lat, lon]. */
  localToLatLon(x, z) {
    return tileToLatLon(this.X + x / this.unit, this.Z + z / this.unit, this.baseZoom);
  }

  /** Local [x, z] metres -> fractional tile coordinates at zoom z. */
  localToTileFloat(x, z, zZoom = this.baseZoom) {
    const scale = 2 ** (zZoom - this.baseZoom);
    return [(this.X + x / this.unit) * scale, (this.Z + z / this.unit) * scale];
  }

  /** Local [x, z] metres -> integer tile indices [tx, ty] at zoom z. */
  localToTile(x, z, zZoom = this.baseZoom) {
    const [fx, fy] = this.localToTileFloat(x, z, zZoom);
    return [Math.floor(fx), Math.floor(fy)];
  }

  /** Tile origin [x0, z0, sizeMeters] in local metres at zoom z. */
  tileOriginLocal(tx, ty, zZoom = this.baseZoom) {
    const scale = 2 ** (this.baseZoom - zZoom);
    const size = this.unit * scale;
    const x0 = (tx * scale - this.X) * this.unit;
    const z0 = (ty * scale - this.Z) * this.unit;
    return [x0, z0, size];
  }

  /** Vector-tile coordinate (u, v) in [0..extent] -> local [x, z] metres. */
  tileToLocal(tx, ty, u, v, extent = 4096, zZoom = this.baseZoom) {
    const [x0, z0, size] = this.tileOriginLocal(tx, ty, zZoom);
    return [x0 + (u / extent) * size, z0 + (v / extent) * size];
  }

  /** Local [x, z] -> integer world cell index (16x16 cells per zoom-14 tile). */
  cellX(x) {
    return Math.floor(this.X * 16 + x / this.cell);
  }

  cellZ(z) {
    return Math.floor(this.Z * 16 + z / this.cell);
  }

  /** Local origin [x0, z0] of cell (bx, bz). */
  cellOrigin(bx, bz) {
    return [(bx - this.X * 16) * this.cell, (bz - this.Z * 16) * this.cell];
  }
}

/**
 * Verify that the eastern edge of tile (tx, ty) equals the western edge of (tx+1, ty),
 * and the southern edge of (tx, ty) equals the northern edge of (tx, ty+1).
 */
export function checkTileSeamContinuity(frame, tx, ty, z = frame.baseZoom) {
  const extent = 4096;
  let maxErr = 0;
  for (let k = 0; k <= 8; k++) {
    const t = (k / 8) * extent;
    const [ax, az] = frame.tileToLocal(tx, ty, extent, t, extent, z);
    const [bx, bz] = frame.tileToLocal(tx + 1, ty, 0, t, extent, z);
    maxErr = Math.max(maxErr, Math.hypot(ax - bx, az - bz));

    const [cx, cz] = frame.tileToLocal(tx, ty, t, extent, extent, z);
    const [dx, dz] = frame.tileToLocal(tx, ty + 1, t, 0, extent, z);
    maxErr = Math.max(maxErr, Math.hypot(cx - dx, cz - dz));
  }
  return maxErr;
}
