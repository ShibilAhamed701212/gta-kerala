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


for far in [False, True]:
    start(7.115, 0, far)
    rooms([0, 2.273, 7.926, 14.23], 3, 8.48, "#bdbab0", floor=0.206)
    box(7.115, 4.17, 4.094, 14.23, 8.592, 2.507, "#968774")
    box(7.115, 4.132, 5.343, 14.39, 8.756, 0.144, "#bdbab0")
    for x in [0.146, 7.934, 14.06]:
        box(x, 0.093, 4.501, 0.191, 0.561, 1.722, "b48b78")
    shutter(1.172, 0.091, 1.392, 1.987, 2.379, "c29761")
    step(0.015, 2.281, -0.119, 0.172)
    board(1.269, -0.32, 3.271, 2.178, 1.182, 0)
    box(0.123, -0.051, 1.417, 0.236, 0.229, 2.781, "b73627")
    box(1.137, 0.014, 2.608, 2.079, 0.281, 0.112, "693624")
    box(2.31, -0.177, 2.299, 0.143, 0.153, 0.303, steel)
    cable((2.239, -0.211, 2.647), (2.36, -0.241, 2.367), 0.102)
    box(5.051, -0.159, 3.051, 5.683, 0.286, 0.784, "4b4544")
    box(5.051, -0.169, 3.471, 5.708, 0.304, 0.065, "ece7da")
    box(5.018, -0.188, 4.292, 5.672, 0.159, 1.552, "812935")
    for i in range(4):
        x = 2.942 + i * 1.385
        box(x, -0.291, 4.32, 1.31, 0.081, 1.342, "252839" if i % 2 == 0 else "873239")
        for j in range(1 if far else 3):
            for k in range(12):

                def pt(t):
                    return (
                        x + 0.071 * (t - 6),
                        -0.345,
                        4.154 + 0.013 * (t - 6) ** 2 + 0.081 * j,
                    )

                beam(pt(k), pt(k + 1), 0.023, "e0b866")
        dial(x, -0.364, 4.122, 0.139)
    letters("MS Jewellery", 5.291, -0.338, 3.082, 3.2, 0.377, white, True)
    board(3.32, -0.387, 3.09, 0.372, 0.373, 3)
    board(7.365, -0.421, 3.858, 0.831, 0.578, 4)
    side(2.649, -0.833, 3.248, 1.191, 0.473, 1, -1)
    for z in [3.107, 3.402]:
        box(2.737, -0.692, z, 0.055, 1.212, 0.055, iron)
    for x, w in [(2.327, 0.205), (4.687, 0.283), (7.682, 0.341)]:
        box(x, 0.137, 1.423, w, 0.345, 2.79, white)
    box(5.041, -0.072, 0.149, 5.492, 0.476, 0.298, "52413e")
    step(2.807, 4.813, -0.529, 0.143, "824c3a")
    box(5.062, 2.362, 1.507, 5.29, 0.154, 2.501, "!9c663b")
    for a, b in [(2.464, 4.53), (4.836, 7.49)]:
        mid = (a + b) / 2
        glazing(a, b, -0.018, 0.294, 2.383, "4b4741")
        board(mid, -0.097, 0.546, b - a, 0.483, 2)
        counter(a + 0.031, b - 0.026, 0.648, 0.798, "!875139", True, 0.293)
        for j in range(1 if far else 3):
            x = a + (j + 0.5) * (b - a) / 3
            box(x, 1.733, 1.69, (b - a) / 3 - 0.042, 0.417, 1.148, "!e9b65f")
            box(x, 1.517, 1.69, (b - a) / 3 - 0.131, 0.044, 1.027, "!34212a")
            for k in range(1 if far else 3):
                for i in range(10):

                    def q(t):
                        return (
                            x + (t - 5) * 0.043,
                            1.46,
                            1.306 + 0.181 * k + 0.016 * (t - 5) ** 2,
                        )

                    beam(q(i), q(i + 1), 0.021, "!fec15b")
                dial(x, 1.447, 1.297 + k * 0.181, 0.047)
        for i in range(8):
            x = a + 0.17 + i * (b - a - 0.322) / 7
            lathe(
                x, 0.504, 0.862, [(0.078, 0), (0.099, 0.114), (0.044, 0.174)], "!972e24"
            )
            dial(x, 0.395, 0.952, 0.052)
            lathe(x, 0.721, 2.595, [(0.051, 0), (0.051, 0.024)], "!ffed9d")
    box(3.291, 0.409, 1.302, 1.747, 0.081, 0.538, "b59978")
    box(11.076, -0.225, 3.288, 6.301, 0.438, 0.857, "393a3e")
    letters("DREAM TEX", 11.169, -0.471, 3.263, 4.607, 0.451, "d2c9bd", True)
    box(11.063, 0.045, 4.517, 6.244, 0.45, 1.601, "625353")
    counter(9.106, 12.539, 0.111, 0.889, "794a2b", False, 0.206)
    for j in range(8):
        box(8.436 + j * 0.669, -0.092, 2.853, 0.194, 0.144, 0.041, "!f3e4c3")
    for i in range(20):
        x = 9.163 + i * 0.174
        c = choice(["365989", "8c3346", "624651", "3c706f", "344961", "bc9a7d"])
        beam((x, -0.051, 1.159), (x - 0.047, -0.407, 0.634), 0.178, c, 0.063)
        for k in range(1 if far else 3):
            t = 0.351 + 0.221 * k
            box(
                x - 0.047 * t,
                -0.097 - 0.356 * t,
                1.158 - 0.525 * t,
                0.17,
                0.021,
                0.017,
                "c3b8b3",
            )
    for j in range(1 if far else 3):
        for i in range(10):
            box(
                9.392 + i * 0.298,
                0.123,
                1.134 + j * 0.071,
                0.283,
                0.316,
                0.064,
                choice(["b85931", "c4aa78", "553448", "a7ac99"]),
            )
    for i in range(6):
        x = 10.016 + 0.369 * i
        box(
            x,
            -0.236,
            2.344,
            0.308,
            0.092,
            0.872,
            choice(["e6dda8", "e3bfc7", "445888", "944628"]),
        )
        dial(x, -0.301, 2.228, 0.053)
    for i, x in enumerate([12.556, 13.365]):
        garment(x, -0.091, 1.237, 0.491, 1.396, ["384163", "ab5142"][i])
        for j in range(0 if far else 14):
            for k in range(4):
                box(
                    x - 0.146 + k * 0.099,
                    -0.296,
                    1.27 + j * 0.096,
                    0.028,
                    0.038,
                    0.034,
                    "d6b0a3",
                )
    for i in range(22):
        box(
            8.293 + i * 0.25,
            1.852,
            1.824,
            0.231,
            0.155,
            1.51,
            choice(["!5e956f", "!cab894", "!9f7362", "!7799aa"]),
        )
    for j in range(2):
        for i in range(10):
            box(
                8.11 + i * 0.083,
                0.152,
                0.631 + j * 0.682,
                0.077,
                0.643,
                0.645,
                choice(["923c43", "4e6c91", "86903e", "374e55"]),
            )
    # details
    box(7.116, 4.228, 2.942, 14.245, 8.494, 0.283, "#bdbab0")
    box(11.187, 2.194, 1.426, 5.829, 0.081, 2.662, "!744929")
    for j in range(1 if far else 3):
        for i in range(5):
            box(
                12.436 + i * 0.178,
                1.623,
                0.958 + j * 0.269,
                0.167,
                0.168,
                0.23,
                choice(["!672727", "!b29458", "!f2d6ad", "!295682"]),
            )
    for i in range(0 if far else 21):
        x = 9.12 + i * 0.175
        z = 0.529 + 0.112 * sin(i * 4)
        c = choice(["324569", "7c3248", "633b40", "446a6e", "364674"])
        beam((x - 0.045, -0.411, 0.671), (x - 0.082, -0.424, z), 0.123, c, 0.05)
        if not far:
            beam(
                (x - 0.031, -0.108, 1.132), (x - 0.071, -0.454, 0.602), 0.008, "d2bcac"
            )
            for j in range(3):
                beam(
                    (x - 0.12 + j * 0.042, -0.429, z),
                    (x - 0.131 + j * 0.042, -0.443, z - 0.055),
                    0.008,
                    "a08e72",
                )
    for i in range(11):
        x = 2.666 + i * 0.419
        lathe(x, 0.291, 2.544, [(0.052, 0), (0.051, 0.083)], "!ffdb93")
    for i in range(4):
        box(7.079, 1.279, 1.339 + i * 0.221, 0.514, 0.144, 0.207, "!822323")
        for j in range(5):
            dial(6.888 + j * 0.089, 1.192, 1.352 + i * 0.221, 0.031)
    for i in range(4):
        box(2.546 + i * 0.268, 0.21, 0.846, 0.222, 0.223, 0.199, "!ae2822")
    for i in range(4):
        box(13.596 + i * 0.091, 0.217, 1.282, 0.065, 0.071, 1.895, "58443b")
    export("msjewel", 14.23, 8.48, 5.4)
