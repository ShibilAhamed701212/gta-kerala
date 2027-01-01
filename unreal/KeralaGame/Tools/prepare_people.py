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
    width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[accessor["type"]]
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


def prepare(names=PEOPLE):
    """Returns [(name, file, height in metres, speed of each movement)]."""
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for name in names:
        about = json.loads((LIBRARY / "metadata" / f"{name}.json").read_text(encoding="utf-8"))
        doc, blob = read_glb(LIBRARY / about["model_file"])
        speeds = {move: round(add_move(doc, blob, move, LIBRARY / "animations" / f'{about["gender"].upper()}_{file}.glb'), 2)
                  for move, file in MOVES.items()}
        doc["buffers"] = [{"byteLength": len(blob)}]
        path = OUT / f"{name}.glb"
        write_glb(path, doc, blob)
        done.append((name, path, about["height_m"], speeds))
    return done


if __name__ == "__main__":
    for name, path, height, speeds in prepare():
        print(f"{name:12} {path.stat().st_size / 1e6:5.1f} MB  {height} m  {speeds}")
