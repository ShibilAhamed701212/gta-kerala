import os, sys

sys.path.insert(0, os.getcwd())
import mesh
from mesh import *


def letters(text, x, y, z, w, h, c, bold=False):
    old = mesh.group
    mesh.group = "signs"
    cu = bpy.data.curves.new("type", "FONT")
    cu.body = text
    cu.extrude = 0.012
    cu.resolution_u = 2 if mesh.F else 5
    cu.font = bpy.data.fonts.load(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans"
        + ("-Bold" if bold else "")
        + ".ttf"
    )
    ob = bpy.data.objects.new("temp", cu)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.to_mesh()
    a, b, _ = map(min, zip(*(v.co for v in me.vertices)))
    u, v, _ = map(max, zip(*(v.co for v in me.vertices)))

    def pt(p):
        return (
            x + w * ((p.x - a) / (u - a) - 0.5),
            y - 1.8 * p.z,
            z + h * ((p.y - b) / (v - b) - 0.5),
        )

    for f in me.polygons:
        face([pt(me.vertices[i].co) for i in f.vertices], c)
    bpy.data.objects.remove(ob, do_unlink=True)
    mesh.group = old


def side(x, y, z, w, h, n, s):
    old = len(mesh.parts.get("signs", [[]])[0])
    board(mesh.X, mesh.Y, z, w, h, n)
    v = mesh.parts["signs"][0]
    for i in range(old, len(v)):
        a, b, t = v[i]
        v[i] = (x - mesh.X - s * b, y - mesh.Y + s * a, t)


choice = random.choice
iron = "434438"
coal = "1b1e1c"
tin = "89887b"
oak = "564334"


def window(x, y, z, w, h, c, open=False):
    box(x, y, z, w, 0.1, h, "202825")
    for dx in [-0.49, 0, 0.49]:
        box(x + w * dx, y - 0.07, z, 0.045, 0.065, h, c)
    for dz in [-0.49, 0.49]:
        box(x, y - 0.07, z + h * dz, w, 0.072, 0.055, c)
    if not far:
        for i in range(1, 7):
            box(x, y - 0.09, z + h * (i / 7 - 0.5), w, 0.014, 0.012, iron)
        if open:
            for dx in [-0.49, 0.49]:
                a = x + w * dx
                beam((a, y - 0.1, z), (a + 0.23, y - 0.43, z), 0.035, c, h * 0.95)


def shutter(x, y, z, w, h, c):
    box(x, y, z, w, 0.12, h, c)
    for i in range(int(h / (0.21 if far else 0.081))):
        box(
            x,
            y - 0.07,
            z - h * 0.5 + 0.04 + i * (0.21 if far else 0.081),
            w,
            0.032,
            0.019,
            "504f46",
        )


def canopy(a, b, y, z, d, col):
    box((a + b) / 2, y + d / 2, z, b - a, d, 0.05, col)
    for x in [a + 0.07, b - 0.07, (a + b) / 2]:
        beam((x, y, z - 0.04), (x, y + d, z - 0.04), 0.053, iron)
        beam((x, y + 0.08, z - 0.04), (x, y + d, z - 0.63), 0.029, iron)
    if not far:
        for i in range(int((b - a) / 0.09)):
            box(a + i * 0.09, y + d / 2, z + 0.03, 0.03, d, 0.023, col)


def shop(a, b, y, h, col):
    box((a + b) / 2, y + 6, h / 2, b - a, 4, h, "161916")
    box((a + b) / 2, y + 2, 0.076, b - a, 4, 0.152, "756c59")
    for x in [a + 0.11, b - 0.11]:
        box(x, y + 2, h / 2, 0.22, 4, h, col)
    box((a + b) / 2, y + 2, h - 0.08, b - a, 4, 0.16, iron)


import mesh


