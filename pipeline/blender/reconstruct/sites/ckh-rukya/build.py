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
b.mat("pane", 0x9EAFB4, 0.14, alpha=0.245)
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
    b.far.update(
        k for k, m in b.parts if k not in ("Detail", "Stock", "Wear", "Tile laps")
    )
    b.finish(0)


# x=0 at the Mubarak projecting corner. Setharam is across the lane.
b.mat("coffee", 0x523B3E)
b.mat("lemon", 0xD5B95B)


def ribs(a, c, y, l, h, m):
    for i in range(round((h - l) / 0.071)):
        z = l + i * 0.071
        box(m, a, c, y - 0.02, y, z, z + 0.009, "Detail")


def shop(a, c, y, d, h):
    box("shadow", a, c, d, d + 5, 0, h)
    box("stone", a, c, y - 0.7, d, 0, 0.16)
    for x in (a, c - 0.2):
        box("plaster", x, x + 0.2, y, y + 0.36, 0.16, h)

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


# Recessed textile counters: bolts at left, horizontal stacks behind the glass.
b.mat("linen", 0x948575)
b.mat("berry", 0x79323C)
b.mat("indigo", 0x313352)
b.mat("mustard", 0xE8BE53)
b.mat("aqua", 0x208B9D)
cloth = ["linen", "berry", "indigo", "stone", "cream", "wood", "iron"]
for i, (x, m) in enumerate(
    [
        (0.58, "mustard"),
        (1.53, "blue"),
        (2.16, "mustard"),
        (2.95, "black"),
        (4.84, "berry"),
        (5.56, "white"),
        (6.21, "mustard"),
        (7.28, "linen"),
    ]
):
    frock(
        x,
        0.96 if i < 4 else 1.19,
        4,
        1.48 - i % 3 * 0.047,
        m,
        ["cream", "pink", "wood"][i % 3],
        True,
    )
# Upright rolls disappear into shadow at the back.
for i in range(20):
    x = 0.33 + 0.116 * i
    h = random.uniform(1.74, 2.32)
    line(cloth[i % 7], [(x, 3.24, 0.18), (x + 0.096, 3.12, h)], 0.058)
    line("cream", [(x + 0.095, 3.12, h - 0.044), (x + 0.096, 3.12, h + 0.013)], 0.018)
box("wood", 0.38, 3.51, 2.24, 2.73, 0.16, 0.93)
box("linen", 0.34, 3.55, 2.19, 2.76, 0.93, 0.982)
for x in (0.46, 1.21, 2.48, 3.25):
    for i in range(3):
        z = 1.04 + i * 0.49
        box("wood", x, x + 0.739, 2.92, 3.54, z, z + 0.025, "Stock")
        for j in range(7):
            t = z + 0.026 + j * 0.058
            box(
                random.choice(cloth),
                x + 0.02,
                x + random.uniform(0.53, 0.713),
                2.961,
                3.38,
                t,
                t + 0.055,
                "Stock",
            )
for j in range(5):
    box("berry", 2.98, 3.89, 1.69, 2.26, 2.14 + j * 0.082, 2.21 + j * 0.082, "Stock")
box("iron", 2.92, 3.96, 1.63, 2.31, 2.074, 2.14)


# Peoples. Shelved ride-ons with wheel hubs, cabs, windscreens and handlebars.
def car(x, y, z, m):
    box(m, x - 0.32, x + 0.32, y, y + 0.32, z + 0.076, z + 0.189, "Stock")
    box(m, x - 0.179, x + 0.17, y + 0.03, y + 0.31, z + 0.189, z + 0.31, "Stock")
    box(
        "glass", x - 0.145, x + 0.14, y + 0.016, y + 0.04, z + 0.204, z + 0.298, "Stock"
    )
    for u in (-0.211, 0.211):
        b.ring("Stock", "black", x + u, z + 0.078, 0, 0.077, y - 0.051, y + 0.027, 12)
        b.ring("Stock", "steel", x + u, z + 0.078, 0, 0.035, y - 0.061, y - 0.049, 10)
    box("cream", x + 0.283, x + 0.317, y - 0.014, y, z + 0.117, z + 0.169, "Stock")


for j in range(3):
    z = 1.15 + j * 0.516
    box("iron", 4.75, 7.57, 1.84, 2.44, z, z + 0.036)
    for i in range(3):
        x = 5.31 + 0.829 * i
        car(x, 1.927, z + 0.036, ["red", "gold", "blue", "cream", "green"][i + j])
for x in (4.81, 7.47):
    box("iron", x, x + 0.055, 2, 2.35, 0.16, 2.71)
for i in range(2):
    x = 5.24 + i * 0.94
    car(x, 1.426, 0.16, ["pink", "gold"][i])
    line("iron", [(x + 0.19, 1.6, 0.37), (x + 0.24, 1.58, 0.874)], 0.019)
    line("black", [(x + 0.08, 1.58, 0.874), (x + 0.39, 1.58, 0.874)], 0.021)
