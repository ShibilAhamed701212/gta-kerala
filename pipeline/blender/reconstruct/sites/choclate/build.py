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
    green=0x20534C,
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
b.mat("pane", 0x9EAFB4, 0.14, alpha=0.22)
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


# Street plane runs along the eight raised letters. Entry recessed behind the soffit.
b.mat("veneer", 0x805041, 0.27)
b.mat("chrome", 0xE3E2EB, 0.24, 0.34)
b.mat("mirror", 0x433738, 0.09, 0.25)
b.mat("cherry", 0x951125)
b.mat("lilac", 0x8D73A6)
b.mat("tile", 0x966058)
box("plaster", 0, 7.31, 0.64, 8.67, 3.16, 6.6)
box("iron", 0, 7.31, 0, 1, 2.78, 3.86)
box("wood", 0, 7.31, 0, 1, 2.773, 2.78)
for i, (a, c) in enumerate(
    zip([0, 1.21, 2.43, 3.622, 4.822, 6.08], [1.21, 2.43, 3.622, 4.822, 6.08, 7.31])
):
    box("veneer", a + 0.004, c - 0.004, -0.027, 0.05, 2.783, 3.858, "Fascia")
    box("wood", a, c, 0.01, 0.54, 2.668, 2.778)
    b.ring("Detail", "light", (a + c) * 0.5, 2.686, 0.001, 0.047, 0.27, 0.32, 16)
for i, (a, c) in enumerate(
    [
        (2.24, 2.54),
        (2.62, 2.91),
        (2.97, 3.31),
        (3.38, 3.68),
        (3.76, 4.01),
        (4.06, 4.38),
        (4.43, 4.69),
        (4.75, 4.96),
    ]
):
    angle = [0.11, 0.07, -0.08, -0.078, 0.09, -0.106, 0.15, -0.14][i]

    def tilt(x, y, z):
        return x - (z - 3.34) * angle, y, z + (x - (a + c) / 2) * angle

    b.text(
        "Brand",
        "chrome",
        "CHOCLATE"[i],
        a + 0.047,
        c + 0.047,
        3.141 if i % 2 else 3.17,
        3.51 if i % 2 else 3.46,
        -0.037,
        0.04,
        "Helvetica",
        M=tilt,
    )
b.text(
    "Fancy",
    "chrome",
    "FANCY ‘N’ BAGS",
    2.842,
    4.458,
    2.924,
    3.044,
    -0.031,
    0.034,
    "Helvetica",
)
box("shadow", 0, 7.26, 4.9, 8.67, 0, 3.2)
box("cream", 0, 0.12, 0.45, 4.92, 0, 3.15)
box("cream", 7.142, 7.292, 0.45, 4.92, 0, 3.15)
box("cream", 0.11, 7.16, 0.59, 4.96, 2.65, 3.19)
box("stone", 0, 7.3, -0.35, 5, 0, 0.105)
for j in range(3):
    box(
        "tile" if j % 2 == 0 else "cream",
        0,
        7.3,
        -0.78 + 0.41 * j,
        -0.37 + 0.41 * j,
        0.09,
        0.11,
    )
box("green", 2.99, 4.577, -0.033, 0.5, 0.109, 0.125)
for x in (0.08, 2.887, 4.678, 7.126):
    box("white", x, x + 0.112, 0.43, 0.7, 0.11, 2.677)
window("Door", 2.944, 4.704, 0.525, 0.14, 2.379, 2, "pane", "white")
box("white", 2.911, 4.72, 0.5, 0.73, 2.367, 2.672)
for x in (3.691, 3.892):
    box("iron", x, x + 0.06, 0.392, 0.469, 1.114, 1.404)
    line(
        "chrome",
        [(x, 0.5, 1.09), (x, 0.392, 1.09), (x, 0.392, 1.355), (x, 0.5, 1.355)],
        0.015,
    )
window("Display", 4.756, 7.126, 0.525, 1.014, 2.566, 1, "pane")
window("Jewellery", 0.14, 2.852, 0.525, 1.181, 2.57, 1, "pane")
board("Panels", 4.756, 7.126, 0.49, 0.27, 1.014)
board("Left", 0.14, 2.852, 0.49, 0.27, 1.181)
for a, c in [(0.13, 2.84), (4.752, 7.126)]:
    box("white", a, c, 0.511, 1.5, 0.12, 1)
    box("mirror", a, c, 1.78, 2.29, 0.93, 2.66)
board("LED", 0.86, 2.657, 0.48, 2.146, 2.545)
for i in range(5):
    for j in range(3):
        x = 3.14 + i * 0.73
        y = 0.91 + j * 1.25
        box("light", x, x + 0.094, y, y + 0.13, 2.601, 2.659, "Detail")


