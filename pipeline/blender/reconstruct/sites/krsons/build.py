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


def box(m, x, X, y, Y, z, Z, c="Shell"):
    B(c, m, x, X, y, Y, z, Z)


# Use the shared roof tile scan on a continuous underlayer; chipped ridges and laps catch the light.
roof = b.mat("terracotta", 0x754936, uv=2.4)
nodes = roof.node_tree.nodes
links = roof.node_tree.links
shader = nodes["Principled BSDF"]
for suffix, socket in [
    ("Color", "Base Color"),
    ("NormalGL", "Normal"),
    ("Roughness", "Roughness"),
]:
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(
        str(TEX / "roof" / ("RoofingTiles013A_" + suffix + ".jpg"))
    )
    if suffix != "Color":
        tex.image.colorspace_settings.name = "Non-Color"
    out = tex.outputs[0]
    if suffix == "NormalGL":
        bump = nodes.new("ShaderNodeNormalMap")
        links.new(out, bump.inputs["Color"])
        out = bump.outputs[0]
    links.new(out, shader.inputs[socket])


def tiles(a, c, y, d, z, h):
    n = round((c - a) / 0.199)
    rows = round(d / 0.291)
    face(
        "Tiles",
        "terracotta",
        [
            (a, y, z - 0.015),
            (c, y, z - 0.015),
            (c, y + d, z + h - 0.015),
            (a, y + d, z + h - 0.015),
        ],
    )
    for i in range(n):
        x = a + (c - a) * i / n
        w = (c - a) / n
        start = random.uniform(-0.072, 0.039)
        for j in range(rows):
            v = j / rows
            end = (j + 1) / rows

            def strip(t, lift, rag):
                return [
                    (x + w * u, y + d * t + rag, z + h * t + lift + rise)
                    for u, rise in [(0, 0), (0.19, 0.038), (0.41, 0.021), (1, 0)]
                ]

            lo = strip(v, 0.038, start if not j else -0.027)
            hi = strip(end, 0, 0)
            for idx in range(3):
                face(
                    "Tile laps",
                    "terracotta",
                    [lo[idx], lo[idx + 1], hi[idx + 1], hi[idx]],
                )
                face(
                    "Tile laps",
                    "wood",
                    [(u, v, r - 0.035) for u, v, r in lo[idx : idx + 2]]
                    + [lo[idx + 1], lo[idx]],
                )
    box("wood", a, c, y + 0.072, y + 0.76, z - 0.14, z)
    for i in range(round((c - a) / 0.54)):
        x = a + i * 0.54
        box("wood", x, x + 0.067, y + 0.039, y + 1.2, z - 0.211, z - 0.134, "Detail")


def pot(c, m, x, y, z, r, h):
    loft(
        c,
        m,
        [
            (x, y, z, r * 0.78, r * 0.78),
            (x, y, z + 0.1 * h, r * 0.89, r * 0.89),
            (x, y, z + 0.81 * h, r, r),
            (x, y, z + 0.94 * h, 0.88 * r, 0.88 * r),
            (x, y, z + h, r * 0.83, r * 0.83),
        ],
        10,
    )


def sheet(c, m, l, r, y, Y, z, h, n):
    for i in range(n):
        x = l + (r - l) * i / n
        X = x + (r - l) / n
        F(c, m, [(x, y, z), (X, y, z), (X, Y, h), (x, Y, h)])
        T("Ribs", m, [(x, y, z), (x, Y, h)], 0.018, 5)


def shutter(c, m, l, r, y, z, h):
    B(c, m, l, r, y, y + 0.06, z, h)
    for i in range(round((h - z) / 0.063)):
        B(
            "Shutter ribs",
            m,
            l,
            r,
            y - 0.023,
            y + 0.01,
            z + i * 0.063,
            z + i * 0.063 + 0.034,
        )


def cloth(c, m, x, X, y, z, h, drop):
    def p(i, j):
        t = i / 27
        return (
            x + (X - x) * t,
            y + 0.046 * sin(i * 2.3 + j * 0.23) + 0.055 * sin(j * 1.3 + i * 0.25),
            z + (h - z - drop * sin(pi * t)) * j / 9 + 0.021 * sin(i * 0.87 + j),
        )

    for i in range(27):
        for j in range(9):
            F(c, m, [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)])


# Dimensions from the common Madeena, Thahira and Suit Well signs
v = json.load(open(folder / "cameras.json"))["dims"]
# Upper board depth is underconstrained. Reproject the visible corners in w124 at y=.22 below the eave.
v.update(swl=12.05, swr=15.48, sy=0.22, swb=3.19, swt=3.82)
random.seed(39)
choice = random.choice
for k, h in dict(
    ochre=0xD3A140,
    lime=0x8CAA40,
    fruit=0xA4B549,
    melon=0x387146,
    tray=0x376046,
    ruby=0xA73222,
    clay=0x986E53,
    sun=0xFFC417,
    teal=0x147672,
).items():
    b.mat(k, h)
