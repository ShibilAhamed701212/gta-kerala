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


b.far.update(
    [
        "Shell",
        "Tiles",
        "Nil",
        "Hi",
        "JJ",
        "Nat",
        "Balcony",
        "Frame",
        "Gutter",
        "Shade",
        "Floor",
        "Windows",
        "Rack",
        "Stack",
        "Swing",
    ]
)
b.mat("aqua", 0x1DBBBD, scan="white_plaster", uv=4, tint=0x40DDDD)
b.mat("screen", 0x02B9B1, alpha=0.94)
b.mat("sand", 0x906345)
b.mat("toffee", 0x80544A)
b.mat("jade", 0x193235)
b.mat("peat", 0x313536)
b.mat("ocean", 0x164AD0)
b.mat("lime", 0x8DBA37)
b.mat("rust", 0x923E35)
random.seed(76)


def bx(m, x, X, y, Y, z, Z, c="Shell"):
    box(m, x, X, y, Y, z, Z, c)


b.mat("walk", 0x947C73, scan="monsoon_concrete", tint=0x997967, uv=4)
bx("walk", -17.1, 5.17, -2.4, 7.7, 0, 0.19, "Floor")
bx("stone", -17.1, 5.17, 0.93, 7.7, 0.19, 0.38, "Floor")
for i in range(63):
    x = -17 + i * 0.35
    bx("gray", x, x + 0.007, -2.4, 0.93, 0.19, 0.193, "Joint")
for i in range(12):
    bx("gray", -17, 5.16, -2.4 + i * 0.28, -2.39 + i * 0.28, 0.19, 0.194, "Joint")
bx("blackout", -17.1, 5.17, 5.8, 7.7, 0.38, 3.04)
bx("iron", -17.1, 5.17, 1, 7.7, 2.83, 3)
for x in [-17.1, -12.76, -9.43, -6.33, -3.62, -0.21, 1.95, 3.35, 5.05]:
    bx("peat", x, x + 0.12, 0.73, 5.82, 0.32, 2.91, "Frame")
    bx("steel", x, x + 0.033, 0.7, 0.76, 0.33, 2.83, "Frame")
for x in [-15, -11, -9, -7, -5, -2, 1, 4]:
    bx("lamp", x - 0.64, x + 0.49, 1.19, 1.23, 2.285, 2.31, "Lights")
    T("Lights", "iron", [(x, 1.21, 2.29), (x, 1.21, 2.97)], 0.015)
for x in [-11, -7.84, -1.23]:
    T("Fan", "black", [(x, 2.6, 2.45), (x, 2.6, 2.85)], 0.02)
    for a in [0, 2.09, 4.19]:
        F(
            "Fan",
            "black",
            [
                (x + u * cos(a) - v * sin(a), 2.6 + u * sin(a) + v * cos(a), 2.49)
                for u, v in [(0, 0), (0.57, -0.06), (0.56, 0.054), (0, 0.02)]
            ],
        )
for c, k, l, r, z, h in [
    ("Nil", "nil", -17.08, -9.77, 2.39, 3.58),
    ("Hi", "hi", -9.77, -3.77, 2.39, 3.58),
    ("JJ", "jj", -3.47, 0, 2.64, 3.73),
    ("Nat", "nat", 0.03, 5.12, 2.64, 3.73),
]:
    bx("iron", l, r, 0.01, 0.14, z, h, c)
    board(c, k, l, r, 0, z, h)
    for x in [l + 0.18, r - 0.18]:
        T("Brace", "steel", [(x, 0.05, z), (x, 0.64, z - 0.07), (x, 1, 2.88)], 0.024)
