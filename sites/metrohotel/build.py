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
    start(6.09, 0, far)
    mint = "879f90"
    rooms([0, 11.364], 2.568, 11.488, mint, floor=0.259)
    box(5.682, 6.141, 4.131, 11.364, 10.694, 3.126, "#bdbab0")
    box(5.682, 6.429, 7.046, 11.364, 10.118, 2.704, "#c9b999")
    for x in [0.281, 3.895, 7.57, 11.105]:
        box(x, 0.104, 1.313, 0.461, 0.39, 2.083, mint)
    for a, b in [(0.491, 3.676), (4.106, 7.347), (7.773, 8.512), (9.603, 10.878)]:
        box((a + b) / 2, 0.273, 1.679, b - a, 0.064, 1.236, "171f1f")
        if a < 1:
            shutter((a + b) / 2, 0.182, 1.659, b - a, 1.194, "733d2b")
        glazing(a, b, 0.003, 1.044, 1.163, "52655b")
    for a, b in [(0, 8.511), (9.61, 11.38)]:
        box((a + b) / 2, 0.022, 0.538, b - a, 0.243, 1.076, "bac1b5")
        for z in [0.383, 0.71]:
            box((a + b) / 2, -0.114, z, b - a, 0.026, 0.027, "9f805a")
    box(10.494, -0.121, 0.898, 1.778, 0.039, 0.331, "689088")
    for x in [10.637, 10.791]:
        lathe(
            x,
            -0.051,
            1.073,
            [(0.04, 0), (0.068, 0.117)],
            "c85926" if x < 10.7 else "d3ab37",
        )
    step(8.518, 9.608, -0.159, 0.121, "237c97")
    box(9.039, 0.23, 0.213, 1.082, 0.538, 0.159, "54523e")
    counter(9.29, 10.21, 0.717, 1.062, "6c492f", False, 0.259)
    box(9.028, 2.31, 1.31, 1.925, 0.148, 2.1, "292924")
    for x in [8.511, 9.534]:
        box(x, 0.009, 1.249, 0.044, 0.089, 1.953, steel)
    mesh.group = "signs"
    box(6.09, -0.362, 3.049, 12.18, 0.906, 1.172, "987566")
    box(6.09, -0.498, 3.671, 12.235, 0.926, 0.168, "899084")
    for i in range(12 if far else 172):
        box(
            0.036 + i * 12.18 / (12 if far else 172),
            -0.831,
            3.042,
            0.013,
            0.021,
            1.134,
            choice(["916c5b", "805f54", "ad8775"]),
        )
    lathe(3.215, -0.832, 2.989, [(0.329, 0), (0.329, 0.091)], "cc3522", 24, True)
    for i in [-1, 1]:
        beam((3.215, -0.946, 2.885), (3.215 + i * 0.144, -0.946, 3.011), 0.035, white)
        lathe(
            3.215 + i * 0.144,
            -0.95,
            2.981,
            [(0.041, 0), (0.041, 0.019)],
            white,
            9,
            True,
        )
    mesh.group = "fabric"
    letters("METRO HOTEL", 6.942, -0.921, 2.969, 5.817, 0.488, "fbc322", True)
    box(5.673, 0.372, 3.608, 11.342, 0.925, 0.181, "#bdbab0")
    for x in [0.346, 3.917, 7.046, 10.861]:
        box(x, 0.348, 4.814, 0.155, 0.211, 1.889, "#968774")
    box(2.151, 0.661, 4.823, 3.463, 0.172, 1.698, "b1bbaf")
    for j in range(33):
        box(
            0.519 + j * 0.1,
            0.534,
            4.822,
            0.058,
            0.105,
            1.671,
            choice(["aab0a7", "a7b5b3", "a3b1a5"]),
        )
    glazing(0.461, 3.831, 0.314, 3.981, 1.647, "393833")
    shutter(5.472, 0.688, 4.776, 2.94, 1.681, "873932")
    board(5.499, 0.481, 4.523, 2.831, 0.849, 1)
    shutter(8.196, 0.638, 4.695, 2.166, 1.623, "465048")
    box(9.842, 0.681, 4.68, 1.102, 0.16, 1.571, "21262a")
    shutter(9.842, 0.555, 5.242, 1.092, 0.438, "4d3e30")
    board(8.112, 0.432, 4.661, 0.61, 0.513, 2)
    board(9.066, -0.125, 6.346, 2.374, 0.618, 0)
    for x in [3.912, 7.026, 10.757]:
        box(x, -0.085, 6.352, 0.132, 0.162, 1.184, "#bdbab0")
    box(5.536, -0.081, 5.968, 2.973, 0.174, 0.584, plaster)
    box(5.641, -0.097, 6.749, 11.3, 0.217, 0.077, "#968774")
    for a, b in [(0, 3.96), (3.96, 7.014), (7.014, 11.04)]:
        lean(a, b, -0.419, 5.684, 0.764, 0.154, "766353")
    for z in [4.017, 4.156]:
        box(8.91, 0.034, z, 3.813, 0.042, 0.034, steel)
    for j in range(7):
        x = 7.1 + j * 0.517
        for k in [-1, 1]:
            beam((x, 0.034, 3.96), (x + 0.152 * k, 0.034, 4.114), 0.018, "a59071")
    lean(10.478, 12.229, -0.198, 6.163, 4.843, 0.202, steel)
    for x in [11.404, 12.15]:
        box(x, 0.224, 3.09, 0.045, 0.058, 6.18, steel)
    for i in range(12):
        box(11.403 + i * 0.067, 0.137, 1.171, 0.012, 0.011, 2.342, steel)
    for i in range(32):
        box(11.77, 0.136, 0.069 + i * 0.071, 0.764, 0.023, 0.012, steel)
    box(5.682, 0.665, 6.134, 11.364, 1.414, 0.88, "#c9b999")
    box(5.682, 0.665, 8.312, 11.364, 1.414, 0.172, "#bdbab0")
    for x in [0.12, 3.912, 7.026, 10.757]:
        box(x, 0.071, 7.385, 0.135, 0.166, 1.682, "#c9b999")
    for j in range(6):
        box(0.95 + j * 1.827, 1.292, 7.269, 1.028, 0.181, 1.221, "252922")
    box(5.682, -0.054, 6.698, 11.364, 0.056, 0.045, "216986")
    export("metrohotel", 12.18, 11.488, 8.398)