kr, md, th, tr, end = [v[x] for x in ("kr", "md", "th", "tr", "key")]


def panel(c, key, l, r, y, z, h):
    B(c, "iron", l, r, y + 0.013, y + 0.11, z, h)
    board(c, key, l, r, y, z, h)
    for x in (l + 0.15, r - 0.15):
        box(
            "iron",
            x,
            x + 0.04,
            y + 0.09,
            max(0.34, y + 0.23),
            z + 0.04,
            z + 0.12,
            "Saddles",
        )


panel("KR", "kr", 0, kr, 0, v["low"], v["high"])
panel("Madeena", "med", kr, md, v["my"], v["ml"], v["mh"])
panel("Thahira", "th", th, tr, v["ty"], v["tl"], v["tt"])
panel("Suit", "suit", v["swl"], v["swr"], v["sy"], v["swb"], v["swt"])
panel("Keyem", "key", tr, end, v["ky"], v["kl"], v["kt"])
panel("AR", "ar", md, th - 0.08, -0.16, 1.92, 2.46)
b.text(
    "Letters",
    "sun",
    "K R & SONS",
    kr * 0.19,
    kr * 0.92,
    v["low"] + 0.63,
    v["high"] - 0.14,
    -0.004,
    0.052,
    "Arial Black.ttf",
)
b.text(
    "Letters",
    "teal",
    "VEGETABLE & FRUITS MERCHANT",
    kr * 0.18,
    kr * 0.94,
    v["low"] + 0.28,
    v["low"] + 0.47,
    -0.002,
    0.022,
    "Arial Black.ttf",
)
box("stone", -0.3, 21.7, -0.35, 8, -0.13, 0.12)
box("blackout", -0.25, 21.6, 3.8, 8, 0.12, 3.2)
box("plaster", -0.36, -0.19, 0.63, 8, 0.12, 3.92)
box("plaster", 21.58, 21.73, 0.62, 8, 0.12, 3.12)
for i, x in enumerate([-0.12, kr, md, th, tr, end, 21.57]):
    box("wood", x - 0.087, x + 0.087, 0.4, 4, 0.12, 2.92)
    box("stone", x - 0.101, x + 0.101, 0.37, 0.72, 0.12, 0.47)
    box("iron", x - 0.092, x + 0.092, 0.33, 0.37, 0.47, 2.9)
# Flaking limewash, band of yellow and the clerestory at Suit Well.
b.mat("yellow", 0xE7B634)
box("ochre", -0.22, kr, 0.51, 7.9, 2.82, 3.94)
box("chalk", kr, 11.53, 0.53, 7.9, 2.82, 3.94)
box("yellow", 11.53, v["end"], max(v["sy"] + 0.16, 0.56), 7.9, 2.82, 3.94)
box("wood", -0.29, v["end"], 0.55, 7.96, 3.93, 4.16)
for x in [10.86, 16.68]:
    box("wood", x - 0.29, x + 0.28, 0.39, 0.57, 3.02, 3.71, "Frame")
    for u in range(3):
        box(
            "blue",
            x - 0.234 + u * 0.165,
            x - 0.09 + u * 0.165,
            0.38,
            0.39,
            3.1,
            3.58,
            "Frame",
        )
for i in range(114):
    x = random.uniform(-0.22, 17.52)
    y = 0.501 if x < kr else 0.516 if x < 11.53 else max(0.555, v["sy"] + 0.15)
    z = random.uniform(3.1, 3.87)
    F(
        "Wear",
        choice(["clay", "stone", "cream"]),
        [
            (x, y, z),
            (x + 0.035, y, z - 0.075),
            (x + random.uniform(0.06, 0.24), y, z + 0.04),
            (x + 0.08, y, z + 0.06),
        ],
    )
tiles(-0.51, v["end"], -0.65, 4.34, v["eave"] + 0.18, 1.70)
F(
    "Tiles",
    "terracotta",
    [
        (-0.51, 3.69, v["eave"] + 1.88),
        (v["end"], 3.69, v["eave"] + 1.88),
        (v["end"], 8.24, v["eave"]),
        (-0.51, 8.24, v["eave"]),
    ],
)
for x in [-0.45, v["end"]]:
    F(
        "Shell",
        "ochre",
        [(x, -0.61, v["eave"]), (x, 3.69, v["eave"] + 1.78), (x, 8.17, v["eave"])],
    )
