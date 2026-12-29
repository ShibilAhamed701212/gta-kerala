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
    green=0x23431E,
    leaf=0x739340,
    dark=0x233419,
    red=0xB33D40,
    blue=0x303D56,
    gold=0xD9A04A,
).items():
    b.mat(m, c, 0.36 if m == "steel" else 0.63)
b.mat("plaster", 0xC5C0B9, scan="cream_weathered", uv=5)
b.mat("lamp", 0xFFF4DA, emit=2)
b.mat("clear", 0x2B4146, 0.13, alpha=0.105)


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


b.mat("mirror", 0x74BAD9, 0.15, 0.23)
b.mat("fascia", 0x526775)
b.mat("denim", 0x54718C)
b.mat("polo", 0xE4D578)
b.far.update(
    "Shell Brand Mirror Mirror_panes LeftWindow RightWindow LeftSale LeftPrices RightSale RightPrices Shutter Turf Office".split()
)
b.far.add("Mirror panes")
B("Shell", "plaster", -5.26, 4.05, 2, 14, 0, 6.1)
for x in (-5.26, 3.85):
    B("Shell", "plaster", x, x + 0.2, 0.14, 2, 0.01, 6.1)
B("Shell", "iron", -5.26, 4.56, 0.04, 2.04, 2.38, 3.26)
b.panels(
    "Shell",
    "fascia",
    [-5.26 + i * 0.982 for i in range(11)],
    [2.38, 3.27],
    0.04,
    gap=0.006,
)
b.glazing(
    "Mirror", "iron", "mirror", -2.34, 3.87, 3.24, 5.29, 0.12, 9, [3.91, 4.56], 0.053
)
B("Shell", "fascia", -5.26, 4.05, 0.06, 2, 5.28, 6.11)
b.glazing("Office", "iron", "mirror", -4.99, -2.38, 3.25, 4.9, 0.82, [-3.22], [4.67])
B("Office", "iron", -5, -2.33, 0.64, 2, 4.9, 5.29)
for z in [3.29, 3.43, 3.73]:
    T("Ironwork", "black", [(-5.05, 0, z), (-2.34, 0, z)], 0.016)
for i in range(18):
    x = -5.04 + i * 0.15
    T("Ironwork", "black", [(x, 0, 3.26), (x, 0, 3.67)], 0.007, 5)
    T(
        "Ironwork",
        "black",
        [
            (x + 0.075 + 0.075 * cos(j * pi / 8), 0, 3.64 + 0.08 * sin(j * pi / 8))
            for j in range(9)
        ],
        0.007,
        5,
    )
    for s in [-1, 1]:
        T(
            "Ironwork",
            "black",
            [
                (x, 0, 3.58),
                (x + s * 0.063, 0, 3.46),
                (x, 0, 3.37),
                (x + s * 0.056, 0, 3.32),
                (x + s * 0.03, 0, 3.3),
            ],
            0.007,
            5,
        )
# Raised lettering with recessed R
b.ring("Brand", "white", -1.64, 2.88, 0.179, 0.062, -0.071, 0.016, 40)
for text, l, r in [
    ("F", -1.27, -1.01),
    ("F", -0.89, -0.63),
    ("E", -0.51, -0.2),
    ("S", 0.68, 1.0),
]:
    b.text("Brand", "white", text, l, r, 2.66, 3.1, -0.043, 0.043, "Liberation Sans")


# Build the stencil in strips around the negative letter space.
def slab(l, r, a, d):
    b.prism("Brand", "white", [(l, a), (r, a), (r, d), (l, d)], -0.058, 0.007)


slab(0, 0.61, 2.58, 2.68)
slab(0, 0.61, 3.11, 3.193)
slab(0, 0.108, 2.68, 3.11)
b.prism(
    "Brand",
    "white",
    [(0.205, 2.68), (0.403, 2.68), (0.298, 2.84), (0.205, 2.84)],
    -0.058,
    0.007,
)
arc = [
    (0.332 + 0.135 * cos(t * pi / 18), 2.975 + 0.135 * sin(t * pi / 18))
    for t in range(-8, 10)
]
b.prism(
    "Brand",
    "white",
    [(0.519, 2.68), (0.61, 2.68), (0.61, 3.11), *arc[::-1]],
    -0.058,
    0.007,
)
b.prism(
    "Brand",
    "white",
    [
        (0.205, 2.92),
        (0.32, 2.92),
        *[
            (0.32 + 0.054 * cos(t * pi / 12), 2.975 + 0.055 * sin(t * pi / 12))
            for t in range(-5, 7)
        ],
        (0.205, 3.03),
    ],
    -0.058,
    0.007,
)
b.text(
    "Brand",
    "white",
    "D R E S S  S T O R E",
    0.012,
    0.609,
    2.49,
    2.54,
    -0.026,
    0.03,
    "Helvetica",
)
for side, l, m, r in [("Left", -5.21, -3.61, -2.64), ("Right", -0.13, 1.5, 2.41)]:
    b.glazing(
        side + "Window", "iron", "clear", l, r, 0.015, 1.98, 0.074, 3, [], 0.037, 0.048
    )
    for c, a, d in [("Sale", l, m), ("Prices", m, r)]:
        B(side + c, "iron", a, d, 0.08, 0.2, 1.966, 2.36)
        board(side + c, "Mega" if c == "Sale" else c, a, d, 0.077, 1.98, 2.35)
    B("Turf", "green", l, r, 0.07, 1.53, 0, 0.075)