sheet("Frame", "steel", -17.08, -3.68, 0.02, 1.7, 2.32, 2.84, 60)
sheet("Frame", "stone", -3.58, 5.16, -0.08, 1.41, 2.52, 2.83, 58)
T("Gutter", "cream", [(-3.64, -0.09, 2.44), (5.2, -0.09, 2.44)], 0.049)
for i in range(11):
    x = -3.58 + 0.85 * i
    T("Collar", "iron", [(x, -0.09, 2.44), (x + 0.023, -0.09, 2.44)], 0.055)
# Cable-hung green mesh
for i in range(38):
    x = -13.9 + i * 0.26

    def strip(u, v):
        return (
            x + u,
            -0.06 - v * 0.84,
            3.65 - 0.11 * sin((x + u + 13.9) * 0.32) - 0.02 * v - 0.08 * sin(pi * v),
        )

    for j in range(5):
        F(
            "Shade",
            "screen",
            [
                strip(0, j / 5),
                strip(0.26, j / 5),
                strip(0.26, (j + 1) / 5),
                strip(0, (j + 1) / 5),
            ],
        )
for x in [-13.9, -4.02]:
    T("Frame", "iron", [(x, -0.9, 3.63), (x, 1, 3.75)], 0.022)
    T("Frame", "iron", [(x, -0.9, 3.63), (x, 1.5, 4.25)], 0.007)
# Roof and upper shop office
bx("plaster", -17.1, -2.92, 1.04, 7.7, 2.98, 4.18)
tiles(-17.1, -2.92, 0.58, 3.7, 3.99, 1.26)
sheet("Shell", "terracotta", -17.1, -2.92, 4.28, 7.7, 5.25, 3.64, 35)
bx("aqua", -2.92, 3.9, 1.96, 7.72, 2.95, 6.49)
bx("stone", 3.9, 5.16, 1.32, 7.72, 2.87, 4.21)
bx("chalk", -3, 4, 0.85, 7.81, 6.31, 6.59)
bx("aqua", -2.92, 3.89, 0.98, 2, 4.25, 4.59, "Balcony")
for x in [-2.5, -0.51, 2.11]:
    bx("wood", x, x + 1.48, 1.87, 1.97, 4.83, 6.02, "Windows")
    for i in range(4):
        a = x + 0.04 + 0.36 * i
        bx("blue", a, a + 0.315, 1.85, 1.88, 4.9, 5.95, "Windows")
        if i in [0, 3]:
            for j in range(10):
                bx(
                    "iron",
                    a,
                    a + 0.31,
                    1.82,
                    1.86,
                    4.9 + 0.1 * j,
                    4.94 + 0.1 * j,
                    "Louvres",
                )
bx("black", 1.18, 1.93, 1.88, 2, 4.59, 6, "Windows")
for z in [4.61, 5.11]:
    T("Frame", "iron", [(-2.92, 1, z), (3.89, 1, z)], 0.017)
for i in range(54):
    x = -2.92 + 0.127 * i
    T("Rail", "iron", [(x, 1, 4.59), (x, 1, 5.11)], 0.007)
    if i % 6 == 0:
        for j in range(6):
            z = 4.62 + j * 0.08
            T("Rail", "iron", [(x, 1, z), (x + 0.18, 1, z)], 0.008)
bx("plaster", -2.4, 0.27, 1.14, 1.23, 4.61, 5.24)
bx("chalk", -1.08, -0.18, 1.23, 1.32, 5.01, 5.79)
bx("plaster", -2.91, -2.43, 1.13, 1.76, 4.59, 4.93)
b.ring("AC", "gray", -2.66, 4.76, 0.001, 0.133, 1.11, 1.13)
for x in [-2.8, -2.3, -1.3, -0.1, 0.48, 1.85, 2.97]:
    T(
        "Crack",
        "gray",
        [
            (x, 0.963, 4.59),
            (x + 0.04, 0.963, 4.49),
            (x - 0.07, 0.963, 4.4),
            (x + 0.1, 0.963, 4.25),
        ],
        0.006,
    )
