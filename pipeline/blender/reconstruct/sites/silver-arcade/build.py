import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parents[1]))
from arch import *

name = folder.name
b = Building(name, json.loads((folder / "site.json").read_text())["title"], name)
for m, h in dict(
    white=0xE2DFD8,
    black=0x171820,
    shadow=0x242125,
    iron=0x404043,
    steel=0x938E89,
    stone=0x898076,
    red=0xB62029,
    gold=0xE8AC32,
    green=0x478069,
    blue=0x306A97,
    wood=0x674137,
    rust=0x853E2B,
    glass=0x465158,
    cream=0xC8B599,
    pink=0xCD6985,
).items():
    b.mat(m, h, 0.3 if m in ("glass", "steel") else 0.67)
b.mat("plaster", 0xC8BDAB, scan="cream_weathered", uv=4)
b.mat("light", 0xFFFFEB, emit=2)
b.mat("pane", 0x9EAFB4, 0.14, alpha=0.2)
M = lambda x, y, z: (x, y, z)


def box(m, a, c, y, d, l, h, k="Shell"):
    b.box(k, m, a, c, y, d, l, h, M=M)


def face(k, m, p, uv=None):
    b.face(k, m, [M(*v) for v in p], uv)


def board(k, a, c, y, l, h):
    b.sign(k, "sign_" + name + "_" + k + ".png")
    box("iron", a, c, y + 0.005, y + 0.105, l, h)
    face(
        k,
        k,
        [(a, y, l), (c, y, l), (c, y, h), (a, y, h)],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )


def lettering(s, a, c, y, l, h, m="white", font="Helvetica"):
    b.text("Letters", m, s, a, c, l, h, y, 0.045, font, M=M)


def line(m, p, r=0.015):
    b.tube("Detail", m, [M(*v) for v in p], r, 6)


def window(k, a, c, y, l, h, n, m="glass", frame="white", rails=()):
    b.glazing(k, frame, m, a, c, l, h, y, n, rails, M=M)
    b.far.update([k, k + " panes"])


def finish():
    b.far.update(k for k, m in b.parts if k not in ("Detail", "Stock", "Wear"))
    b.finish(0)


# Ground origin is the SW arcade's MG Road corner. Opposite shop u runs towards MG Road.
b.mat("peach", 0xE5CAB6)
b.mat("graphite", 0x95979F, emit=0.43)
b.mat("opal", 0xE3ECFF, emit=0.42)
b.mat("indigo", 0x353563)
b.mat("zinc", 0x939D9E, emit=0.14)
b.mat("weather", 0x87958D, scan="monsoon_concrete", uv=3.71, tint=0xC9D3CC)
b.mat("turquoise", 0x318697, emit=0.23)
b.mat("reed", 0x7F8C7E, emit=0.134)
b.mat("mint", 0xB6CBBD)
b.mat("lilac", 0x8188BB)
b.mat("teal", 0x008AC9, emit=0.114)
b.mat("navy", 0x202642)
b.mat("sage", 0x6C7856, emit=0.128)
b.mat("mirror", 0x37464E, 0.12, 0.23, emit=0.25)
b.mat("paving", 0xAE7365, scan="forecourt", uv=2.2, tint=0xBF8982)


def shutter(k, a, c, y, l, h, m):
    box(m, a, c, y, y + 0.08, l, h, k)
    for i in range(int((h - l) / 0.067)):
        z = l + i * 0.067
        box(
            "iron" if k not in ("Sage", "Aqua") else "steel",
            a,
            c,
            y - 0.012,
            y,
            z,
            z + 0.012,
            "Detail",
        )


def balustrade(a, c, y, z):
    n = round((c - a) / 0.59)
    for h in (0.07, 0.59, 0.74):
        box("iron", a, c, y, y + 0.05, z + h, z + h + 0.04)
    for i in range(n):
        x = a + i * (c - a) / n
        w = (c - a) / n
        line("iron", [(x, y, z), (x, y, z + 0.74)], 0.019)
        line("iron", [(x, y, z + 0.07), (x + w, y, z + 0.59)], 0.012)
        line("iron", [(x, y, z + 0.59), (x + w, y, z + 0.07)], 0.012)
        box(
            "steel",
            x + w / 2 - 0.058,
            x + w / 2 + 0.058,
            y - 0.02,
            y + 0.02,
            z + 0.27,
            z + 0.38,
            "Detail",
        )


def canopy(a, c, z):
    box("iron", a, c, -1.1, 2, z, z + 0.046)
    box("rust", a, c, -1.14, -1.09, z - 0.07, z + 0.09)
    for i in range(int((c - a) * 12)):
        x = a + i / 12
        line("steel", [(x, -1.11, z - 0.015), (x, 1.88, z - 0.015)], 0.021)
    for i in range(int((c - a) / 1.2) + 1):
        x = a + 1.2 * i
        box("iron", x, x + 0.048, -1.11, 2, z - 0.087, z, "Detail")


def cartons(a, c, y, z, rows, n, colors):
    w = (c - a) / n
    for j in range(rows):
        for i in range(n):
            x = a + i * w
            l = z + j * 0.319
            box(
                random.choice(colors),
                x,
                x + w - 0.01,
                y,
                y + 0.35,
                l,
                l + 0.31,
                "Stock",
            )
            box(
                random.choice(["cream", "iron", "red", "blue"]),
                x + 0.08 * w,
                x + 0.79 * w,
                y - 0.009,
                y,
                l + 0.08,
                l + 0.22,
                "Stock",
            )


