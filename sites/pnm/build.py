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
        box(t, (d + y) / 2, h / 2, 0.211, d - y, h, paint)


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


gold = "!edb552"
dark = "26252a"


def goldshop(a, b, y, h, c):
    glazing(a, b, y, 0.21, h - 0.21, "403537")
    counter(a + 0.076, b - 0.076, y + 0.53, 0.681, c)
    box((a + b) / 2, y + 1.651, 1.282, b - a, 0.062, 2.171, "!876240")
    count = round((b - a) / 0.572)
    for i in range(count):
        x = a + (i + 0.5) * (b - a) / count
        box(x, y + 1.518, 1.541, 0.517, 0.133, 1.259, c)
        if not far:
            for j in range(4):
                for k in range(6):

                    def p(t):
                        return (
                            x + (t - 3) * 0.068,
                            y + 1.427,
                            1.04 + j * 0.259 + 0.024 * (t - 3) ** 2,
                        )

                    beam(p(k), p(k + 1), 0.018, gold)
        box(x, y - 0.055, 0.537, 0.531, 0.044, 0.435, c if a > 15 else "799294")
        dial(x, y - 0.086, 0.537, 0.116)


for far in [False, True]:
    start(11.75, 0, far)
    rooms([0, 6.46, 12.848, 16.72, 20.323, 23.5], 2.874, 8.879, "#ebca96", floor=0.198)
    for a, b, h, c in [
        (0, 6.46, 5.377, "a44133"),
        (6.46, 12.845, 4.564, "#c9b999"),
        (12.845, 16.723, 5.142, "a76146"),
        (16.723, 20.33, 4.941, "#bdbab0"),
        (20.33, 23.5, 4.616, "#ebca96"),
    ]:
        box((a + b) / 2, 4.475, (2.715 + h) / 2, b - a, 8.848, h - 2.715, c)
        step(a, b, -0.176, 0.194, "ac6941" if a == 12.845 else "#c0ac91")
    roof(12.669, 23.701, -0.638, 5.16, 0.351)
    box(6.428, 4.392, 5.423, 12.944, 9.093, 0.124, "#968774")
    box(9.632, 4.396, 4.93, 6.426, 8.788, 0.871, "#c9b999")
    board(3.25, -0.62, 3.997, 6.5, 2.346, 0)
    box(3.225, -0.264, 3.971, 6.433, 0.552, 2.259, "b34432")
    for x in [0.16, 3.33, 6.32]:
        box(x, -0.096, 1.526, 0.074, 0.112, 2.69, dark)
    for j in range(3):
        box(1.788, -0.167, 0.904 + j * 0.675, 3.245, 0.039, 0.048, iron)
        for k in range(7):
            x = 0.445 + 0.449 * k
            z = 0.737 + j * 0.664
            c = choice(["243858", "1b2536", "3f5872", "933632", "224259"])
            lathe(
                x,
                -0.142,
                z,
                [
                    (0.156, 0),
                    (0.202, 0.047),
                    (0.206, 0.373),
                    (0.156, 0.468),
                    (0.056, 0.507),
                ],
                c,
                7,
            )
            box(x, -0.331, z + 0.158, 0.299, 0.087, 0.195, c)
            box(x, -0.381, z + 0.237, 0.266, 0.012, 0.022, "9e9c94")
            if not far:
                box(x, -0.343, z + 0.363, 0.112, 0.036, 0.062, "ae8048")
                beam((x - 0.06, -0.142, z + 0.47), (x, -0.14, z + 0.567), 0.025, c)
                beam((x + 0.06, -0.142, z + 0.47), (x, -0.14, z + 0.567), 0.025, c)
    for j in range(8):
        x = 3.608 + j * 0.339
        box(x, -0.062, 2.185, 0.313, 0.369, 0.571, "232c36")
        for k in [-1, 1]:
            beam((x + k * 0.121, -0.134, 2.448), (x, -0.102, 2.754), 0.028, iron)
    rack(3.449, 4.713, 0.11, 0.231, 5, 6, ["b43323", "d39551", "ebce94"], 0.201)
    for i in range(15):
        box(
            5.022 + i * 0.074,
            -0.158,
            1.468,
            0.053,
            0.07,
            0.866,
            choice(["c23b27", "a88342", "2e5179"]),
        )
    board(9.673, -0.34, 3.375, 6.399, 1.284, 1)
    side(6.587, -0.779, 3.129, 1.569, 0.342, 7, 1)
    box(6.538, -0.702, 3.13, 0.109, 1.601, 0.33, dark)
    for a, b in [(6.786, 9.448), (9.878, 12.533)]:
        goldshop(a, b, 0.042, 2.729, "!35282b")
    for x in [6.621, 9.65, 12.692]:
        box(x, 0.02, 1.444, 0.335, 0.296, 2.598, white)
        for j in range(4):
            box(x, -0.147, 0.581 + j * 0.494, 0.263, 0.049, 0.334, dark)
            dial(x, -0.18, 0.595 + j * 0.494, 0.097)
    for x in [13.642, 15.739]:
        window(x, 0.007, 4.124, 0.777, 0.933, iron)
    board(14.801, -0.372, 2.979, 3.821, 0.337, 2)
    board(14.683, -0.213, 2.691, 3.632, 0.258, 3)
    box(14.724, -0.011, 2.497, 3.366, 0.179, 0.124, "48464b")
    for x in [13.025, 16.422]:
        box(x, 0.037, 1.41, 0.243, 0.244, 2.703, "944f30")
    counter(13.118, 16.239, 0.092, 0.695, "522b19", False, 0.202)
    for x in [13.733, 15.976]:
        for j in range(4):
            for i in range(2):
                box(
                    x + i * 0.213, -0.277, 0.291 + j * 0.214, 0.203, 0.253, 0.199, steel
                )
                box(
                    x + i * 0.213, -0.407, 0.299 + j * 0.214, 0.081, 0.014, 0.049, white
                )
    rack(
        13.18,
        16.283,
        1.049,
        0.862,
        5,
        12,
        ["442e26", "765d37", "7e4737", "5e5440"],
        0.271,
    )
    for i in range(7):
        lathe(
            14.321 + i * 0.134,
            -0.157,
            0.902,
            [(0.079, 0), (0.092, 0.115), (0.047, 0.158)],
            choice(["735332", "937453", "a17b52"]),
            7,
        )
    box(18.392, -0.262, 2.882, 3.594, 0.231, 1.047, "424046")
    board(18.39, -0.402, 2.888, 3.548, 1.043, 4)
    letters("Emerald", 18.938, -0.449, 2.937, 2.222, 0.449, "ebb343", True)
    mesh.group = "signs"
    for i in range(4):
        pts = [(16.991, 2.923), (17.333, 3.236), (17.667, 2.923), (17.331, 2.557)]

        def p(t):
            return (pts[t % 4][0], -0.463, pts[t % 4][1])

        beam(p(i), p(i + 1), 0.056, gold)
    mesh.group = "fabric"
    goldshop(16.953, 19.999, 0.022, 2.391, "!283144")
    box(18.644, -0.252, 3.984, 0.925, 0.672, 0.719, "#bdbab0")
    lathe(18.681, -0.598, 3.981, [(0.286, 0), (0.271, 0.029)], "3d4145", 18, True)
    for j in range(8):
        box(18.68, -0.634, 3.776 + 0.058 * j, 0.568, 0.021, 0.012, steel)
    lean(20.199, 23.641, -1.177, 3.603, 1.518, 0.41, "586560")
    board(21.626, -0.38, 2.963, 2.726, 1.497, 5)
    board(21.76, -0.873, 2.461, 3.196, 0.648, 6)
    for x in [20.529, 23.297]:
        beam((x, -0.781, 2.664), (x, 0.068, 3.655), 0.042, iron)
    counter(20.728, 22.31, 0.348, 0.756, "8b9899")
    rack(20.622, 23.219, 1.094, 0.589, 5, 9, ["405469", "786845", "586665"])
    # more
    side(6.477, -0.779, 3.129, 1.569, 0.342, 7, -1)
    for i in range(7):
        x = 3.634 + i * 0.341
        box(x, -0.267, 2.179, 0.266, 0.065, 0.346, "2e3341")
        box(x, -0.308, 2.193, 0.198, 0.017, 0.015, "a69a79")
        lathe(x, -0.32, 2.101, [(0.037, 0), (0.037, 0.014)], "a7955a", 7, True)
    for x in [1.2, 2.307, 5.748]:
        for j in range(3):
            box(
                x,
                0.733,
                0.297 + 0.208 * j,
                0.845,
                0.363,
                0.188,
                choice(["773437", "6c422f", "9c7448"]),
            )
    box(13.341, 0.039, 1.133, 0.55, 0.489, 0.084, "856343")
    for x in [13.439, 13.864, 14.429, 16.03]:
        beam((x, 0.419, 2.528), (x, 0.419, 1.944), 0.013, oak)
        for j in range(4):
            lathe(
                x,
                0.419,
                1.825 + 0.114 * j,
                [(0.061, 0), (0.098, 0.067), (0.041, 0.113)],
                choice(["756442", "8a653f", "6f724b"]),
                7,
            )
    lathe(14.726, -0.221, 0.941, [(0.189, 0), (0.246, 0.129), (0.222, 0.153)], "308889")
    for x in [14.608, 14.703, 14.811]:
        lathe(
            x, -0.203, 1.084, [(0.067, 0), (0.087, 0.093), (0.037, 0.121)], "9b7053", 6
        )
    box(17.328, -0.499, 3.222, 0.348, 0.044, 0.082, gold)
    for j in range(3):
        box(17.207 + 0.124 * j, -0.503, 3.293, 0.067, 0.054, 0.11, gold)
    letters("E", 17.324, -0.483, 2.928, 0.247, 0.334, gold, True)
    for a, b in [(6.8, 9.371), (10.03, 12.317), (17.112, 19.934)]:
        for j in range(3):
            box((a + b) / 2, 0.421, 0.929 + 0.131 * j, b - a, 0.183, 0.016, "ad9055")
            if not far:
                for i in range(11):
                    x = a + 0.105 + i * (b - a - 0.216) / 10
                    lathe(
                        x,
                        0.392,
                        0.95 + 0.13 * j,
                        [(0.071, 0), (0.091, 0.058), (0.063, 0.107)],
                        "!824031" if a < 15 else "!29537b",
                        6,
                    )
                    dial(x, 0.294, 1.018 + 0.13 * j, 0.036)
    for x in [20.591, 23.313]:
        box(x, -0.123, 1.221, 0.23, 0.247, 2.155, milk)
        for j in range(7):
            box(x, -0.256, 0.498 + j * 0.199, 0.167, 0.021, 0.037, "4a556c")
    for x in [20.944, 21.529, 22.106]:
        box(x, 0.332, 1.146, 0.319, 0.165, 0.288, "323947")
    export("pnm", 23.5, 8.879, 5.29)
