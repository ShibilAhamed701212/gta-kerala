"""MG Road, Kasaragod. Coordinates in metres, pavement z=G. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Aishwarya Studio corner with Chemnad Traders", name)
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


# x along MG Road, y along the phone shops. The arc meets each tangent at R.
W, D, R, G = 11.47, 24.45, 1.342, -0.92
paints(
    grime=0x39332F,
    navy=0x272D43,
    soot=0x464040,
    bronze=0x806957,
    green=0x69795F,
    indigo=0x31438C,
    cream=0xB8AD92,
    red=0xA94237,
    amber=0xC77A37,
    teal=0x237772,
    peach=0xC98875,
)
b.mat("concrete", 0x706764, scan="cream_weathered", tint=0x878080, uv=2.1)
b.mat("chalk", 0xB4A79B, scan="cream_weathered", tint=0xD0C7BB, uv=1.8)


def side(u, v, z):
    return v, -u, z


def panel(c, key, x, r, z, t, y, M):
    b.sign(key, f"sign_{name}_{key}.png")
    box(c, "iron", x, r, y, y + 0.09, z, t, "f", M=M)
    b.face(
        c,
        key,
        [M(x, y, z), M(r, y, z), M(r, y, t), M(x, y, t)],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )


def flank(c, key, a, r, z, t, x=-0.054):
    panel(c, key, -r, -a, z, t, x, side)


def curve(c, m, z, t, a, d, n=16):
    for i in range(n):

        def bend(u, v, h):
            ang = (u + i) * math.pi / (2 * n)
            return R - (R - v) * math.cos(ang), R - (R - v) * math.sin(ang), h

        # radial cross sections with top, base and vertical reveals
        for pts in [
            [(0, a, z), (1, a, z), (1, a, t), (0, a, t)],
            [(0, d, t), (1, d, t), (1, d, z), (0, d, z)],
            [(0, d, t), (0, a, t), (1, a, t), (1, d, t)],
            [(0, d, z), (1, d, z), (1, a, z), (0, a, z)],
        ]:
            b.face(c, m, [bend(*p) for p in pts])


box("Core", "chalk", 3.3, W, 3.4, D, G, 10.67)
box("Rear", "concrete", 1.42, 3.3, D - 0.24, D, G, 10.65)
box("Join", "concrete", W - 0.21, W, 0.42, 3.4, G, 10.65)
for z, t in [(3.48, 3.78), (7.79, 8.02), (10.5, 10.78)]:
    box("Deck", "concrete", R, W, 0.05, 3.56, z, t)
    box("Deck", "concrete", 0.05, R, R, D, z, t)
    curve("Deck", "concrete", z, t, 0.05, R - 0.005)
for z, t in [(3.52, 4.35), (4.35, 5.58), (7.79, 8.5), (8.5, 9.51)]:
    m = "chalk" if z in (3.52, 7.79) else "concrete"
    box(
        "Beam" if z == 7.79 else "Apron",
        m,
        7.42 if z == 7.79 else R,
        8.86 if z == 4.35 else W,
        0,
        0.33,
        z,
        t,
    )
    if z == 7.79:
        box("Lintel", "soot", R, 7.42, 0.12, 0.55, z, t)
    if z == 4.35:
        box("Inset", "concrete", 8.86, W, 0.32, 0.55, z, t)
    box("Parapet", m, 0, 0.33, R, D, z, t)
    curve("Corner" if z == 3.52 else "Round", m, z, t, 0, 0.33)
    for h in [z, t - 0.041]:
        box("Seams", "soot", R, 8.86 if z == 4.35 else W, -0.02, 0.01, h, h + 0.046)
        box("Seams", "soot", -0.02, 0.01, R, D, h, h + 0.046)
        curve("Round", "soot", h, h + 0.046, -0.02, 0.01)
    drip(R, 8.86 if z == 4.35 else W, t, -0.028, 240, 0.66)
    for i in range(375):
        x = random.uniform(R, D)
        w = random.uniform(0.007, 0.066)
        b.face(
            "Wear",
            "grime",
            [
                (-0.026, x, t),
                (-0.026, x + w, t),
                (-0.026, x + w * 0.48, t - random.random() ** 3 * 0.74),
            ],
        )
for x in (1.42, 3.17, 5.12, 7.32, 11.29):
    box(
        "Post" if x == 7.32 else "Pier",
        "concrete",
        x,
        x + 0.209,
        -0.045,
        0.29,
        4.34,
        10.72,
    )
for y in (1.52, 5.32, 8.01, 11.12, 13.65, 17.21, 20.65, 24.11):
    box("Column", "concrete", -0.049, 0.381, y, y + 0.24, 3.4, 10.71)
    for z in (5.54, 9.49):
        box("Collar", "soot", -0.07, 0.414, y - 0.022, y + 0.26, z, z + 0.089)
for a, r, M in [(-D, -R, side), (R, W, None)]:
    for z in (3.82, 8.1):
        box("Recess", "dark", a, r, 3.18, 3.45, z, z + 2.37, M=M)
        for i in range(int((r - a) / 3)):
            x = a + i * 3
            b.glazing(
                "Doors", "iron", "glass", x + 0.56, x + 1.78, z, z + 2.24, 3.08, 2, M=M
            )
            box("Rail", "iron", x, x + 0.045, 0.42, 0.46, z + 1.54, z + 2.22, M=M)
        for h in (1.89, 2.14):
            box("Rail", "iron", a, r, 0.41, 0.468, z + h, z + h + 0.043, M=M)
# Glazed corner studio and the set-back opening beside it.
box("Glass backing", "navy", R, 7.32, 0.39, 0.5, 5.54, 7.78)
b.glazing("Windows", "milk", "glass", R, 7.23, 5.61, 7.77, 0.088, 5, [6.11], fw=0.059)
b.glazing("Return", "steel", "glass", -5.26, -R, 5.59, 7.78, 0.15, 3, [6.11], M=side)
curve("Window bend", "glass", 5.61, 7.77, 0.06, 0.082)
curve("Sash", "milk", 6.08, 6.15, 0.031, 0.119)
box("Upper", "bronze", R, 7.2, -0.102, 0.12, 7.86, 8.84)
b.text(
    "Top",
    "milk",
    "AISHWARYA  STUDIO",
    1.48,
    6.39,
    8.16,
    8.61,
    -0.11,
    0.083,
    "Helvetica.ttc",
)
print_board("Studio", "studio", R, 7.51, 4.54, 5.68, -0.055)
flank("Side", "side", R, 5.31, 4.54, 5.68)
# The photocopy board wraps the radius between the straight studio panels.
curve("Trim", "iron", 4.54, 5.68, -0.055, 0)
b.sign("xerox", "sign_aishwarya_xerox.png")


def wrap(u, z):
    a = u * math.pi * 0.5
    return R - (R + 0.061) * math.cos(a), R - (R + 0.061) * math.sin(a), z


for i in range(16):
    a = i / 16
    d = (i + 1) / 16
    b.face(
        "Xerox",
        "xerox",
        [wrap(a, 4.54), wrap(d, 4.54), wrap(d, 5.68), wrap(a, 5.68)],
        [(a, 0), (d, 0), (d, 1), (a, 1)],
    )
print_board("Pumps", "pumps", 8.88, 11.47, 4.63, 6.13, 0.19)
for y, z, r in [(5.82, 6.64, 0.53), (6.18, 5.74, 0.503)]:
    b.ring(
        "Dish" if z < 6 else "Aerial",
        "cream" if z < 6 else "iron",
        0,
        z,
        0,
        r,
        0,
        0.079,
        32,
    )
    # rotate disks into the wall fixtures' own planes
    key = ("Dish" if z < 6 else "Aerial", "cream" if z < 6 else "iron")
    for items in [b.parts, b.low]:
        items[key] = [
            (
                [
                    (-0.41 + 0.31 * u + 0.951 * v, y - 0.951 * u + 0.31 * v, h)
                    for u, v, h in pts
                ],
                uv,
            )
            for pts, uv in items[key]
        ]
    b.tube(
        "Hardware",
        "iron",
        [(-0.34, y, z), (-0.77, y, z - 0.16), (-0.05, y, z - 0.58)],
        0.035,
    )


# Cantilevered and tipped Chemnad advertising boards above the counter.
def tea_plane(x, y, z):
    return (
        x,
        -2.301 - 0.027 * (x - 2.354) - 0.25 * (z - 2.415) / 1.286 + y,
        z + max(0, (6.19 - x) / 3.836) * (0.168 - 0.095 * (z - 2.415) / 1.286),
    )


panel("Tea", "tea", 2.354, 6.19, 2.415, 3.701, 0, tea_plane)
panel("Traders", "traders", 6.19, 10.813, 2.415, 3.701, 0, tea_plane)
box("Canopy", "iron", 2.38, 10.84, -2.25, 0.61, 3.19, 3.32)
for i in range(52):
    x = 2.42 + 0.16 * i
    box("Hardware", "soot", x, x + 0.048, -2.27, 0.54, 3.152, 3.198)
for x in (2.54, 5.7, 8.5, 10.64):
    b.tube("Brace", "iron", [(x, -2.19, 3.235), (x, 0.1, 4.34)], 0.042)
box("Dark shop", "dark", 3.48, W, 0.91, 3.5, G, 3.46)
for x in (3.56, 6.08, 8.71, 11.2):
    box("Supports", "iron", x, x + 0.19, -0.34, 1.17, G, 3.27)
for i in range(3):
    x = 3.87 + 2.57 * i
    b.glazing(
        "Cabinet",
        "soot",
        "glass",
        x,
        x + 2.23,
        -0.55,
        2.43,
        0.25,
        2,
        [0.26, 1.06, 1.86],
    )
    for j in range(5):
        box(
            "Hardware",
            "bronze",
            x,
            x + 2.23,
            0.33,
            0.85,
            0.024 + j * 0.444,
            0.06 + j * 0.444,
        )
        for k in range(8):
            a = x + 0.275 * k
            box(
                "Stock",
                random.choice(["bronze", "navy", "cream", "teal", "soot"]),
                a,
                a + 0.22,
                0.46,
                0.881,
                0.061 + j * 0.444,
                0.366 + j * 0.444,
            )
# Side-road stalls, deep-set entrance, red network signs and blue mobile counters.
box("Side shops", "dark", 1.71, 3.48, 1.45, D, G, 3.54)
box("Stoep", "concrete", -0.27, 1.98, 1.56, D, G, -0.61)
for y in (1.95, 5.29, 7.04, 11.24, 13.68, 17.3, 20.67, 24.16):
    box("Jamb", "indigo" if y > 6 else "chalk", 0.16, 1.83, y, y + 0.196, -0.62, 3.52)
for i, (a, r, m) in enumerate(
    [
        (2.13, 5.27, "navy"),
        (5.49, 6.99, "green"),
        (7.32, 11.23, "indigo"),
        (11.46, 13.6, "bronze"),
        (13.92, 17.25, "red"),
        (17.51, 20.62, "indigo"),
        (20.91, 24.12, "navy"),
    ]
):
    box("Stall", m, 1.58, 1.76, a, r, -0.61, 3.42)
    b.glazing(
        "Display", "iron", "glass", -r, -a, 0.18, 2.24, 0.48, 3, [0.95, 1.57], M=side
    )
    box("Counter", m, 0.02, 1.26, a, r, -0.61, 0.068)
    box("Worktop", "steel", -0.04, 1.23, a - 0.011, r + 0.011, 0.068, 0.116)
    for j in range(4):
        z = 0.298 + j * 0.437
        box("Hardware", "steel", 0.52, 1.28, a, r, z, z + 0.023)
        for k in range(7):
            u = a + (r - a) * k / 7
            box(
                "Stock",
                random.choice(["amber", "cream", "indigo", "milk", "iron", "green"]),
                0.57,
                0.855,
                u,
                u + (r - a) * 0.116,
                z + 0.024,
                z + 0.361,
            )
flank("Mobile", "vivo", 2.16, 3.73, -0.533, 0.168, -0.069)
flank("Vodafone", "supernet", 1.906, 5.302, 1.936, 3.754, -0.15)
flank("Vi", "vi", 8.08, 10.71, 4.3, 5.31)
flank("FarVi", "farvi", 17.38, 20.79, 3.606, 4.54)
flank("Phone", "phone", 7.01, 10.91, 2.433, 3.436, -0.077)
flank("Smart", "smart", 20.5, D, 1.96, 2.42, -0.108)
box("Red fascia", "red", -0.21, 0.1, 5.32, 7.84, 2.08, 4.21)
for y in (13.76, 17.46, 20.87):
    box("Panels", "indigo", -0.061, 0.116, y, y + 3.17, 2.44, 3.46)
for i in range(14):
    y = 13.89 + i * 0.226
    b.tube("Hardware", "iron", [(0, y, 2.41), (-0.096, y, 2.08)], 0.014)
    b.ring(
        "Stock",
        random.choice(["red", "amber", "indigo"]),
        0.17,
        1.5 + (i % 4) * 0.13,
        0.051,
        0.046,
        y,
        y + 0.068,
        10,
    )
# Kiosk set into the rounded bay, sun bleached cloth valance and hanging packets.
box("Kiosk", "dark", 0.92, 3.46, 1.4, 2.1, G, 2.47)
print_board("Ali", "ali", 1, 3.35, 1.735, 2.19, 1.038)
box("Hood", "concrete", 0.69, 3.64, 0.34, 1.53, 2.43, 3.43)
curve("Valance", "concrete", 2.51, 3.55, -0.14, 0.101)
for x in (0.92, 2.75, 3.49):
    box("Kiosk frame", "chalk", x, x + 0.094, 0.98, 1.5, -0.58, 1.79)
for j in range(6):
    for i in range(11):
        x = 1.23 + i * 0.185
        z = 0.022 + j * 0.26
        box(
            "Stock",
            random.choice(["amber", "red", "peach", "milk", "navy", "teal"]),
            x,
            x + 0.163,
            1.129,
            1.39,
            z,
            z + 0.232,
        )
for j in range(4):
    z = -0.61 - 0.076 * j
    box("Steps", "chalk", 1, 3.55, 0.67 - j * 0.266, 1.39, G, z)
# Sun-faded valance, stitched drops, bent sheet edges and steel angle hangers.
for i in range(15):
    a = i * math.pi / 30
    x = R - (R + 0.149) * math.cos(a)
    y = R - (R + 0.149) * math.sin(a)
    b.tube(
        "Hardware",
        "soot",
        [(x, y, 3.51), (x, y, 2.51 + random.uniform(-0.065, 0.065))],
        0.009,
        5,
    )
b.face(
    "Cloth",
    "chalk",
    [(0.12, -0.35, 1.92), (0.9, -0.35, 1.94), (0.9, 0.27, 2.48), (0.12, 0.27, 2.48)],
)
for i in range(34):
    x = 0.24 + i * 0.122
    box("Hardware", "steel", x, x + 0.096, -0.5, 0.86, 3.441, 3.497)
for i in range(7):
    z = 0.013 + i * 0.26
    box("Hardware", "iron", 1.1, 2.91, 1.059, 1.14, z, z + 0.019)
for i in range(7):
    x = 2.82 + i * 0.083
    b.tube(
        "Stock",
        ["red", "green", "peach", "cream"][i % 4],
        [(x, 1.02, 1.66), (x - 0.14, 0.96, 0.74 + i * 0.023)],
        0.045,
    )
for i in range(4):
    box("Crates", "amber", -0.105, 0.15, 4.14 + i * 0.53, 4.641 + i * 0.53, -0.59, 0.22)
    for j in range(6):
        box(
            "Hardware",
            "bronze",
            -0.117,
            -0.1,
            4.159 + i * 0.53,
            4.625 + i * 0.53,
            -0.46 + j * 0.108,
            -0.435 + j * 0.108,
        )
for y in (11.58, 14.42, 18.03, 21.88):
    box("Hardware", "lamp", -0.02, 0.22, y, y + 0.78, 2.366, 2.389)
box("Forecourt", "paving", -8, W, -6, D, G - 0.1, G)
b.context.add("Forecourt")
b.far = {c for c, _ in b.low} - {
    "Wear",
    "Hardware",
    "Stock",
    "Forecourt",
    "Doors",
    "Brace",
    "Seams",
}
b.finish(G)
