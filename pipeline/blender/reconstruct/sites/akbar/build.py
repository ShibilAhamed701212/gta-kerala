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
b.mat("pane", 0x9EAFB4, 0.14, alpha=0.32)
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


b.mat("chalk", 0xE5EBDF, scan="white_plaster", uv=5)
b.mat("moss", 0x49685A, scan="monsoon_concrete", uv=3, tint=0x839C80)
b.mat("lime", 0x9AA989, scan="cream_weathered", uv=4, tint=0x9AA789)
b.mat("facade", 0xD54846)
b.mat("stripped", 0x9A2922)
b.mat("signblue", 0x123B98)
b.mat("ochre", 0xC19F60)
b.mat("entrance", 0x2F3538, 0.16, 0.13)
b.mat("trim", 0xC6C4B3)
b.mat("walk", 0xB37264, scan="forecourt", uv=2, tint=0xCF7E6A)
# Lane and overhanging upper storeys
box("stone", -4.4, 0.47, -1.12, 16, -0.15, 0)
box("walk", 0.39, 11.7, -1.14, 0.22, -0.15, 0.06)
box("cream", 0.46, 11.72, 0.123, 5, 0, 0.16)
for i in range(34):
    x = 0.38 + i * 0.33
    box(
        "iron" if i % 2 else "cream", x, x + 0.328, -1.31, -1.14, -0.15, 0.064, "Detail"
    )
for i in range(3):
    box(
        "cream", 2, 3.36, 0.015 + i * 0.113, 0.134 + i * 0.113, 0.052, 0.086 + i * 0.036
    )
box("shadow", 0.37, 11.69, 4.35, 16, 0.02, 3.78)
box("chalk", -1.11, 11.68, 2.31, 16, 3.8, 9.76)
box("chalk", 0.9, 11.68, 2.05, 2.32, 3.99, 9.77)
box("lime", -1.12, 0.92, 2.019, 2.36, 3.79, 9.74, "Green")
box("lime", -1.12, -1.04, 2.31, 16, 3.79, 9.75)
box("chalk", -1.69, 11.68, 1.98, 16, 3.71, 3.87)
box("chalk", -1.64, 11.68, 1.87, 16, 9.72, 9.92)


# Irregular paint islands, fine trails of rainwater, exposed primer
def weather(a, c, y, l, h, n):
    for i in range(n):
        x = random.uniform(a + 0.14, c - 0.14)
        z = random.uniform(l + 0.15, h - 0.19)
        r = min(random.uniform(0.022, 0.29), x - a, c - x)
        pts = []
        for j in range(19):
            t = math.tau * j / 19
            pts.append(
                (
                    x + r * math.cos(t) * random.uniform(0.41, 1),
                    y - i * 0.00016,
                    z + r * math.sin(t) * random.uniform(0.41, 1.11),
                )
            )
        face("Wear", random.choice(["moss", "moss", "plaster", "stone", "trim"]), pts)
        if i % 3 == 0:
            box(
                "moss",
                x,
                x + 0.017,
                y - 0.022,
                y - 0.018,
                max(l, z - r - 0.244),
                z,
                "Wear",
            )


weather(-1.1, 0.913, 2.016, 4.44, 6.31, 96)
weather(-1.1, 0.915, 2.016, 6.91, 8.08, 62)
weather(1.15, 3.96, 2.029, 6.27, 6.54, 28)
M = lambda x, y, z: (y, -x, z)
weather(-7, -2.42, -1.128, 4.11, 7.89, 72)
M = lambda x, y, z: (x, y, z)
for row in range(2):
    off = row * 2.83
    for i in range(3):
        a = 1.27 + 3.207 * i
        c = a + 2.776
        box("entrance", a - 0.06, c + 0.06, 2.026, 2.061, 5.16 + off, 6.365 + off)
        window(
            ["Windows", "Second", "Third"][i] if not row else "High",
            a,
            c,
            1.954,
            5.223 + off,
            6.313 + off,
            6,
            "entrance",
            "trim",
        )
        for j in range(6):
            x = a + j * 0.4627
            if (j == 0 and i == 0) or (row and j == 2):
                M = lambda u, v, w: (
                    x + 0.59 * u - 0.81 * v,
                    1.9 + 0.81 * u + 0.59 * v,
                    w,
                )
                window(
                    "Casement",
                    -0.413,
                    0,
                    0,
                    5.24 + off,
                    6.309 + off,
                    1,
                    "glass",
                    "trim",
                )
                M = lambda x, y, z: (x, y, z)
            else:
                box(
                    "trim",
                    x + 0.058,
                    x + 0.077,
                    1.888,
                    1.925,
                    5.23 + off,
                    6.31 + off,
                    "Detail",
                )
        box("chalk", a - 0.14, c + 0.14, 1.798, 2.31, 5.096 + off, 5.214 + off)
    box("chalk", 1.0, 10.96, 1.338, 2.32, 6.35 + off, 6.45 + off)
    box(
        "chalk",
        1.0,
        10.96,
        1.269,
        1.345,
        6.35 + off,
        6.475 + off,
        "Shade" if not row else "Coping",
    )
    for x in (1.04, 4.19, 7.41, 10.85):
        points = [(x, 1.27, 6.45 + off)]
        for j in range(13):
            t = j * math.pi / 24
            points.append(
                (x, 1.27 + 0.79 * math.sin(t), off + 6.47 + 0.462 * (1 - math.cos(t)))
            )
        for (a, u, z), (_, v, h) in zip(points, points[1:]):
            face(
                "Detail",
                "chalk",
                [(x, u, z), (x + 0.126, u, z), (x + 0.126, v, h), (x, v, h)],
            )
            for dx in (0, 0.126):
                face(
                    "Detail",
                    "chalk",
                    [
                        (x + dx, u, 6.445 + off),
                        (x + dx, v, 6.445 + off),
                        (x + dx, v, h),
                        (x + dx, u, z),
                    ],
                )
