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


b.mat("charcoal", 0x292831, 0.38)
b.mat("slate", 0x36353C, 0.29)
b.mat("mirror", 0x626C75, 0.13, 0.28)
b.mat("warm", 0xFFC67A, emit=1.9)
b.mat("cool", 0xD7EDFF, emit=2.6)
b.mat("tread", 0x4D4B4A, scan="monsoon_concrete", tint=0x514E50)
b.mat("mahogany", 0x68282A)


def rail(a, c, y, z):
    n = round((c - a) / 0.102)
    for i in range(n + 1):
        x = a + (c - a) * i / n
        box("iron", x - 0.014, x + 0.014, y, y + 0.028, z, z + 0.69, "Detail")
    for h in (0.045, 0.658):
        box("iron", a - 0.019, c + 0.02, y - 0.013, y + 0.045, z + h, z + h + 0.042)


def spots(a, c, y, z, count):
    for i in range(count):
        x = a + (i + 0.5) * (c - a) / count
        box("warm", x - 0.043, x + 0.043, y, y + 0.086, z - 0.021, z, "Detail")


def steps(a, c, y, base, h, n, d, key):
    for i in range(n):
        front = y + i * d
        z = base + h * (i + 1) / n
        box("tread", a, c, front, y + n * d, base + h * i / n, z, key)
        box("steel", a, c, front - 0.014, front + 0.041, z - 0.012, z, "Detail")
    for x in (a, c):
        line(
            "iron",
            [
                (x, y + 0.03, base),
                (x, y + 0.03, base + 0.75),
                (x, y + n * d, base + 0.75 + h),
                (x, y + n * d, base + h),
            ],
            0.028,
        )
        for i in range(n):
            u = y + (i + 0.51) * d
            line(
                "iron",
                [(x, u, base + i * h / n), (x, u, base + 0.75 + (i + 0.51) * h / n)],
                0.015,
            )


# Paving, curb and split-level circulation
box("rust", -11, 13, -2.85, -1.91, -0.19, 0)
for i in range(60):
    x = -11 + i * 0.4
    box("cream" if i % 2 else "iron", x, x + 0.396, -2.99, -2.84, -0.21, 0, "Detail")
box("stone", -11, 0.23, -1.92, 0.02, -0.11, 0)
box("stone", 3.62, 13, -1.92, 1.01, -0.11, 0)
steps(-1.96, -0.18, -1.92, 0, 1.257, 8, 0.24, "Left flight")
steps(4.678, 10.7, 1, 0, 1.28, 10, 0.235, "Stairs")
for i in range(11):
    y = -1.91 + i * 0.261
    box("stone", 0.27, 3.61, y, y + 0.262, -1.78, -0.139 * i, "Detail")
for x in (0.17, 3.62):
    box("iron", x, x + 0.11, -1.91, 1, -1.81, 0)
    line("iron", [(x, -1.91, 0), (x, -1.91, 0.66), (x, 1, -0.8), (x, 1, -1.41)], 0.033)
box("stone", 0, 4.7, 0.96, 16, -1.75, -1.39)
box("shadow", -11, -9, 0, 16, -1.55, 7.62)
box("shadow", -9, 0, 15.51, 16, -1.55, 7.62)
box("charcoal", -11, 0.01, 0, 15.52, 0.766, 1.257)
box("charcoal", -11, -0.03, 0.15, 16, 3.775, 4.49)
box("slate", -11, 0, 0, 0.15, 3.77, 4.49, "Adnox")
window("Upper", -11, 0, 0.043, 4.49, 7.55, 10, "mirror", "glass", (5.68, 7.14))
box("shadow", -11, -0.01, 0.19, 16, 4.49, 7.61)
box("charcoal", 0, 13, 0, 16, 6.25, 7.61)
box("black", 4.64, 13, 2.94, 16, 3.77, 6.27)
box("slate", -11, 0, 0.01, 1, 7.54, 7.81)
lettering("ADNOX", -3.04, -1.54, -0.038, 3.974, 4.256)
lettering("MENS WEAR COMPANY", -2.94, -1.65, -0.035, 3.858, 3.922)
b.ring("Letters", "white", -3.33, 4.127, 0.131, 0.039, -0.064, 0)
line(
    "white",
    [
        (-3.46, -0.039, 4.11),
        (-3.32, -0.039, 3.926),
        (-3.21, -0.039, 4.1),
        (-3.36, -0.039, 4.1),
    ],
    0.022,
)
window("Shop", -9.93, -0.82, 1.46, 1.258, 3.776, 9, "pane", "charcoal", (3.18,))
for x in (-9.9, -5.01, -2.32, -0.71):
    box("charcoal", x, x + 0.371, 1.13, 1.65, 1.257, 3.78)