B("Shell", "wood", -2.64, -0.13, 0.09, 0.4, 2.18, 2.38)
B("Shell", "iron", -5.17, 2.41, 1.78, 2, 0.01, 2.38)
B("Shell", "iron", -5.17, 2.41, 0.12, 2, 2.35, 2.39)
for i in range(9):
    B("Lamps", "lamp", -5 + i * 0.84, -4.71 + i * 0.84, 0.51, 0.68, 2.337, 2.35)
B("Shutter", "black", 2.41, 3.86, 0.48, 0.66, 0.04, 2.38)
for i in range(58):
    B("Slats", "iron", 2.42, 3.84, 0.46, 0.485, 0.07 + 0.039 * i, 0.089 + 0.039 * i)
# Pivot door opens inward
for l, r in [(-2.64, -1.41), (-0.93, -0.13)]:
    B("Door", "clear", l, r, 0.081, 0.098, 0.085, 2.17)
for z in [0.12, 2.12]:
    T("Door", "wood", [(-1.42, 0.1, z), (-1.07, 0.94, z)], 0.045)
F(
    "Door",
    "clear",
    [(-1.42, 0.1, 0.12), (-1.07, 0.94, 0.12), (-1.07, 0.94, 2.12), (-1.42, 0.1, 2.12)],
)
T(
    "Door",
    "steel",
    [
        (-1.17, 0.69, 0.91),
        (-1.24, 0.69, 0.91),
        (-1.24, 0.69, 1.19),
        (-1.17, 0.69, 1.19),
    ],
    0.016,
)
B("Turf", "green", -2.64, -0.13, 0.1, 2, 0, 0.09)
for m in ["Check", "Stripe"]:
    b.sign(m, f"sign_offers_{m}.png")
    b.printed.remove(m)
    b.scale[m] = 0.21 if m == "Check" else 0.4


def mannequin(x, m, pants):
    c = "Display"

    def shape(mat, rows):
        loft(c, mat, [(x + a, 0.46 + y, z, w, d) for z, a, y, w, d in rows])

    for s in (-1, 1):
        a = s * 0.116
        shape(
            "white",
            [
                (0.08, a, -0.06, 0.049, 0.115),
                (0.129, a, -0.05, 0.048, 0.107),
                (0.201, a, 0, 0.036, 0.046),
            ],
        )
        shape(
            pants,
            [
                (0.16, a, 0, 0.06, 0.058),
                (0.25, a, 0, 0.057, 0.065),
                (0.5, a * 0.88, -0.02, 0.068, 0.078),
                (0.53, a * 0.88, 0, 0.065, 0.08),
                (0.84, a * 0.74, 0, 0.092, 0.095),
                (0.92, a * 0.72, 0, 0.084, 0.109),
            ],
        )
        shape(
            "white",
            [
                (0.85, s * 0.25, -0.05, 0.018, 0.029),
                (0.93, s * 0.259, -0.04, 0.027, 0.048),
                (1, s * 0.25, 0, 0.025, 0.038),
                (1.16, s * 0.255, 0, 0.045, 0.05),
                (1.34, s * 0.22, 0, 0.053, 0.06),
            ],
        )
        shape(
            m,
            [
                (1.203, s * 0.241, 0, 0.058, 0.069),
                (1.37, s * 0.212, 0, 0.07, 0.09),
                (1.46, s * 0.181, 0, 0.046, 0.066),
            ],
        )
        T(
            c,
            m,
            [
                (x, 0.304, 1.315),
                (x + s * 0.077, 0.332, 1.43),
                (x + s * 0.062, 0.39, 1.501),
            ],
            0.024,
        )
    shape(
        m,
        [
            (0.925, 0, 0, 0.195, 0.143),
            (0.967, 0, 0, 0.195, 0.14),
            (1, 0, 0, 0.173, 0.115),
            (1.076, 0, 0, 0.166, 0.114),
            (1.315, 0, 0, 0.211, 0.139),
            (1.425, 0, 0, 0.207, 0.116),
            (1.493, 0, 0, 0.078, 0.082),
        ],
    )
    shape(
        "white",
        [
            (1.43, 0, 0, 0.061, 0.058),
            (1.54, 0, 0, 0.053, 0.061),
            (1.557, 0, -0.034, 0.066, 0.077),
            (1.656, 0, 0, 0.089, 0.108),
            (1.68, 0, 0, 0.084, 0.101),
        ],
    )
    for j in range(5):
        b.ring(c, "white", x, 1.118 + j * 0.061, 0, 0.008, 0.314, 0.33, 8)


