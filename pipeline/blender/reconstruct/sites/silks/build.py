"""MG Road, Kasaragod. Coordinates in metres, pavement z=G. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Aramana Silks Bazar", name)
box = b.box


def print_board(c, key, x, r, z, t, y):
    b.sign(key, f"sign_{name}_{key}.png")
    box(c, "iron", x, r, y, y + 0.115, z, t, "f")
    b.face(
        c,
        key,
        [(x, y, z), (r, y, z), (r, y, t), (x, y, t)],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )


b.mat("plaster", 0xB1AB9A, scan="cream_weathered", uv=3)
b.mat("paving", 0x93897B, scan="forecourt", uv=2.4)
b.mat("iron", 0x363339, 0.55, 0.3)
b.mat("dark", 0x141319, 0.95)
b.mat("milk", 0xE4E0D8)


def paints(**colours):
    for m, h in colours.items():
        b.mat(m, h)


b.mat("steel", 0xB8B7AB, 0.28, 0.74)
b.mat("glass", 0x344548, 0.14, 0.04, alpha=0.34)
b.mat("lamp", 0xE6F2FF, emit=1.65)


def rect(c, m, x, r, z, t, y):
    b.face(c, m, [(x, y, z), (r, y, z), (r, y, t), (x, y, t)])


def drip(a, d, z, y, count, length):
    for i in range(count):
        x = random.uniform(a, d)
        w = random.uniform(0.004, 0.021)
        b.face(
            "Wear",
            "grime",
            [
                (x, y, z),
                (x + w * 0.34, y, z - random.random() ** 3 * length),
                (x + w, y, z),
            ],
        )


def mannequin(c, x, hue, trim, y=2.25, veil=False, short=False):
    def lathe(m, profile, n=12):
        for (z, r), (t, s) in zip(profile, profile[1:]):

            def p(i, z, r):
                a = math.tau * i / n
                return (x + r * math.cos(a), y + 0.68 * r * math.sin(a), z)

            for i in range(n):
                b.face(c, m, [p(i, z, r), p(i + 1, z, r), p(i + 1, t, s), p(i, t, s)])

    lathe(
        "milk",
        [
            (1.68, 0.062),
            (1.79, 0.06),
            (1.85, 0.092),
            (1.98, 0.105),
            (2.04, 0.068),
            (2.054, 0),
        ],
        9,
    )
    z = 0.7 if short else 0.115
    lathe(
        hue,
        [
            (z, 0.312),
            (z + 0.18, 0.259),
            (1.06, 0.16),
            (1.29, 0.128),
            (1.56, 0.184),
            (1.703, 0.17),
            (1.744, 0.064),
        ],
    )
    lathe(trim, [(z + 0.06, 0.302), (z + 0.096, 0.289)])
    lathe(trim, [(1.264, 0.139), (1.31, 0.141)])
    for side in [-1, 1]:
        b.tube(
            "Hardware",
            "milk",
            [
                (x + 0.085 * side, y - 0.117, 0.064),
                (x + 0.085 * side, y, 0.075),
                (x + 0.085 * side, y, 0.88 if short else 0.172),
            ],
            0.049,
            6,
        )
        b.tube(
            c,
            hue,
            [
                (x + 0.154 * side, y, 1.64),
                (x + 0.229 * side, y, 1.36),
                (x + 0.206 * side, y - 0.11, 1.19),
            ],
            0.061,
            7,
        )
        b.tube(
            c,
            "milk",
            [(x + 0.206 * side, y - 0.11, 1.19), (x + 0.16 * side, y - 0.14, 1.13)],
            0.036,
            6,
        )
        if veil:
            b.tube(
                c,
                trim,
                [
                    (x, y, 2.02),
                    (x + 0.106 * side, y, 1.93),
                    (x + 0.2 * side, y - 0.06, 1.64),
                    (x + 0.226 * side, y - 0.141, 0.75),
                ],
                0.065,
                6,
            )
    for j in range(-4, 5):
        u = j / 5
        v = math.sqrt(1 - u * u)
        b.tube(
            "Folds",
            hue,
            [(x + 0.309 * u, y - 0.213 * v, z), (x + 0.169 * u, y - 0.113 * v, 1.055)],
            0.012,
            5,
        )
    for j in range(5):
        for k in range(7):
            a = math.pi * (1.095 + k * 0.135)
            r = 0.226 - j * 0.014
            X = x + r * math.cos(a)
            Y = y + r * 0.72 * math.sin(a) - 0.01
            Z = 0.37 + 0.135 * j
            if Z > z:
                b.face(
                    "Folds",
                    trim,
                    [
                        (X - 0.012, Y, Z),
                        (X, Y, Z - 0.024),
                        (X + 0.012, Y, Z),
                        (X, Y, Z + 0.024),
                    ],
                )


W = 10
G = -0.18
paints(
    gold=0xE1C266,
    ruby=0xBF3728,
    copper=0xAF8850,
    grey=0x6B7372,
    cloud=0xCAD3D6,
    shade=0x586268,
    grime=0x655644,
    beige=0xFFDE95,
    sage=0x70A260,
    rose=0xB8585D,
    wine=0x8C3634,
    orchid=0x80536A,
    mint=0xE4FFD9,
    rust=0xC97955,
    navy=0x36375A,
)
box("Body", "plaster", 0, W, 6, 21.22, G, 8.83)
for x in (0, 9.41):
    box("Side", "plaster", x, x + 0.59, 1.82, 6, G, 8.83)
box("Interior", "dark", 0.33, 9.42, 5.92, 6.02, 0, 2.81)
box("Floor", "milk", 0, 9.2, 2.45, 6, G, 0)
box("Step", "milk", 0.02, 9.2, 1.31, 2.45, G, 0)
box("Soffit", "copper", 0, W, 0.02, 5.99, 2.71, 4.25)
b.panels(
    "Cladding",
    "gold",
    [1.226 * i for i in range(8)] + [10],
    [2.706, 4.24],
    0,
    gap=0.014,
)
b.text(
    "Aramana",
    "ruby",
    "Aramana",
    2.41,
    7.32,
    3.45,
    4.08,
    -0.04,
    0.099,
    "Helvetica.ttc",
    bold=0.009,
    spacing=1.11,
)
b.text(
    "Silks",
    "milk",
    "SILKS",
    3.82,
    5.98,
    2.86,
    3.23,
    -0.04,
    0.102,
    "Helvetica.ttc",
    spacing=1.12,
)
# Hand shaped rising cursive strokes of the smaller Bazar sign.
a = [
    (0, 27),
    (7, 17),
    (20, 6),
    (23, 9),
    (10, 29),
    (6, 32),
    (1, 30),
    (0, 26),
    (6, 16),
    (23, 6),
    (18, 23),
    (18, 32),
    (27, 24),
]
for stroke in [
    [
        (0, 30),
        (13, 14),
        (28, 7),
        (37, 9),
        (38, 15),
        (29, 25),
        (9, 36),
        (32, 31),
        (43, 34),
        (44, 41),
        (34, 54),
        (22, 60),
        (14, 59),
        (12, 52),
        (19, 21),
    ],
    [(46 + i, 6 + j) for i, j in a],
    [
        (72, 27),
        (78, 12),
        (93, 12),
        (77, 30),
        (88, 32),
        (88, 43),
        (82, 57),
        (77, 58),
        (80, 46),
        (99, 22),
    ],
    [(98 + i, 4 + j) for i, j in a],
    [(123, 29), (132, 9), (130, 18), (149, 7), (145, 22), (146, 30), (155, 21)],
]:
    b.tube(
        "Bazar",
        "ruby",
        [
            (7.28 + i * 0.01095, -0.102, 3.49 - j * 0.0104 + i * 0.00168)
            for i, j in stroke
        ],
        0.042,
        8,
    )
for c, x, r in [
    ("Start", 0.24, 0.54),
    ("West", 3.28, 3.63),
    ("East", 5.77, 5.95),
    ("Terminal", 8.73, 9.04),
]:
    box(c, "copper", x, r, 1.71, 2.06, 0, 2.74)
    box(c, "gold", x + 0.05, r - 0.03, 1.69, 1.72, 0, 2.74)
for a, r in [(0.55, 3.36), (5.94, 8.74)]:
    b.glazing("Windows", "copper", "glass", a, r, 0, 2.73, 1.81, 2, fw=0.024)
for x, k in [(3.72, 1), (5.77, -1)]:
    M = lambda u, y, z: (x + 0.29 * u * k - y, u + 1.78, z)
    b.glazing("Open door", "copper", "glass", 0, 0.97, 0, 2.64, 0, 1, M=M)
    box("Handles", "steel", 0.82, 0.86, -0.082, 0.072, 0.88, 1.46, M=M)
for i, x in enumerate([1.22, 1.84, 2.54, 3.99, 4.22, 6.22, 6.73, 7.35, 7.96, 8.49]):
    mannequin(
        "Display" if i >= 5 else "Left rack",
        x,
        [
            "orchid",
            "rose",
            "sage",
            "milk",
            "wine",
            "rose",
            "gold",
            "mint",
            "wine",
            "rust",
        ][i],
        [
            "beige",
            "gold",
            "milk",
            "gold",
            "gold",
            "beige",
            "wine",
            "mint",
            "gold",
            "beige",
        ][i],
        2.25 if i != 4 else 2.91,
        5 <= i <= 8,
        i == 3,
    )
for i in range(12):
    x = 0.9 + i * 0.682
    box("Hardware", "lamp", x, x + 0.09, 2.24, 2.36, 2.68, 2.71)
    for j in range(4):
        box(
            "Stock",
            ["sage", "ruby", "gold", "navy"][(i + j) % 4],
            x,
            x + 0.49,
            4.83,
            5.2,
            0.65 + j * 0.186,
            0.817 + j * 0.186,
        )
print_board("Offer", "sale", 6.7, 7.22, 2.01, 2.21, 1.76)
# Recessed tower and horizontal cassette joints.
box("Backing", "shade", 0.58, 9.44, 1.93, 6, 4.24, 8.82)
box("Parapet", "grey", 0.57, 9.45, 0.28, 6, 8.63, 8.86)
b.panels(
    "Louvers",
    "grey",
    [8.17, 9.43],
    [4.19 + 0.28 * i for i in range(17)],
    0.44,
    gap=0.029,
)
b.panels(
    "Left panels", "cloud", [1.36, 2.92], [4.39, 5.46, 6.45, 7.47, 8.66], 0.44, gap=0.04
)
for x in (2.93, 3.46, 7.45, 7.89):
    box("Upright", "grey", x, x + 0.279, 0.39, 1.91, 4.24, 8.71)
box("Crossbeam", "grey", 3.79, 7.27, 0.426, 0.56, 5.36, 5.91)
b.glazing("Tower", "shade", "glass", 3.73, 7.45, 4.25, 8.66, 0.71, 1, [5.3, 5.89])
for i in range(20):
    x = 4.62 + i * 0.107
    box("Curtains", "beige", x, x + 0.1, 0.96 + (i % 2) * 0.073, 1.19, 4.57, 5.369)
for i in range(24):
    x = 3.8 + i * 0.151
    box("Blinds", "cloud" if i % 3 else "grey", x, x + 0.135, 1.12, 1.19, 5.83, 8.6)
drip(1.39, 2.91, 5.44, 0.395, 90, 0.29)

box("Forecourt", "paving", -2, W + 2, -4, 0, G - 0.14, G)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.finish(G)
