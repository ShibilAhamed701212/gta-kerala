#!/usr/bin/env python3
"""
Build verified OSM geospatial .bin bundles for all 14 Kerala districts & 78 taluks.

Reads town-center spawns from assets/maps/kerala-profiles.json, batches Overpass API
queries by district (14 requests, with automatic sub-batching & mirror fallback), and
outputs gzip-compressed JSON bundles matching the exact Kochi DB schema:
  - assets/maps/taluks/<district_slug>__<taluk_slug>.bin
  - assets/maps/taluks/taluks-meta.json

Resumable: skips any taluk whose .bin already exists unless --force is passed.
Uses only Python 3 standard library + curl.
"""

from __future__ import annotations

import gzip
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILES_PATH = ROOT / "assets/maps/kerala-profiles.json"
OUT_DIR = ROOT / "assets/maps/taluks"
META_PATH = OUT_DIR / "taluks-meta.json"
HALF_DEG = 0.0028  # ~620 m x 620 m core town center per taluk

USER_AGENT = "GTA-Kerala-Geospatial-Pipeline/1.0 (+https://github.com/ShibilAhamed701212/gta-kerala)"
OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (s or "").lower()).strip("_")


def parse_number(val):
    if val is None:
        return None
    m = re.search(r"[-+]?\d*\.?\d+", str(val))
    return float(m.group(0)) if m else None


def ring_signed_area_m2(ring, lat0):
    if len(ring) < 3:
        return 0.0
    mx = 111319.49 * math.cos(math.radians(lat0))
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


def bbox_of_rings(rings):
    s = w = float("inf")
    n = e = float("-inf")
    for r in rings:
        for lon, lat in r:
            if lat < s: s = lat
            if lat > n: n = lat
            if lon < w: w = lon
            if lon > e: e = lon
    return [s, w, n, e]


def bbox_overlaps(a, b):
    # a, b are [s, w, n, e]
    return not (a[3] < b[1] or a[1] > b[3] or a[2] < b[0] or a[0] > b[2])


def stitch_ways(way_coords_list):
    segments = [list(seg) for seg in way_coords_list if len(seg) >= 2]
    rings = []
    while segments:
        curr = segments.pop(0)
        changed = True
        while changed and curr[0] != curr[-1]:
            changed = False
            for idx, seg in enumerate(segments):
                if seg[0] == curr[-1]:
                    curr.extend(seg[1:]); segments.pop(idx); changed = True; break
                if seg[-1] == curr[-1]:
                    curr.extend(reversed(seg[:-1])); segments.pop(idx); changed = True; break
                if seg[-1] == curr[0]:
                    curr = seg[:-1] + curr; segments.pop(idx); changed = True; break
                if seg[0] == curr[0]:
                    curr = list(reversed(seg[1:])) + curr; segments.pop(idx); changed = True; break
        c = clean_ring(curr)
        if len(c) >= 4:
            rings.append(c)
    return rings


def extract_building_fields(tags, area_m2):
    levels = parse_number(tags.get("building:levels"))
    height = parse_number(tags.get("height"))
    b_type = tags.get("building", "yes")
    roof_shape = tags.get("roof:shape")
    roof_mat = tags.get("roof:material")
    wall_mat = tags.get("building:material")
    has_height = height is not None and 2.0 <= height <= 180.0
    has_levels = levels is not None and 1.0 <= levels <= 60.0
    confidence = (
        "high" if (b_type != "yes" and (has_height or has_levels))
        else "medium" if (has_height or has_levels or b_type != "yes" or roof_shape)
        else "low"
    )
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


def build_query(taluks_batch):
    clauses = []
    for t in taluks_batch:
        s, w, n, e = t["bbox"]
        bb = f"{s:.5f},{w:.5f},{n:.5f},{e:.5f}"
        clauses.extend([
            f'way["building"]({bb});',
            f'relation["building"]({bb});',
            f'way["waterway"]({bb});',
            f'way["natural"="coastline"]({bb});',
            f'way["natural"="water"]({bb});',
            f'way["landuse"]({bb});',
            f'way["leisure"]({bb});',
            f'way["barrier"]({bb});',
            f'node["barrier"="gate"]({bb});',
            f'node["amenity"]({bb});',
            f'node["shop"]({bb});',
            f'node["historic"]({bb});',
            f'node["tourism"]({bb});',
            f'node["highway"~"^(bus_stop|traffic_signals|crossing|stop)$"]({bb});',
        ])
    return "[out:json][timeout:60];\n(\n" + "\n".join(clauses) + "\n);\nout geom;"