box("iron", 6.97, 7.71, 1.236, 1.315, 0.16, 2.445)
for j in range(4):
    for i in range(4):
        x = 7.062 + i * 0.164
        z = 1.9 - j * 0.37
        line("steel", [(x, 1.291, z + 0.286), (x, 1.07, z + 0.286)])
        box(
            ["green", "cream", "blue", "pink"][j],
            x - 0.069,
            x + 0.07,
            1.061,
            1.127,
            z,
            z + 0.278,
            "Stock",
        )
        box("white", x - 0.065, x + 0.068, 1.053, 1.061, z + 0.161, z + 0.214, "Detail")

# Long tiled roof and old upstairs rooms
for a, c in [
    (7.93, 11.43),
    (11.43, 14.54),
    (14.54, 17.38),
    (17.38, 19.25),
    (19.25, 22.89),
]:
    shop(a, c, 1.53, 4.5, 3.13)
box("lemon", 7.93, 17.5, 1.51, 9, 3.13, 6.01)
box("plaster", 17.5, 22.9, 3, 9, 3.13, 6.55)
for a in (8.34, 10.45, 12.65, 15.4):
    window("Casement", a, a + 0.75, 1.355, 3.72, 5, 2, "iron")
window("Loft", 18.09, 19.09, 2.84, 4.164, 5.414, 2, "stone", "steel")
for j in range(13):
    box("wood", 17.6 + j * 0.14, 17.65 + j * 0.14, 2.38, 2.45, 3.35, 4.51, "Detail")
box("wood", 17.53, 19.36, 2.37, 2.48, 4.46, 4.53)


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
# Medica window and counter. The neighbouring hardware and grocer bays are open.
box("shadow", 8.12, 11.26, 2.21, 4.5, 0.16, 3.108)
box("white", 11.67, 14.241, 1.92, 2.49, 0.16, 1.029)
box("blue", 11.71, 14.179, 1.894, 1.92, 0.26, 0.57)
window(
    "Pharmacy", 11.69, 14.18, 1.96, 1.03, 2.834, 4, "pane", "steel", (1.52, 2.03, 2.53)
)
for j in range(3):
    z = 1.18 + j * 0.49
    box("stone", 11.78, 14.27, 2.51, 2.97, z, z + 0.034)
    for i in range(12):
        x = 11.81 + i * 0.194
        box("cream", x, x + 0.153, 2.57, 2.81, z + 0.034, z + 0.214, "Stock")
        box(
            ["green", "blue", "red"][i % 3],
            x,
            x + 0.151,
            2.554,
            2.568,
            z + 0.085,
            z + 0.119,
            "Detail",
        )


def pail(x, y, z, r, m):
    turned(
        "Stock",
        m,
        x,
        y,
        [
            (z, r * 0.77),
            (z + 1.64 * r, r),
            (z + 1.76 * r, r * 1.037),
            (z + 1.79 * r, r * 0.929),
            (z + 0.22 * r, 0.69 * r),
            (z + 0.17 * r, 0),
        ],
    )
    line(
        "steel",
        [
            (
                x + r * math.cos(t * 0.314),
                y - r * math.sin(t * 0.314),
                z + r * (1.45 - 0.42 * math.sin(t * 0.314)),
            )
            for t in range(11)
        ],
        0.008,
    )


box("stone", 14.51, 17.38, 0.05, 0.86, 0, 0.16)
for i, (x, y) in enumerate(
    [(14.89, 0.63), (15.47, 0.67), (16.3, 0.46), (16.862, 0.75)]
):
    for j in range([3, 1, 4, 2][i]):
        pail(x, y, 0.16 + j * 0.077, 0.214, ["blue", "indigo", "aqua", "cream"][j])
