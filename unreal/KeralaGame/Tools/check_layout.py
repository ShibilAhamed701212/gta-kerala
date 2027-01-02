"""Check a street layout file before anyone opens Unreal.

    python3 check_layout.py ../Content/KeralaData/test-street.json

It reads the file by the same rules as Source/KeralaGame/KGLayout.cpp, then looks for mistakes on the
map: buildings that overlap each other or a road, and players or cars that start inside something.
"""
import json
import math
import sys
from pathlib import Path


def numbers(item, field, count):
    value = item[field]
    if len(value) != count or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in value):
        raise ValueError(f'"{field}" needs {count} numbers')
    return value


def place(at, faces, x, z):
    """A model point on the map as (east, south). z points to the front, x to the right of someone looking at it."""
    f = math.radians(faces)
    front, right = (math.sin(f), -math.cos(f)), (-math.cos(f), -math.sin(f))
    return tuple(a + front[i] * z + right[i] * x for i, a in enumerate(at[:2]))


def corners(item, model):
    (x0, _, z0), (x1, _, z1) = model["min"], model["max"]
    return [place(item["at"], item["faces"], x, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]


def overlap(a, b):
    """Do two convex shapes overlap by more than 5 cm?"""
    for shape in (a, b):
        for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]):
            length = math.hypot(x1 - x0, y1 - y0)
            nx, ny = (y1 - y0) / length, (x0 - x1) / length
            pa = [nx * x + ny * y for x, y in a]
            pb = [nx * x + ny * y for x, y in b]
            if max(pa) - min(pb) < 0.05 or max(pb) - min(pa) < 0.05:
                return False
    return True


def square(at, half):
    x, y = at[:2]
    return [(x - half, y - half), (x + half, y - half), (x + half, y + half), (x - half, y + half)]


def same_thing(a, b):
    """The pieces of a fort are made to run into each other at the corners, and a parked car has its wheels inside it."""
    return ("-fort-" in a or a.startswith("parked-")) and a.rpartition("-")[0] == b.rpartition("-")[0]


def check(path):
    problems = []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data["version"] != 1:
        problems.append('"version" must be 1')
    str(data["name"])
    numbers(data, "origin", 2)
    (w, n), (e, s) = numbers(data, "ground_from", 2), numbers(data, "ground_to", 2)

    models = {}
    for kind in ("building_models", "car_models"):
        for model in data[kind]:
            low, high = numbers(model, "min", 3), numbers(model, "max", 3)
            if any(a >= b for a, b in zip(low, high)):
                problems.append(f'{model["id"]}: "min" must be smaller than "max"')
            if model["asset"] and not model["asset"].startswith("/Game/Kerala/"):
                problems.append(f'{model["id"]}: "asset" must start with /Game/Kerala/')
            models[kind, model["id"]] = model
    for model in data["car_models"]:
        if len(model["wheels"]) < 3 or model["mass_kg"] <= 0 or model["top_speed_kmh"] <= 0:
            problems.append(f'{model["id"]}: needs at least 3 wheels, a mass and a top speed')
        for wheel in model["wheels"]:
            numbers(wheel, "hub", 3)
            if wheel["radius"] <= 0:
                problems.append(f'{model["id"]}: a wheel needs a radius')

    shapes = {}
    for kind in ("building", "car"):
        for item in data[kind + "s"]:
            numbers(item, "at", 3)
            if item["id"] in shapes:
                problems.append(f'two things are called {item["id"]}')
            model = models.get((kind + "_models", item["model"]))
            if model is None:
                problems.append(f'{item["id"]}: no model called {item["model"]}')
                continue
            shapes[item["id"]] = corners(item, model)
    if not data["player_spawns"]:
        problems.append('"player_spawns" needs at least one place')
    for i, spawn in enumerate(data["player_spawns"], 1):
        float(spawn["faces"])
        shapes[f"player place {i}"] = square(numbers(spawn, "at", 3), 0.4)

    for name, shape in shapes.items():
        if any(not (w <= x <= e and n <= y <= s) for x, y in shape):
            problems.append(f"{name} is off the ground")
    # Only things that touch the same 50 m square can overlap.
    squares = {}
    for name, shape in shapes.items():
        xs, ys = [int(x // 50) for x, _ in shape], [int(y // 50) for _, y in shape]
        for x in range(min(xs), max(xs) + 1):
            for y in range(min(ys), max(ys) + 1):
                squares.setdefault((x, y), []).append(name)
    pairs = {(a, b) for names in squares.values() for i, a in enumerate(names) for b in names[i + 1:]}
    problems += [f"{a} and {b} overlap" for a, b in sorted(pairs) if overlap(shapes[a], shapes[b]) and not same_thing(a, b)]

    buildings = [item["id"] for item in data["buildings"] if item["id"] in shapes]
    for road in data["roads"]:
        points = [numbers(p, "at", 3) for p in road["points"]]
        half = road["width"] / 2
        if any(not (w <= x <= e and n <= y <= s) for x, y, _ in points):
            problems.append(f'{road["id"]} runs off the ground')
        if len(points) < 2 or half <= 0:
            problems.append(f'{road["id"]}: needs two points and a width')
        for (x0, y0, _), (x1, y1, _) in zip(points, points[1:]):
            length = math.hypot(x1 - x0, y1 - y0)
            if length == 0:
                problems.append(f'{road["id"]}: two points are in the same place')
                continue
            nx, ny = (y1 - y0) / length * half, (x0 - x1) / length * half
            strip = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
            problems += [f'{b} stands on {road["id"]}' for b in buildings if overlap(strip, shapes[b])]
    return data, problems


if __name__ == "__main__":
    bad = False
    for path in sys.argv[1:] or [Path(__file__).resolve().parent.parent / "Content/KeralaData/test-street.json"]:
        try:
            data, problems = check(path)
        except (KeyError, TypeError, ValueError) as error:
            data, problems = None, [f"{type(error).__name__}: {error}"]
        for problem in problems:
            print(f"{path}: {problem}")
        if problems:
            bad = True
        else:
            print(f'{path}: good. {len(data["buildings"])} buildings, {len(data["cars"])} cars, {len(data["roads"])} roads.')
    sys.exit(bad)
