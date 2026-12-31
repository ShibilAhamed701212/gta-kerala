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
    start(6.555, 0, far)
    rooms([0, 5.35, 8.425], 2.661, 10.139, "#c9b999")
    box(4.213, 5.069, 4.363, 8.426, 10.138, 3.404, "#c9b999")
    box(2.733, -0.056, 4.067, 4.314, 0.163, 1.678, "446475")
    for j in range(6):
        box(0.654 + j * 0.851, -0.151, 4.071, 0.019, 0.027, 1.661, "233841")
    for t in [3.379, 4.452, 4.873]:
        box(2.782, -0.149, t, 4.269, 0.031, 0.023, iron)
    box(2.614, -0.139, 5.565, 5.146, 0.296, 0.919, "bcad96")
    for j in range(4):
        box(2.651, -0.272, 5.046 + j * 0.353, 5.31, 0.289, 0.049, "87735d")
    lean(-0.292, 5.118, -0.533, 6.142, 1.006, 0.082, "ab7156")
    box(6.742, 0.015, 4.843, 3.223, 0.185, 3.151, "b7d2d2")
    for x in [5.235, 8.198]:
        box(x, -0.124, 4.937, 0.32, 0.341, 3.235, "404e59")
    for z in [3.494, 4.931]:
        box(6.73, -0.097, z, 2.692, 0.035, 0.014, "576869")
    for i in range(57):
        h = random.uniform(0.021, 0.174)
        box(5.483 + i * 0.042, -0.097, 3.472 + h / 2, 0.027, 0.006, h, "91977d")
    box(6.718, -0.115, 6.381, 3.533, 0.619, 0.153, "415060")
    for i, t in enumerate("CTM"):
        letters(
            t,
            5.623 + 0.141 * i,
            -0.188,
            5.723 + 0.167 * i,
            0.138,
            0.141,
            "703c3e",
            True,
        )
    box(2.542, -0.194, 2.812, 4.966, 0.446, 0.891, "8c8171")
    lean(0.106, 5.095, -0.555, 3.275, 0.541, 0.052, steel)
    letters("SUPER SHOP", 2.414, -0.486, 2.923, 3.19, 0.456, "e5e7d9", True)
    letters("Feel The Difference", 3.292, -0.461, 2.529, 1.142, 0.071, milk)
    board(6.697, -0.435, 2.888, 3.351, 1.051, 0)
    box(1.898, 0.265, 1.253, 0.428, 0.58, 2.347, "b18d6a")
    for a, b in [(0.214, 1.643), (2.201, 5.15), (5.53, 8.17)]:
        box((a + b) / 2, 2.639, 1.342, b - a, 0.21, 2.403, "292722")
        for j in range(3):
            box((a + b) / 2, 0.483 + j * 0.732, 2.442, 0.749, 0.082, 0.055, "!f1f4ea")
    rack(
        3.253,
        5.086,
        0.069,
        0.151,
        7,
        11,
        ["b97667", "91342a", "39435a", "893633", "3b3d3c"],
        0.113,
    )
    rack(0.269, 1.444, 0.66, 0.19, 6, 5, ["352d28", "342b24", "414448"])
    for i in range(8):
        x = 2.399 + i * 0.361
        for j in range(2):
            lathe(
                x,
                0.351,
                2.038 - j * 0.315,
                [(0.103, 0), (0.104, 0.092)],
                choice(["1b2021", "493630", "743028", "233446"]),
                8,
                True,
            )
            box(x, 0.234, 2.013 - j * 0.315, 0.107, 0.05, 0.221, iron)
        box(x, 0.424, 2.037, 0.018, 0.024, 0.761, steel)
    rack(
        5.572,
        8.152,
        1.771,
        0.385,
        7,
        16,
        ["c5bb9e", "5b879a", "dcc1b7", "869360"],
        0.266,
    )
    counter(6.71, 8.099, 0.411, 0.928, "b4b299", False)
    rack(5.601, 6.312, 0.264, 0.158, 4, 4, ["927246", "276985", "764462"], 0.189)
    rooms([8.425, 11.13, 13.11], 2.461, 9.735, "#968774")
    box(10.767, 5.121, 3.446, 4.685, 8.977, 1.97, "#877965")
    roof(8.361, 13.212, -0.139, 4.349, 0.351)
    lean(8.447, 13.134, -0.574, 2.541, 1.328, 0.597, "b87d5d")
    board(10.84, -0.634, 2.451, 4.623, 0.924, 1)
    box(10.768, 0.54, 3.558, 4.667, 0.258, 0.977, "242624")
    for i in range(8):
        x = 8.593 + i * 0.317
        box(x, 0.182, 3.492, 0.023, 0.077, 0.725, "afa898")
        if not far:
            for k in [-1, 1]:
                beam((x, 0.182, 3.148), (x + 0.143 * k, 0.182, 3.441), 0.024, steel)
                beam((x + 0.143 * k, 0.182, 3.441), (x, 0.182, 3.668), 0.024, steel)
    for j in range(2):
        box(9.711, 0.18, 3.145 + j * 0.531, 2.56, 0.095, 0.044, "a79c8c")
    for x in [8.537, 11.058, 12.919]:
        box(x, 0.187, 4.609, 0.128, 0.203, 2.882, "71644d")
    lean(8.414, 13.178, -1.027, 5.928, 6.461, 0.36, "727e81")
    for i in range(9):
        if i in (2, 5):
            continue
        x = 8.758 + i * 0.478 + random.uniform(-0.027, 0.031)
        h = random.uniform(0.49, 0.84)
        y = random.uniform(-0.127, 0.226)
        lathe(
            x,
            y,
            0.14,
            [
                (0.18, 0),
                (0.222, 0.291),
                (0.192, h - 0.08),
                (0.224, h - 0.06),
                (0.215, h),
            ],
            choice(["c6b592", "cbd1c4", "bd8556"]),
            9,
        )
        lathe(x, y, 0.14 + h, [(0.193, 0), (0.094, 0.061)], "927852", 9)
        lathe(x, y, 0.14 + h - 0.075, [(0.228, 0), (0.22, 0.061)], "ebdabc", 9)
        if i >= 6:
            lathe(
                x,
                y,
                0.259,
                [(0.219, 0), (0.229, 0.183)],
                choice(["34704b", "cb5d25"]),
                9,
            )
    for i in range(4):
        x = 10.171 + 0.603 * i
        for j in range(3):
            lathe(
                x,
                1.027,
                0.152 + j * 0.243,
                [(0.174, 0), (0.244, 0.083), (0.235, 0.174), (0.191, 0.239)],
                choice(["8a775b", "857458", "645e4d"]),
                8,
            )
    for j in range(2):
        box(12.024, 0.255, 3.414 + j * 0.365, 1.754, 0.091, 0.049, "56808b")
    box(12.112, 0.265, 3.644, 0.038, 0.069, 0.637, "668e8e")
    box(10.778, 4.921, 5.959, 4.513, 0.136, 0.671, "31332c")
    for x in [8.611, 10.944, 13.005]:
        beam((x, -0.944, 5.847), (x, 3.112, 5.449), 0.052, steel)
    box(8.451, -0.423, 4.717, 0.077, 0.091, 3.439, milk)
    box(8.526, -0.412, 1.729, 0.098, 0.098, 2.672, "36759d")
    for j in range(5):
        box(7.973, 1.04, 0.49 + j * 0.369, 0.21, 1.628, 0.073, steel)
    for j in range(8):
        box(
            4.796 - j * 0.292,
            0.333,
            1.521,
            0.136,
            0.078,
            0.293,
            choice(["512831", "163865", "352327"]),
        )
    box(10.784, 1.72, 1.131, 4.171, 0.102, 1.965, "312b24")
    export("supershop", 13.11, 10.139, 6.531)