T(
    "Ridge",
    "wood",
    [(-0.51, 3.69, v["eave"] + 1.90), (v["end"], 3.69, v["eave"] + 1.90)],
    0.1,
)
sheet("Zinc", "steel", md, th-.03, -.55, 1, 2.69, 2.95, 19)
sheet("Zinc", "steel", th-.03, tr+.03, .21, 1, 2.69, 2.95, 30)
sheet("Zinc", "steel", tr+.03, 21.63, -.7, 1, 2.69, 2.95, 65)
box("stone", v["end"], 21.7, 0.67, 8, 2.81, 3.09)
for x in (0.35, 2.75, 4.9, 8, 13.1, 16.45, 19.2):
    box("lamp", x, x + 0.88, 0.59, 0.69, 2.11, 2.14, "Striplight")
    T(
        "Cables",
        "iron",
        [(x, 0.86, 2.3), (x + 0.2, 0.81, 2.03), (x + 0.8, 0.81, 2.17)],
        0.01,
    )


# The fruit stall has overlapping crates, small pyramids of fruit and sachets.
def crate(x, y, z, m):
    B("Crates", m, x, x + 0.54, y, y + 0.4, z, z + 0.25)
    for i in range(3):
        B(
            "Vents",
            "iron",
            x + 0.04,
            x + 0.5,
            y - 0.01,
            y,
            z + 0.048 + i * 0.064,
            z + 0.074 + i * 0.064,
        )


for i in range(11):
    x = 0.12 + i * 0.594
    m = choice(["tray", "blue", "tray", "palm", "ruby", "iron"])
    for z in [0.12, 0.376]:
        crate(x, 0.21, z, m)
    for u in range(3):
        for t in range(3):
            for h in range(choice([1, 2, 2]) if t > 0 and u else 1):
                r = random.uniform(0.062, 0.093)
                a = x + 0.079 + u * 0.177 - h * 0.06
                y = 0.26 + t * 0.15 - h * 0.05
                z = 0.61 + h * 0.114 + random.uniform(0, 0.03)
                loft(
                    "Fruit",
                    choice(
                        [
                            ["fruit", "lime"],
                            ["orange", "gold"],
                            ["melon", "green"],
                            ["lime", "fruit"],
                        ][i % 4]
                    ),
                    [
                        (a, y, z, 0.47 * r, 0.47 * r),
                        (a, y, z + r, r, r),
                        (a, y, z + 1.7 * r, 0.42 * r, 0.42 * r),
                    ],
                    7,
                )
for i in range(24):
    x = 0.52 + i * 0.247
    for h in range(choice([3, 5, 7])):
        B(
            "Packets",
            choice(["gold", "red", "green", "cream", "wood"]),
            x,
            x + 0.121,
            0.87,
            0.922,
            2.27 - h * 0.112,
            2.372 - h * 0.112,
        )
        B(
            "Seals",
            "white",
            x + 0.012,
            x + 0.11,
            0.86,
            0.87,
            2.31 - h * 0.112,
            2.329 - h * 0.112,
        )
for x in (0.53, 4.55):
    for t in (x, x + 1.34):
        B("Bins", "wood", t, t + 0.041, 1.15, 1.67, 0.12, 1.99)
    B("Bins", "iron", x, x + 1.37, 1.665, 1.7, 0.12, 1.99)
    for z in (0.59, 1.11, 1.63):
        B("Bins", "wood", x, x + 1.37, 1.15, 1.69, z, z + 0.05)
        for i in range(7):
            pot(
                "Bins",
                "ruby" if x < 1 else "green",
                x + 0.101 + i * 0.183,
                1.3,
                z + 0.05,
                0.082,
                0.165,
            )
# Madeena counter, recessed pharmacy wall at Thahira
for l, r in [(kr, md), (th, tr)]:
    B("Counter", "teal", l + 0.1, r - 0.1, 0.39, 0.91, 0.12, 0.91)
    B("Counter", "steel", l + 0.05, r - 0.05, 0.34, 0.97, 0.91, 0.97)
    B("Counter", "clear", l + 0.13, r - 0.13, 0.31, 0.32, 0.56, 0.9)
    for x in (l + 0.2, r - 0.19):
        T("Jamb", "steel", [(x, 0.39, 0.12), (x, 0.39, 2.21)], 0.03)
    for t in (l + 0.14, r - 0.15):
        B("Medicine", "steel", t, t + 0.035, 1.83, 2.25, 0.14, 2.44)
    for row in range(5):
        z = 0.83 + row * 0.28
        B("Medicine", "steel", l + 0.14, r - 0.13, 1.82, 2.25, z, z + 0.023)
        for i in range(13):
            x = l + 0.19 + i * 0.197
            B(
                "Medicine",
                choice(["cream", "white", "blue", "leaf", "white"]),
                x,
                x + 0.154,
                1.9,
                2.03,
                z + 0.024,
                z + random.uniform(0.14, 0.27),
            )
    for k in range(9):
        x = l + 0.23 + 0.284 * k
        pot("Medicine", choice(["cream", "teal", "red"]), x, 0.53, 0.98, 0.062, 0.162)