box("chalk", -1.67, -1.08, 2, 16, 6.46, 6.58)
for x in (1.04, 4.08, 5.39):
    box("steel", x - 0.02, x + 0.02, 1.81, 1.93, 4, 5.27, "Detail")
box("glass", 0.98, 5.39, 1.88, 2.05, 4.476, 5.237, "Banner")
board("BannerPrint", 1.016, 4.065, 1.86, 4.478, 5.224)
line("iron", [(4.03, 1.836, 5.19), (4.48, 1.832, 4.49), (5.34, 1.836, 4.04)])
# Paneled valance and its return along the passage
box("stripped", 0, 7.229, 0.035, 2.24, 2.84, 3.962)
box("cream", 0, 7.229, 0.16, 2.42, 2.837, 2.87)


def panels(key, marks):
    for a, c in zip(marks, marks[1:]):
        box("facade", a + 0.004, c - 0.004, 0, 0.079, 2.84, 3.962, key)


panels("Fascia", [0, 0.474, 1.67, 2.84, 3.92, 5.06, 6.19, 7.229])
for x in (1.017, 4.155, 7.075):
    box("facade", x - 0.111, x + 0.11, 0.132, 0.419, 0.16, 2.845)
    for z in (0.61, 1.81):
        box("stripped", x - 0.115, x + 0.114, 0.131, 0.421, z, z + 0.011, "Detail")
# The missing letter faces reveal their red backing.
for s, a, c, m in [
    ("Akba", 0.57, 1.633, "white"),
    ("r", 1.653, 1.806, "stripped"),
    ("Tr", 1.91, 2.31, "stripped"),
    ("a", 2.33, 2.56, "white"),
    ("v", 2.56, 2.776, "stripped"),
    ("e", 2.786, 3.006, "white"),
    ("ls", 3.019, 3.265, "stripped"),
    ("of", 3.33, 3.678, "white"),
    ("India", 3.756, 4.775, "white"),
    ("Pvt. Ltd.", 4.86, 6.49, "white"),
]:
    lettering(
        s,
        a,
        c,
        -0.035,
        3.22,
        3.22 + (0.323 if s[0].isupper() or s in ("ls", "of") else 0.247),
        m,
        "Helvetica",
    )
board("Money", 2.365, 3.71, -0.019, 2.877, 3.129)
board("Iata", 6.57, 7.04, -0.019, 3.1, 3.56)
lettering("M.G. ROAD KASARAGOD", 6.51, 7.028, -0.006, 2.942, 2.98)
M = lambda x, y, z: (y, -x, z)
box("stripped", -14.14, 0, 0.019, 0.35, 2.84, 3.96)
panels("Corner", [-14.14 + i * 1.414 for i in range(11)])
lettering("Akbar Travels of India Pvt. Ltd.", -7.45, -0.438, -0.04, 3.237, 3.558)
window("Lane windows", -7.6, -2.56, 0.4, 0.16, 2.38, 7, "entrance", "wood")
for x in (-13, -10, -8.1, -6.18, -4.47, -2.6):
    box("wood", x, x + 0.28, 0.27, 0.67, 0.14, 2.86)
M = lambda x, y, z: (x, y, z)
box("wood", 0.457, 7.395, 2.38, 3.1, 2.216, 2.91)
box("ochre", 0.513, 7.36, 2.364, 2.38, 2.275, 2.846, "Yellow")
for x in (0.924, 4.04, 7.09):
    box("wood", x, x + 0.306, 2.48, 2.91, 0.16, 2.29)
window("Display", 1.307, 7.106, 2.559, 0.16, 2.226, 4, "entrance", "wood", (1.207,))
board("Fares", 1.346, 2.404, 2.46, 0.27, 1.171)
board("Carriers", 2.43, 3.99, 2.46, 0.27, 1.171)
board("Flight", 4.389, 7.01, 2.46, 0.27, 1.171)
for x in (1.513, 5.86):
    board("Notice", x, x + 0.761, 2.447, 1.745, 2.012)
for x in (2.59, 2.75):
    line(
        "steel",
        [(x, 2.522, 0.944), (x, 2.39, 0.944), (x, 2.39, 1.445), (x, 2.522, 1.445)],
    )
