"""Local metres, street facing down the negative Y axis."""

import sys
from pathlib import Path
from math import sin, cos, pi

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parents[1]))
from arch import Building, json

name = folder.name
b = Building(name, json.loads((folder / "site.json").read_text())["title"], name)
B, T, F = b.box, b.tube, b.face
for m, c in dict(
    white=0xEEEEF0,
    black=0x161923,
    iron=0x30363D,
    steel=0x989FA0,
    gray=0x767E83,
    cream=0xE1CDA6,
    wood=0x553A2F,
    green=0x43702E,
    leaf=0x739340,
    dark=0x233419,
    red=0xB33D40,
    blue=0x303D56,
    gold=0xD9A04A,
).items():
    b.mat(m, c, 0.36 if m == "steel" else 0.63)
b.mat("plaster", 0xC5C0B9, scan="cream_weathered", uv=5)
b.mat("lamp", 0xFFF4DA, emit=2)
b.mat("clear", 0x619399, 0.13, alpha=0.22)


def printface(c, m, p):
    if m not in b.mats:
        b.sign(m, f"sign_{name}_{m}.png")
    F(c, m, p, [(0, 0), (1, 0), (1, 1), (0, 1)])


def board(c, m, l, r, y, z, h):
    printface(c, m, [(l, y, z), (r, y, z), (r, y, h), (l, y, h)])


def loft(c, m, rows, n=12):
    # Rings of varying radii and centre, connected in order from bottom up
    prev = None
    for x, y, z, w, d in rows:
        ring = [
            (x + w * cos(i * 2 * pi / n), y + d * sin(i * 2 * pi / n), z)
            for i in range(n)
        ]
        if prev:
            for i in range(n):
                F(c, m, [prev[i - 1], prev[i], ring[i], ring[i - 1]])
        else:
            F(c, m, ring[::-1])
        prev = ring
    F(c, m, prev)


import bpy, random
from arch import TEX

face = F
b.mat("brick", 0xB6634E, scan="red_brickface", uv=1.52, tint=0xBDA489)
b.mat("stone", 0x948775, scan="monsoon_concrete", uv=3)
b.mat("chalk", 0xCDDDD4, scan="white_plaster", uv=3, tint=0xC2CFC3)
b.mat("tarp", 0x00367C)
b.mat("drum", 0x0662B3)
b.mat("turquoise", 0x309EA3)
b.mat("palm", 0x499047)
b.mat("pink", 0x912747)
b.mat("orange", 0xCE6720)
b.mat("blackout", 0x110E12)


def box(m, x, X, y, Y, z, Z, c="Shell"):
    B(c, m, x, X, y, Y, z, Z)


# Use the shared roof tile scan on a continuous underlayer; chipped ridges and laps catch the light.
roof = b.mat("terracotta", 0x754936, uv=2.4)
nodes = roof.node_tree.nodes
links = roof.node_tree.links
shader = nodes["Principled BSDF"]
for suffix, socket in [
    ("Color", "Base Color"),
    ("NormalGL", "Normal"),
    ("Roughness", "Roughness"),
]:
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(
        str(TEX / "roof" / ("RoofingTiles013A_" + suffix + ".jpg"))
    )
    if suffix != "Color":
        tex.image.colorspace_settings.name = "Non-Color"
    out = tex.outputs[0]
    if suffix == "NormalGL":
        bump = nodes.new("ShaderNodeNormalMap")
        links.new(out, bump.inputs["Color"])
        out = bump.outputs[0]
    links.new(out, shader.inputs[socket])


