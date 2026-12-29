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
b.mat("clear", 0x151519, 0.13, alpha=0.095)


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


# x=0 joins the west neighbour at the edge of its cropped shop.
b.mat("mustard", 0x965600)
b.mat("umber", 0x523C3B)
b.mat("gloss", 0x09090A, 0.13)
box("stone", -5.75, -0.05, -1.17, 7.95, 0, 0.245)
box("brick", -5.75, -0.05, -1.17, 3, 0.245, 0.273)
box("plaster", -3.73, -0.05, 2.86, 7.95, 0.25, 5.46)
box("blackout", -3.7, -0.06, 2.64, 2.86, 0.25, 2.89)
box("plaster", -3.73, -0.05, 0.79, 2.97, 2.76, 5.54)
box("wood", -3.72, -0.07, 0.59, 0.87, 5.25, 5.43)
for x in [-3.73, -0.21]:
    box("umber", x, x + 0.15, 0.54, 2.76, 0.27, 2.78)
B("Shop", "gloss", -3.58, -0.21, 0.84, 0.93, 0.28, 2.75)
for i in range(4):
    x = -3.58 + 0.84 * i
    box("black", x, x + 0.044, 0.69, 0.86, 0.27, 2.72)
    box("iron", x + 0.05, x + 0.815, 0.741, 0.83, 0.36, 0.81)
    box("clear", x + 0.05, x + 0.815, 0.72, 0.74, 0.82, 2.48)
    box("steel", x + 0.08, x + 0.78, 0.717, 0.72, 2.47, 2.49)
    if i != 2:
        for j in range(3):
            u = x + 0.18 + 0.21 * j
            loft(
                "Display",
                "black",
                [
                    (u, 0.658, 0.84, 0.085, 0.051),
                    (u, 0.675, 1.06, 0.092, 0.034),
                    (u, 0.68, 1.14, 0.042, 0.03),
                ],
            )
            T(
                "Display",
                "gold",
                [
                    (u - 0.073, 0.621, 1.085),
                    (u, 0.606, 0.91),
                    (u + 0.073, 0.621, 1.085),
                ],
                0.006,
            )
    else:
        for u in [x + 0.13, x + 0.68]:
            T(
                "Handle",
                "steel",
                [(u, 0.711, 1.05), (u, 0.62, 1.05), (u, 0.62, 1.52), (u, 0.711, 1.52)],
                0.015,
            )
for x, c in [(-2.91, "Left"), (-1.33, "Right")]:
    B(c, "blackout", x, x + 0.85, 0.72, 0.8, 4.226, 4.93)
    box("stone", x - 0.053, x + 0.92, 0.652, 0.8, 4.93, 4.986)
    for i in range(8):
        u = x + 0.026 + i * 0.109
        B(c, "plaster", u, u + 0.036, 0.68, 0.734, 4.225, 4.933)
for i in range(60):
    x = random.uniform(-3.7, -0.16)
    F(
        "Damp",
        "gray",
        [
            (x, 0.778, 5.35),
            (x + 0.019, 0.778, random.uniform(4.97, 5.28)),
            (x + 0.07, 0.778, 5.35),
        ],
    )
tiles(-4.04, -0.08, 0.16, 4.11, 5.46, 1.93)
F(
    "Tiles",
    "terracotta",
    [(-4.04, 4.27, 7.39), (-0.08, 4.27, 7.39), (-0.08, 8.15, 5.5), (-4.04, 8.15, 5.5)],
)
for i in range(35):
    for k in range(10):

        def p(a, v):
            u = a / 35
            q = v / 10
            return (
                -3.34 + 3.26 * u + 0.42 * q * (1 - u),
                0.025 + 2.46 * q + 0.02 * sin(a),
                5.61
                + q * 1.145
                - 0.114 * sin(u * pi)
                + 0.042 * sin(a * 1.6 + q)
                + 0.05 * sin(v * 3),
            )

        F("Tarp", "tarp", [p(i, k), p(i + 1, k), p(i + 1, k + 1), p(i, k + 1)])
