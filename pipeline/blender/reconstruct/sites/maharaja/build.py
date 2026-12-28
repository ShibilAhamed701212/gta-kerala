"""MG Road, Kasaragod. Coordinates in metres, pavement z=0. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Maharaja Wedding Centre", name)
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
# roof:6265. The last glazed storey continues past the image border.
W = 9.44
for m, h in dict(
    sand=0xBFA482,
    slate=0x5B6074,
    red=0x9D2331,
    bronze=0x613039,
    blue=0x242E64,
    pink=0xB44977,
    glass=0x30354F,
    shadow=0x241F24,
    steel=0xAAA7A3,
    linen=0x948492,
    violet=0x543D51,
    brass=0xB29252,
    wood=0x694F3D,
).items():
    b.mat(m, h)
b.mat("lamp", 0xE2EFFF, emit=1.1)
box("Shell", "plaster", 0, W, 2.5, 10.4, 0, 9.2)
for a, d in [(0, 0.21), (9.24, W)]:
    box("Returns", "sand", a, d, 0.15, 2.5, 0, 9.2)
for z in [5.46, 7.65, 9.84]:
    box("Gallery slab", "plaster", 0, W, 0.02, 10.4, z - 0.18, z)
    box("Spandrel", "sand", 0, W, 0.005, 0.27, z - 0.95, z - 0.035)
    box("Drip", "iron", 0, W, -0.012, 0.12, z - 0.064, z - 0.037)
    for x in [0, 2.36, 4.72, 7.08, 9.38]:
        box("Scuppers", "iron", x, x + 0.106, -0.06, 0.04, z - 0.52, z)
        for i in range(4):
            u = x + random.uniform(-0.06, 0.13)
            box(
                "Wear",
                "wood",
                u,
                u + 0.012,
                -0.009,
                0.012,
                z - 0.52 - random.random() * 0.35,
                z - 0.5,
            )
for z in [5.46, 7.65]:
    box("Gallery", "shadow", 0, W, 2.18, 2.5, z, z + 1.28)
    for x in [0.07, 2.4, 4.76, 7.12, 9.34]:
        box("Columns", "milk", x - 0.075, x + 0.075, 0, 0.43, z, z + 1.24)
    for i in range(4):
        a = 0.18 + i * 2.36
        b.glazing("Office doors", "iron", "dark", a, a + 2, z, z + 1.24, 1.68, 2)
        r = [2.23, 3.84, 6.55, 8.57][i]
        b.glazing(
            "West glazing" if i == 0 and z == 5.46 else "Screens",
            "milk",
            "glass",
            a,
            r,
            z,
            z + 1.24,
            0.02,
            2,
            [],
            0.04,
            0.075,
        )
        for h in (0.07, 0.46):
            b.tube(
                "Guardrail",
                "steel",
                [(a - 0.08, -0.073, z + h), (a + 2.17, -0.073, z + h)],
                0.014,
            )
        for j in range(4):
            x = a + 0.6 * j
            b.tube("Guardrail", "steel", [(x, -0.073, z), (x, -0.073, z + 0.46)], 0.011)
for row in [
    ("Internet", "net", 0.23, 1.19, 6.38, 6.66),
    ("Cafe", "cafe", 1.26, 2.16, 6.13, 6.41),
    ("Xerox", "xerox", 4.56, 4.9, 5.48, 6.68),
    ("Directory", "facebook", 2.25, 2.52, 5.48, 6.67),
]:
    print_board(*row, -0.04)
for row in [
    ("Self", "self", 6.05, 7.76, 6.44, 7.3),
    ("Tailors", "tailor", 6.94, 9.53, 4.68, 5.37),
    ("Office", "office", 8.22, 9.06, 6.8, 7.51),
    ("Faded board", "faded", 0.27, 6.88, 4.72, 5.37),
]:
    print_board(*row, -0.18)
for x in [0.35, 1.1, 2.5, 3.15, 4.72, 5.03, 6.84, 8.2, 9.1]:
    box("Hardware", "iron", x, x + 0.027, -0.13, 0.18, 4.26, 4.87)
# Shadow joints and individually folded beige trays
box("Backing", "iron", 0.9, 8.56, -0.8, 0.36, 2.54, 4.2)
b.panels(
    "Fascia",
    "sand",
    [0.9, 1.51, 2.77, 4.02, 5.28, 6.52, 7.77, 8.56],
    [2.54, 4.13],
    -0.81,
    0.04,
    0.022,
)
box("Cap", "slate", 0.85, 8.75, -0.94, -0.71, 4.13, 4.3)
for x in [1.51, 4.02, 6.52, 7.77]:
    box("Hardware", "iron", x, x + 0.013, -1.055, -1.048, 4.14, 4.29)
for c, a, d, z, t in [
    ("Maharaja", 2.55, 5.91, 3.23, 3.7),
    ("Wedding", 6.38, 8.15, 3.44, 3.72),
    ("Centre", 6.49, 8.03, 3.06, 3.32),
    ("Textile", 2.56, 3.49, 2.89, 3.1),
    ("Super", 3.82, 4.56, 2.89, 3.1),
    ("Market", 4.9, 5.91, 2.89, 3.1),
]:
    red = z > 3
    b.text(
        "Letter returns",
        "bronze" if red else "iron",
        c.upper(),
        a,
        d,
        z - 0.045,
        t - 0.025,
        -0.851,
        0.047,
        "Helvetica.ttc",
        bold=0.012,
        spacing=1.09,
    )
    b.text(
        c,
        "red" if red else "milk",
        c.upper(),
        a,
        d,
        z,
        t,
        -0.851,
        0.107 if red else 0.075,
        "Helvetica.ttc",
        bold=0.005 if red else 0.003,
        spacing=1.09,
    )
# Five-point jewelled crown and blue monogram.
for j in range(4):
    x = 1.9 + 0.105 * j
    b.prism(
        "Crown",
        "bronze",
        [
            (x + 0.026, 3.45),
            (x + 0.105, 3.45),
            (x + 0.126, 3.66),
            (x + 0.06, 3.56),
            (x, 3.66),
        ],
        -0.942,
        -0.86,
    )
for j in range(5):
    x = 1.91 + 0.105 * j
    b.ring(
        "Crown", "brass", x, 3.68 + 0.023 * (2 - abs(j - 2)), 0, 0.027, -0.96, -0.91, 9
    )
box("Crown", "pink", 1.936, 2.315, -0.965, -0.94, 3.47, 3.56)
box("Crown", "blue", 1.91, 2.325, -0.935, -0.86, 3.02, 3.38)
b.text("Crown", "milk", "M", 1.95, 2.29, 3.04, 3.36, -0.94, 0.035, "Rockwell.ttc")
print_board("Lintel", "strip", 2.08, 7.05, 2.26, 2.51, -0.69)
print_board("Side board", "side", 8.09, 9.44, 2.46, 3.32, 0.14)
for a, d in [(0.94, 2.04), (7.09, 8.12)]:
    box("Piers", "iron", a, d, -0.78, 1, 0, 2.54)
    b.panels("Pier cladding", "sand", [a, d], [0, 0.61, 1.22, 1.84, 2.54], -0.8)
box("Shop", "dark", 1.92, 7.1, 1.95, 2.5, 0, 2.64)
box("Soffit", "shadow", 1.95, 7.1, -0.78, 2.55, 2.24, 2.54)
for j in range(3):
    for a in [2.6, 4.7]:
        box(
            "Lights",
            "lamp",
            a,
            a + 1.54,
            -0.48 + j * 0.69,
            -0.43 + j * 0.69,
            2.211,
            2.24,
        )
box("Threshold", "steel", 1.88, 7.12, -0.83, 2.51, 0, 0.095)
box("Steps", "wood", 1.9, 7.1, -1.1, -0.8, 0, 0.048)
b.glazing("Entrance", "iron", "dark", 2.02, 7.06, 0.095, 2.26, 1.77, 4, [2.04])
for x in (4.39, 4.61):
    b.tube(
        "Pulls",
        "steel",
        [(x, 1.76, 0.8), (x, 1.7, 0.8), (x, 1.7, 1.32), (x, 1.76, 1.32)],
        0.018,
    )
# Draped sari displays, pleats and layered cloth on the two racks.
for a in [2.13, 5.82]:
    box("Display", "shadow", a, a + 1.02, -0.17, 0.81, 0.09, 0.17)
    for i in range(2):
        x = a + 0.275 + i * 0.46
        b.ring("Display", "linen", x, 1.76, 0, 0.105, -0.04, 0.11, 12)
        b.prism(
            "Display",
            "violet",
            [
                (x - 0.22, 0.17),
                (x + 0.22, 0.17),
                (x + 0.145, 1.12),
                (x + 0.21, 1.58),
                (x + 0.08, 1.66),
                (x - 0.17, 1.6),
                (x - 0.13, 1.16),
            ],
            -0.08,
            0.15,
        )
        for j in range(7):
            h = 0.18 + j * 0.183
            b.prism(
                "Stock",
                random.choice(["linen", "bronze", "violet", "brass"]),
                [
                    (x - 0.2, h),
                    (x + 0.2, h + 0.07),
                    (x + 0.19, h + 0.22),
                    (x - 0.19, h + 0.15),
                ],
                -0.108,
                -0.08,
            )
    for j in range(12):
        z = 0.15 + j * 0.097
        box(
            "Stock",
            random.choice(["linen", "violet", "wood"]),
            a,
            a + 0.41,
            -0.35,
            -0.12,
            z,
            z + 0.091,
        )
for z in [0.1, 0.55, 1.01]:
    b.tube("Ramp railing", "steel", [(8.21, -0.81, z), (8.21, 1.9, z - 0.66)], 0.026)
for i in range(5):
    y = -0.81 + i * 0.67
    b.tube(
        "Ramp railing",
        "steel",
        [(8.21, y, -0.16 * i), (8.21, y, 1.01 - 0.16 * i)],
        0.021,
    )
box(
    "Ramp",
    "slate",
    8.13,
    9.44,
    -0.84,
    2.55,
    -0.11,
    0,
    M=lambda x, y, z: (x, y, z - 0.24 * (y + 0.84)),
)

# Projecting maroon blade, visible edge-on at the left. Lettering faces right.
box("Blade", "bronze", 0.73, 0.82, -2.97, -0.63, 2.29, 4.18)
box("Blade", "milk", 0.716, 0.84, -3, -2.97, 2.25, 4.22)
b.face(
    "Blade",
    "side",
    [
        (0.823, -2.97, 2.29),
        (0.823, -0.63, 2.29),
        (0.823, -0.63, 3.07),
        (0.823, -2.97, 3.07),
    ],
    [(0, 0), (1, 0), (1, 1), (0, 1)],
)
for z in (3.32, 3.63):
    b.text(
        "Blade",
        "milk",
        "TEXTILE" if z < 3.4 else "MAHARAJA",
        0.14,
        1.92,
        z,
        z + 0.19,
        0,
        0.025,
        "Helvetica.ttc",
        M=lambda x, y, z: (0.83 - y, x - 2.9, z),
    )
for x in (2.39, 2.85, 6.09, 6.55):
    b.tube("Display", "linen", [(x, 0, 1.5), (x, 0, 1.75)], 0.066)
    for j in range(12):
        u = x - 0.19 + 0.031 * j
        b.tube(
            "Stock",
            "violet" if j % 3 else "linen",
            [
                (u, -0.13, 0.21),
                (x + 0.63 * (u - x), -0.14, 1.1),
                (x + 0.9 * (u - x), -0.12, 1.45),
            ],
            0.014,
            5,
        )
for x in (8.33, 8.8, 9.29):
    b.tube("Guardrail", "iron", [(x, -0.45, 3.22), (x, -0.45, 3.77)], 0.021)
for z in [3.43, 3.77]:
    b.tube("Guardrail", "iron", [(8.45, -0.45, z), (9.4, -0.45, z)], 0.025)
for j in range(3):
    x = 1.4 + j * 2.34
    box("Upper notices", "milk", x, x + 0.95, -0.12, 0, 7.68, 8.52)
    for i in range(3):
        box(
            "Upper notices",
            "slate",
            x + 0.05,
            x + 0.89,
            -0.14,
            -0.12,
            7.78 + i * 0.15,
            7.85 + i * 0.15,
        )
box("Forecourt", "paving", -2, W + 2, -4, 0, -0.14, 0)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.finish(0)
