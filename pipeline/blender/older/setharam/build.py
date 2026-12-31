"""MG Road, Kasaragod. Coordinates in metres, pavement z=0. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "S.R. Juice Centre and N Setharam", name)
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
import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b);b.mat("wallgrey", 0x9A958C, scan="cream_weathered", uv=3, tint=0xB9B4AB)
W = 14.06
for m, h in dict(
    blue=0x20263C,
    rib=0x454C66,
    ash=0x756D66,
    rust=0x9C5E48,
    oxide=0x74503F,
    zinc=0xB7ABA0,
    wine=0x8F253E,
    linen=0xA89B90,
    ivory=0xB3A99B,
    paper=0xCCC5BB,
    amber=0xF0A32C,
    wood=0x733D21,
    lime=0x9CA333,
).items():
    b.mat(m, h)
box("Hall", "plaster", 1.75, 12.32, 0.1, 6, 4.68, 8.38)
box("Hall", "wallgrey", 0, W, 1.3, 6, 4.68, 8.38)
box("Hall", "ash", 0, W, -0.1, 1.4, 4.6, 4.72)
box("Interior", "wallgrey", 0, W, 4.6, 6, 0, 4.7)
for x in (0, W - 0.12):
    box("Interior", "wallgrey", x, x + 0.12, 0.1, 6, 0, 4.7)
fill.room(b, 0.12, 5.8, 0.3, 4.6, 0.1, 3.6, shelves=5, counter=True, kinds=["k3", "k6", "k4", "k1", "k5", "k9"])
fill.room(b, 6.15, 13.38, 1.9, 4.6, 0.1, 3.6, shelves=6, counter=False, tubes=3)
for x in (0, 5.88, 13.4):
    box("Piers", "iron", x, x + 0.21, -0.65, 2.7, 0, 4.7)
box("Roof", "ash", 0.22, 14.25, -1, 6, 8.12, 8.54)
box("Coping", "plaster", 0.87, 13.65, -1, 5.95, 8.54, 8.62)
for i in range(130):
    x = random.uniform(0.5, 14)
    box(
        "Wear",
        random.choice(["iron", "ash"]),
        x,
        x + random.uniform(0.02, 0.14),
        -1.008,
        -1,
        8.52 - random.random() ** 3 * 0.13,
        8.54,
    )
for x in (1.88, 6.32, 12.17):
    box("Pillars", "ash", x - 0.13, x + 0.13, -0.1, 0.35, 4.72, 8.15)
    box("Corbels", "ash", x - 0.15, x + 0.15, -0.93, 0.22, 7.88, 8.12)
for c, x, r in [("Left shutter", 2.04, 6.19), ("Right shutter", 6.46, 12.04)]:
    box(c, "blue", x, r, 0.005, 0.1, 4.99, 8.2)
    for j in range(42):
        z = 5 + 0.076 * j
        box("Slats", "rib", x, r, -0.016, 0.005, z, z + 0.014)
        box("Slats", "iron", x, r, -0.014, 0.005, z + 0.014, z + 0.025)
    box(c, "iron", x, r, -0.05, 0.1, 8, 8.18)
for x in (6.2, 12.16):
    box("Posts", "iron", x, x + 0.05, -0.32, -0.28, 4.69, 6.56)
print_board("Pavan", "oil", 6, 12.34, 4.98, 6.4, -0.35)
box("Sill", "ash", 0.2, 13.8, -0.45, 0.2, 4.59, 4.9)


# Alternating folded ridges follow the fall of the sheets. Replacement zinc patches on top.
def sheet(c, m, l, r, y, d, z, t):
    n = round((r - l) / 0.045)

    def p(i, v):
        return (l + (r - l) * i / n, y + (d - y) * v, z + (t - z) * v + 0.023 * (i % 2))

    for i in range(n):
        b.face(c, m, [p(i, 0), p(i + 1, 0), p(i + 1, 1), p(i, 1)])


for j, m in enumerate(
    [
        "milk",
        "rust",
        "rust",
        "oxide",
        "rust",
        "zinc",
        "rust",
        "rust",
        "oxide",
        "rust",
        "oxide",
        "rust",
    ]
):
    x = -1.36 + j * 1.28
    sheet("Tin", m, x, x + 1.28, -1.61, 0, 3.97, 4.79)
    for i in range(9):
        a = x + random.random() * 1.17
        v = random.uniform(0.1, 0.8)
        sheet(
            "Wear",
            random.choice(["oxide", "rust", "rust"]),
            a,
            a + 0.084,
            -1.61 + 1.61 * v,
            -0.01,
            4.001 + 0.82 * v,
            4.82,
        )
sheet("Patches", "milk", 8.9, 10.15, -1.57, -0.12, 4.04, 4.78)
sheet("Patches", "zinc", 3.1, 4.35, -0.7, -0.05, 4.49, 4.83)
sheet("Lower shade", "ash", 7.08, 14.08, -1.61, -1.02, 3.62, 3.92)
box("Juice fascia", "ivory", 0, 5.76, -1, -0.8, 2.96, 4.02)
b.text(
    "Shop lettering",
    "milk",
    "S.R JUICE CENTRE",
    0.27,
    5.46,
    3.23,
    3.55,
    -1,
    0.055,
    "Helvetica.ttc",
    bold=0.009,
)
print_board("Tea board", "tea", 5.76, 13.34, 2.99, 4.04, -1)
# Two suspended cloths with asymmetric tie points, longitudinal folds and scalloped hems.
for c, m, a, d, h, k in [
    ("Maroon shade", "wine", -0.31, 4.52, 2.97, 2.17),
    ("Canvas", "linen", 6.52, 12.89, 3, 1.96),
]:

    def cloth(i, j):
        u = i / 55
        v = j / 12
        hem = k + (0.86 * u**2.4 if m == "linen" else 0) + 0.04 * math.sin(u * 8)
        return (
            a + (d - a) * u + v * (0.92 - 1.3 * u if m == "linen" else -0.24 * u),
            -0.96
            - v * 0.24
            + 0.014 * math.sin(37 * u + 9 * v)
            + 0.006 * math.sin(53 * v + 5 * u),
            h + (hem - h) * v,
        )

    for i in range(55):
        for j in range(12):
            b.face(
                c,
                m,
                [cloth(i, j + 1), cloth(i + 1, j + 1), cloth(i + 1, j), cloth(i, j)],
            )
for x, r in [(0.09, 5.83), (6.14, 13.4)]:
    box("Landing", "ash", x, r, -0.84, 2.7, 0, 0.12)
    box("Step", "oxide", x, r, -1.08, -0.82, 0, 0.06)
for x, r in [(0, 3.44), (9.83, 12.95)]:
    box("Counter", "wood", x, r, -0.96, -0.24, 0.1, 1.14)
    box("Counter", "paper" if x else "ivory", x, r, -1, -0.96, 0.27, 1.14)
    for i in range(12):
        u = x + i * (r - x) / 12
        for j in range(3):
            z = 0.31 + 0.27 * j
            box(
                "Stock",
                random.choice(["milk", "paper", "linen", "wine", "ash"]),
                u,
                u + 0.245,
                -1.021,
                -1,
                z,
                z + 0.24,
            )
            box("Stock", "oxide", u + 0.03, u + 0.2, -1.03, -1.02, z + 0.08, z + 0.11)
        for j in range(random.randrange(1, 4)):
            z = 1.14 + j * 0.105
            box(
                "Stock",
                random.choice(["linen", "milk", "amber"]),
                u,
                u + 0.24,
                -0.91,
                -0.53,
                z,
                z + 0.1,
            )
for x in [6.05, 6.63, 7.21, 7.79]:
    for j in range(2):
        z = 0.12 + j * 0.4
        box("Crates", "wood", x, x + 0.55, -1, -0.6, z, z + 0.39)
        for i in range(8):
            box(
                "Stock",
                "rust",
                x + 0.07 * i,
                x + 0.07 * i + 0.04,
                -1.02,
                -1,
                z,
                z + 0.37,
            )
    for i in range(6):
        b.ring("Stock", "amber", x + 0.05 + i * 0.09, 0.95, 0, 0.055, -0.97, -0.8, 8)
for j in range(5):
    z = 0.3 + j * 0.36
    box("Shelves", "wood", 6.2, 13.35, 1.1, 1.8, z, z + 0.05)
    for i in range(26):
        x = 6.21 + i * 0.27
        box(
            "Stock",
            random.choice(["ash", "wine", "wood", "paper"]),
            x,
            x + 0.24,
            1.2,
            1.45,
            z + 0.06,
            z + 0.29,
        )

# Dark metal letter returns, recessed side bays and cable suspension
b.text(
    "Letter returns",
    "iron",
    "S.R JUICE CENTRE",
    0.25,
    5.48,
    3.2,
    3.57,
    -1,
    0.024,
    "Helvetica.ttc",
    bold=0.016,
)
# open bays at both ends of the upper floor: railing in front, barred window in the set back wall
for a, d in [(0.05, 1.75), (12.32, W - 0.05)]:
    m = (a + d) / 2
    box("Bays", "k5", m - 0.55, m + 0.55, 1.24, 1.32, 5.75, 7.2);box("Bays", "iron", m - 0.48, m + 0.48, 1.22, 1.25, 5.82, 7.13)
    for i in range(7):
        b.tube("Hardware", "ash", [(m - 0.42 + i * 0.14, 1.2, 5.82), (m - 0.42 + i * 0.14, 1.2, 7.13)], 0.012, 5)
    for z in (4.95, 5.25, 5.55):
        b.tube("Bays", "iron", [(a, 0.0, z), (d, 0.0, z)], 0.02, 6)
    for i in range(4):
        x = a + 0.03 + (d - a - 0.06) * i / 3
        b.tube("Bays", "iron", [(x, 0, 4.7), (x, 0, 5.57)], 0.022, 6)
    b.tube("Hardware", "k5", [(a + 0.12 if a < 1 else d - 0.12, 1.22, 4.7), (a + 0.12 if a < 1 else d - 0.12, 1.22, 8.1)], 0.05, 8)
random.seed(5)
for i, (x, m, h) in enumerate([(0.4, "k2", "k3"), (0.95, "k4", "k6"), (1.5, "k2", "k4"), (2.05, "k1", "k3"), (2.6, "k2", "k6")]):
    fill.basket(b, x, -1.35, 0.02, 0.25, 0.32, m, h)
fill.hang(b, 3.7, 5.6, -0.7, 2.75, 7, 0.45);fill.hang(b, 9.9, 13.2, -0.6, 2.8, 10, 0.4)
for x in (6.6, 7.8, 11.6, 12.9):
    b.tube("Hardware", "iron", [(x, -1, 3.2), (x, -1.22, 2.83)], 0.013, 6)
for j in range(3):
    x = 10.5 + j * 0.69
    b.ring("Stock", "wine", x, 0.96, 0, 0.2, -1.05, -1.04, 12)
    b.ring("Stock", "amber", x, 0.96, 0, 0.115, -1.06, -1.05, 12)
for j in range(9):
    x = 6.9 + j * 0.24
    b.tube("Stock", "amber", [(x, -0.9, 0.9), (x, -0.9, 1.16)], 0.086, 8)
box("Forecourt", "paving", -2, W + 2, -4, 0, -0.14, 0)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Goods", "Shelving", "Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.finish(0)