def tiles(a, c, y, d, z, h):
    n = round((c - a) / 0.199)
    rows = round(d / 0.291)
    face(
        "Tiles",
        "terracotta",
        [
            (a, y, z - 0.015),
            (c, y, z - 0.015),
            (c, y + d, z + h - 0.015),
            (a, y + d, z + h - 0.015),
        ],
    )
    for i in range(n):
        x = a + (c - a) * i / n
        w = (c - a) / n
        start = random.uniform(-0.072, 0.039)
        for j in range(rows):
            v = j / rows
            end = (j + 1) / rows

            def strip(t, lift, rag):
                return [
                    (x + w * u, y + d * t + rag, z + h * t + lift + rise)
                    for u, rise in [(0, 0), (0.19, 0.038), (0.41, 0.021), (1, 0)]
                ]

            lo = strip(v, 0.038, start if not j else -0.027)
            hi = strip(end, 0, 0)
            for idx in range(3):
                face(
                    "Tile laps",
                    "terracotta",
                    [lo[idx], lo[idx + 1], hi[idx + 1], hi[idx]],
                )
                face(
                    "Tile laps",
                    "wood",
                    [(u, v, r - 0.035) for u, v, r in lo[idx : idx + 2]]
                    + [lo[idx + 1], lo[idx]],
                )
    box("wood", a, c, y + 0.072, y + 0.76, z - 0.14, z)
    for i in range(round((c - a) / 0.54)):
        x = a + i * 0.54
        box("wood", x, x + 0.067, y + 0.039, y + 1.2, z - 0.211, z - 0.134, "Detail")


def pot(c, m, x, y, z, r, h):
    loft(
        c,
        m,
        [
            (x, y, z, r * 0.78, r * 0.78),
            (x, y, z + 0.1 * h, r * 0.89, r * 0.89),
            (x, y, z + 0.81 * h, r, r),
            (x, y, z + 0.94 * h, 0.88 * r, 0.88 * r),
            (x, y, z + h, r * 0.83, r * 0.83),
        ],
        10,
    )


def sheet(c, m, l, r, y, Y, z, h, n):
    for i in range(n):
        x = l + (r - l) * i / n
        X = x + (r - l) / n
        F(c, m, [(x, y, z), (X, y, z), (X, Y, h), (x, Y, h)])
        T("Ribs", m, [(x, y, z), (x, Y, h)], 0.018, 5)


def shutter(c, m, l, r, y, z, h):
    B(c, m, l, r, y, y + 0.06, z, h)
    for i in range(round((h - z) / 0.063)):
        B(
            "Shutter ribs",
            m,
            l,
            r,
            y - 0.023,
            y + 0.01,
            z + i * 0.063,
            z + i * 0.063 + 0.034,
        )


def cloth(c, m, x, X, y, z, h, drop):
    def p(i, j):
        t = i / 27
        return (
            x + (X - x) * t,
            y + 0.013 * sin(i * 2.3 + j * 0.23) + 0.021 * sin(j * 1.3 + i * 0.25),
            z + (h - z - drop * sin(pi * t)) * j / 9 + 0.013 * sin(i * 0.87 + j),
        )

    for i in range(27):
        for j in range(9):
            F(c, m, [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)])


d = json.loads((folder / "cameras.json").read_text())["dims"]
b.far.update(
    "Shell Tiles Brick Rail Nav Gold Pudi Canara Ananda Soumya Fruit Cover Shutter Door Glazing Wing Shade".split()
)
B("Shell", "plaster", -15.4, 8.93, 3.7, 10, 0.19, 5.51)
B("Shell", "blackout", -15.37, 8.93, 3.52, 3.71, 0.19, 3.18)
B("Shell", "stone", -15.52, 8.99, -0.91, 4, 0, 0.255)
B("Shell", "wood", -15.56, 9, -0.957, -0.89, 0.041, 0.249)
for i in range(62):
    B(
        "Curb",
        "stone" if i % 2 else "iron",
        -15.52 + i * 0.395,
        -15.13 + i * 0.395,
        -1.11,
        -0.92,
        0,
        0.228,
    )
B("Shell", "stone", -15.5, 8.93, 0.79, 3.7, 2.88, 3.02)
for x in [-15.4, 8.82]:
    B("Shell", "stone", x, x + 0.122, 0.99, 3.76, 0.2, 5.45)
