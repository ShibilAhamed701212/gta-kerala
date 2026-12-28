"""MG Road, Kasaragod. Coordinates in metres, pavement z=0. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Sulson", name)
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


# 8.02 m would put the entry under 1.85 m. Scale from the door and three bays.
W = 9.6
G = -0.19
paints(
    trim=0x5B6665,
    porcelain=0xD7DCD1,
    coral=0xB95D46,
    edge=0x78382C,
    grime=0x857C69,
    gold=0xCDA565,
    print=0xF05531,
    amber=0x944727,
    sky=0x238EA9,
    cream=0xDED1B4,
    ink=0x344149,
    scarlet=0x802735,
)
box("Body", "plaster", 0, W, 3.3, 6.9, G, 6.45)
for x in (0, W - 0.14):
    box("Sides", "plaster", x, x + 0.14, 0.03, 3.3, G, 6.45)
for z, t in [(2.34, 3.26), (5.25, 6.44)]:
    box("Core", "iron", 0, W, 0.045, 3.38, z, t)
    b.panels(
        "White trays",
        "porcelain",
        [0, 1.56, 3, 4.38, 5.71, 6.96, 8.33, W],
        [z, t],
        0.04,
        0.04,
        0.014,
    )
    drip(0.1, W, z + (t - z) - 0.02, -0.009, 270, 0.188)
    for j in range(13):
        x = 0.44 + j * 0.709
        box("Soffit", "iron", x, x + 0.16, 0.08, 0.23, z - 0.022, z)
        b.ring("Hardware", "lamp", x + 0.07, z - 0.017, 0, 0.025, 0.08, 0.12, 8)
box("Roof", "trim", 0, W, -0.15, 6.91, 6.42, 6.53)
for c, k, a, d in [
    ("Kids", "kids", 0.07, 2.9),
    ("Women", "women", 3.25, 6.31),
    ("Fresh", "fresh", 6.73, 9.43),
]:
    print_board(c, k, a, d, 3.29, 5.23, 0.322)
    rect("Poster glass", "glass", a, d, 3.29, 5.23, 0.291)
for x in (3.065, 6.49):
    box("Upper pier", "trim", x - 0.142, x + 0.142, 0.145, 1, 3.25, 5.25)
relief("Roof letters", "top", "coral", 2.75, 6.38, 5.29, 6.021, 0, 0.092, "edge")
relief("Malayalam", "ml", "coral", 1.18, 4.12, 2.375, 3.16, 0, 0.075, "edge")
relief("Kannada", "kn", "coral", 5.49, 8.37, 2.45, 3.16, 0, 0.076, "edge")
for c, x in [("West crown", 1.48), ("East crown", 5.64)]:

    def arc(u):
        return 3.165 - 0.075 * u * u

    for i in range(14):
        a = i / 7 - 1
        d = a + 1 / 7
        for off in (-0.093, 0):
            b.prism(
                c,
                "coral",
                [
                    (x + 0.253 * u, arc(u) + off + v)
                    for u, v in [(a, 0), (d, 0), (d, 0.068), (a, 0.068)]
                ],
                -0.089,
                0,
            )
    for i in range(5):
        u = i * 0.5 - 1
        q = x + u * 0.27
        z = arc(u)
        b.prism(
            c,
            "coral",
            [(q - 0.07, z + 0.044), (q + 0.07, z + 0.044), (q + 0.045 * u, z + 0.146)],
            -0.09,
            0,
        )
        b.ring(c, "coral", q + 0.045 * u, z + 0.146, 0, 0.036, -0.09, 0, 10)
        b.ring(c, "edge", q, z + 0.05, 0, 0.014, -0.099, -0.089, 8)
# Shop, display islands and glazed door pair
box("Floor", "cream", 0, W, -0.11, 3.32, G, 0)
box("Ceiling", "trim", 0, W, 0.3, 3.31, 2.19, 2.34)
box("Shop", "dark", 0.14, 9.46, 3.25, 3.31, 0, 2.23)
for i in range(13):
    for j in range(5):
        x = 0.32 + 0.72 * i
        y = 0.65 + j * 0.58
        b.tube("Hardware", "lamp", [(x, y, 2.17), (x, y, 2.2)], 0.045, 9)
for c, a, d in [("Left pier", 2.985, 3.14), ("Right pier", 6.397, 6.533)]:
    box(c, "trim", a, d, 0.211, 0.359, -0.045, 2.35)
for x, r in [(0.17, 2.98), (3.16, 6.34), (6.54, 9.43)]:
    b.glazing(
        "Windows",
        "steel",
        "glass",
        x,
        r,
        0.02,
        2.19,
        0.315,
        2 if x == 3.16 else 1,
        [],
        0.027,
        0.061,
    )
    for i in range(2):
        box("Step", "cream", x, r, -0.31 - i * 0.248, -0.1, G, -0.05 - i * 0.075)
for x in (4.695, 4.934):
    b.tube(
        "Handles",
        "steel",
        [(x, 0.34, 0.6), (x, 0.23, 0.6), (x, 0.23, 1.315), (x, 0.34, 1.315)],
        0.018,
    )
b.text(
    "School",
    "print",
    "SCHOOL UNIFORM",
    0.57,
    2.47,
    0.743,
    0.995,
    0.313,
    0.009,
    "Helvetica.ttc",
)
b.text(
    "Available",
    "print",
    "AVAILABLE",
    1.09,
    1.99,
    0.53,
    0.709,
    0.313,
    0.009,
    "Helvetica.ttc",
)
for x, y, m in [
    (1.45, 1.22, "amber"),
    (1.82, 1.72, "scarlet"),
    (3.31, 0.78, "cream"),
    (7.68, 1.65, "amber"),
    (8.81, 0.94, "cream"),
]:
    dress(x, y, 0.25, 1.18, m)
    b.tube("Display", "trim", [(x, y + 0.083, 1.42), (x, y + 0.083, 1.55)], 0.046)
    b.ring("Display", "trim", x, 1.61, 0, 0.092, y + 0.03, y + 0.175, 12)
    for d in (-0.089, 0.089):
        b.tube(
            "Display",
            "trim",
            [(x + d, y + 0.074, 0.013), (x + d, y + 0.074, 0.54)],
            0.035,
        )
for x in (0.36, 2.27, 6.84, 8.46):
    for j in range(5):
        z = 0.17 + 0.34 * j
        box("Racks", "amber", x, x + 0.61, 1.25, 1.77, z, z + 0.036)
        for i in range(3):
            box(
                "Stock",
                random.choice(["sky", "ink", "cream", "scarlet"]),
                x + 0.03,
                x + 0.56,
                1.24,
                1.65,
                z + 0.037 + i * 0.08,
                z + 0.11 + i * 0.08,
            )
# Turquoise cloth in the right window, gathered over the display
for i in range(44):

    def fold(j, z):
        u = j / 44
        return (
            6.78 + 2.1 * u + 0.23 * z,
            0.54 + 0.057 * math.sin(j * 0.83) + 0.23 * z,
            z * (1.61 + 0.048 * math.cos(j * 0.23)),
        )

    b.face("Drape", "sky", [fold(i, 0), fold(i + 1, 0), fold(i + 1, 1), fold(i, 1)])
relief("Window vinyl", "uniform", "print", 7.12, 8.78, 0.82, 1.008, 0.305, 0.003)
relief("Window vinyl", "here", "ink", 7.23, 8.59, 0.596, 0.773, 0.305, 0.003)
for x in (0.75, 1.14, 1.59, 2.03, 2.68, 3.53, 6.19):
    box("Tickets", "milk", x, x + 0.165, 0.38, 0.391, 1.74, 2.095)
    b.ring("Tickets", "gold", x + 0.083, 1.996, 0, 0.059, 0.371, 0.38, 10)
    box("Tickets", "scarlet", x + 0.02, x + 0.145, 0.37, 0.38, 1.79, 1.815)

# Through the central doors, a cashier desk, illuminated header and parcel shelves.
box("Till", "trim", 3.19, 4.1, 1.31, 2.14, 0, 0.91)
box("Till", "cream", 3.18, 4.14, 1.27, 2.14, 0.91, 0.96)
for j in range(4):
    for i in range(8):
        x = 4.6 + 0.22 * i
        z = 0.19 + 0.29 * j
        box(
            "Stock",
            random.choice(["trim", "cream", "ink", "scarlet"]),
            x,
            x + 0.208,
            2.95,
            3.15,
            z,
            z + 0.19,
        )
box("Forecourt", "paving", -2, W + 2, -4, 0, G - 0.14, G)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.far.discard("Window vinyl")
b.finish(G)
