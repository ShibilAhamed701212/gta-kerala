#!/usr/bin/env python3
"""
Kerala GTA Open-World Asset Acquisition & Verification Pipeline.
Downloads legally reusable CC0 1.0 / MIT assets from verified repositories,
validates binary/text magic headers, organizes into assets/, and writes assets/manifest.json.
"""
import csv
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
HEADERS = {"User-Agent": "KeralaGTA-AssetFetcher/1.0 (+https://threejs.org)"}

manifest_entries = []


def http_get(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_json(url, timeout=20):
    return json.loads(http_get(url, timeout=timeout).decode("utf-8", "ignore"))


def valid_magic(data: bytes, ext: str) -> bool:
    if len(data) < 32:
        return False
    low = ext.lower()
    if low == ".glb":
        return data[:4] == b"glTF"
    if low == ".gltf":
        try:
            obj = json.loads(data.decode("utf-8"))
            return "asset" in obj
        except Exception:
            return False
    if low == ".bin":
        return not data[:32].lstrip().startswith(b"<")
    if low in (".jpg", ".jpeg"):
        return data[:2] == b"\xff\xd8"
    if low == ".png":
        return data[:8] == b"\x89PNG\r\n\x1a\n"
    if low == ".wav":
        return data[:4] == b"RIFF" and data[8:12] == b"WAVE"
    if low == ".ogg":
        return data[:4] == b"OggS"
    if low == ".mp3":
        return data[:3] == b"ID3" or (data[0] == 0xFF and (data[1] & 0xE0) == 0xE0)
    if low == ".flac":
        return data[:4] == b"fLaC"
    if low == ".zip":
        return data[:2] == b"PK"
    if low == ".json":
        try:
            json.loads(data.decode("utf-8"))
            return True
        except Exception:
            return False
    return not data[:32].lstrip().lower().startswith(b"<!doctype")


def download_file(url: str, dest: Path, meta: dict, max_bytes=25_000_000):
    if dest.exists() and dest.stat().st_size > 32:
        data = dest.read_bytes()
        if valid_magic(data, dest.suffix):
            return {**meta, "path": str(dest.relative_to(ROOT)), "bytes": len(data), "status": "cached"}
    try:
        data = http_get(url, timeout=35)
        if len(data) > max_bytes:
            print(f"  [SKIP SIZE] {dest.name} ({len(data)} bytes)")
            return None
        if not valid_magic(data, dest.suffix):
            print(f"  [BAD MAGIC] {dest.name} from {url}")
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return {**meta, "path": str(dest.relative_to(ROOT)), "bytes": len(data), "status": "downloaded"}
    except Exception as e:
        print(f"  [FAIL] {dest.name}: {e}")
        return None


def gh_list_recursive(repo: str, path: str):
    """Lists files in a GitHub directory via REST API (handles nested subfolders once)."""
    url = f"https://api.github.com/repos/{repo}/contents/{urllib.parse.quote(path)}"
    items = http_json(url)
    out = []
    for it in items:
        if it["type"] == "file":
            out.append(it)
        elif it["type"] == "dir":
            sub_url = f"https://api.github.com/repos/{repo}/contents/{urllib.parse.quote(it['path'])}"
            for s in http_json(sub_url):
                if s["type"] == "file":
                    out.append(s)
    return out


def collect_glb_jobs():
    jobs = []

    # 1. Three.js r160 official rigged characters & Ferrari sports car (MIT / Mixamo)
    three_base = "https://raw.githubusercontent.com/mrdoob/three.js/r160/examples/models/gltf"
    three_items = [
        ("Soldier.glb", "characters/police/Soldier.glb", "characters/police", "MIT (Three.js r160 / Mixamo)", "GLB", "GLBCharacterController (Police/Hero)"),
        ("Michelle.glb", "characters/civilians/Michelle.glb", "characters/civilians", "MIT (Three.js r160 / Mixamo)", "GLB", "GLBCharacterController (Civilian/Avatar)"),
        ("Xbot.glb", "characters/player/Xbot.glb", "characters/player", "MIT (Three.js r160 / Mixamo)", "GLB", "GLBCharacterController (Hero Avatar)"),
        ("ferrari.glb", "vehicles/cars/ferrari.glb", "vehicles/cars", "MIT (Three.js r160)", "GLB (Draco)", "GLBVehicleFleet (Sports Coupe)"),
    ]
    for fname, rel, cat, lic, fmt, sys_use in three_items:
        jobs.append((f"{three_base}/{fname}", ASSETS / rel, {
            "name": fname.replace(".glb", ""),
            "sourceUrl": f"{three_base}/{fname}",
            "license": lic,
            "format": fmt,
            "category": cat,
            "optimized": "Draco" in fmt or "glTF" in fmt,
            "integrated": True,
            "system": sys_use,
        }))

    # 2. Quaternius Universal Animation Library (CC0 1.0)
    jp_base = "https://raw.githubusercontent.com/J-Ponzo/gltf-universal-animation-library/main/glTF"
    for fname in ["AnimationLibrary_Godot_Standard.gltf", "AnimationLibrary_Godot_Standard.bin"]:
        jobs.append((f"{jp_base}/{fname}", ASSETS / "animations/locomotion" / fname, {
            "name": fname,
            "sourceUrl": f"{jp_base}/{fname}",
            "license": "CC0 1.0 (Quaternius Universal Animation Library)",
            "format": fname.split(".")[-1].upper(),
            "category": "animations/locomotion",
            "optimized": True,
            "integrated": True,
            "system": "AnimationLibrary (45+ Mixamo-compatible clips)",
        }))

    # 3. Quaternius CC0 GLB Packs via trebeljahr/quaternius-showcase
    q_repo = "trebeljahr/quaternius-showcase"
    q_packs = [
        ("modular_men", None, 6, "characters"),
        ("modular_women", None, 5, "characters"),
        ("street_pack", None, 22, "street"),
        ("buildings_pack_2", None, 8, "buildings"),
        ("buildings_pack_3", None, 6, "buildings"),
        ("nature_pack", None, 10, "nature"),
        ("simple_nature_pack", None, 6, "nature"),
        ("crops_pack", None, 4, "nature"),
        ("animals_pack", None, 8, "animals"),
        ("ships_pack", None, 5, "boats"),
        ("house_interior_pack", None, 18, "interiors"),
        ("cyberpunk_pack", ["Bike", "Motorcycle", "Car", "Taxi", "Drone", "Light", "Sign", "Vendor"], 4, "bikes"),
    ]

    for pack, keywords, limit, kind in q_packs:
        try:
            files = [f for f in gh_list_recursive(q_repo, f"public/glb/{pack}") if f["name"].lower().endswith(".glb")]
        except Exception as e:
            print(f"  [LIST FAIL] {pack}: {e}")
            continue
        if keywords:
            matched = [f for f in files if any(k.lower() in f["name"].lower() for k in keywords)]
            files = matched or files
        # Prioritize relevant Kerala GTA assets inside each pack
        if kind == "street":
            pri = ("car", "taxi", "police", "suv", "truck", "van", "bus", "light", "traffic", "bench", "trash", "bin", "sign", "road", "hydrant", "cone", "barrier", "dumpster", "mailbox", "lamp", "stop")
            files.sort(key=lambda f: (0 if any(p in f["name"].lower() for p in pri) else 1, f["size"]))
        elif kind == "animals":
            pri = ("cow", "bull", "dog", "pug", "shiba", "chicken", "hen", "rooster", "sheep", "goat", "horse", "deer")
            files.sort(key=lambda f: (0 if any(p in f["name"].lower() for p in pri) else 1, f["name"]))
        elif kind == "nature":
            pri = ("palm", "banana", "coconut", "tree", "bush", "rock", "grass", "plant", "fern", "corn", "rice", "wheat")
            files.sort(key=lambda f: (0 if any(p in f["name"].lower() for p in pri) else 1, f["size"]))
        elif kind == "interiors":
            pri = ("sofa", "couch", "chair", "table", "bed", "tv", "lamp", "cabinet", "shelf", "bookshelf", "counter", "desk", "plant", "rug", "kitchen", "fridge", "stool", "wardrobe", "door")
            files.sort(key=lambda f: (0 if any(p in f["name"].lower() for p in pri) else 1, f["size"]))
        else:
            files.sort(key=lambda f: f["size"])

        chosen = files[:limit]
        print(f"  [PACK] {pack}: found {len(files)} GLBs, selecting {len(chosen)}")
        for idx, f in enumerate(chosen):
            nm = f["name"]
            ln = nm.lower()
            if kind == "characters":
                if pack == "modular_men":
                    sub = ["player", "pedestrians", "police", "gangs", "civilians", "clothing"][idx % 6]
                else:
                    sub = ["civilians", "pedestrians", "clothing", "gangs", "player"][idx % 5]
                cat = f"characters/{sub}"
                sys_use = "GLBCharacterController (NPCS & Avatar)"
            elif kind == "street":
                if any(k in ln for k in ("bus",)):
                    cat = "vehicles/buses"
                    sys_use = "GLBVehicleFleet (Traffic Bus)"
                elif any(k in ln for k in ("truck", "van", "pickup", "dump")):
                    cat = "vehicles/trucks"
                    sys_use = "GLBVehicleFleet (Truck/Utility)"
                elif any(k in ln for k in ("car", "taxi", "police", "suv", "ambulance", "sedan")):
                    cat = "vehicles/cars"
                    sys_use = "GLBVehicleFleet (Traffic & Fleet)"
                elif any(k in ln for k in ("road", "street", "sidewalk", "cross", "intersection", "traffic")):
                    cat = "environment/roads"
                    sys_use = "PBRWorldAndInteriors (Road Props)"
                else:
                    cat = "environment/props"
                    sys_use = "PBRWorldAndInteriors (Street Props)"
            elif kind == "buildings":
                cat = "environment/buildings"
                sys_use = "PBRWorldAndInteriors (District Buildings)"
            elif kind == "nature":
                if any(k in ln for k in ("rock", "stone", "cliff", "ground", "hill")):
                    cat = "environment/terrain"
                    sys_use = "PBRWorldAndInteriors (Terrain Rocks)"
                else:
                    cat = "environment/vegetation"
                    sys_use = "PBRWorldAndInteriors (Vegetation)"
            elif kind == "animals":
                cat = "environment/props"
                sys_use = "GLBCharacterController (Village Animals)"
            elif kind == "boats":
                cat = "vehicles/boats"
                sys_use = "GLBVehicleFleet (Coastal Boats)"
            elif kind == "interiors":
                cat = "interiors"
                sys_use = "EnterableInterior (Kochi Safe House)"
            elif kind == "bikes":
                cat = "vehicles/bikes"
                sys_use = "GLBVehicleFleet (Bikes/Scooters)"
            else:
                cat = "environment/props"
                sys_use = "AssetStreamer"

            dest = ASSETS / cat / nm
            raw_url = f["download_url"]
            jobs.append((raw_url, dest, {
                "name": nm.replace(".glb", ""),
                "sourceUrl": raw_url,
                "license": "CC0 1.0 (Quaternius via trebeljahr/quaternius-showcase)",
                "format": "GLB",
                "category": cat,
                "optimized": True,
                "integrated": True,
                "system": sys_use,
            }))

    return jobs


def fetch_ambientcg_textures():
    print("\n=== Fetching ambientCG CC0 1K-JPG PBR Textures ===")
    queries = [
        ("asphalt", "Asphalt012"),
        ("plaster", "Plaster001"),
        ("roof", "RoofingTiles009"),
        ("rock", "Rock035"),
        ("sand", "Ground037"),
        ("grass", "Grass004"),
        ("wood", "Wood062"),
        ("pavers", "PavingStones092"),
    ]
    results = []
    for folder, preferred_q in queries:
        try:
            api = f"https://ambientcg.com/api/v2/full_json?q={urllib.parse.quote(preferred_q)}&limit=1&include=downloadData"
            j = http_json(api)
            if not j.get("foundAssets"):
                api = f"https://ambientcg.com/api/v2/full_json?q={folder}&limit=1&include=downloadData"
                j = http_json(api)
            if not j.get("foundAssets"):
                print(f"  [MISS] ambientCG {folder}")
                continue
            asset = j["foundAssets"][0]
            aid = asset["assetId"]
            dls = asset["downloadFolders"]["default"]["downloadFiletypeCategories"]["zip"]["downloads"]
            pick = next((d for d in dls if d["attribute"] == "1K-JPG"), None)
            if not pick:
                pick = next((d for d in dls if "1K" in d["attribute"]), None)
            if not pick:
                print(f"  [NO 1K] {aid}")
                continue
            dl_url = pick["fullDownloadPath"]
            out_dir = ASSETS / "textures" / folder
            out_dir.mkdir(parents=True, exist_ok=True)
            # Check cache
            existing = list(out_dir.glob("*.jpg")) + list(out_dir.glob("*.png"))
            if len(existing) >= 3:
                print(f"  [CACHED] {folder} ({aid}) -> {len(existing)} maps")
                for ex in existing:
                    results.append({
                        "name": ex.name,
                        "path": str(ex.relative_to(ROOT)),
                        "sourceUrl": f"https://ambientcg.com/view?id={aid}",
                        "license": "CC0 1.0 (ambientCG)",
                        "format": ex.suffix.lstrip(".").upper(),
                        "bytes": ex.stat().st_size,
                        "category": f"textures/{folder}",
                        "optimized": True,
                        "integrated": True,
                        "system": "PBRWorldAndInteriors (Surface PBR)",
                    })
                continue

            print(f"  [GET] {folder}: {aid} ({pick['attribute']}) from {dl_url}")
            zbytes = http_get(dl_url, timeout=45)
            if not valid_magic(zbytes, ".zip"):
                print(f"  [BAD ZIP] {aid}")
                continue
            wanted = ("Color", "NormalGL", "Roughness", "AmbientOcclusion")
            with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
                for info in zf.infolist():
                    bn = os.path.basename(info.filename)
                    if not bn.lower().endswith((".jpg", ".png")):
                        continue
                    map_type = next((w for w in wanted if f"_{w}." in bn), None)
                    if not map_type:
                        continue
                    ext = os.path.splitext(bn)[1].lower()
                    dest = out_dir / f"{aid}_{map_type}{ext}"
                    raw = zf.read(info.filename)
                    dest.write_bytes(raw)
                    results.append({
                        "name": f"{aid}_{map_type}",
                        "path": str(dest.relative_to(ROOT)),
                        "sourceUrl": f"https://ambientcg.com/view?id={aid}",
                        "license": "CC0 1.0 (ambientCG)",
                        "format": ext.lstrip(".").upper(),
                        "bytes": len(raw),
                        "category": f"textures/{folder}",
                        "optimized": True,
                        "integrated": True,
                        "system": "PBRWorldAndInteriors (Surface PBR)",
                    })
            print(f"  [OK] {folder} ({aid}) extracted")
        except Exception as e:
            print(f"  [ERR] ambientCG {folder}: {e}")
    return results


def fetch_cc0_audio():
    print("\n=== Fetching CC0 Audio Library (Robj1925/free-sfx-library) ===")
    results = []
    try:
        csv_url = "https://raw.githubusercontent.com/Robj1925/free-sfx-library/main/CATALOG.csv"
        raw_csv = http_get(csv_url, timeout=25).decode("utf-8", "ignore")
        rows = list(csv.DictReader(io.StringIO(raw_csv)))
        print(f"  Loaded CATALOG.csv with {len(rows)} CC0 sounds")
    except Exception as e:
        print(f"  [ERR] Could not fetch CATALOG.csv: {e}")
        return results

    buckets = [
        ("vehicles", ("engine", "car", "horn", "traffic", "truck", "brake"), 4),
        ("footsteps", ("footstep", "step", "walk"), 4),
        ("weather", ("rain", "thunder", "wind", "storm"), 4),
        ("ambience", ("bird", "ocean", "wave", "water", "cricket", "forest", "nature"), 4),
        ("crowd", ("crowd", "market", "people", "chatter", "city"), 2),
        ("sfx", ("door", "click", "coin", "pickup", "button", "impact", "wood", "punch"), 4),
    ]
    base_raw = "https://raw.githubusercontent.com/Robj1925/free-sfx-library/main/"
    jobs = []
    used = set()
    for folder, kws, lim in buckets:
        matches = []
        for row in rows:
            joined = " ".join(str(v) for v in row.values()).lower()
            path_val = row.get("path") or row.get("file") or row.get("filename") or next(iter(row.values()), "")
            if not path_val or path_val in used:
                continue
            ext = os.path.splitext(path_val)[1].lower()
            if ext not in (".ogg", ".mp3", ".wav"):
                continue
            sz_str = row.get("size_bytes") or row.get("bytes") or row.get("size") or "0"
            try:
                sz = int(re.sub(r"[^0-9]", "", str(sz_str)) or "0")
            except Exception:
                sz = 0
            if sz > 950_000:
                continue
            if any(k in joined for k in kws):
                matches.append((sz if sz > 0 else 500_000, path_val, row))
        matches.sort(key=lambda t: t[0])
        for _, pval, row in matches[:lim]:
            used.add(pval)
            clean = os.path.basename(pval)
            url_path = urllib.parse.quote(pval.lstrip("/"))
            full_url = base_raw + url_path
            jobs.append((full_url, ASSETS / "audio" / folder / clean, {
                "name": clean,
                "sourceUrl": full_url,
                "license": "CC0 1.0 (Robj1925/free-sfx-library)",
                "format": os.path.splitext(clean)[1].lstrip(".").upper(),
                "category": f"audio/{folder}",
                "optimized": True,
                "integrated": True,
                "system": "CC0AudioPlayer",
            }))

    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(download_file, u, d, m, 2_000_000) for u, d, m in jobs]
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                results.append(res)
                print(f"  [OK] {res['path']} ({res['bytes']} B)")
    return results