# Pitched roof and later corrugated repair
tiles(-15.65, 1.84, 1.07, 3.8, 5.44, 2.28)
sheet("Tiles", "wood", 1.83, 9.47, 1.025, 4.875, 5.761, 7.72, 35)
B("Shell", "stone", 1.77, 8.94, 1.36, 2.14, 5.16, 5.42)
F(
    "Tiles",
    "terracotta",
    [
        (-15.65, 4.86, 7.71),
        (-15.65, 9.96, 5.36),
        (9.31, 9.96, 5.36),
        (9.31, 4.86, 7.71),
    ],
)
for x in [-15.53, 8.927]:
    F("Shell", "stone", [(x, 1.389, 5.24), (x, 4.867, 7.697), (x, 9.977, 5.34)])
# Setback concrete work above the old tiled shops
B("Wing", "chalk", -20.14, -4.28, 7.88, 10.06, 0, 10.05)
B("Wing", "stone", -20.27, -4.21, 7.775, 10.13, 10.02, 10.16)
for i in range(6):
    x = -19.88 + i * 3.024
    B("Wing", "stone", x, x + 0.136, 7.81, 7.88, 5.65, 10.19)
    for j in range(4):
        T(
            "Starters",
            "iron",
            [
                (x + j * 0.043, 7.86, 10.11),
                (x + j * 0.047, 7.86, 10.78 + random.random() * 0.16),
            ],
            0.012,
            5,
        )
    for j in range(18):
        X = x + random.uniform(-0.29, 0.29)
        T(
            "Streaks",
            "gray",
            [(X, 7.79, 10.071), (X + 0.019, 7.79, 9.99 - random.random() ** 2 * 0.79)],
            0.005,
            4,
        )
# Pierced cement balustrade. Staggered medallions form the openings
B("Wing", "blackout", -15.37, -6, 2.61, 3.72, 2.99, 5.7)
for x in [-15.29, -13.74, -12.19, -10.64, -9.09, -7.54, -5.99]:
    B("Rail", "plaster", x, x + 0.092, 0.56, 0.72, 3.648, 4.418)
    B("Wing", "wood", x, x + 0.104, 0.886, 1.215, 4.4, 5.56)
for z in [3.65, 4.338]:
    B("Rail", "plaster", -15.28, -5.95, 0.54, 0.75, z, z + 0.082)
for i in range(74):
    for j in range(5):
        x = -15.16 + i * 0.124
        z = 3.785 + 0.126 * j
        b.ring("Piercing", "plaster", x, z, 0.045, 0.034, 0.603, 0.71, 6)
for i in range(7):
    x = -15.32 + 1.352 * i
    B("Wing", "wood", x, x + 0.813, 2.531, 2.616, 3.38, 5.26)
    B("Wing", "iron", x + 0.063, x + 0.747, 2.52, 2.55, 3.607, 5.202)
# Real brick arches and recessed windows
B("Brick", "brick", -0.117, 8.93, 1.606, 3.724, 2.91, 5.28)
B("Wing", "brick", -5.995, -0.122, 1.608, 3.73, 2.931, 5.42)
for i, x in enumerate([-4.97, -3.56, 1.068, 2.456, 3.8, 5.146, 6.49, 7.845]):
    m = "blackout" if i > 3 else "iron"
    B("Glazing", m, x - 0.382, x + 0.382, 1.558, 1.613, 3.385, 4.404)
    if i >= 2:
        for j in range(14):
            a = j * pi / 14
            A = (j + 1) * pi / 14

            def pt(t, r, h):
                return (x + r * cos(t), 1.473, 4.402 + h * sin(t))

            F(
                "Glazing",
                m,
                [(x, 1.473, 4.401), pt(a, 0.382, 0.107), pt(A, 0.382, 0.107)],
            )
            F(
                "Arch",
                "brick",
                [
                    pt(a, 0.384, 0.11),
                    pt(a, 0.557, 0.32),
                    pt(A, 0.557, 0.32),
                    pt(A, 0.384, 0.11),
                ],
            )
            T("Arch", "gray", [pt(a, 0.384, 0.11), pt(a, 0.557, 0.32)], 0.004, 4)
    for j in range(7):
        X = x - 0.313 + j * 0.102
        T(
            "Bars",
            "black" if i > 3 else "steel",
            [(X, 1.512, 3.387), (X, 1.512, 4.409)],
            0.008,
            5,
        )
    for z in [3.471, 3.78, 4.123, 4.389]:
        B("Bars", "iron", x - 0.373, x + 0.374, 1.51, 1.528, z, z + 0.019)
    if i in (2, 3):
        B(
            "Glazing",
            "blackout",
            x - 0.33 if i == 3 else x - 0.109,
            x + 0.361,
            1.486,
            1.521,
            3.386,
            4.369,
        )