bx("stone", 1.86, 2.12, 0.95, 1, 4.25, 4.6)
for j in range(4):
    bx("gray", 1.86, 2.12, 0.946, 0.95, 4.28 + j * 0.081, 4.29 + j * 0.081, "Mortar")
# Door and mattress display
for x in [-15.32, -13.16, -12.65, -11.83, -10.6]:
    bx("cream", x, x + 0.039, 0.26, 0.33, 0.33, 2.37, "Frame")
for l, r in [(-15.3, -13.16), (-13.12, -12.66), (-12.65, -11.86)]:
    bx("clear", l, r, 0.28, 0.31, 0.38, 2.34, "Glass")
for x in [-14.6, -9, -7, -6, -2, 1.12]:
    for j in range(12):
        z = 0.39 + 0.148 * j
        m = random.choice(["toffee", "jade", "peat", "sand", "blue"])
        bx(m, x - 0.55, x + 0.52, 3, 4.92, z, z + 0.145, "Rack")
        bx("gray", x - 0.55, x + 0.52, 2.99, 3, z + 0.123, z + 0.131, "Piping")
for i in range(6):
    x = -14.95 + i * 0.235
    bx(["rust", "gold", "green"][i % 3], x, x + 0.235, 0.11, 0.34, 0.24, 0.93, "Mat")


# Injection moulded chair shells. Each seat has a bowed back and tapered legs.
def chair(x, y, m, count=1, s=1, c="Chairs", kind=0):
    for j in range(count):
        z = 0.19 + j * 0.062 * s
        k = c if j == count - 1 else "Nested"

        def p(u, v, h):
            return (x + u * s, y + v * s, z + h * s)

        def band(points, r=0.016):
            T(k, m, [p(*a) for a in points], r * s, 5)

        def panel(points):
            F(k, m, [p(*a) for a in points])

        B(
            k,
            m,
            x - 0.228 * s,
            x + 0.228 * s,
            y - 0.21 * s,
            y + 0.209 * s,
            z + 0.39 * s,
            z + 0.435 * s,
        )
        for a in [-1, 1]:
            for d in [-1, 1]:
                band(
                    [(a * 0.237, d * 0.248, 0.006), (a * 0.211, d * 0.176, 0.42)], 0.029
                )
            band(
                [
                    (a * 0.217, -0.182, 0.405),
                    (a * 0.218, -0.17, 0.563),
                    (a * 0.213, -0.108, 0.614),
                    (a * 0.209, 0.213, 0.618),
                ],
                0.023,
            )
            band(
                [
                    (a * 0.21, 0.169, 0.415),
                    (a * 0.209, 0.224, 0.727),
                    (a * 0.18, 0.258, 0.851),
                ],
                0.026,
            )
        if j < count - 1:
            continue

        def back(u, h):
            return (u, 0.21 + 0.15 * (h - 0.5) - 0.93 * u * u, h)

        for i in range(8):
            u = -0.2 + i * 0.05
            U = u + 0.05

            def top(t):
                return 0.916 - 1.58 * t * t

            panel([back(u, 0.775), back(U, 0.775), back(U, top(U)), back(u, top(u))])
            if kind == 0:
                panel(
                    [
                        back(u, 0.434),
                        back(U - 0.012, 0.434),
                        back(U - 0.012, 0.787),
                        back(u, 0.787),
                    ]
                )
            if kind == 1:
                for h in [0.48, 0.565, 0.65, 0.735]:
                    panel(
                        [back(u, h), back(U, h), back(U, h + 0.058), back(u, h + 0.058)]
                    )
            if kind == 2:
                panel([back(u, 0.43), back(U, 0.43), back(U, 0.79), back(u, 0.79)])
        band([back(u, top(u)) for u in [-0.2, -0.125, 0, 0.125, 0.2]], 0.022)
        if count > 3:
            bx(
                "turquoise",
                x - 0.026,
                x + 0.026,
                y + 0.21,
                y + 0.235,
                z + 0.858 * s,
                z + 0.882 * s,
                "Label",
            )