for i in [0, 14, 28]:
    T("Rope", "cream", [p(i, k) for k in range(11)], 0.011)
sheet("Visor", "drum", -3.73, -0.05, -0.31, 1.01, 3.27, 3.61, 23)
box("iron", -4.18, -0.23, -0.29, 0.08, 2.96, 4.14)
board("Nakshathra", "jewel", -4.194, -0.231, -0.32, 2.968, 4.145)
for u in [-3.64, -0.45]:
    T("Arm", "iron", [(u, 0.802, 3.88), (u, -0.2, 3.88), (u, 0.783, 3.29)], 0.044)
# Roadside counter extends beyond the masonry under a tin wing
sheet("Awning", "orange", -6.92, -3.69, -0.23, 3.31, 3.24, 5.04, 25)
sheet("Awning", "wood", -7.44, -5.93, 0.06, 3.01, 3.11, 4.59, 12)
box("iron", -5.71, -3.71, 2.08, 2.19, 0.26, 3.58)
box("umber", -5.73, -3.57, -0.19, 0.49, 0.27, 0.51)
B("Counter", "mustard", -5.73, -3.57, -0.2, 0.35, 0.51, 1.49)
box("umber", -5.77, -3.53, -0.22, 0.61, 1.48, 1.54)
for u in [-5.64, -3.78]:
    T("Support", "iron", [(u, 0.13, 0.26), (u, 0.13, 3.41)], 0.034)
    T("Support", "iron", [(u, 0.13, 2.91), (u, 1, 3.57)], 0.032)
for i in range(10):
    x = -5.615 + i * 0.21
    for j in range(2):
        z = 1.54 + 0.18 * j
        pot(
            "Stock",
            random.choice(["plaster", "cream", "wood", "red", "umber"]),
            x,
            -0.035 + 0.24 * j,
            z,
            0.092,
            0.19 + 0.16 * j,
        )
        box(
            "cream",
            x - 0.063,
            x + 0.063,
            -0.133 + 0.24 * j,
            -0.122 + 0.24 * j,
            z + 0.06,
            z + 0.13,
            "Stock",
        )
box("umber", -5.62, -3.71, 0.091, 0.16, 3.21, 3.29)
box("blackout", -5.67, -3.69, 0.163, 2.12, 3.15, 3.21)
box("stone", -3.73, -3.31, 0.4, 5, 4.31, 5.47)
for i in range(9):
    x = -5.55 + i * 0.099
    for j in range(4):
        z = 2.1 + j * 0.191
        box(
            random.choice(["red", "wood", "blue", "orange"]),
            x,
            x + 0.089,
            0.24,
            0.3,
            z,
            z + 0.176,
            "Packets",
        )
for k in range(3):
    u = -5.61 + 0.25 * k
    T(
        "Cords",
        "wood",
        [(u, 0.19, 3.27), (u - 0.09, 0.22, 2.86), (u, 0.22, 2.14)],
        0.017,
    )
box("steel", -3.4, -2.46, 0.635, 0.676, 1.67, 1.75)
for i in range(4):
    box("gray", -3.46 + i * 0.215, -3.351 + i * 0.215, 0.652, 0.684, 1.33, 1.59)
for i in range(5):
    T(
        "Overhead wires",
        "iron",
        [
            (-7, -1, 5.92 + i * 0.22),
            (-3, -0.72, 5.74 + i * 0.18),
            (0, -0.56, 5.82 + i * 0.18),
        ],
        0.009,
    )
b.far.update(
    [
        "Shell",
        "Shop",
        "Left",
        "Right",
        "Tiles",
        "Tarp",
        "Awning",
        "Counter",
        "Visor",
        "Nakshathra",
        "Support",
    ]
)
b.finish(0)
