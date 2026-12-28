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


# x=0 at the Mubarak projecting corner. Setharam is across the lane.
b.mat("coffee", 0x523B3E)
b.mat("lemon", 0xD5B95B)


def ribs(a, c, y, l, h, m):
    for i in range(round((h - l) / 0.083)):
        z = l + i * 0.083
        box(m, a, c, y - 0.02, y, z, z + 0.018, "Detail")


def shop(a, c, y, d, h):
    box("shadow", a, c, d, d + 5, 0, h)
    box("stone", a, c, y - 0.7, d, 0, 0.16)
    for x in (a, c - 0.2):
        box("plaster", x, x + 0.2, y, y + 0.36, 0.16, h)
    for z in (0.55, 1.06, 1.57, 2.08):
        box("wood", a, c, d - 0.46, d, z - 0.06, z)
        for j in range(int((c - a - 0.5) / 0.24)):
            x = a + 0.24 + 0.24 * j
            box(
                random.choice(["cream", "iron", "red", "gold", "blue", "green"]),
                x,
                x + 0.22,
                d - 0.4,
                d,
                z,
                z + random.uniform(0.14, 0.41),
                "Stock",
            )
    for j in range(4):
        box(
            "light",
            a + 0.44,
            a + 0.57,
            y + 0.45 + j * 0.56,
            y + 0.58 + j * 0.56,
            h - 0.055,
            h,
            "Detail",
        )


for a, c in [(0, 4.405), (4.405, 7.93)]:
    shop(a, c, 1.35, 4, 2.75)
box("coffee", 0, 4.405, 0, 0.15, 2.75, 4, "Mubarak")
box("white", 4.405, 7.93, 0, 0.15, 2.75, 4, "Peoples")
box("coffee", 0, 0.12, 0.15, 4, 2.75, 4, "Return")
box("wood", 0.12, 7.93, 0.15, 4, 2.75, 2.87)
box("shadow", 0.13, 7.93, 0.15, 4, 3.83, 4)
for x in (1.46, 2.94, 5.59, 6.8):
    box("iron", x, x + 0.012, -0.009, 0, 2.75, 4, "Detail")
lettering("MUBARAK", 1.26, 3.96, -0.02, 3.26, 3.65, "white", "Rockwell")
lettering("CLOTH STORE", 2.9, 3.95, -0.02, 3.03, 3.14)
lettering("M.G. ROAD   KASARAGOD", 3.03, 3.96, -0.02, 2.83, 2.9)
face(
    "Badge",
    "red",
    [
        (0.26, -0.03, 3.38),
        (0.61, -0.03, 3.02),
        (0.96, -0.03, 3.38),
        (0.61, -0.03, 3.74),
    ],
)
lettering("M", 0.47, 0.76, -0.04, 3.23, 3.52)
lettering("PEOPLES", 4.82, 7.51, -0.02, 3.26, 3.74, "red")
lettering("CYCLE   TOYS", 5.54, 6.93, -0.02, 2.97, 3.16, "black")
box("coffee", 0, 7.94, 0.35, 9, 6.15, 6.88)
box("iron", 0, 7.94, 0.38, 9, 6.07, 6.15)
box("shadow", 0, 7.94, 4, 9, 2.74, 6.08)
window("Showroom", 0, 7.86, 0.46, 4, 6.07, 6, "pane", "iron")
M = lambda x, y, z: (y, -x, z)
window("Corner", -4, -0.48, 0, 4, 6.07, 3, "pane", "iron")
M = lambda x, y, z: (x, y, z)
for i, m in enumerate(
    ["gold", "red", "blue", "gold", "black", "white", "pink", "red", "green", "gold"]
):
    x = 0.45 + i * 0.728
    b.prism(
        "Stock",
        m,
        [
            (x - 0.29, 4.05),
            (x + 0.29, 4.05),
            (x + 0.13, 5.02),
            (x + 0.23, 5.46),
            (x - 0.23, 5.46),
            (x - 0.13, 5.02),
        ],
        0.85,
        1.06,
        True,
    )
    box("cream", x - 0.09, x + 0.09, 0.91, 1, 5.46, 5.62, "Stock")
for i in range(5):
    for j in range(5):
        box(
            ["blue", "gold", "red", "green", "white"][j],
            6.8 + i * 0.16,
            6.94 + i * 0.16,
            0.49,
            0.59,
            0.42 + j * 0.36,
            0.72 + j * 0.36,
            "Stock",
        )
for i in range(2):
    for j in range(2):
        b.ring(
            "Stock",
            "black",
            5.35 + j * 0.92,
            0.68 + i * 0.88,
            0.355,
            0.05,
            0.54,
            0.6,
            20,
        )
