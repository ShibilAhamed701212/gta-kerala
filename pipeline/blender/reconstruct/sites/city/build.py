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


# Mark Trade Centre, x=0 at the west jamb of Hi-Mark. The party walls are extrapolated.
b.mat("marine", 0x111944)
b.mat("azure", 0x123DAB)
b.mat("tomato", 0xC82A23)
box("shadow", 0, 8.6, 3.77, 7.8, 0, 3.25)
box("plaster", 0, 8.6, 0.17, 7.8, 3.19, 6.49)
box("stone", 0, 8.65, -0.45, 7.8, 0, 0.17)
box("stone", 4.28, 5.4, -0.7, -0.45, 0, 0.096)
for x in (0, 2.732, 8.33):
    box("blue", x, x + 0.14, -0.03, 3.8, 0.17, 3.21)
box("marine", 0.03, 2.711, -0.087, 0.09, 0.254, 2.762, "Blue")
for i in range(57):
    z = 0.26 + i * 0.0435
    box("marine", 0.034, 2.706, -0.102, -0.086, z, z + 0.012, "Detail")
    box("marine", 0.034, 2.706, -0.1, -0.086, z + 0.013, z + 0.018, "Detail")
board("HiMark", 0, 2.791, 0, 2.809, 3.532)
board("Family", 2.791, 4.941, 0, 2.8, 3.942)
board("City", 4.941, 6.324, 0, 2.8, 3.942)
board("Right", 6.324, 8.526, 0, 2.8, 3.942)
box("shadow", 2.81, 8.4, 0.14, 0.36, 2.57, 3.11)
box("iron", 2.82, 8.44, 0.01, 0.46, 2.74, 2.8)
box("cream", 2.85, 8.33, -0.109, 0.51, 2.015, 2.056)
box("iron", 6.645, 8.281, -0.087, 0.55, 2.056, 2.658, "Shelf")
for i, x in enumerate(
    [
        2.9,
        3.12,
        3.34,
        3.64,
        3.87,
        4.12,
        4.48,
        4.92,
        5.29,
        5.74,
        6.16,
        6.65,
        7.02,
        7.33,
        7.61,
        7.83,
        8.09,
    ]
):
    if i in (4, 6, 8, 9):
        continue
    w = [0.19, 0.21, 0.24, 0.21][i % 4]
    box(
        random.choice(["red", "white", "cream", "marine", "green", "blue"]),
        x,
        x + w,
        -0.122,
        0.19,
        2.06,
        random.uniform(2.36, 2.677),
        "Stock",
    )
    box(
        random.choice(["iron", "blue", "white"]),
        x + 0.019,
        x + w - 0.019,
        -0.128,
        -0.12,
        2.13,
        2.25,
        "Stock",
    )


def tub(x, y, z, r, m, h):
    for i in range(12):

        def p(j, t):
            return (
                x + (r - 0.025 * (1 - t)) * math.cos(math.pi * j / 6),
                y + (r - 0.025 * (1 - t)) * math.sin(math.pi * j / 6),
                z + t * h,
            )

        face("Stock", m, [p(i, 0), p(i + 1, 0), p(i + 1, 1), p(i, 1)])
        face("Stock", m, [(x, y, z + h), p(i, 1), p(i + 1, 1)])
        line(m, [p(i, 1), p(i + 1, 1)], 0.008)


for x, r in [(3.97, 0.117), (4.614, 0.13), (5.31, 0.127)]:
    for j in range(3):
        tub(x, 0.042, 2.061 + j * 0.154, r, ["tomato", "azure", "gold"][j], 0.151)
for i, x in enumerate([2.97, 3.41, 3.82, 4.23, 5.17, 5.62, 5.99, 7.88]):
    for j in range(4):
        tub(
            x,
            -0.26,
            0.18 + j * (0.139 + 0.033 * (i % 4)),
            0.19,
            random.choice(["red", "green", "blue", "azure", "gold"]),
            0.23,
        )
for x, m in [(1.94, "black"), (2.37, "stone"), (6.424, "tomato"), (7.9, "blue")]:
    for i in range(8):
        z = 0.23 + 0.054 * i
        box(m, x, x + 0.4, -0.41, 0.04, z, z + 0.045, "Stock")
        for u in (x, x + 0.363):
            box(m, u, u + 0.037, -0.41, -0.36, z - 0.086, z, "Stock")
    box(m, x, x + 0.4, -0.197, -0.12, 0.625, 1.086, "Stock")
    for j in range(11):
        a = j * math.pi / 10
        u = x + 0.2 + 0.17 * math.cos(a)
        line(m, [(u, -0.173, 1.077), (u, -0.173, 1.092 + 0.073 * math.sin(a))], 0.03)
    for j in range(6):
        box(
            "shadow",
            x + 0.043 + j * 0.053,
            x + 0.062 + j * 0.053,
            -0.204,
            -0.192,
            0.83,
            1.08,
            "Detail",
        )
