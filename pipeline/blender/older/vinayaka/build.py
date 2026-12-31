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
b.mat("clear", 0x918588, 0.13, alpha=0.123)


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


G = -0.183
for m, c in dict(
    mahogany=0x814330,
    stair=0x454455,
    bronze=0x5D3A32,
    marble=0xD9C9BD,
    paint=0x3F4766,
    rose=0xA2766D,
    glint=0xFFD985,
    slate=0x242431,
    clad=0xA48D78,
    cladline=0x7C6958,
    walnut=0x6B5443,
    bluewall=0x2F5FA8,
).items():
    b.mat(m, c)
# The return runs north of the narrow case. Unseen rear is closed.
box("plaster", -0.26, 5.32, 0.16, 7.9, 3.41, 3.75)
box("stone", -0.26, 5.32, 7.7, 7.9, G, 3.41)
box("stone", -0.26, -0.055, 0.03, 7.82, G, 3.5)
box("stone", 5.17, 5.32, -1.66, 7.87, G, 3.48)
box("mahogany", -0.26, 0.019, -0.022, 0.34, G, 2.36)
box("stone", -0.26, 0.012, -0.035, 0.28, G, -0.106)
box("clad", -0.05, 1.83, 0.024, 2.63, 2.245, 3.51)
box("blackout", 0.01, 1.79, 1.71, 7.78, G, 2.42)
box("bronze", 1.75, 1.825, 0.06, 7.8, G, 3.44)
box("stone", -0.24, 5.3, -0.154, 7.79, G - 0.085, G + 0.026)
sheet("Soffit", "cream", -0.44, 5.34, -1.97, 0.35, 3.225, 3.584, 29)
box("bronze", -0.44, 5.34, -1.99, -1.94, 3.191, 3.34)
for x in (-0.18, 1.75, 3.37, 5.13):
    T("Beam", "iron", [(x, -1.97, 3.217), (x, 0.35, 3.571)], 0.044)
for z in (2.31, 2.91):
    box("marble", -0.02, 1.82, -0.055, 0.08, z - 0.025, z + 0.027)
board("Vinayaka", "vin", 0.0, 1.809, -0.054, 2.295, 2.934)
for x in (0.029, 1.744):
    box("bronze", x - 0.027, x + 0.024, -0.01, 0.106, G, 2.291, "Trim")
for z in (G + 0.04, 2.25):
    box("bronze", 0, 1.78, -0.013, 0.11, z, z + 0.043, "Trim")
B("Glass", "clear", 0.033, 1.749, 0.025, 0.048, G + 0.056, 2.274)
board("Script", "script", 0.385, 1.412, 0.002, 1.179, 1.712)
box("lamp", 0.35, 1.32, 0.54, 0.581, 2.122, 2.147)


# Glass-topped counter and trays of fine gold chains
def showcase(l, r, y, z):
    B("Case", "marble", l, r, y, y + 0.51, z, z + 0.517)
    B("Case", "clear", l, r, y, y + 0.015, z + 0.52, z + 0.81)
    B("Case", "clear", l, r, y, y + 0.53, z + 0.8, z + 0.82)
    for t in (z + 0.51, z + 0.78):
        B("Case", "steel", l, r, y - 0.015, y + 0.032, t, t + 0.026)
    for x in (l, r):
        B("Case", "steel", x - 0.01, x + 0.01, y, y + 0.02, z + 0.5, z + 0.81)
    for i in range(5):
        x = l + (r - l) * (i + 0.5) / 5
        B(
            "Jewels",
            "bronze",
            x - 0.084,
            x + 0.084,
            y + 0.041,
            y + 0.24,
            z + 0.54,
            z + 0.577,
        )
        for a in (0.0, 0.037):
            T(
                "Jewels",
                "glint",
                [
                    (
                        x + 0.055 * cos(t * pi / 10),
                        y + 0.14 + a + 0.061 * sin(t * pi / 10),
                        z + 0.583,
                    )
                    for t in range(21)
                ],
                0.006,
                5,
            )


showcase(0.184, 1.244, 0.26, G + 0.065)
for z in [0.71, 1.11, 1.62]:
    B("Shelf", "wood", 0.07, 1.71, 1.203, 1.71, z, z + 0.06)
    for x in (0.32, 0.84, 1.39):
        loft(
            "Velvet",
            "slate",
            [
                (x, 1.37, z + 0.06, 0.16, 0.114),
                (x, 1.37, z + 0.2, 0.119, 0.08),
                (x, 1.37, z + 0.294, 0.066, 0.051),
            ],
        )
        T(
            "Jewels",
            "gold",
            [
                (x - 0.097, 1.27, z + 0.26),
                (x, 1.258, z + 0.117),
                (x + 0.097, 1.27, z + 0.26),
            ],
            0.009,
        )
# Stair treads with contrasting nosing
box("bluewall", 3.29, 3.44, 0.73, 7.8, G, 3.45)
box("paint", 1.821, 1.91, 1.26, 7.8, G, 3.46)
for i in range(17):
    z = G + 0.142 * (i + 1)
    y = 1.69 + 0.29 * i
    box("stair", 1.823, 3.31, y, y + 0.302, G, z, "Flight")
    box("cream", 1.84, 3.288, y - 0.011, y + 0.016, z - 0.026, z, "Nosing")