B("Wing", "chalk", -2.98, -0.164, 1.483, 1.61, 3.56, 5.278)
b.ring("Wing", "stone", -1.58, 3.245, 1.526, 0.23, 1.309, 1.487, 24, 0.719, 2.421)
sheet("Shade", "stone", -15.51, -6.04, -0.408, 0.725, 3.124, 3.673, 42)
sheet("Shade", "iron", -15.44, -14.91, -0.521, 0.691, 3.155, 3.719, 4)
sheet("Shade", "wood", 0.02, 8.98, -0.143, 1.548, 2.376, 3.052, 72)
B("Shade", "iron", 0.04, 8.944, -0.106, 0.51, 2.273, 2.369)
for i in range(14):
    x = 0.067 + i * 0.651
    T(
        "Braces",
        "iron",
        [(x, 0.934, 2.035), (x, -0.118, 2.39), (x, 1.534, 2.924)],
        0.021,
        5,
    )
# Roof tarpaulins, guttering and drainpipes
cloth("Shade", "tarp", -6.945, -6.122, 0.471, 4.142, 5.427, 0.17)
sheet("Shade", "tarp", -9.531, -8.53, -0.571, 0.714, 3.611, 4.039, 6)
sheet("Shade", "white", -8.53, -6.31, -0.556, 0.72, 3.556, 4.004, 9)
sheet("Shade", "turquoise", -7.14, -6.11, -0.578, 0.734, 3.568, 4.047, 8)
T(
    "Pipe",
    "white",
    [(-11.973, 0.827, 5.437), (-5.992, 0.827, 5.437), (-5.974, 1.02, 4.984)],
    0.052,
)
T(
    "Pipe",
    "steel",
    [(0.061, -0.755, 0.237), (0.061, -0.755, 4.817), (0.06, 1.36, 5.478)],
    0.05,
)
T(
    "Pipe",
    "white",
    [
        (0.063, -0.76, 4.416),
        (0.066, -0.932, 3.724),
        (0.239, -0.945, 3.425),
        (0.239, -0.955, 2.131),
        (-0.119, -0.957, 2.131),
    ],
    0.033,
)
T("Pipe", "white", [(8.844, 0.75, 2.668), (8.855, -0.22, 2.043)], 0.046)
# Boards are attached to projecting box frames or narrow brackets
for k in ["Canara", "Pudi", "Gold", "Nav", "Ananda", "Soumya", "Fruit"]:
    l = d[k + "l"]
    r = {"Nav": 0, "Gold": d["Navl"]}.get(k, d.get(k + "r"))
    z = d[k + "b"]
    h = d[k + "h"]
    y = d[k + "y"]
    B("Cabinet", "iron", l, r, y, y + 0.067, z, h)
    board(k, k, l, r, y, z, h)
    for x in [l + 0.12, r - 0.12]:
        T("Braces", "iron", [(x, y + 0.04, h - 0.06), (x, 1.674, h - 0.12)], 0.021, 5)
    if k in ("Nav", "Gold"):
        B("Shell", "wood", l, r, y + 0.044, 1.616, z, h)
        for i in range(4):
            B(
                "Downlight",
                "lamp",
                l + 0.328 + 0.705 * i,
                l + 0.406 + 0.705 * i,
                y + 0.231,
                y + 0.31,
                z - 0.013,
                z,
            )
B("Shell", "turquoise", -2.986, 0.007, -0.927, 1.34, 3.903, 4.057)
# Shop bays
for x, m in [
    (-15.3, "pink"),
    (-13.964, "pink"),
    (-12.18, "pink"),
    (-9.42, "iron"),
    (-6.19, "black"),
    (-3.032, "stone"),
    (0.046, "iron"),
    (3.34, "wood"),
    (6.239, "iron"),
]:
    B("Shell", m, x, x + 0.164, 0.81, 1.371, 0.235, 3.117)