# Profiles in metres. Fluting is strongest near a free hem.
def turned(k, m, x, y, profile, ratio=1, n=12, pleat=0):
    def p(i, z, r):
        a = i * math.tau / n
        r *= 1 + pleat * math.cos(a * 7)
        return x + r * math.cos(a), y + ratio * r * math.sin(a), z

    for (l, r), (h, t) in zip(profile, profile[1:]):
        for i in range(n):
            P = [p(i, l, r), p(i + 1, l, r), p(i + 1, h, t), p(i, h, t)]
            face(k, m, P if min(r, t) > 0 else (P[1:] if r == 0 else P[:3]))


def frock(x, y, z, h, m, trim, stand=False, flare=0.19):
    def fabric(col, P, scale=0.56):
        turned(
            "Garments", col, x, y, [(z + l * h, r * h) for l, r in P], scale, 18, 0.066
        )

    fabric(
        m,
        [
            (0, flare),
            (0.066, flare * 0.96),
            (0.39, 0.122),
            (0.626, 0.092),
            (0.817, 0.127),
            (0.925, 0.122),
            (0.97, 0.046),
        ],
    )
    fabric(trim, [(0.021, flare * 1.014), (0.046, flare)])
    fabric(trim, [(0.602, 0.098), (0.63, 0.096)])
    fabric(trim, [(0.961, 0.073), (0.979, 0.052)])
    for side in (-1, 1):
        b.tube(
            "Garments",
            m,
            [
                M(x + side * u * h, y + v * h, z + t * h)
                for u, v, t in [
                    (0.086, 0, 0.902),
                    (0.131, 0, 0.861),
                    (0.158, -0.022, 0.73),
                ]
            ],
            0.042 * h,
            8,
        )
        b.tube(
            "Garments",
            trim,
            [M(x + side * 0.158 * h, y - 0.022 * h, z + t * h) for t in (0.722, 0.742)],
            0.043 * h,
            8,
        )
        if stand:
            b.tube(
                "Garments",
                "cream",
                [
                    M(x + side * u * h, y + v * h, z + t * h)
                    for u, v, t in [
                        (0.158, -0.022, 0.725),
                        (0.165, -0.052, 0.648),
                        (0.129, -0.092, 0.536),
                    ]
                ],
                0.023 * h,
                7,
            )
    if stand:
        fabric(
            "cream",
            [(0.97, 0.039), (1.032, 0.039), (1.077, 0.065), (1.169, 0.061), (1.196, 0)],
            0.91,
        )
    for j in range(5):
        t = j * 0.048 + 0.67
        line(
            trim,
            [
                (x - 0.007, y - 0.073 * h, z + t * h),
                (x + 0.007, y - 0.073 * h, z + t * h),
            ],
            0.007,
        )


def dress(x, y, z, m):
    # Five prints on wire hangers. Apply flowers to the folds themselves.
    h = 1.39
    frock(x, y, z, h, m, "steel", flare=0.129)
    line("iron", [(x - 0.15, y, z + 1.29), (x, y, z + 1.414), (x + 0.15, y, z + 1.29)])
    line("iron", [(x, y, z + 1.414), (x, y, 3.121)])
    for row in range(14):
        for i in range(7):
            a = i * math.pi / 7 + math.pi + 0.14
            t = 0.074 + 0.062 * row
            r = h * (
                0.129 - 0.037 * t / 0.626
                if t < 0.626
                else min(0.122, 0.092 + 0.18 * (t - 0.626))
            )
            u = x + r * math.cos(a)
            v = y - 0.009 + r * 0.56 * math.sin(a)
            l = z + t * h
            size = 0.022 if m in ("black", "wood") else 0.009
            face(
                "Detail",
                random.choice(
                    ["cream", "mint", "gold", "pink"]
                    if m != "blue"
                    else ["navy", "steel"]
                ),
                [
                    (u - size, v, l),
                    (u, v, l - size),
                    (u + size, v, l),
                    (u, v, l + size),
                ],
            )


# Paved court, southwest showroom and shop galleries
box("paving", 0, 20, -11.3, 0.6, -0.12, -0.012)
box("wood", 0.45, 18.4, -0.24, 5, 0, 0.165)
box("shadow", 1.35, 18.4, 3.25, 6, 0.16, 3.25)
for x in (4.25, 7.08, 9.92, 12.62, 15.11, 17.56, 18.34):
    box("peach", x, x + 0.147, 0.48, 3.3, 0.16, 3.14)
box("lilac", 0.406, 18.48, 0.14, 6, 3.1, 3.78)
box("peach", 0.406, 18.48, 0.14, 6, 3.78, 4.617)
box("iron", 0.67, 18.48, 0.5, 6, 4.615, 6.31)
for a, c in [
    (0.24, 3.81),
    (4, 6.72),
    (6.93, 9.8),
    (9.976, 12.709),
    (12.91, 15.2),
    (15.4, 18.37),
]:
    window(
        "Gallery" if a == 9.976 else "Sash" if a == 4 else "Bank windows",
        a,
        c,
        0.24,
        4.612,
        6.255,
        4,
        "mirror",
        "wood",
        (5.81,),
    )
    box("peach", c, c + 0.164, 0.14, 0.65, 4.6, 6.26)
    box("shadow", a + 0.47 * (c - a), a + 0.706 * (c - a), 0.225, 0.24, 4.65, 5.79)
    for i in range(6):
        x = a + (0.48 + 0.04 * i) * (c - a)
        line("iron", [(x, 0.21, 4.66), (x, 0.21, 5.78)])
box("mint", 0.12, 18.5, 0.044, 6, 6.25, 6.94)
box("cream", 0.12, 18.5, 1.67, 6, 6.94, 9.66)
for i in range(12):
    a = 0.37 + 1.48 * i
    window("Office", a, a + 0.94, 1.51, 6.95, 8.47, 2, "mirror", "iron", (8.04,))
    if i % 2 == 0:
        box("mint", a, a + 0.15, 0.069, 0.31, 6.9, 7.78)
