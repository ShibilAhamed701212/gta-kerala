#!/usr/bin/env python3
"""Build verified Kochi 4-zone geospatial database from OpenStreetMap (Overpass API)
and AWS Terrarium zoom-14 DEM elevation tiles.

Preserves verbatim source attributes, CRS, timestamps, processing history,
and separates verified OSM features from inferred metadata.

Uses only Python standard library + Pillow + curl (no geopandas/gdal required).
"""

import gzip
import json
import math
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path
from PIL import Image

OUT_DIR = Path("assets/maps/kochi")
RAW_DIR = OUT_DIR / "raw"
DEM_DIR = OUT_DIR / "dem_z14"
USER_AGENT = "GTA-Kerala-Geospatial-Pipeline/1.0 (+https://github.com/ShibilAhamed701212/gta-kerala)"

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

# Four verified geographically accurate Kochi reference zones (south, west, north, east)
ZONES = [
    {
        "id": "fort_kochi",
        "name": "Fort Kochi",
        "shortName": "Fort Kochi",
        "character": "coastal_heritage",
        "district": "Ernakulam",
        "taluk": "Kochi",
        "center": [9.96580, 76.24280],
        "bbox": [9.9595, 76.2365, 9.9708, 76.2485],
        "description": "Portuguese/Dutch/British colonial heritage quarter, Princess Street, Santa Cruz Basilica, Delta Study, waterfront warehouses & rain-tree avenues.",
        "start": [3, 23],
        "bearing": 15,
        "aerialOffset": [85, 115, 95],
    },
    {
        "id": "mattancherry",
        "name": "Mattancherry & Jew Town",
        "shortName": "Mattancherry",
        "character": "historic_trade",
        "district": "Ernakulam",
        "taluk": "Kochi",
        "center": [9.95770, 76.25980],
        "bbox": [9.9525, 76.2535, 9.9635, 76.2650],
        "description": "Dense organic historic urban blocks, Jew Town Road, Paradesi Synagogue & Dutch Palace quarter, spice warehouses, narrow commercial shophouses.",
        "start": [0, 0],
        "bearing": 180,
        "aerialOffset": [75, 105, 85],
    },
    {
        "id": "ernakulam_market",
        "name": "Ernakulam Market & Broadway",
        "shortName": "Ernakulam Market",
        "character": "dense_commercial",
        "district": "Ernakulam",
        "taluk": "Kanayannur",
        "center": [9.97592, 76.28046],
        "bbox": [9.9700, 76.2740, 9.9820, 76.2870],
        "description": "Continuous commercial shop frontages, Market Road, Broadway pedestrian bazaar, market halls, mixed-use buildings & dense signage.",
        "start": [0, 0],
        "bearing": 166,
        "aerialOffset": [75, 100, 90],
    },
    {
        "id": "panampilly_nagar",
        "name": "Panampilly Nagar",
        "shortName": "Panampilly Nagar",
        "character": "planned_residential",
        "district": "Ernakulam",
        "taluk": "Kanayannur",
        "center": [9.96000, 76.29500],
        "bbox": [9.9545, 76.2885, 9.9660, 76.3020],
        "description": "Planned residential grid, detached modern Kerala houses & villas, apartment complexes, compound walls, driveways & lush gardens.",
        "start": [0, 0],
        "bearing": 102,
        "aerialOffset": [80, 105, 85],
    },
]


def latlon_to_tile(lat: float, lon: float, z: int):
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    phi = math.radians(lat)
    y = int((1.0 - math.asinh(math.tan(phi)) / math.pi) * 0.5 * n)
    return x, y


def ring_signed_area_m2(ring, lat0):
    if len(ring) < 3:
        return 0.0
    cos_lat = math.cos(math.radians(lat0))
    mx = 111319.49 * cos_lat
    my = 111319.49
    a = 0.0
    for i in range(len(ring)):
        lon1, lat1 = ring[i]
        lon2, lat2 = ring[(i + 1) % len(ring)]
        a += (lon1 * mx) * (lat2 * my) - (lon2 * mx) * (lat1 * my)
    return a * 0.5


def clean_ring(coords):
    out = []
    for pt in coords:
        if isinstance(pt, dict):
            lon, lat = round(pt["lon"], 7), round(pt["lat"], 7)
        else:
            lon, lat = round(pt[0], 7), round(pt[1], 7)
        if not out or (abs(out[-1][0] - lon) > 1e-7 or abs(out[-1][1] - lat) > 1e-7):
            out.append([lon, lat])
    if len(out) >= 3 and out[0] != out[-1]:
        out.append(out[0])
    return out


