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
            (c - 2.34, y + d, z + h - 0.015),
            (a + 2.34, y + d, z + h - 0.015),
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
                    (
                        1.575 + (x + w * u - 1.575) * (1 - 0.44 * t),
                        y + d * t + rag,
                        z + h * t + lift + rise,
                    )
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


b.far.update(
    [
        "Shell",
        "Tiles",
        "Digital",
        "Fancy",
        "Mat",
        "KH",
        "Frame",
        "Phone",
        "Glass",
        "Grille",
        "Bars",
        "Rack",
        "Rolls",
        "Pails",
        "Other",
        "Side",
        "Canopy",
        "Step",
    ]
)
b.mat("old", 0xB4826A, scan="cream_weathered", tint=0xDED5C7, uv=3.5)
b.mat("mint", 0x849999, scan="monsoon_concrete", tint=0xB9D6D4, uv=3)
b.mat("paint", 0x287DA8)
b.mat("saffron", 0xF8BA22)
b.mat("cane", 0xB28145)
b.mat("tan", 0x8F6043)
b.mat("ash", 0x616968)
b.mat("teal", 0x1D4D58)
b.mat("burgundy", 0x60333A)
b.mat("peach", 0xD68866)
random.seed(82)
box("stone", -3.23, 15.6, 0.16, 9.6, 0, 0.309, "Step")
for i in range(55):
    x = -3.23 + i * 0.34
    box("ash" if i % 2 else "plaster", x, x + 0.339, 0.07, 0.21, 0.016, 0.32, "Step")
for i in range(4):
    box("tan", -3.23, 15.46, 0.23 + 0.32 * i, 0.545 + 0.32 * i, 0.31, 0.326, "Step")
box("blackout", -3.19, 15.58, 5.39, 9.65, 0.3, 3.34)
box("stone", -3.19, 15.52, 2.14, 9.65, 2.78, 3.4)
for x in [-3.21, 0.11, 3.04, 6.81, 7.15, 10.31, 14, 15.38]:
    box("chalk", x, x + 0.186, 1.88, 5.42, 0.31, 3.17, "Frame")
for x in [0.1, 3.01]:
    box("iron", x, x + 0.11, 1.93, 2.25, 0.32, 2.7, "Frame")
box("old", -3.24, 6.74, 3.31, 9.65, 3.11, 5.74)
box("plaster", -3.19, 6.72, 2.14, 3.59, 3.06, 3.46)
box("old", -3.2, 6.74, 3.29, 3.32, 3.14, 4.52)
for i in range(4):
    r = -0.957 + i * 2.071
    box("wood", r - 0.816, r, 3.21, 3.33, 3.74, 5.13, "Bars")
    box(
        "blue" if i == 0 else "black",
        r - 0.754,
        r - 0.058,
        3.19,
        3.22,
        3.82,
        5.08,
        "Bars",
    )
    for j in range(8):
        x = r - 0.11 - 0.085 * j
        T("Bars", "ash", [(x, 3.17, 3.79), (x, 3.17, 5.09)], 0.012, 5)
    box("tan", r - 0.81, r, 3.14, 3.19, 4.61, 4.68, "Bars")
for z in [5.31, 5.49]:
    box("stone", -3.24, 6.74, 3.25, 3.32, z, z + 0.061)
tiles(-3.75, 6.9, 2.82, 3.54, 5.68, 2.28)
# Digital glazing, recessed rolling grille and phone cases
box("chalk", -3.12, 0.12, 2.15, 2.95, 2.33, 2.71)
box("chalk", -3.1, -2.54, 2.13, 2.95, 0.32, 2.33)
shutter("Shutter", "plaster", -2.96, -2.51, 2.09, 0.32, 2.33)
box("black", -2.56, -0.2, 2.16, 2.34, 2.21, 2.34, "Phone")
for x in [-2.56, -1.18, -0.28]:
    box("black", x, x + 0.07, 1.82, 1.93, 0.33, 2.34, "Phone")
