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
    white=0xC3D0CC,
    black=0x161923,
    iron=0x30363D,
    steel=0x989FA0,
    gray=0x767E83,
    cream=0xE1CDA6,
    wood=0x986045,
    green=0x43702E,
    leaf=0x4D6838,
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


b.mat("navy", 0x172C36, 0.35, 0.12)
b.mat("champagne", 0xABAA7E, 0.43, 0.18)
b.mat("silver", 0xB7C5CF, 0.33, 0.34)
b.mat("slate", 0x202A2C, 0.5)
b.mat("glass", 0x394749, 0.13, 0.18, alpha=0.3)
b.mat("shadow", 0x172729, 0.42)
b.mat("granite", 0xA58C74, scan="monsoon_concrete", uv=2)
b.mat("stone", 0xB7AE9E, scan="forecourt", uv=4)
b.mat("hoarding", 0x81513C, 0.79)
b.mat("yellow", 0xE7B536)
b.mat("charcoal", 0x424E51, 0.4)
b.mat("boxleaf", 0x2D492F)
b.mat("smallleaf", 0x526948)
b.far.update(
    "Shell Header Return Wall Wing Name Corner Emblem Glass Shop Canopy Columns Beds Hedge Steps Stair Tower Signpost Roof Side".split()
)


def side(x, y, z):
    return y, -x, z


def trays(c, xs, zs, y, materials, M=None):
    for i, (l, r) in enumerate(zip(xs, xs[1:])):
        b.panels(c, materials[i % len(materials)], [l, r], zs, y, 0.034, 0.013, M)


# Corner origin is the leading upper corner. The rear shop is stepped back twice.
B("Shell", "navy", 0.012, 10.475, 0.018, 5.714, 5, 9.221)
B("Shell", "navy", 0.014, 2.493, 0.951, 5.704, 2.731, 5.005)
B("Shell", "plaster", -0.01, 10.47, 5.68, 13.7, 0.01, 9.129)
B("Shell", "plaster", -2.55, 0.03, 5.716, 13.7, 0.04, 9.123)
B("Shell", "iron", -4.09, -2.534, 6.255, 13.7, 0.02, 8.64)
B("Shell", "navy", 10.22, 10.466, 0.51, 5.78, 0, 5.01)
fields = ["champagne", "navy"]
levels = [5, 6.088, 7.164, 8.215, 9.226]
trays("Header", [i * 0.856 for i in range(12)] + [10.478], levels, 0.022, fields)
trays(
    "Return",
    [-5.67, -4.912, -4.095, -3.3, -2.48, -1.64, -0.824, 0],
    levels,
    0.024,
    ["navy", "champagne"],
    side,
)
# Return is perpendicular to header
trays(
    "Return",
    [-5.67, -4.91, -4.095, -1.57, -0.91],
    [2.73, 3.29, 3.86, 4.43, 5],
    0.024,
    ["navy", "champagne"],
    side,
)
trays("Emblem", [0, 0.34, 2.137, 2.49], [2.73, 3.295, 3.86, 4.43, 5], 0.947, fields)
board("Corner", "Boy", 0.365, 2.105, 0.871, 2.77, 4.935)
printface(
    "Emblem",
    "Boy",
    [
        (-0.035, y, z)
        for y, z in [(3.95, 2.77), (1.64, 2.77), (1.64, 4.95), (3.95, 4.95)]
    ],
)
B("Shell", "white", 0.008, 2.474, 0.94, 5.692, 2.698, 2.73)
for x in [0.33, 2.16]:
    for y in [1.11, 3.7, 5.25]:
        B("Recess", "steel", x, x + 0.073, y, y + 0.093, 2.683, 2.696)
trays(
    "Wing",
    [-2.553, -1.682, -0.848, 0.001],
    [4.8, 5.91, 6.97, 8.06, 9.137],
    5.702,
    fields,
)
trays(
    "Side",
    [-4.089, -3.284, -2.544],
    [4.58, 5.6, 6.63, 7.65, 8.67],
    6.252,
    ["navy", "champagne"],
)
trays(
    "Side",
    [-13.7, -12.61, -11.52, -10.43, -9.34, -8.25, -7.16, -6.22],
    [4.58, 5.6, 6.63, 7.65, 8.67],
    -4.07,
    fields,
    side,
)
B("Wall", "white", -2.553, 2.491, 5.632, 5.704, 0.64, 4.799)
B("Wall", "white", 2.4, 2.55, 0.923, 5.665, 0.64, 2.716)
B("Shell", "granite", -4.12, 2.55, 5.044, 6.31, 0, 0.651)
B("Shell", "granite", 0.015, 2.53, 1.05, 5.06, 0, 0.65)
for x in [-0.22, 0.51, 0.77, 1.1]:
    b.ring("Recess", "iron", x, 2.468, 0, 0.043, 5.598, 5.64, 10)