for i in range(4):
    for h in range(5):
        pot(
            "Canisters",
            choice(["blue", "wood", "gold", "steel"]),
            md + 0.29 + i * 0.35,
            0.31,
            0.14 + 0.277 * h,
            0.142,
            0.272,
        )
for i in range(4):
    crate(th - 0.67 + i * 0.62, 0.04, 0.12, "ruby" if i % 2 else "tray")
# Hanging plastic wares, nested stainless cookware and fans at the cut edge
for i in range(9):
    x = tr + 0.18 + i * 0.323
    y = -0.28
    T("Hooks", "iron", [(x, y, 2.35), (x, y, 1.99)], 0.012)
    if i % 2:
        pot("Plastic", choice(["orange", "drum", "teal"]), x, y, 1.72, 0.14, 0.303)
        b.ring("Hooks", "steel", x, 2, 0.11, 0.011, y, y + 0.023, 15)
    else:
        cloth(
            "Plastic",
            choice(["blue", "drum", "turquoise"]),
            x - 0.12,
            x + 0.115,
            y,
            1.51,
            2.05,
            0.082,
        )
    for h in range(3 + i % 3):
        pot("Pans", "steel", x, 0.12, 0.14 + 0.153 * h, 0.147, 0.201)
for x in [end + 0.44, end + 1.42, end + 2.43]:
    B("Fans", "iron", x - 0.23, x + 0.23, 0.36, 0.86, 0.15, 0.21)
    T("Fans", "steel", [(x, 0.6, 0.19), (x, 0.6, 1.27)], 0.034)
    for r in (0.16, 0.29, 0.37):
        b.ring("Fans", "steel", x, 1.26, r, 0.012, 0.415, 0.49, 24)
    for i in range(10):
        t = i * pi / 5
        T(
            "Fans",
            "white",
            [(x, 0.38, 1.26), (x + 0.37 * cos(t), 0.42, 1.26 + 0.37 * sin(t))],
            0.011,
            5,
        )
        if i % 2 == 0:
            F(
                "Fans",
                "cream",
                [
                    (x, 0.51, 1.26),
                    (x + 0.29 * cos(t), 0.51, 1.26 + 0.29 * sin(t)),
                    (x + 0.28 * cos(t + 0.68), 0.51, 1.26 + 0.28 * sin(t + 0.68)),
                ],
            )
# Painted fascia behind the raised letters, narrow surviving painted lettering under the eaves
panel("Painted", "old", 0.65, 5.32, 0.31, 3.39, 3.75)
panel("Counter front", "counter", kr + 0.16, md - 0.16, 0.30, 0.34, 0.73)
for x in [kr + 0.23, kr + 0.79, md - 0.61]:
    crate(x, -0.15, 0.13, "blue")
    for i in range(4):
        pot("Medicine", "cream", x + 0.081 + i * 0.124, 0.04, 0.39, 0.048, 0.158)
for x in [kr - 0.11, md - 0.06, th - 0.067, tr - 0.045, end]:
    T("Posts", "steel", [(x, -0.17, 0.12), (x, -0.17, 2.73)], 0.043)
# The A.R. board leans down to the left below small faded windows
for i in range(5):
    x = md + 0.16 + i * 0.29
    for z in (1.51, 1.78):
        pot("Tins", choice(["steel", "gold", "green"]), x, 0.55, z, 0.126, 0.246)
for z in (1.45, 1.725):
    B("Tins", "wood", md + 0.08, th - 0.14, 0.26, 0.73, z, z + 0.056)
for x in (md + 0.09, th - 0.18):
    B("Tins", "steel", x, x + 0.031, 0.27, 0.71, 0.12, 2.03)
for x in (tr + 0.19, end - 0.19, end + 1.84):
    T("Supports", "iron", [(x, 0.01, 0.12), (x, 0.01, 2.77), (x, -0.69, 2.77)], 0.026)
for i in range(4):
    x = tr + 0.28 + i * 0.515
    pot("Pans", "steel", x, 0.85, 0.13, 0.23, 0.64)
    for z in (0.79, 1, 1.21):
        pot("Pans", choice(["steel", "wood", "blue"]), x, 0.83, z, 0.157, 0.174)
for i in range(5):
    crate(end + 0.09 + i * 0.603, -0.03, 0.12, "wood" if i % 2 else "ruby")
panel("Tailor", "tailor", 18.24, 19.19, -0.63, 1.95, 2.52)
b.far.update(
    [
        "Shell",
        "Tiles",
        "KR",
        "Madeena",
        "Thahira",
        "Suit",
        "Keyem",
        "AR",
        "Counter",
        "Zinc",
        "Crates",
        "Frame",
    ]
)
b.finish(0)