# Long tiled roof and old upstairs rooms
for a, c in [
    (7.93, 11.43),
    (11.43, 14.54),
    (14.54, 17.38),
    (17.38, 19.25),
    (19.25, 22.89),
]:
    shop(a, c, 1.53, 4.5, 3.13)
box("lemon", 7.93, 17.5, 1.51, 9, 3.13, 6.21)
box("plaster", 17.5, 22.9, 3, 9, 3.13, 6.55)
for a in (8.34, 10.45, 12.65, 15.4):
    window("Casement", a, a + 0.75, 1.355, 3.72, 5, 2, "iron")
window("Loft", 18.09, 19.09, 2.84, 4.164, 5.414, 2, "stone", "steel")
for j in range(13):
    box("wood", 17.6 + j * 0.14, 17.65 + j * 0.14, 2.38, 2.45, 3.35, 4.51, "Detail")
box("wood", 17.53, 19.36, 2.37, 2.48, 4.46, 4.53)


def tiles(a, c, y, d, z, h):
    for i in range(19):
        t = i / 19
        u = t + 1 / 19
        face(
            "Tiles",
            "rust" if i % 4 else "wood",
            [
                (a, y + t * d, z + h * t),
                (c, y + t * d, z + h * t),
                (c, y + u * d, z + h * u + 0.04),
                (a, y + u * d, z + h * u + 0.04),
            ],
        )
    for i in range(int((c - a) * 7)):
        x = a + i / 7
        line("wood", [(x, y, z + 0.02), (x, y + d, z + h + 0.02)], 0.026)
    box("wood", a, c, y, y + 0.75, z - 0.16, z)


tiles(7.91, 23.21, 0.65, 5, 5.62, 2.63)
box("iron", 7.94, 22.91, 0.23, 3.12, 3.07, 3.14)
for j in range(120):
    x = 8 + j * 0.123
    line("steel", [(x, 0.2, 3.16), (x, 1.49, 3.21)])
board("Medica", 11.428, 14.541, 0.291, 3.211, 4.307)
board("Brothers", 14.54, 17.383, 0.283, 3.51, 4.505)
board("CKH", 19.25, 23.755, -1.203, 2.625, 4)
box("iron", 19.28, 22.87, -1.19, 3, 2.57, 2.64)
ribs(19.3, 22.8, -1.1, 2.33, 2.62, "iron")
for i in range(18):
    x = 13.6 + i * 0.31
    box(
        random.choice(["blue", "red", "green", "gold"]),
        x,
        x + 0.22,
        0.61,
        0.84,
        random.uniform(1.48, 2.35),
        2.97,
        "Stock",
    )
for i in range(9):
    x = 19.58 + i * 0.29
    box(
        random.choice(["white", "cream", "red"]),
        x,
        x + 0.27,
        -0.38,
        0.06,
        0.16,
        random.uniform(0.41, 0.95),
        "Stock",
    )
    for j in range(4):
        box(
            random.choice(["gold", "red", "cream"]),
            x,
            x + 0.18,
            0.34,
            0.37,
            1.6 + j * 0.19,
            1.78 + j * 0.19,
            "Stock",
        )
# Rukya: wrap the two bands round the open produce stand
box("shadow", -28, -21.36, 2, 8.5, 0, 5.4)
box("stone", -29.3, -21.33, -0.41, 8.53, 0, 0.14)
for x in (-29, -25, -21.86):
    for y in (0, 4, 8):
        box("plaster", x, x + 0.4, y, y + 0.42, 0, 3.4)
box("iron", -29, -21.36, 0, 8.51, 3.23, 3.47)
box("plaster", -28.88, -27.55, 1.08, 2, 3.45, 5.24)
window("Gallery", -27.5, -22.54, 1.24, 3.45, 5.08, 6, "black", "steel")
box("wood", -29.77, -21.36, 0.98, 8.55, 5.54, 5.79)


def fascia(k, a, c, y, l, h, x, t):
    box("coffee", a, c, y, y + 0.13, l, h, k)
    box("stone", a, c, y - 0.025, y + 0.29, h, h + 0.105)
    for j in range(1, 9):
        z = l + j * (h - l) / 9
        box("coffee", a, c, y - 0.007, y, z, z + 0.009, "Detail")
    lettering("Rukya’s", x, x + t, y - 0.02, l + 0.21, h - 0.12)
    lettering("FOOT WEAR", x + t + 0.09, x + t + 1.75, y - 0.02, l + 0.17, l + 0.42)