balustrade(0.17, 18.37, 0.057, 6.91)
box("plaster", 0.11, 18.43, -0.12, 6, 9.21, 9.62)
canopy(0.06, 12.73, 10.34)
canopy(12.74, 18.52, 10.6)
for i in range(120):
    x = random.uniform(0.16, 18.33)
    box(
        "stone",
        x,
        x + random.uniform(0.01, 0.13),
        -0.133,
        -0.12,
        9.54 - random.random() ** 2 * 0.28,
        9.61,
        "Wear",
    )
board("Santhwanam", 7.395, 12.522, 0.059, 7.836, 8.262)
board("General", 4.997, 6.921, 0, 6.255, 6.944)
board("Kamaliya", 0, 4.275, 0, 3.109, 4.019)
board("Pans", 4.275, 4.995, 0, 3.109, 4.019)
board("Gem", 4.995, 9.976, 0, 3.109, 4.019)
board("Bismillah", 9.976, 12.709, 0, 3.109, 4.019)
board("Shoes", 14.322, 16.578, 0, 3.109, 4.019)
box("iron", 1.392, 4.007, 1.088, 1.44, 0.601, 2.895, "Rack")
cartons(1.4, 3.99, 1.06, 0.62, 7, 6, ["cream", "white", "red"])
cartons(4.52, 6.11, 1.7, 0.18, 8, 4, ["red", "cream"])
for i in range(24):
    x = (
        [0.68, 1.10, 1.45, 1.83, 2.18, 2.92, 3.26, 3.63, 4.15, 4.49, 4.99][i]
        if i < 11
        else 0.925 + i * 0.382
    )
    z = (
        [1.72, 1.76, 1.56, 1.65, 1.71, 1.7, 1.84, 1.71, 1.7, 1.74, 1.87][i] + 0.078
        if i < 11
        else random.uniform(1.63, 1.9)
    )
    m = random.choice(["green", "blue", "red", "cream"])
    line(m, [(x, 0.08, 3.09), (x, 0.08, z)], 0.016)
    if i < 14:
        b.prism(
            "Stock",
            m,
            [
                (x - 0.17, z - 0.145),
                (x + 0.17, z - 0.145),
                (x + 0.05, z),
                (x - 0.05, z),
            ],
            0.046,
            0.11,
            True,
        )
        for j in range(8):
            u = x - 0.144 + j * 0.041
            line("black", [(u, 0.046, z - 0.14), (u, 0.046, z - 0.197)], 0.009)
    else:
        box(m, x - 0.084, x + 0.084, 0.02, 0.125, z - 0.51, z, "Stock")
# Nested stools, table frames and pots outside Kamaliya
for i, x in enumerate([1.16, 1.61, 2.13, 2.64, 3.37, 3.96, 4.53, 5.11, 5.77]):
    m = ["blue", "steel", "wood", "indigo", "black", "wood", "black", "red", "red"][i]
    for dx in (-1, 1):
        for dy in (-1, 1):
            line(
                m,
                [
                    (x + dx * 0.205, 0.05 + dy * 0.19, 0.158),
                    (x + dx * 0.133, 0.05 + dy * 0.13, 0.536),
                ],
                0.036,
            )
        line(m, [(x + dx * 0.17, -0.11, 0.34), (x + dx * 0.17, 0.22, 0.34)], 0.018)
    for j in range(1 + i % 4):
        box(
            m,
            x - 0.19,
            x + 0.193,
            -0.149,
            0.257,
            0.491 + j * 0.052,
            0.54 + j * 0.052,
            "Stock",
        )
for i in range(4):
    x = 4.55 + i * 0.46
    turned(
        "Stock",
        "steel" if i % 2 else "red",
        x,
        0.069,
        [
            (0.724, 0.109),
            (0.739, 0.142),
            (0.883, 0.173),
            (0.91, 0.19),
            (0.92, 0.129),
            (0.946, 0),
        ],
    )
    box("iron", x - 0.219, x + 0.219, -0.16, 0.282, 0.663, 0.726, "Stock")
for x in (2.06, 2.404):
    turned(
        "Stock",
        "steel",
        x,
        -0.117,
        [
            (0.711, 0.112),
            (0.801, 0.156),
            (0.984, 0.165),
            (1.005, 0.148),
            (0.995, 0.12),
            (0.83, 0),
        ],
    )

for x in (1.2, 7.45, 8.31, 9.17):
    for j in range(13):
        line("steel", [(x + j * 0.06, -0.22, 0.15), (x + j * 0.06, -0.22, 1.1)], 0.012)
    for j in range(4):
        box(
            "steel",
            x,
            x + 0.76,
            -0.235,
            0.34,
            0.15 + j * 0.31,
            0.18 + j * 0.31,
            "Detail",
        )
window("Door", 10.076, 12.589, 0.479, 0.18, 2.173, 2, "mirror", "blue")
shutter("Dress Roll", 10.07, 12.6, 0.48, 2.18, 3.08, "wood")
box("steel", 11.36, 12.5, 0.397, 0.446, 0.25, 1.02)
for i, m in enumerate(["black", "navy", "wood", "blue", "red"]):
    dress(10.65 + i * 0.442, 0.015, 1.59 + 0.034 * (i % 2), m)
window("Transom", 12.8, 15.105, 0.479, 2.084, 2.708, 3, "pane", "steel")
window("Shoe door", 12.8, 15.105, 0.479, 0.171, 2.084, 3, "pane", "steel")
for a in (12.83, 14.41):
    box("cream", a, a + 0.66, 0.447, 0.49, 0.17, 0.77)