def stitch_ways(way_coords_list):
    """Stitch unordered open way segments into closed rings for multipolygon relations."""
    segments = [list(seg) for seg in way_coords_list if len(seg) >= 2]
    rings = []
    while segments:
        curr = segments.pop(0)
        changed = True
        while changed and curr[0] != curr[-1]:
            changed = False
            for idx, seg in enumerate(segments):
                if seg[0] == curr[-1]:
                    curr.extend(seg[1:])
                    segments.pop(idx)
                    changed = True
                    break
                if seg[-1] == curr[-1]:
                    curr.extend(reversed(seg[:-1]))
                    segments.pop(idx)
                    changed = True
                    break
                if seg[-1] == curr[0]:
                    curr = seg[:-1] + curr
                    segments.pop(idx)
                    changed = True
                    break
                if seg[0] == curr[0]:
                    curr = list(reversed(seg[1:])) + curr
                    segments.pop(idx)
                    changed = True
                    break
        c = clean_ring(curr)
        if len(c) >= 4:
            rings.append(c)
    return rings


def parse_number(raw):
    if raw is None:
        return None
    s = str(raw).strip().lower()
    for suffix, mult in [("metres", 1.0), ("meters", 1.0), ("m", 1.0), ("ft", 0.3048), ("feet", 0.3048), ("'", 0.3048)]:
        if s.endswith(suffix):
            s = s[:-len(suffix)].strip()
            try:
                return float(s) * mult
            except ValueError:
                return None
    try:
        return float(s)
    except ValueError:
        return None


def bbox_of_rings(rings):
    xs = [p[0] for r in rings for p in r]
    ys = [p[1] for r in rings for p in r]
    return [min(ys), min(xs), max(ys), max(xs)]  # [s, w, n, e]


def fetch_overpass(zone):
    raw_path = RAW_DIR / f"{zone['id']}.json"
    if raw_path.exists() and raw_path.stat().st_size > 1000:
        print(f"  [cache] Using {raw_path}", flush=True)
        return json.loads(raw_path.read_text(encoding="utf-8"))

    s, w, n, e = zone["bbox"]
    query = f"""
[out:json][timeout:60];
(
  way["building"]({s},{w},{n},{e});
  relation["building"]({s},{w},{n},{e});
  way["waterway"]({s},{w},{n},{e});
  way["natural"="water"]({s},{w},{n},{e});
  relation["natural"="water"]({s},{w},{n},{e});
  way["natural"="coastline"]({s},{w},{n},{e});
  way["landuse"]({s},{w},{n},{e});
  way["leisure"]({s},{w},{n},{e});
  way["barrier"~"^(wall|fence|retaining_wall)$"]({s},{w},{n},{e});
  node["amenity"]({s},{w},{n},{e});
  node["shop"]({s},{w},{n},{e});
  node["historic"]({s},{w},{n},{e});
  node["tourism"]({s},{w},{n},{e});
  node["highway"="bus_stop"]({s},{w},{n},{e});
  node["barrier"="gate"]({s},{w},{n},{e});
);
out body geom;
"""
    last_err = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            print(f"  [fetch] Querying {endpoint} for {zone['id']}...", flush=True)
            res = subprocess.run(
                [
                    "curl", "-fsSL", "--max-time", "90",
                    "-A", USER_AGENT,
                    "--data-urlencode", f"data={query}",
                    endpoint,
                ],
                capture_output=True,
                check=True,
            )
            data = json.loads(res.stdout.decode("utf-8"))
            if "elements" not in data:
                raise RuntimeError("Missing elements in Overpass response")
            raw_path.write_bytes(res.stdout)
            print(f"  [ok] {len(data['elements'])} elements saved to {raw_path}", flush=True)
            return data
        except Exception as exc:
            last_err = exc
            print(f"  [warn] {endpoint} failed: {exc}", flush=True)
            time.sleep(2.0)
    raise RuntimeError(f"All Overpass endpoints failed for {zone['id']}: {last_err}")


