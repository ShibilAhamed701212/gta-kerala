"""Turn people from the project's kerala_npc_library folder into the form the game wants.

The library keeps the people and their movements in separate files. Unreal only takes a movement together with the person
who makes it, so this writes one file for each person with the movements inside. Movements that walk away are made to
stay on the spot, because the game itself moves the person. Standard Python only, like prepare_models.py.

    python3 prepare_people.py     writes Intermediate/Models/*.glb and prints what it made
"""
import array
import json

from prepare_models import OUT, PROJECT, read_glb, write_glb

LIBRARY = PROJECT.parent.parent / "kerala_npc_library"
PEOPLE = ["krl_011", "krl_047", "krl_015", "krl_088"]
MOVES = {"Idle": "Standing_Idle_001", "Walk": "Walk_001", "Run": "Run_001", "Sit": "Sitting_Idle_001"}


def floats(doc, blob, index):
    accessor = doc["accessors"][index]
    view = doc["bufferViews"][accessor["bufferView"]]
    width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[accessor["type"]]
    if accessor["componentType"] != 5126 or view.get("byteStride", width * 4) != width * 4:
        raise ValueError("a movement is stored in a way this script does not handle")
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    return array.array("f", bytes(blob[start:start + accessor["count"] * width * 4])), accessor["type"], width


def add_move(doc, blob, name, source):
    """Copy the movement in the file to the person. Returns its speed over the ground in metres a second."""
    other, data = read_glb(source)
    places = {node.get("name"): i for i, node in enumerate(doc["nodes"])}
    move, speed = {"name": name, "channels": [], "samplers": []}, 0.0

    def store(values, kind, width):
        blob.extend(b"\0" * (-len(blob) % 4))
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(values) * 4})
        doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "type": kind, "count": len(values) // width,
                                 "min": [min(values[k::width]) for k in range(width)], "max": [max(values[k::width]) for k in range(width)]})
        blob.extend(values.tobytes())
        return len(doc["accessors"]) - 1

    for channel in other["animations"][0]["channels"]:
        bone, path = other["nodes"][channel["target"]["node"]].get("name"), channel["target"]["path"]
        # Only the hips move. The other bones keep this person's own lengths.
        if bone not in places or path == "scale" or (path == "translation" and bone != "Hips"):
            continue
        sampler = other["animations"][0]["samplers"][channel["sampler"]]
        times, values = floats(other, data, sampler["input"]), floats(other, data, sampler["output"])
        if path == "translation":
            count, points = len(times[0]), values[0]
            speed = (points[-1] - points[2]) / times[0][-1]
            for axis in (0, 2):
                drift = points[3 * (count - 1) + axis] - points[axis]
                for i in range(count):
                    points[3 * i + axis] -= drift * times[0][i] / times[0][-1]
        move["samplers"].append({"input": store(*times), "output": store(*values), "interpolation": sampler.get("interpolation", "LINEAR")})
        move["channels"].append({"sampler": len(move["samplers"]) - 1, "target": {"node": places[bone], "path": path}})
    doc.setdefault("animations", []).append(move)
    return speed


def inverse(m):
    """Of a glTF matrix (16 numbers, column by column) whose last row is 0 0 0 1."""
    a = [[m[4 * c + r] for c in range(3)] for r in range(3)]
    det = sum(a[0][i] * (a[1][(i + 1) % 3] * a[2][(i + 2) % 3] - a[1][(i + 2) % 3] * a[2][(i + 1) % 3]) for i in range(3))
    turn = [[(a[(c + 1) % 3][(r + 1) % 3] * a[(c + 2) % 3][(r + 2) % 3] - a[(c + 1) % 3][(r + 2) % 3] * a[(c + 2) % 3][(r + 1) % 3]) / det
             for c in range(3)] for r in range(3)]
    return turn, [-sum(turn[r][c] * m[12 + c] for c in range(3)) for r in range(3)]


def join_pieces(doc, blob):
    """Make the person one mesh. Unreal makes a separate figure of each, and leaves out things that hang on a bone, such
    as glasses and a watch, so those are first tied to their bone the way the clothes are."""
    skin = doc["skins"][0]
    bind = floats(doc, blob, skin["inverseBindMatrices"])[0]
    parents = {child: i for i, node in enumerate(doc["nodes"]) for child in node.get("children", [])}

    def store(data, view_type, count, component, extra=None):
        blob.extend(b"\0" * (-len(blob) % 4))
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
        doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, "componentType": component, "type": view_type, "count": count, **(extra or {})})
        blob.extend(data)
        return len(doc["accessors"]) - 1

    pieces = []
    for i, node in enumerate(doc["nodes"]):
        if "mesh" not in node:
            continue
        parts = doc["meshes"][node.pop("mesh")]["primitives"]
        if node.pop("skin", None) is None:
            if any(key in node for key in ("translation", "rotation", "scale", "matrix")):
                raise ValueError("a loose piece is moved on its bone, which this script does not handle")
            bone = skin["joints"].index(parents[i])
            turn, shift = inverse(bind[16 * bone:16 * bone + 16])
            for part in parts:
                places = part["attributes"]
                for what in ("POSITION", "NORMAL"):
                    old = floats(doc, blob, places[what])[0]
                    new = array.array("f", (sum(turn[r][c] * old[k + c] for c in range(3)) + (shift[r] if what == "POSITION" else 0)
                                            for k in range(0, len(old), 3) for r in range(3)))
                    places[what] = store(new.tobytes(), "VEC3", len(new) // 3, 5126,
                                         {"min": [min(new[r::3]) for r in range(3)], "max": [max(new[r::3]) for r in range(3)]})
                count = len(old) // 3
                places["JOINTS_0"] = store(bytes([bone, 0, 0, 0]) * count, "VEC4", count, 5121)
                places["WEIGHTS_0"] = store(array.array("f", [1, 0, 0, 0] * count).tobytes(), "VEC4", count, 5126)
        for part in parts:
            part.pop("targets", None)  # faces do not move, and every part of one mesh would need the same ones
        pieces += parts
    doc["meshes"] = [{"name": "Person", "primitives": pieces}]
    doc["nodes"].append({"name": "Person", "mesh": 0, "skin": 0})
    doc["scenes"][doc.get("scene", 0)]["nodes"].append(len(doc["nodes"]) - 1)


def prepare(names=PEOPLE):
    """Returns [(name, file, height in metres, speed of each movement)]."""
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for name in names:
        about = json.loads((LIBRARY / "metadata" / f"{name}.json").read_text(encoding="utf-8"))
        doc, blob = read_glb(LIBRARY / about["model_file"])
        speeds = {move: round(add_move(doc, blob, move, LIBRARY / "animations" / f'{about["gender"].upper()}_{file}.glb'), 2)
                  for move, file in MOVES.items()}
        join_pieces(doc, blob)
        doc["buffers"] = [{"byteLength": len(blob)}]
        path = OUT / f"{name}.glb"
        write_glb(path, doc, blob)
        done.append((name, path, about["height_m"], speeds))
    return done


if __name__ == "__main__":
    for name, path, height, speeds in prepare():
        print(f"{name:12} {path.stat().st_size / 1e6:5.1f} MB  {height} m  {speeds}")