def roof(a, b, y, z, slope):
    mid = y + 4.98
    for side in (1, -1):
        yy = y if side == 1 else mid + 4.98
        block(
            [
                (x, yy + side * t, z + slope * t + dz)
                for dz in [-0.095, 0]
                for x, t in [(a, 0), (b, 0), (b, 4.98), (a, 4.98)][::side]
            ],
            "#877965",
        )
        if far:
            continue
        for j in range(16):
            t = j * 0.31
            for i in range(round((b - a) / 0.245)):
                w = (b - a) / round((b - a) / 0.245)
                x = a + i * w
                base = z + slope * t + random.uniform(0.015, 0.038)
                c = choice(["927c67", "948776", "a2947e", "978873", "897a66", "a18b70"])

                def pt(dx, l, h):
                    return (
                        x + dx * w,
                        yy + side * (t + l),
                        base + l * (slope - 0.09) + h,
                    )

                for u, v, h, k in [
                    (0, 0.23, 0.055, 0),
                    (0.23, 0.79, 0, 0),
                    (0.79, 1, 0, 0.055),
                ]:
                    p = [
                        pt(u, -0.05, h),
                        pt(v, -0.05, k),
                        pt(v, 0.296, k),
                        pt(u, 0.296, h),
                    ]
                    face(p[::side], c)
    for edge in (a + 0.16, b - 0.16):
        face(
            [
                (edge, y + 0.35, z - 0.28),
                (edge, mid + 4.63, z - 0.28),
                (edge, mid + 4.63, z + 0.35 * slope),
                (edge, mid, z + 4.98 * slope),
                (edge, y + 0.35, z + 0.35 * slope),
            ][:: -1 if edge < (a + b) / 2 else 1],
            "#bdbab0",
        )
    for yy in [y + 0.44, y + 9.52]:
        box((a + b) / 2, yy, z - 0.028, b - a - 0.31, 0.18, 0.43, "#968774")
    for i in range(int((b - a) / 0.54)):
        x = a + 0.26 + i * 0.54
        beam((x, y, z - 0.135), (x, y + 0.99, z + slope - 0.135), 0.084, oak)


def panel(a, b, y, Y, z, h, n):
    old = len(mesh.parts.get("signs", [[]])[0])
    board((a + b) / 2, y, (z + h) / 2, b - a, h - z, n)
    v = mesh.parts["signs"][0]
    for i in range(old, len(v)):
        x, q, t = v[i]
        v[i] = x, q + (x + mesh.X - a) * (Y - y) / (b - a), t


def lean(a, b, y, z, d, r, c):
    block(
        [
            (x, Y, Z + h)
            for h in [-0.064, 0]
            for x, Y, Z in [(a, y, z), (b, y, z), (b, y + d, z + r), (a, y + d, z + r)]
        ],
        c,
    )
    for i in range(int((b - a) / 1.33) + 1):
        x = a + 0.08 + i * 1.3
        beam((x, y, z - 0.12), (x, y + d, z + r - 0.12), 0.081, iron)
    if not far:
        for i in range(int((b - a) / 0.17)):
            x = a + 0.061 + i * 0.17
            beam((x, y, z + 0.009), (x, y + d, z + r + 0.009), 0.025, c)


def garment(x, y, z, w, h, c, stripe=False):
    lathe(
        x,
        y,
        z,
        [
            (w * 0.51, 0),
            (w * 0.47, 0.09 * h),
            (w * 0.347, 0.48 * h),
            (w * 0.47, 0.8 * h),
            (w * 0.22, h),
        ],
        c,
        9,
    )
    for a in [-1, 1]:
        beam(
            (x + a * 0.348 * w, y, z + 0.79 * h),
            (x + a * 0.71 * w, y, z + 0.482 * h),
            0.294 * w,
            c,
        )
    if stripe:
        for i in range(5):
            t = i * 0.18 + 0.049
            r = w * (0.525 - 0.132 * sin(t * pi))
            lathe(x, y, z + t * h, [(r, 0), (r, 0.08 * h)], "c19b96", 9)
    box(x, y, z + h + 0.23, 0.014, 0.017, 0.46, iron)


def service_wall(a, b, y, height, finish, door=False, windows=1, scale=1):
    """Designed exterior finish. Keep the dark surface inside the shop."""
    mid = (a + b) / 2
    box(mid, y - 0.043, height / 2, b - a, 0.112, height, finish)
    box(mid, y + 0.019, 0.091, b - a, 0.024, 0.182, "8c7963")

    def slab(x, z, w, h, depth, c):
        box(
            x,
            y + 0.019 + scale * depth,
            z * scale,
            w * scale,
            scale * 0.044,
            h * scale,
            c,
        )

    if door:
        x = mid if not windows else mid - 0.22 * (b - a)
        slab(x, 1.04, 1.037, 2.08, 0.024, "e4d4bb")
        slab(x, 1.003, 0.908, 2.006, 0.062, "593e2a")
        for j in range(6):
            slab(
                x - 0.357 + j * 0.143,
                1.024,
                0.136,
                1.933,
                0.089,
                "886348" if j % 2 else "795742",
            )
        slab(x + 0.307, 1.012, 0.129, 0.052, 0.127, "242527")
    for j in range(windows):
        x = mid + (
            0.225 * (b - a) if door else (j - (windows - 1) / 2) * (b - a) / windows
        )
        slab(x, 1.593, 0.969, 0.822, 0.026, "e3d3b4")
        slab(x, 1.593, 0.822, 0.677, 0.052, "323934")
        slab(x, 1.19, 1.05, 0.086, 0.091, "b29f87")
        for k in range(5):
            slab(x - 0.286 + k * 0.143, 1.593, 0.021, 0.701, 0.083, "736e61")
        slab(x, 1.563, 0.839, 0.026, 0.098, "585548")