for i, (x, y, m, n) in enumerate(
    [
        (-12, 0.17, "sand", 3),
        (-11.49, 0.15, "toffee", 2),
        (-11.37, -0.45, "sand", 1),
        (-10.85, -0.5, "peat", 3),
        (-10.38, 0.16, "rust", 2),
        (-9.58, -0.75, "jade", 1),
        (-9.03, -0.78, "sand", 1),
        (-8.42, -1, "jade", 6),
        (-8.03, -0.29, "sand", 3),
        (-7.45, -0.22, "toffee", 4),
        (-6.94, -1, "peat", 8),
        (-6.27, -1.07, "sand", 6),
        (-5.58, -1.04, "peat", 8),
        (-3.17, -0.27, "sand", 4),
        (-2.62, -0.29, "peat", 5),
        (-2.04, -0.28, "sand", 5),
        (-3.12, -1, "toffee", 2),
        (-2.48, -1.2, "cream", 2),
        (-1.86, -1.21, "peat", 2),
        (-0.85, 0.44, "toffee", 6),
        (-0.22, 0.38, "sand", 5),
        (-0.73, -0.29, "peat", 4),
        (-0.12, -0.31, "sand", 3),
        (1.63, -0.09, "sand", 4),
        (2.22, -0.23, "toffee", 5),
        (2.82, -0.35, "peat", 4),
        (1.72, -1.19, "rust", 1),
        (2.34, -1.05, "peat", 2),
        (2.96, -1.06, "cream", 2),
        (3.56, -1.02, "sand", 2),
    ]
):
    chair(x, y, m, n, 1, "Stack" if i in [10, 11, 12] else "Chairs", i % 3)
for i in range(4):
    chair(-0.78 + 0.35 * i, -0.96, "orange" if i % 2 else "ocean", 3, 0.62)


def stool(x, y, m, z):
    B("Stools", m, x - 0.16, x + 0.16, y - 0.15, y + 0.15, z + 0.28, z + 0.33)
    for a in [-1, 1]:
        B(
            "Stools",
            m,
            x - 0.14,
            x + 0.14,
            y + a * 0.128 - 0.016,
            y + a * 0.128 + 0.016,
            z + 0.17,
            z + 0.21,
        )
        for d in [-1, 1]:
            T(
                "Stools",
                m,
                [
                    (x + a * 0.158, y + d * 0.157, z),
                    (x + a * 0.126, y + d * 0.12, z + 0.3),
                ],
                0.027,
                5,
            )


for x, y, n in [
    (-4.73, 0, 3),
    (-4.33, -0.32, 4),
    (-3.94, -0.41, 5),
    (3.96, -0.81, 5),
    (4.35, -0.64, 3),
    (4.77, -0.52, 3),
    (5.12, -0.45, 2),
]:
    for i in range(n):
        stool(
            x,
            y,
            random.choice(["rust", "ocean", "turquoise", "peat", "orange"]),
            0.19 + 0.083 * i,
        )
for i in range(5):
    pot(
        "Bowls",
        ["chalk", "rust", "ocean", "orange", "orange"][i],
        3.96,
        -0.81,
        0.85 + 0.102 * i,
        0.21,
        0.178,
    )
# Hanging chair with a woven basket and two suspended hoops
for y in [0.56, 0.76]:
    T(
        "Swing",
        "sand",
        [
            (-10 + 0.287 * sin(a * pi / 16), y, 1.98 - 0.359 * cos(a * pi / 16))
            for a in range(33)
        ],
        0.013,
    )
for i in range(14):
    x = -10.23 + i * 0.035
    T("Swing", "sand", [(x, 0.56, 1.735), (x, 0.72, 1.56), (x, 0.79, 2.23)], 0.009, 5)