shutter("Shutter", 15.285, 17.552, 0.479, 2.122, 2.955, "navy")
box("white", 17.48, 17.59, 0.58, 3.25, 0.18, 2.12)
for z in (0.2, 1.05):
    box("wood", 15.38, 17.49, 2.03, 3, z, z + 0.047)
    cartons(15.49, 17.46, 2.09, z + 0.05, 1, 5, ["blue", "cream", "red"])
# MG Road. Local horizontal coordinate is minus block depth.
M = lambda x, y, z: (y, -x, z)
box("mint", -5.17, -0.09, 0.28, 1.37, 2.49, 3.7)
board("Bank", -4.861, 1.052, 0.12, 3.691, 4.784)
window("Bank end", -4.87, -0.16, 0.167, 4.8, 6.23, 7, "mirror", "wood")
board("Lottery", -4.861, -2.401, 0, 2.48, 3.31)
board("Malabar", -2.302, -0.186, 0, 2.426, 3.296)
shutter("LeftSlats", -4.321, -2.401, 1.259, 1.775, 2.48, "zinc")
shutter("RightSlats", -2.302, -0.576, 1.259, 1.775, 2.48, "turquoise")
for a in (-4.58, -2.4, -0.57):
    box("mint", a, a + 0.12, 1.16, 1.374, 0, 2.5)
window("Ticket booth", -4.32, -0.58, 1.33, 0, 1.76, 4, "pane", "iron")
box("gold", -4.63, -2.69, -0.24, 0.56, 0, 0.81)
board("Tickets", -4.63, -2.69, -0.25, 0, 0.69)
for i in range(18):
    a = -4.61 + i * 0.105
    face(
        "Stock",
        ["pink", "gold", "white", "blue"][i % 4],
        [
            (a, -0.235, 0.81),
            (a + 0.1, -0.235, 0.81),
            (a + 0.1, 0.54, 1.03),
            (a, 0.54, 1.03),
        ],
    )
for i in range(3):
    box("white", -2.16 + i * 0.39, -1.86 + i * 0.39, 1.19, 1.21, 1.41, 1.69, "Stock")
# Northern arcade. The glass faces the brooms across the court.
M = lambda x, y, z: (18 - x, -11 - y, z)
box("wood", -2.3, 17.05, -0.38, 6, 0, 0.15)
box("shadow", -2.3, 17.05, 3, 6, 0.15, 3.15)
box("stone", -2.3, 17.05, 0.14, 6, 2.85, 3.76)
box("mint", -2.3, 17.05, 0.14, 6, 6.12, 6.78)
box("stone", -2.3, 17.05, 2, 6, 3.76, 9.45)
for a in (-2.3, 0.17, 3.19, 6.52, 9.78, 12.38, 15.36, 16.91):
    box("plaster", a, a + 0.15, 0.58, 3, 0.15, 9.32)
    for z in (3.65, 6.7):
        box("mint", a, a + 0.166, 0, 0.22, z, z + 1.05)
for a, c in [(-2.13, 0.16), (0.32, 3.17), (3.37, 6.5), (6.69, 9.76), (15.56, 16.86)]:
    window("Offices", a, c, 1.25, 3.77, 5.87, 3, "mirror", "iron", (5.45,))
    box("teal" if a > 3 else "wood", a, c, 1, 1.4, 5.87, 6.14)
shutter("Sage", 9.912, 12.353, 0.75, 3.884, 6.08, "reed")
shutter("Aqua", 12.613, 15.316, 0.75, 3.884, 6.08, "turquoise")
for z in (3.75, 6.71):
    balustrade(-2.21, 16.98, 0.014, z)
box("weather", -2.3, 17.05, -0.23, 6.05, 9.27, 9.85)
canopy(-2.4, 17.21, 10.31)
for i in range(36):
    x = random.uniform(-2, 16.7)
    for j in range(10):
        a = x + random.uniform(-0.14, 0.14)
        box(
            random.choice(["iron", "stone", "sage"]),
            a,
            a + 0.047,
            -0.249,
            -0.224,
            9.8 - random.random() ** 1.5 * 0.5,
            9.805,
            "Wear",
        )
board("Design", 3.506, 6.597, 0, 6.015, 6.869)
box("white", 6.61, 9.9, -0.066, 1.3, 5.97, 6.8)
board("Cards", 6.597, 9.91, -0.074, 6.015, 6.869)
board("YouMe", 9.91, 13.267, 0, 5.486, 6.82)
board("Banner", 2.52, 6.54, -0.017, 3.8, 4.5)
b.mat("ocean", 0x009BD8, emit=0.29)
box("ocean", 0, 3.376, 0, 0.87, 2.802, 3.648, "Total")
for x in (1.06, 2.29):
    box("navy", x, x + 0.012, -0.014, 0, 2.81, 3.64)
b.text(
    "Letters",
    "opal",
    "TOTAL",
    1.014,
    2.612,
    3.183,
    3.529,
    -0.02,
    0.05,
    "Helvetica",
    M=lambda x, y, z: M(x + 0.264 * (z - 3.3), y, z),
    bold=0.018,
)
lettering("One-Stop Tools Station", 1.314, 2.61, -0.012, 3.056, 3.151, "opal")
lettering("MALABAR INFO-COM", 1.518, 2.61, -0.012, 2.948, 3.015, "opal")
board("Mr", -0.02, 0.78, -0.064, 3.14, 3.47)
window("Tools", 0.524, 3.063, 0.533, 0.15, 2.675, 2, "pane", "steel")
window("Interior", 0.37, 3.18, 1.22, 0.15, 2.77, 3, "mirror", "black")
for i in range(7):
    x = 0.57 + i * 0.347
    box("light", x, x + 0.105, 0.76, 0.84, 2.57, 2.59, "Detail")