# Cantilever bars take the weight of the stock. Loops return to the steel rails.
for x in (2.83, 4.79, 6.3, 8.33):
    line("iron", [(x, 0.14, 2.59), (x, -0.47, 2.635), (x, 0.13, 2.635)], 0.019)
line("iron", [(2.825, -0.47, 2.635), (8.392, -0.47, 2.635)], 0.009)
line("steel", [(2.81, -0.338, 2.041), (5.49, -0.338, 2.041)], 0.017)
for x in (2.872, 4.1, 5.49):
    line("steel", [(x, 0.1, 2.03), (x, -0.34, 2.03), (x, -0.47, 2.635)], 0.009)

for x, m in [(5.85, "black"), (6.137, "green")]:
    line("iron", [(x, -0.47, 2.635), (x, -0.47, 2.09)])
    b.ring("Stock", m, x, 2.02, 0, 0.181, -0.53, -0.419, 24)
    b.ring("Stock", "steel", x, 2.02, 0.17, 0.009, -0.54, -0.529, 24)
for x in (6.96, 7.61, 8.17):
    line("iron", [(x, -0.47, 2.635), (x, -0.56, 2.143)])
    for j in range(3):
        z = 2.17 - j * 0.37
        b.prism(
            "Stock",
            "azure" if j % 2 == 0 else "blue",
            [(x, z - 0.82), (x + 0.248, z - 0.44), (x, z), (x - 0.263, z - 0.44)],
            -0.63 + j * 0.049,
            -0.54 + j * 0.049,
            True,
        )
        line(
            "blue",
            [
                (x - 0.23, -0.65 + j * 0.049, z - 0.46),
                (x, -0.65 + j * 0.049, z - 0.05),
                (x + 0.24, -0.65 + j * 0.049, z - 0.46),
            ],
        )
# The interior is almost hidden. Keep the narrow entry and stacked plastic ware along the right.
box("shadow", 2.87, 8.45, 1.98, 3.84, 0.17, 2.67)
for x in (3.14, 5.18, 7.12):
    box("iron", x, x + 0.041, 0.61, 0.73, 0.17, 2.5)
for j in range(4):
    z = 0.21 + j * 0.391
    box("marine", 5.2, 7.94, 0.553, 1.96, z, z + 0.036)
    for i in range(6):
        x = 5.418 + i * 0.406
        for k in range(3):
            tub(
                x,
                0.815,
                z + 0.042 + k * 0.052,
                0.155,
                ["blue", "green", "tomato", "marine", "stone"][(i + j) % 5],
                0.189,
            )

# Staggered folded blue covers, pans and the wire rack left of the entrance
box("iron", 0, 2.77, 0.02, 0.2, 3.55, 3.78)
box("blue", 0, 2.73, -0.04, 0.16, 3.75, 3.81)
box("marine", 8.41, 8.83, 0.12, 0.44, 0.12, 2.79)
box("shadow", 6.31, 8.59, 0.59, 3.77, 1.1, 2.9)
box("wood", 6.34, 6.51, -0.19, 0.14, 0.77, 2.38)
for x in (2.82, 3.1, 3.39):
    line("steel", [(x, -0.48, 0.19), (x, -0.48, 1.97), (x, -0.21, 1.97)])
for j in range(3):
    z = 0.38 + j * 0.616
    box("steel", 2.82, 3.39, -0.5, -0.19, z, z + 0.033, "Stock")
    for i in range(10):
        u = 2.83 + i * 0.061
        line("steel", [(u, -0.49, z), (u, -0.49, z + 0.21)], 0.009)
    line("steel", [(2.82, -0.49, z + 0.21), (3.39, -0.49, z + 0.21)])
for x, m in [(5.85, "black"), (6.137, "green")]:
    b.ring("Stock", m, x, 2.01, 0.068, 0.034, -0.58, -0.522, 18)
    b.ring("Stock", m, x, 2.226, 0.029, 0.009, -0.542, -0.52, 14)