box("clear", -2.5, -0.27, 1.825, 1.847, 0.35, 2.22, "Glass")
box("iron", -2.57, -0.16, 2.74, 3.61, 0.38, 2.3)
board("Phone", "phone", -2.51, -1.17, 1.81, 0.37, 1.09)
for j in range(4):
    for i in range(11 - j):
        x = -2.58 + i * 0.129
        z = 2.01 - j * 0.242
        m = random.choice(["pink", "peach", "cream", "steel", "chalk", "blue"])
        box(m, x, x + 0.114, 2.37, 2.42, z, z + 0.195, "Cases")
        box("iron", x + 0.01, x + 0.036, 2.364, 2.38, z + 0.136, z + 0.18, "Cases")
    T("Cases", "steel", [(-2.56, 2.39, z - 0.01), (-1.12, 2.39, z - 0.01)], 0.011)
box("black", -0.97, -0.91, 1.77, 1.95, 1, 1.48, "Handle")
# Three small shops share the projecting soffit
for c, l, r, z, h in [
    ("Digital", -3.66, 0, 2.64, 3.397),
    ("Fancy", 0.02, 3.006, 2.64, 3.397),
    ("Mat", 3.015, 6.51, 2.64, 3.397),
    ("KH", 11.01, 13.606, 2.912, 3.895),
]:
    box("iron", l, r, 0.01, 0.135, z, h, c)
    board(c, c.lower(), l, r, 0, z, h)
    for x in [l + 0.074, r - 0.07]:
        T(
            "Brace",
            "iron",
            [(x, 0.04, z), (x, 2.1, z), (x, 2.1, z - 0.58), (x, 1.32, z)],
            0.029,
        )
    if c != "KH":
        sheet(
            "Canopy",
            "stone" if c == "Digital" else "tan",
            l,
            r,
            -0.05,
            2.38,
            h + 0.04,
            h + 0.22,
            27,
        )
        box("plaster", l, r, 0.13, 2.16, z - 0.088, z - 0.048, "Canopy")
for x in [1, 2.03, 2.69, 4.51, 5.62]:
    box("lamp", x, x + 0.042, 1.22, 2.82, 2.419, 2.46, "Light")
# Fancy display of hanging cards over a glass counter
box("teal", 0.32, 2.91, 4.04, 5.45, 0.36, 2.66)
for i in range(11):
    for j in range(6):
        x = 0.38 + i * 0.215
        z = 0.84 + j * 0.24
        box(
            random.choice(["teal", "tan", "blue", "burgundy"]),
            x,
            x + 0.192,
            3.95,
            4.06,
            z,
            z + 0.21,
            "Stock",
        )
for i in range(7):
    x = 2.01 + i * 0.123
    for j in range(5):
        z = 1.41 + j * 0.155
        box(
            random.choice(["peach", "cream", "wood", "burgundy"]),
            x,
            x + 0.103,
            2.25,
            2.29,
            z,
            z + 0.142,
            "Cards",
        )
    T("Cards", "iron", [(x, 2.26, 2.16), (x, 2.26, 2.63)], 0.009)
box("clear", 1.5, 3.09, 2.18, 2.84, 0.39, 1.27, "Glass")
for z in [0.38, 0.77, 1.28]:
    box("ash", 1.49, 3.1, 2.17, 2.9, z, z + 0.033, "Frame")
cloth("Rain cover", "saffron", 3.19, 3.6, 1.33, 1.19, 2.46, 0.19)
# Roll ends, stripes, baskets, brushes and folded tarps
for i in range(6):
    x = 3.98 + 0.16 * i
    h = 1.38 + 0.08 * (i % 3)
    m = ["red", "green", "teal", "pink", "burgundy", "red"][i]
    T("Rolls", m, [(x, 1.14, 0.33), (x, 1.12, h + 0.28)], 0.091, 12)
    for j in range(4):
        z = h - 0.1 * j
        T("Bands", "black", [(x, 1.12, z), (x, 1.12, z + 0.05)], 0.094)
    T("Bands", "iron", [(x, 1.12, h + 0.275), (x, 1.12, h + 0.292)], 0.077)