box("iron", 14.41, 17.43, 0.713, 0.756, 2.91, 2.95)
for j in range(9):
    x = 14.53 + j * 0.341
    line("iron", [(x, 0.734, 2.951), (x, 0.725, 2.71)], 0.014)
    if j % 2 == 0:
        pail(x, 0.722, 2.356, 0.147, ["gold", "blue", "red", "green", "aqua"][j // 2])
    else:
        for i in range(3):
            u = x + i * 0.057
            line(
                ["blue", "green", "rust"][i],
                [(u, 0.723, 1.15 + j * 0.054), (u, 0.723, 2.85)],
                0.027,
            )
            line("cream", [(u, 0.723, 2.834), (u, 0.723, 2.95)], 0.014)
# Open sacks cinched below the rolled lip and a run of dangling sachet strips.
for i, x in enumerate([19.61, 20.04, 20.43, 20.86, 21.37]):
    t = [0.89, 0.65, 0.74, 0.58, 0.67][i]
    y = -0.37 + i % 2 * 0.25
    turned(
        "Stock",
        ["cream", "white", "cream", "berry", "linen"][i],
        x,
        y,
        [
            (0.16, 0.14),
            (0.232, 0.18),
            (t - 0.152, 0.19),
            (t - 0.076, 0.158),
            (t - 0.045, 0.187),
            (t, 0.174),
            (t - 0.01, 0.156),
        ],
    )
    turned(
        "Stock",
        ["stone", "gold", "wood", "cream", "rust"][i],
        x,
        y,
        [(t - 0.015, 0.16), (t + 0.039, 0.083), (t + 0.047, 0)],
    )
    for j in range(7):
        a = j * math.tau / 7
        line(
            "linen",
            [
                (x + r * math.cos(a), y + r * math.sin(a), h)
                for h, r in [(0.2, 0.178), (t - 0.15, 0.194), (t - 0.065, 0.163)]
            ],
            0.006,
        )
for i in range(15):
    x = 19.61 + i * 0.17
    y = 0.482 + random.uniform(-0.05, 0.05)
    line("wood", [(x, y, 2.62), (x, y, 2.28)])
    for j in range(2 + i % 4):
        z = 2.26 - j * 0.142
        m = random.choice(["berry", "cream", "linen", "wood"])
        b.prism(
            "Stock",
            m,
            [
                (x - 0.063, z - 0.14),
                (x + 0.07, z - 0.14),
                (x + 0.052, z - 0.088),
                (x + 0.066, z),
                (x - 0.066, z),
                (x - 0.052, z - 0.076),
            ],
            y,
            y + 0.046,
            True,
        )
        box("cream", x - 0.038, x + 0.038, y - 0.007, y, z - 0.09, z - 0.059, "Detail")
# Exposed grey render around the loft and damp patches below the eaves.
b.mat("damp", 0x81786E, scan="monsoon_concrete", uv=2, tint=0xA19B8C)
for i in range(45):
    x = random.uniform(8.1, 22.51)
    y = 1.495 if x < 17.5 else 2.98
    z = random.uniform(4.7, 5.5)
    r = random.uniform(0.04, 0.25)
    p = [
        (
            x + r * math.cos(j * 0.5236) * random.uniform(0.6, 1.27),
            y,
            z + r * math.sin(j * 0.5236) * random.uniform(0.31, 1.02),
        )
        for j in range(12)
    ]
    face("Wear", "cream" if i % 3 else "plaster", p)
box("damp", 16.24, 17.454, 1.48, 1.505, 4.241, 5.61)
for x in (8.22, 14.42, 19.28):
    line(
        "steel",
        [(x, 1.465, 5.54), (x, 1.465, 3.36), (x, 1.16, 3.11), (x, 1.161, 0.245)],
        0.047,
    )
    for z in (0.73, 1.89, 2.81):
        box("iron", x - 0.072, x + 0.071, 1.094, 1.53, z, z + 0.046, "Detail")
box("iron", 7.82, 8.073, 1.185, 1.37, 1.7, 2.124)
box("steel", 7.842, 8.054, 1.166, 1.19, 1.792, 2.097)
box("black", 7.89, 8.011, 1.151, 1.17, 1.961, 2.044)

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
M = lambda x, y, z: (y, -x, z)
tiles(-8.46, -1.12, -29.65, 2.52, 6.19, 1.11)
M = lambda x, y, z: (x, y, z)
face(
    "Gable",
    "shadow",
    [(-29.65, 1.15, 6.19), (-24.61, 1.15, 6.19), (-27.13, 1.15, 7.30)],
)
line("wood", [(-29.65, 1.09, 6.19), (-27.13, 1.09, 7.30), (-24.61, 1.09, 6.19)], 0.061)
for i in range(7):
    x = -28.54 + i * 0.63
    box("wood", x, x + 0.58, -0.15, 0.88, 0.15, 0.53)
    for j in range(16):
        u = x + j % 4 * 0.135
        v = j // 4 * 0.16
        turned(
            "Stock",
            random.choice(["green", "lemon", "gold"]),
            u + 0.066,
            v + 0.071,
            [(0.53, 0.022), (0.561, 0.067), (0.61, 0.06), (0.64, 0)],
            n=7,
        )

box("iron", -29.72, -21.34, 1.04, 8.54, 4.97, 5.54)
box("shadow", -28.95, -21.36, 0.06, 8.51, 2.56, 3.22)
box("plaster", -29, -28.59, 4, 4.33, 3.5, 5)
box("wood", -29.32, -21.74, 1.2, 8.5, 5.77, 6)
face(
    "Tiles",
    "terracotta",
    [
        (-27.13, 1.12, 7.30),
        (-24.61, 1.12, 6.19),
        (-24.61, 8.46, 6.19),
        (-27.13, 8.46, 7.30),
    ],
)
box("wood", -24.61, -21.5, 1.17, 8.47, 5.96, 6.1)
M = lambda x, y, z: (y, -x, z)
window("Produce", -8.4, -2.1, -28.26, 0.28, 2.51, 5, "black", "iron")
box("red", -6.7, -1.4, -28.68, -28.48, 2.05, 2.46)
box("wood", -6.7, -1.4, -28.481, -28.24, 2.05, 2.465)
for x in (-6.49, -4.15, -1.875):
    box("red", x, x + 0.097, -28.51, -28.232, 0.14, 2.31)
box("red", -4.113, -2.12, -28.8, -28.7, 1.28, 2.04)
box("cream", -3.98, -2.22, -28.809, -28.8, 1.32, 1.98)
for j in range(8):
    x = -3.86 + (j % 4) * 0.37
    z = 1.47 + (j // 4) * 0.287
    face(
        "Detail",
        ["berry", "gold", "green", "rust"][j % 4],
        [
            (x + 0.14 * math.cos(t * 0.524), -28.82, z + 0.131 * math.sin(t * 0.524))
            for t in range(12)
        ],
    )
lettering("JUICE", -4.884, -4.124, -28.701, 2.135, 2.338, "cream")
for i in range(8):
    x = -6.5 + 0.59 * i
    box("red", x, x + 0.53, -28.76, -28.45, 0.14, 1.24, "Stock")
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
for i, m in enumerate(["blue", "berry", "aqua"]):
    frock(-3.61 + i * 0.796, 0.58, 4.02, 1.41, m, "cream", True)
window("Lane", -4, -1.76, 0.35, 0.21, 2.74, 3, "glass", "iron")
M = lambda x, y, z: (x, y, z)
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

for i in range(4):
    x = -28.48 + i * 1.73
    box("iron", x, x + 0.08, 0.4, 0.5, 0.16, 2.5)
window("Produce recess", -28.47, -21.68, 1.87, 0.19, 2.56, 6, "glass", "black", (1.97,))
# Lane-side upper walk. The far rail is still visible at approximately y=17.
# The slope is a fit to the projected line of the verandah, not a surveyed grade.
box("plaster", 0, 7.94, 9, 17.46, 0, 7.77)
box("plaster", 0, 7.93, 4.12, 9, 6.89, 7.78)
M = lambda x, y, z: (y, -x, z + 0.79 + 0.032 * (-x - 4.1))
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
    window("Lane retail", a, a + 2.83, -0.11, 0.18, 3.22, 3, "glass", "iron")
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
box("iron", 0, 4.3, 0.21, 0.23, 4.004, 4.086)
# Wall brackets, power leads and low tiled threshold on the lane
M = lambda x, y, z: (y, -x, z)
for x in (-7.15, -5.8, -4.25):
    line("iron", [(x, 0, 4.22), (x, -0.48, 4.22), (x, 0, 3.91)], 0.024)
    line("iron", [(x, -0.421, 4.22), (x, -0.362, 5.69)], 0.011)
for z in [4.03, 4.16, 4.24]:
    line(
        "black",
        [
            (-10, -0.31, z + 0.48),
            (-7.15, -0.411, z),
            (-6.33, -0.41, z - 0.21),
            (-5.8, -0.408, z),
            (-4.25, -0.41, z - 0.04),
            (-3.71, -0.11, z - 0.38),
        ],
        0.013,
    )
line("steel", [(-4.19, -0.19, 0.17), (-4.19, -0.19, 5.89), (-4.19, -0.5, 6.21)], 0.049)
box("damp", -17.44, -4.01, -0.38, 0.12, 0.02, 0.173)
M = lambda x, y, z: (x, y, z)
for i in range(4):
    line(
        "iron",
        [
            (0, 0.14, 5.79 + i * 0.052),
            (3.85, 0.12, 5.52 + i * 0.046),
            (7.94, 0.16, 5.44 + i * 0.05),
        ],
        0.011,
    )
for x in (0, 7.94):
    line("iron", [(x, 0.16, 5.42), (x, 0.14, 6.17), (x, 0.46, 6.17)], 0.026)
box("plaster", -28.483, -28.34, 2.01, 8.25, 3.48, 4.99)
M = lambda x, y, z: (y, -x, z)
window("Return glass", -7.94, -2.03, -28.755, 3.49, 4.98, 5, "glass", "iron")
M = lambda x, y, z: (x, y, z)
for i in range(22):
    x = i * 0.359
    box("stone" if i % 2 else "cream", x, x + 0.354, 0.33, 0.7, 0, 0.14, "Detail")
box("stone", 2.1, 4.05, -0.12, 0.42, 0, 0.079)
finish()