fascia("Road", -29, -21.36, 0, 2.479, 3.506, -25.2, 2.24)
fascia("Cap", -29.768, -21.358, 0.979, 4.922, 5.975, -26.83, 2.04)
M = lambda x, y, z: (y, -x, z)
fascia("Wood", -8.52, 0, -29, 2.479, 3.506, -4.87, 2.6)
fascia("Upper", -8.52, -0.98, -29.768, 4.922, 5.975, -6.08, 2.43)
M = lambda x, y, z: (x, y, z)
tiles(-29.33, -21.77, 1.31, 3.5, 5.97, 1.34)
face(
    "Gable", "wood", [(-29.33, 8.31, 5.97), (-29.33, 1.31, 5.97), (-29.33, 4.81, 7.31)]
)
for i in range(7):
    x = -28.54 + i * 0.63
    box("wood", x, x + 0.58, -0.15, 0.88, 0.15, 0.53)
    for j in range(16):
        u = x + j % 4 * 0.135
        v = j // 4 * 0.16
        box(
            random.choice(["green", "lemon", "gold"]),
            u,
            u + 0.129,
            v,
            v + 0.14,
            0.53,
            random.uniform(0.61, 0.75),
            "Stock",
        )
box("iron", -29.72, -21.34, 1.04, 8.54, 4.97, 5.54)
box("shadow", -28.95, -21.36, 0.06, 8.51, 2.56, 3.22)
box("plaster", -29, -28.59, 4, 4.33, 3.5, 5)
box("wood", -29.32, -21.74, 1.2, 8.5, 5.77, 6)
face(
    "Tiles",
    "rust",
    [
        (-29.33, 4.81, 7.31),
        (-21.77, 4.81, 7.31),
        (-21.77, 8.31, 5.97),
        (-29.33, 8.31, 5.97),
    ],
)
M = lambda x, y, z: (y, -x, z)
window("Produce", -8.4, -2.1, -28.26, 0.28, 2.51, 5, "black", "iron")
box("red", -6.7, -1.4, -28.68, -28.48, 2.05, 2.46)
for i in range(8):
    x = -6.5 + 0.59 * i
    box("red", x, x + 0.53, -28.76, -28.45, 0.25, 1.24, "Stock")
    for j in range(3):
        box(
            "cream",
            x + 0.05,
            x + 0.48,
            -28.77,
            -28.76,
            0.31 + j * 0.32,
            0.42 + j * 0.32,
            "Stock",
        )
for i in range(4):
    x = -3.52 + i * 0.69
    box(
        ["red", "blue", "gold", "white"][i], x, x + 0.47, 0.31, 0.52, 4.1, 5.49, "Stock"
    )
window("Lane", -4, -1.76, 0.35, 0.21, 2.74, 3, "glass", "iron")
M = lambda x, y, z: (x, y, z)
for z in [5.72, 5.81, 5.96, 6.01]:
    line(
        "iron",
        [(-0.1, -0.38, z), (3.8, -0.38, z - 0.09), (8.6, -0.38, z + 0.06)],
        0.009,
    )
for x in (1, 2, 3, 4, 5, 6, 7):
    box("light", x, x + 0.12, 1.68, 1.85, 5.68, 5.72, "Detail")
    for y in (1, 1.6, 2.2, 2.8):
        box("light", x, x + 0.1, y, y + 0.12, 2.7, 2.75, "Detail")
box("plaster", 17.48, 22.89, 1.41, 3.05, 5.49, 5.94)
box("plaster", 22.59, 22.89, 1.41, 3.05, 3.14, 5.58)
box("iron", 19.26, 22.88, -1.07, -0.83, 2.33, 2.6)
box("plaster", 22.51, 22.69, -0.87, -0.68, 0.13, 2.6)
for i in range(136):
    x = random.uniform(8, 22.86)
    y = 1.5 if x < 17.5 else 2.99
    box(
        "stone",
        x,
        x + random.uniform(0.018, 0.093),
        y,
        y + 0.015,
        5.56 - random.random() ** 3 * 0.45,
        5.57,
        "Wear",
    )
for x in (15.09, 15.56):
    for i in range(10):
        z = 0.18 + i * 0.058
        b.ring("Stock", "blue", x, z, 0.2, 0.029, 0.12, 0.56, 16)
# End returns behind the arcade and shop fittings
box("stone", 22.69, 22.9, 1.5, 4.53, 0.16, 3.15)
box("shadow", 19.44, 22.64, 1.4, 1.52, 0.16, 2.64)
box("stone", 19.19, 22.87, -1.02, 0.89, 0, 0.156)
for i in range(10):
    x = 19.28 + i * 0.35
    box("stone" if i % 2 else "cream", x, x + 0.342, -1.08, -1, 0, 0.15, "Detail")