def bag(x, y, z, w, m, printwork):
    line("iron", [(x, y, z + 0.284), (x, y, 2.61)], 0.007)
    line(
        m,
        [
            (x - 0.051, y, z + 0.2),
            (x - 0.041, y, z + 0.289),
            (x + 0.034, y, z + 0.289),
            (x + 0.04, y, z + 0.2),
        ],
        0.012,
    )
    p = [
        (x - w * 0.74, z),
        (x + w * 0.74, z),
        (x + w, z + 0.031),
        (x + w * 0.91, z + 0.192),
        (x + w * 0.54, z + 0.251),
        (x - w * 0.54, z + 0.251),
        (x - w * 0.91, z + 0.193),
        (x - w, z + 0.031),
    ]
    b.prism("Bags", m, p, y, y + 0.12, True)
    line(
        "iron",
        [
            (x - w * 0.8, y - 0.005, z + 0.091),
            (x, y - 0.005, z + 0.078),
            (x + w * 0.8, y - 0.005, z + 0.091),
        ],
        0.005,
    )
    if printwork:
        for i in range(13):
            u = x + random.uniform(-0.074, 0.074)
            h = z + random.uniform(0.021, 0.224)
            b.ring(
                "Detail",
                random.choice(["gold", "white", "pink", "cherry", "green"]),
                u,
                h,
                0,
                0.018,
                y - 0.012,
                y,
                6,
            )


for j in range(3):
    for i in range(7):
        x = 4.869 + i * 0.352 + 0.055 * (j % 2)
        bag(
            x,
            0.77 + j * 0.156,
            1.22 + j * 0.371 + random.uniform(-0.051, 0.033),
            0.141,
            random.choice(
                ["blue", "lilac", "pink", "green", "cherry", "black", "gold"]
            ),
            j == 0,
        )
for i in range(16):
    x = 0.16 + i * 0.165
    b.ring(
        "Stock",
        random.choice(["gold", "cream", "white", "pink"]),
        x,
        2.01,
        0.034,
        0.018,
        0.69,
        0.72,
        16,
    )
    bag(x, 0.87, 1.671, 0.067, random.choice(["blue", "black", "wood"]), False)
    for j in range(2):
        b.ring("Stock", "gold", x, 1.132 + j * 0.24, 0.077, 0.01, 0.8, 0.82, 14)
for j in range(4):
    for i in range(6):
        x = 2.93 + 0.31 * i
        bag(
            x,
            3.3,
            0.64 + j * 0.47,
            0.123,
            random.choice(["red", "cream", "blue", "pink"]),
            False,
        )
for m in ("cherry", "lilac", "blue", "gold", "pink", "green", "cream"):
    p = b.mats[m].node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
    p.inputs["Emission Strength"].default_value = 0.125
for j in range(4):
    x = 4.83 + j * 0.48
    bag(x, 0.929, 1.002, 0.13, "blue" if j % 2 else "black", False)
for x in (2.41, 2.68, 5.04, 5.62, 6.19, 6.72):
    box("light", x, x + 0.074, 1.19, 1.24, 2.49, 2.526, "Detail")
for j in range(2):
    x = 3.117 + j * 0.325
    bag(x, 1.11, 2.046, 0.126, "lilac", True)
for x in (2.28, 2.58):
    bag(x, 0.823, 1.28, 0.092, "blue", True)
box("iron", 2.901, 4.69, 0.428, 0.52, 2.286, 2.307, "Detail")
box("steel", 3.746, 3.823, 0.417, 0.522, 2.211, 2.29, "Detail")
# Glazed double leaf with patch fittings and the darker entry mat behind it
box("iron", 3.043, 4.643, 0.74, 1.26, 0.111, 0.124)
for a in (3.73, 3.824):
    b.ring("Handles", "chrome", a, 1.495, 0, 0.046, 0.403, 0.497, 16)
box("wood", 2.972, 4.677, 0.501, 0.532, 2.36, 2.379)
box("chrome", 3.762, 3.81, 0.413, 0.54, 2.262, 2.37)
box("cream", 2.92, 4.686, 0.468, 0.496, 0.121, 0.208)
for j in range(3):
    bag(4.01, 1.638, 0.669 + 0.288 * j, 0.121, ["blue", "pink", "cherry"][j], True)
for i in range(4):
    y = 1.25 + i * 0.623
    box("light", 5.904, 5.989, y, y + 0.12, 2.483, 2.519, "Detail")
box("white", 0, 7.3, 0.42, 0.91, 2.545, 2.672)
finish()