board("ToolsList", 0.21, 0.461, 0.403, 0.162, 2.667)
# second tool strip uses the same artwork
face(
    "Tools right",
    "ToolsList",
    [
        (3.057, 0.39, 0.16),
        (3.29, 0.39, 0.16),
        (3.29, 0.39, 2.666),
        (3.057, 0.39, 2.666),
    ],
    [(0, 0), (1, 0), (1, 1), (0, 1)],
)
box("blue", 0.1, 0.957, -0.14, 0.42, 0, 0.47, "Stand")
box("blue", 0.1, 0.65, -0.14, 0.42, 0.47, 0.9, "Stand")
box("blue", 0.1, 0.21, -0.14, 0.42, 0.9, 1.153, "Stand")
for i in range(4):
    x = 2.22 + i * 0.19
    box("blue", x, x + 0.16, 0.18, 0.44, 0.15, 0.36, "Stock")
    line("teal", [(x + 0.08, 0.27, 0.36), (x + 0.08, 0.26, 1.1)], 0.019)
box("iron", -2.3, 0.09, 0.72, 3, 0.18, 2.83)
for j in range(4):
    box("black", -2.27, 0.12, 0.512, 1, 0.16 + j * 0.584, 0.206 + j * 0.584)
    for i in range(10):
        x = -2.09 + i * 0.212
        for k in range(2):
            z = 0.32 + j * 0.584 + k * 0.186
            for t in range(9):
                a = t * math.tau / 9
                u = (t + 1) * math.tau / 9
                line(
                    "steel",
                    [
                        (x + 0.092 * math.cos(a), 0.51, z + 0.092 * math.sin(a)),
                        (x + 0.092 * math.cos(u), 0.51, z + 0.092 * math.sin(u)),
                    ],
                    0.009,
                )
box("graphite", 3.681, 5.023, 0, 0.15, 2.9, 3.881, "Ideas")
for i, t in enumerate(["IDEAS", "FOR", "INSPIRED", "LIVING"]):
    z = 3.609 - i * 0.176
    lettering(
        t,
        4.165,
        4.17 + 0.104 * len(t),
        -0.025,
        z,
        z + 0.135,
        "red" if not i else "white",
    )
box("stone", 5.02, 17.02, 0.011, 0.23, 2.91, 3.744)
board("Goldmedal", 5.737, 8.32, 0, 2.909, 3.742)
box("graphite", 8.32, 16.808, 0, 0.108, 2.909, 3.742, "Associates")
lettering("Malabar Associates", 9.73, 13.13, -0.018, 3.127, 3.535, "opal")
lettering("ELECTRICAL  &  PLUMBING", 13.42, 16.38, -0.018, 3.11, 3.36, "opal")
box("red", 16.815, 17.11, 0, 0.11, 2.911, 3.733)
for a, c in [(3.41, 6.4), (6.74, 9.76), (9.912, 12.443)]:
    window(
        "ShopGlass" if a > 9 else "Switches",
        a,
        c,
        0.75,
        0.17,
        2.78,
        2,
        "mirror",
        "iron",
        (2.19,),
    )
for x in (6.48, 9.77, 12.399):
    for i in range(6):
        box(
            ["rust", "steel"][i % 2],
            x,
            x + 0.22,
            0.52,
            0.66,
            0.16 + i * 0.44,
            0.594 + i * 0.44,
        )
for j in range(6):
    for i in range(8):
        x = 3.46 + i * 0.24
        z = 0.25 + j * 0.195
        box("white", x, x + 0.215, 0.642, 0.72, z, z + 0.173, "Stock")
        box("iron", x + 0.04, x + 0.16, 0.634, 0.65, z + 0.05, z + 0.12, "Stock")
cartons(12.62, 16.8, 2.15, 0.15, 8, 11, ["white", "iron", "wood"])
cartons(12.91, 16.84, 0.28, 0.15, 3, 9, ["white", "white", "blue"])
# Retractable striped fabric, tied higher at the outer left corner
for i in range(36):
    t = i / 36
    v = t + 1 / 36

    def hem(u, x):
        return (
            x,
            -0.11 - 1.12 * u,
            2.866 + 0.69 * u * u * max(0, (6.5 - x) / 1.5) - 0.265 * u,
        )

    p = [hem(t, 5.06), hem(t, 16.97), hem(v, 16.97), hem(v, 5.06)]
    face("Awning", ["navy", "zinc"][i % 2], p)
    face("Awning", ["navy", "zinc"][i % 2], p[::-1])
line("iron", [hem(0, 5.05), hem(1, 5.05)], 0.028)


# Power tools behind the glazed doors, repeated labels on the appliance shelves.
# Display tools on the stepped plinth and behind the paired doors
def drill(x, y, z):
    box("teal", x - 0.116, x + 0.105, y, y + 0.115, z + 0.125, z + 0.214, "Stock")
    line(
        "navy",
        [(x - 0.054, y + 0.046, z + 0.174), (x - 0.098, y + 0.041, z + 0.039)],
        0.032,
    )
    box("iron", x - 0.151, x - 0.047, y, y + 0.111, z, z + 0.055, "Stock")
    line(
        "steel",
        [(x + 0.095, y + 0.055, z + 0.17), (x + 0.194, y + 0.055, z + 0.17)],
        0.021,
    )
    box("white", x - 0.085, x - 0.015, y - 0.007, y, z + 0.148, z + 0.174, "Stock")


drill(0.389, -0.049, 0.9)
drill(0.78, -0.055, 0.47)
for j in range(3):
    z = 0.207 + j * 0.428
    box("iron", 0.62, 2.97, 0.777, 1.08, z, z + 0.025)
    for i in range(4):
        drill(0.859 + i * 0.517, 0.815, z + 0.025)
