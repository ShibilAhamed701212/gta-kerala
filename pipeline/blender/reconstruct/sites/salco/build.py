"""MG Road, Kasaragod. Coordinates in metres, pavement z=G. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Salco, Manavatty and Deenar Jewellery", name)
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


b.mat("steel", 0xA29C8E, 0.28, 0.74)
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


def rail(c, x, y, z, X, Y, Z, n, h=0.99):
    for j in range(n + 1):
        f = j / n
        a = x + (X - x) * f
        d = y + (Y - y) * f
        t = z + (Z - z) * f
        b.tube(c, "steel", [(a, d, t), (a, d, t + h + 0.045)], 0.029, 7)
        b.tube(c, "steel", [(a, d, t), (a, d, t + 0.085)], 0.06, 7)
    for u in (0.33, 0.67, 1):
        b.tube(
            c,
            "steel",
            [(x, y, z + u * h), (X, Y, Z + u * h)],
            0.038 if u == 1 else 0.017,
            8,
        )


# Glass width from roof:5572. z=0 at the showroom threshold.
W = 14.22
G = -2.48
paints(
    ivory=0xD4D8CA,
    clay=0xAE6D4C,
    red=0x82302E,
    rim=0x642521,
    grime=0x817361,
    stone=0x906D59,
    buff=0xC4B079,
    blue=0x3E68A2,
    navy=0x223354,
    brown=0x412C24,
    khaki=0x80795B,
    ink=0x272834,
    gold=0xB49A52,
)
box("Rear", "plaster", 0, W, 4.93, 14.6, G, 9.72)
box("ARHA party wall", "plaster", 0, 6.46, 1.5, 4.98, 3.87, 9.72)
box("Terracotta backing", "brown", 6.43, 15.49, 0.047, 5, 4.5, 9.72)
b.panels(
    "Terracotta",
    "clay",
    [6.43, 7.98, 11.16, 14.37, 15.49],
    [4.5, 6.61, 8.81, 9.72],
    0.048,
    0.049,
    0.019,
)
box("Cornice", "ivory", 6.4, 15.54, -0.74, 5.01, 9.68, 9.91)
box("Roof", "plaster", 0, W, 1.5, 14.62, 9.72, 9.85)
box("Soffit", "ivory", 0, 15.5, 0.04, 5, 3.89, 4.49)
b.panels(
    "Fascia",
    "ivory",
    [0, 2.2, 4.4, 6.43, 8.52, 10.63, 12.76, 14.94, 15.5],
    [3.89, 4.51],
    0.032,
    0.032,
    0.015,
)
for x in [2.2, 4.4, 6.43, 8.52, 10.63, 12.76, 14.94]:
    box("Joints", "grime", x, x + 0.018, 0, 1.54, 3.882, 3.89)
    b.tube(
        "Hardware", "steel", [(x + 0.31, 0.7, 3.856), (x + 0.31, 0.7, 3.89)], 0.105, 12
    )
box("Sign field", "ivory", 8.52, 12.76, -0.029, 0.1, 4.5, 6.62)
box("Hood", "ivory", 8.52, 12.87, -0.45, 0.1, 6.211, 6.374)
drip(8.52, 12.75, 6.344, -0.041, 54, 0.14)
for c, m, d, z in [("Returns", "rim", 0.095, 4.93), ("SALCO", "red", 0.125, 4.965)]:
    b.text(
        c,
        m,
        "SALC",
        8.68,
        11.78,
        z,
        5.64,
        -0.04,
        d,
        "Rockwell.ttc",
        bold=0.014,
        spacing=1.09,
    )
# Split sphere trademark with oblique slots
for j in range(4):
    u = (j - 1.5) * 0.162

    def logo(h, v):
        return (12.29 + h + v * 0.41, 5.312 + v)

    P = [
        logo(
            u + 0.086 * math.cos(i * math.pi / 10),
            (0.334 - 0.075 * (abs(j - 1.5) - 0.5)) * math.sin(i * math.pi / 10),
        )
        for i in range(20)
    ]
    b.prism("Medallion", "red", P, -0.171, -0.03)
print_board("Subtitle", "tag", 9.46, 11.89, 4.505, 4.74, -0.18)
b.text(
    "Hardware",
    "iron",
    "M.G. ROAD KASARAGOD",
    11.59,
    12.73,
    3.97,
    4.062,
    -0.01,
    0.016,
    "Helvetica.ttc",
)
# Basement jewellery shops and returns. Floor below the forecourt is inferred.
for a, d in [(1.76, 7.12), (9.49, 14.39)]:
    box("Recess", "dark", a, d, 3.2, 5, G, 0.12)
    box("Lintel", "khaki", a, d, 1.55, 3.29, -0.86, 0.16)
    b.glazing("Jewellers", "brown", "glass", a, d, G, -0.84, 1.89, 4, [-1.16])
    for i in range(5):
        z = G + 0.19 + 0.249 * i
        box("Shelves", "brown", a, d, 2.39, 2.85, z, z + 0.042)
        for k in range(7):
            x = a + 0.34 + 0.59 * k
            b.ring("Stock", "gold", x, z + 0.136, 0.076, 0.012, 2.37, 2.4, 9)
print_board("Manavatty", "man", 1.79, 7.11, -0.646, 0.19, 1.235)
print_board("Deenar", "den", 9.64, 14.48, -0.68, 0.22, 1.235)
for a, d, c in [(1.78, 7.14, "West sill"), (9.52, 14.29, "East sill")]:
    box(c, "ivory", a, d, 1.19, 1.67, 0.193, 0.542)
    box("Floor", "ivory", a, d, 1.67, 5, 0.22, 0.55)
box("Entry floor", "buff", 7.04, 9.51, 1.26, 5, -0.18, 0)
for a, d, c in [
    (0, 0.17, "Jamb"),
    (4.41, 4.96, "Pier"),
    (9.35, 9.74, "Pillar"),
    (14.12, 14.32, "Jamb"),
]:
    box(c, "ivory", a, d, 1.55, 1.91, 0, 3.88)
box("Rear wall", "dark", 0, 14.33, 4.86, 4.95, 0, 3.88)
box("Ceiling", "ivory", 0, 14.43, 1.53, 4.97, 3.78, 3.9)
for i in range(12):
    for j in range(4):
        x = 0.54 + 1.16 * i
        y = 2 + j * 0.82
        b.tube("Hardware", "lamp", [(x, y, 3.736), (x, y, 3.783)], 0.091, 8)
for a, d, z, n in [
    (0.17, 4.41, 0.54, 2),
    (4.96, 7.09, 0.54, 1),
    (7.09, 9.35, 0, 1),
    (9.74, 14.12, 0.54, 2),
]:
    b.glazing("Showroom", "steel", "glass", a, d, z, 3.83, 1.56, n, [], 0.025, 0.054)
for x in (9.04, 9.274):
    b.tube(
        "Handles",
        "steel",
        [(x, 1.55, 1.265), (x, 1.406, 1.265), (x, 1.406, 2.163), (x, 1.55, 2.163)],
        0.029,
    )
# Stairs flare towards the pavement, with three stainless rails each side
for i in range(9):
    y = 1.32 - i * 0.262
    z = -i * 0.275
    box("Flight", "stone", 7.015 - 0.038 * i, 9.377, y - 0.263, y, G, z)
    box(
        "Nosing",
        "buff",
        7.015 - 0.038 * i,
        9.377,
        y - 0.276,
        y - 0.25,
        z - 0.024,
        z + 0.004,
    )
for x, X in [(7.08, 6.735), (9.348, 9.355)]:
    rail("Rails", x, 1.31, 0, X, -1.006, -2.231, 3, 1.097)
for i in range(9):
    z = -i * 0.275
    box("West flight", "stone", 0, 1.77, 1.32 - (i + 1) * 0.262, 1.32 - i * 0.262, G, z)
rail("Rails", 1.69, 1.3, 0, 1.69, -1.01, -2.23, 4)
# Backpacks, rounded corners and zipped pockets
for i in range(6):
    for j in range(2):
        x = 0.48 + i * 0.617
        z = 1.81 + j * 0.934
        m = ["navy", "brown", "blue", "ink", "red", "ink"][(i + 2 * j) % 6]
        b.prism(
            "Bags",
            m,
            [
                (x - 0.225, z),
                (x + 0.225, z),
                (x + 0.224, z + 0.528),
                (x + 0.14, z + 0.661),
                (x - 0.11, z + 0.674),
                (x - 0.226, z + 0.54),
            ],
            1.98,
            2.29,
        )
        box("Stock", m, x - 0.18, x + 0.18, 1.918, 1.988, z + 0.067, z + 0.328)
        box("Stock", "steel", x - 0.156, x + 0.156, 1.902, 1.919, z + 0.293, z + 0.315)
        b.ring("Stock", "iron", x, z + 0.668, 0.077, 0.018, 2.06, 2.11, 10)
for i in range(5):
    x = 1.94 + i * 0.53
    box(
        "Suitcases",
        ["ink", "brown", "khaki", "blue", "navy"][i],
        x,
        x + 0.486,
        1.79,
        2.25,
        0.55,
        1.279 + 0.129 * (i % 2),
    )
    for j in range(5):
        box(
            "Hardware",
            "iron",
            x + 0.057 + j * 0.083,
            x + 0.071 + j * 0.083,
            1.77,
            1.792,
            0.627,
            1.16,
        )
for i in range(8):
    for j in range(5):
        x = 9.68 + i * 0.263
        z = 0.562 + j * 0.167
        box("Blue cartons", "blue", x, x + 0.254, 1.665, 2.06, z, z + 0.161)
        box("Stock", "milk", x + 0.033, x + 0.205, 1.65, 1.665, z + 0.036, z + 0.091)
for i in range(3):
    x = 11.79 + i * 0.767
    box("Packing cases", "buff", x, x + 0.75, 1.69, 2.34, 0.55, 1.385 - 0.095 * i)
    box("Stock", "khaki", x, x + 0.75, 1.681, 1.695, 1.19 - 0.1 * i, 1.218 - 0.1 * i)
for i in range(5):
    for j in range(3):
        x = 5.29 + 0.366 * i
        z = 1.55 + j * 0.657
        for u in [-0.076, 0.076]:
            b.prism(
                "Shoes",
                random.choice(["brown", "ink", "khaki"]),
                [
                    (x + u - 0.06, z),
                    (x + u + 0.06, z),
                    (x + u + 0.084, z + 0.342),
                    (x + u, z + 0.403),
                    (x + u - 0.079, z + 0.347),
                ],
                1.93,
                2.05,
            )
            b.ring("Stock", "steel", x + u, z + 0.298, 0.042, 0.009, 1.914, 1.93, 8)
for x in (5.01, 10.1, 12.09):
    for j in range(8):
        z = 0.56 + 0.286 * j
        box("Shelving", "iron", x, x + 1.83, 2.89, 3.54, z, z + 0.038)
        for i in range(4):
            box(
                "Stock",
                random.choice(["ink", "brown", "red", "khaki"]),
                x + i * 0.444,
                x + 0.433 + i * 0.444,
                2.921,
                3.42,
                z + 0.038,
                z + 0.242,
            )

b.text(
    "Deenar letters",
    "rim",
    "DEENAR",
    10.77,
    12.41,
    -0.423,
    0.071,
    1.214,
    0.061,
    "Helvetica.ttc",
    bold=0.012,
)
b.ring("Manavatty monogram", "milk", 2.79, -0.156, 0.256, 0.015, 1.209, 1.22, 25)
# Window returns and basement stair cheeks
for x in (1.71, 7.105, 9.46, 14.34):
    box("Cheeks", "khaki", x, x + 0.103, 1.43, 4.99, G, 0.16)
for x in (0.014, 14.16):
    box("Sides", "plaster", x, x + 0.13, 1.62, 4.99, 0.09, 3.88)
box("Landing", "ivory", 0, 1.8, 1.31, 5, -0.154, 0)
for i in range(8):
    x = 10.26 + i * 0.27
    for side in (-1, 1):
        u = x + 0.055 * side
        b.prism(
            "Stock",
            "brown",
            [
                (u - 0.044, 3.12),
                (u + 0.044, 3.12),
                (u + 0.05, 3.395),
                (u, 3.47),
                (u - 0.052, 3.395),
            ],
            1.78,
            1.95,
        )
for x in [5.32, 5.95, 6.58]:
    for i in range(4):
        z = 0.55 + i * 0.167
        box(
            "Stock",
            "ink" if i % 2 else "brown",
            x - 0.289,
            x + 0.287,
            1.77,
            2.19,
            z,
            z + 0.164,
        )
        box("Stock", "ivory", x - 0.21, x + 0.012, 1.76, 1.77, z + 0.044, z + 0.122)
box("Forecourt", "paving", -2, W + 2, -4, 0, G - 0.14, G)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.finish(G)