box("slate", 3.4, 5.22, -1.81, 7.8, 1.72, 3.54)
B("Tailor", "iron", 3.41, 3.56, -1.96, 0.25, 2.062, 3.34)
printface(
    "Tailor",
    "tail",
    [
        (3.395, 0.24, 2.077),
        (3.395, -1.96, 2.077),
        (3.395, -1.96, 3.33),
        (3.395, 0.24, 3.33),
    ],
)
# the outer face of the sign box is not in the photograph: the same shop's board, in its own trim
b.sign("tail2", f"sign_{name}_tail.png")
B("Tailor", "steel", 3.50, 5.14, -1.845, -1.81, 2.02, 2.05);B("Tailor", "steel", 3.50, 5.14, -1.845, -1.81, 3.10, 3.13)
printface("Tailor", "tail2", [(3.52, -1.83, 2.05), (5.12, -1.83, 2.05), (5.12, -1.83, 3.10), (3.52, -1.83, 3.10)])
for x in (3.51, 5.12):
    B("Tailor", "steel", x - 0.012, x + 0.012, -1.85, -1.81, 2.02, 3.13)
for x in (3.75, 4.85):
    T("Rail", "iron", [(x, -1.82, 3.16), (x, -2.12, 3.24), (x, -2.14, 3.2)], 0.012);B("Case", "lamp", x - 0.07, x + 0.07, -2.17, -2.09, 3.15, 3.2)
# closed sides and rear: windows with grilles, rain pipe, meter box, air conditioner (designed)
for y in (2.2, 4.4, 6.4):
    B("Trim", "marble", 5.32, 5.35, y - 0.5, y + 0.5, 1.5, 2.6);B("Trim", "slate", 5.35, 5.36, y - 0.43, y + 0.43, 1.57, 2.53);B("Trim", "stone", 5.3, 5.62, y - 0.62, y + 0.62, 2.66, 2.73)
    for i in range(7):
        T("Rail", "iron", [(5.375, y - 0.39 + i * 0.13, 1.57), (5.375, y - 0.39 + i * 0.13, 2.53)], 0.009, 5)
T("Rail", "marble", [(5.38, 7.3, G), (5.38, 7.3, 3.7)], 0.045);B("Trim", "cream", 5.32, 5.6, 3.05, 3.8, 0.9, 1.4);B("Trim", "gray", 5.6, 5.61, 3.1, 3.55, 0.95, 1.35)
B("Trim", "wood", 0.7, 1.6, 7.9, 7.94, G, 1.95);B("Trim", "walnut", 0.62, 1.68, 7.9, 7.92, G, 2.03)
for x in (2.8, 4.3):
    B("Trim", "marble", x - 0.45, x + 0.45, 7.9, 7.93, 1.3, 2.3);B("Trim", "slate", x - 0.38, x + 0.38, 7.93, 7.94, 1.37, 2.23)
    for i in range(6):
        T("Rail", "iron", [(x - 0.33 + i * 0.13, 7.955, 1.37), (x - 0.33 + i * 0.13, 7.955, 2.23)], 0.009, 5)
box("mahogany", 3.988, 4.184, -1.683, -1.45, G, 1.77)
box("white", 3.94, 4.23, -1.72, -1.41, G, 0.12)
box("rose", 3.53, 5.22, -1.92, 0.39, G - 0.067, G + 0.015)
for i in range(3):
    y = -0.82 + i * 0.286
    z = G + 0.134 * (i + 1)
    box("marble", 3.53, 5.21, y, 0.49, G, z, "Steps")
    box("slate", 3.52, 5.22, y - 0.01, y + 0.067, z - 0.017, z + 0.012, "Steps")
showcase(3.76, 5.12, 0.246, 0.226)
box("wood", 3.48, 5.22, 1.96, 7.77, G, 1.72)
for z in (1.08, 1.37, 1.57):
    box("steel", 3.49, 5.21, 1.71, 1.99, z, z + 0.029)
# Plinths flank the neighbouring case. Necklace busts behind its glazed return
box("walnut", 3.49, 3.8, 0.12, 1.88, 0.196, 1.78)
box("cream", 3.48, 3.81, 0.11, 1.0, 1.32, 1.6)
for i in range(2):
    z = 0.61 + i * 0.65
    B("Display", "iron", 3.522, 3.781, 0.09, 0.116, z, z + 0.364)
    T(
        "Display",
        "gold",
        [(3.55, 0.08, z + 0.28), (3.64, 0.076, z + 0.112), (3.735, 0.08, z + 0.28)],
        0.011,
    )
for x in (3.92, 4.31, 4.7):
    loft(
        "Display",
        "cream",
        [
            (x, 0.71, 1.048, 0.119, 0.087),
            (x, 0.71, 1.213, 0.146, 0.102),
            (x, 0.71, 1.393, 0.073, 0.072),
        ],
    )
    T(
        "Display",
        "gold",
        [(x - 0.092, 0.59, 1.346), (x, 0.598, 1.147), (x + 0.092, 0.59, 1.346)],
        0.012,
    )
box("lamp", 3.81, 4.81, 0.48, 0.55, 1.657, 1.677)
box("rose", -0.27, 3.54, -2, 0, G - 0.065, G + 0.021)
for y in (-1.92, -0.32):
    T("Rail", "iron", [(-0.22, y, G), (-0.22, y, 0.64)], 0.033)
for z in (0.24, 0.62):
    T("Rail", "iron", [(-0.22, -1.97, z), (-0.22, -0.23, z)], 0.031)
for x in (0.09, 0.71, 1.33):
    T("Trim", "bronze", [(x, 0.002, 2.945), (x, 0.003, 3.48)], 0.008)
b.far.update(
    ["Shell", "Tailor", "Vinayaka", "Case", "Soffit", "Flight", "Steps", "Glass"]
)
b.finish(G)