shutter("Shutter", "iron", -2.737, -0.071, 0.844, 0.244, 2.729)
shutter("Glazing", "iron", -15.17, -14.03, 0.91, 0.261, 2.964)
B("Shop", "plaster", -13.81, -12.164, 0.94, 1.127, 0.267, 3.019)
B("Shop", "stone", -12.014, -9.411, 2.619, 2.743, 0.274, 3.009)
B("Shop", "wood", -11.897, -9.57, 1.52, 2.113, 0.241, 1.305)
board("Shop", "Counter", -11.879, -9.589, 1.517, 0.59, 1.296)
for i in range(8):
    pot(
        "Juice",
        ["red", "gold", "white"][i % 3],
        -10.45 + 0.082 * i,
        1.63,
        1.302,
        0.032,
        0.145,
    )
T("Fan", "iron", [(-10.74, 1.56, 3.08), (-10.74, 1.56, 2.48)], 0.022)
for i in range(3):
    a = i * 2 * pi / 3
    T(
        "Fan",
        "iron",
        [(-10.74, 1.56, 2.48), (-10.74 + 0.471 * cos(a), 1.56 + 0.471 * sin(a), 2.466)],
        0.039,
        5,
    )
# Gold shop glazing, door frame and raised monogram
b.glazing(
    "Glazing",
    "wood",
    "clear",
    -6.056,
    -2.962,
    0.245,
    2.549,
    1.09,
    [-5.3, -4.399],
    [0.794],
    0.072,
    0.11,
)
b.glazing(
    "Door",
    "cream",
    "clear",
    -5.304,
    -4.394,
    0.258,
    2.451,
    1.024,
    1,
    [0.82],
    0.057,
    0.082,
)
b.ring("Monogram", "gold", -5.646, 1.28, 0.141, 0.014, 1.041, 1.071, 22)
b.text(
    "Monogram",
    "gold",
    "Puthiyapura Gold",
    -4.268,
    -3.166,
    1.17,
    1.283,
    1.033,
    0.013,
    "Liberation Serif",
)
# The torn grey banner shop carries brooms, rolls, buckets and hanging rainwear
for j in range(8):
    x = -8.964 + j * 0.327
    T(
        "Hangers",
        "steel",
        [(x, 0.761, 2.813), (x, 0.761, 1.626 + 0.27 * (j % 3))],
        0.009,
    )
    if j < 4:
        T("Hangers", "wood", [(x, 0.75, 0.382), (x, 0.75, 2.101)], 0.013)
        pot("Hangers", ["green", "blue", "pink", "gold"][j], x, 0.75, 0.384, 0.1, 0.21)
    else:
        pot("Hangers", "white", x, 0.75, 1.763 + 0.23 * (j % 3), 0.097, 0.213)
cloth("Raincoat", "gold", -6.84, -6.534, 0.638, 1.23, 2.586, 0.135)
for i in range(8):
    x = -8.887 + i * 0.338
    for j in range(i % 4 + 1):
        pot(
            "Buckets",
            ["red", "dark", "gray", "palm"][i % 4],
            x,
            0.616,
            0.257 + 0.129 * j,
            0.153,
            0.21,
        )
for i in range(4):
    x = -3.052 + i * 0.422
    pot(
        "Barrels" if i < 2 else "Pails",
        ["drum", "drum", "black", "steel"][i],
        x,
        0.23,
        0.264,
        0.205,
        0.888 - i * 0.113,
    )
b.ring("Basket", "orange", -1.62, 1.101, 0.273, 0.034, 0.126, 0.164, 28)
for i in range(15):
    a = i * pi / 7.5
    T(
        "Basket",
        "orange",
        [
            (-1.62, 0.132, 1.1),
            (-1.62 + 0.276 * cos(a), 0.137, 1.1 + 0.276 * sin(a)),
        ],
        0.011,
        5,
    )
for i in range(1, 4):
    b.ring("Basket", "orange", -1.62, 1.1, 0.068 * i, 0.014, 0.136, 0.161, 21)
