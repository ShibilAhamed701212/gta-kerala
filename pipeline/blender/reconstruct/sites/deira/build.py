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


# The entrance is recessed between the stair and Wonderla. x=0 at Deira sign left.
b.mat("wine", 0x84252C)
b.mat("ochre", 0xBA8559)
b.mat("creamwall", 0xE6E0D1, emit=0.049)
b.mat("chrome", 0xC5C7C7, 0.19, 0.84)
box("plaster", -5.4, 14, 3.16, 14.5, 0, 10.22)
box("stone", -5.4, 14, -4.9, 3.2, 0, 0.115)
box("plaster", -5.4, -2.77, -4.9, 3.21, 0, 9.72)
box("plaster", 4.89, 14, -4.9, 3.23, 0, 9.73)
box("creamwall", -5.4, 14, -4.9, 3.37, 9.71, 10.2)
box("creamwall", 1.51, 1.74, -4.9, 3.31, 9.47, 9.73)
for a in (-1.58, 1.45, 4.45):
    box("creamwall", a, a + 0.28, 1, 3.33, 0.1, 9.78)
for z in (3.21, 6.53):
    box("creamwall", -0.16, 4.94, 0.23, 3.28, z, z + 0.87)
    box("creamwall", 1.46, 1.71, 0.26, 3.33, z - 0.15, z)
    box("iron", 2.58, 3.67, 0.87, 0.95, z - 0.065, z)
    box("white", 2.65, 3.58, 0.84, 0.92, z - 0.084, z - 0.063)
    box("ochre", -0.76, 4.64, 2.78, 3.19, z + 0.87, z + 3.27)
    for a in (-0.66, 2.06):
        window(
            "Recess",
            a,
            a + 1.9,
            2.65,
            z + 0.88,
            z + 2.87,
            3,
            "shadow",
            "wood",
            (z + 2.36,),
        )
    for h in (0.1, 0.38, 0.63, 0.82):
        line(
            "chrome", [(-0.71, 0.208, z + 0.87 + h), (4.73, 0.208, z + 0.87 + h)], 0.019
        )
    for i in range(9):
        x = -0.64 + i * 0.645
        line("chrome", [(x, 0.21, z + 0.87), (x, 0.21, z + 1.69)], 0.023)
box("white", 0, 4, 0, 0.122, 3.136, 4.269, "Deira")
lettering(
    "DEIRA CITY",
    0.79,
    3.655,
    -0.032,
    3.674,
    4.112,
    "wine",
    "Liberation Serif:style=Bold",
)
lettering("RESIDENCY", 1.793, 3.241, -0.028, 3.319, 3.533, "iron", "Liberation Serif")
for x, m in [(1.58, "blue"), (1.67, "gold")]:
    face("Crest", m, [(x, -0.05, 4.2), (x + 0.1, -0.05, 4), (x + 0.24, -0.05, 4.2)])
board("Model", 0.863, 2.256, 0, 4.269, 4.966)
board("Insta", 2.546, 3.963, 0.14, 4.269, 4.846)
board("Nice", -0.801, 4.601, -0.141, 6.476, 7.523)
board("Marketing", 2.308, 4.535, -0.152, 7.523, 8.325)
board("Reception", 1.785, 4.962, 1.086, 2.616, 3.051)
window("Lobby", 1.91, 4.57, 1.38, 0.12, 2.62, 3, "glass", "iron")
for x, z in [(1.64, 4.97), (2.39, 4.78)]:
    box("iron", x - 0.154, x + 0.154, -0.19, 0.18, z - 0.14, z + 0.11)
    box("white", x - 0.126, x + 0.126, -0.205, -0.19, z - 0.109, z + 0.082)


# Two flights. The upper flight projects into the entrance and rounds the landing.
def edge(i, outside):
    t = i / 19
    a = max(0, t - 0.66) * 3.8
    return (
        0.06
        + 0.4 * min(1, t * 3)
        - 0.25 * t
        - (1 - math.cos(a)) * (1.98 - 1.58 * outside)
        - 1.58 * outside,
        0.93 - 5.16 * min(t, 0.66) - (1.98 - 1.58 * outside) * math.sin(a),
    )


