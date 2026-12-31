"""Unpack the world files for world_test.cpp:  python3 world_dump.py /tmp/world   (needs numpy and Pillow)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
data = Path(__file__).resolve().parents[2] / "Content" / "KeralaData"
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for name, kind in (("ground", np.uint16), ("water", np.uint16), ("kind", np.uint8)):
    picture = np.array(Image.open(data / "world" / f"{name}.png")).astype(kind)
    picture.tofile(out / f"{name}.raw")
world = json.loads((data / "world" / "roads.json").read_text(encoding="utf-8"))
nature = json.loads((data / "world" / "nature.json").read_text(encoding="utf-8"))
trees = [tree["id"] for tree in nature["trees"]]
lines = [f'{picture.shape[1]} {picture.shape[0]} {world["cell"]} {len(world["roads"])}']
for road in world["roads"]:
    lines.append(f'{road["id"]} {road["width"]} {len(road["points"])} {len(road["spans"])}')
    lines += [f'{["bridge", "tunnel"].index(kind)} {a} {b}' for kind, a, b in road["spans"]]
    lines += [" ".join(map(str, p)) for p in road["points"]]
lines.append(str(len(nature["grows"])))
for rule in nature["grows"]:
    lines.append(f'{world["kinds"].index(rule["ground"])} {trees.index(rule["tree"])} {rule["per_hectare"]} '
                 f'{rule["from"]} {rule["to"]} {rule["rows"]} {rule["in_row"]} {rule["within"]}')
(out / "world.txt").write_text("\n".join(lines) + "\n")