for x, m, pants in [
    (-4.74, "black", "gray"),
    (-3.92, "polo", "black"),
    (-3.19, "wood", "iron"),
    (0.76, "black", "blue"),
    (1.47, "Check", "denim"),
    (2, "Stripe", "iron"),
]:
    mannequin(x, m, pants)
for x in [-2.34, -2.18, -2.02, -1.86, -0.75, -0.57, -0.39]:
    T("Rack", "steel", [(x, 0.31, 0.37), (x, 0.31, 2.26)], 0.007)
    for i in range(4):
        z = 1.84 - 0.29 * i
        m = ["white", "blue", "red", "gray", "black"][(i + int(-10 * x)) % 5]
        if x < -1:
            loft(
                "Caps",
                m,
                [
                    (x, 0.27, z, 0.074, 0.08),
                    (x, 0.27, z + 0.059, 0.068, 0.071),
                    (x, 0.27, z + 0.1, 0.024, 0.023),
                ],
            )
            loft(
                "Caps",
                m,
                [(x, 0.211, z - 0.013, 0.066, 0.079), (x, 0.211, z, 0.066, 0.079)],
            )
        else:
            loft(
                "Slippers",
                m,
                [
                    (x, 0.28, z - 0.116, 0.032, 0.022),
                    (x, 0.28, z, 0.057, 0.024),
                    (x, 0.28, z + 0.093, 0.048, 0.025),
                    (x, 0.28, z + 0.111, 0.022, 0.016),
                ],
            )
            T(
                "Slippers",
                "cream",
                [(x - 0.04, 0.26, z), (x, 0.213, z + 0.061), (x + 0.04, 0.26, z)],
                0.011,
            )
for x, z, i, a in [
    (-5, 1.7, 2, 0),
    (-4.05, 1.7, 1, 0.65),
    (-4.07, 1.25, 0, 0),
    (-4.08, 0.58, 2, -0.42),
    (-2.9, 1.69, 0, 0),
    (-3, 1.1, 4, 0.57),
    (-2.8, 0.28, 3, 0),
    (-0.86, 1.91, 3, 0),
    (-0.37, 1.91, 1, 0),
    (-0.62, 1.23, 4, -0.55),
    (-0.49, 0.43, 2, 0.55),
    (0.03, 1.71, 4, 0),
    (0.05, 1.16, 0, 0.5),
    (0.04, 0.61, 3, -0.44),
    (0.57, 0.3, 1, 0.59),
    (1, 1.72, 2, -0.44),
    (0.97, 1.02, 1, 0.41),
    (1.08, 0.4, 3, -0.38),
    (2.19, 1.74, 1, 0),
    (2.07, 0.55, 4, -0.5),
]:
    printface(
        "Tickets",
        "Tag" + str(i),
        [
            (x + u * cos(a) - v * sin(a), 0.055, z + u * sin(a) + v * cos(a))
            for u, v in [(-0.1, -0.17), (0.1, -0.17), (0.1, 0.17), (-0.1, 0.17)]
        ],
    )
for i in range(24):
    x = -5 + 0.408 * i
    z = 1.8 + 0.21 * sin(i * 0.78)
    T(
        "Fairy lights",
        "steel",
        [(x, -0.11, z), (x, -0.11, 5.32), (x, 0.09, 5.32)],
        0.003,
        4,
    )
    for j in range(14):
        t = z + j * 0.223
        B("Fairy lights", "white", x - 0.006, x + 0.006, -0.12, -0.11, t, t + 0.02)
    b.ring("Fairy lights", "steel", x, z, 0.026, 0.008, -0.126, -0.107, 8)
for i in range(32):
    for j in range(6):
        x = -5.25 + 0.31 * i
        y = 0.1 - 0.31 * j
        F(
            "Apron",
            "cream" if (i + j) % 2 else "wood",
            [(x, y - 0.31, 0), (x + 0.31, y - 0.31, 0), (x + 0.31, y, 0), (x, y, 0)],
        )

B("Threshold", "white", -2.63, -0.14, 0.02, 0.11, 0, 0.091)
for x in (-1.41, -0.93):
    T(
        "Door",
        "steel",
        [(x, 0.082, 0.92), (x, 0.016, 0.92), (x, 0.016, 1.19), (x, 0.082, 1.19)],
        0.012,
    )
for i in range(3):
    z = 1.19 + 0.16 * i
    B("Office decal", "blue", -4.92, -2.47, 0.791, 0.81, z + 2.27, z + 2.31)
for x in (-4.25, -3.56, -2.99, -2.25, -0.55, 0.34, 1.28, 2.31):
    for z in (0.85, 1.44):
        b.ring("Stickers", "red" if x < 0 else "blue", x, z, 0, 0.041, 0.055, 0.067, 12)
        B("Stickers", "white", x - 0.035, x + 0.035, 0.047, 0.052, z - 0.007, z + 0.007)
for x in (-5.2, -2.69, -0.15, 2.39):
    B("Window sill", "iron", x, x + 0.049, 0.039, 0.14, 0, 2.35)
for l, r in [(-5.2, -2.64), (-0.13, 2.41)]:
    B("Window sill", "iron", l, r, 0.05, 0.116, 0, 0.051)
b.finish(0)
