"""Build the houses of the town and write them to Models/*.glb, with their sizes in Models/index.json.

Each one is put together from real parts: walls with openings cut into them, frames, grilles, sunshades, balconies, parapets,
water tanks and roofs of single tiles. So the edges stay sharp when a player stands in front of them. The colours come from
the vertices, see WALL, TILE, JOINERY and GLASS in make_materials.py. Red on a wall says which paint it gets: 0 the paint of
this house, 0.5 its second paint, 0.75 bare laterite blocks, 1 whitewash. Needs numpy.

    python3 make_houses.py                       all of them
    python3 make_houses.py town_house_a town_old only these
"""
import json
import math
import sys

import numpy as np

from make_plants import MODELS, Shape, unit

BODY, TRIM, LATERITE, WHITE = (0.0, 0.5, 0.5), (0.5, 0.5, 0.5), (0.75, 0.5, 0.5), (1.0, 0.5, 0.5)
WOODS = [(0.16, 0.075, 0.035), (0.10, 0.045, 0.022), (0.24, 0.13, 0.06), (0.55, 0.52, 0.46), (0.06, 0.12, 0.13)]
STEEL, PVC, BLACK = (0.10, 0.10, 0.11), (0.55, 0.55, 0.52), (0.012, 0.012, 0.014)
PREVIEW = {"Wall": (0.85, 0.72, 0.5), "Tile": (0.45, 0.14, 0.07), "Joinery": (0.2, 0.1, 0.05), "Glass": (0.03, 0.05, 0.06), "Concrete": (0.4, 0.39, 0.36)}


class Side:
    """One straight wall, seen from outside. s runs along it to the right, y up, d out of it."""

    def __init__(self, start, end, y):
        self.start, self.y = np.array([start[0], 0, start[1]], float), y
        way = np.array([end[0] - start[0], 0, end[1] - start[1]], float)
        self.long = float(np.linalg.norm(way))
        self.along = way / self.long
        self.out = np.array([-self.along[2], 0, self.along[0]])

    def at(self, s, y, d=0.0):
        return self.start + self.along * s + self.out * d + np.array([0, self.y + y, 0])