box("charcoal", -0.48, -0.04, 0.23, 0.68, 1.257, 3.78)
board("Poster", -1.81, -1.27, 0.95, 1.82, 2.45)
rail(-10.8, -1.96, 0, 1.26)
for y in (0.32, 1.06, 2.12, 3.62):
    spots(-10, 0, y, 3.776, 15)
lettering("ADNOX", -9, -5.49, 1.378, 3.237, 3.735)
box("wood", -10, -0.7, 4.11, 4.29, 1.257, 3.78)
for i in range(7):
    x = -9.5 + i * 1.15
    for j in range(4):
        z = 1.44 + j * 0.44
        box("wood", x, x + 1.125, 3.55, 4.11, z, z + 0.038, "Stock")
        box("warm", x, x + 1.125, 3.9, 4, z + 0.04, z + 0.068, "Detail")
        for t in range(5):
            for r in range(4):
                a = x + 0.22 * t
                box(
                    ["cream", "blue", "rust", "black", "iron"][
                        (i + t + j + r // 2) % 5
                    ],
                    a,
                    a + 0.212,
                    3.6,
                    3.96,
                    z + 0.04 + r * 0.062,
                    z + 0.097 + r * 0.062,
                    "Stock",
                )
window("Lower", -10, -0.4, 0.67, -1.4, 0.766, 10, "pane", "black")
box("black", -6.02, -3.72, -0.03, 0.018, 0.756, 1.224, "Big")
lettering("BIG", -5.65, -5.055, -0.052, 0.848, 1.151, "red")
lettering("SALE", -5.02, -4.01, -0.052, 0.848, 1.151)
# Gallery along the left of the passage
M = lambda x, y, z: (-y, x, z)
box("slate", 0, 6.48, -0.018, 0.21, 3.77, 4.49, "Return")
lettering("ADNOX", 1.36, 3.39, -0.055, 3.932, 4.25)
b.mat("ice", 0x9CAFFF, emit=0.72)
b.mat("bronze", 0xFFB566, emit=0.53)
box("mahogany", 6.48, 11.425, -0.021, 0.12, 3.77, 4.49, "Crown")
lettering("CROWN DESIGN", 7.36, 11.18, -0.043, 3.94, 4.232, "ice")
rail(0.1, 10.9, -0.023, 1.258)
window("Gallery", 1.44, 15.5, 0.78, 1.258, 3.773, 10, "pane", "charcoal", (3.04,))
box("mahogany", 4.1, 15.3, 1.88, 2, 1.267, 3.77)
for i in range(7):
    x = 4.17 + i * 1.585
    box("mahogany", x, x + 0.108, 0.598, 0.77, 1.26, 3.77)
    box("warm", x + 0.16, x + 1.43, 1.87, 1.89, 2.82, 2.875, "Detail")
    spots(x, x + 1.56, 0.24, 3.773, 2)
box("iron", 4.45, 4.53, -0.88, 0.66, 3.58, 3.67)
board("SaleReturn", 1.45, 4.4, -0.01, 0.77, 1.254)
box("steel", 4.43, 15.5, -0.01, 0.21, 0.77, 1.254)
window("Lower arcade", 1.63, 15.51, 0.26, -1.45, 0.765, 10, "pane", "iron")
box("cream", 4.14, 15.5, 2, 2.12, -1.48, 0.77)
spots(3, 15, 0.71, 0.766, 11)
M = lambda x, y, z: (x, y, z)
board("Flag", -0.416, 0.424, 4.18, 2.955, 3.469)
box("iron", -0.19, 0.467, 4.48, 4.55, 3.54, 3.62)
box("shadow", 0, 13, 15.54, 16, -1.5, 3.78)
board("Zeiko", -0.19, 2.69, 15.39, 3.67, 4.04)
window("Rear shop", 0, 4.72, 15.3, 1.28, 3.65, 4, "pane", "iron")
box("cream", 0, 4.71, 15.5, 15.53, 1.27, 3.65)
for z in (2.92, 3.41):
    box("warm", 0.1, 3.4, 15.414, 15.456, z, z + 0.056)
rail(0, 4.68, 14.36, 1.28)
box("charcoal", 0, 4.7, 12.19, 15.56, 0.89, 1.28)
box("charcoal", 4.68, 13, 3.35, 16, -1.52, 1.28)
window("Right display", 4.7, 13, 4.91, 1.28, 3.77, 8, "pane", "iron", (3.12,))
box("wood", 4.7, 13, 7.3, 7.5, 1.28, 3.78)
for i in range(11):
    y = 3.42 + i * 0.338
    box("black", 4.68, 13, y, y + 0.16, 3.712, 3.775, "Detail")
    spots(4.68, 13, y + 0.03, 3.712, 7)
for x in (4.69, 6.16, 9.77, 12.59):
    box("black", x, x + 0.25, 3.36, 4.36, 1.28, 3.78)
box("black", 4.66, 13, 2.95, 3.41, 3.77, 4.5)
box("shadow", 4.42, 4.63, 0.74, 15.31, -1.42, 3.77)
# Backlit freestanding totem
box("slate", 4.1, 4.48, 0.51, 0.92, 0, 3.75)
board("Pylon", 3.765, 4.745, 0.466, 2.359, 2.889)
box("charcoal", 3.955, 4.555, 0.466, 0.837, 0.66, 2.36, "Antique")
for i, s in enumerate("ANTIQUE"):
    z = 2.103 - i * 0.231
    lettering(
        s,
        4.229 if s == "I" else 4.144,
        4.28 if s == "I" else 4.365,
        0.448,
        z,
        z + 0.188,
        "cool",
    )
    for x in (3.966, 4.51):
        box("cool", x, x + 0.032, 0.444, 0.469, z - 0.011, z + 0.193, "Detail")
lettering("GOLD & DIAMONDS", 4.04, 4.47, 0.437, 0.586, 0.627, "cool")
box("black", 3.951, 4.55, 0.466, 0.87, 0.54, 0.664)
box("shadow", -11, 0, 0, 16, -1.72, -1.39)
box("shadow", -11, -2, 3.2, 10, -1.39, 0.77)
box("shadow", 0, 4.68, 15.49, 16, 3.77, 6.29)
box("glass", -10.99, -9.93, 1.46, 4.11, 1.25, 3.78)
box("black", -11, -10.93, 0, 16, -1.5, 7.62)
box("charcoal", 12.9, 13, 3.35, 16, 1.28, 3.79)
box("steel", -0.15, 0.233, 4.21, 4.53, 3.455, 3.62)
box("charcoal", -1.64, -1.61, 0.99, 1.47, 2, 2.42)
for i in range(8):
    y = 1.43 + i * 1.72
    box("iron", 0, 4.72, y, y + 0.35, 6.11, 6.27)
for i in range(3):
    line(
        "black",
        [
            (-11, -0.16, 4.43 + i * 0.06),
            (-5, -0.16, 4.51 + i * 0.064),
            (-0.09, -0.16, 4.77 + i * 0.068),
            (0, 0.03, 5.14),
        ],
        0.009,
    )
for x in [5.1, 5.52, 6.74, 7.14, 7.64]:
    box("cream", x, x + 0.28, 5.44, 5.96, 1.28, 2.21)
    box("warm", x, x + 0.16, 5.81, 5.84, 2.3, 3.19)
    box("light", x, x + 0.14, 5.27, 5.4, 3.24, 3.41)
for x in (-4.21, -3.23, -2.27, -1.38):
    box("warm", x, x + 0.56, 2.89, 3.04, -0.57, 0.731)
for y in range(5, 15):
    box("light", -0.99, -0.98, y, y + 0.095, -1.34, 0.74)
    box("warm", -0.85, -0.78, y, y + 0.41, 2.56, 3.14)
box("glass", -0.13, -0.05, 0.69, 1.44, 1.26, 3.77)
box("black", -0.89, -0.1, 1.41, 1.48, 1.26, 3.78)
for key in ["Flag", "Zeiko", "SaleReturn", "Pylon"]:
    shader = b.mats[key].node_tree.nodes["Principled BSDF"]
    b.mats[key].node_tree.links.new(
        shader.inputs["Base Color"].links[0].from_socket,
        shader.inputs["Emission Color"],
    )
    shader.inputs["Emission Strength"].default_value = (
        0.86 if key != "SaleReturn" else 0.31
    )
for key in ["charcoal", "slate", "black", "mahogany", "wood", "tread", "iron", "cream"]:
    shader = b.mats[key].node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = (0.029, 0.028, 0.035, 1)
    shader.inputs["Emission Strength"].default_value = 0.88
M = lambda x, y, z: (-y, x, z)
lettering("ANTIQUE", 8.97, 13.64, -0.066, 0.874, 1.172, "bronze")
M = lambda x, y, z: (x, y, z)
box("slate", 4.56, 4.71, 0.74, 15.49, 3.76, 6.27)
window("Clerestory", 0, 4.41, 13.55, 4.07, 6.21, 7, "glass", "iron", (5.28,))
box("steel", -0.01, 4.67, 13.63, 15.56, 4.03, 4.13)
box("shadow", -0.08, 4.72, 15.51, 15.61, -1.41, 0.94)
for y in [1, 2, 3, 4]:
    line("iron", [(0, y, 4.49), (0, y, 6.23)], 0.033)
for x in [-1.71, -1.38]:
    box("warm", x, x + 0.097, 2.06, 2.19, 2.812, 2.867, "Detail")
for x in (-4.05, -3.09, -2.2):
    box("warm", x, x + 0.58, 3.51, 3.61, 2.82, 2.858, "Detail")
finish()