plaster = "#efc6ae"
milk = "f1e6d3"
white = "f6f3e7"
steel = "97988c"


def rooms(edges, h, d, paint, y=0, floor=0.14):
    a, b = edges[0], edges[-1]
    w = b - a
    x = (a + b) / 2
    box(x, (d + y) / 2, floor / 2, w, d - y, floor, "#c0ac91")
    box(x, (d + y) / 2, h - 0.078, w, d - y, 0.156, paint)
    service_wall(a, b, d, h, paint, True, 1 if w < 5 else 0)
    if w >= 5:
        for t in [a + w * 0.18, b - w * 0.18]:
            box(t, d + 0.039, 1.624, 0.84, 0.059, 0.642, "3b3935")
            box(t, d + 0.083, 1.276, 1, 0.131, 0.079, "d6c7a5")
            for i in range(6):
                box(t - 0.344 + i * 0.138, d + 0.084, 1.615, 0.024, 0.044, 0.669, iron)
    for t in [a + 0.106, b - 0.106] + edges[1:-1]:
        box(
            t,
            (d + y) / 2,
            (h - 0.156 + floor) / 2,
            0.211,
            d - y,
            h - 0.156 - floor,
            paint,
        )


def step(a, b, y, z, c="#c0ac91"):
    box((a + b) / 2, y, z / 2, b - a, 0.57, z, c)


def counter(a, b, y, h, c, glass=True, z=0.14):
    x = (a + b) / 2
    box(x, y, z + h * 0.35, b - a, 0.57, h * 0.7, c)
    box(x, y, z + h * 0.848, b - a, 0.566, h * 0.294, "glass" if glass else c)
    for t in [a + 0.015, b - 0.015]:
        box(t, y - 0.27, z + h * 0.85, 0.029, 0.031, h * 0.3, steel)
    for t in [0.69, 1]:
        box(x, y, z + h * t, b - a + 0.02, 0.593, 0.023, steel)


def glazing(a, b, y, z, h, c):
    box((a + b) / 2, y, z + h / 2, b - a, 0.019, h, "glass")
    for x in [a, b, (a + b) * 0.5]:
        box(x, y - 0.022, z + h / 2, 0.042, 0.074, h, c)
    for t in [z, z + h]:
        box((a + b) / 2, y, t, b - a, 0.074, 0.042, c)


def dial(x, y, z, r):
    lathe(x, y, z, [(r, 0), (r, 0.018)], "c1a276", 9, True)
    if not far:
        lathe(
            x,
            y - 0.021,
            z,
            [(r * 0.79, 0), (r * 0.79, 0.01)],
            choice(["!dcd6bc", "!254352", "!202323"]),
            9,
            True,
        )


def rack(a, b, y, z, n, m, colors, spacing=0.32):
    for j in range(n):
        box((a + b) / 2, y, z + j * spacing, b - a, 0.403, 0.032, "91694e")
        for i in range(m):
            w = (b - a) / m
            h = random.uniform(0.64, 0.91) * spacing
            x = a + w * (i + 0.5)
            box(
                x,
                y,
                z + 0.014 + j * spacing + h / 2,
                w * 0.92,
                0.289,
                h,
                choice(colors),
            )
            if not far:
                box(
                    x,
                    y - 0.151,
                    z + 0.014 + j * spacing + h * 0.57,
                    w * 0.68,
                    0.021,
                    h * 0.29,
                    "!ede5d1",
                )