for i in range(3):
    z = 0.46 + i * 0.22
    box("wood", 19.48, 22.46, 0.89, 1.38, z, z + 0.05)
    for j in range(14):
        x = 19.57 + j * 0.19
        box(
            random.choice(["wood", "cream", "gold"]),
            x,
            x + 0.17,
            0.92,
            1.19,
            z + 0.05,
            z + 0.196,
            "Stock",
        )
box("iron", 0, 0.29, 0.99, 1.36, 0.16, 2.74)
window("Cloth", 0.3, 2.37, 1.21, 0.21, 2.73, 2, "pane", "iron")
box("iron", 0, 4.13, 1.03, 1.4, 2.62, 2.75)
for i in range(8):
    x = 1.1 + i * 0.31
    box("wood", x, x + 0.26, 1.57, 1.88, 2.19, 2.62, "Stock")
for i in range(4):
    x = -28.48 + i * 1.73
    box("iron", x, x + 0.08, 0.4, 0.5, 0.16, 2.5)
window("Produce recess", -28.47, -21.68, 1.87, 0.19, 2.56, 6, "glass", "black", (1.97,))
# Lane-side upper walk. The far rail is still visible at approximately y=17.
# The slope is a fit to the projected line of the verandah, not a surveyed grade.
box("plaster", 0, 7.94, 9, 17.46, 0, 7.77)
box("plaster", 0, 7.93, 4.12, 9, 6.89, 7.78)
M = lambda x, y, z: (y, -x, z + 0.16 * (-x - 4.1))
box("plaster", -17.46, -4.1, -0.35, 0.015, 5.69, 7.72)
box("plaster", -17.46, -4.1, -0.93, 0.19, 5.31, 5.64)
box("iron", -17.46, -4.1, -0.94, 0.17, 5.24, 5.31)
box("iron", -17.46, -4.1, -1.1, 0.35, 7.71, 7.82)
for j in range(11):
    x = -17.38 + j * 1.203
    window("Verandah", x + 0.12, x + 0.86, -0.47, 5.7, 7.32, 2, "iron", "wood")
    for i in range(2):
        a = x + 0.601 * i
        line(
            "iron",
            [
                (a, -0.924, 5.63),
                (a, -0.924, 6.56),
                (a + 0.598, -0.924, 6.56),
                (a, -0.924, 5.63),
                (a + 0.598, -0.924, 5.63),
                (a, -0.924, 6.56),
            ],
            0.019,
        )
for i in range(5):
    x = -17.39 + 2.66 * i
    box("steel", x, x + 2.44, -0.05, 0.15, 2.66, 5.17)
    ribs(x, x + 2.44, -0.05, 2.66, 5.17, "iron")
    box("plaster", x - 0.16, x, -0.17, 0.26, 1.89, 5.29)
box("plaster", -17.47, -4, -0.68, 0.21, 2.41, 2.65)
M = lambda x, y, z: (y, -x, z)
for i in range(4):
    a = -16.93 + i * 3
    window("Lane retail", a, a + 2.83, -0.11, 0.18, 2.58, 3, "glass", "iron")
box("white", -3.99, -0.03, -0.06, 0.05, 3.97, 4.05)
M = lambda x, y, z: (x, y, z)
# Pitched return and ridge of the old row
face(
    "Tiles",
    "rust",
    [(7.91, 5.65, 8.25), (23.21, 5.65, 8.25), (23.21, 9.12, 5.72), (7.91, 9.12, 5.72)],
)
for x in (7.94, 22.89):
    p = [(x, 0.68, 5.605), (x, 9.1, 5.605), (x, 9.1, 5.72), (x, 5.65, 8.25)]
    face("Gable", "plaster", p if x > 8 else p[::-1])
box("plaster", 7.95, 22.89, 8.83, 9.05, 5.21, 5.78)
for i in range(44):
    x = 18.98 + random.random() * 3.66
    box(
        "stone",
        x,
        x + random.uniform(0.01, 0.082),
        2.976,
        3,
        5.03 + random.random() * 0.25,
        5.38,
        "Wear",
    )
box("iron", 19.42, 19.52, -1.17, -1.06, 2.61, 4.08)
box("iron", 22.73, 22.89, -1.19, -1.015, 2.58, 4.055)
line(
    "iron",
    [
        (17.43, 1.62, 5.38),
        (18.78, 1.61, 4.86),
        (19.59, 1.1, 4.82),
        (20.11, -0.18, 4.02),
    ],
)
for i in range(9):
    x = 20.4 + i * 0.21
    box(
        "cream" if i % 2 else "rust",
        x,
        x + 0.178,
        0.31,
        0.339,
        1.41 + 0.07 * (i % 3),
        1.59 + 0.07 * (i % 3),
        "Stock",
    )
box("iron", 0, 4.3, 0.21, 0.23, 4.004, 4.086)
finish()
