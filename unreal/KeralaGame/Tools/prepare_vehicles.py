"""Turn vehicles from the project's vehicle_library folder into the form the game wants.

The library keeps each vehicle as many loose pieces. This joins everything except the wheels into <name>, and makes
<name>_wheel_left and <name>_wheel_right, so that the wheels can turn. A wheel that the library left joined to the body
stays there and does not turn. Standard Python only, because it also runs inside Unreal's own Python.

    python3 prepare_vehicles.py     writes Intermediate/Models/*.glb and prints what it made
"""
import array
import json

from prepare_models import OUT, PROJECT, join, read_glb, write_glb

LIBRARY = PROJECT.parent.parent / "vehicle_library"
VEHICLES = ["retro_ambassador_mk4", "auto_bajaj_re", "retro_maruti_800", "retro_maruti_omni", "mod_hyundai_santro",
            "mod_mahindra_scorpio", "mod_tata_indica", "mod_tata_nexon", "retro_fiat_1100", "emerg_kerala_police_suv"]


def make_round(doc, blob, mesh):
    """Some library cars were stretched to their real length, and their wheels with them. Returns the wheel's radius."""
    parts = []
    for primitive in doc["meshes"][mesh]["primitives"]:
        accessor = doc["accessors"][primitive["attributes"]["POSITION"]]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        parts.append((start, array.array("f", bytes(blob[start:start + accessor["count"] * 12]))))
    high, long = (max(max(map(abs, points[axis::3])) for _, points in parts) for axis in (1, 2))
    for start, points in parts:
        points[2::3] = array.array("f", [v * high / long for v in points[2::3]])
        blob[start:start + len(points) * 4] = points.tobytes()
    return round(high, 3)


def prepare(names=VEHICLES):
    """Returns (files, car models): files like prepare_models.prepare() does, and the models for the layout file."""
    OUT.mkdir(parents=True, exist_ok=True)
    files, models = [], []
    for vehicle in names:
        about = json.loads((LIBRARY / "metadata" / f"{vehicle}.json").read_text(encoding="utf-8"))
        doc, blob = read_glb(LIBRARY / about["model_path"])
        wheels = {node["name"]: node for node in doc["nodes"] if node.get("name", "").startswith("Wheel_") and "mesh" in node}

        def write(name, nodes):
            only = dict(doc, nodes=nodes, scenes=[{"nodes": list(range(len(nodes)))}], scene=0)
            (joined, data), low, high = join(only, blob, name, False)
            path = OUT / f"{name}.glb"
            write_glb(path, joined, data)
            files.append((name, path, low, high))
            return low, high

        low, high = write(vehicle, [node for node in doc["nodes"] if "mesh" in node and node["name"] not in wheels])
        made, rows = {}, []
        for wheel in about["wheels"]:
            node = wheels.get(wheel["name"])
            asset, radius = "", wheel["radius"]
            if node:
                radius = make_round(doc, blob, node["mesh"])
                side = f'{vehicle}_wheel_{"left" if wheel["pos"][0] < 0 else "right"}'
                if side not in made:
                    made[side] = write(side, [{"name": side, "mesh": node["mesh"]}])
                asset = f"/Game/Kerala/Vehicles/{side}.{side}"
            driven = about["physics"]["driveWheels"]
            rows.append({"asset": asset, "hub": [round(v, 3) for v in (node["translation"] if node else wheel["pos"])],
                         "radius": radius, "steers": wheel["steer"],
                         "driven": driven == "awd" or (wheel["pos"][2] > 0) == (driven == "fwd")})
        models.append({"id": vehicle, "asset": f"/Game/Kerala/Vehicles/{vehicle}.{vehicle}",
                       "min": [round(low[0], 2), 0, round(low[2], 2)], "max": [round(v, 2) for v in high],
                       "mass_kg": about["mass_kg"], "top_speed_kmh": about["physics"]["topSpeedKmh"], "wheels": rows})
    return files, models


if __name__ == "__main__":
    for name, path, low, high in prepare()[0]:
        print(f"{name:40} {path.stat().st_size / 1e6:5.1f} MB  {[round(v, 2) for v in low]} {[round(v, 2) for v in high]}")
