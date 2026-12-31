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


def form(x, y, z, c, trousers, check=False):
    n = 6 if far else 10
    for k in [-1, 1]:
        lathe(
            x + k * 0.091,
            y,
            z,
            [(0.068, 0), (0.073, 0.37), (0.094, 0.774)],
            trousers,
            n,
        )
        beam((x + k * 0.172, y, z + 1.257), (x + k * 0.213, y, z + 1.032), 0.096, c)
        beam(
            (x + k * 0.213, y, z + 1.032),
            (x + k * 0.214, y - 0.032, z + 0.821),
            0.078,
            c,
        )
        beam(
            (x + k * 0.214, y - 0.032, z + 0.82),
            (x + k * 0.209, y - 0.038, z + 0.738),
            0.057,
            "!e2d9c5",
        )
    lathe(
        x,
        y,
        z,
        [
            (0.178, 0.702),
            (0.155, 0.967),
            (0.187, 1.213),
            (0.177, 1.262),
            (0.076, 1.312),
        ],
        c,
        n,
    )
    lathe(
        x,
        y,
        z,
        [
            (0.049, 1.295),
            (0.054, 1.367),
            (0.088, 1.416),
            (0.09, 1.51),
            (0.063, 1.554),
            (0.025, 1.576),
        ],
        "!e6e1ce",
        n,
    )
    if not far:
        for k in [-1, 1]:
            beam(
                (x + k * 0.081, y - 0.046, z + 1.309),
                (x, y - 0.181, z + 1.199),
                0.023,
                milk,
            )
        if check:
            for j in range(6):
                box(x, y - 0.175, z + 0.768 + j * 0.087, 0.321, 0.019, 0.014, "cad0be")
            for j in range(4):
                box(
                    x - 0.124 + j * 0.081,
                    y - 0.181,
                    z + 0.982,
                    0.013,
                    0.02,
                    0.49,
                    "96a8a8",
                )
        else:
            box(x, y - 0.172, z + 1.1, 0.334, 0.027, 0.034, "80464a")
    box(x, y, z - 0.028, 0.408, 0.381, 0.058, "909287")


def logo(x, z, r):
    mesh.group = "signs"
    for j in range(30):

        def pt(k, inner):
            t = -1.006 + k * 5.484 / 30
            return (
                x + r * cos(t) * (0.527 if inner else 1),
                -0.564,
                z + r * (sin(t) * 0.526 - 0.174 if inner else sin(t)),
            )

        quad(pt(j, 0), pt(j + 1, 0), pt(j + 1, 1), pt(j, 1), white)
    quad(
        (x - r * 0.31, -0.564, z - r * 0.614),
        (x - r * 0.203, -0.564, z - r * 0.192),
        (x, -0.564, z - r * 0.629),
        (x - r * 0.177, -0.564, z - r * 0.982),
        white,
    )
    mesh.group = "fabric"


for far in [False, True]:
    start(4.58, 0, far)
    rooms([0, 9.16], 3.851, 8.331, "#bdbab0", floor=0.281)
    box(4.58, 4.165, 4.001, 9.16, 8.331, 0.30, "#bdbab0")
    box(4.58, 2.66, 1.96, 8.885, 0.132, 3.29, "202a27")
    for x in [0.189, 4.57, 8.954]:
        box(x, 0.035, 1.818, 0.291, 0.182, 3.075, "b2b2a3")
    for a, b in [(0.338, 4.421), (4.726, 8.808)]:
        box((a + b) / 2, 0.054, 3.366, b - a, 0.179, 0.141, coal)
        box((a + b) / 2, 0.061, 0.36, b - a, 0.188, 0.116, coal)
        glazing(a, b, -0.038, 0.389, 2.967, "172223")
    for x in [5.513, 7.967]:
        box(x, -0.057, 1.884, 0.051, 0.058, 2.94, coal)
    for x in [6.668, 6.872]:
        box(x, -0.092, 1.666, 0.031, 0.052, 0.614, steel)
    step(0.009, 6.999, -0.204, 0.166, "344831")
    mesh.group = "signs"
    box(4.58, -0.066, 4.163, 9.574, 0.613, 1.384, "232f31")
    if not far:
        for j in range(202):
            box(-0.179 + 0.04742 * j, -0.389, 4.163, 0.011, 0.049, 1.369, "172527")
    for x in [0.868, 1.435]:
        quad(
            (x, -0.49, 4.307),
            (x + 0.388, -0.49, 4.445),
            (x + 0.636, -0.49, 4.024),
            (x + 0.287, -0.49, 3.834),
            "cfdbd8",
        )
    mesh.group = "fabric"
    letters("STOCKS", 4.742, -0.468, 4.241, 4.717, 0.529, "cddfdc", True)
    letters("FOOT WEAR & ACCESSORIES", 4.697, -0.455, 3.761, 3.286, 0.137, "c8d3ce")
    letters("FOR MEN", 7.912, -0.451, 3.611, 0.851, 0.135, "c8d3ce")
    board(6.948, -0.121, 2.611, 1.138, 0.523, 0)
    box(9.392, 0.483, 2.751, 0.472, 0.823, 0.63, "b0b1a5")
    for j in range(7):
        box(9.456, 0.059, 2.55 + j * 0.062, 0.298, 0.029, 0.024, iron)
    for x in [3.497]:
        form(x, 0.429, 0.45, "263233", "465366")
        box(x, 0.429, 0.337, 0.623, 0.671, 0.11, "494d4a")
    for a, b in [(0.413, 2.924), (4.78, 6.583), (7.515, 8.77)]:
        for j in range(4):
            z = 0.513 + j * 0.361
            box((a + b) / 2, 1.489, z, b - a, 0.531, 0.042, "5e5041")
            for i in range(int((b - a) * 2.4)):
                x = a + 0.207 + i * 0.411
                c = choice(["564139", "8e8573", "252224", "37383c"])
                box(x, 1.414, z + 0.049, 0.336, 0.193, 0.051, "9a927f")
                beam(
                    (x - 0.125, 1.417, z + 0.063),
                    (x + 0.116, 1.417, z + 0.148),
                    0.095,
                    c,
                    0.167,
                )
        box((a + b) / 2, 1.473, 2.646, b - a, 0.045, 0.042, steel)
        for i in range(int((b - a) * 2.2)):
            x = a + 0.211 + i * 0.454
            box(
                x,
                1.461,
                2.206,
                0.367,
                0.232,
                0.407,
                choice(["473427", "302725", "1b262d"]),
            )
            for k in [-1, 1]:
                beam((x + 0.108 * k, 1.466, 2.39), (x, 1.466, 2.65), 0.029, oak)
    box(6.984, 0.039, 1.115, 0.064, 0.074, 1.491, milk)
    box(6.984, 0.021, 0.402, 0.433, 0.218, 0.071, steel)
    for j in range(6):
        box(
            1.174,
            0.922,
            0.645 + j * 0.113,
            0.603,
            0.364,
            0.104,
            choice(["655649", "576c7a", "343e46"]),
        )
    export("stocks", 9.16, 8.331, 4.855)