T("Suspension", "iron", [(-10, 0.61, 2.32), (-10, 0.61, 2.7)], 0.012)
for i, m in enumerate(["green", "gold", "ocean", "sand"]):
    x = -12.41 + i * 0.273
    T(
        "Handles",
        "cream" if i < 3 else "red",
        [(x, 0.06, 1.38), (x + 0.048, 0.06, 2.43)],
        0.012,
    )
    if i < 3:
        loft(
            "Brooms",
            m,
            [
                (x, 0.06, 1.18, 0.115, 0.046),
                (x, 0.06, 1.29, 0.09, 0.03),
                (x, 0.06, 1.39, 0.021, 0.024),
            ],
            10,
        )
    else:
        bx(m, x - 0.09, x + 0.09, 0.04, 0.08, 0.91, 1.29, "Brooms")
# Cushions, storage bins and grids
for i, m in enumerate(
    [
        "rust",
        "turquoise",
        "sand",
        "green",
        "leaf",
        "cream",
        "blue",
        "toffee",
        "pink",
        "cream",
        "gold",
        "rust",
        "toffee",
    ]
):
    x = -3 + i * 0.487
    z = 2.03 + random.uniform(-0.13, 0.08)
    T("Hooks", "iron", [(x, 0.24, z + 0.28), (x, 0.25, 2.55)], 0.009)
    if i in [0, 1, 4, 10, 11]:
        pot("Bin", m, x, 0.23, z, 0.183, 0.32)
    else:
        loft(
            "Pillow",
            m,
            [
                (x, 0.29, z, 0.2, 0.077),
                (x, 0.29, z + 0.13, 0.24, 0.123),
                (x, 0.29, z + 0.33, 0.206, 0.068),
            ],
        )
        T(
            "Binding",
            "gray",
            [
                (x - 0.203, 0.18, z + 0.03),
                (x + 0.203, 0.18, z + 0.03),
                (x + 0.203, 0.18, z + 0.3),
                (x - 0.203, 0.18, z + 0.3),
                (x - 0.203, 0.18, z + 0.03),
            ],
            0.006,
        )
for x in [-2.96, -2.72, -2.48, 0.94, 1.12]:
    T(
        "Grid",
        "steel",
        [
            (x, 0, 0.22),
            (x, 0, 1.67),
            (x + 0.114, 0, 1.79),
            (x + 0.188, 0, 1.66),
            (x + 0.188, 0, 0.22),
        ],
        0.008,
    )
    for i in range(6):
        T(
            "Grid",
            "steel",
            [(x, 0, 0.46 + i * 0.2), (x + 0.194, 0, 0.46 + i * 0.2)],
            0.006,
        )
shutter("Roll", "iron", 2.11, 3.21, 1.45, 0.31, 2.6)
# The view across the lane shows a second storey and a plastered return.
bx("chalk", -2.92, 3.91, 1.95, 7.72, 6.58, 9.18)
bx("aqua", -2.92, 3.89, 1.89, 1.96, 6.58, 9.14)
bx("stone", -3, 4, 0.85, 7.81, 9.15, 9.38)
for x in [-2.5, -0.51, 2.11]:
    bx("wood", x, x + 1.48, 1.81, 1.93, 6.86, 8.68, "Windows")
    for i in range(4):
        l = x + 0.05 + 0.36 * i
        bx("blue", l, l + 0.32, 1.8, 1.82, 6.92, 8.6, "Windows")
for z in [6.6, 7.3]:
    T("Rail", "iron", [(-2.91, 1, z), (3.88, 1, z), (3.88, 1.94, z)], 0.021)
for i in range(53):
    x = -2.91 + 0.13 * i
    T("Rail", "iron", [(x, 1, 6.58), (x, 1, 7.3)], 0.009)
for k in [4.6, 5.1]:
    T("Rail", "iron", [(3.87, 1, k), (3.87, 1.96, k)], 0.018)
