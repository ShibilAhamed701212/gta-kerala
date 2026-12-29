"""Local metres, street facing down the negative Y axis."""

import sys
from pathlib import Path
from math import sin, cos, pi

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parents[1]))
from arch import Building, json

name = folder.name
b = Building(name, json.loads((folder / "site.json").read_text())["title"], name)
B, T, F = b.box, b.tube, b.face
for m, c in dict(
    white=0xEEEEF0,
    black=0x161923,
    iron=0x30363D,
    steel=0x989FA0,
    gray=0x767E83,
    cream=0xE1CDA6,
    wood=0x986045,
    green=0x43702E,
    leaf=0x739340,
    dark=0x233419,
    red=0xB33D40,
    blue=0x303D56,
    gold=0xD9A04A,
).items():
    b.mat(m, c, 0.36 if m == "steel" else 0.63)
b.mat("plaster", 0xC5C0B9, scan="cream_weathered", uv=5)
b.mat("lamp", 0xFFF4DA, emit=2)
b.mat("clear", 0x619399, 0.13, alpha=0.22)


def printface(c, m, p):
    if m not in b.mats:
        b.sign(m, f"sign_{name}_{m}.png")
    F(c, m, p, [(0, 0), (1, 0), (1, 1), (0, 1)])


def board(c, m, l, r, y, z, h):
    printface(c, m, [(l, y, z), (r, y, z), (r, y, h), (l, y, h)])


def loft(c, m, rows, n=12):
    # Rings of varying radii and centre, connected in order from bottom up
    prev = None
    for x, y, z, w, d in rows:
        ring = [
            (x + w * cos(i * 2 * pi / n), y + d * sin(i * 2 * pi / n), z)
            for i in range(n)
        ]
        if prev:
            for i in range(n):
                F(c, m, [prev[i - 1], prev[i], ring[i], ring[i - 1]])
        else:
            F(c, m, ring[::-1])
        prev = ring
    F(c, m, prev)


import bpy, random
from arch import TEX

face = F
b.mat("brick", 0xB6634E, scan="red_brickface", uv=2)
b.mat("stone", 0x948775, scan="monsoon_concrete", uv=3)
b.mat("chalk", 0xCDDDD4, scan="white_plaster", uv=3)
b.mat("tarp", 0x0646AA)
b.mat("drum", 0x0662B3)
b.mat("turquoise", 0x309EA3)
b.mat("palm", 0x499047)
b.mat("pink", 0x912747)
b.mat("orange", 0xCE6720)
b.mat("blackout", 0x110E12)
b.mat("cocoa", 0x553935)
b.mat("bone", 0xEADACE, scan="cream_weathered", uv=7)
b.mat("smoke", 0x454248, 0.24)
b.mat("navy", 0x212E45)
b.far.update(
    [
        "Walls",
        "Upper",
        "Lower",
        "Glass",
        "Windows",
        "Name",
        "Sign",
        "AC",
        "Canopy",
        "Fence",
        "Generator",
        "Notices",
    ]
)


def box(m, x, X, y, Y, z, Z, c="Walls"):
    B(c, m, x, X, y, Y, z, Z)


