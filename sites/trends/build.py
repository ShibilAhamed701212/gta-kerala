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
    start(7.995, 0, far)
    grey = "778582"
    rooms([0, 15.99], 3.944, 15.346, grey, floor=0.26)
    box(7.995, 7.673, 10.777, 15.99, 15.346, 6.67, grey)
    for x in [0.376, 15.614]:
        box(x, 7.673, 5.694, 0.752, 15.346, 3.5, grey)
    box(7.995, 15.207, 5.694, 14.49, 0.278, 3.5, "#bdbab0")
    for z, h in [(3.81, 1.403), (10.784, 6.658)]:
        box(7.995, -0.164, z, 15.99, 0.406, h, grey)
        for j in range(1, 10):
            box(1.599 * j, -0.373, z, 0.019, 0.019, h, "495355")
    for j in range(1, 5):
        box(7.995, -0.376, 7.455 + j * 1.332, 15.99, 0.019, 0.019, "495355")
    for x in [0.434, 15.556]:
        box(x, 0.018, 1.684, 0.823, 0.31, 3.008, grey)
    for z, h in [(0.293, 2.798), (4.503, 2.918)]:
        for i in range(5):
            a = 0.811 + 2.873 * i
            glazing(a, a + 2.873, 0.029, z, h, "505755")
        box(7.995, 2.84, z + h / 2, 14.52, 0.171, h, "313c3c" if z < 1 else "68828a")
        for i in range(11):
            box(1.196 + i * 1.342, 0.853, z + h - 0.068, 0.181, 0.183, 0.058, "!fff3cc")
    mesh.group = "signs"
    for t in range(18):
        x = t * 0.344
        X = x + 0.344

        def lower(q):
            return 7.459 + max(0, q - 1.927) * 1.548

        quad(
            (x, -0.399, lower(x)),
            (X, -0.399, lower(X)),
            (X, -0.399, 14.112),
            (x, -0.399, 14.112),
            choice(["c44e50", "c54c50", "ba4548"]) if t > 2 else "e6b089",
        )
    for j in range(39):
        lathe(
            1.337 + random.uniform(-0.218, 0.452),
            -0.415,
            7.596 + j * 0.063,
            [(random.uniform(0.028, 0.094), 0), (0.044, 0.026)],
            "e4bf8c",
            7,
            True,
        )
    mesh.group = "fabric"
    logo(4.856, 9.248, 0.776)
    logo(7.353, 12.466, 0.773)
    logo(8.026, 3.812, 0.399)
    letters("TRENDS", 10.449, -0.53, 9.268, 9.021, 1.48, white)
    letters("TRENDS", 10.889, -0.53, 3.835, 4.358, 0.748, white)
    board(11.604, -0.445, 12.584, 6.771, 1.648, 0)
    for x in [12.022, 15.071]:
        box(x, 0.324, 14.696, 0.065, 0.084, 1.174, iron)
    letters("A", 13.154, 0.286, 15.936, 0.556, 0.629, "bc2334", True)
    letters("D", 13.692, 0.286, 15.936, 0.556, 0.629, "224597", True)
    letters("ADSONS", 13.422, 0.252, 15.204, 3.467, 0.594, "bb233b", True)
    for z in [14.531, 15.163]:
        box(13.428, 0.352, z, 3.34, 0.064, 0.053, "922539")
    box(13.435, 0.353, 15.589, 0.051, 0.081, 0.813, iron)
    letters("ARENA", 14.19, 0.252, 14.599, 1.772, 0.319, "bb233b", True)
    for x in [2.677, 3.77, 4.865]:
        beam((x, 0.044, 14.076), (x, -0.624, 14.295), 0.041, iron)
        box(x, -0.626, 14.326, 0.327, 0.151, 0.151, coal)
    board(4.364, 1.507, 5.924, 2.279, 2.807, 1)
    board(2.328, -0.082, 5.043, 0.852, 1.041, 2)
    for x, z, c in [
        (3.833, 4.634, "cb8360"),
        (6.36, 4.947, "e8e6dc"),
        (12.348, 4.753, "cad4b0"),
        (14.033, 4.79, "bc7962"),
        (3.233, 0.31, "b86741"),
        (9.623, 0.31, "987a4c"),
        (13.89, 0.31, "a35e53"),
    ]:
        form(x, 0.671, z, "!" + c, "2c4557")
        if x > 12 and z > 4:
            lathe(
                x,
                0.628,
                4.537,
                [(0.445, 0), (0.282, 0.817), (0.195, 1.156)],
                "!" + c,
                11,
            )
        if z > 4:
            box(x, 0.666, (z + 4.48) / 2, 0.649, 0.689, z - 4.45, "dedaca")
    for x, z in [(1.461, 4.59), (9.469, 4.572), (12.293, 0.315)]:
        for j in range(4):
            box(x, 0.764, z + j * 0.421, 1.261, 0.543, 0.048, steel)
            for i in range(3):
                for k in range(4 if not far else 1):
                    box(
                        x - 0.393 + i * 0.394,
                        0.727,
                        z + 0.056 + j * 0.421 + 0.057 * k,
                        0.356,
                        0.322,
                        0.056,
                        choice(["233e56", "788eab", "b3ab8b", "93635a"]),
                    )
    for i in range(24):
        t = i * 0.2618

        def rim(t):
            return (5.134 + 1.086 * cos(t), 0.408, 1.494 + 1.086 * sin(t))

        beam(rim(t), rim(t + 0.2618), 0.052, "a17c4a")
        if i % 2 == 0:
            beam((5.134, 0.408, 1.494), rim(t), 0.028, "cfb992")
    for a in [1.44, 6.522, 10.849, 14.115]:
        box(a, 1.633, 1.942, 1.188, 0.041, 0.053, steel)
        for j in range(7):
            garment(
                a - 0.463 + j * 0.149,
                1.637,
                0.853,
                0.229,
                1.074,
                choice(["824327", "867654", "334359", "855448", "536456"]),
            )
    for x in [7.344, 8.674]:
        box(x, -0.04, 1.65, 0.057, 0.064, 2.764, steel)
        box(x + (1 if x < 8 else -1) * 0.16, -0.081, 1.499, 0.039, 0.046, 0.616, white)
    box(8.009, -0.042, 2.976, 1.389, 0.092, 0.056, steel)
    for x in [12.356, 14.158]:
        box(x, 1.588, 5.951, 1.742, 0.101, 2.81, "!96b3be")
    box(7.852, 1.556, 5.882, 0.892, 0.172, 2.697, "!98bcc8")
    for i in range(4):
        lathe(
            9.047 + i * 0.404,
            0.337,
            5.475,
            [(0.152, 0), (0.17, 0.221), (0.086, 0.301)],
            choice(["db9c6c", "6284a7", "dbb887"]),
            8,
        )
    for j in range(2):
        step(0.676, 15.276, -0.084 - j * 0.272, 0.242 - j * 0.114)
    export("trends", 15.99, 15.346, 14.112)