bx("chalk", 3.885, 3.92, 1.98, 7.72, 3, 6.4)
bx("chalk", 3.65, 3.88, 1, 1.74, 0.37, 4.28)
# Wrapped chair backs, lower tables and a rack of bins
for x in [-6.94, -5.58]:
    for u in [-0.23, 0.23]:
        T(
            "Wrap",
            "steel",
            [(x + u, -1.23, 0.2), (x + u, -1.22, 1.22), (x + u, -0.79, 1.25)],
            0.025,
        )
    bx(
        "rust" if x > -6 else "gray",
        x - 0.14,
        x + 0.14,
        -0.885,
        -0.864,
        1.23,
        1.47,
        "Insert",
    )
for x in [2.96, 3.56]:
    bx("gold", x - 0.17, x + 0.17, -0.95, -0.928, 0.939, 1.004, "Band")
    bx("clear", x - 0.225, x + 0.225, -0.971, -0.902, 0.63, 1.13, "Wrap")
bx("toffee", 2.06, 2.97, -1.93, -1.46, 0.51, 0.57, "Table")
for x in [2.1, 2.88]:
    for y in [-1.87, -1.5]:
        bx("peat", x, x + 0.046, y, y + 0.048, 0.19, 0.54, "Table")
loft(
    "Parcel",
    "turquoise",
    [
        (2.48, -1.67, 0.57, 0.28, 0.155),
        (2.48, -1.67, 0.66, 0.369, 0.22),
        (2.48, -1.67, 0.72, 0.29, 0.17),
    ],
)
for x in [-4.16, -3.68]:
    bx("steel", x, x + 0.04, 0.22, 0.65, 0.2, 2.31, "Rack")
for z in [0.62, 1.19, 1.8]:
    bx("gray", -4.17, -3.62, 0.21, 0.64, z, z + 0.023, "Rack")
    if z < 1.8:
        pot("Storage", "blue", -3.91, 0.42, z + 0.02, 0.2, 0.49)
# Wicker basket seat, transversely woven
for j in range(6):
    T(
        "Swing",
        "sand",
        [
            (-10.235, 0.555 + j * 0.036, 1.734 - 0.026 * j),
            (-10, 0.555 + j * 0.036, 1.689 - 0.023 * j),
            (-9.755, 0.555 + j * 0.036, 1.734 - 0.026 * j),
        ],
        0.008,
    )
for h in [1.8, 1.93, 2.11]:
    T("Swing", "wood", [(-10.24, 0.78, h), (-9.76, 0.78, h)], 0.008)
# J.J. wall fan and folding metal stand
T(
    "Fan",
    "steel",
    [(-0.11, 0.74, 1.65), (-0.11, 0.07, 1.65), (-0.33, 0.07, 1.78)],
    0.027,
)
for j in range(6):
    b.ring("Fan", "steel", -0.33, 1.78, 0.034 + 0.027 * j, 0.005, 0.043, 0.061, 20)
for i in range(10):
    a = i * pi / 5
    T(
        "Fan",
        "gray",
        [(-0.33, 0.03, 1.78), (-0.33 + 0.18 * sin(a), 0.03, 1.78 + 0.18 * cos(a))],
        0.006,
        4,
    )
for x in [0.13, 0.84]:
    T(
        "Stand",
        "iron",
        [(x, -0.65, 0.2), (x, -0.58, 1.07), (x, -0.31, 1.01), (x, -0.2, 0.21)],
        0.017,
    )
for z in [0.36, 0.58, 0.81, 1.03]:
    bx("peat", 0.1, 0.86, -0.67, -0.29, z, z + 0.024, "Stand")
# Stepped side parapet above the projecting end
bx("stone", 3.91, 5.16, 1.3, 1.56, 4.2, 4.57)
T("Pipe", "iron", [(3.94, 1.44, 4.18), (5.14, 1.44, 4.18)], 0.05)
board("Office", "office", 1.14, 3.49, 0.837, 6.32, 6.577)
b.finish(0)
