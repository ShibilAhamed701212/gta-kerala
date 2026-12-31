"""MG Road, Kasaragod. Coordinates in metres, pavement z=0. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "A.K. Brothers to Walkwell and New Badriya", name)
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
# roof:6256. x increases towards Walkwell. Irregular west bays from the joint solve.
# Last visible wall point in walkwell-1 is x=37.98. Rear limit inferred.
W = 38.05
posts = [0, 3.443, 6.927, 11.1, 14.8, 18.5, 22.2, 25.9, 29.6, 33.29, W]
for m, h in dict(
    aged=0x746B67,
    beige=0xCCB385,
    cap=0x383944,
    ruby=0xA83536,
    rim=0x572625,
    sky=0x3F5684,
    navy=0x252B55,
    brick=0x723638,
    wood=0x634934,
    pink=0xB77881,
    rose=0x943339,
    green=0x55652D,
    yellow=0xC69641,
    clothblue=0x466084,
    smoke=0x22202A,
    stain=0x4C4847,
).items():
    b.mat(m, h)
import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b);b.mat("mould", 0x3A3836);b.mat("mould2", 0x55514C);b.mat("doorblue", 0x3C4A5C);b.mat("doorwood", 0x5A4535)
b.mat("cement", 0x888782, scan="cream_weathered", tint=0xADA9B4, uv=2.4)
b.mat("peach", 0xBBA394, scan="pink_plaster", tint=0xD8C8CC, uv=4)


def rect(c, m, x, r, z, t, y):
    b.face(c, m, [(x, y, z), (r, y, z), (r, y, t), (x, y, t)])


# Back steps in 2.5 metres behind the last two units.
for a, d, depth in [(0, 26.26, 12.63), (26.26, W, 10.13)]:
    box("Rear", "plaster", a, d, 2.36, depth, 3.5, 9.95);box("Rear", "plaster", a, d, 5.2, depth, 0, 3.52)
    box("Roof", "cement", a, d, -0.22, depth, 9.95, 10.14)
for x in [0, W - 0.16]:
    box("Returns", "cement", x, x + 0.16, 0.12, 5.3, 0, 9.95)
for x in posts:
    box("Piers", "cement", x - 0.085, x + 0.085, 0.05, 0.29, 2.73, 10.04)
    box(
        "Ground columns",
        "iron" if x < 7 else "aged",
        x - 0.13,
        x + 0.13,
        0.13,
        0.58,
        0,
        2.88,
    )
for z in (3.519, 6.866):
    box("Slab", "cement", 0, W, 0, 2.46, z - 0.18, z)
    box("Band", "plaster", 0, W, 0.06, 0.42, z - 0.625, z - 0.175)
    for j, (x, r) in enumerate(zip(posts, posts[1:])):
        c = "Mumbai parapet" if j == 2 and z < 4 else "Balconies"
        if j == 7 and z < 4:
            c = "Blue parapet"
        if j == 8 and z < 4:
            c = "Tailor sill"
        box(
            c,
            (
                "beige"
                if c == "Tailor sill"
                else "plaster" if j == 9 and z < 4 else "cement"
            ),
            x + 0.085,
            r - 0.085,
            0.018,
            0.23,
            z,
            z + 1.1,
        )
        box("Rim", "aged", x + 0.085, r - 0.085, -0.013, 0.25, z + 1.066, z + 1.114)
        # Uneven rain wash and chips at exposed slab edges
        for i in range(58 if j not in [8, 9] else 6):
            a = random.uniform(x + 0.09, r - 0.15)
            w = random.uniform(0.013, 0.079)
            v = z + random.choice([0, 1.065])
            h = random.uniform(0.03, 0.57) ** 1.5 * (1 if v == z else -1)
            b.face(
                "Wear",
                random.choice(["aged", "stain", "cement"]),
                [
                    (a, 0.006, v),
                    (a + w, 0.006, v),
                    (a + 0.7 * w, 0.006, v + h * 0.7),
                    (a + 0.2 * w, 0.006, v + h),
                ][:: 1 if h > 0 else -1],
            )
        if j not in (8, 9):
            lo, hi = (0.05, 0.75) if z > 5 else (0.03, 0.5)
            for i in range(120 if z > 5 else 75):
                a = random.uniform(x + 0.09, r - 0.2);w = random.uniform(0.012, 0.1);h = lo + (hi - lo) * random.random() ** 2.2;top = random.random() < 0.72
                v = z + (1.066 if top else 0.0);q = -1 if top else 0.55
                P = [(a, 0.0035, v), (a + w, 0.0035, v), (a + w * 0.72, 0.0035, v + q * h * 0.7), (a + w * 0.35, 0.0035, v + q * h)]
                b.face("Wear", random.choice(["mould", "mould2", "mould2", "aged"]), P if q > 0 else P[::-1])
        if z > 5 and j in (2, 3, 4, 5, 6, 7):
            mid = (x + r) / 2
            h = z + 0.53 - (0.065 if j == 6 else 0)
            c = "Relief " + str(j)
            b.ring(c, "plaster", mid, h, 0.122, 0.03, -0.045, 0.02, 16)
            for dz, span in [(0, 0.57), (0.055, 0.4), (-0.055, 0.4)]:
                box(
                    c,
                    "plaster",
                    mid - span,
                    mid + span,
                    -0.049,
                    0.02,
                    h + dz - 0.013,
                    h + dz + 0.013,
                )
        box("Gallery wall", "peach", x, r, 2.08, 2.36, z, z + 3.17)
        for i in range(2):
            if z < 4 and j >= 8:
                continue
            u = x + (0.53 if j in (1, 2) else 0.37) + i * (r - x) * 0.49
            box(
                "Frames",
                "iron",
                u,
                u + 1.08,
                1.93,
                2.09,
                z + 0.04,
                z + (2.84 if j < 3 else 2.34),
                "b",
            )
            leaf = ["doorblue", "doorwood", "k5", "doorwood"][(j * 2 + i + (z > 5)) % 4]
            for q in (0, 1):
                if (j + i * 3 + q) % 5 == 0:
                    continue
                e = u + 0.075 + q * 0.47
                box("Inset doors", leaf, e, e + 0.455, 1.895, 1.925, z + 0.1, z + 1.95)
                for g in (0.22, 0.86, 1.4):
                    box("Hardware", "ceil" if leaf == "k5" else "iron", e + 0.06, e + 0.395, 1.888, 1.896, z + g, z + g + 0.42)
            if (j + i) % 3 == 0:
                box("Upper things", ["k2", "k9", "k1"][j % 3], u - 0.3, u - 0.05, 1.98, 2.08, z + 1.3, z + 1.75)
            rect(
                "Inset doors",
                "dark",
                u + 0.065,
                u + 1.015,
                z + 0.1,
                z + (2.71 if j < 3 else 2.26),
                1.92,
            )
            box(
                "Transoms",
                "dark" if j < 3 else "aged",
                u,
                u + 1.08,
                1.89,
                1.93,
                z + 1.96,
                z + 2,
            )
            if i == 0 and j >= 3:
                for k in range(6):
                    a = u + 0.14 + 0.15 * k
                    box(
                        "Hardware", "aged", a, a + 0.018, 1.88, 1.92, z + 0.94, z + 1.96
                    )
for j in [7]:
    x, r = posts[j : j + 2]
    b.tube(
        "Gallery rail",
        "iron",
        [(x, 0.1, 4.69), (x, 0.1, 4.92), (r, 0.1, 4.92), (r, 0.1, 4.69)],
        0.018,
        6,
    )
for x in [6.94, 18.49, 29.63, 33.42]:
    b.tube(
        "Downpipes",
        "iron",
        [(x, -0.11, 9.96), (x, -0.11, 4.22), (x, -0.18, 3), (x, -0.18, 0.1)],
        0.046,
    )
# Offices above the arcades
for row in [
    ("AK Malayalam", "mal", 0.145, 3.35, 3.818, 4.61),
    ("AK English", "ak", 3.53, 6.70, 3.805, 4.596),
    ("Cloth merchant", "cloth", -0.05, 3.59, 5.14, 6.12),
    ("Amano", "amano", 11.38, 14.64, 5.73, 6.36),
    ("Upper blue", "service", 14.81, 18.46, 5.51, 6.58),
    ("Ironing", "press", 16, 17.32, 6.97, 7.61),
    ("Sewing", "sew", 22.24, 25.84, 5.56, 6.86),
    ("Tailors", "super", 29.76, 33.14, 6.59, 7.92),
]:
    print_board(*row, -0.15)
# Signs, soffits and canopies at their different measured projections.
for row in [
    ("Tool strip", "tools", 0.23, 6.54, 1.919, 2.462, -0.5),
    ("Mumbai", "food", 6.52, 11.23, 2.353, 3.313, -1.4),
    ("Kajal", "kajal", 11.31, 14.71, 2.468, 3.772, -1.328),
    ("City", "city", 14.98, 18.29, 2.81, 3.83, -1.42),
    ("Footwear", "shoes", 28.905, 32.89, 2.543, 3.863, -3.01),
]:
    print_board(*row)


def tin(c, x, r, y, z, t, n, m):
    def p(i, j):
        u = i / n
        return (
            x + u * (r - x) + (0.49 * u * j if c == "Blue tin" else 0),
            y + (y * -0.99) * j,
            z
            + (t - z) * j
            + (0.013 if c == "Blue tarp" else 0.032) * (i % 2)
            + (0.046 * math.sin(u * 10) if c == "Blue tarp" else 0),
        )

    for i in range(n):
        sheet = m
        if c == "Blue tin" and i % 4 == 1:
            sheet = "tinblue"
        if c == "End shade" and i % 6 == 2:
            sheet = "wood"
        b.face(c, sheet, [p(i, 0), p(i + 1, 0), p(i + 1, 1), p(i, 1)])
        a, d = p(i, 0), p(i + 1, 0)
        b.face(
            c,
            "aged" if c != "Blue tin" else "navy",
            [(a[0], y, a[2] - 0.053), (d[0], y, d[2] - 0.053), d, a],
        )


tin("Blue tarp", -0.045, 6.51, -0.95, 2.457, 2.80, 152, "navy")
tin("Shop eave", 10.54, 18.33, -1.67, 4.0, 4.23, 145, "aged")
tin("Blue tin", 25.77, 28.98, -2.55, 3.084, 3.813, 48, "sky")
for x, r, y, z in [
    (0.1, 6.66, -0.49, 2.18),
    (6.56, 11.2, -1.33, 2.65),
    (11.31, 14.7, -1.28, 2.69),
    (14.98, 18.28, -1.38, 2.98),
    (18.43, 25.88, -1.79, 2.95),
    (25.9, 29.49, -2.44, 2.958),
    (29.53, 32.88, -2.94, 2.72),
]:
    box("Soffits", "iron", x, r, y, 0.38, z, z + 0.13)
    for a in (x + 0.06, r - 0.06):
        box("Supports", "iron", a, a + 0.046, y + 0.09, 0.17, z + 0.1, z + 0.18)
        b.tube(
            "Hardware", "iron", [(a, y + 0.16, z + 0.15), (a, 0, z + 0.93)], 0.023, 5
        )
# Raised serif lettering over open-joint trays.
box("Kannan backing", "iron", 18.43, 25.88, -1.799, 0, 2.77, 4.31)
b.panels(
    "Kannan trays",
    "beige",
    [18.427, 18.84, 20.16, 21.48, 22.8, 24.12, 25.44, 25.878],
    [2.77, 4.282],
    -1.81,
    0.038,
    0.019,
)
box("Trim", "cap", 18.36, 26.06, -1.95, -1.76, 4.277, 4.383)
for c, m, y, dep, z in [
    ("Returns", "rim", -1.85, 0.055, 3.0),
    ("Name", "ruby", -1.904, 0.075, 3.08),
]:
    b.text(
        c,
        m,
        "K.KANNAN & SONS",
        18.94,
        25.29,
        z,
        z + 0.533,
        y,
        dep,
        "Rockwell.ttc",
        bold=0.008,
    )
for s, a, d, z in [
    ("SINCE 1947", 18.99, 19.68, 4.077),
    ("M.G.ROAD KASARAGOD", 24.1, 25.27, 2.817),
]:
    b.text("Hardware", "iron", s, a, d, z, z + 0.086, -1.85, 0.015, "Helvetica.ttc")
# Recesses, display cases, shutters and shop entrances
for a, d in [
    (0, 6.9),
    (6.94, 11.08),
    (11.1, 14.8),
    (14.8, 18.5),
    (18.5, 25.89),
]:
    box("Steps", "aged", a, d, -0.53, 1.86, 0, 0.17)
    box("Treads", "cement", a, d, -0.78, -0.51, 0, 0.088)
    K = {0: ["k2", "k8", "ceil", "k4", "shelf"], 6.94: ["k3", "k6", "k1", "k9"]}.get(a)
    fill.room(b, a + 0.1, d - 0.1, 1.9, 5.15, 0.17, 3.3, shelves=5 if d - a < 5 else 6, kinds=K, counter=a > 11, tubes=2)
    for x in (a, d - 0.1):
        box("Arcade", "roomwall", x, x + 0.1, 0.3, 5.2, 0, 3.5)
    for i in range(6):
        z = 2.46 + i * 0.063
        box("Rolling slats", "iron", a + 0.12, d - 0.12, 0.28, 0.34, z, z + 0.049)
for x in (12.67, 15.35, 22.9, 24.77):
    box("Display case", "wood", x, x + 1.23, -0.68, 0.1, 0.16, 1.14)
    b.glazing(
        "Case frame",
        "aged",
        "smoke",
        x,
        x + 1.23,
        0.24,
        1.1,
        -0.74,
        2,
        [0.55, 0.83],
        0.03,
        0.06,
    )
    for j in range(4):
        for i in range(3):
            u = x + j * 0.295
            h = 0.29 + 0.27 * i
            box(
                "Stock",
                random.choice(["aged", "wood", "pink", "sky"]),
                u,
                u + 0.268,
                -0.77,
                -0.75,
                h,
                h + 0.156,
            )
# Hanging coloured balls and ribbons in the two fancy shops
colors = ["rose", "sky", "pink", "green", "yellow", "navy"]
for x in (11.51, 12.24, 13.17, 14.31, 15.25, 16.3, 17.44, 17.8, 18.08):
    top = 2.45 if x < 15 else 2.79
    b.tube("Stock", "aged", [(x, -0.95, top), (x, -0.95, top - 1.07)], 0.009, 5)
    for i in range(9):
        h = top - 0.11 - i * 0.105
        a = x + random.uniform(-0.12, 0.12)
        b.ring("Stock", random.choice(colors), a, h, 0, 0.093, -1.02, -0.88, 8)
# Sarees pinned along the left of Kannan, flared dresses on the right.
for i, m in enumerate(
    ["rose", "navy", "green", "rose", "brick", "ruby", "iron", "pink", "brick"]
):
    x = 18.85 + i * 0.726
    w = 0.32 if i < 6 else 0.21
    b.prism(
        "Drapery",
        m,
        [
            (x - w, 1.17),
            (x + w, 1.23),
            (x + (0.274 if i < 6 else 0.129), 1.94),
            (x + w, 2.44),
            (x - w, 2.44),
            (x - (0.274 if i < 6 else 0.129), 1.94),
        ],
        -0.87,
        -0.64,
    )
    for j in range(6):
        u = j / 5 - 0.5
        b.tube(
            "Stock",
            m,
            [
                (x + u * w * 2, -0.89, 1.22),
                (x + u * (0.534 if i < 6 else 0.26), -0.89, 1.94),
                (x + u * w * 2, -0.89, 2.43),
            ],
            0.021,
            5,
        )
for x in [21.8, 22.48, 23.16, 23.84, 24.52]:
    for i in range(5):
        h = 1.14 + i * 0.069
        box("Stock", random.choice(colors), x, x + 0.6, -0.93, -0.28, h, h + 0.064)
# Dark hardware shop, measured from the first view. The pavement hides
# the bottoms of the drums. Pipe bundles lean against the central jamb.
b.mat("bottle", 0x1F4A34)
b.mat("drum", 0x1B316D)
b.mat("cord", 0x514D47)
box("Cabinet", "bottle", 0.21, 0.84, -0.89, -0.35, 0, 0.66)
for z in (0.06, 0.51):
    box("Hardware", "iron", 0.24, 0.81, -0.913, -0.89, z, z + 0.022)
for x in (0.32, 0.71):
    b.ring("Hardware", "aged", x, 0.57, 0, 0.017, -0.92, -0.89, 7)
for j in range(2):
    z = 0.04 + 0.39 * j
    b.tube("Drums", "drum", [(3.96, -0.51, z), (3.96, -0.51, z + 0.37)], 0.165, 12)
    b.tube(
        "Drums", "iron", [(3.96, -0.51, z + 0.36), (3.96, -0.51, z + 0.393)], 0.17, 12
    )
for j in range(5):
    x = 3.78 + 0.093 * j
    b.tube(
        "Hardware",
        "cord",
        [(x + 0.13, -0.34, 0.14), (x, -0.35, 1.14 if j < 3 else 1.55)],
        0.036,
        8,
    )
for j, m in enumerate(["brick", "aged", "iron", "smoke", "brick", "navy"]):
    z = 0.02 + j * 0.082
    b.tube("Stock", m, [(4.55, -0.32, z), (4.55, -0.32, z + 0.08)], 0.305, 14)
for i in range(6):
    b.ring(
        "Stock",
        "iron" if i % 2 else "cord",
        5.02 + i * 0.087,
        0.31,
        0.23,
        0.042,
        -0.46 + i * 0.034,
        -0.39 + i * 0.034,
        13,
    )
b.tube("Hardware", "aged", [(5.61, -0.5, 1.61), (6.62, -0.5, 1.46)], 0.015, 6)
b.prism(
    "Hanging stock",
    "bottle",
    [(5.66, 0.79), (6.21, 0.7), (6.34, 1.42), (5.82, 1.53)],
    -0.53,
    -0.45,
)
b.ring("Hardware", "aged", 5.93, 1.37, 0.073, 0.018, -0.56, -0.53, 12)
for a in [0.34, 3.24]:
    box("Shop jambs", "wood", a, a + 0.37, -0.12, 0.27, 0.16, 2.08)
    box("Shop jambs", "cord", a + 0.038, a + 0.33, -0.15, -0.12, 0.76, 1.84)
for j in range(6):
    z = 0.27 + j * 0.256
    box("Racks", "iron", 0.76, 3.17, 1.13, 1.27, z, z + 0.035)
    for i in range(8):
        a = 0.82 + i * 0.289
        box(
            "Stock",
            ["dark", "smoke", "dark", "iron"][(j + 3 * i) % 4],
            a,
            a + 0.25,
            1.17,
            1.24,
            z + 0.035,
            z + 0.184,
            "btd",
        )
b.tube(
    "Hardware",
    "cord",
    [
        (0.86 + 2.93 * u, -0.56, 1.92 - 0.246 * math.sin(math.pi * u))
        for u in [i / 16 for i in range(17)]
    ],
    0.011,
    5,
)
# Folded repair tarp and tie-downs over the corrugated sheet
for i in range(64):

    def edge(j, v):
        u = j / 64
        return (
            0.43 + 6.03 * u,
            -0.93 + v * 0.89,
            2.59
            + v * 0.22
            + 0.125 * math.exp(-(((u - 0.79) / 0.17) ** 2))
            + 0.016 * math.cos(32 * u + v),
        )

    # The folded edge returns to the underlying corrugated tin.
    a, d = edge(i, 0), edge(i + 1, 0)
    b.face("Patch", "tinblue", [(a[0], -0.938, 2.47), (d[0], -0.938, 2.47), d, a])
    b.face(
        "Patch",
        "navy" if i % 5 else "sky",
        [edge(i, 0), edge(i + 1, 0), edge(i + 1, 1), edge(i, 1)],
    )
for x in [0.45, 2.4, 4.69, 6.38]:
    b.tube("Hardware", "iron", [(x, 0, 3.51), (x + 0.33, -0.94, 2.55)], 0.009, 5)
# Narrow servery at the back of Mumbai Vada Pav
box("Servery", "aged", 7.46, 10.71, 0.38, 1.25, 0.17, 1.06)
for i in range(8):
    x = 7.52 + 0.39 * i
    box("Stock", "brick", x, x + 0.34, 0.35, 0.38, 0.28, 1.02)
b.glazing(
    "Hot case", "aged", "smoke", 8.48, 10.35, 1.06, 1.65, 0.4, 3, [1.34], 0.034, 0.044
)
for i in range(8):
    x = 8.51 + 0.22 * i
    b.ring("Stock", "yellow", x, 1.18, 0, 0.077, 0.36, 0.48, 9)
# Hanging packets between the toy strings, plus shelves inside City Fancy.
for i in range(19):
    x = 11.43 + i * 0.336
    h = 2.42 if x < 14.8 else 2.78
    b.tube("Stock", "aged", [(x, -0.71, h), (x, -0.71, h - 0.49)], 0.008, 5)
    for j in range(random.randint(1, 4)):
        z = h - 0.34 - j * 0.216
        box("Stock", random.choice(colors), x, x + 0.166, -0.728, -0.71, z, z + 0.189)
        rect("Stock", "aged", x + 0.02, x + 0.13, z + 0.046, z + 0.104, -0.74)
for j in range(5):
    z = 0.25 + j * 0.31
    box("Stock", "wood", 15.04, 17.88, 0.36, 0.72, z, z + 0.036)
    for i in range(14):
        x = 15.07 + i * 0.195
        box(
            "Stock",
            random.choice(colors),
            x,
            x + 0.16,
            0.44,
            0.46,
            z + 0.035,
            z + random.uniform(0.18, 0.29),
        )
# Counter spanning the folded bolts and the rail supporting the dresses.
box("Counter", "wood", 21.74, 25.19, -0.98, -0.18, 1.03, 1.14)
for x in (21.79, 22.68, 24.28, 25.03):
    box("Counter", "aged", x, x + 0.085, -0.89, -0.21, 0, 1.04)
b.tube("Display rail", "iron", [(18.52, -0.76, 2.42), (25.86, -0.76, 2.42)], 0.028)
for x in (18.61, 21.53, 25.7):
    b.tube("Display rail", "iron", [(x, -0.76, 2.42), (x, -0.76, 2.98)], 0.021)
for i in range(6):
    x = 18.85 + i * 0.726
    for j in range(4):
        z = 1.21 + 0.064 * j
        b.tube(
            "Stock",
            "yellow" if j == 1 else "rose",
            [
                (x - 0.3, -0.925, z),
                (x, -0.93, z + 0.08),
                (x + 0.18, -0.93, z + 0.38),
                (x + 0.26, -0.91, z + 0.78),
            ],
            0.011,
            4,
        )
# Shadow line behind gallery uprights and nested rain scars
for x in posts:
    box("Drip", "aged", x - 0.086, x + 0.086, -0.035, 0.04, 2.98, 9.92)
for z in (3.519, 6.866):
    for i in range(330):
        x = random.uniform(0.06, 29.52)
        v = z + random.uniform(0.006, 0.24)
        h = random.uniform(0.05, 0.64)
        for j in range(3):
            u = x + random.uniform(-0.08, 0.08)
            w = random.uniform(0.01, 0.061)
            b.face(
                "Wear",
                random.choice(["aged", "stain", "cement"]),
                [
                    (u, 0.007, v),
                    (u + w, 0.007, v),
                    (u + w * 0.55, 0.007, v + h * random.random()),
                ],
            )
# Drain stains beneath the slab and a loose power lead above the hardware sign.
for a, d in zip(posts, posts[1:]):
    for i in range(25):
        x = random.uniform(a + 0.08, d - 0.11)
        z = random.choice([2.94, 6.28])
        w = random.uniform(0.02, 0.13)
        b.face(
            "Wear",
            random.choice(["aged", "cement"]),
            [
                (x, 0.04, z),
                (x + w, 0.04, z),
                (x + w * 0.6, 0.04, z + random.uniform(0.04, 0.2)),
                (x, 0.04, z + 0.04),
            ],
        )
for x in (1.6, 4.49):
    b.tube(
        "Hardware",
        "iron",
        [
            (x + 0.72 * u, -0.23, 3.54 - 0.26 * math.sin(u * math.pi))
            for u in [j / 10 for j in range(11)]
        ],
        0.012,
        5,
    )
# Recess below the sign track, downstand and rainwater lip
for a, d in [(0.1, 3.36), (3.54, 6.82)]:
    box("Track", "iron", a, d, -0.025, 0.022, 3.694, 3.789)
    box("Track", "aged", a, d, -0.047, 0.018, 3.406, 3.467)
    box("Track", "stain", a, d, -0.015, 0.068, 2.83, 2.90)
    box("Track", "aged", a, d, -0.051, 0.036, 6.218, 6.264)
for x in [0.32, 3.15, 3.73, 6.63]:
    box("Brackets", "iron", x, x + 0.041, -0.14, 0.04, 3.66, 4.84)
# The double-faced blade at the junction projects about 1.3 m in view 2.
box("Projecting sign", "iron", 6.82, 6.91, -1.29, 0.04, 4.37, 6.23)
for side, x in [(-1, 6.811), (1, 6.919)]:
    box("Projecting sign", "milk", x - 0.008, x + 0.008, -1.26, -0.02, 4.4, 6.18)

    def turn(u, v, z):
        return (x - side * v, -0.63 + side * u, z)

    for j in range(24):
        a = 2 * math.pi * j / 24
        d = 2 * math.pi * (j + 1) / 24
        b.face(
            "Projecting sign",
            "sky",
            [
                turn(0, 0.022, 5.24),
                turn(0.52 * math.cos(a), 0.022, 5.24 + 0.32 * math.sin(a)),
                turn(0.52 * math.cos(d), 0.022, 5.24 + 0.32 * math.sin(d)),
            ],
        )
    box("Projecting sign", "sky", x - 0.02, x + 0.02, -1.23, -0.03, 4.55, 4.62)
for x in [0.16, 3.34, 3.51, 6.8]:
    b.tube("Hardware", "iron", [(x, -0.11, 4.53), (x, -0.11, 4.79)], 0.015, 6)
b.tube("Rail", "iron", [(0, -0.11, 4.773), (6.83, -0.11, 4.773)], 0.011, 6)
# Dark reveal below the slab. Blue sign border, white bottom tape.
for x, r in [(0.19, 3.37), (3.55, 6.77)]:
    box("Returns", "iron", x, r, -0.16, -0.06, 3.767, 3.812)
    box("Returns", "aged", x, r, -0.161, -0.09, 4.608, 4.637)
box("Fascia rail", "aged", 0.235, 6.54, -0.545, -0.5, 1.922, 2.011)
for j in range(6):
    x = 0.55 + j
    box("Tool labels", "iron", x, x + 0.28, -0.553, -0.54, 1.955, 1.987)
# Dark recessed ceiling and shelf returns beneath the low blue shade.
box("Ceiling", "dark", 0.12, 6.78, -0.47, 2.28, 2.07, 2.19)
for a in (0.69, 3.17):
    box("Racks", "iron", a, a + 0.064, -0.1, 1.3, 0.15, 2.09)
# Shallow gallery lights and the iron balustrade pickets around the open bays.
b.mat("alloy", 0xB8B7B1, 0.33, 0.61)
b.mat("lace", 0xD4C7BA)
b.mat("pane", 0x566071, 0.12, alpha=0.23)
b.mat("glow", 0xD3E0ED, emit=0.86)
b.mat("deep", 0x100E19)
b.mat("tinblue", 0x404B77)
for j in (5, 6, 7, 8):
    x, r = posts[j : j + 2]
    for z in ([4.63, 7.98] if j == 7 else [7.98]):
        box("Rails", "alloy", x, r, -0.029, 0.009, z, z + 0.032)
        for a in (x + 0.12, (r + x) / 2, r - 0.12):
            box("Rails", "aged", a, a + 0.036, -0.03, 0.004, z - 1.085, z + 0.02)
for z in (4.46, 4.73, 5.02):
    box("Rails", "iron", 25.98, 29.5, 0.065, 0.092, z, z + 0.019)
for a in [28.96, 29.43]:
    b.tube(
        "Leads",
        "aged",
        [(a, 0.01, 5.91), (a - 0.49, -0.28, 4.92), (a - 1.32, -0.46, 4.26)],
        0.015,
        6,
    )
# Tailor window with drawn-back left drape and a centre sash
box("Tailor lintel", "beige", 29.72, 33.22, -0.059, 0.29, 6.17, 6.59)
b.glazing(
    "Tailor windows",
    "alloy",
    "pane",
    29.73,
    33.23,
    4.625,
    6.191,
    -0.075,
    [30.82, 32.21],
    fw=0.063,
)
box("Sash", "milk", 30.82, 32.22, -0.084, -0.009, 5.13, 5.194)
rect("Curtain shadow", "smoke", 29.73, 33.25, 4.61, 6.22, 0.34)
for i in range(48):

    def fold(j, z):
        u = j / 48
        return (
            30.16 + 3.12 * u + (z - 4.62) * 0.406 * (1 - u) ** 4,
            0.135 + 0.08 * (j % 2),
            z,
        )

    b.face(
        "Pleats",
        "lace",
        [fold(i, 4.62), fold(i + 1, 4.62), fold(i + 1, 6.19), fold(i, 6.19)],
    )
print_board("Window lettering", "paneprint", 30.97, 32.063, 5.43, 5.91, -0.1)


# New Badriya beyond the Walkwell pier. Sheared panel rising to the right.
def slope(x, y, z):
    return x, y, z + 0.373 * (x - 34.21)


b.sign("badriya", "sign_kannan_badriya.png")
box("Badriya frame", "wood", 34.21, W, -0.24, 0.06, 6.721, 7.691, "f", M=slope)
b.face(
    "Badriya",
    "badriya",
    [
        slope(x, -0.243, z)
        for x, z in [(34.21, 6.72), (W, 6.72), (W, 7.69), (34.21, 7.69)]
    ],
    [(0, 0), (1, 0), (1, 1), (0, 1)],
)
box("Upper hall", "roomwall", 33.35, W, 1.75, 1.8, 4.47, 6.34);box("Upper hall", "tube", 34.6, 35.8, 1.6, 1.64, 6.1, 6.14)
for j in range(20):
    x = 33.44 + j * 0.059
    box("Pleats", "aged", x, x + 0.058, 0.58 + 0.04 * (j % 2), 0.81, 4.54, 6.22)
box("Upright", "wood", 37.02, 37.17, 0.18, 0.36, 4.58, 6.34)
for x in (34.91, 36.78):
    for z in (2.47, 5.37):
        box("Lamps", "glow", x, x + 0.83, 0.6, 0.67, z, z + 0.025)
tin("End shade", 32.77, W, -1.76, 3.27, 3.68, 82, "aged")
b.tube("Gutter", "alloy", [(33.04, -1.8, 3.212), (W, -1.8, 3.212)], 0.064, 10)
for x in [33.45, 34.81, 36.59, 37.37]:
    b.tube("Bands", "iron", [(x, -1.8, 3.212), (x + 0.032, -1.8, 3.212)], 0.071, 8)
for a, r in [(25.9, 29.55), (29.67, 33.21), (33.39, W)]:
    box("Shops", "roomwall", a, r, 5.05, 5.2, 0, 3.5);fill.room(b, a + 0.08, r - 0.08, 2.1, 5.05, 0.11, 2.95, shelves=5, tubes=2)
    box("Threshold", "aged", a, r, -0.17, 2.18, 0, 0.11)
    box("Step", "cement", a, r, -0.52, -0.12, -0.13, 0.006)
    box("Shade ceiling", "navy", a, r, -1.57, 2.14, 2.94, 3.03)
    for j in range(5):
        box("Slats", "iron", a, r, 0.114, 0.168, 2.57 + j * 0.073, 2.63 + j * 0.073)
    for x in (a + 0.12, r - 0.16):
        box("Architrave", "iron", x, x + 0.071, 0.08, 1.4, 0.11, 2.66)
    for k in range(3):
        x = a + 0.39 + k * 0.73
        box("Hardware", "glow", x, x + 0.074, 1.16, 1.22, 2.26, 2.301)
# Shoes in pairs on open racks and cartons at the foot of the doorway
for a, r in [(26.26, 27.5), (29.78, 30.54), (31.62, 33.11)]:
    for i in range(6):
        z = 0.29 + i * 0.327
        box("Shoe shelves", "smoke", a, r, 0.36, 0.85, z, z + 0.034)
        for j in range(int((r - a) / 0.32)):
            x = a + j * 0.32
            b.prism(
                "Exhibits",
                random.choice(["iron", "wood", "cord", "smoke"]),
                [
                    (x, z + 0.04),
                    (x + 0.285, z + 0.04),
                    (x + 0.28, z + 0.148),
                    (x + 0.21, z + 0.154),
                    (x + 0.15, z + 0.104),
                    (x, z + 0.082),
                ],
                0.384,
                0.67,
            )
for j in range(3):
    for i in range(4):
        x = 29.61 + j * 0.34
        z = 0.12 + i * 0.135
        box(
            "Packets",
            random.choice(["brick", "aged", "green", "navy"]),
            x,
            x + 0.33,
            -0.65,
            -0.26,
            z,
            z + 0.128,
        )
        rect("Packets", "cement", x + 0.036, x + 0.17, z + 0.03, z + 0.094, -0.655)
# Fascia conduit, balcony cables, brackets and soot below the upper beam at A.K.
for i in range(5):
    x = 6.65 + 0.044 * i
    b.tube(
        "Leads",
        "iron",
        [
            (x + 0.19, -0.39, 5.17),
            (x, -0.29, 4.59),
            (x + 0.035, -0.29, 3.22),
            (x - 0.012, -0.43, 2.65),
        ],
        0.015,
        5,
    )
for x in (1.73, 4.91):
    b.ring("Drain", "aged", x, 6.447, 0.084, 0.039, -0.072, 0.04, 15)
    b.ring("Drain", "iron", x, 6.447, 0, 0.084, -0.108, 0.03, 15)
for z in [2.867, 6.241]:
    for x, r in [(0.16, 3.31), (3.57, 6.71)]:
        box("Weather strip", "aged", x, r, 0.012, 0.054, z, z + 0.04)
        for j in range(70):
            a = random.uniform(x, r - 0.04)
            b.face(
                "Wear",
                "aged",
                [
                    (a, 0.021, z + 0.03),
                    (a + 0.028, 0.021, z + 0.022),
                    (a + 0.022, 0.021, z + random.uniform(0.05, 0.21)),
                ],
            )
# Service wires follow the beam and turn up from the Mumbai parapet.
for points in [
    [(0, 5.79), (3.42, 5.84), (6.83, 5.92), (11, 6.01)],
    [(0, 5.67), (3.5, 5.7), (6.87, 5.79), (11, 5.82)],
    [(0, 5.06), (3.44, 4.93), (6.84, 4.92), (11, 4.89)],
    [(0, 4.68), (6.72, 4.62), (9.81, 4.54), (11, 4.55)],
    [
        (6.61, 4.56),
        (7.13, 4.02),
        (8.12, 3.71),
        (9.27, 3.63),
        (9.96, 4.04),
        (10.38, 5.75),
        (10.65, 6.34),
    ],
    [(6.6, 4.18), (7.18, 3.65), (8, 3.52), (8.4, 3.72), (9.34, 4.45), (9.77, 5.06)],
    [
        (6.79, 3.61),
        (7.14, 3.56),
        (8.05, 3.64),
        (9.34, 4.45),
        (9.85, 4.69),
        (10.3, 5.16),
        (10.72, 6.36),
    ],
    [(6.6, 4.55), (7.27, 4.49), (10.26, 3.47), (10.53, 4.16), (10.67, 5.63)],
    [(3.45, 4.94), (4.12, 4.46), (5.25, 3.55), (6.6, 2.73)],
]:
    y = -0.32 if points[0][0] == 0 else -0.46
    b.tube("Leads", "iron", [(x, y, z) for x, z in points], 0.009, 5)

# Leads fastened at the gallery posts, including the low wire over the curtains.
for path in [
    [(22.64, 6.35), (26.1, 6.59), (29.79, 6.91), (33.46, 7.42), (37.7, 7.62)],
    [(25.9, 6.69), (29.76, 7.04), (33.31, 7.23), (37.7, 7.85)],
    [(26.18, 4.68), (29.6, 5.29), (33.31, 6.09), (37.57, 6.72)],
    [(33.66, 3.68), (33.4, 6.1), (33.22, 8.21)],
]:
    b.tube("Leads", "iron", [(x, -0.31, z) for x, z in path], 0.012, 6)
# One flat silhouette in place of the pleats at long range.
b.to = "far"
b.face(
    "Distant drape",
    "lace",
    [(30.16, 0.19, 4.62), (33.24, 0.19, 4.62), (33.24, 0.19, 6.19), (30.8, 0.19, 6.19)],
)
rect("Distant drape", "aged", 33.44, 34.61, 4.54, 6.22, 0.6)
b.to = "both"
# The two end awnings have separate pitches and patchy oxidation on the high side.
for i in range(104):
    x = random.uniform(26.22, 28.85)
    y = random.uniform(-1.4, -0.12)
    z = 3.813 + y * 0.289 + 0.043
    b.face(
        "Wear",
        random.choice(["aged", "cement", "stain"]),
        [(x, y, z), (x + 0.041, y, z), (x + 0.016, y + 0.124, z + 0.037)],
    )
for x in (33.47, 35.78, 37.16):
    b.tube("Hardware", "iron", [(x, -1.25, 3.08), (x, -1.25, 2.81)], 0.015, 6)
    b.tube("Hardware", "aged", [(x, -1.25, 2.81), (x, -1.25, 2.74)], 0.061, 8)
box("Forecourt", "paving", -2, W + 2, -4, 0, -0.14, 0)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {"Goods", "Shelving", 
    "Forecourt",
    "Stock",
    "Wear",
    "Hardware",
    "Folds",
    "Pleats",
    "Leads",
    "Exhibits",
    "Packets",
    "Tool labels",
    "Rolling slats",
    "Bands",
    "Brackets",
    "Weather strip",
    "Slats",
    "Drain",
}
b.finish(0)
