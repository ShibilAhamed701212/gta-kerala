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
    start(10.27, 0, far)
    rooms([0, 4.63, 7.51], 2.97, 9.47, plaster)
    box(3.755, 4.735, 5.34, 7.51, 9.47, 4.74, "#c9b999")
    shutter(2.294, 0.065, 1.462, 4.23, 2.649, "776555")
    for x in [5.64, 6.99]:
        box(x, -0.071, 6.44, 0.799, 0.152, 1.44, "975c46")
        box(x, -0.153, 6.44, 0.641, 0.021, 1.243, "634238" if x < 6 else "554f42")
        for i in range(5):
            box(x - 0.294 + i * 0.145, -0.18, 6.44, 0.025, 0.04, 1.25, "855744")
    for i in range(14):
        x = 3.307 + i * 0.288
        box(x, -0.03, 7.421, 0.24, 0.068, 0.232, "433932")
        for k in [-1, 1]:
            beam(
                (x - 0.11, -0.071, 7.421 - 0.11 * k),
                (x + 0.11, -0.071, 7.421 + 0.11 * k),
                0.025,
                "8a7a68",
            )
    lathe(4.129, -0.017, 6.411, [(0.305, 0), (0.305, 0.077)], "cda75a", 20, True)
    letters("PRINT", 4.129, -0.123, 6.417, 0.413, 0.166, coal)
    board(4.467, -0.38, 5.625, 5.966, 1.39, 0)
    lean(0.14, 7.497, -1.22, 4.11, 1.24, 0.771, "aa9079")
    for i in range(21):
        x = random.uniform(3.07, 7.39)
        beam(
            (x, -1.211, 4.121),
            (x, -0.187, 4.749),
            random.uniform(0.034, 0.134),
            choice(["845944", "965645", "855743"]),
            0.028,
        )
    board(3.645, -0.287, 3.104, 7.441, 1.17, 1)
    rack(
        5,
        7.31,
        0.519,
        0.205,
        8,
        12,
        ["d5cbb1", "cbcdba", "528787", "818858", "9385a4"],
        0.299,
    )
    counter(4.99, 7.348, 0.184, 1.001, "c0baa2")
    rack(
        5.06, 7.24, -0.022, 0.256, 3, 7, ["b1b6c3", "357e86", "705279", "c7d8ac"], 0.241
    )
    glazing(5, 7.29, -0.204, 1.976, 0.541, milk)
    for x in [5.02, 5.406, 6.874, 7.3]:
        box(x, -0.196, 1.59, 0.057, 0.06, 1.014, milk)
    box(6.155, 0.024, 1.573, 1.421, 0.027, 0.753, "211f1c")
    rooms([7.51, 11.443], 3.41, 9.99, "#bdbab0")
    box(9.476, 5.61, 5.334, 3.933, 8.76, 3.848, "#bdbab0")
    for x in [7.624, 11.328]:
        box(x, 0.609, 5.292, 0.225, 1.262, 3.764, "495563")
    box(9.476, 0.692, 6.905, 3.933, 1.44, 0.609, "6a7b85")
    box(9.476, 1.145, 5.261, 3.54, 0.19, 1.908, "162327")
    for x in [9.224, 10.541]:
        box(x, 0.12, 5.165, 0.738, 0.07, 1.008, "478394")
        box(x, 0.072, 5.157, 0.661, 0.039, 0.909, "49717b")
        box(x, 0.048, 5.153, 0.651, 0.019, 0.037, "7899a3")
    glazing(7.764, 11.201, -0.056, 4.54, 1.284, "242f39")
    board(9.973, -0.116, 6.35, 3.62, 0.766, 2)
    lean(7.626, 12.324, -0.681, 6.691, 0.71, 0.076, "6e7b84")
    board(9.565, -0.202, 4.26, 3.55, 0.702, 3)
    board(9.48, -0.301, 2.907, 3.899, 0.877, 5)
    board(9.28, -0.83, 3.515, 4.52, 1.15, 4)
    for x in [7.89, 11.222]:
        beam((x, -0.781, 3.603), (x, 0.134, 3.595), 0.079, iron)
    box(7.981, 0.47, 0.879, 0.881, 0.961, 1.472, "157e94")
    letters("Milky Mist", 7.973, -0.041, 1.408, 0.636, 0.146, milk, True)
    counter(9.3, 11.113, 0.244, 0.748, "825c39")
    rack(9.38, 10.116, -0.044, 0.24, 2, 6, ["235349", "723435", "64552d"], 0.253)
    for i in range(8):
        lathe(
            9.426 + i * 0.19,
            0.083,
            0.898,
            [(0.082, 0), (0.079, 0.216), (0.043, 0.254), (0.038, 0.302)],
            choice(["775035", "794726", "5b572f"]),
            8,
        )
    for i in range(4):
        for j in range(7):
            box(
                8.38 + i * 0.114 + 0.03 * j,
                -0.113,
                2.116 - 0.104 * j,
                0.106,
                0.056,
                0.11,
                choice(["5e9291", "9ea674", "797e40"]),
            )
    for i in range(5):
        x = 8.678 + i * 0.447
        for j in range(4):
            lathe(
                x,
                1.683,
                0.398 + j * 0.421,
                [(0.161, 0), (0.184, 0.114), (0.151, 0.247), (0.087, 0.303)],
                choice(["514735", "35271d", "3a3534", "514029"]),
                8,
            )
    for j in range(4):
        box(9.567, 1.68, 0.373 + j * 0.421, 2.386, 0.417, 0.052, oak)
    for i in range(3):
        for j in range(6):
            box(
                8.713 + i * 0.132,
                0.344,
                2.271 - j * 0.161,
                0.114,
                0.072,
                0.139,
                choice(["824b32", "8e7f51", "716734"]),
            )
    for i in range(8):
        lathe(
            9.426 + i * 0.19,
            0.083,
            1.015,
            [(0.081, 0), (0.081, 0.092)],
            choice(["aa8b64", "614929", "b79358"]),
            8,
        )
    box(9.476, 2.477, 1.56, 3.61, 0.213, 2.817, "261e19")
    for j in range(18):
        box(
            11.911,
            0.119 + j * 0.249,
            0.095 * (j + 1),
            0.94,
            0.25,
            0.19 * (j + 1),
            "#968774",
        )
    box(11.911, 7.155, 1.71, 0.943, 5.35, 3.42, "#bdbab0")
    box(11.911, 9.72, 5.04, 0.943, 0.22, 3.24, plaster)
    lean(11.454, 12.43, -0.41, 3.804, 0.487, 0.131, "b57568")
    rooms([12.38, 20.54], 3.16, 10.21, "#bdbab0")
    box(16.46, 5.105, 5.331, 8.16, 10.21, 4.342, "22637a")
    shutter(16.46, 0.15, 1.545, 7.738, 2.796, "296080")
    board(16.46, -0.281, 4.54, 8.144, 3.18, 6)
    board(16.46, -0.163, 6.788, 8.144, 1.314, 7)
    lean(12.386, 20.54, -0.49, 2.768, 0.505, 0.167, "ad7355")
    export("padmas", 20.54, 10.21, 7.71)