for i in range(3):
    x = -3.99 + 0.465 * i
    B("Side", "shadow", x, x + 0.462, 6.18, 6.26, 0.65, 4.586)
    B("Side", "silver", x, x + 0.026, 6.14, 6.19, 0.65, 4.586)
for z in [2.55, 3.11, 4.14]:
    B("Side", "gray", -4.09, -2.55, 6.17, 6.206, z, z + 0.029)
B("Side", "white", -3.97, -2.55, 5.18, 6.24, 2.41, 2.511)
B("Side", "white", -3.98, -3.911, 5.18, 5.26, 0.63, 2.46)
# Raised metal characters with separate mountings
for c, l, r in [
    ("B", 5.16, 5.746),
    ("H", 6.12, 6.737),
    ("I", 7.04, 7.224),
    ("M", 7.564, 8.342),
    ("A", 8.68, 9.438),
]:
    b.text("Name", "silver", c, l, r, 5.172, 5.847, -0.075, 0.094, "Helvetica")
    B("Mount", "iron", l + 0.08, r - 0.08, -0.082, 0.012, 5.461, 5.51)
# Glazed double-height hall, interior ceiling tracks, counter and two entrance leaves
B("Shop", "shadow", 2.5, 10.23, 4.81, 5.723, 0.65, 5.01)
B("Shop", "slate", 2.46, 10.35, 0.57, 5.5, 0, 0.895)
B("Shop", "iron", 2.503, 10.291, 0.46, 4.94, 4.734, 5)
B("Shop", "white", 2.55, 10.27, 0.715, 4.87, 2.697, 3.075)
B("Columns", "silver", 2.467, 2.922, 0.443, 1.016, 0, 4.998)
for z in [1.35, 2.23, 3.15, 4.06]:
    B("Joints", "iron", 2.465, 2.924, 0.434, 0.45, z, z + 0.014)
B("Columns", "white", 2.507, 2.925, 0.375, 0.488, 4.13, 4.997)
for x in [7.49, 9.934]:
    B("Columns", "white", x, x + 0.218, 0.815, 1.177, 0.87, 4.85)
for l, r in [(2.921, 7.5), (7.677, 10.137)]:
    for i in range(4):
        x = l + i * (r - l) / 4
        X = x + (r - l) / 4
        for c, z, h in [("Glass", 3.369, 4.725), ("Shop", 0.9, 2.73)]:
            F(c, "glass", [(x, 0.774, z), (X, 0.774, z), (X, 0.774, h), (x, 0.774, h)])
            B("Mullions", "iron", x, x + 0.015, 0.749, 0.782, z, h)
for x in [6.54, 6.65]:
    T(
        "Handles",
        "silver",
        [(x, 0.77, 1.421), (x, 0.67, 1.43), (x, 0.67, 1.95), (x, 0.77, 1.96)],
        0.016,
    )
for x in [3.58, 8.42]:
    b.prism(
        "Display",
        "white",
        [(x, 3.312), (x + 0.47, 3.312), (x + 0.535, 3.805), (x - 0.063, 3.805)],
        0.81,
        1.13,
        True,
    )
for x in [3.85, 6.41, 9.27]:
    for z in [2.671, 4.709]:
        for j in range(12):
            B(
                "Lighting",
                "lamp",
                x,
                x + 0.035,
                0.92 + 0.316 * j,
                1 + 0.316 * j,
                z,
                z + 0.02,
            )
for i in range(16):
    x = 3.11 + i * 0.426
    B("Display", "wood", x, x + 0.372, 4.676, 4.848, 1.079, 2.516)
    B("Display", "cream", x + 0.042, x + 0.328, 4.65, 4.707, 1.141, 2.448)
    b.ring(
        "Chains", "gold", x + 0.185, 2.09, 0.111, 0.012, 4.624, 4.651, 14, pi, 2 * pi
    )
B("Display", "wood", 3.18, 6.079, 1.971, 2.397, 0.895, 1.414)
B("Display", "silver", 3.18, 6.079, 1.971, 2.397, 1.413, 1.457)
# Canopy stands on white posts. The laminated top has six cross braces.
B("Canopy", "white", 2.881, 10.253, -0.399, -0.275, 3.137, 3.37)
B("Canopy", "white", 2.881, 10.253, 0.661, 0.78, 3.137, 3.37)
for x in [2.881, 10.13]:
    B("Columns", "white", x, x + 0.12, -0.393, -0.271, 0, 3.27)