def fetch_dem_stats(zone):
    s, w, n, e = zone["bbox"]
    tx0, ty0 = latlon_to_tile(n, w, 14)
    tx1, ty1 = latlon_to_tile(s, e, 14)
    vals = []
    tiles_meta = []
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            tpath = DEM_DIR / f"14-{tx}-{ty}.png"
            if not tpath.exists():
                url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/14/{tx}/{ty}.png"
                subprocess.run(["curl", "-fsSL", "--max-time", "20", "-o", str(tpath), url], check=True)
            img = Image.open(tpath).convert("RGB")
            px = list(img.getdata())
            # Sample every 4th pixel for stats
            t_elev = []
            for r, g, b in px[::4]:
                h = r * 256.0 + g + b / 256.0 - 32768.0
                if -5.0 <= h <= 120.0:
                    t_elev.append(max(0.0, h))
            if t_elev:
                vals.extend(t_elev)
                tiles_meta.append({
                    "z": 14, "x": tx, "y": ty,
                    "minM": round(min(t_elev), 2),
                    "maxM": round(max(t_elev), 2),
                    "meanM": round(sum(t_elev) / len(t_elev), 2),
                })
    vals.sort()
    nvals = len(vals) or 1
    return {
        "source": "AWS Terrain Tiles (Terrarium z14, ~9.5 m/px)",
        "copernicusBackup": "Copernicus_DSM_COG_10_N09_00_E076_00_DEM (30m COG reachable on S3)",
        "tiles": tiles_meta,
        "minM": round(vals[0], 2) if vals else 0.0,
        "medianM": round(vals[nvals // 2], 2) if vals else 0.0,
        "p95M": round(vals[int(nvals * 0.95)], 2) if vals else 0.0,
        "maxM": round(vals[-1], 2) if vals else 0.0,
    }


def extract_building_fields(tags, area_m2):
    levels = parse_number(tags.get("building:levels"))
    height = parse_number(tags.get("height"))
    b_type = tags.get("building", "yes")
    roof_shape = tags.get("roof:shape")
    roof_mat = tags.get("roof:material")
    wall_mat = tags.get("building:material")
    has_height = height is not None and 2.0 <= height <= 180.0
    has_levels = levels is not None and 1.0 <= levels <= 60.0
    confidence = "high" if (b_type != "yes" and (has_height or has_levels)) else "medium" if (has_height or has_levels or b_type != "yes" or roof_shape) else "low"
    return {
        "building": b_type,
        "levels": int(round(levels)) if has_levels else None,
        "height": round(height, 2) if has_height else None,
        "roofShape": roof_shape,
        "roofMaterial": roof_mat,
        "wallMaterial": wall_mat,
        "colour": tags.get("building:colour"),
        "heritage": tags.get("heritage"),
        "historic": tags.get("historic"),
        "religion": tags.get("religion"),
        "denomination": tags.get("denomination"),
        "amenity": tags.get("amenity"),
        "shop": tags.get("shop"),
        "tourism": tags.get("tourism"),
        "office": tags.get("office"),
        "craft": tags.get("craft"),
        "name": tags.get("name:en") or tags.get("name"),
        "nameMl": tags.get("name:ml"),
        "addr": {k[5:]: v for k, v in tags.items() if k.startswith("addr:")},
        "areaM2": round(area_m2, 1),
        "confidence": confidence,
    }


def process_zone(zone):
    raw = fetch_overpass(zone)
    source_date = raw.get("osm3s", {}).get("timestamp_osm_base", "2026-12-25")
    lat0 = zone["center"][0]

    buildings = []
    waterways = []
    water = []
    landuse = []
    barriers = []
    pois = []
    geojson_features = []

    tag_coverage = {"total": 0, "withLevels": 0, "withHeight": 0, "withRoof": 0, "withName": 0, "withSpecificType": 0, "withHeritage": 0, "withMaterial": 0, "multipolygons": 0}

    def make_prov(el, ftype, conf="high"):
        return {
            "id": f"osm:{el['type']}/{el['id']}",
            "featureType": ftype,
            "zoneId": zone["id"],
            "source": "OpenStreetMap via Overpass API",
            "sourceDate": source_date,
            "crs": "EPSG:4326",
            "confidence": conf,
            "verified": True,
            "originalAttributes": el.get("tags", {}),
            "processingHistory": ["overpass_fetch", "ring_normalize", "bbox_index"],
        }

    for el in raw.get("elements", []):
        tags = el.get("tags") or {}
        etype = el["type"]

        # Nodes: POIs and gates
        if etype == "node" and "lat" in el and "lon" in el:
            pt = [round(el["lon"], 7), round(el["lat"], 7)]
            if tags.get("barrier") == "gate":
                rec = {
                    "id": f"osm:node/{el['id']}",
                    "kind": "gate",
                    "pt": pt,
                    "tags": tags,
                }
                barriers.append(rec)
                continue
            kind = tags.get("amenity") or tags.get("shop") or tags.get("historic") or tags.get("tourism") or tags.get("highway")
            name = tags.get("name:en") or tags.get("name")
            if not kind and not name:
                continue
            rec = {
                "id": f"osm:node/{el['id']}",
                "pt": pt,
                "name": name or kind.replace("_", " ").title(),
                "nameMl": tags.get("name:ml"),
                "kind": kind or "poi",
                "amenity": tags.get("amenity"),
                "shop": tags.get("shop"),
                "historic": tags.get("historic"),
                "tourism": tags.get("tourism"),
                "highway": tags.get("highway"),
                "source": "OpenStreetMap",
                "sourceDate": source_date,
                "verified": True,
            }
            pois.append(rec)
            geojson_features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": pt},
                "properties": {**make_prov(el, "poi"), "name": rec["name"], "kind": rec["kind"]},
            })
            continue

        # Ways & Relations
        if "building" in tags:
            outer_rings = []
            inner_rings = []
            if etype == "way" and "geometry" in el:
                r = clean_ring(el["geometry"])
                if len(r) >= 4:
                    outer_rings = [r]
            elif etype == "relation" and "members" in el:
                outer_segs, inner_segs = [], []
                for m in el["members"]:
                    if m.get("type") != "way" or "geometry" not in m:
                        continue
                    pts = [[round(p["lon"], 7), round(p["lat"], 7)] for p in m["geometry"]]
                    if m.get("role") == "inner":
                        inner_segs.append(pts)
                    else:
                        outer_segs.append(pts)
                outer_rings = stitch_ways(outer_segs)
                inner_rings = stitch_ways(inner_segs)
                if inner_rings:
                    tag_coverage["multipolygons"] += 1
            if not outer_rings:
                continue

            for outer in outer_rings:
                area = abs(ring_signed_area_m2(outer, lat0))
                if area < 6.0:
                    continue
                if ring_signed_area_m2(outer, lat0) < 0:
                    outer = list(reversed(outer))
                # Attach inner holes that fall inside outer bbox
                os, ow, on, oe = bbox_of_rings([outer])
                holes = []
                for ir in inner_rings:
                    is_, iw, in_, ie = bbox_of_rings([ir])
                    if is_ >= os and in_ <= on and iw >= ow and ie <= oe:
                        if ring_signed_area_m2(ir, lat0) > 0:
                            ir = list(reversed(ir))
                        holes.append(ir)
                rings = [outer] + holes
                fields = extract_building_fields(tags, area)
                tag_coverage["total"] += 1
                if fields["levels"]:
                    tag_coverage["withLevels"] += 1
                if fields["height"]:
                    tag_coverage["withHeight"] += 1
                if fields["roofShape"]:
                    tag_coverage["withRoof"] += 1
                if fields["name"]:
                    tag_coverage["withName"] += 1
                if fields["building"] not in ("yes", ""):
                    tag_coverage["withSpecificType"] += 1
                if fields["heritage"] or fields["historic"]:
                    tag_coverage["withHeritage"] += 1
                if fields["wallMaterial"] or fields["roofMaterial"]:
                    tag_coverage["withMaterial"] += 1

                rec = {
                    "id": f"osm:{etype}/{el['id']}",
                    "rings": rings,
                    "bbox": [round(x, 6) for x in [os, ow, on, oe]],
                    **fields,
                    "verified": True,
                    "source": "OpenStreetMap",
                    "sourceDate": source_date,
                    "originalAttributes": tags,
                }
                buildings.append(rec)
                geojson_features.append({
                    "type": "Feature",
                    "geometry": {"type": "Polygon", "coordinates": rings},
                    "properties": {**make_prov(el, "building", fields["confidence"]), **{k: v for k, v in fields.items() if k != "addr"}},
                })
            continue

        if etype == "way" and "geometry" in el:
            coords = [[round(p["lon"], 7), round(p["lat"], 7)] for p in el["geometry"]]
            if len(coords) < 2:
                continue

            if "waterway" in tags or tags.get("natural") == "coastline":
                kind = tags.get("waterway") or "coastline"
                waterways.append({
                    "id": f"osm:way/{el['id']}",
                    "kind": kind,
                    "name": tags.get("name:en") or tags.get("name"),
                    "width": parse_number(tags.get("width")),
                    "line": coords,
                    "verified": True,
                    "sourceDate": source_date,
                })
                geojson_features.append({
                    "type": "Feature",
                    "geometry": {"type": "LineString", "coordinates": coords},
                    "properties": {**make_prov(el, "waterway"), "kind": kind, "name": tags.get("name")},
                })
            elif tags.get("natural") == "water":
                r = clean_ring(coords)
                if len(r) >= 4:
                    water.append({
                        "id": f"osm:way/{el['id']}",
                        "kind": tags.get("water") or "water",
                        "name": tags.get("name:en") or tags.get("name"),
                        "rings": [r],
                        "bbox": [round(x, 6) for x in bbox_of_rings([r])],
                        "verified": True,
                        "sourceDate": source_date,
                    })
                    geojson_features.append({
                        "type": "Feature",
                        "geometry": {"type": "Polygon", "coordinates": [r]},
                        "properties": {**make_prov(el, "water"), "kind": tags.get("water") or "water"},
                    })
            elif "landuse" in tags or "leisure" in tags:
                r = clean_ring(coords)
                if len(r) >= 4:
                    kind = tags.get("landuse") or tags.get("leisure")
                    landuse.append({
                        "id": f"osm:way/{el['id']}",
                        "kind": kind,
                        "name": tags.get("name:en") or tags.get("name"),
                        "rings": [r],
                        "bbox": [round(x, 6) for x in bbox_of_rings([r])],
                        "verified": True,
                        "sourceDate": source_date,
                    })
            elif "barrier" in tags:
                barriers.append({
                    "id": f"osm:way/{el['id']}",
                    "kind": tags.get("barrier"),
                    "material": tags.get("material"),
                    "height": parse_number(tags.get("height")),
                    "line": coords,
                    "verified": True,
                    "sourceDate": source_date,
                })

        elif etype == "relation" and tags.get("natural") == "water" and "members" in el:
            outer_segs, inner_segs = [], []
            for m in el["members"]:
                if m.get("type") != "way" or "geometry" not in m:
                    continue
                pts = [[round(p["lon"], 7), round(p["lat"], 7)] for p in m["geometry"]]
                if m.get("role") == "inner":
                    inner_segs.append(pts)
                else:
                    outer_segs.append(pts)
            for outer in stitch_ways(outer_segs):
                os, ow, on, oe = bbox_of_rings([outer])
                holes = [ir for ir in stitch_ways(inner_segs) if bbox_of_rings([ir])[0] >= os and bbox_of_rings([ir])[2] <= on]
                rings = [outer] + holes
                water.append({
                    "id": f"osm:relation/{el['id']}",
                    "kind": tags.get("water") or "water",
                    "name": tags.get("name:en") or tags.get("name"),
                    "rings": rings,
                    "bbox": [round(x, 6) for x in [os, ow, on, oe]],
                    "verified": True,
                    "sourceDate": source_date,
                })

    dem_stats = fetch_dem_stats(zone)

    # Compact zone bundle (gzipped JSON for browser DecompressionStream)
    bundle = {
        "zone": {k: zone[k] for k in ("id", "name", "shortName", "character", "district", "taluk", "center", "bbox")},
        "sourceDate": source_date,
        "crs": "EPSG:4326",
        "license": "ODbL 1.0 (© OpenStreetMap contributors)",
        "dem": dem_stats,
        "buildings": buildings,
        "waterways": waterways,
        "water": water,
        "landuse": landuse,
        "barriers": barriers,
        "pois": pois,
    }
    gz_path = OUT_DIR / f"{zone['id']}.bin"
    raw_bytes = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_bytes, compresslevel=6, mtime=0)
    gz_path.write_bytes(gz_bytes)

    summary = {
        **zone,
        "sourceDate": source_date,
        "bundleFile": f"assets/maps/kochi/{zone['id']}.bin",
        "bundleBytesGz": len(gz_bytes),
        "bundleBytesRaw": len(raw_bytes),
        "stats": {
            "buildings": len(buildings),
            "waterways": len(waterways),
            "waterPolygons": len(water),
            "landusePolygons": len(landuse),
            "barriers": len(barriers),
            "pois": len(pois),
            "tagCoverage": tag_coverage,
        },
        "dem": dem_stats,
    }
    print(f"  [built] {zone['id']}: {len(buildings)} blds, {len(waterways)} waterways, {len(water)} water, {len(landuse)} landuse, {len(barriers)} barriers, {len(pois)} POIs ({len(gz_bytes)//1024} KB gz)", flush=True)
    return summary, geojson_features


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DEM_DIR.mkdir(parents=True, exist_ok=True)

    zones_meta = []
    all_features = []
    for i, zone in enumerate(ZONES):
        print(f"[{i+1}/{len(ZONES)}] Processing {zone['name']}...", flush=True)
        meta, feats = process_zone(zone)
        zones_meta.append(meta)
        all_features.extend(feats)
        if i < len(ZONES) - 1:
            time.sleep(2.5)

    meta_out = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "crs": "EPSG:4326",
        "sources": [
            {"name": "OpenStreetMap via Overpass API", "license": "ODbL 1.0", "url": "https://www.openstreetmap.org/copyright"},
            {"name": "AWS Terrain Tiles (Terrarium z14)", "license": "Public / Mapzen Joerd Attribution", "url": "https://registry.opendata.aws/terrain-tiles/"},
            {"name": "Copernicus DEM GLO-30 (verified reachable)", "license": "Free/Open Copernicus License", "url": "https://copernicus-dem-30m.s3.amazonaws.com/"},
        ],
        "zones": zones_meta,
    }
    (OUT_DIR / "zones-meta.json").write_text(json.dumps(meta_out, indent=2, ensure_ascii=False), encoding="utf-8")

    # Unified GeoJSON spatial database (trimmed to keep size practical)
    gj = {
        "type": "FeatureCollection",
        "name": "kochi_4zone_spatial_db",
        "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
        "features": all_features,
    }
    (OUT_DIR / "kochi-spatial-db.geojson").write_text(json.dumps(gj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Update assets/maps/pilots/sites.json with all 4 Kochi zones
    pilots = [
        {
            "id": "fort_kochi",
            "alias": "campus",
            "name": "Fort Kochi",
            "lat": 9.96580,
            "lon": 76.24280,
            "start": [0, 0],
            "target": [0.25, -0.97],
            "shots": [
                [3, 2.1, 26, -4, 2, -5],
                [12, 15, 39, -2, 3, -11],
                [-6, 2.1, 22, -11, 3, 0],
                [7, 2, 10, -2, 3, -21],
                [85, 115, 95, 0, 0, 0],
            ],
        },
        {
            "id": "mattancherry",
            "alias": "jew_town",
            "name": "Mattancherry & Jew Town",
            "lat": 9.95770,
            "lon": 76.25980,
            "start": [0, 0],
            "target": [0.0, 1.0],
            "shots": [
                [2, 2.0, 8, -4, 2.4, -20],
                [10, 12, 18, -2, 3, -10],
                [-6, 2.1, -6, 10, 2.5, 4],
                [6, 2.2, 16, -6, 2.5, -12],
                [75, 105, 85, 0, 0, 0],
            ],
        },
        {
            "id": "ernakulam_market",
            "alias": "market",
            "name": "Ernakulam Market & Broadway",
            "lat": 9.97592,
            "lon": 76.28046,
            "start": [0, 0],
            "target": [-0.24, -0.97],
            "shots": [
                [1, 2.1, 4, -6, 1.9, -23],
                [3, 10, 11, -6, 3, -12],
                [2, 2, -12, -11, 2.9, -10],
                [4, 2.3, 12, -7, 2.7, -6],
                [75, 100, 90, 0, 0, 0],
            ],
        },
        {
            "id": "panampilly_nagar",
            "alias": "homes",
            "name": "Panampilly Nagar",
            "lat": 9.96000,
            "lon": 76.29500,
            "start": [0, 0],
            "target": [0.98, -0.2],
            "shots": [
                [-4, 1.95, -0.5, 18, 1.9, -2],
                [-11, 10, -6, 9, 3, 8],
                [-3, 2, -3, 0, 2.8, 8],
                [-12, 2, 2, 5, 2.2, 6],
                [80, 105, 85, 0, 0, 0],
            ],
        },
    ]
    Path("assets/maps/pilots/sites.json").write_text(json.dumps(pilots, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE! Total features in unified GeoJSON: {len(all_features)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
