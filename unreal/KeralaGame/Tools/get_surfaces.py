"""Download the photographed surfaces that make_materials.py uses, from Poly Haven (polyhaven.com, all CC0).

    python3 get_surfaces.py     writes Intermediate/Surfaces/<name>_color.jpg, _bumps.jpg and _rough.jpg

They are not kept in the repository because they are over 100 MB. Every file is checked against Poly Haven's own checksum.
In _rough the red is how open a spot is to the sky, the green how rough it is and the blue how much of a metal. Standard Python only.
"""
import concurrent.futures
import hashlib
import json
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "Intermediate" / "Surfaces"
SURFACES = ["asphalt_02", "asphalt_pit_lane", "red_laterite_soil_stones", "gravelly_sand", "sparse_grass", "grass_path_2",
            "forest_leaves_02", "coast_sand_01", "interlocking_concrete_pavers", "concrete_wall_008", "worn_mossy_plasterwall"]
PARTS = {"color": "Diffuse", "bumps": "nor_dx", "rough": "arm"}
SIZE = "2k"


def get(address):
    request = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return answer.read()


def fetch(name):
    wanted = {part: OUT / f"{name}_{part}.jpg" for part in PARTS}
    if all(path.exists() for path in wanted.values()):
        return f"{name}: already here"
    files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
    for part, path in wanted.items():
        file = files[PARTS[part]][SIZE]["jpg"]
        data = get(file["url"])
        if hashlib.md5(data).hexdigest() != file["md5"]:
            raise RuntimeError(f"{path.name} arrived damaged")
        path.write_bytes(data)
    return f"{name}: downloaded"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for line in pool.map(fetch, SURFACES):
            print(line)