# Apothecary
for j in range(5):
    z = 0.586 + j * 0.316
    B("Pharmacy", "wood", 0.329, 3.37, 2.394, 2.865, z, z + 0.041)
    for i in range(19):
        x = 0.482 + i * 0.14
        B(
            "Remedies",
            ["cream", "wood", "iron", "red"][i % 4],
            x,
            x + 0.094,
            2.436,
            2.55,
            z + 0.041,
            z + 0.191,
        )
B("Pharmacy", "wood", 0.626, 2.769, 1.673, 2.101, 0.239, 1.1)
# Suspended blue cover and exposed strips of stock above
cloth("Cover", "tarp", 3.334, 6.221, 0.205, 0.287, 2.227, 0.38)
for i in range(17):
    x = 3.462 + i * 0.158
    T("Packet cords", "black", [(x, 0.53, 1.352), (x, 0.53, 2.414)], 0.006, 4)
    for j in range(4):
        B(
            "Stock",
            ["green", "wood", "red", "cream"][i % 4],
            x,
            x + 0.104,
            0.521,
            0.548,
            1.485 + 0.186 * j,
            1.65 + 0.186 * j,
        )
# Fruit stall. Slatted crates with citrus, melons and suspended bunches
for i in range(5):
    x = 6.964 + 0.419 * i
    for j in range(3 if i < 4 else 1):
        y = 0.142 + 0.32 * j
        z = 0.282 + 0.316 * j
        m = ["wood", "gold", "green", "wood", "dark"][i]
        B("Crates", m, x, x + 0.409, y, y + 0.389, z, z + 0.21)
        for k in range(7):
            B(
                "Slats",
                "wood",
                x + 0.062 * k,
                x + 0.062 * k + 0.013,
                y - 0.016,
                y,
                z,
                z + 0.217,
            )
        for k in range(4):
            for t in range(3):
                X = x + 0.057 + k * 0.097
                Y = y + 0.061 + t * 0.109
                Z = z + 0.252 + random.random() * 0.039
                loft(
                    "Oranges",
                    ["gold", "orange", "palm", "cream"][(i + j) % 4],
                    [
                        (X, Y, Z - 0.05, 0.02, 0.019),
                        (X, Y, Z, 0.052, 0.052),
                        (X, Y, Z + 0.051, 0.017, 0.017),
                    ],
                    7,
                )
for x in [7.26, 7.81, 8.425]:
    T("Bunch", "wood", [(x, 0.761, 2.358), (x, 0.762, 1.61)], 0.014)
    for j in range(8):
        pot(
            "Bunch",
            "gold",
            x + 0.068 * sin(3 * j),
            0.73 + 0.032 * cos(j),
            1.54 + 0.063 * j,
            0.044,
            0.123,
        )

# The cropped household-goods bay continues outside the photograph.
B("Shell", "stone", -18.64, -15.44, -0.91, 4.1, 0, 0.248)
B("Shell", "iron", -18.62, -15.39, 1.91, 8.04, 0.24, 5.35)
B("Shell", "gray", -18.61, -15.38, 0.82, 1.94, 3.106, 5.362)
B("Shell", "blackout", -18.64, -15.41, 1.89, 1.94, 0.23, 3.116)
B("Shell", "gray", -18.6, -18.44, 0.2, 1.921, 0.24, 3.16)
B("Glazing", "black", -16.45, -15.79, 0.782, 0.847, 4.099, 4.978)
for i in range(8):
    x = -16.449 + 0.092 * i
    B("Bars", "gray", x, x + 0.03, 0.751, 0.796, 4.094, 4.979)
tiles(-18.72, -15.65, 1.07, 3.8, 5.44, 2.28)
cloth("Shade", "tarp", -18.67, -15.692, 0.961, 5.37, 6.163, 0.153)
sheet("Shade", "wood", -18.66, -15.34, -0.238, 1.25, 3.1, 3.51, 23)
B("Shade", "iron", -18.616, -15.83, -0.232, 0.36, 3.366, 4.587)
board("Shade", "Home", -18.61, -15.83, -0.246, 3.38, 4.562)
for i in range(10):
    x = -18.342 + i * 0.261
    T("Baskets", "iron", [(x, 0.124, 3.284), (x, 0.124, 2.591)], 0.008)
    pot(
        "Baskets",
        ["red", "gold", "white", "green"][i % 4],
        x,
        0.113,
        2.484 + 0.155 * sin(i),
        0.131,
        0.162,
    )