for i in range(7):
    x = 2.92 + i * 1.208
    B("Canopy", "white", x, x + 0.061, -0.347, 0.777, 3.157, 3.246)
B("Canopy", "clear", 2.91, 10.231, -0.329, 0.751, 3.251, 3.29)
for i in range(8):
    y = -1.575 + 0.274 * i
    B("Stair", "slate", 6.119, 8.532, y, y + 0.277, 0, 0.112 * (i + 1))
for x in [6.18, 8.51]:
    for y, z in [(-1.51, 0.103), (-0.554, 0.436), (0.432, 0.88)]:
        T("Rail", "silver", [(x, y, z), (x, y, z + 0.74)], 0.031)
    T("Rail", "silver", [(x, -1.52, 0.84), (x, 0.471, 1.628)], 0.035)
    T("Rail", "silver", [(x, -1.52, 0.41), (x, 0.471, 1.198)], 0.016)
for c, l, r in [("Hedge", 3.025, 6.099), ("Beds", 8.593, 10.205)]:
    B("Steps", "slate", l, r, -0.801, 0.14, 0, 0.15)
    B(c, "slate", l, r, -0.801, 0.139, 0.148, 0.257)
    B(c, "boxleaf", l + 0.055, r - 0.051, -0.711, 0.11, 0.255, 1.58)
    b.shrub(
        "Leaves",
        ["boxleaf", "smallleaf", "dark"],
        l,
        r,
        -0.824,
        -0.67,
        0.198,
        1.54,
        3400,
    )
    b.shrub(
        "Leaves", ["boxleaf", "smallleaf", "dark"], l, r, -0.78, 0.14, 1.52, 0.24, 1450
    )
    for x in [l + 0.14, (r + l) / 2, r - 0.14]:
        for j in range(13):
            d = cos(j * 2.4) * 0.209
            T(
                "Grasses",
                "leaf",
                [
                    (x, -0.81, 0.19),
                    (x + d * 0.416, -0.88, 0.419),
                    (x + d, -0.92, 0.435 + 0.132 * sin(j)),
                ],
                0.013,
                4,
            )
# Roadside sign. Rotate all four inscriptions about the square centre.
# Sign width from the close view, with depth limited by the next sightline
px, py = -7.007, -1.917


def scale_sign(x, y, z):
    return (px + 0.77 * x, py + 0.77 * y, 0.363 + 0.77 * z)


B("Signpost", "charcoal", px - 0.16, px + 0.16, py - 0.16, py + 0.16, 0, 2.27)
for m, z, h in [("charcoal", 2.17, 6.021), ("yellow", 6.021, 7.154)]:
    B("Tower", m, -0.521, 0.521, -0.521, 0.521, z, h, M=scale_sign)
for i in range(4):

    def rotate(x, y, z):
        a = i * pi / 2
        return scale_sign(x * cos(a) - y * sin(a), y * cos(a) + x * sin(a), z)

    for j, letter in enumerate("BHIMA"):
        w = [0.241, 0.251, 0.073, 0.302, 0.284][j]
        z = 5.407 - 0.714 * j
        b.text(
            "Tower",
            "white",
            letter,
            -w,
            w,
            z,
            z + 0.537,
            -0.535,
            0.089,
            "Helvetica",
            M=rotate,
        )
    for m, z, h, w in [("Crown", 6.039, 7.138, 0.507), ("Band", 2.19, 2.461, 0.543)]:
        printface(
            "Tower",
            m,
            [rotate(x, -0.546, d) for x, d in [(-w, z), (w, z), (w, h), (-w, h)]],
        )
    B("Tower", "black", -0.559, 0.559, -0.547, -0.49, 2.161, 2.472, M=rotate)


# Oblique rooftop hoarding, supported by channel posts
def roof(x, y, z):
    return (-1.855 + x * 0.891 + y * 0.454, 8.838 - x * 0.454 + y * 0.891, z)


B("Roof", "hoarding", 0, 9.12, 0, 0.127, 9.644, 14.233, M=roof)
b.text(
    "Roof",
    "cream",
    "Pure as love.",
    4.34,
    8.687,
    13.394,
    13.89,
    -0.012,
    0.021,
    "Helvetica",
    M=roof,
)
for x in [0.152, 3.04, 6.08, 8.915]:
    B("Roof", "iron", x, x + 0.09, 0.072, 0.207, 9.074, 14.15, M=roof)
    T("Struts", "iron", [roof(x, 0.168, 12.81), roof(x, 2.4, 9.103)], 0.064)

