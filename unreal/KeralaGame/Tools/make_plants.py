"""Grow the plants and make the poles and street lamps, and write them to Models/*.glb with their sizes in Models/index.json.

Every leaf is real geometry instead of a flat picture, because Unreal's Nanite draws many small triangles well, and only real
leaves catch the low sun and throw real shadows. The colours come from the vertices: red is how old a leaf is, green how far
along it a point lies, blue a number of its own for each leaf or ring. fix_materials.py gives them their Leaf and Bark
surfaces. Needs numpy.

    python3 make_plants.py                 all of them
    python3 make_plants.py coconut_a bush  only these
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from prepare_models import write_glb

MODELS = Path(__file__).resolve().parents[1] / "Models"
UP = np.array([0.0, 1.0, 0.0])


def unit(v):
    return v / max(float(np.linalg.norm(v)), 1e-9)


def turn(v, axis, angle):
    axis = unit(axis)
    return v * math.cos(angle) + np.cross(axis, v) * math.sin(angle) + axis * float(np.dot(axis, v)) * (1 - math.cos(angle))


class Shape:
    """Triangles by material. y is up and +z the front, in metres."""

    def __init__(self, seed):
        self.parts, self.any = {}, np.random.default_rng(seed)

    def add(self, material, points, normals, colors, corners):
        points, normals, corners = np.asarray(points), np.asarray(normals), np.asarray(corners)
        # The corners of every triangle run round the way its surface faces.
        one, two, three = (points[corners[:, k]] for k in range(3))
        wrong = (np.cross(two - one, three - one) * normals[corners].sum(1)).sum(1) < 0
        corners = np.where(wrong[:, None], corners[:, ::-1], corners)
        part = self.parts.setdefault(material, [[], [], [], [], 0])
        for store, rows in zip(part, (points, normals, colors)):
            store.append(np.asarray(rows, np.float32))
        part[3].append(np.asarray(corners, np.uint32) + part[4])
        part[4] += len(points)

    def tube(self, material, line, radii, sides, color=lambda k, n: (0.5, 0.5, 0.5), caps=False):
        """A round stem along a line of points."""
        line = [np.asarray(p, float) for p in line]
        points, normals, colors, corners = [], [], [], []
        side = unit(np.cross(unit(line[1] - line[0]), [0.31, 0.2, 0.93]))
        for k, place in enumerate(line):
            way = unit(line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)])
            side = unit(side - way * float(np.dot(side, way)))
            other = np.cross(way, side)
            for s in range(sides):
                a = 2 * math.pi * s / sides
                out = side * math.cos(a) + other * math.sin(a)
                points.append(place + out * radii[k])
                normals.append(out)
                colors.append(color(k, len(line)))
        for k in range(len(line) - 1):
            for s in range(sides):
                a, b = k * sides + s, k * sides + (s + 1) % sides
                corners += [[a, b, b + sides], [a, b + sides, a + sides]]
        self.add(material, points, normals, colors, corners)
        if caps:
            for k, sign in ((0, -1), (len(line) - 1, 1)):
                ring = points[k * sides:(k + 1) * sides]
                way = unit(line[-1] - line[0]) * sign
                fan = [[0, i, i + 1] if sign > 0 else [0, i + 1, i] for i in range(1, sides - 1)]
                self.add(material, ring, [way] * sides, colors[k * sides:(k + 1) * sides], fan)

    def box(self, material, low, high, color=(0.5, 0.5, 0.5)):
        low, high = np.asarray(low, float), np.asarray(high, float)
        for axis in range(3):
            for end in (0, 1):
                out = np.zeros(3)
                out[axis] = 1 if end else -1
                u, v = np.zeros(3), np.zeros(3)
                u[(axis + 1) % 3], v[(axis + 2) % 3] = (high - low)[(axis + 1) % 3], (high - low)[(axis + 2) % 3]
                start = low.copy()
                start[axis] = high[axis] if end else low[axis]
                corners = [[0, 1, 2], [0, 2, 3]] if end else [[0, 2, 1], [0, 3, 2]]
                self.add(material, [start, start + u, start + u + v, start + v], [out] * 4, [color] * 4, corners)

    def blade(self, root, way, flat, length, width, droop, age, steps=2, fold=0.25, shape=(1.0, 0.0), material="Leaf"):
        """One leaf: a strip that bends down, a little folded along its middle. flat is the direction across it.
        shape gives its width at the steps after the root, as a share of width."""
        own = float(self.any.random())
        way, flat = unit(way), unit(flat)
        points, normals, colors, place = [], [], [], np.asarray(root, float)
        wide = [0.25] + list(shape)
        for k in range(steps + 1):
            face = unit(np.cross(flat, way))
            if face[1] < 0:
                face = -face
            half = flat * (width * wide[k] / 2)
            lift = face * (width * wide[k] * fold)
            for off, lean in ((-half + lift, -0.5), (np.zeros(3), 0), (half + lift, 0.5)):
                points.append(place + off)
                normals.append(unit(face - flat * lean * fold * 2))
                colors.append((age, k / steps, own))
            if k < steps:
                place = place + way * (length / steps)
                way = unit(way - UP * (droop / steps))
        corners = []
        for k in range(steps):
            a = 3 * k
            for s in (0, 1):
                corners += [[a + s, a + s + 1, a + s + 4], [a + s, a + s + 4, a + s + 3]]
        # The tip is a point, so the last triangles there have no area.
        keep = [t for t in corners if np.linalg.norm(np.cross(points[t[1]] - points[t[0]], points[t[2]] - points[t[0]])) > 1e-9]
        self.add(material, points, normals, colors, keep)

    def save(self, name, colors):
        doc = {"asset": {"version": "2.0", "generator": "make_plants.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}],
               "meshes": [{"name": name, "primitives": []}], "materials": [], "buffers": [{"byteLength": 0}], "bufferViews": [], "accessors": []}
        blob, low, high, count = bytearray(), np.full(3, 1e9), np.full(3, -1e9), 0

        def store(values, kind, number, target):
            blob.extend(b"\0" * (-len(blob) % 4))
            doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": values.nbytes, "target": target})
            accessor = {"bufferView": len(doc["bufferViews"]) - 1, "componentType": number, "type": kind, "count": len(values) if kind != "SCALAR" else values.size}
            if kind == "VEC3" and number == 5126:
                accessor["min"], accessor["max"] = values.min(0).tolist(), values.max(0).tolist()
            blob.extend(values.tobytes())
            doc["accessors"].append(accessor)
            return len(doc["accessors"]) - 1

        for material, (points, normals, tints, corners, _) in self.parts.items():
            points, normals, corners = np.concatenate(points), np.concatenate(normals), np.concatenate(corners)
            tints = np.clip(np.concatenate(tints) * 255, 0, 255).astype(np.uint8)
            tints = np.concatenate([tints, np.full((len(tints), 1), 255, np.uint8)], 1)
            low, high, count = np.minimum(low, points.min(0)), np.maximum(high, points.max(0)), count + len(corners)
            uv = np.zeros((len(points), 2), np.float32)
            doc["meshes"][0]["primitives"].append({
                "attributes": {"POSITION": store(points, "VEC3", 5126, 34962), "NORMAL": store(normals, "VEC3", 5126, 34962),
                               "TEXCOORD_0": store(uv, "VEC2", 5126, 34962), "COLOR_0": store(tints, "VEC4", 5121, 34962)},
                "indices": store(corners.reshape(-1), "SCALAR", 5125, 34963), "material": len(doc["materials"])})
            doc["accessors"][-2]["normalized"] = True
            color = colors.get(material, (0.2, 0.2, 0.2))
            doc["materials"].append({"name": f"KG{material}", "doubleSided": material in ("Leaf",),
                                     "pbrMetallicRoughness": {"baseColorFactor": [*color, 1], "metallicFactor": 0, "roughnessFactor": 0.8}})
        doc["buffers"][0]["byteLength"] = len(blob)
        write_glb(MODELS / f"{name}.glb", doc, blob)
        return low, high, count


def palm_frond(shape, root, way, length, age, leaflets, leaf, width, hang):
    """A feather leaf: a bending rib with narrow leaflets on both sides."""
    way, place = unit(way), np.asarray(root, float)
    side = unit(np.cross(way, UP)) if abs(way[1]) < 0.98 else np.array([1.0, 0, 0])
    steps, line, ways = 14, [place], [way]
    bend = (0.9 + 1.0 * age + 0.3 * shape.any.random()) / steps
    sway = (shape.any.random() - 0.5) * 0.5 / steps
    for k in range(steps):
        way = unit(way - UP * bend * (0.4 + 1.3 * k / steps) + side * sway)
        place = place + way * length / steps
        line.append(place)
        ways.append(way)
    shape.tube("Leaf", line, [0.035 * (1 - 0.85 * k / steps) + 0.004 for k in range(steps + 1)], 4, lambda k, n: (min(1, age + 0.35), 0.1, 0.5))
    for k in range(leaflets):
        t = 0.14 + 0.86 * (k + 0.5 * shape.any.random()) / leaflets
        i = min(int(t * steps), steps - 1)
        at = line[i] + (line[i + 1] - line[i]) * (t * steps - i)
        along = ways[i + 1]
        across = unit(np.cross(along, UP))
        top = unit(np.cross(across, along))
        long = leaf * (math.sin(math.pi * (0.12 + 0.83 * t)) ** 0.6) * (0.85 + 0.3 * shape.any.random())
        for sign in (-1, 1):
            if shape.any.random() < 0.05 + 0.25 * age * shape.any.random():
                continue    # some are torn off
            out = unit(across * sign + along * (0.45 + 0.8 * t) + top * (0.28 - 0.5 * age) + shape.any.normal(0, 0.07, 3))
            shape.blade(at, out, unit(along + top * 0.35 * sign), long, width, hang * (0.7 + 0.9 * age + 0.4 * shape.any.random()), age, shape=(1.0, 0.0))


def trunk_line(shape, height, lean, steps):
    a = shape.any.random() * 6.283
    out = np.array([math.cos(a), 0, math.sin(a)])
    return [out * lean * (1.35 * t - 0.35 * t ** 3 if t else 0) + UP * (height * t - 0.25 * (t == 0)) for t in (k / steps for k in range(steps + 1))]


def coconut(seed, height, lean):
    shape = Shape(seed)
    rings = int(height * 5)
    line = trunk_line(shape, height, lean, rings)
    radii = [0.15 + 0.16 * math.exp(-k / rings * height / 0.55) + 0.012 * (k % 2) - 0.03 * k / rings for k in range(rings + 1)]
    shape.tube("Bark", line, radii, 12, lambda k, n: (0.5 + 0.5 * (k % 2), k / n, 0.5))
    top, way = line[-1], unit(line[-1] - line[-2])
    count = 27
    for k in range(count):
        age = k / (count - 1)                   # the youngest stand up in the middle, the oldest hang down and dry
        a = k * 2.39996 + shape.any.normal(0, 0.15)
        rise = 1.35 - 1.75 * age ** 0.85 + shape.any.normal(0, 0.06)
        out = np.array([math.cos(a) * math.cos(rise), math.sin(rise), math.sin(a) * math.cos(rise)])
        palm_frond(shape, top + way * (0.25 - 0.35 * age) + np.array([math.cos(a), 0, math.sin(a)]) * 0.1, out,
                   4.3 * (0.65 + 0.35 * math.sin(math.pi * min(age * 1.3 + 0.2, 0.9))) * (0.92 + 0.16 * shape.any.random()), max(0, age * 1.25 - 0.45) ** 1.5, 62, 0.95, 0.055, 0.8)
    for k in range(13):                         # the nuts
        a = k * 2.4
        at = top + np.array([math.cos(a) * 0.3, -0.25 - 0.13 * (k % 3), math.sin(a) * 0.3])
        ball(shape, "Nut", at, 0.125, (0.2 + 0.6 * (k % 4 == 0), 0.5, shape.any.random()))
    return shape


def ball(shape, material, at, size, color, squash=1.25):
    rings = [(math.sin(math.pi * k / 5), -math.cos(math.pi * k / 5)) for k in range(6)]
    points, normals, corners = [], [], []
    for r, h in rings:
        for s in range(8):
            out = np.array([r * math.cos(s * math.pi / 4), h, r * math.sin(s * math.pi / 4)])
            points.append(at + out * size * np.array([1, squash, 1]))
            normals.append(out)
    for k in range(5):
        for s in range(8):
            a, b = k * 8 + s, k * 8 + (s + 1) % 8
            corners += [[a, b + 8, b], [a, a + 8, b + 8]]
    shape.add(material, points, normals, [color] * len(points), corners)


def areca(seed):
    shape = Shape(seed)
    line = trunk_line(shape, 12.2, 0.5, 40)
    shape.tube("Bark", line, [0.085 + 0.006 * (k % 2) - 0.02 * k / 40 for k in range(41)], 10, lambda k, n: (0.6 + 0.4 * (k % 2), k / n, 0.2))
    shape.tube("Leaf", [line[-1], line[-1] + UP * 0.5, line[-1] + UP * 1.0], [0.075, 0.09, 0.05], 10, lambda k, n: (0.0, 0.4, 0.5))
    for k in range(9):
        age, a = k / 8, k * 2.4
        rise = 1.25 - 1.15 * age
        out = np.array([math.cos(a) * math.cos(rise), math.sin(rise), math.sin(a) * math.cos(rise)])
        palm_frond(shape, line[-1] + UP * (0.95 - 0.1 * age), out, 2.1, 0.25 * age ** 2, 26, 0.62, 0.085, 0.6)
    return shape


def banana(seed):
    shape = Shape(seed)
    for stem in range(3):
        a, far = stem * 2.1, 0.0 if stem == 0 else 0.7 + 0.3 * shape.any.random()
        base, tall = np.array([math.cos(a) * far, 0, math.sin(a) * far]), (2.3, 1.7, 1.1)[stem]
        shape.tube("Leaf", [base - UP * 0.2, base + UP * tall * 0.5, base + UP * tall], [0.16, 0.13, 0.08], 10, lambda k, n: (0.55 - 0.2 * k, 0.2, 0.5))
        for k in range(8):
            age, b = k / 7, k * 2.4 + stem
            rise = 1.35 - 1.15 * age
            way = np.array([math.cos(b) * math.cos(rise), math.sin(rise), math.sin(b) * math.cos(rise)])
            across, place, long = unit(np.cross(way, UP)), base + UP * tall, tall * 0.85 * (0.8 + 0.3 * shape.any.random())
            steps = 9
            for s in range(steps):          # a broad leaf, torn by the wind into pieces
                nxt = unit(way - UP * (0.1 + 0.16 * age) * (0.4 + s / steps))
                wide = 0.33 * math.sin(math.pi * (0.1 + 0.85 * (s + 0.5) / steps)) ** 0.5 * long / 2.0
                face = unit(np.cross(across, way))
                face = face if face[1] > 0 else -face
                for sign in (-1, 1):
                    tear = shape.any.random() * 0.35 * age
                    edge = unit(across * sign + face * (0.25 - 0.9 * age * shape.any.random()))
                    p = [place, place + way * long / steps * (1 - 0.15 * tear), place + way * long / steps * (1 - tear) + edge * wide, place + edge * wide]
                    n = unit(face + across * sign * -0.3)
                    shape.add("Leaf", p, [n] * 4, [(0.5 * age ** 2, 0.5, (k * 0.37) % 1)] * 2 + [(0.5 * age ** 2 + 0.25 * tear, 0.9, (k * 0.37) % 1)] * 2,
                              [[0, 1, 2], [0, 2, 3]] if sign > 0 else [[0, 2, 1], [0, 3, 2]])
                place, way = place + way * long / steps, nxt
    return shape


def tree(seed, height, crown, stem, leaves, leaf, clear, droop=0.4):
    """A broad-leaved tree: branches that split until they are twigs, with leaves round the twigs."""
    shape, twigs = Shape(seed), []
    rng = shape.any

    def grow(place, way, length, size, level):
        steps, line, radii = 4, [place], [size]
        for k in range(steps):
            way = unit(way + rng.normal(0, 0.13, 3) + UP * (0.05 if level else 0.0))
            place = place + way * length / steps
            line.append(place)
            radii.append(size * (1 - 0.38 * (k + 1) / steps))
        shape.tube("Bark", line, radii, max(3, 10 - 2 * level), lambda k, n: (0.5, 0.5, (level * 0.3) % 1))
        if level == 4 or size < 0.012:
            twigs.append((line, way))
            return
        if level == 3:
            twigs.append((line, way))
        count = 3 if level else 5
        for k in range(count):
            side = turn(unit(np.cross(way, [0.3, 0.5, 0.8])), way, k * 2 * math.pi / count + rng.random() * 1.2)
            spread = (0.75 if level else 0.95) * (0.8 + 0.4 * rng.random())
            at = line[-1] if k or not level else line[-2]
            grow(at, unit(way * math.cos(spread) + side * math.sin(spread)), length * (0.72 + 0.16 * rng.random()) if level else crown * 0.46, radii[-1] * 0.66, level + 1)

    lean = unit(UP + rng.normal(0, 0.05, 3))
    grow(-UP * 0.3, lean, clear + 0.3, stem, 0)
    each = max(1, leaves // len(twigs))
    for line, way in twigs:
        for k in range(each):
            i = rng.integers(1, len(line))
            at = line[i] + rng.normal(0, leaf * 1.1, 3)
            out = unit(way * 0.5 + rng.normal(0, 0.7, 3) + UP * 0.15)
            shape.blade(at, out, unit(np.cross(out, UP + rng.normal(0, 0.35, 3))), leaf * (0.8 + 0.5 * rng.random()), leaf * 0.36, droop + 0.4 * rng.random(),
                        max(0, rng.normal(0.08, 0.16)), fold=0.12, shape=(1.0, 0.0))
    # The crown decides the height, so bring the whole tree to the wanted size.
    tops = max(float(np.concatenate(part[0])[:, 1].max()) for part in shape.parts.values())
    for part in shape.parts.values():
        part[0] = [np.where(True, p * (height / tops), p).astype(np.float32) for p in part[0]]
    return shape


def bush(seed):
    shape = Shape(seed)
    for stem in range(34):
        a, lean = shape.any.random() * 6.283, 0.15 + 0.9 * shape.any.random()
        way = unit(np.array([math.cos(a) * lean, 1, math.sin(a) * lean]))
        place, line = np.array([math.cos(a), 0, math.sin(a)]) * 0.35 * shape.any.random() - UP * 0.1, []
        long = 1.1 + 0.9 * shape.any.random()
        for k in range(7):
            line.append(place)
            place, way = place + way * long / 6, unit(way + shape.any.normal(0, 0.1, 3) - UP * 0.06)
        shape.tube("Bark", line, [0.012 - 0.0015 * k for k in range(7)], 3)
        for k in range(30):
            t = 0.15 + 0.85 * shape.any.random()
            at = line[min(int(t * 6), 5)] + (line[min(int(t * 6) + 1, 6)] - line[min(int(t * 6), 5)]) * (t * 6 % 1)
            b = shape.any.random() * 6.283
            out = unit(np.array([math.cos(b), 0.35, math.sin(b)]))
            shape.blade(at, out, unit(np.cross(out, UP)), 0.13 + 0.09 * shape.any.random(), 0.075, 0.7, max(0, shape.any.normal(0.1, 0.18)), fold=0.15)
    return shape


def grass(seed, count, tall, wide, age):
    """A patch of grass, one metre or so across."""
    shape = Shape(seed)
    for k in range(count):
        r, a, b = wide * math.sqrt(shape.any.random()), shape.any.random() * 6.283, shape.any.random() * 6.283
        lean = 0.2 + 0.5 * shape.any.random()
        long = tall * (0.45 + 0.75 * shape.any.random()) * (1 - 0.45 * (r / wide) ** 2)
        way = np.array([math.cos(b) * lean, 1, math.sin(b) * lean])
        shape.blade(np.array([math.cos(a) * r, -0.03, math.sin(a) * r]), way, np.array([-math.sin(b), 0, math.cos(b)]), long, 0.009 + 0.006 * shape.any.random(),
                    0.6 + 0.9 * shape.any.random(), float(np.clip(shape.any.normal(age, 0.22), 0, 1)), steps=3, shape=(1.0, 0.75, 0.0))
    return shape


def electric_pole(seed):
    """A square concrete pole with steel arms, as along most roads in Kerala. The arms lie across, along x."""
    shape = Shape(seed)
    for half, low, high in ((0.135, -0.4, 3.0), (0.12, 3.0, 6.0), (0.105, 6.0, 8.6)):
        shape.box("Concrete", (-half, low, -half * 0.8), (half, high, half * 0.8))
    for height, wide in ((8.25, 0.85), (7.65, 0.6)):
        shape.box("Steel", (-wide, height - 0.045, 0.09), (wide, height + 0.045, 0.15))
        for x in ((-wide + 0.06, 0.0, wide - 0.06) if wide > 0.7 else (-wide + 0.06, wide - 0.06)):
            shape.tube("Steel", [(x, height, 0.12), (x, height + 0.10, 0.12)], [0.012, 0.012], 6)
            for k, size in enumerate((0.055, 0.035, 0.05, 0.03)):
                shape.tube("Glaze", [(x, height + 0.08 + 0.035 * k, 0.12), (x, height + 0.115 + 0.035 * k, 0.12)], [size, size * 0.8], 10, caps=True)
    shape.tube("Steel", [(-0.6, 8.2, 0.12), (0, 7.75, 0.12)], [0.015, 0.015], 5)
    shape.tube("Steel", [(0.6, 8.2, 0.12), (0, 7.75, 0.12)], [0.015, 0.015], 5)
    shape.box("Steel", (-0.14, 4.3, 0.10), (0.14, 4.75, 0.24))         # a junction box, with the pipe down from it
    shape.tube("Steel", [(0.05, 4.3, 0.15), (0.05, 2.2, 0.15), (0.05, 0.0, 0.15)], [0.022] * 3, 6)
    for k in range(5):                                                 # coils of spare cable
        a = np.linspace(0, 2 * math.pi, 18)
        size = 0.20 + 0.015 * k
        shape.tube("Cable", [(0.16 + 0.012 * k, 5.5 + math.sin(t) * size, math.cos(t) * size) for t in a], [0.008] * 18, 4)
    return shape


def street_light(seed):
    """A tapering steel pole with a curved arm over the road (+z) and a flat lamp."""
    shape = Shape(seed)
    shape.box("Concrete", (-0.2, -0.3, -0.2), (0.2, 0.12, 0.2))
    line = [(0, 0.1 + 0.9 * k, 0) for k in range(8)]
    bend = [(0, 6.4 + 1.55 * math.sin(t), 1.9 * (1 - math.cos(t))) for t in np.linspace(0.15, 1.45, 9)]
    shape.tube("Steel", line[:-1] + bend, [0.085 - 0.006 * k for k in range(7)] + [0.045 - 0.0015 * k for k in range(9)], 10)
    shape.box("Steel", (-0.1, 0.5, 0.06), (0.1, 0.95, 0.1))
    end = np.array(bend[-1])
    shape.box("Steel", end + (-0.13, 0.0, -0.05), end + (0.13, 0.09, 0.62))
    shape.box("Lamp", end + (-0.10, -0.02, 0.05), end + (0.10, 0.0, 0.57))
    return shape


COLORS = {"Leaf": (0.10, 0.16, 0.04), "Bark": (0.22, 0.17, 0.12), "Nut": (0.16, 0.19, 0.05), "Concrete": (0.36, 0.34, 0.30), "Steel": (0.27, 0.28, 0.28),
          "Glaze": (0.33, 0.15, 0.08), "Cable": (0.02, 0.02, 0.02), "Lamp": (0.85, 0.83, 0.75)}
MAKE = {
    "coconut_a": lambda: coconut(11, 11.6, 1.6), "coconut_b": lambda: coconut(12, 14.8, 2.6), "coconut_c": lambda: coconut(13, 7.6, 0.6),
    "areca": lambda: areca(21), "banana": lambda: banana(31), "bush": lambda: bush(41),
    "mango": lambda: tree(51, 10.3, 6.5, 0.34, 15000, 0.26, 2.3), "rubber": lambda: tree(52, 15.3, 6.0, 0.17, 11000, 0.24, 5.5),
    "jungle": lambda: tree(53, 21.6, 9.5, 0.45, 17000, 0.42, 7.5), "banyan": lambda: tree(54, 16.0, 11.0, 0.95, 20000, 0.28, 3.0),
    "grass_green": lambda: grass(61, 420, 0.42, 0.55, 0.12), "grass_dry": lambda: grass(62, 300, 0.55, 0.5, 0.62), "paddy_tuft": lambda: grass(63, 420, 0.75, 0.75, 0.05),
    "electric_pole": lambda: electric_pole(71), "street_light": lambda: street_light(72),
}


def main():
    index = json.loads((MODELS / "index.json").read_text(encoding="utf-8"))
    for name in sys.argv[1:] or MAKE:
        shape = MAKE[name]()
        low, high, count = shape.save(name, COLORS)
        size = (MODELS / f"{name}.glb").stat().st_size // 1024
        index["models"][name] = {"size": [round(float(v), 2) for v in high - low], "source": "made for this game", "licence": "own work", "tris": [count, count],
                                 "kb": [size, size], "below_ground": round(float(-low[1]), 2)}
        print(f"{name:14} {count:7} triangles {size:6} KB  {index['models'][name]['size']}")
    (MODELS / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