for i in range(8):
    x = -17.889 + i * 0.506
    pot("Pots", "drum" if i > 4 else "iron", x, 0.19, 0.255, 0.24, 0.958)
    for j in range(3):
        pot(
            "Pots",
            ["white", "steel", "wood", "red"][int(i + j / 2) % 4],
            x,
            0.19,
            1.213 + 0.225 * j,
            0.195,
            0.232,
        )
# Break up the old roof ridges, add the patched soffit and cable cleats
for i in range(160):
    x = random.uniform(-15.3, 1.81)
    y = random.uniform(1.13, 4.73)
    z = 5.486 + (y - 1.07) * 0.6
    T("Tile chips", "wood", [(x, y, z), (x + 0.146, y, z + 0.012)], 0.026, 5)
for i in range(32):
    x = -15.319 + i * 0.186
    T("Shade ribs", "stone", [(x, -0.425, 3.122), (x, 0.711, 3.716)], 0.045, 5)
B("Shade", "wood", -15.478, -9.272, -0.419, 0.845, 2.998, 3.114)
for i in range(6):
    x = -15.337 + i * 1.527
    T(
        "Brackets",
        "iron",
        [(x, 0.66, 3.69), (x, 0.83, 4.377), (x, 0.46, 4.498), (x, 0.62, 5.444)],
        0.016,
    )
T(
    "Wire",
    "black",
    [
        (-15.44, 0.43, 4.61),
        (-10.14, 0.43, 4.36),
        (-6.04, 0.43, 4.641),
        (-4.22, 0.61, 4.52),
    ],
    0.007,
)
T(
    "Drain",
    "plaster",
    [(-12.573, -0.18, 3.517), (-11.38, -0.09, 3.355), (-10.486, 0.34, 3.701)],
    0.034,
)
for j in range(3):
    x = -8.873 + j * 0.239
    pot("Mops", ["green", "cream", "gold"][j], x, 0.681, 1.61, 0.064, 0.126)
for i in range(9):
    x = -6.298 - 0.122 * i
    T(
        "Mats",
        "red" if i % 2 else "dark",
        [(x, 0.588, 0.255), (x - 0.13, 0.676, 0.925 + 0.592 * sin(i * 0.318))],
        0.063,
    )
B("Apothecary", "iron", 0.63, 1.581, 0.232, 0.316, 2.023, 2.318)
b.text(
    "Apothecary",
    "steel",
    "ANANDA",
    0.707,
    1.517,
    2.117,
    2.228,
    0.227,
    0.009,
    "Helvetica",
)
T("Flag", "white", [(0, -0.934, 2.315), (0.03, -0.951, 2.967)], 0.015)
F(
    "Flag",
    "green",
    [(0.024, -0.965, 2.951), (-0.488, -0.993, 2.548), (0.007, -0.98, 2.51)],
)
B("Scale", "steel", 7.964, 8.312, 0.651, 1.091, 1.175, 1.23)
T("Scale", "iron", [(8.14, 0.874, 1.196), (8.14, 0.874, 1.761)], 0.027)
B("Scale", "gray", 8.035, 8.257, 0.832, 0.922, 1.675, 1.824)
B("Scale", "black", 8.071, 8.217, 0.825, 0.836, 1.705, 1.784)
for i in range(11):
    for j in range(2):
        x = 7.135 + i * 0.084
        pot(
            "Limes",
            "green" if i > 5 else "orange",
            x,
            0.823,
            1.191 + j * 0.092,
            0.046,
            0.095,
        )
for i in range(4):
    x = 8.707 + i * 0.114
    pot("Melons", "cream", x, 0.224, 0.509, 0.098, 0.16)
b.finish(0)