B("Court", "stone", -7.53, 10.46, -2.612, 5.68, -0.089, -0.003)
B("Signpost", "granite", px - 0.45, px + 0.47, py - 0.53, py + 0.51, 0, 0.293)
b.shrub(
    "Grass",
    ["green", "smallleaf", "dark"],
    px - 0.475,
    px + 0.46,
    py - 0.57,
    py + 0.5,
    0.24,
    0.242,
    890,
)


# Empty moulded chairs left in the sheltered waiting area
def chair(x, y, z, m):
    for i in [-1, 1]:
        for j in [-1, 1]:
            T(
                "Chairs",
                m,
                [
                    (x + i * 0.188, y + j * 0.195, z),
                    (x + i * 0.152, y + j * 0.139, z + 0.38),
                ],
                0.022,
                6,
            )
        T(
            "Chairs",
            m,
            [
                (x + i * 0.18, y - 0.142, z + 0.38),
                (x + i * 0.19, y - 0.142, z + 0.546),
                (x + i * 0.19, y + 0.17, z + 0.547),
                (x + i * 0.178, y + 0.216, z + 0.747),
            ],
            0.019,
            6,
        )
    B("Chairs", m, x - 0.183, x + 0.183, y - 0.185, y + 0.185, z + 0.362, z + 0.411)
    for j in range(-3, 4):
        T(
            "Chairs",
            m,
            [
                (x + j * 0.048, y + 0.155, z + 0.403),
                (x + j * 0.054, y + 0.22, z + 0.757),
            ],
            0.014,
            6,
        )
    T(
        "Chairs",
        m,
        [
            (x - 0.176, y + 0.215, z + 0.723),
            (x - 0.117, y + 0.231, z + 0.78),
            (x + 0.118, y + 0.231, z + 0.78),
            (x + 0.18, y + 0.215, z + 0.732),
        ],
        0.031,
    )


for x, m in [(0.716, "wood"), (1.223, "wood"), (1.72, "iron"), (2.211, "wood")]:
    chair(x, 1.492, 0.651, m)
chair(-0.225, 1.486, 0, "wood")
# Glazed return down the side lane and silver door surround
for j in range(7):
    y = 6.253 + j * 1.05
    B("Side", "shadow", -4.128, -4.086, y, y + 1.043, 0.125, 4.581)
    B("Side", "iron", -4.152, -4.121, y, y + 0.032, 0, 4.58)
    for z in [0.561, 1.878, 3.018, 4.154]:
        B("Side", "iron", -4.146, -4.118, y, y + 1.05, z, z + 0.038)
B("Side", "iron", -3.81, -2.68, 6.077, 6.18, 0.657, 2.34)
B("Side", "glass", -3.786, -2.702, 6.037, 6.06, 0.686, 2.28)
B("Side", "steel", -3.22, -3.19, 6.004, 6.054, 0.686, 2.29)
B("Shop", "white", 2.93, 10.131, 0.735, 0.81, 3.068, 3.369)
B("Shop", "white", 2.924, 10.18, 0.672, 0.744, 2.728, 3.136)
B("Shop", "slate", 2.924, 10.18, 0.442, 0.744, 4.743, 4.788)
for j in range(3):
    B("Shop", "steel", 2.95, 10.087, 0.436, 0.484, 4.751 + j * 0.061, 4.764 + j * 0.061)
for x in [4.62, 7.361]:
    T("Lighting", "white", [(x, 0.841, 4.687), (x, 4.61, 4.687)], 0.009)
for i in range(14):
    x = 3.14 + i * 0.244
    B("Notice", "steel", x, x + 0.143, 0.753, 0.765, 2.455, 2.498)
for x in [6.39, 6.74]:
    B("Notice", "white", x, x + 0.108, 0.735, 0.746, 2.482, 2.533)
for x in [6.563, 6.644]:
    B("Handles", "silver", x, x + 0.014, 0.716, 0.74, 0.916, 2.687)
B("Display", "iron", 3.17, 5.93, 1.07, 1.39, 0.91, 1.64)
for j in range(7):
    x = 3.28 + j * 0.38
    B("Display", "cream", x, x + 0.256, 1.02, 1.061, 1.15, 1.56)
    b.ring("Chains", "gold", x + 0.129, 1.44, 0.098, 0.008, 0.99, 1.039, 12, pi, 2 * pi)
b.finish(0)
