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
    wood=0x986045,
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
b.mat("brick", 0xB6634E, scan="red_brickface", uv=2)
b.mat("stone", 0x948775, scan="monsoon_concrete", uv=3)
b.mat("chalk", 0xCDDDD4, scan="white_plaster", uv=3)
b.mat("tarp", 0x0646AA)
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
            y + 0.046 * sin(i * 2.3 + j * 0.23) + 0.055 * sin(j * 1.3 + i * 0.25),
            z + (h - z - drop * sin(pi * t)) * j / 9 + 0.021 * sin(i * 0.87 + j),
        )

    for i in range(27):
        for j in range(9):
            F(c, m, [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)])


# Tiled row beside the ATM. Two lower ridges step down toward the lane.
b.mat("lime", 0xC8C9A3, scan="cream_weathered", uv=3)
b.mat("aqua", 0x38626C)
b.mat("peach", 0xA6572D)
b.mat("chalkblue", 0xD6E2D7)
b.mat("lilac", 0x9284A3)
b.mat("chili", 0xFF5718)
b.mat("sari", 0xBB225E)
b.mat("sack", 0xBB9A71)
L, R = -6.29, 7.10
box("stone", L, R, -1.02, 7, 0, 0.24)
box("brick", L, R, -1.03, 1, 0.235, 0.265)
for i in range(38):
    x = L + i * 0.35
    box("gray" if i % 2 else "plaster", x, x + 0.34, -1.036, -1.027, 0.02, 0.21, "Curb")
box("stone", L, R, 2.77, 6.86, 0.24, 4.28)
box("blackout", L, R, 2.56, 2.8, 0.245, 2.67)
box("plaster", L, 3.46, 0.54, 2.78, 2.6, 4.44)
box("lime", 3.46, R, 0.54, 2.79, 2.56, 4.46)
for x in [L, -5.49, -2.48, 0.24, 3.13, 6.94]:
    box("stone", x, x + 0.16, 0.14, 2.74, 0.25, 2.69)
for l, r, z, H in [
    (L - 0.04, -5.05, 4.34, 1.83),
    (-5.05, -3.32, 4.24, 1.62),
    (-3.32, 7.04, 4.191, 1.797),
]:
    tiles(l, r, -0.48, 2.78, z, H)
    F("Tiles", "terracotta", [(l, 2.3, z + H), (r, 2.3, z + H), (r, 7, z), (l, 7, z)])
for i in range(97):
    x = random.uniform(L, R - 0.15)
    v = random.uniform(3.69, 4.26)
    F(
        "Streaks",
        random.choice(["gray", "stone", "plaster"]),
        [(x, 0.532, 4.38), (x + 0.008, 0.532, v), (x + 0.095, 0.532, 4.28)],
    )
for i, x in enumerate([-5.93, -4.68, -3, -1.41, -0.16, 1.09, 2.24, 4.11, 5.37]):
    c = "Bars" if 3 <= i <= 6 else "Casements"
    z = 3.09 if 2 <= i < 7 else 3.26
    w0 = 0.68 if i < 7 else 0.58
    box("wood", x - 0.06, x + w0 + 0.05, 0.469, 0.56, z - 0.032, z + 1)
    B(c, "black" if i not in (4, 5, 6) else "aqua", x, x + w0, 0.44, 0.47, z, z + 0.95)
    for j in range(7):
        u = x + 0.04 + j * (w0 - 0.075) / 6
        B(c, "iron", u, u + 0.021, 0.403, 0.44, z, z + 0.97)
    box("gray", x - 0.035, x + w0 + 0.04, 0.384, 0.427, z + 0.45, z + 0.48, "Stiles")
    box("stone", x - 0.061, x + w0 + 0.09, 0.36, 0.56, z - 0.085, z)
sheet("Roof", "plaster", L - 0.08, -4.33, -1.49, 0.65, 2.45, 3.19, 16)
sheet("Tin", "drum", -4.34, -0.95, -1.38, 0.57, 2.39, 3.05, 28)
sheet("Rust", "peach", -1.93, 1.1, -1.38, 0.49, 2.53, 3, 23)
sheet("Canopy", "peach", 1.1, 3.45, -1.38, 0.49, 2.432, 2.85, 19)
for i in [-4.3, -2.2, 0.31, 3.13]:
    T("Arm", "iron", [(i, 0.33, 2.11), (i, -1.26, 2.49), (i, 0.36, 2.94)], 0.027)
box("white", 0.17, 0.47, -0.16, 0.12, 0.26, 2.64, "Pillar")
box("iron", 0.51, 3.17, -0.14, 0.01, 2.16, 2.64)
shutter("Steel", "blue", 0.51, 3.16, -0.21, 2.15, 2.56)
B("Glass", "black", 0.59, 3.11, 0.06, 0.12, 0.33, 2.16)
for x in [0.63, 1.08, 1.54, 2.93]:
    box("iron", x, x + 0.038, -0.021, 0.069, 0.32, 2.18)