for i in range(12):
    x = 5.817 + 0.097 * i
    box("stone", x, x + 0.018, 2.492, 2.503, 1.232, 2.18, "Detail")
box("red", 7.182, 7.28, 0.57, 2.59, 0.16, 1.18)
box("cream", 7.174, 7.29, 0.57, 2.59, 2.218, 2.85)
# Jet
box("white", 7.699, 11.64, 0.57, 2.58, 2.845, 3.94)
for i in range(4):
    x = 7.708 + i * 0.98
    box("chalk", x, x + 0.977, 0.47, 0.579, 2.87, 4.115, "Jet")
b.text(
    "Letters",
    "signblue",
    "jet",
    9.16,
    10.257,
    3.181,
    3.793,
    0.41,
    0.07,
    "Helvetica",
    M=lambda x, y, z: (x + 0.3 * (z - 3.2), y, z),
)
b.ring("Letters", "red", 9.483, 3.867, 0, 0.113, 0.34, 0.452)
b.prism(
    "Letters",
    "red",
    [(10.35, 3.312), (10.85, 3.716), (10.716, 3.32)],
    0.356,
    0.461,
    True,
)
board("JetTag", 9.62, 10.94, 0.322, 3.133, 3.324)
lettering("TOURS & TRAVELS", 9.648, 10.819, 0.436, 2.963, 3.052, "iron")
window("Jet shop", 7.42, 11.626, 2.492, 0.16, 2.82, 4, "black", "iron", (2.21,))
board("Tours", 7.54, 9.416, 2.396, 0.189, 1.18)
box("signblue", 9.808, 10.033, 2.29, 2.881, 0.16, 2.87)
for z in [6.86, 7.16, 7.29, 7.63]:
    line(
        "iron",
        [
            (-1.04, 1.93, z),
            (0.94, 1.61, z - 0.086),
            (5.42, 1.57, z - 0.29),
            (11.61, 1.551, z - 0.13),
        ],
        0.012,
    )
for x in (0.94, 5.42, 11.61):
    line(
        "iron",
        [(x, 2.18, 6.39), (x, 1.551, 6.39), (x, 1.551, 7.71), (x, 2.18, 7.71)],
        0.019,
    )
# Curved termination of the lane-side eave and the cable clips beneath
for j in range(16):
    t = j * math.pi / 32
    u = t + math.pi / 32
    a, z = -1.67 + 0.48 * math.sin(t), 6.58 + 0.33 * (1 - math.cos(t))
    c, h = -1.67 + 0.48 * math.sin(u), 6.58 + 0.33 * (1 - math.cos(u))
    face("Detail", "chalk", [(a, 2, z), (c, 2, h), (c, 16, h), (a, 16, z)])
    face("Detail", "chalk", [(a, 2, 6.56), (c, 2, 6.56), (c, 2, h), (a, 2, z)])
box("chalk", -1.19, -1.076, 2, 16, 6.56, 6.91)
box("chalk", 10.961, 11.69, 1.62, 2.28, 4.09, 9.73)
box("steel", -1.5, -1.17, 3.45, 3.71, 3.05, 3.71)
box("black", -1.47, -1.23, 3.421, 3.46, 3.14, 3.359)
line(
    "iron",
    [
        (-1.38, 3.565, 3.71),
        (-1.38, 3.56, 3.48),
        (-0.67, 3.56, 3.48),
        (-0.67, 3.56, 3.722),
    ],
)
line(
    "iron",
    [
        (-1.07, 2.08, 6.92),
        (-1.04, 1.93, 6.84),
        (-1.04, 1.93, 7.68),
        (-1.04, 2.07, 7.68),
    ],
)
for z in (3.47, 3.62):
    line("iron", [(-1.265, 3.67, z), (-0.24, 4.52, z - 0.08), (-0.24, 7, z)])
for y in (4.52, 7):
    line("iron", [(-0.24, y, 3.72), (-0.24, y, 3.33), (0.08, y, 3.33)])
M = lambda x, y, z: (y, -x, z)
box("iron", -14, -2.4, 0.38, 0.62, 2.48, 2.84)
for i in range(6):
    box("steel", -14, -2.48, 0.366, 0.38, 2.51 + 0.05 * i, 2.52 + 0.05 * i, "Detail")
box("iron", -14.19, -7.42, 0.39, 0.61, 0.04, 2.53)
board("Flight", -2.51, -0.629, 7.151, 0.176, 1.168)
M = lambda x, y, z: (x, y, z)
box("iron", 7.19, 7.74, 1.92, 2.21, 2.847, 3.99)
box("chalk", 7.21, 7.708, 0.412, 0.513, 3.83, 3.92)
box("chalk", 7.21, 7.708, 0.412, 0.513, 3.12, 3.19)
box("shadow", 0.457, 0.95, 2.619, 4.58, 0.16, 2.83)
box("wood", 0.311, 0.475, 2.28, 2.631, 0.17, 2.89)
for x in (7.86, 8.04, 8.14, 8.45, 8.61, 8.94, 9.04, 9.17):
    box("stone", x, x + 0.012, 0.462, 0.472, 2.91, random.uniform(2.95, 3.161), "Wear")
finish()
