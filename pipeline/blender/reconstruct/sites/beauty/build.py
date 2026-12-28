"""MG Road, Kasaragod. Coordinates in metres, pavement z=G. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Beauty Centre and Casrod Dental Clinic", name)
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


# Fitted sign outlines in ten-thousandths of the letter run. Extrude the painted returns separately.

import json

art = json.loads(Path(__file__).with_name("lettering.json").read_text())


def relief(c, key, m, x, r, z, t, y, depth, edge="iron"):
    def point(uv):
        u, v = uv
        return (x + (r - x) * u / 10000, y - depth, z + (t - z) * v / 10000)

    for face in art[key]["faces"]:
        b.face(c, m, [point(v) for v in face])
    contours = [[point(v) for v in ring] for ring in art[key]["rings"]]
    b.to = "near"
    for line in contours:
        for a, d in zip(line, line[1:] + line[:1]):
            b.face(c, edge, [a, d, (d[0], y, d[2]), (a[0], y, a[2])])
    b.to = "both"


def dress(x, y, z, h, m, flare=0.22):
    # Neck, shoulder seams, splayed skirt and folded hem.
    profile = [
        (-flare, 0),
        (flare, 0.02),
        (0.092, 0.62),
        (0.156, 0.78),
        (0.19, 0.73),
        (0.219, 0.8),
        (0.145, 0.96),
        (0.061, 1),
        (0, 0.94),
        (-0.064, 1),
        (-0.15, 0.965),
        (-0.215, 0.81),
        (-0.17, 0.744),
        (-0.14, 0.8),
        (-0.085, 0.61),
    ]
    b.prism("Garments", m, [(x + u * h, z + v * h) for u, v in profile], y, y + 0.14)
    for j in range(-3, 4):
        u = j / 3
        b.tube(
            "Folds",
            m,
            [
                (x + u * flare * h * 0.91, y - 0.016, z + 0.03 * h),
                (x + u * h * 0.073, y - 0.009, z + 0.61 * h),
            ],
            0.012,
            5,
        )
    box(
        "Folds",
        "gold",
        x - 0.088 * h,
        x + 0.088 * h,
        y - 0.021,
        y,
        z + 0.59 * h,
        z + 0.62 * h,
    )


W = 9.53
G = -0.29
paints(
    gold=0xE4C786,
    blue=0x84AFC4,
    board=0x273444,
    white=0xDCE1DF,
    teal=0x315057,
    wood=0x876353,
    clay=0xA1725C,
    grime=0x574C43,
    navy=0x232E42,
    lemon=0xF5DB80,
    rose=0xC45676,
    sky=0x7FCDE7,
    lilac=0xE9B7CC,
    peach=0xF8BD86,
)
b.mat("silver", 0xD4D9D9, 0.26, 0.38)
L = -7.75
box("Body", "plaster", L, W, 4, 18.88, G, 11.13)
for x in (L, W - 0.29):
    box("Wall", "plaster", x, x + 0.29, 1.38, 4, G, 11.11)
box("Shop", "dark", L, W, 3.94, 4, 0, 2.86)
box("Floor", "paving", L, W, -0.25, 4, -0.18, 0)
box("Threshold", "paving", L, W, -0.58, 4, G, -0.18)
box("Backing", "teal", L, W, 0.02, 3.98, 3.44, 4.98)
b.panels("Blue panels", "blue", [1.588 * i for i in range(-5, 7)], [3.43, 5.018], 0.02)
for label, start, widths in [
    ("Beauty", 0.47, [0.446, 0.392, 0.352, 0.335, 0.233, 0.337]),
    ("Centre", 4.58, [0.499, 0.42, 0.361, 0.248, 0.314, 0.425]),
]:
    for i, (ch, width) in enumerate(zip(label, widths)):
        relief(
            label,
            ch,
            "silver",
            start,
            start + width,
            3.81 if ch == "y" else 3.98,
            4.58 if not i else (4.5 if ch == "t" else 4.398),
            -0.032,
            0.079,
        )
        start += width + 0.086
print_board("Badge", "badge", 3.38, 4.164, 3.82, 4.60, -0.149)
b.text(
    "Stall",
    "milk",
    "SHREE STALL",
    -6.37,
    -4.94,
    3.54,
    3.87,
    -0.033,
    0.058,
    "Helvetica.ttc",
)
box("Inner fascia", "blue", L, W, 0.945, 4, 2.82, 3.44)
print_board("Small", "small", 0.24, 3.3, 2.92, 3.256, 0.899)
for i in range(-4, 6):
    x = i * 1.588 + 0.68
    box("Recess", "lamp", x, x + 0.232, 0.36, 0.57, 3.414, 3.435)
for x, r in [(-3.96, -0.23), (0.13, 3.76), (4, 7.45)]:
    b.glazing(
        "Window" if x == 4 else "Shopfront",
        "wood",
        "glass",
        x,
        r,
        0,
        2.81,
        0.997,
        2 if x != 0.13 else 4,
        fw=0.043,
    )
for x in (-4.24, -0.17, 3.76, 7.45):
    box("Divider" if x == 3.76 else "Pier", "blue", x, x + 0.269, 0.91, 1.5, 0, 2.85)
for x in (1.18, 2.07):
    box("Hardware", "steel", x, x + 0.038, 0.83, 0.94, 1.18, 1.67)
for x, r, z, t, m in [
    (-5.7, -4.23, 0, 2.83, "iron"),
    (-5.76, -4.47, 4.93, 7.3, "iron"),
    (4.16, 7.44, 6.13, 7.81, "teal"),
]:
    c = "Grille" if x > 0 else "Shutters"
    box(c, m, x, r, 1.45, 1.7, z, t)
    for i in range(int((t - z) * 12)):
        box("Hardware", m, x, r, 1.418, 1.46, z + i / 12, z + i / 12 + 0.049)
box("End", "plaster", 7.76, W, 1.35, 4, 0, 2.83)
print_board("Board", "duck", 3.38, 4.01, 0, 1.11, 0.43)
box("Frame", "milk", 3.34, 4.07, 0.48, 0.62, 0, 1.17)
# Kidswear on three rails, folded stock and five long raincoats.
for i in range(3):
    z = 2.64 - i * 0.67
    box("Hardware", "steel", 4.02, 7.41, 1.3, 1.33, z, z + 0.031)
    for j in range(7):
        x = 4.22 + j * 0.487
        h = 0.425 + ((j + i) % 4) * 0.056
        b.tube(
            "Hardware",
            "steel",
            [(x - 0.105, 1.3, z - 0.165), (x, 1.3, z), (x + 0.105, 1.3, z - 0.165)],
            0.009,
            5,
        )
        dress(
            x,
            1.28,
            z - h - 0.09,
            h,
            ["white", "milk", "rose", "peach", "lilac", "sky", "lemon", "navy"][
                (i * 4 + j * j) % 8
            ],
            0.3,
        )
for x in (0.62, 2.55, 3.26, -3.08, -2.34, -1.52, -0.7):
    for i in range(2):
        dress(
            x,
            1.44,
            1.79 - i * 0.86,
            0.855,
            ["sky", "rose", "lilac", "milk"][int(x * 4 + i) % 4],
        )
for i in range(5):
    x = -3.13 + i * 0.607
    z = 1.45 if i == 4 else 1.83
    b.tube(
        "Hardware",
        "iron",
        [(x, 0.829, 3.31), (x, 0.829, 3.216), (x - 0.18, 0.829, 3.05)],
        0.014,
    )
    b.prism(
        "Coats",
        "navy" if i % 2 == 0 else "iron",
        [
            (x - 0.209, z),
            (x + 0.198, z),
            (x + 0.185, 3.06),
            (x, 3.19),
            (x - 0.18, 3.06),
        ],
        0.78,
        0.96,
    )
    for j in (-1, 1):
        b.tube(
            "Coats",
            "navy",
            [(x + j * 0.145, 0.83, 3.026), (x + j * 0.236, 0.72, 2.18)],
            0.073,
        )
    box("Hardware", "steel", x, x + 0.013, 0.754, 0.78, z, 3.06)
    if not i % 2:
        box("Hardware", "milk", x + 0.04, x + 0.11, 0.722, 0.741, 2.81, 2.922)
for i in range(10):
    for j in range(6):
        x = -3.82 + i * 0.351
        box(
            "Stock",
            ["rose", "sky", "milk", "gold"][(i + j) % 4],
            x,
            x + 0.33,
            1.31,
            1.72,
            j * 0.125,
            j * 0.125 + 0.115,
        )
# Concrete gallery with rust-streaked cornice, painted brackets and two sheet shades.
box("Gallery", "plaster", L, W, 1.82, 4, 4.97, 11.38)
for x in (L, -4.01, -0.25, 3.61, 7.33):
    box("Post", "milk", x, x + 0.427, 1.34, 1.83, 4.9, 11.38)
    box("Capital", "clay", x - 0.03, x + 0.45, 0.065, 1.61, 7.39, 7.93)
box("Beam", "plaster", L, W, 0.02, 2, 7.57, 8.61)
box("Coping", "plaster", L, W, 0.01, 2, 10.93, 11.56)
box("Crown", "plaster", -4.62, W, -0.13, 2, 11.48, 11.63)
drip(L, W, 11.56, -0.001, 460, 0.56)
box("Dental", "board", -4.01, 3.8, -0.041, 0.058, 7.56, 8.68)
for c, x, r in [("Casrod", -3.38, -1.43), ("Clinic", -0.31, 3.0)]:
    b.text(
        c,
        "milk",
        "CASROD" if x < -1 else "DENTAL  CLINIC",
        x,
        r,
        7.91,
        8.29,
        -0.06,
        0.069,
        "Helvetica.ttc",
    )
print_board("Tooth", "tooth", -1.194, -0.417, 7.735, 8.46, -0.136)
print_board("LeftPrint", "braces", -3.48, -0.261, 6.13, 7.39, 1.32)
print_board("RightPrint", "smile", 0.309, 3.59, 6.13, 7.39, 1.32)
print_board("College", "college", 4, 7.99, 5.48, 6.45, 0.303)
print_board("Awning", "awning", -2.38, 3.74, 5.1, 5.61, -0.266)
for i in range(10):
    x = -7.54 + i * 1.24
    box("Balcony", "steel", x, x + 0.036, 0.066, 0.129, 4.97, 5.77)
for z in (5.26, 5.52, 5.77):
    box("Balcony", "steel", L, 8, 0.044, 0.123, z, z + 0.043)
box("Balcony", "milk", L, -5.66, 0, 0.17, 4.92, 5.54)
for x, r, y, z in [(-5, 9.56, -0.34, 5.066), (-7.71, 9.53, -0.64, 9.02)]:
    box("Shade", "steel", x, r, y, 1.63, z, z + 0.057)
    box("Rim", "iron", x, r, y, y + 0.033, z - 0.06, z)
    for i in range(int((r - x) / 0.116)):
        a = x + 0.116 * i
        box("Hardware", "steel", a, a + 0.058, y, 1.6, z - 0.037, z)
    for i in range(int(r - x)):
        a = x + i
        box("Bracket", "iron", a, a + 0.043, y + 0.028, 1.62, z - 0.111, z - 0.031)

# Racks behind glass, additional hanging shirts at the return and bundles by the door.
for j in range(6):
    z = 0.16 + j * 0.35
    for i in range(8):
        x = 0.19 + i * 0.432
        box(
            "Stock",
            ["wood", "blue", "milk", "rose", "teal", "navy"][(i + j) % 6],
            x,
            x + 0.4,
            2.49,
            2.92,
            z,
            z + 0.174,
        )
    box("Stock", "iron", 0.14, 3.73, 2.44, 2.93, z - 0.047, z)
for x, z in [(8.26, 1.97), (8.9, 1.02)]:
    b.prism(
        "Garments",
        "navy",
        [
            (x - 0.24, z - 0.74),
            (x + 0.24, z - 0.74),
            (x + 0.24, z - 0.36),
            (x + 0.31, z - 0.43),
            (x + 0.37, z - 0.18),
            (x + 0.12, z),
            (x, z - 0.05),
            (x - 0.12, z),
            (x - 0.36, z - 0.18),
            (x - 0.31, z - 0.43),
            (x - 0.24, z - 0.36),
        ],
        0.87,
        1,
    )
    box("Hardware", "milk", x - 0.11, x + 0.205, 0.854, 0.868, z - 0.44, z - 0.4)
for j in range(3):
    z = 0.41 + j * 0.216
    box("Hardware", "milk", 0.45, 1.02, 1.12, 1.63, z, z + 0.18)
for x in (-3.81, -0.102):
    box("Hardware", "clay", x, x + 0.15, 1.19, 1.31, 5.85, 7.25)
    for j in range(7):
        b.ring(
            "Hardware",
            "milk",
            x + 0.071,
            6.03 + j * 0.179,
            0.036,
            0.013,
            1.164,
            1.197,
            8,
        )
drip(-7.64, 9, 8.57, -0.013, 320, 0.59)

box("Forecourt", "paving", -2, W + 2, -4, 0, G - 0.14, G)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.finish(G)