for i in range(6):
    for j in range(4):
        u = 1.61 + i * 0.213
        box(
            random.choice(["iron", "blue", "gray", "black"]),
            u,
            u + 0.19,
            0.021,
            0.055,
            0.88 + j * 0.29,
            1.14 + j * 0.29,
            "Stock",
        )
box("white", 0.67, 0.98, 0.01, 0.058, 0.33, 1.72)
box("iron", 0.58, 3.18, -0.28, 0.13, 0.27, 0.79)
B("Board", "chalkblue", 0, 3.251, -1.01, -0.77, 2.532, 3.31)
b.text(
    "Madeena",
    "red",
    "MADEENA GULF TECH",
    0.048,
    3.12,
    2.923,
    3.136,
    -1.019,
    0.051,
    "Helvetica",
)
box("iron", 1.119, 3.126, -1.039, -1.017, 2.69, 2.84)
b.text(
    "Small",
    "white",
    "WHOLESALE & RETAIL",
    1.129,
    3.115,
    2.711,
    2.84,
    -1.044,
    0.018,
    "Helvetica",
)
T("Gutter", "white", [(3.32, -1.28, 2.547), (3.32, -1.92, 2.263)], 0.047)
# The lettering on the adjacent board has broken away in places.
B("Fashion", "plaster", 3.346, 7.18, -0.82, -0.68, 2.486, 3.277)
b.ring("Emblem", "peach", 3.82, 2.89, 0.245, 0.145, -0.934, -0.82, 32)
for u in [-1, 1]:
    T(
        "Emblem",
        "cream",
        [
            (3.82, -0.956, 2.75),
            (3.82 + u * 0.18, -0.956, 3.016),
            (3.82 + u * 0.091, -0.956, 2.923),
            (3.82, -0.956, 2.86),
        ],
        0.027,
    )
b.text("Relief", "peach", "Siz", 4.28, 5.034, 2.72, 3.114, -0.827, 0.103, "Arial Black")
# Only the surviving orange strokes are readable beyond the first three letters.
for pts in [
    [(5.06, 3.045), (5.36, 3.05), (5.13, 2.763), (5.36, 2.76)],
    [(5.49, 3.13), (5.49, 2.742)],
    [(5.68, 3.018), (5.68, 2.748)],
    [(5.85, 2.757), (5.85, 3.03), (6.04, 3.03), (6.095, 2.999), (6.12, 2.743)],
    [
        (6.48, 3.04),
        (6.22, 3.04),
        (6.205, 2.811),
        (6.48, 2.811),
        (6.48, 3.04),
        (6.48, 2.661),
        (6.24, 2.621),
    ],
    [(6.77, 2.76), (6.78, 3.029), (6.951, 3.029), (6.965, 2.76)],
]:
    T("Relief", "peach", [(x, -0.891, z) for x, z in pts], 0.057, 6)
for x in [5.24, 5.48, 5.79, 6.31, 6.43]:
    box("wood", x, x + 0.07, -0.949, -0.94, 2.952, 2.98, "Wear")
for i in range(5):
    x = -5.24 + 0.56 * i
    for j in range(3):
        pot(
            "Pitchers",
            random.choice(["turquoise", "blue", "drum", "plaster"]),
            x,
            0.27,
            0.26 + 0.263 * j,
            0.183,
            0.29,
        )
box("cream", -0.54, 0.12, 0.26, 0.34, 1.67, 2.201)
for i in range(4):
    box(
        "wood", -0.51, 0.1, 0.218, 0.28, 1.72 + 0.127 * i, 1.776 + 0.127 * i, "Sundries"
    )
for i in range(7):
    x = -6.28 + i * 1.96
    T(
        "Overhead wires",
        "iron",
        [(x, -1.35, 3.52), (x + 0.98, -1.37, 3.49), (x + 1.96, -1.35, 3.52)],
        0.009,
    )
for x in [-4.18, -3.81, -3.43]:
    box("gray", x, x + 0.061, -0.16, 0.13, 0.27, 2.28, "Rails")
for x in [-2.17, -1.61, -1.04]:
    for j in range(4):
        z = 0.29 + j * 0.124
        box("green", x, x + 0.4, -0.71, -0.56, z, z + 0.09, "Baskets")
T("Rack", "iron", [(3.28, -0.38, 2.51), (7, -0.38, 2.51)], 0.032)