for x in (0.836, 2.65):
    b.ring("Transfers", "navy", 18 - x, 1.85, 0, 0.111, -11.496, -11.45, 18)
    b.ring("Transfers", "white", 18 - x, 1.85, 0.103, 0.008, -11.445, -11.422, 18)
for x in (1.78, 1.88):
    line(
        "steel",
        [(x, 0.556, 0.83), (x, 0.45, 0.85), (x, 0.45, 1.396), (x, 0.556, 1.412)],
        0.014,
    )
box("steel", 0.512, 3.061, 0.577, 0.766, 0.18, 0.21)

box("white", -0.03, 3.38, -0.46, 0.58, 0.145, 0.166)
for x in (2.9, 3.1, 3.31):
    line("navy", [(x, 0.12, 0.21), (x, 0.12, 1.37), (x + 0.08, 0.12, 1.37)], 0.02)
for j in range(7):
    x = 12.88 + 0.492 * j
    box("white", x, x + 0.339, 0.128, 0.295, 0.15, 0.979, "Stock")
    for z in (0.23, 0.5, 0.79):
        box("navy", x + 0.078, x + 0.191, 0.123, 0.128, z, z + 0.12, "Stock")
for i in range(9):
    box("white", 10.12 + 0.23 * i, 10.27 + 0.23 * i, 0.679, 0.78, 0.22, 0.49, "Stock")
M = lambda x, y, z: (x, y, z)
# Recessed shelf and crooked stacks in the open half of Global Shoes
for i in range(4):
    box(
        "white",
        16.01 + i * 0.345,
        16.33 + i * 0.345,
        0.87,
        1.54,
        0.18,
        0.55 + 0.088 * i,
        "Stock",
    )
    for j in range(3):
        z = 0.167 + 0.095 * j
        box(
            "cream",
            15.43 + i * 0.147,
            15.56 + i * 0.147,
            0.83,
            1.09,
            z,
            z + 0.093,
            "Stock",
        )
box("white", 13.86, 14.24, 0.453, 0.47, 1.39, 1.58, "Sticker")
lettering("Wholesale", 13.88, 14.225, 0.449, 1.49, 1.558, "black")
lettering("Only", 13.98, 14.121, 0.449, 1.409, 1.473, "black")
lettering("GLOBAL SHOES", 14.51, 14.97, 0.43, 0.876, 0.933, "red")
box("iron", 13.01, 14.98, 1.44, 1.79, 2.08, 2.75)
cartons(13.07, 14.91, 1.39, 2.13, 1, 5, ["cream", "blue", "wood"])
# Wrapped merchandise and cardboard boxes under the brooms
box("wood", 2.56, 4.16, -0.24, 0.25, 0.696, 0.761)
for x, h in [(2.64, 0.69), (3.37, 0.54), (3.96, 0.592)]:
    box("indigo", x - 0.18, x + 0.18, -0.17, 0.241, h, 0.698, "Stock")
for i in range(6):
    x = 2.58 + i * 0.253
    for j in range(6):
        z = 0.76 + 0.034 * j
        box(
            random.choice(["blue", "navy", "steel"]),
            x,
            x + 0.271,
            -0.235,
            0.14,
            z,
            z + 0.032,
            "Stock",
        )
cartons(6.21, 6.49, -0.14, 0.166, 3, 1, ["cream"])
for i in range(4):
    x = 6.69 + i * 0.36
    for j in range(6):
        z = 0.167 + j * 0.127
        turned(
            "Stock",
            ["green", "pink", "blue", "iron"][i],
            x,
            0.16,
            [
                (z, 0.11),
                (z + 0.16, 0.16),
                (z + 0.174, 0.17),
                (z + 0.18, 0.14),
                (z + 0.05, 0),
            ],
            n=9,
        )
# Skim coat and glazing between the shutters on the road elevation
M = lambda x, y, z: (y, -x, z)
box("stone", -4.97, -4.54, 0.87, 3.31, 0, 2.52)
box("mint", -4.55, -0.12, 1.24, 1.38, 2.46, 2.55)
box("mint", -2.45, -2.35, 1.13, 1.34, 0.12, 2.49)
box("white", -2.13, -0.83, 2.13, 2.45, 0.21, 0.89)
box("green", -4.54, -1.07, 2.85, 3.08, 0.46, 1.21)
for i in range(10):
    a = -4.19 + 0.151 * i
    box("pink" if i % 3 else "white", a, a + 0.139, 1.25, 1.28, 1.34, 1.5, "Stock")
for key in (
    "Lottery",
    "Malabar",
    "Bank",
    "Cards",
    "Design",
    "YouMe",
    "Goldmedal",
    "General",
):
    mat = b.mats[key]
    shader = mat.node_tree.nodes["Principled BSDF"]
    mat.node_tree.links.new(
        shader.inputs["Base Color"].links[0].from_socket,
        shader.inputs["Emission Color"],
    )
    shader.inputs["Emission Strength"].default_value = (
        0.61 if key in ("Cards", "Design", "YouMe", "Goldmedal") else 0.126
    )

# Bank end: metered pier, light shelf, pinned ticket runs and the stack of laundry tubs
box("mint", -4.47, -4.306, 0.92, 1.26, 0, 2.52)
line("iron", [(-4.403, 0.862, 0.08), (-4.403, 0.87, 2.31), (-4.49, 0.89, 2.434)])
for z in (1.29, 1.56):
    box("steel", -4.488, -4.321, 0.818, 0.97, z, z + 0.178, "Detail")
    box("iron", -4.45, -4.355, 0.811, 0.818, z + 0.058, z + 0.128, "Detail")