def fetch_overpass(query: str, label: str, max_retries: int = 2):
    last_err = None
    for attempt in range(max_retries):
        for ep in OVERPASS_ENDPOINTS:
            try:
                proc = subprocess.run(
                    [
                        "curl", "-sS", "--max-time", "75",
                        "-A", USER_AGENT,
                        "--data-urlencode", f"data={query}",
                        ep,
                    ],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode != 0:
                    last_err = f"curl rc={proc.returncode}: {proc.stderr.strip()}"
                    continue
                txt = proc.stdout.strip()
                if not txt.startswith("{"):
                    last_err = f"non-JSON from {ep}: {txt[:160]}"
                    continue
                data = json.loads(txt)
                if "remark" in data and "timeout" in str(data["remark"]).lower() and not data.get("elements"):
                    last_err = f"overpass timeout remark from {ep}: {data['remark']}"
                    continue
                return data
            except Exception as exc:
                last_err = str(exc)
        time.sleep(2.5 * (attempt + 1))
    raise RuntimeError(f"Failed Overpass fetch for {label}: {last_err}")


def partition_and_write(raw: dict, taluks_batch: list[dict]) -> list[dict]:
    source_date = raw.get("osm3s", {}).get("timestamp_osm_base", "2026-12-25")
    elements = raw.get("elements", [])
    written = []

    for t in taluks_batch:
        tb = t["bbox"]
        lat0 = t["center"][0]
        buildings, water, waterways, barriers, landuse, pois = [], [], [], [], [], []
        seen_ids = set()

        for el in elements:
            tags = el.get("tags") or {}
            etype = el["type"]
            eid = f"osm:{etype}/{el['id']}"
            if eid in seen_ids:
                continue

            if etype == "node" and "lat" in el and "lon" in el:
                lat, lon = el["lat"], el["lon"]
                if not (tb[0] <= lat <= tb[2] and tb[1] <= lon <= tb[3]):
                    continue
                pt = [round(lon, 7), round(lat, 7)]
                if tags.get("barrier") == "gate":
                    barriers.append({"id": eid, "kind": "gate", "pt": pt, "tags": tags})
                    seen_ids.add(eid)
                    continue
                kind = tags.get("amenity") or tags.get("shop") or tags.get("historic") or tags.get("tourism") or tags.get("highway")
                name = tags.get("name:en") or tags.get("name")
                if not kind and not name:
                    continue
                pois.append({
                    "id": eid, "pt": pt,
                    "name": name or kind.replace("_", " ").title(),
                    "nameMl": tags.get("name:ml"),
                    "kind": kind or "poi",
                    "amenity": tags.get("amenity"), "shop": tags.get("shop"),
                    "historic": tags.get("historic"), "tourism": tags.get("tourism"),
                    "highway": tags.get("highway"),
                    "source": "OpenStreetMap", "sourceDate": source_date, "verified": True,
                })
                seen_ids.add(eid)
                continue

            if "building" in tags:
                outer_rings, inner_rings = [], []
                if etype == "way" and "geometry" in el:
                    r = clean_ring(el["geometry"])
                    if len(r) >= 4:
                        outer_rings = [r]
                elif etype == "relation" and "members" in el:
                    osg, isg = [], []
                    for m in el["members"]:
                        if m.get("type") != "way" or "geometry" not in m:
                            continue
                        pts = [[round(p["lon"], 7), round(p["lat"], 7)] for p in m["geometry"]]
                        (isg if m.get("role") == "inner" else osg).append(pts)
                    outer_rings = stitch_ways(osg)
                    inner_rings = stitch_ways(isg)
                if not outer_rings:
                    continue
                for outer in outer_rings:
                    bb = bbox_of_rings([outer])
                    if not bbox_overlaps(bb, tb):
                        continue
                    area = abs(ring_signed_area_m2(outer, lat0))
                    if area < 6.0:
                        continue
                    if ring_signed_area_m2(outer, lat0) < 0:
                        outer = list(reversed(outer))
                    holes = []
                    for ir in inner_rings:
                        ib = bbox_of_rings([ir])
                        if ib[0] >= bb[0] and ib[2] <= bb[2] and ib[1] >= bb[1] and ib[3] <= bb[3]:
                            if ring_signed_area_m2(ir, lat0) > 0:
                                ir = list(reversed(ir))
                            holes.append(ir)
                    rings = [outer] + holes
                    fields = extract_building_fields(tags, area)
                    buildings.append({
                        "id": eid, "rings": rings,
                        "bbox": [round(x, 6) for x in bb],
                        **fields,
                        "verified": True, "source": "OpenStreetMap",
                        "sourceDate": source_date, "originalAttributes": tags,
                    })
                seen_ids.add(eid)
                continue

            if etype == "way" and "geometry" in el:
                coords = [[round(p["lon"], 7), round(p["lat"], 7)] for p in el["geometry"]]
                if len(coords) < 2:
                    continue
                bb = bbox_of_rings([coords])
                if not bbox_overlaps(bb, tb):
                    continue
                if "waterway" in tags or tags.get("natural") == "coastline":
                    waterways.append({
                        "id": eid, "kind": tags.get("waterway") or "coastline",
                        "name": tags.get("name:en") or tags.get("name"),
                        "width": parse_number(tags.get("width")),
                        "line": coords, "verified": True, "sourceDate": source_date,
                    })
                elif tags.get("natural") == "water":
                    r = clean_ring(coords)
                    if len(r) >= 4:
                        water.append({
                            "id": eid, "kind": tags.get("water") or "water",
                            "name": tags.get("name:en") or tags.get("name"),
                            "rings": [r], "bbox": [round(x, 6) for x in bbox_of_rings([r])],
                            "verified": True, "sourceDate": source_date,
                        })
                elif "landuse" in tags or "leisure" in tags:
                    r = clean_ring(coords)
                    if len(r) >= 4:
                        landuse.append({
                            "id": eid, "kind": tags.get("landuse") or tags.get("leisure"),
                            "name": tags.get("name:en") or tags.get("name"),
                            "rings": [r], "bbox": [round(x, 6) for x in bbox_of_rings([r])],
                            "verified": True, "sourceDate": source_date,
                        })
                elif "barrier" in tags:
                    barriers.append({
                        "id": eid, "kind": tags.get("barrier"),
                        "material": tags.get("material"),
                        "height": parse_number(tags.get("height")),
                        "line": coords, "verified": True, "sourceDate": source_date,
                    })
                seen_ids.add(eid)

        stats = {
            "buildings": len(buildings),
            "water": len(water),
            "waterways": len(waterways),
            "barriers": len(barriers),
            "landuse": len(landuse),
            "pois": len(pois),
        }
        bundle = {
            "id": t["id"],
            "district": t["district"],
            "taluk": t["taluk"],
            "name": t["name"],
            "character": t["character"],
            "bbox": t["bbox"],
            "center": t["center"],
            "source": "OpenStreetMap via Overpass API",
            "sourceDate": source_date,
            "stats": stats,
            "buildings": buildings,
            "water": water,
            "waterways": waterways,
            "barriers": barriers,
            "landuse": landuse,
            "pois": pois,
        }
        out_file = OUT_DIR / f"{t['id']}.bin"
        raw_bytes = json.dumps(bundle, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        out_file.write_bytes(gzip.compress(raw_bytes, compresslevel=6))
        meta_entry = {
            "id": t["id"],
            "district": t["district"],
            "taluk": t["taluk"],
            "name": t["name"],
            "character": t["character"],
            "bbox": t["bbox"],
            "center": t["center"],
            "stats": stats,
            "sizeBytes": out_file.stat().st_size,
            "sourceDate": source_date,
        }
        written.append(meta_entry)
    return written


def fetch_district_resilient(d_name: str, batch: list[dict]) -> list[dict]:
    try:
        raw = fetch_overpass(build_query(batch), f"district:{d_name} ({len(batch)})")
        return partition_and_write(raw, batch)
    except Exception as exc:
        print(f"  [retry-split] {d_name} failed as batch ({exc}); splitting into pairs...", flush=True)
        entries = []
        for i in range(0, len(batch), 2):
            sub = batch[i : i + 2]
            label = ",".join(x["taluk"] for x in sub)
            try:
                raw = fetch_overpass(build_query(sub), label)
                entries.extend(partition_and_write(raw, sub))
            except Exception as sub_exc:
                for single in sub:
                    print(f"    [retry-single] {single['id']} ({sub_exc})", flush=True)
                    raw = fetch_overpass(build_query([single]), single["id"], max_retries=3)
                    entries.extend(partition_and_write(raw, [single]))
                    time.sleep(1.5)
            time.sleep(1.5)
        return entries


def main() -> None:
    force = "--force" in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    profiles = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))

    existing_meta = {}
    if META_PATH.exists() and not force:
        try:
            old = json.loads(META_PATH.read_text(encoding="utf-8"))
            for z in old.get("taluks", []):
                existing_meta[z["id"]] = z
        except Exception:
            pass

    by_district: dict[str, list[dict]] = {}
    for tp in profiles["taluks"].values():
        d, t = tp["district"], tp["taluk"]
        tid = f"{slugify(d)}__{slugify(t)}"
        lat, lon = tp["spawnLat"], tp["spawnLon"]
        entry = {
            "id": tid,
            "district": d,
            "taluk": t,
            "name": tp["spawnName"],
            "character": tp["archetype"],
            "center": [round(lat, 5), round(lon, 5)],
            "bbox": [round(lat - HALF_DEG, 5), round(lon - HALF_DEG, 5), round(lat + HALF_DEG, 5), round(lon + HALF_DEG, 5)],
        }
        by_district.setdefault(d, []).append(entry)

    meta_by_id: dict[str, dict] = {}
    failed_districts = []

    for d_name in sorted(by_district):
        items = sorted(by_district[d_name], key=lambda x: x["taluk"])
        todo = [x for x in items if force or not (OUT_DIR / f"{x['id']}.bin").exists() or x["id"] not in existing_meta]
        if not todo:
            for x in items:
                meta_by_id[x["id"]] = existing_meta[x["id"]]
            print(f"[skip] {d_name}: all {len(items)} taluks cached", flush=True)
            continue

        # Keep already-cached taluks in this district
        for x in items:
            if x not in todo and x["id"] in existing_meta:
                meta_by_id[x["id"]] = existing_meta[x["id"]]

        print(f"[fetch] {d_name}: {len(todo)} taluks...", flush=True)
        try:
            written = fetch_district_resilient(d_name, todo)
            for m in written:
                meta_by_id[m["id"]] = m
            total_b = sum(m["stats"]["buildings"] for m in written)
            total_p = sum(m["stats"]["pois"] for m in written)
            print(f"  -> OK {d_name}: {len(written)} bundles, {total_b} blds, {total_p} POIs", flush=True)
        except Exception as exc:
            failed_districts.append((d_name, str(exc)))
            print(f"  -> FAIL {d_name}: {exc}", flush=True)

        # Save incremental checkpoint after each district
        save_meta(meta_by_id)
        time.sleep(2.0)

    save_meta(meta_by_id)
    total_blds = sum(m["stats"]["buildings"] for m in meta_by_id.values())
    total_pois = sum(m["stats"]["pois"] for m in meta_by_id.values())
    total_ww = sum(m["stats"]["waterways"] for m in meta_by_id.values())
    print(f"\nDONE: {len(meta_by_id)}/78 taluk bundles | {total_blds} verified buildings | {total_ww} waterways | {total_pois} POIs")
    if failed_districts:
        print("FAILED:", failed_districts)
        sys.exit(1)


def save_meta(meta_by_id: dict[str, dict]) -> None:
    taluks_list = [meta_by_id[k] for k in sorted(meta_by_id)]
    totals = {
        "bundles": len(taluks_list),
        "buildings": sum(m["stats"]["buildings"] for m in taluks_list),
        "water": sum(m["stats"]["water"] for m in taluks_list),
        "waterways": sum(m["stats"]["waterways"] for m in taluks_list),
        "barriers": sum(m["stats"]["barriers"] for m in taluks_list),
        "landuse": sum(m["stats"]["landuse"] for m in taluks_list),
        "pois": sum(m["stats"]["pois"] for m in taluks_list),
        "sizeBytes": sum(m.get("sizeBytes", 0) for m in taluks_list),
    }
    META_PATH.write_text(
        json.dumps(
            {
                "version": 1,
                "source": "OpenStreetMap via Overpass API",
                "halfDegBbox": HALF_DEG,
                "totals": totals,
                "taluks": taluks_list,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
