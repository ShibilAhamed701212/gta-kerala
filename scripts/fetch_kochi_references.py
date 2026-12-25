#!/usr/bin/env python3
"""Fetch legitimate real-world visual reference tiles (EOxCloudless Sentinel-2 2025
and OpenStreetMap Standard cartography) centered on the exact coordinates of all 4
Kochi reference zones, plus attempt Wikimedia Commons street photo lookup.

Writes full provenance & license metadata into docs/comparisons/reference/manifest.json.
"""

import json
import math
import subprocess
import time
from pathlib import Path
from PIL import Image

OUT_DIR = Path("docs/comparisons/reference")
USER_AGENT = "GTA-Kerala-Visual-Validation/1.0 (+https://github.com/ShibilAhamed701212/gta-kerala)"


def latlon_to_tile_float(lat, lon, z):
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    phi = math.radians(lat)
    y = (1.0 - math.asinh(math.tan(phi)) / math.pi) * 0.5 * n
    return x, y


def fetch_tile(url, dest: Path):
    if dest.exists() and dest.stat().st_size > 1000:
        return True
    try:
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "20", "-A", USER_AGENT, "-o", str(dest), url],
            check=True,
        )
        return dest.stat().st_size > 500
    except Exception as exc:
        print(f"  [warn] tile failed {url}: {exc}")
        return False


def build_mosaic(lat, lon, z, url_tpl, out_path: Path):
    """Build a 3x3 stitched mosaic centered on (lat, lon) cropped to 768x512."""
    fx, fy = latlon_to_tile_float(lat, lon, z)
    cx, cy = int(fx), int(fy)
    canvas = Image.new("RGB", (768, 768), (30, 50, 48))
    ok = 0
    tmp_dir = OUT_DIR / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            tx, ty = cx + dx, cy + dy
            url = url_tpl.format(z=z, x=tx, y=ty)
            tfile = tmp_dir / f"{out_path.stem}-{z}-{tx}-{ty}.img"
            if fetch_tile(url, tfile):
                try:
                    im = Image.open(tfile).convert("RGB").resize((256, 256))
                    canvas.paste(im, ((dx + 1) * 256, (dy + 1) * 256))
                    ok += 1
                except Exception:
                    pass
    # Center crop around fractional pixel coordinate
    px = int((fx - cx + 1) * 256)
    py = int((fy - cy + 1) * 256)
    half_w, half_h = 320, 200
    left = max(0, min(768 - half_w * 2, px - half_w))
    top = max(0, min(768 - half_h * 2, py - half_h))
    crop = canvas.crop((left, top, left + half_w * 2, top + half_h * 2))
    crop.save(out_path, quality=92)
    return ok


def fetch_wiki_status(lat, lon):
    url = (
        "https://commons.wikimedia.org/w/api.php?action=query&list=geosearch"
        f"&gscoord={lat}|{lon}&gsradius=700&gslimit=3&gsnamespace=6&format=json"
    )
    try:
        r = subprocess.run(
            ["curl", "-fsSL", "--max-time", "12", "-A", USER_AGENT, url],
            capture_output=True, text=True, check=True,
        )
        data = json.loads(r.stdout)
        if "error" in data:
            return {"status": "unavailable", "reason": data["error"].get("code", "api_error")}
        hits = data.get("query", {}).get("geosearch", [])
        return {"status": "ok" if hits else "empty", "hits": [h.get("title") for h in hits]}
    except Exception as exc:
        return {"status": "error", "reason": str(exc)}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads(Path("assets/maps/kochi/zones-meta.json").read_text(encoding="utf-8"))
    manifest = {"generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "zones": []}

    for z in meta["zones"]:
        zid = z["id"]
        lat, lon = z["center"]
        print(f"Fetching references for {z['name']} ({lat}, {lon})...", flush=True)
        osm_file = OUT_DIR / f"{zid}-osm.png"
        sat_file = OUT_DIR / f"{zid}-sentinel.jpg"
        n_osm = build_mosaic(lat, lon, 16, "https://tile.openstreetmap.org/{z}/{x}/{y}.png", osm_file)
        time.sleep(0.5)
        n_sat = build_mosaic(
            lat, lon, 14,
            "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg",
            sat_file,
        )
        wiki = fetch_wiki_status(lat, lon)
        manifest["zones"].append({
            "id": zid,
            "name": z["name"],
            "center": [lat, lon],
            "osmReference": {
                "file": f"reference/{osm_file.name}",
                "zoom": 16,
                "tilesFetched": n_osm,
                "source": "OpenStreetMap Standard Cartography",
                "license": "ODbL 1.0 (© OpenStreetMap contributors)",
            },
            "satelliteReference": {
                "file": f"reference/{sat_file.name}",
                "zoom": 14,
                "tilesFetched": n_sat,
                "source": "EOxCloudless Sentinel-2 2025 Composite",
                "license": "CC BY-NC-SA 4.0 (© EOX IT Services GmbH / Copernicus)",
            },
            "wikimediaGeosearch": wiki,
        })
        print(f"  osm={n_osm}/9 tiles, sentinel={n_sat}/9 tiles, wiki={wiki['status']}", flush=True)

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    # Clean temporary single-tile cache
    tmp_dir = OUT_DIR / "tmp"
    if tmp_dir.exists():
        for f in tmp_dir.iterdir():
            f.unlink()
        tmp_dir.rmdir()
    print("Reference manifest saved to docs/comparisons/reference/manifest.json")


if __name__ == "__main__":
    main()