for x in (-4.282, -2.587, -0.656):
    line("white", [(x, 0.184, 3.646), (x, -0.058, 3.338)], 0.019)
box("light", -2.202, -0.95, 1.55, 1.634, 1.614, 1.648, "Detail")
for x in (-3.897, -3.27, -2.603, -1.486):
    line("steel", [(x, 1.45, 0.18), (x, 1.46, 1.746)])
for i in range(3):
    x = 0.053 + i * 0.407
    for j in range(3):
        z = 0.177 + 0.369 * j
        turned(
            "Stock",
            ["blue", "iron", "pink", "gold"][(j + i % 2) % 4],
            x,
            0.448,
            [
                (z, 0.147),
                (z + 0.331, 0.185),
                (z + 0.358, 0.191),
                (z + 0.37, 0.16),
                (z + 0.056, 0),
            ],
        )
for i in range(13):
    x = -4.57 + i * 0.139
    for j in range(7):
        y = -0.235 + j * 0.103
        z = 0.82 + j * 0.029
        face(
            "Detail",
            ["cream", "pink", "blue", "white", "gold"][i % 5],
            [
                (x, y, z),
                (x + 0.129, y, z),
                (x + 0.129, y + 0.096, z + 0.027),
                (x, y + 0.096, z + 0.027),
            ],
        )
M = lambda x, y, z: (18 - x, -11 - y, z)
# Upper office door vinyl, eave drains and flaked render
for x in (3.582, 5.45, 6.928, 11.295):
    box("white", x, x + 0.556, 1.19, 1.232, 4.68, 5.039, "Detail")
    for i in range(3):
        box(
            "rust",
            x + 0.08,
            x + 0.489,
            1.17,
            1.195,
            4.759 + i * 0.086,
            4.785 + i * 0.086,
            "Detail",
        )
for x in (3.132, 9.63, 15.414):
    line(
        "steel",
        [
            (x, 0.43, 3.745),
            (x, 0.453, 5.69),
            (x, 0.29, 5.983),
            (x, 0.29, 8.983),
            (x, -0.125, 9.284),
        ],
        0.032,
    )
    for z in (4.671, 5.865, 7.652):
        box("iron", x - 0.068, x + 0.061, 0.25, 0.634, z, z + 0.048, "Detail")
for i in range(68):
    x = random.uniform(0.13, 16.41)
    r = random.uniform(0.026, 0.21)
    z = random.uniform(9.39, 9.795)
    face(
        "Wear",
        "weather",
        [
            (
                x + r * math.cos(j * 0.628),
                -0.253,
                z + r * random.uniform(0.23, 0.83) * math.sin(j * 0.628),
            )
            for j in range(10)
        ],
    )
for i in range(10):
    x = 9.952 + i * 0.673
    box("light", x, x + 0.087, 0.433, 0.533, 2.776, 2.827, "Detail")
for j in range(3):
    z = 0.15 + j * 0.31
    box("white", 13.47, 13.939, 0.093, 0.55, z, z + 0.289, "Stock")
    box("rust", 13.508, 13.908, 0.082, 0.095, z + 0.047, z + 0.25, "Stock")
for i in range(7):
    x = 15.081 + i * 0.222
    box("white", x, x + 0.207, 0.086, 0.41, 0.172, 0.927, "Stock")
    box("blue", x, x + 0.205, 0.076, 0.093, 0.186, 0.582, "Stock")
box("iron", 10.37, 12.44, 0.677, 0.757, 0.176, 0.222)
# Shelf brackets and product stands
box("iron", 10, 12.38, 0.6, 0.807, 0.153, 0.22)
for x in (12.07, 12.332):
    box("blue", x, x + 0.218, 0.301, 0.621, 0.16, 0.904, "Stock")
    box("white", x, x + 0.208, 0.292, 0.312, 0.646, 0.896, "Stock")
for x in (0.625, 2.857):
    box("black", x, x + 0.04, 0.834, 1.04, 0.15, 1.1)
for x in (0.836, 2.65):
    lettering("TOTAL", x - 0.076, x + 0.076, 0.42, 1.819, 1.875, "white")
for i in range(5):
    x = 0.702 + i * 0.426
    box("teal", x, x + 0.33, 0.924, 1.216, 1.16, 1.44, "Stock")
    box("white", x, x + 0.33, 0.918, 0.929, 1.35, 1.43, "Stock")
box("zinc", 0.59, 2.97, 0.832, 1.214, 1.122, 1.164)
box("steel", 0.43, 3.29, 0.36, 1.57, 2.677, 2.872)
for x in (2.9, 3.1, 3.31):
    box("iron", x - 0.059, x + 0.06, 0.068, 0.21, 0.15, 0.217)
for x in (13.39, 14.32, 16.29):
    box("iron", x, x + 0.036, 0.047, 0.527, 0.151, 2.778)
for x in (3.575, 5.79):
    box("white", x, x + 0.422, 1.149, 1.226, 5.19, 5.39, "Detail")
    for j in range(3):
        box(
            "teal",
            x + 0.055,
            x + 0.348,
            1.142,
            1.15,
            5.22 + j * 0.046,
            5.246 + j * 0.046,
            "Detail",
        )
# The concrete soffit has a much lighter washed underside than the fascia.
box("plaster", -2.28, 17.03, -0.22, 1.99, 9.232, 9.27)
for i in range(12):
    x = -1.92 + 1.61 * i
    line("iron", [(x, -1.08, 10.21), (x, -0.16, 9.84), (x, 1.47, 9.82)], 0.026)
