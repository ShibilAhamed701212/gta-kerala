"""Turn the GLB models of the Main Road buildings into the form the Unreal importer wants.

The files keep walls, signs and glass as separate meshes, which Unreal would import as loose pieces.
This joins the walls and signs into one mesh and makes the glass a second one called <name>_glass, because
see-through surfaces need other settings. The models themselves are not changed. Standard Python only, because it
also runs inside Unreal's own Python.

    python3 prepare_models.py            writes Intermediate/Models/*.glb
    python3 prepare_models.py --sizes    also prints each model's size for the layout file
"""
import array
import copy
import json
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "Intermediate" / "Models"


def read_glb(path):
    data = Path(path).read_bytes()
    magic, version, _ = struct.unpack_from("<4sII", data)
    if magic != b"glTF" or version != 2:
        raise ValueError(f"{path} is not a GLB 2 file")
    length, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON":
        raise ValueError(f"{path}: the first part is not JSON")
    doc = json.loads(data[20:20 + length])
    start = 20 + length
    size, kind = struct.unpack_from("<I4s", data, start)
    if kind != b"BIN\0" or len(doc["buffers"]) != 1:
        raise ValueError(f"{path}: expected one block of data inside the file")
    return doc, bytearray(data[start + 8:start + 8 + size])


def write_glb(path, doc, blob):
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob = bytes(blob) + b"\0" * (-len(blob) % 4)
    total = 12 + 8 + len(text) + 8 + len(blob)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, total)
                     + struct.pack("<I4s", len(text), b"JSON") + text
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def walk(doc):
    """Every mesh in the scene as (position, mesh index, is it glass)."""
    def visit(index, at):
        node = doc["nodes"][index]
        if "matrix" in node or node.get("rotation", [0, 0, 0, 1]) != [0, 0, 0, 1] or node.get("scale", [1, 1, 1]) != [1, 1, 1]:
            raise ValueError(f"node {node.get('name')} is turned or scaled, which this script does not handle")
        at = [a + b for a, b in zip(at, node.get("translation", [0, 0, 0]))]
        if "mesh" in node:
            yield at, node["mesh"], node.get("name", "").endswith("_glass")
        for child in node.get("children", []):
            yield from visit(child, at)
    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        yield from visit(root, [0, 0, 0])


def join(doc, blob, name, glass):
    """One mesh from all the glass in the scene, or from everything else. Returns the new file and its size."""
    out = copy.deepcopy(doc)
    data = bytearray(blob)
    primitives, low, high = [], [1e9] * 3, [-1e9] * 3
    for shift, mesh, is_glass in walk(doc):
        if is_glass != glass:
            continue
        for primitive in doc["meshes"][mesh]["primitives"]:
            primitive = copy.deepcopy(primitive)
            old = doc["accessors"][primitive["attributes"]["POSITION"]]
            view = doc["bufferViews"][old["bufferView"]]
            if old["componentType"] != 5126 or view.get("byteStride", 12) != 12 or "sparse" in old:
                raise ValueError(f"{name}: positions are stored in a way this script does not handle")
            start = view.get("byteOffset", 0) + old.get("byteOffset", 0)
            points = array.array("f", bytes(blob[start:start + old["count"] * 12]))
            for axis in range(3):
                points[axis::3] = array.array("f", [v + shift[axis] for v in points[axis::3]])
            accessor = dict(old, bufferView=len(out["bufferViews"]), byteOffset=0,
                            min=[min(points[a::3]) for a in range(3)], max=[max(points[a::3]) for a in range(3)])
            low = [min(a, b) for a, b in zip(low, accessor["min"])]
            high = [max(a, b) for a, b in zip(high, accessor["max"])]
            data += b"\0" * (-len(data) % 4)
            out["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": len(points) * 4})
            data += points.tobytes()
            primitive["attributes"]["POSITION"] = len(out["accessors"])
            out["accessors"].append(accessor)
            primitives.append(primitive)
    if not primitives:
        raise ValueError(f"{name}: no meshes found")
    out["meshes"] = [{"name": name, "primitives": primitives}]
    out["nodes"] = [{"name": name, "mesh": 0}]
    out["scenes"] = [{"nodes": [0]}]
    out["scene"] = 0
    out.pop("animations", None)
    out.pop("skins", None)
    return compact(out, data), low, high


def compact(doc, blob):
    """Drop the points, pictures and materials that are no longer used, so nothing extra is imported."""
    def keep(field, used):
        order = sorted(used)
        doc[field] = [doc[field][i] for i in order]
        return {old: new for new, old in enumerate(order)}

    primitives = doc["meshes"][0]["primitives"]
    materials = keep("materials", {p["material"] for p in primitives if "material" in p})
    accessors = keep("accessors", {i for p in primitives for i in [*p["attributes"].values(), p.get("indices")] if i is not None})
    for p in primitives:
        p["attributes"] = {k: accessors[v] for k, v in p["attributes"].items()}
        if "indices" in p:
            p["indices"] = accessors[p["indices"]]
        if "material" in p:
            p["material"] = materials[p["material"]]

    def slots(value):
        """Every texture reference inside a material, wherever it sits."""
        if isinstance(value, dict):
            for key, inner in value.items():
                if key.endswith("Texture") and isinstance(inner, dict) and "index" in inner:
                    yield inner
                yield from slots(inner)
        elif isinstance(value, list):
            for inner in value:
                yield from slots(inner)

    if doc.get("textures"):
        found = list(slots(doc["materials"]))
        textures = keep("textures", {s["index"] for s in found})
        for slot in found:
            slot["index"] = textures[slot["index"]]
        images = keep("images", {t["source"] for t in doc["textures"]})
        for texture in doc["textures"]:
            texture["source"] = images[texture["source"]]

    owners = doc["accessors"] + [i for i in doc.get("images", []) if "bufferView" in i]
    old_views = doc["bufferViews"]
    views = keep("bufferViews", {o["bufferView"] for o in owners})
    for owner in owners:
        owner["bufferView"] = views[owner["bufferView"]]
    packed = bytearray()
    for old in sorted(views):
        view = dict(old_views[old])
        start = view.get("byteOffset", 0)
        packed += b"\0" * (-len(packed) % 4)
        view["byteOffset"] = len(packed)
        packed += blob[start:start + view["byteLength"]]
        doc["bufferViews"][views[old]] = view
    doc["buffers"] = [{"byteLength": len(packed)}]
    for field in ("textures", "images", "materials", "samplers"):
        if field in doc and not doc[field]:
            del doc[field]
    return doc, packed


def prepare():
    """Write every file in Models/Buildings. Returns [(name, file, low corner, high corner)]."""
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for source in sorted((PROJECT / "Models" / "Buildings").glob("*.glb")):
        doc, blob = read_glb(source)
        for glass in sorted({is_glass for _, _, is_glass in walk(doc)}):
            name = source.stem + ("_glass" if glass else "")
            (joined, data), low, high = join(doc, blob, name, glass)
            path = OUT / f"{name}.glb"
            write_glb(path, joined, data)
            done.append((name, path, low, high))
    return done


if __name__ == "__main__":
    for name, path, low, high in prepare():
        line = f"{name:32} {path.stat().st_size / 1e6:5.1f} MB"
        if "--sizes" in sys.argv:
            line += f'  "min": {[round(v, 2) for v in low]}, "max": {[round(v, 2) for v in high]}'
        print(line)