for i in range(2):
    x = 6.805 + i * 0.295
    b.prism(
        "Covers",
        "azure" if i else "blue",
        [(x - 0.25, 0.19), (x + 0.27, 0.19), (x + 0.02, 2.23)],
        -0.682,
        -0.52,
        True,
    )
# Tied dustpans and long brushes, along the underside of the shelf
for i in range(10):
    x = 3.088 + i * 0.227
    z = random.uniform(1.462, 1.663)
    m = ["red", "blue", "gold", "green", "pink"][i % 5]
    line(m, [(x, -0.33, 2.032), (x, -0.33, z + 0.089)], 0.014)
    b.prism(
        "Stock",
        m,
        [
            (x - 0.086, z),
            (x + 0.091, z),
            (x + 0.071, z + 0.112),
            (x - 0.061, z + 0.103),
        ],
        -0.348,
        -0.303,
        True,
    )
    for j in range(6):
        a = x - 0.072 + j * 0.03
        line("iron", [(a, -0.33, z + 0.01), (a, -0.328, z - 0.069)], 0.009)

for x in (4.21, 5.04):
    for j in range(4):
        tub(x, 0.6, 0.17 + j * 0.142, 0.163, "cream" if j % 2 else "gold", 0.149)
b.far.add("Stock")
# Plastic scoops, stacked drums and hanging folded mats at the right jamb
for j, m in enumerate(["azure", "tomato", "gold"]):
    x = 6.02 + j * 0.066
    b.prism(
        "Stock",
        m,
        [(x - 0.117, 1.49), (x + 0.102, 1.49), (x + 0.073, 1.636), (x - 0.063, 1.659)],
        -0.627 - j * 0.033,
        -0.567 - j * 0.033,
        True,
    )
    line(m, [(x, -0.638 - j * 0.033, 1.62), (x, -0.638 - j * 0.033, 1.758)], 0.017)
for i in range(6):
    x = 5.165 + i * 0.26
    tub(x, -0.788, 0.186, 0.139, "azure" if i % 2 else "blue", 0.328)
    for j in range(4):
        z = 0.514 + j * 0.038
        box(
            "blue" if j % 2 else "azure",
            x - 0.147,
            x + 0.137,
            -0.97,
            -0.56,
            z,
            z + 0.035,
            "Stock",
        )
for i in range(5):
    line(
        "blue",
        [
            (6.81 + i * 0.091, -0.704, 0.239),
            (6.909 + i * 0.018, -0.701, 1.28),
            (7.173, -0.696, 2.249),
        ],
        0.021,
    )
box("red", 2.9, 3.304, -0.543, -0.402, 0.92, 1.32, "Stock")
box("iron", 3.36, 4.25, 0.112, 0.372, 2.22, 2.66, "Stock")
for x in [3.5, 3.71, 3.92]:
    line("blue", [(x, -0.211, 2.658), (x, -0.23, 2.01)], 0.017)
for j in range(4):
    line(
        "steel",
        [(4.813 + j * 0.223, -0.083, 2.73), (4.83 + j * 0.221, -0.091, 1.907)],
        0.008,
    )
box("stone", 5.002, 6.981, -1.047, -0.42, 0.012, 0.183)
line("iron", [(5.841, -0.478, 2.116), (6.04, -0.665, 1.756), (6.151, -0.67, 1.752)])
for i in range(2):
    x = 6.76 + i * 0.171
    line("blue", [(x, -0.461, 2.77), (x, -0.594, 2.16)])
for x in (6.97, 7.611, 8.17):
    for j in range(2):
        z = 2.17 - 0.37 * j
        line("azure", [(x, -0.565, z - 0.241), (x, -0.565, z - 0.49)], 0.011)
for i in range(3):
    x = 3.59 + i * 0.142
    line("steel", [(x, -0.18, 2.763), (x, -0.179, 2.036)])
for x in (3.59, 4.265, 5.29):
    line(
        "green",
        [
            (x, -0.344, 2.068),
            (x - 0.123, -0.363, 1.794),
            (x + 0.094, -0.351, 1.792),
            (x, -0.344, 2.068),
        ],
    )
box("steel", 2.798, 2.865, -0.12, 0.03, 0.18, 2.76)
for i in range(2):
    x = 5.26 + i * 0.611
    box("blue", x, x + 0.48, -0.93, -0.41, 0.65, 0.703, "Stock")
    for j in range(7):
        u = x + 0.037 + j * 0.058
        line("steel", [(u, -0.927, 0.709), (u, -0.937, 0.773), (u, -0.503, 0.75)], 0.01)
finish()