for x in (6.73, 8.92):
    line("steel", [(x, 0.01, 6.199), (x, -0.12, 5.194), (x, 0.02, 4.12)], 0.008)
M = lambda x, y, z: (x, y, z)
# Glazed corner return, panel backing and lottery labels
box("mint", 0.12, 0.48, -0.06, 1.4, 3.51, 4.63)
box("cream", 1.21, 1.41, 0.39, 0.47, 0.15, 2.58)
box("wood", 0.1, 1.41, -1.108, 0.09, 0.002, 0.177)
box("shadow", 1.4, 4.21, 1.02, 1.53, 0.159, 0.626)
box("wood", 1.93, 2.572, -0.24, 0.26, 0.65, 0.711)
box("iron", 4.31, 6.19, -0.16, 0.258, 0.642, 0.667)
for x, h in ((2.13, 0.644), (4.53, 0.644), (5.11, 0.642), (5.77, 0.54)):
    box("wood", x - 0.158, x + 0.158, -0.126, 0.247, h, 0.663)
for x in (1.16, 1.43, 1.7, 1.97):
    line(
        "steel",
        [(x, -0.21, 0.17), (x, -0.21, 1.429), (x, 0.41, 1.43), (x, 0.41, 0.19)],
        0.012,
    )
for x in (15.78, 16.576, 17.33):
    line("iron", [(x, 2.59, 0.72), (x, 2.041, 1.041), (x, 2.69, 1.041)], 0.015)
box("white", 15.4, 17.489, 2.36, 2.49, 0.63, 2.133)
for i in range(4):
    x = 16.01 + 0.345 * i
    for j in range(3):
        z = 0.25 + 0.096 * j
        box("stone", x, x + 0.306, 0.864, 0.871, z, z + 0.009, "Stock")
        box("rust", x + 0.02, x + 0.095, 0.859, 0.87, z + 0.026, z + 0.06, "Stock")
for i in range(9):
    x = 6.36 + 0.341 * i
    for j in range(5):
        z = 1.37 + 0.272 * j
        box("cream", x, x + 0.327, 2, 2.39, z, z + 0.27, "Stock")
        box("red", x + 0.06, x + 0.27, 1.981, 2, z + 0.07, z + 0.158, "Stock")
box("wood", 6.35, 9.578, 1.993, 2.422, 1.32, 1.37)
for x in (6.35, 9.49):
    box("wood", x, x + 0.08, 2, 2.38, 0.16, 1.33)
M = lambda x, y, z: (y, -x, z)
box("stone", -4.4, -0.546, 3.1, 3.34, 0.11, 2.53)
box("mint", -0.68, -0.47, 1.4, 1.51, 0.163, 2.479)
box("white", -2.187, -0.82, 1.9, 2.5, 0.16, 0.89)
box("green", -4.32, -2.41, 2.55, 2.65, 0.18, 1.489)
line("iron", [(-4.31, 1.245, 1.55), (-2.43, 1.245, 1.55)], 0.011)
for i in range(10):
    x = -4.156 + i * 0.151
    box("white", x, x + 0.071, 1.239, 1.256, 1.361, 1.419, "Detail")
    line("iron", [(x, 1.249, 1.48), (x, 1.249, 1.55)], 0.008)
for x in (-2.03, -1.654, -1.237):
    line("steel", [(x, 1.2, 1.65), (x, 1.21, 1.82)], 0.008)
for key, amount in [
    ("plaster", 0.24),
    ("mint", 0.11),
    ("steel", 0.095),
    ("paving", 0.17),
]:
    shader = b.mats[key].node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = shader.inputs[
        "Base Color"
    ].default_value
    shader.inputs["Emission Strength"].default_value = amount
# A row of six cookware packages printed with kettles, pots and stock numbers.
M = lambda x, y, z: (x, y, z)
b.sign("Cookware", "sign_silver-arcade_Cookware.png")
for i in range(7):
    z = 0.62 + i * 0.319
    face(
        "Stock",
        "Cookware",
        [
            (1.404, 1.048, z),
            (3.989, 1.048, z),
            (3.989, 1.048, z + 0.309),
            (1.404, 1.048, z + 0.309),
        ],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
box("iron", 0.31, 9.93, 0.029, 0.137, 3.05, 3.114)
box("steel", 1.27, 4.27, 0.53, 0.574, 2.604, 2.644)
for x in (1.27, 4.27):
    box("steel", x, x + 0.038, 0.53, 0.61, 0.165, 3.135)
box("light", 1.94, 2.94, 0.399, 0.466, 3.021, 3.104)
for x in (6.18, 7.78, 9.11):
    line("steel", [(x, 0.13, 3.06), (x, 0.36, 2.65), (x, 0.58, 3.11)])
M = lambda x, y, z: (18 - x, -11 - y, z)
for j in range(4):
    for i in range(10):
        x = -2.09 + i * 0.212
        for k in range(2):
            z = 0.32 + j * 0.584 + k * 0.186
            turned_pts = [
                (
                    x + 0.088 * math.cos(t * math.tau / 9),
                    0.534,
                    z + 0.088 * math.sin(t * math.tau / 9),
                )
                for t in range(9)
            ]
            face("Stock", "black", turned_pts)
for x in (0.836, 2.65):
    line("steel", [(x, 0.463, 1.85), (x, 0.6, 1.85)], 0.018)
for x in (2.5, 2.73, 2.96):
    box("blue", x - 0.078, x + 0.079, 0.144, 0.37, 0.15, 0.47, "Stock")
    line(
        "steel",
        [
            (x - 0.049, 0.244, 0.463),
            (x - 0.049, 0.244, 0.73),
            (x + 0.053, 0.244, 0.73),
            (x + 0.053, 0.244, 0.463),
        ],
    )
finish()