box("bone", -21.8, 0, 0, 10.7, 0, 8.24)
box("plaster", -21.8, 0, -0.025, 10.72, 8.19, 8.26)
box("cocoa", -21.82, 0.94, -0.98, 0.01, 5.51, 6.2, "Upper")
box("bone", -21.8, 0.9, -0.92, 0, 5.49, 5.54)
box("cocoa", -21.8, -0.15, -1, 0.03, 2.16, 3.13, "Lower")
b.text(
    "Name",
    "iron",
    "Life Insurance Corporation of India",
    -6.45,
    -0.67,
    7.54,
    7.81,
    -0.044,
    0.04,
    "LiberationSerif-Bold.ttf",
)
for i in range(14):
    r = -0.566 - 1.037 * (1.25 * i + 0.47 * (i // 3))
    for z in [0.76, 4.46]:
        if z < 1 and i in [3, 4, 5]:
            continue
        c = "Glass" if i < 3 and z > 4 else "Windows"
        box("iron", r - 1.04, r, -0.07, 0, z, z + 1.5, c)
        for k in range(2):
            x = r - 1.0 + 0.5 * k
            box("smoke", x, x + 0.46, -0.079, -0.06, z + 0.04, z + 1.46, c)
            for j in range(16):
                box(
                    "iron",
                    x,
                    x + 0.46,
                    -0.086,
                    -0.08,
                    z + 0.068 + j * 0.088,
                    z + 0.076 + j * 0.088,
                    "Louvres",
                )
        box("black", r - 1.04, r, -0.096, -0.07, z + 0.93, z + 0.97, "Frame")
box("black", -8.55, -6.16, -0.1, 0, 0.1, 2.22)
for x in [-8.49, -7.36, -6.21]:
    box("steel", x, x + 0.046, -0.15, -0.1, 0.14, 2.27)
for i in range(3):
    box("stone", -8.7, -6, -1.21 + i * 0.34, 0.01, i * 0.08, (i + 1) * 0.08)
# External condenser and service conduits
box("plaster", -3.88, -2.87, -0.42, 0, 3.47, 4.24, "AC")
box("black", -3.76, -3, -0.42, 0, 3.4, 3.48)
b.ring("AC", "iron", -3.5, 3.84, 0.002, 0.28, -0.45, -0.42)
for i in range(6):
    b.ring("Mesh", "gray", -3.5, 3.84, 0.063 + i * 0.041, 0.007, -0.46, -0.45)
b.ring("AC", "cream", -3.5, 3.84, 0.001, 0.074, -0.47, -0.46)
for i in range(24):
    a = i * pi / 12
    T(
        "Mesh",
        "gray",
        [(-3.5, -0.46, 3.84), (-3.5 + 0.28 * sin(a), -0.46, 3.84 + 0.28 * cos(a))],
        0.004,
        4,
    )
T(
    "Lines",
    "gray",
    [(-20, -0.1, 3.74), (-3.4, -0.1, 3.74), (-0.4, -0.1, 3.74), (-0.14, -0.1, 3.24)],
    0.013,
)
T(
    "Lines",
    "plaster",
    [(-3.1, -0.25, 3.6), (-2.96, -0.22, 3.21), (-2.96, -1.05, 3.14), (-3, -1.06, 2.16)],
    0.026,
)
# Corrugated generator shelter
for i in range(54):
    x = -8.47 + i * 0.08
    for dx, dz in [(0, 0.04), (0.04, -0.04)]:
        l = x + dx
        h = 2.78 + (0.04 if dx else 0)
        F(
            "Canopy",
            "stone",
            [
                (l, -3, h),
                (l + 0.04, -3, h + dz),
                (l + 0.04, -1, h + 0.43 + dz),
                (l, -1, h + 0.43),
            ],
        )
for x in [-7.62, -4.63]:
    T("Posts", "iron", [(x, -2.68, 0), (x, -2.68, 2.79), (x, -1, 3.11)], 0.037)
box("iron", -7.99, -4.65, -2.74, -2.62, 2.71, 2.81, "Canopy")
box("stone", -7.96, -4.78, -2.45, -1, 0.04, 0.28, "Plinth")
box("wood", -7.56, -4.91, -2.49, -1, 0.28, 1.68, "Generator")
for i in range(4):
    x = -7.29 + i * 0.5
    box("steel", x, x + 0.49, -2.53, -2.48, 0.37, 1.64, "Generator")
    box("iron", x + 0.4, x + 0.53, -2.56, -2.51, 0.85, 0.98, "Details")
T("Details", "wood", [(-7.48, -1.62, 1.78), (-6.13, -1.62, 1.78)], 0.12)
# Roadside emblem angled back toward gate
p = (-1.11, -3.04)
q = (2.35, -1.18)
printface("Sign", "logo", [(*p, 1.82), (*q, 1.82), (*q, 4.13), (*p, 4.13)])
for x, y in [p, q]:
    box("steel", x - 0.06, x + 0.06, y, y + 0.18, 0, 4.14, "Posts")
for z in [1.82, 4.13]:
    T("Sign", "navy", [(*p, z), (*q, z)], 0.032)
for l, r in [(-21.8, -1.22), (1.6, 2.68)]:
    box("gold", l, r, -3.76, -3.48, -0.45, 0.11, "Fence")
    box("stone", l, r, -3.81, -3.42, 0.07, 0.14, "Fence")
    for z in [0.22, 1.6]:
        box("navy", l, r, -3.68, -3.64, z, z + 0.021, "Fence")
    for i in range(int((r - l) / 0.115)):
        x = l + 0.115 * i
        box(
            "navy",
            x,
            x + (0.054 if i % 14 == 0 else 0.013),
            -3.69,
            -3.64,
            0.12,
            1.66,
            "Bars",
        )
for l, r in [(-9.38, -6.46), (-4.93, -2.4), (-1.48, -0.34)]:
    box("plaster", l, r, -3.75, -3.68, 1.22, 1.61, "Notices")
    if l < -6:
        board("Notices", "notice", l, r, -3.76, 1.22, 1.61)
# Planting inside the fence
for i in range(130):
    x = random.uniform(-11, -2)
    y = random.uniform(-3.4, -2.8)
    h = random.uniform(0.14, 0.37) if x > -8.7 else random.uniform(0.7, 3)
    T("Shrubs", "dark", [(x, y, 0), (x, y, h)], 0.013, 4)
    for j in range(10):
        a = j * 2.4
        u = 0.19 * cos(a)
        v = 0.19 * sin(a)
        z = h * (1 - j * 0.065)
        F(
            "Shrubs",
            random.choice(["green", "dark", "leaf"]),
            [
                (x, y, z),
                (x + u - v * 0.4, y + v + u * 0.4, z + 0.08),
                (x + u * 1.65, y + v * 1.65, z - 0.05),
                (x + u + v * 0.4, y + v - u * 0.4, z + 0.11),
            ],
        )
box("stone", -21.8, 2.65, -3.47, 0, -0.29, 0)
box("gold", -0.98, 0.81, -3.75, -3.45, 0, 0.64, "Fence")
for x in [-1.2, 0.84]:
    box("gold", x, x + 0.18, -3.75, -3.46, 0, 1.14, "Fence")
for x in [-1.1, -0.39]:
    box("navy", x, x + 0.04, -3.7, -3.66, 0.64, 1.32, "Fence")
T("Lines", "plaster", [(-0.38, -0.09, 6.98), (-0.38, -0.09, 3.03)], 0.035)
box("smoke", -6, -4.89, -0.09, 0, 0.69, 2.21, "Windows")
for x in [-3.99, -2.7, -1.38, -10.15]:
    box("gray", x, x + 0.41, -0.09, -0.08, 4.53, 5.18, "Reflections")
    for k in range(10):
        box(
            "iron",
            x,
            x + 0.41,
            -0.098,
            -0.09,
            4.55 + k * 0.06,
            4.574 + k * 0.06,
            "Reflections",
        )
for z in [5.54, 5.96, 2.19, 2.34]:
    box(
        "wood",
        -21.8,
        0.94 if z > 4 else -0.15,
        -1.014 if z < 4 else -0.99,
        -0.97,
        z,
        z + 0.014,
        "Seams",
    )
T("Lines", "iron", [(-1.2, -2, 0), (-1.2, -2, 5.1)], 0.03)
F(
    "Flag",
    "red",
    [(-1.2, -2, 5.1), (-1.08, -2, 5), (-1.14, -1.96, 4.05), (-1.25, -2, 4.36)],
)
b.finish(0)