for far in [False, True]:
    start(6.515, 0, far)
    rooms([0, 2.046, 6.452, 9.978, 13.03], 3.032, 9.389, "#877965")
    for a, b, h, c in [(0, 7.501, 6.355, "#968774"), (7.501, 13.03, 7.094, "#655d52")]:
        box((a + b) / 2, 4.695, (h + 3.032) / 2, b - a, 9.39, h - 3.032, c)
        box((a + b) / 2, 4.567, h, b - a + 0.016, 9.734, 0.174, "#655d52")
    lathe(
        8.359,
        0.948,
        7.17,
        [(0.59, 0), (0.59, 1.015), (0.433, 1.078), (0.166, 1.14)],
        "323338",
        16,
    )
    for j in range(5):
        lathe(
            8.359, 0.948, 7.214 + j * 0.141, [(0.607, 0), (0.608, 0.03)], "494b4e", 16
        )
    for x, w, c in [
        (1.169, 2.196, "866655"),
        (3.716, 2.481, "30303a"),
        (5.987, 1.899, "2d2b31"),
    ]:
        shutter(x, -0.092, 4.581, w, 2.541, c)
    box(10.283, -0.051, 5.426, 5.468, 0.121, 1.683, "29282a")
    for x in [8.497, 10.425, 12.406]:
        box(x, -0.107, 5.423, 0.116, 0.164, 1.762, "#655d52")
    for a, b, c in [
        (0, 2.182, "755846"),
        (2.182, 4.391, "986750"),
        (4.391, 8.884, "786152"),
        (8.884, 13.049, "53473d"),
    ]:
        lean(a, b, -0.912, 2.719, 0.996, 0.381, c)
    board(4.402, -0.489, 6.611, 4.024, 1.628, 0)
    board(5.355, -0.762, 3.357, 5.843, 0.884, 1)
    board(5.773, -0.919, 2.508, 1.605, 0.339, 2)
    board(12.074, -0.946, 2.332, 1.823, 0.633, 3)
    board(10.707, -0.272, 4.402, 2.283, 0.742, 4)
    for x in [2.649, 4.431, 6.113, 7.874]:
        box(x, -0.637, 3.314, 0.029, 0.042, 1.201, iron)
    for a, b in [(0.221, 1.889), (2.215, 6.222), (6.63, 9.783), (10.134, 12.808)]:
        box((a + b) / 2, 1.712, 1.39, b - a, 0.159, 2.469, "221e1c")
        box((a + b) / 2, 0.021, 2.427, b - a, 0.031, 0.023, steel)
    shutter(1.038, 0.116, 1.441, 1.791, 2.505, "534439")
    for a, b in [(2.517, 5.322), (6.657, 8.668)]:
        counter(a, b, 0.182, 0.873, "57452e")
        for i in range(int((b - a) / 0.206)):
            x = a + 0.133 + i * 0.206
            lathe(
                x,
                0.039,
                1.029,
                [(0.094, 0), (0.101, 0.254), (0.069, 0.308), (0.067, 0.35)],
                choice(["715335", "844f25", "a39562", "574621"]),
                8,
            )
            lathe(x, 0.039, 1.358, [(0.078, 0), (0.078, 0.038)], "bba26e", 8)
        rack(a, b, 1.121, 0.339, 5, 9, ["453a2c", "583224", "343626", "74634a"])
    for x in [4.814, 6.884, 7.321, 7.808, 9.276]:
        box(x, -0.277, 2.204, 0.021, 0.017, 0.449, oak)
        for j in range(3):
            for i in range(4 if far else 7):
                t = i * 6.283 / 7
                z = 2.039 - j * 0.113
                a = x + 0.096 * cos(t)
                b = -0.277 + 0.093 * sin(t)
                c = choice(["ce9131", "dab248", "99913b"])
                beam(
                    (a, b, z),
                    (a + 0.087 * cos(t), b + 0.081 * sin(t), z - 0.137),
                    0.054,
                    c,
                )
                beam(
                    (a + 0.087 * cos(t), b + 0.081 * sin(t), z - 0.137),
                    (a + 0.071 * cos(t), b + 0.058 * sin(t), z - 0.183),
                    0.041,
                    c,
                )
    for j in range(6):
        for i in range(3):
            box(
                5.417 + i * 0.145,
                -0.227,
                2.251 - j * 0.116,
                0.127,
                0.061,
                0.115,
                choice(["b47a25", "45725d", "4b3131"]),
            )
    for j in range(3):
        box(9.266, 0.032, 0.271 + j * 0.272, 0.786, 0.477, 0.247, "795231")
        for i in range(3):
            box(9.266, -0.226, 0.195 + i * 0.076 + j * 0.272, 0.699, 0.042, 0.025, oak)
    box(10.268, -0.025, 1.413, 0.203, 0.325, 2.516, "473965")
    counter(10.482, 11.432, 0.199, 0.597, "2b4662", False)
    for j in range(3):
        x = 11.713 + 0.373 * j
        for i in range(14):

            def pt(q):
                return (
                    x + 0.182 * cos(q * 0.4488),
                    -0.071,
                    0.99 + 0.353 * sin(q * 0.4488),
                )

            beam(pt(i), pt(i + 1), 0.046, "79302c")
    box(11.942, -0.026, 1.379, 1.381, 0.099, 0.082, oak)
    for i in range(3):
        box(11.713 + i * 0.373, -0.094, 1.371, 0.042, 0.088, 0.111, steel)
    for j in range(5):
        box(11.644, 1.23, 0.519 + j * 0.387, 2.148, 0.473, 0.062, oak)
        for i in range(7):
            lathe(
                10.735 + i * 0.296,
                1.182,
                0.557 + j * 0.387,
                [(0.128, 0), (0.128, 0.157), (0.067, 0.19)],
                choice(["544739", "3d3432", "716b52"]),
                9,
            )
    for x in [2.592, 5.604]:
        box(x, -0.342, 6.143, 0.063, 0.095, 2.407, steel)
    export("amstore", 13.03, 9.389, 7.122)