class House(Shape):
    def __init__(self, seed):
        super().__init__(seed)
        self.wood = WOODS[self.any.integers(len(WOODS))]
        self.bars = [STEEL, (0.5, 0.5, 0.48), (0.05, 0.10, 0.16)][self.any.integers(3)]

    def block(self, side, s, y, d, material="Wall", color=BODY):
        """A box on a wall: s, y and d are pairs."""
        a, b = side.at(s[0], y[0], d[0]), side.at(s[1], y[1], d[1])
        self.box(material, np.minimum(a, b), np.maximum(a, b), color)

    def quad(self, material, points, out, color):
        self.add(material, points, [out] * 4, [color] * 4, [[0, 1, 2], [0, 2, 3]])

    def wall(self, side, high, holes=(), paint=BODY, deep=0.16):
        """A wall with holes (s, y, width, height), and the sides of each hole."""
        ss = sorted({0.0, side.long, *(v for h in holes for v in (h[0], h[0] + h[2]))})
        ys = sorted({0.0, high, *(v for h in holes for v in (h[1], h[1] + h[3]))})
        for a, b in zip(ss, ss[1:]):
            for c, e in zip(ys, ys[1:]):
                m, n = (a + b) / 2, (c + e) / 2
                if not any(h[0] < m < h[0] + h[2] and h[1] < n < h[1] + h[3] for h in holes):
                    self.quad("Wall", [side.at(a, c), side.at(b, c), side.at(b, e), side.at(a, e)], side.out, paint)
        for s, y, w, h in holes:
            for p, q, out in (((s, y), (s, y + h), side.along), ((s + w, y), (s + w, y + h), -side.along),
                              ((s, y), (s + w, y), np.array([0, 1.0, 0])), ((s, y + h), (s + w, y + h), np.array([0, -1.0, 0]))):
                self.quad("Wall", [side.at(*p), side.at(*q), side.at(*q, -deep), side.at(*p, -deep)], out, paint)

    def window(self, side, s, y, w, h, shade=True, trim=TRIM):
        f, back = 0.055, -0.13
        self.quad("Glass", [side.at(s, y, back - 0.02), side.at(s + w, y, back - 0.02), side.at(s + w, y + h, back - 0.02), side.at(s, y + h, back - 0.02)],
                  side.out, (float(self.any.random()), 0.5, 0.5))
        for a, b, c, e in ((s, s + f, y, y + h), (s + w - f, s + w, y, y + h), (s, s + w, y, y + f), (s, s + w, y + h - f, y + h)):
            self.block(side, (a, b), (c, e), (back - 0.03, back + 0.04), "Joinery", self.wood)
        panes = max(1, round(w / 0.55))
        for k in range(1, panes):
            m = s + w * k / panes
            self.block(side, (m - 0.03, m + 0.03), (y, y + h), (back - 0.03, back + 0.04), "Joinery", self.wood)
        for k in range(1, int(h / 0.15)):
            c = y + k * h / int(h / 0.15)
            self.block(side, (s + f, s + w - f), (c - 0.006, c + 0.006), (back + 0.045, back + 0.057), "Joinery", self.bars)
        if shade:
            self.block(side, (s - 0.18, s + w + 0.18), (y + h + 0.1, y + h + 0.17), (0.0, 0.48), "Wall", trim)
        self.block(side, (s - 0.05, s + w + 0.05), (y - 0.06, y), (-0.1, 0.05), "Wall", trim)

    def door(self, side, s, w, h, y=0.0):
        back = -0.13
        self.block(side, (s, s + w), (y, y + h), (back - 0.05, back), "Joinery", self.wood)
        for a, b in ((s, s + 0.08), (s + w - 0.08, s + w)):
            self.block(side, (a, b), (y, y + h), (back, back + 0.06), "Joinery", self.wood)
        self.block(side, (s, s + w), (y + h - 0.08, y + h), (back, back + 0.06), "Joinery", self.wood)
        leaves = 2 if w > 1.05 else 1
        wide = (w - 0.16) / leaves
        dark = tuple(c * 0.72 for c in self.wood)
        for k in range(leaves):
            a = s + 0.08 + k * wide
            for c, e in ((0.12, 0.42), (0.47, 0.72), (0.77, 0.95)):
                self.block(side, (a + 0.1, a + wide - 0.1), (y + h * c, y + h * e), (back, back + 0.025), "Joinery", dark)
        self.block(side, (s + w / 2 + 0.06, s + w / 2 + 0.1), (y + 1.0, y + 1.16), (back, back + 0.07), "Joinery", (0.45, 0.36, 0.2))

    def shutter(self, side, s, w, h, color, y=0.0):
        """A steel shutter that rolls up, as shops have."""
        rows = int(h / 0.11)
        points, normals, colors, corners = [], [], [], []
        for k in range(rows):
            c, e = y + h * k / rows, y + h * (k + 1) / rows
            for n, (a, b, lean) in enumerate((((c, -0.15), ((c + e) / 2, -0.11), -0.55), (((c + e) / 2, -0.11), (e, -0.15), 0.55))):
                out = unit(side.out + np.array([0, lean, 0]))
                points += [side.at(s, a[0], a[1]), side.at(s + w, a[0], a[1]), side.at(s + w, b[0], b[1]), side.at(s, b[0], b[1])]
                normals += [out] * 4
                colors += [color] * 4
                i = len(points) - 4
                corners += [[i, i + 1, i + 2], [i, i + 2, i + 3]]
        self.add("Joinery", points, normals, colors, corners)
        for a in (s, s + w - 0.07):
            self.block(side, (a, a + 0.07), (y, y + h), (-0.15, -0.06), "Joinery", STEEL)
        self.block(side, (s + 0.05, s + w - 0.05), (y + 0.02, y + 0.1), (-0.15, -0.08), "Joinery", STEEL)

    def pipe(self, side, s, y0, y1):
        line = [side.at(s, y1, 0.07), side.at(s, (y0 + y1) / 2, 0.07), side.at(s, y0, 0.07)]
        self.tube("Joinery", line, [0.055] * 3, 8, lambda k, n: PVC)
        for y in np.arange(y0 + 0.8, y1, 2.0):
            self.block(side, (s - 0.08, s + 0.08), (y, y + 0.04), (0, 0.14), "Joinery", STEEL)

    def cooler(self, side, s, y):
        """The outside part of an air conditioner, on two brackets."""
        self.block(side, (s, s + 0.82), (y, y + 0.56), (0.1, 0.4), "Joinery", (0.62, 0.61, 0.56))
        middle = side.at(s + 0.52, y + 0.28, 0.405)
        for size in (0.22, 0.15, 0.08):
            line = [middle + (side.along * math.cos(a) + np.array([0, math.sin(a), 0])) * size for a in np.linspace(0, 2 * math.pi, 15)]
            self.tube("Joinery", line, [0.008] * 15, 4, lambda k, n: STEEL)
        for a in (s + 0.1, s + 0.7):
            self.block(side, (a, a + 0.04), (y - 0.04, y), (0, 0.42), "Joinery", STEEL)
        self.tube("Joinery", [side.at(s + 0.05, y + 0.2, 0.2), side.at(s - 0.1, y + 0.1, 0.05), side.at(s - 0.1, y + 1.2, 0.03)], [0.018] * 3, 5, lambda k, n: PVC)

    def tank(self, x, y, z, size=0.62, blue=False):
        color = (0.02, 0.10, 0.26) if blue else BLACK
        for dx, dz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            self.box("Wall", (x + dx * 0.5 - 0.1, y, z + dz * 0.5 - 0.1), (x + dx * 0.5 + 0.1, y + 0.5, z + dz * 0.5 + 0.1), WHITE)
        self.box("Concrete", (x - 0.75, y + 0.5, z - 0.75), (x + 0.75, y + 0.6, z + 0.75))
        ups = [0, 0.05, 0.3, 0.33, 0.37, 0.4, 0.7, 0.73, 0.77, 0.8, 1.08, 1.22, 1.3, 1.34]
        wide = [1, 1, 1, 1.04, 1.04, 1, 1, 1.04, 1.04, 1, 1, 0.72, 0.42, 0.40]
        self.tube("Joinery", [(x, y + 0.6 + u, z) for u in ups], [size * w for w in wide], 20, lambda k, n: color, caps=True)
        self.tube("Joinery", [(x + size, y + 0.75, z), (x + size + 0.25, y + 0.75, z), (x + size + 0.25, y, z)], [0.03] * 3, 6, lambda k, n: PVC)

    def rail(self, a, b, y, style, high=0.95):
        """The guard of a balcony or a roof from a to b (x, z)."""
        side = Side(a, b, y)
        n = max(1, round(side.long / 0.13))
        if style == "steel":
            for c in (0.1, 0.5, high):
                self.tube("Joinery", [side.at(0, c), side.at(side.long, c)], [0.022 if c == high else 0.012] * 2, 6, lambda k, m: self.bars)
            for k in range(n + 1):
                self.tube("Joinery", [side.at(side.long * k / n, 0.0), side.at(side.long * k / n, high)], [0.009] * 2, 4, lambda k, m: self.bars)
        elif style == "pillars":
            self.block(side, (0, side.long), (high - 0.12, high), (-0.1, 0.1), "Wall", TRIM)
            self.block(side, (0, side.long), (0, 0.1), (-0.09, 0.09), "Wall", TRIM)
            n = max(1, round(side.long / 0.24))
            for k in range(n):
                s = side.long * (k + 0.5) / n
                self.tube("Wall", [side.at(s, c) for c in (0.1, 0.2, 0.36, 0.55, 0.7, high - 0.12)], [0.05, 0.035, 0.07, 0.05, 0.03, 0.055], 8, lambda k, m: WHITE)
        elif style == "holes":
            # Cement blocks with holes, stacked in rows.
            self.block(side, (0, side.long), (high - 0.08, high), (-0.08, 0.08), "Wall", TRIM)
            n, rows = max(1, round(side.long / 0.24)), 3
            tall = (high - 0.08) / rows
            for k in range(n + 1):
                s = side.long * k / n
                self.block(side, (max(s - 0.03, 0), min(s + 0.03, side.long)), (0, high - 0.08), (-0.05, 0.05), "Wall", BODY)
            for k in range(rows + 1):
                self.block(side, (0, side.long), (max(k * tall - 0.03, 0), min(k * tall + 0.03, high - 0.08)), (-0.05, 0.05), "Wall", BODY)
        else:
            self.block(side, (0, side.long), (0, high), (-0.07, 0.07), "Wall", BODY)
            self.block(side, (-0.03, side.long + 0.03), (high, high + 0.07), (-0.11, 0.11), "Wall", TRIM)

    def tiles(self, e0, e1, r0, r1, row=0.34, wide=0.29):
        """One slope of a tiled roof, from the eave e0 to e1 up to the ridge r0 to r1. Seen from outside, e0 is on the left."""
        e0, e1, r0, r1 = (np.asarray(p, float) for p in (e0, e1, r0, r1))
        along = unit(e1 - e0)
        rise = (r0 - e0) - along * float(np.dot(r0 - e0, along))
        long = float(np.linalg.norm(rise))
        rise /= long
        out = np.cross(along, rise)
        out = out if out[1] > 0 else -out
        rows = max(1, round(long / row))
        row = long / rows
        left0, right0 = 0.0, float(np.dot(e1 - e0, along))
        left1, right1 = float(np.dot(r0 - e0, along)), float(np.dot(r1 - e0, along))
        points, normals, colors, corners = [], [], [], []
        for j in range(rows):
            low, high = j * row - (0.05 if j == 0 else 0), min((j + 1) * row + 0.03, long)
            edge = lambda t, a, b: a + (b - a) * np.clip(t / long, 0, 1)
            first = int(math.floor(edge(low, left0, left1) / wide)) - 1
            last = int(math.ceil(edge(low, right0, right1) / wide)) + 1
            for k in range(first, last):
                shift = 0.5 * (j % 2)
                ss = [(k + shift + c) * wide for c in (0.0, 0.33, 0.66, 1.0)]
                rows_s = [[min(max(s, edge(t, left0, left1)), edge(t, right0, right1)) for s in ss] for t in (low, high)]
                if rows_s[0][3] - rows_s[0][0] < 0.02:
                    continue
                color = (float(self.any.random() ** 2), 0.5, float(self.any.random()))
                i = len(points)
                for (t, lift), ends in zip(((low, 0.045), (high, 0.012)), rows_s):
                    for s, bump, lean in zip(ends, (0.0, 0.032, 0.032, 0.0), (-0.45, -0.3, 0.3, 0.45)):
                        points.append(e0 + along * s + rise * t + out * (lift + bump))
                        normals.append(unit(out + along * lean))
                        colors.append(color)
                for c in range(3):
                    corners += [[i + c, i + c + 1, i + c + 5], [i + c, i + c + 5, i + c + 4]]
                i = len(points)
                for s, bump in zip(rows_s[0], (0.0, 0.032, 0.032, 0.0)):
                    for lift in (0.045 + bump, 0.0):
                        points.append(e0 + along * s + rise * low + out * lift)
                        normals.append(-rise)
                        colors.append(color)
                for c in range(3):
                    corners += [[i + 2 * c, i + 2 * c + 1, i + 2 * c + 3], [i + 2 * c, i + 2 * c + 3, i + 2 * c + 2]]
        points, corners = np.array(points), np.array(corners)
        one, two, three = (points[corners[:, c]] for c in range(3))
        corners = corners[np.linalg.norm(np.cross(two - one, three - one), axis=1) > 1e-7]
        self.add("Tile", points, normals, colors, corners)
        # The boards under the tiles, which are seen from below.
        under = [p - out * 0.03 for p in (e0, e1, r1, r0)]
        self.add("Joinery", under, [-out] * 4, [self.wood] * 4, [[0, 1, 2], [0, 2, 3]] if np.linalg.norm(r1 - r0) > 0.01 else [[0, 1, 2]])

    def cap(self, a, b):
        """The round tiles along a ridge."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(1, round(float(np.linalg.norm(b - a)) / 0.36))
        for k in range(n):
            p, q = a + (b - a) * (k / n), a + (b - a) * min((k + 1.12) / n, 1)
            color = (float(self.any.random()) * 0.7, 0.5, float(self.any.random()))
            self.tube("Tile", [p, q], [0.125, 0.10], 9, lambda k, m: color, caps=True)

    def hip(self, x0, x1, z0, z1, y, over=0.7, pitch=0.52, gable=False, turned=None):
        """A tiled roof over a rectangle. y is the top of the walls. A gable ends the ridge at the walls on both sides."""
        x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
        eave = y - over * pitch + 0.12
        turned = (x1 - x0) < (z1 - z0) if turned is None else turned
        half = (x1 - x0 if turned else z1 - z0) / 2
        top = eave + half * pitch
        if turned:
            m = (x0 + x1) / 2
            r0, r1 = ((m, top, z0), (m, top, z1)) if gable else ((m, top, z0 + half), (m, top, z1 - half))
        else:
            m = (z0 + z1) / 2
            r0, r1 = ((x0, top, m), (x1, top, m)) if gable else ((x0 + half, top, m), (x1 - half, top, m))
        a, b, c, e = (x0, eave, z1), (x1, eave, z1), (x1, eave, z0), (x0, eave, z0)
        if turned:
            self.tiles(b, c, r1, r0)
            self.tiles(e, a, r0, r1)
            ends = (((a, b), r1, 1), ((c, e), r0, -1))
        else:
            self.tiles(a, b, r0, r1)
            self.tiles(c, e, r1, r0)
            ends = (((b, c), r1, 1), ((e, a), r0, -1))
        for (p, q), r, sign in ends:
            if not gable:
                self.tiles(p, q, r, r)
                self.cap(p, r)
                self.cap(q, r)
            else:
                # The wall under the gable stands back under the roof, with a small round vent in it.
                way = np.array([0, 0, sign] if turned else [sign, 0, 0], float)
                tri = [np.asarray(v, float) - way * over for v in (p, q, r)]
                tri = [v - np.array([0, 0.05, 0]) for v in tri]
                self.add("Wall", tri, [way] * 3, [BODY] * 3, [[0, 1, 2]])
                for v in (p, q):
                    self.beam(v, r, 0.05, 0.18, self.wood)
                hub = (tri[0] + tri[1]) / 2 * 0.62 + tri[2] * 0.38
                self.tube("Joinery", [hub, hub + way * 0.04], [0.24, 0.24], 16, lambda k, m: self.wood, caps=True)
        self.cap(r0, r1)
        return top

    def beam(self, a, b, wide, tall, color, material="Joinery"):
        """A board on its edge between two points."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = unit(b - a)
        flat = unit(np.cross(way, [0, 1.0, 0]))
        up = np.cross(flat, way)
        ring = [flat * (wide / 2 * i) + up * (tall / 2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            p, q = ring[k], ring[(k + 1) % 4]
            self.quad(material, [a + p, a + q, b + q, b + p], unit(p + q), color)
        for end, out in ((a, -way), (b, way)):
            self.quad(material, [end + p for p in ring], out, color)

    def sheet(self, side, s0, s1, y, reach, drop, color):
        """A corrugated sheet over a shop front or a yard, on steel arms."""
        n = max(2, round((s1 - s0) / 0.038))
        points, normals, colors, corners = [], [], [], []
        for k in range(n + 1):
            s, wave = s0 + (s1 - s0) * k / n, 0.014 * math.cos(k * math.pi / 2)
            for d, h in ((0, 0), (reach, -drop)):
                points.append(side.at(s, y + h + wave, d))
                normals.append(unit(np.array([0, 1.0, 0]) + side.out * (drop / reach) + side.along * 0.35 * math.sin(k * math.pi / 2)))
                colors.append(color)
            if k:
                i = 2 * k
                corners += [[i - 2, i, i + 1], [i - 2, i + 1, i - 1]]
        self.add("Joinery", points, normals, colors, corners)
        self.add("Joinery", [p - np.array([0, 0.012, 0]) for p in points], [-v for v in normals], [tuple(c * 0.7 for c in color)] * len(points), corners)
        for s in np.linspace(s0 + 0.15, s1 - 0.15, max(2, round((s1 - s0) / 2.2))):
            self.beam(side.at(s, y - 0.05, 0), side.at(s, y - drop - 0.05, reach), 0.035, 0.035, STEEL)
            self.beam(side.at(s, y - drop - 0.55, 0), side.at(s, y - drop * 0.75 - 0.06, reach * 0.75), 0.03, 0.03, STEEL)

    def round_post(self, x, z, y0, y1, size=0.14):
        """A turned pillar with a square foot and head."""
        h = y1 - y0
        self.box("Wall", (x - size * 1.35, y0, z - size * 1.35), (x + size * 1.35, y0 + 0.35, z + size * 1.35), TRIM)
        self.tube("Wall", [(x, y0 + 0.35 + (h - 0.6) * u, z) for u in (0, 0.03, 0.06, 0.5, 0.94, 0.97, 1)],
                  [size * 1.2, size * 1.2, size, size * 0.95, size * 0.85, size * 1.1, size * 1.1], 14, lambda k, n: WHITE)
        self.box("Wall", (x - size * 1.3, y1 - 0.25, z - size * 1.3), (x + size * 1.3, y1, z + size * 1.3), TRIM)

    def steps(self, side, s, w, high, n=3):
        for k in range(n):
            self.block(side, (s, s + w), (0, high * (n - k) / n), (0.3 * k, 0.3 * (k + 1)), "Concrete", BODY)


def fill(house, side, high, entry=None, taken=(), sill=0.95, every=3.1, shade=True, paint=BODY, wide=1.5, tall=1.35):
    """A whole wall: windows at even places that leave room for the door (s, width) and for anything in taken (from, to)."""
    holes, windows = [], []
    if entry:
        holes.append((entry[0], 0.0, entry[1], 2.15))
        taken = [*taken, (entry[0] - 0.3, entry[0] + entry[1] + 0.3)]
    n = int(side.long / every) if side.long >= 2.0 else 0
    n = max(n, 1) if side.long >= 2.0 else 0
    for k in range(n):
        w = min(wide, side.long - 0.8) * house.any.choice([0.62, 1.0, 1.0])
        s = side.long * (k + 0.5) / n - w / 2
        if any(a < s + w + 0.15 and b > s - 0.15 for a, b in taken):
            continue
        small = house.any.random() < 0.13
        y, h = (1.75, 0.5) if small else (sill, tall)
        if small:
            s, w = s + w / 2 - 0.3, 0.6
        holes.append((s, y, w, h))
        windows.append((s, y, w, h))
    house.wall(side, high, holes, paint)
    if entry:
        house.door(side, *entry, 2.15)
    for s, y, w, h in windows:
        house.window(side, s, y, w, h, shade)
    return windows


def plan_sides(x0, x1, z0, z1, bump, y):
    """The walls of a rectangle with a part (from, to, how far) that stands forward, front walls first."""
    if not bump:
        pts = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    else:
        a, b, p = bump
        pts = [(x0, z1)] + ([(a, z1)] if a > x0 + 0.01 else []) + [(a, z1 + p), (b, z1 + p)] + ([(b, z1), (x1, z1)] if b < x1 - 0.01 else []) + [(x1, z0), (x0, z0)]
        if a <= x0 + 0.01:
            pts = pts[1:]
    return [Side(p, q, y) for p, q in zip(pts, pts[1:] + pts[:1])]


def town_house(name, seed, w, d, floors, bump=None, guard="solid", roof="flat", porch=True, base=0.45, ground="house", storey=3.15,
               sheet=None, bare=False, back_step=0.0, band=True):
    """A house of concrete or laterite. bump is (from, to, forward) as shares of the width and metres."""
    h = House(seed)
    x0, x1, z0, z1 = -w / 2, w / 2, -d / 2, d / 2 - (bump[2] if bump else 0)
    b = (x0 + w * bump[0], x0 + w * bump[1], bump[2]) if bump else None
    paint = LATERITE if bare else BODY
    rects = [(x0, x1, z0, z1)] + ([(b[0], b[1], z1 - 0.3, z1 + b[2])] if b else [])
    for r in rects:
        h.box("Wall", (r[0] - 0.05, -0.6, r[2] - 0.05), (r[1] + 0.05, base, r[3] + 0.05), TRIM)
    porch_at = None
    if b and porch and ground != "shops":
        # The open corner beside the forward part is the sit-out, with a pillar at its corner.
        porch_at = (b[1], x1) if x1 - b[1] > b[0] - x0 else (x0, b[0])
    top = base
    for floor in range(floors):
        sides = plan_sides(x0, x1, z0, z1, b, top)
        high = storey - 0.14
        for n, side in enumerate(sides):
            front = side.out[2] > 0.9
            if floor == 0 and ground == "shops" and front:
                # Shutters all along, between pillars.
                count = max(1, round(side.long / 3.0))
                each = side.long / count
                holes = [(each * k + 0.18, 0.0, each - 0.36, 2.45) for k in range(count)]
                h.wall(side, high, holes, paint)
                opened = h.any.integers(count) if count > 1 else -1
                for k, (s, y, ww, hh) in enumerate(holes):
                    color = [(0.07, 0.16, 0.25), (0.25, 0.25, 0.24), (0.10, 0.22, 0.14), (0.30, 0.10, 0.06)][h.any.integers(4)]
                    if k == opened:
                        # An open shop: a dark room with shelves of goods.
                        room = Side(tuple(side.at(s, 0, -2.2)[[0, 2]]), tuple(side.at(s + ww, 0, -2.2)[[0, 2]]), side.y)
                        h.quad("Joinery", [room.at(0, 0), room.at(ww, 0), room.at(ww, hh), room.at(0, hh)], side.out, (0.30, 0.27, 0.2))
                        for t, out in ((0, side.along), (ww, -side.along)):
                            h.quad("Joinery", [side.at(s + t, 0), side.at(s + t, hh), side.at(s + t, hh, -2.2), side.at(s + t, 0, -2.2)], out, (0.26, 0.24, 0.19))
                        h.quad("Concrete", [side.at(s, 0.01), side.at(s + ww, 0.01), side.at(s + ww, 0.01, -2.2), side.at(s, 0.01, -2.2)], np.array([0, 1.0, 0]), BODY)
                        h.quad("Joinery", [side.at(s, hh), side.at(s + ww, hh), side.at(s + ww, hh, -2.2), side.at(s, hh, -2.2)], np.array([0, -1.0, 0]), (0.3, 0.3, 0.28))
                        for c in np.arange(0.35, hh - 0.3, 0.42):
                            h.block(room, (0.1, ww - 0.1), (c, c + 0.03), (0, 0.38), "Joinery", (0.22, 0.13, 0.07))
                            t = 0.15
                            while t < ww - 0.4:
                                g, tall = h.any.uniform(0.1, 0.28), h.any.uniform(0.14, 0.33)
                                h.block(room, (t, t + g), (c + 0.03, c + 0.03 + tall), (0.05, 0.3), "Joinery", tuple(h.any.choice([0.05, 0.14, 0.30, 0.42], 3) * 0.7 + 0.06))
                                t += g + 0.03
                        h.block(side, (s + 0.15, s + ww * 0.62), (0, 0.9), (-0.6, -0.15), "Joinery", (0.33, 0.20, 0.10))
                        h.block(side, (s + 0.1, s + ww * 0.62 + 0.05), (0.9, 0.95), (-0.65, -0.1), "Glass", (0.2, 0.5, 0.5))
                    else:
                        h.shutter(side, s, ww, hh, color)
                    tone = [(0.42, 0.05, 0.04), (0.05, 0.13, 0.30), (0.42, 0.30, 0.04), (0.04, 0.20, 0.10), (0.5, 0.48, 0.42)][h.any.integers(5)]
                    h.block(side, (s - 0.05, s + ww + 0.05), (2.5, high - 0.03), (0.02, 0.10), "Joinery", tone)
                    h.block(side, (s + 0.12, s + ww * 0.72), (2.62, high - 0.14), (0.10, 0.115), "Joinery", (0.62, 0.60, 0.54) if sum(tone) < 1 else (0.06, 0.06, 0.07))
                continue
            entry, taken = None, []
            if front and ((floor == 0 and ground != "shops") or (floor > 0 and porch_at)) and (not porch_at or (side.start[2] < z1 + 0.01)):
                entry = (min(0.55, side.long * 0.2), 1.1 if floor == 0 else 0.95)
            fill(h, side, high, entry, taken, paint=paint, shade=not (front and porch_at and side.start[2] < z1 + 0.01))
            if abs(side.out[0]) > 0.9 and side.long > 3 and h.any.random() < 0.35:
                h.cooler(side, side.long * 0.5 - 0.3 + h.any.uniform(-0.2, 0.2), 2.35)
        # The slab over this floor stands out a little all round.
        reach = 0.10 if floor < floors - 1 or roof == "flat" else 0.05
        for r in rects:
            h.box("Wall", (r[0] - reach, top + high, r[2] - reach), (r[1] + reach, top + storey, r[3] + reach), TRIM if band else paint)
        if porch_at:
            p0, p1 = porch_at
            out = z1 + b[2]
            edge = p1 if p1 > b[1] - 0.01 and p0 >= b[1] - 0.01 else p0
            inner = p0 if edge == p1 else p1
            if floor == 0:
                h.box("Wall", (p0, -0.6, z1), (p1, base, out), TRIM)
                h.box("Concrete", (p0, base, z1), (p1, base + 0.02, out))
                front = Side((p0, out), (p1, out), 0)
                h.steps(front, 0.25, min(1.6, p1 - p0 - 0.5), base)
            if floor < floors - 1 or roof == "flat":
                h.box("Wall", (p0 - (0.12 if edge == p0 else 0), top + high, z1), (p1 + (0.12 if edge == p1 else 0), top + storey, out + 0.12), TRIM)
            x = edge - 0.2 * (1 if edge == p1 else -1)
            if floor == 0 or floors > 2:
                if roof == "flat":
                    h.box("Wall", (x - 0.14, top, out - 0.34), (x + 0.14, top + high, out - 0.06), BODY)
                else:
                    # Under the tiles the pillar is as high as the roof lets it.
                    h.round_post(x, out - 0.2, top, top + (high if floor < floors - 1 else storey - 0.12 - 0.5 * (out - z1)))
            if floor > 0:
                h.rail((p0, out - 0.05), (p1, out - 0.05), top, guard)
                ends = ((edge, out - 0.05), (edge, z1)) if edge == p1 else ((edge, z1), (edge, out - 0.05))
                h.rail(*ends, top, guard)
            elif h.any.random() < 0.6:
                s0, s1 = (p0 + 2.0, p1 - 0.35) if edge == p1 else (p0 + 2.0, p1)
                if s1 - s0 > 0.6:
                    h.rail((s0, out - 0.2), (s1, out - 0.2), top, "pillars", 0.6)
        top += storey
    for side, s in ((Side((x1, z1), (x1, z0), 0), 0.35), (Side((x0, z0), (x0, z1), 0), 0.5)):
        h.pipe(side, s, 0.0, top)
    if sheet and ground == "shops":
        for side in plan_sides(x0, x1, z0, z1, b, base):
            if side.out[2] > 0.9:
                h.sheet(side, 0.05, side.long - 0.05, storey - 0.72, 1.35, 0.38, sheet)
    if ground == "shops":
        front = Side((x0, z1 + (b[2] if b else 0)), (x1, z1 + (b[2] if b else 0)), 0)
        h.block(front, (0, front.long), (-0.6, base * 0.5), (0, 0.55), "Concrete", BODY)
    if bare:
        # Waiting for the next floor: pillars with their steel sticking out.
        for x in np.linspace(x0 + 0.15, x1 - 0.15, max(2, round(w / 3.2))):
            for z in np.linspace(z0 + 0.15, z1 - 0.15, max(2, round(d / 3.4))):
                tall = h.any.uniform(0.35, 1.3)
                h.box("Concrete", (x - 0.13, top, z - 0.13), (x + 0.13, top + tall, z + 0.13))
                for dx in (-0.08, 0.08):
                    for dz in (-0.08, 0.08):
                        end = (x + dx * h.any.uniform(0.5, 2.2), top + tall + h.any.uniform(0.5, 0.9), z + dz * h.any.uniform(0.5, 2.2))
                        h.tube("Joinery", [(x + dx, top + tall, z + dz), end], [0.009] * 2, 4, lambda k, n: (0.13, 0.055, 0.025))
    elif roof == "flat":
        outline = plan_sides(x0, x1, z0, z1, b, top)
        for side in outline:
            a, c = side.at(0, 0, -0.07), side.at(side.long, 0, -0.07)
            h.rail((a[0], a[2]), (c[0], c[2]), top, guard if side.out[2] > 0.9 and guard != "steel" else "solid", 0.85)
        if porch_at:
            h.rail((p0, out), (p1, out), top, guard, 0.85)
            h.rail(*(((edge, out), (edge, z1)) if edge == p1 else ((edge, z1), (edge, out))), top, guard, 0.85)
        # The little room at the top of the stairs, with the tank on it.
        sx = x0 + 1.5 if h.any.random() < 0.5 else x1 - 1.5
        room = plan_sides(sx - 1.35, sx + 1.35, z0 + 0.1, z0 + 3.0, None, top)
        for side in room:
            fill(h, side, 2.35, (0.8, 0.85) if side.out[2] > 0.9 else None, every=9, shade=False, wide=0.7)
        h.box("Wall", (sx - 1.6, top + 2.35, z0 - 0.15), (sx + 1.6, top + 2.49, z0 + 3.35), TRIM)
        h.tank(sx, top + 2.49, z0 + 1.3, blue=h.any.random() < 0.3)
        # A dish, and a line for the washing.
        dish = np.array([-sx * 0.5, top, z0 + 0.8])
        h.tube("Joinery", [dish, dish + [0, 1.3, 0]], [0.025] * 2, 6, lambda k, n: STEEL)
        way = unit(np.array([0.55, 0.75, 0.3]))
        h.tube("Joinery", [dish + [0, 1.35, 0] + way * u for u in (0, 0.03, 0.07, 0.12)], [0.05, 0.2, 0.31, 0.37], 18, lambda k, n: (0.4, 0.4, 0.38))
    else:
        h.hip(x0, x1, z0, z1, top, gable=(roof == "gable"))
        if b:
            h.hip(b[0], b[1], z1 - 2.6, z1 + b[2], top - 0.04, over=0.6, gable=True, turned=True)
            if porch_at:
                lean_to(h, p0 - (0.5 if edge == p0 else 0), p1 + (0.5 if edge == p1 else 0), z1, out + 0.6, top - 0.1)
    return h


def lean_to(h, x0, x1, z_wall, z_out, y):
    """A strip of tiles that slopes down from a wall."""
    drop = (z_out - z_wall) * 0.5
    h.tiles((x0, y - drop, z_out), (x1, y - drop, z_out), (x0, y, z_wall), (x1, y, z_wall))
    h.box("Joinery", (x0, y - drop - 0.14, z_out - 0.05), (x1, y - drop, z_out), h.wood)


def old_house(seed, w, d, front=2.0, sides=False, upper=False):
    """An old house with a tiled roof that comes down over a verandah with pillars."""
    h = House(seed)
    h.wood = WOODS[seed % 2]
    base, high = 0.55, 2.75
    x0, x1, z0, z1 = -w / 2, w / 2, -d / 2, d / 2 - front
    if sides:
        x0, x1 = x0 + 1.3, x1 - 1.3
    h.box("Wall", (-w / 2, -0.6, -d / 2), (w / 2, base - 0.06, d / 2), TRIM)
    h.box("Concrete", (-w / 2 - 0.04, base - 0.06, -d / 2 - 0.04), (w / 2 + 0.04, base, d / 2 + 0.04))
    for side in plan_sides(x0, x1, z0, z1, None, base):
        main = side.out[2] > 0.9
        fill(h, side, high, (side.long / 2 - 0.6, 1.2) if main else None, every=2.6, shade=False, wide=1.0, tall=1.25)
    n = max(3, round(w / 2.4) + 1)
    for k in range(n):
        h.round_post(-w / 2 + 0.25 + (w - 0.5) * k / (n - 1), d / 2 - 0.25, base, base + 2.35, 0.13)
    h.box("Joinery", (-w / 2, base + 2.35, d / 2 - 0.34), (w / 2, base + 2.53, d / 2 - 0.16), h.wood)
    h.steps(Side((-w / 2, d / 2), (w / 2, d / 2), 0), w / 2 - 0.9, 1.8, base)
    # A low wall to sit on between the pillars, left open at the steps.
    for a, c in ((-w / 2 + 0.25, -1.1), (1.1, w / 2 - 0.25)):
        h.box("Wall", (a, base, d / 2 - 0.42), (c, base + 0.42, d / 2 - 0.1), BODY)
        h.box("Joinery", (a, base + 0.42, d / 2 - 0.48), (c, base + 0.47, d / 2 - 0.04), (0.20, 0.03, 0.02))
    if not upper:
        h.hip(-w / 2, w / 2, -d / 2, d / 2, base + 2.6, over=0.75, pitch=0.62)
    else:
        # The lower roof runs round an upper floor that stands back.
        inset = 1.9
        lo, top = base + 2.45, base + 3.45
        ox, oz = w / 2 + 0.75, d / 2 + 0.75
        ix, iz = w / 2 - inset + 0.1, d / 2 - inset + 0.1
        corners_out = [(-ox, lo, oz), (ox, lo, oz), (ox, lo, -oz), (-ox, lo, -oz)]
        corners_in = [(-ix, top, iz), (ix, top, iz), (ix, top, -iz), (-ix, top, -iz)]
        for k in range(4):
            m = (k + 1) % 4
            h.tiles(corners_out[k], corners_out[m], corners_in[k], corners_in[m])
            h.cap(corners_out[k], corners_in[k])
        for side in plan_sides(-ix + 0.1, ix - 0.1, -iz + 0.1, iz - 0.1, None, top - 0.3):
            fill(h, side, 2.3, None, every=2.2, sill=0.75, tall=1.05, shade=False, wide=0.9)
        h.hip(-ix + 0.1, ix - 0.1, -iz + 0.1, iz - 0.1, top + 2.0, over=0.8, pitch=0.62)
    return h


def flats(seed, w, d, floors):
    """Flats with balconies in front of every other room, on pillars with room for cars under them."""
    h = House(seed)
    x0, x1, z0, z1, storey, top = -w / 2, w / 2, -d / 2, d / 2 - 1.3, 3.0, 2.7
    for x in np.linspace(x0 + 0.2, x1 - 0.2, 4):
        for z in np.linspace(z0 + 0.2, z1 - 0.2, 3):
            h.box("Wall", (x - 0.19, -0.6, z - 0.19), (x + 0.19, top, z + 0.19), TRIM)
    h.box("Concrete", (x0, -0.6, z0), (x1, 0.08, z1))
    for side in plan_sides(-1.6, 1.6, z0 + 1, z1 - 2.5, None, 0.08):
        fill(h, side, top - 0.08, (1.0, 1.1) if side.out[2] > 0.9 else None, every=9)
    h.box("Wall", (x0 - 0.1, top, z0 - 0.1), (x1 + 0.1, top + 0.18, z1 + 0.1), TRIM)
    top += 0.18
    bays = max(2, round(w / 4.2))
    for floor in range(floors):
        for side in plan_sides(x0, x1, z0, z1, None, top):
            if side.out[2] > 0.9:
                each, holes = side.long / bays, []
                for k in range(bays):
                    s = each * k
                    holes += [(s + 0.5, 0.0, 0.95, 2.15), (s + 1.8, 0.9, each - 2.3, 1.3)]
                h.wall(side, storey - 0.15, holes)
                for k in range(bays):
                    s = each * k
                    h.door(side, s + 0.5, 0.95, 2.15)
                    h.window(side, s + 1.8, 0.9, each - 2.3, 1.3, shade=False)
                    a, c = side.at(s + 0.2, 0), side.at(s + each - 0.2, 0)
                    h.box("Wall", (a[0], top - 0.13, z1), (c[0], top + 0.02, z1 + 1.25), TRIM)
                    style = ("solid", "steel", "holes")[seed % 3]
                    h.rail((a[0], z1 + 1.18), (c[0], z1 + 1.18), top, style)
                    h.rail((c[0], z1 + 1.18), (c[0], z1), top, style)
                    h.rail((a[0], z1), (a[0], z1 + 1.18), top, style)
                    if h.any.random() < 0.5:
                        # Washing on a line.
                        t = a[0] + 0.5
                        while t < c[0] - 0.7:
                            g = h.any.uniform(0.3, 0.6)
                            color = tuple(h.any.choice([0.05, 0.2, 0.42], 3) * 0.75 + 0.07)
                            h.box("Joinery", (t, top + 1.95 - h.any.uniform(0.5, 1.0), z1 + 0.9), (t + g, top + 1.95, z1 + 0.915), color)
                            t += g + h.any.uniform(0.03, 0.3)
                        h.tube("Joinery", [(a[0] + 0.2, top + 1.95, z1 + 0.91), (c[0] - 0.2, top + 1.95, z1 + 0.91)], [0.005] * 2, 4, lambda k, n: PVC)
                    if h.any.random() < 0.3:
                        h.cooler(side, s + each - 1.25, 2.28)
            else:
                fill(h, side, storey - 0.15, None, wide=1.3)
        h.box("Wall", (x0 - 0.06, top + storey - 0.15, z0 - 0.06), (x1 + 0.06, top + storey, z1 + 0.06), TRIM)
        top += storey
    for side in plan_sides(x0, x1, z0, z1, None, top):
        a, c = side.at(0, 0, -0.07), side.at(side.long, 0, -0.07)
        h.rail((a[0], a[2]), (c[0], c[2]), top, "solid", 1.0)
    for side in plan_sides(-1.6, 1.6, z0 + 1, z0 + 4, None, top):
        fill(h, side, 2.4, (1.0, 0.9) if side.out[2] > 0.9 else None, every=9, shade=False, wide=0.7)
    h.box("Wall", (-1.85, top + 2.4, z0 + 0.75), (1.85, top + 2.55, z0 + 4.25), TRIM)
    h.tank(-0.75, top + 2.55, z0 + 2.5)
    h.tank(0.85, top + 2.55, z0 + 2.5)
    for side, s in ((Side((x1, z1), (x1, z0), 0), 0.4), (Side((x1, z0), (x0, z0), 0), 1.0), (Side((x0, z0), (x0, z1), 0), 0.4)):
        h.pipe(side, s, 0.0, top)
    return h


GREY, RUST, BLUE = (0.33, 0.34, 0.35), (0.17, 0.075, 0.04), (0.06, 0.16, 0.28)
HOUSES = {
    "town_house_a": lambda: town_house("a", 11, 9.6, 9.5, 2, (0.0, 0.45, 1.7), "steel"),
    "town_house_b": lambda: town_house("b", 12, 8.4, 9.0, 2, (0.55, 1.0, 1.5), "holes"),
    "town_house_c": lambda: town_house("c", 13, 11.0, 10.0, 1, (0.0, 0.5, 1.9), "solid"),
    "town_house_d": lambda: town_house("d", 14, 10.5, 10.0, 2, (0.5, 1.0, 1.9), "pillars", roof="hip"),
    "town_house_e": lambda: town_house("e", 15, 9.0, 9.5, 3, (0.0, 0.5, 1.5), "solid"),
    "town_house_f": lambda: town_house("f", 16, 10.0, 10.5, 1, (0.5, 1.0, 1.9), "pillars", roof="gable"),
    "town_house_g": lambda: town_house("g", 27, 8.0, 9.0, 2, None, "solid", porch=False, bare=True, band=False),
    "town_house_h": lambda: town_house("h", 18, 8.6, 9.6, 2, None, "holes", porch=False),
    "town_shops_a": lambda: town_house("sa", 21, 9.6, 9.0, 2, None, "holes", ground="shops", base=0.25, sheet=GREY),
    "town_shops_b": lambda: town_house("sb", 22, 12.4, 9.0, 1, None, "solid", ground="shops", base=0.25, sheet=RUST),
    "town_shops_c": lambda: town_house("sc", 23, 7.0, 9.5, 3, None, "solid", ground="shops", base=0.25, sheet=BLUE),
    "town_shops_d": lambda: town_house("sd", 24, 5.6, 8.0, 2, None, "holes", ground="shops", base=0.25, sheet=GREY),
    "town_shops_e": lambda: town_house("se", 25, 6.2, 4.8, 1, None, "solid", ground="shops", base=0.25, sheet=RUST),
    "town_house_i": lambda: town_house("i", 19, 7.0, 8.0, 2, (0.0, 0.55, 1.4), "steel"),
    "town_old_a": lambda: old_house(31, 11.0, 9.5),
    "town_old_b": lambda: old_house(32, 12.5, 11.0, upper=True),
    "town_flats_a": lambda: flats(41, 13.0, 12.0, 4),
}


def main():
    names = sys.argv[1:] or list(HOUSES)
    index = MODELS / "index.json"
    listed = json.loads(index.read_text(encoding="utf-8"))
    models = listed.get("models", listed)
    for name in names:
        house = HOUSES[name]()
        house.save(name, PREVIEW)
        points = np.concatenate([np.concatenate(part[0]) for part in house.parts.values()])
        low, high, tris = points.min(0), points.max(0), sum(len(np.concatenate(part[3])) for part in house.parts.values())
        kb = (MODELS / f"{name}.glb").stat().st_size // 1024
        # The box for the map leaves out the foundation. It is as wide as the farthest point on either side of the middle.
        half = [round(float(max(-low[k], high[k])), 2) for k in (0, 2)]
        models[name] = {"size": [round(2 * half[0], 2), round(float(high[1] + 0.6), 2), round(2 * half[1], 2)], "source": "made by Tools/make_houses.py",
                        "licence": "made for this game", "tris": [tris, tris], "kb": [kb, kb], "below_ground": 0.6,
                        "box": [round(float(v), 2) for v in (low[0], low[2], high[0], high[2])]}
        print(f"{name}: {tris} triangles, {kb} KB, {models[name]['size']}")
    index.write_text(json.dumps(listed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