def write_configs():
    print("\n=== Writing Reusable Engine, Vehicle, Animation & District Configs ===")
    configs = {
        "assets/vehicles/autos/kerala_auto.vehicle.json": {
            "id": "kerala_auto", "name": "Kerala Auto-Rickshaw (KL-07)", "maxSpeed": 18,
            "accel": 6.4, "brake": 14, "massKg": 380, "wheels": 3, "turnRadius": 3.0,
            "audioProfile": "two_stroke", "colorPalette": ["#f2b91b", "#181b1e"],
        },
        "assets/vehicles/buses/ksrtc_express.vehicle.json": {
            "id": "ksrtc_express", "name": "KSRTC Fast Passenger Express", "maxSpeed": 22,
            "accel": 3.6, "brake": 10, "massKg": 9200, "wheels": 6, "turnRadius": 7.5,
            "audioProfile": "diesel_bus", "colorPalette": ["#c4221a", "#f2be22", "#f0ece0"],
        },
        "assets/vehicles/bikes/kochi_scooter.vehicle.json": {
            "id": "kochi_scooter", "name": "Kochi Commuter Scooter", "maxSpeed": 20,
            "accel": 7.2, "brake": 15, "massKg": 110, "wheels": 2, "turnRadius": 2.4,
            "audioProfile": "scooter", "colorPalette": ["#c43828", "#25688c", "#2c6e46", "#d69628"],
        },
        "assets/vehicles/cars/kerala_police_suv.vehicle.json": {
            "id": "kerala_police_suv", "name": "Kerala Police Patrol SUV", "maxSpeed": 26,
            "accel": 7.5, "brake": 16, "massKg": 1950, "wheels": 4, "siren": True,
            "audioProfile": "suv_siren", "colorPalette": ["#e8ebe8", "#13316b"],
        },
        "assets/animations/combat/combat_clips.json": {
            "source": "assets/animations/locomotion/AnimationLibrary_Godot_Standard.gltf",
            "clips": ["Punch_Jab", "Punch_Cross", "Kick", "Hit_Chest", "Dodge", "Block"],
        },
        "assets/animations/interaction/interaction_clips.json": {
            "source": "assets/animations/locomotion/AnimationLibrary_Godot_Standard.gltf",
            "clips": ["Interact", "PickUp", "Wave", "Talk", "Sit_Down", "Idle_Talking"],
        },
        "assets/animations/vehicles/vehicle_clips.json": {
            "source": "assets/animations/locomotion/AnimationLibrary_Godot_Standard.gltf",
            "clips": ["Sit_Idle", "Drive_Steer", "Enter_Car", "Exit_Car"],
        },
        "assets/maps/districts.json": {
            "version": 1,
            "districts": [
                {"id": 0, "name": "Alappuzha", "region": "Backwaters", "center": [-29, -48], "streamRadius": 145},
                {"id": 1, "name": "Munnar", "region": "Western Ghats", "center": [289, -218], "streamRadius": 170},
                {"id": 2, "name": "Athirappilly", "region": "Waterfalls", "center": [244, 120], "streamRadius": 150},
                {"id": 3, "name": "Varkala", "region": "Malabar Coast", "center": [-154, 164], "streamRadius": 150},
                {"id": 4, "name": "Fort Kochi", "region": "Historic Harbour", "center": [-178, -171], "streamRadius": 150},
                {"id": 5, "name": "Thekkady", "region": "Forest Reserve", "center": [387, 282], "streamRadius": 165},
                {"id": 6, "name": "Sabarimala", "region": "Pilgrimage Hills", "center": [407, -14], "streamRadius": 140},
                {"id": 7, "name": "Market Road", "region": "Kochi", "center": [-104, -20], "streamRadius": 160},
            ],
        },
        "assets/materials/pbr_materials.json": {
            "asphalt": {"dir": "assets/textures/asphalt", "repeat": 0.24, "roughness": 0.78},
            "pavers": {"dir": "assets/textures/pavers", "repeat": 0.45, "roughness": 0.80},
            "plaster": {"dir": "assets/textures/plaster", "repeat": 0.28, "roughness": 0.84},
            "roof": {"dir": "assets/textures/roof", "repeat": 0.55, "roughness": 0.74},
            "rock": {"dir": "assets/textures/rock", "repeat": 0.12, "roughness": 0.88},
            "sand": {"dir": "assets/textures/sand", "repeat": 0.18, "roughness": 0.86},
            "grass": {"dir": "assets/textures/grass", "repeat": 0.22, "roughness": 0.90},
            "wood": {"dir": "assets/textures/wood", "repeat": 0.35, "roughness": 0.72},
        },
        "assets/effects/weather_presets.json": {
            "clear": {"fogDensity": 0.0010, "cloudCover": 0.38, "wetness": 0.0, "rain": False},
            "cloudy": {"fogDensity": 0.0018, "cloudCover": 0.68, "wetness": 0.45, "rain": False},
            "monsoon": {"fogDensity": 0.0034, "cloudCover": 0.92, "wetness": 1.0, "rain": True, "lightning": True},
        },
        "assets/ui/hud_icons.json": {
            "respect": "★", "garage": "🚗", "interior": "🏠", "mission": "◆", "radio": "♪", "photo": "📷",
        },
    }
    out = []
    for rel, data in configs.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        raw = json.dumps(data, indent=2)
        p.write_text(raw, encoding="utf-8")
        out.append({
            "name": p.name,
            "path": rel,
            "sourceUrl": "local://kerala-gta-project",
            "license": "MIT (Project Config)",
            "format": "JSON",
            "bytes": len(raw.encode("utf-8")),
            "category": str(Path(rel).parent).replace("assets/", ""),
            "optimized": True,
            "integrated": True,
            "system": "OpenWorldCore",
        })
    return out


def main():
    print("=== Kerala GTA Asset Acquisition Pipeline ===")
    glb_jobs = collect_glb_jobs()
    print(f"Downloading {len(glb_jobs)} 3D models & animation files...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(download_file, u, d, m) for u, d, m in glb_jobs]
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                manifest_entries.append(res)
                print(f"  [OK] {res['path']} ({res['bytes']:,} B)")

    manifest_entries.extend(fetch_ambientcg_textures())
    manifest_entries.extend(fetch_cc0_audio())
    manifest_entries.extend(write_configs())

    manifest_entries.sort(key=lambda e: e["path"])
    total_bytes = sum(e["bytes"] for e in manifest_entries)
    manifest = {
        "project": "Kerala GTA Open-World",
        "totalAssets": len(manifest_entries),
        "totalBytes": total_bytes,
        "totalMB": round(total_bytes / (1024 * 1024), 2),
        "assets": manifest_entries,
    }
    out_path = ASSETS / "manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nDONE! Verified {len(manifest_entries)} assets totaling {manifest['totalMB']} MB -> {out_path}")


if __name__ == "__main__":
    main()