def garment(x, z, length, c, m):
    T(
        "Hooks",
        "steel",
        [(x - 0.155, -0.393, z - 0.11), (x, -0.393, z), (x + 0.151, -0.393, z - 0.11)],
        0.009,
        5,
    )

    def p(i, j):
        a = 2 * pi * i / 14
        r = (0.126 + 0.024 * cos(5 * a + j * 0.22) + 0.025 * sin(j * 0.93)) * (
            0.68 if j == 7 else 1
        )
        return (
            x + r * cos(a) + 0.036 * sin(j * 0.51 + x),
            -0.405 + 0.74 * r * sin(a),
            z - length + j * (length - 0.06) / 7 + 0.019 * cos(3 * a),
        )

    for i in range(14):
        for j in range(7):
            F(c, m, [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)])
    for k in [-1, 1]:
        T(
            c,
            m,
            [(x + 0.093 * k, -0.41, z - 0.155), (x + 0.17 * k, -0.41, z - 0.41)],
            0.05,
            6,
        )


for i, m in enumerate(
    [
        "sari",
        "orange",
        "pink",
        "turquoise",
        "lilac",
        "lilac",
        "black",
        "gray",
        "blue",
        "black",
        "chili",
        "iron",
        "black",
        "denim",
    ]
):
    garment(
        3.34 + 0.251 * i,
        2.464,
        [
            1.82,
            1.3,
            1.22,
            1.17,
            0.67,
            0.67,
            0.87,
            0.79,
            0.59,
            0.76,
            1.15,
            1.07,
            0.62,
            1.16,
        ][i],
        "Dress" if i < 4 else "Stock",
        "blue" if m == "denim" else m,
    )
for x in [3.7, 5.4]:
    T(
        "Rack",
        "gray",
        [
            (x, -0.51, 0.26),
            (x, -0.51, 1.11),
            (x + 1.01, -0.51, 1.11),
            (x + 1.01, -0.51, 0.26),
        ],
        0.021,
    )
    for i in range(6):
        garment(
            x + i * 0.176,
            1.09,
            0.62,
            "Lower",
            random.choice(["blue", "iron", "cream", "pink", "wood"]),
        )
# Household goods below the stepped roofs, produce under the rust awning
for i in range(10):
    x = -4.76 + 0.24 * i
    pot(
        "Buckets",
        random.choice(["drum", "turquoise", "red", "orange", "green"]),
        x,
        -0.21,
        1.97 + 0.15 * sin(i),
        0.145,
        0.294,
    )
    T(
        "Handles",
        "iron",
        [(x - 0.119, -0.21, 2.23), (x, -0.21, 2.52), (x + 0.12, -0.21, 2.23)],
        0.009,
    )
for i in range(8):
    x = -4.92 + i * 0.315
    for j in range(1 + i % 3):
        pot("Tubs", "drum" if j % 2 else "aqua", x, -0.38, 0.25 + 0.19 * j, 0.17, 0.25)
for x in [-2.12, -1.51, -0.83]:
    loft(
        "Sacks",
        "sack",
        [
            (x, -0.39, 0.27, 0.19, 0.208),
            (x, -0.39, 0.44, 0.26, 0.249),
            (x, -0.39, 0.77, 0.18, 0.19),
            (x, -0.39, 0.82, 0.16, 0.14),
        ],
    )
    for j in range(21):
        theta = j * 2.4
        pot(
            "Produce",
            "cream",
            x + 0.125 * cos(theta),
            -0.39 + 0.125 * sin(theta),
            0.801 + 0.019 * cos(j),
            0.047,
            0.089,
        )
for i in range(12):
    x = -2.14 + 0.16 * i
    for j in range(2):
        loft(
            "Bottles",
            "green",
            [
                (x, 0.02, 0.84 + j * 0.223 + v, r, r)
                for v, r in [(0, 0.068), (0.126, 0.069), (0.176, 0.031), (0.219, 0.03)]
            ],
            8,
        )
box("wood", -2.35, -0.173, -0.163, 0.5, 0.37, 0.839)
for x in [-2.14, -0.31]:
    T("String", "wood", [(x, -0.4, 2.42), (x, -0.4, 1.68)], 0.01)
    for i in range(12):
        a = i * 2.4
        T(
            "Plantains",
            "leaf" if x < -1 else "gold",
            [
                (x, -0.4, 1.7 + 0.024 * i),
                (x + 0.139 * cos(a), -0.4 + 0.119 * sin(a), 1.61 + 0.024 * i),
                (x + 0.161 * cos(a), -0.4 + 0.15 * sin(a), 1.53 + 0.024 * i),
            ],
            0.032,
            5,
        )
b.far.update(
    [
        "Shell",
        "Tiles",
        "Board",
        "Madeena",
        "Glass",
        "Tin",
        "Rust",
        "Canopy",
        "Casements",
        "Bars",
        "Dress",
        "Fashion",
        "Roof",
        "Pillar",
        "Steel",
        "Buckets",
        "Sacks",
        "Stock",
    ]
)
b.finish(0)