for flight in (0, 1):

    def step(i, j, z):
        x, y = edge(i, j)
        return (x, y, z) if flight else (-1.53 - j * 1.18, 0.8 - i * 0.276, z)

    for i in range(19):
        z = 4.08 + (i + 1) * 3.32 / 19 if flight else 4.08 - (i + 1) * 3.96 / 19
        p = [step(i, 0, z), step(i, 1, z), step(i + 1, 1, z), step(i + 1, 0, z)]
        q = [(x, y, z - 0.246) for x, y, z in p]
        face("Treads", "stone", p)
        face("Soffit", "cream", q[::-1])
        for j in range(4):
            face("Stair", "plaster", [q[j - 1], q[j], p[j], p[j - 1]])
        if i % 3 == 0:
            line("chrome", [step(i, 0, z), step(i, 0, z + 1)], 0.026)
    for h in (0.29, 0.53, 0.76, 1):
        line(
            "chrome",
            [
                step(i, 0, 4.08 + h + i * (3.32 if flight else -3.96) / 19)
                for i in range(20)
            ],
            0.032 if h == 1 else 0.014,
        )
box("creamwall", -2.78, -0.73, -4.88, -3.08, 7.14, 7.4)
# Wonderla's projecting right-hand return
M = lambda x, y, z: (y, -x, z)
box("black", -0.232, 3.39, 4.711, 4.93, 3.118, 3.742, "Wonderla")
lettering("WONDERLA", 0.02, 3.18, 4.682, 3.361, 3.7)
lettering("GARMENTS", 0.83, 2.36, 4.675, 3.165, 3.31)
board("Ribbon", -0.21, 4.87, 4.66, 6.14, 7.14)
for j in range(2):
    for i, m in enumerate(
        [
            "cream",
            "red",
            "pink",
            "green",
            "gold",
            "white",
            "rust",
            "blue",
            "red",
            "cream",
            "white",
            "red",
            "blue",
        ]
    ):
        x = 0.01 + i * 0.381
        z = 3.77 + 1.11 * j
        p = [
            (x - 0.16, z),
            (x + 0.16, z),
            (x + 0.112, z + 0.72),
            (x + 0.15, z + 0.59),
            (x + 0.18, z + 0.69),
            (x + 0.11, z + 1.05),
            (x - 0.11, z + 1.05),
            (x - 0.194, z + 0.66),
            (x - 0.14, z + 0.59),
            (x - 0.116, z + 0.72),
        ]
        face(
            "Dresses",
            m if not j else ["green", "white", "red", "gold", "pink"][i % 5],
            [(u, 4.56 + j * 0.035, v) for u, v in p],
        )
        for k in range(3):
            u = x - 0.102 + k * 0.086
            line(
                "cream",
                [
                    (u, 4.553 + j * 0.035, z + 0.02),
                    (u + 0.02, 4.553 + j * 0.035, z + 0.63),
                ],
                0.006,
            )
        line(
            "steel",
            [
                (x - 0.11, 4.54, z + 1.04),
                (x, 4.54, z + 1.11),
                (x + 0.11, 4.54, z + 1.04),
            ],
        )
window("Garments", -0.14, 4.82, 4.77, 0.14, 3.11, 6, "glass", "steel")
M = lambda x, y, z: (x, y, z)
box("creamwall", -2.78, -0.12, 0.06, 1.44, 3.78, 4.08)
box("creamwall", -2.78, -1.55, -4.83, -3.82, 0.08, 0.23)
box("white", -2.7, -1.63, -2.53, -2.37, 0.2, 4.14)
box("black", -0.33, 0.08, -0.57, -0.32, 4.63, 4.81)
for key in ("Nice", "Model", "Insta"):
    # Light boxes on the sheltered galleries
    mat = b.mats[key]
    shader = mat.node_tree.nodes["Principled BSDF"]
    mat.node_tree.links.new(
        shader.inputs["Base Color"].links[0].from_socket,
        shader.inputs["Emission Color"],
    )
    shader.inputs["Emission Strength"].default_value = 0.22
# Exposed edges of the two galleries
box("ochre", -0.88, 4.65, 0.11, 1.28, 8.9, 9.13)
box("creamwall", -2.29, 4.61, 0.07, 2.12, 6.423, 6.55)
box("creamwall", -0.26, 4.64, 0.16, 2.55, 3.048, 3.19)
box("steel", 1.58, 1.78, -0.028, 0.19, 4.201, 4.29)
box("cream", -1.37, 0.47, 1.37, 2.25, 2.67, 3.02)
box("iron", -1.27, 0.4, 1.31, 1.38, 2.63, 2.704)
finish()