for x in [3.3, 6.13]:
    for j in range(3):
        for i in range(13):
            b.ring(
                "Woven",
                "cane" if i % 3 else "tan",
                x,
                0.68,
                0.013 + i * 0.025,
                0.025,
                0.68 + j * 0.114,
                0.795 + j * 0.114,
                18,
            )
for i in range(6):
    m = ["drum", "chalk", "paint"][i // 2]
    loft(
        "Canvas",
        m,
        [
            (6.07, 1, 1.0 + 0.079 * i, 0.33, 0.22),
            (6.07, 1, 1.05 + 0.079 * i, 0.41, 0.3),
            (6.12, 1, 1.1 + 0.079 * i, 0.28, 0.19),
        ],
    )
for i in range(10):
    x = 5.03 + i * 0.064
    T(
        "Handles",
        "cane",
        [
            (x, 0.69, 0.34),
            (x + random.uniform(-0.09, 0.28), 1, random.uniform(0.87, 1.34)),
        ],
        0.017,
    )
pot("Twine", "green", 5.64, 0.68, 0.33, 0.139, 0.32)
for j in range(6):
    b.ring("Rope", "gold", 5.56, 0.73, 0.11 + j * 0.009, 0.012, 0.55, 0.59, 16)
for i in range(20):
    x = 3.42 + i * 0.143
    T(
        "Cords",
        random.choice(["green", "red", "blue", "wood"]),
        [
            (x, 1.58, 2.64),
            (x, 1.51, random.uniform(2.01, 2.38)),
            (x + 0.099, 1.54, 2.64),
        ],
        0.014,
        4,
    )
# Weathered paint shop, screened gallery, pipework and cable coils
box("mint", 7.08, 15.53, 1.24, 9.32, 3.2, 4.99)
box("stone", 7.08, 15.51, 2.8, 9.32, 4.98, 7.66)
box("iron", 7.34, 15.14, 2.75, 2.87, 4.98, 7.41)
for z in [3.36, 4.4, 4.44, 4.92]:
    box("plaster", 7.13, 15.52, 1.13, 1.31, z, z + 0.029)
for i in range(27):
    x = random.uniform(7.35, 14.93)
    w = random.uniform(0.05, 0.21)
    F(
        "Patches",
        "gray",
        [
            (x, 1.237 + i * 0.00004, 4.41),
            (x - 0.03, 1.237 + i * 0.00004, 4.33),
            (x + w * 0.53, 1.237 + i * 0.00004, random.uniform(3.83, 4.31)),
            (x + w, 1.237 + i * 0.00004, 4.34),
            (x + w + 0.06, 1.237 + i * 0.00004, 4.41),
        ],
    )
for x in [7.09, 15.09]:
    box("chalk", x, x + 0.28, 1.23, 2.95, 4.98, 7.71)
box("plaster", 7.08, 15.54, 1, 9.34, 7.55, 7.81)
for z in [4.96, 5.36, 6.08, 6.55, 7.22]:
    box("ash", 7.34, 15.13, 1.16, 1.24, z, z + 0.045, "Grille")
for i in range(81):
    x = 7.36 + i * 0.097
    box("ash", x, x + (0.039 if i % 8 == 0 else 0.009), 1.16, 1.19, 4.96, 7.5, "Grille")
for i in range(13):
    x = 7.48 + 0.575 * i
    box(
        random.choice(["ash", "stone", "gray"]),
        x,
        x + 0.54,
        1.31,
        1.66,
        4.98,
        5.33,
        "Boards",
    )
sheet("Canopy", "stone", 6.58, 14.67, 0.07, 2.32, 3.16, 3.38, 51)
box("chalk", 6.49, 14.64, 0.04, 0.17, 3.04, 3.15, "Canopy")
for x in [7.38, 10.46, 14.11]:
    T("Brace", "iron", [(x, 0.06, 3.12), (x, 2, 2.7), (x, 2, 3.09)], 0.017)
T("Pipe", "chalk", [(6.42, 0.07, 3.1), (6.42, 0.07, 2.5), (6.77, 0.06, 2.32)], 0.037)
box("gray", 6.41, 7.31, 1.21, 1.26, 2.06, 2.92, "Side")
board("Side", "side", 6.41, 7.31, 1.2, 2.06, 2.92)
for i in range(4):
    b.ring("Coils", "iron", 14.73, 3.63, 0.23 + i * 0.017, 0.009, 1.03, 1.05, 23)
    T(
        "Coils",
        "iron",
        [
            (14.69, 1.02, 3.37),
            (14.53 + i * 0.07, 1.04, 3.92),
            (15.4, 1, 4.23 + 0.02 * i),
            (15.46, 0.96, 5.81),
        ],
        0.009,
    )
# KH Traders
for x, X in [(7.3, 10.29), (10.53, 13.93)]:
    for z in [0.34, 2.67, 2.99]:
        box("plaster", x, X, 2.03, 2.26, z, z + 0.056, "Frame")
    for u in [x, x + 0.98, x + 1.82, X - 0.05]:
        box("plaster", u, u + 0.048, 2.07, 2.23, 2.67, 3.09, "Frame")
for x in [7.58, 10.67]:
    for j in range(6):
        z = 0.4 + j * 0.36
        box(
            "cream",
            x,
            x + 0.39,
            1.82,
            4.39,
            z,
            z + 0.038,
            "Rack" if x < 8 else "Shelves",
        )
        for i in range(8):
            m = random.choice(["drum", "chalk", "steel", "saffron", "green", "red"])
            T(
                "Tins",
                m,
                [
                    (x + 0.215, 1.99 + i * 0.31, z + 0.04),
                    (x + 0.215, 1.99 + i * 0.31, z + 0.319),
                ],
                0.143,
                8,
            )
            T(
                "Tins",
                "cream",
                [
                    (x + 0.215, 1.99 + i * 0.31, z + 0.26),
                    (x + 0.215, 1.99 + i * 0.31, z + 0.301),
                ],
                0.148,
                8,
            )
    for u in [x, x + 0.353]:
        box(
            "plaster",
            u,
            u + 0.049,
            1.81,
            1.86,
            0.39,
            2.64,
            "Rack" if x < 8 else "Shelves",
        )
for j in range(6):
    z = 0.58 + j * 0.33
    box("tan", 10.8, 13.98, 4.64, 5.04, z, z + 0.04, "Shelves")
    for i in range(18):
        x = 10.93 + i * 0.162
        T(
            "Tins",
            random.choice(["red", "chalk", "iron", "tan"]),
            [(x, 4.83, z + 0.04), (x, 4.83, z + 0.269)],
            0.072,
            7,
        )


def pail(x, y, z, m, c):
    loft(
        c,
        "chalk",
        [
            (x, y, z, 0.14, 0.14),
            (x, y, z + 0.263, 0.16, 0.16),
            (x, y, z + 0.281, 0.172, 0.172),
            (x, y, z + 0.308, 0.17, 0.17),
        ],
        14,
    )
    T(c, m, [(x, y, z + 0.027), (x, y, z + 0.208)], 0.164, 14)
    box("cream", x - 0.036, x + 0.036, y - 0.167, y - 0.162, z + 0.043, z + 0.149, c)


for x, n, c in [
    (9.43, 4, "Pails"),
    (9.77, 4, "Pails"),
    (10.11, 4, "Pails"),
    (12.69, 3, "Other"),
    (13.04, 3, "Other"),
    (13.39, 3, "Other"),
    (15.29, 2, "Other"),
]:
    for j in range(n):
        pail(
            x,
            1.09,
            (0.326 if x > 15 else 0.44) + j * 0.31,
            ["paint", "pink", "gold", "blue", "steel"][(int(x * 12) + j) % 5],
            c,
        )
shutter("Roller", "paint", 14.19, 15.52, 1.99, 2.28, 2.83)
box("paint", 15.36, 15.56, 2.01, 2.22, 0.34, 1.42)
for j in range(6):
    box("chalk", 14.25, 14.94, 3.2, 4.18, 0.38 + j * 0.155, 0.52 + j * 0.155, "Sacks")
# Hipped ends, ridge and side stairs to the raised wooden door
for x, u in [(-3.75, -1.41), (6.9, 4.56)]:
    F("Tiles", "terracotta", [(x, 2.82, 5.68), (u, 6.36, 7.91), (x, 9.8, 5.65)])
    T("Tiles", "terracotta", [(x, 2.82, 5.68), (u, 6.36, 7.91), (x, 9.8, 5.65)], 0.097)
    for j in range(1, 24):
        t = j / 24
        T(
            "Ridges",
            "terracotta",
            [
                (x + t * (u - x), 2.82 + t * 3.54, 5.65 + t * 2.28),
                (x + t * (u - x), 9.8 - t * 3.44, 5.66 + t * 2.26),
            ],
            0.041,
        )
T("Tiles", "terracotta", [(-1.41, 6.36, 7.91), (4.56, 6.36, 7.91)], 0.093)
F(
    "Tiles",
    "terracotta",
    [(-1.41, 6.36, 7.91), (4.56, 6.36, 7.91), (6.9, 9.8, 5.65), (-3.75, 9.8, 5.65)],
)
box("iron", -4.01, -3.2, 3.68, 4.88, 3.41, 3.52, "Landing")
box("wood", -3.27, -3.18, 3.71, 4.81, 3.51, 5.31, "Landing")
for i in range(17):
    y = 4.83 + i * 0.243
    z = 3.51 - 0.197 * i
    box("ash", -4, -3.23, y, y + 0.22, z - 0.034, z, "Stairs")
    if not i % 3:
        T("Stairs", "iron", [(-3.96, y, z), (-3.96, y, z + 0.74)], 0.016)
for x in [-3.95, -3.28]:
    T("Stairs", "iron", [(x, 4.8, 3.43), (x, 9, 0.04)], 0.037)
T(
    "Stairs",
    "iron",
    [
        (-3.96, 3.72, 0.0),
        (-3.96, 3.72, 4.26),
        (-3.96, 4.83, 4.26),
        (-3.96, 8.96, 0.91),
    ],
    0.021,
)
# Old lime patches, horizontal cable runs
for j in range(44):
    x = random.uniform(-3.2, 6.36)
    z = random.uniform(4.05, 5.37)
    F(
        "Wear",
        "plaster",
        [
            (x, 3.288 - j * 0.00005, z),
            (x + 0.07, 3.288 - j * 0.00005, z - 0.12),
            (x + 0.23, 3.288 - j * 0.00005, z - 0.08),
            (x + 0.17, 3.288 - j * 0.00005, z + 0.03),
            (x + 0.04, 3.288 - j * 0.00005, z + 0.06),
        ],
    )
for j in range(3):
    T(
        "Wires",
        "ash",
        [
            (-3.2 + i * 0.5, 3.12, 5.47 - 0.14 * sin(i * pi / 20) - j * 0.039)
            for i in range(21)
        ],
        0.007,
        4,
    )
for x in [9.76, 13.06]:
    box("wood", x - 0.54, x + 0.54, 0.83, 1.36, 0.32, 0.44, "Pallet")
for i in range(4):
    x = 3.26 + i * 0.205
    pot("Storage", "teal" if i % 2 else "blue", x, 1.44, 0.33, 0.184, 0.54)
loft(
    "Tarpaulin",
    "paint",
    [
        (4.65, 0.71, 0.33, 0.32, 0.17),
        (4.65, 0.71, 0.52, 0.33, 0.22),
        (4.67, 0.73, 0.62, 0.19, 0.13),
    ],
)
b.far.add("Raised")
b.text(
    "Raised",
    "chalk",
    "SHEEMATTY",
    0.19,
    2.78,
    2.957,
    3.308,
    -0.028,
    0.046,
    "LiberationSans-Bold.ttf",
)
b.finish(0)
