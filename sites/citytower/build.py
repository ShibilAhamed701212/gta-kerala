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


def cond(x, y, z, side=False):
    def unit(dx, d, w, h, c):
        if side:
            box(x - d, y + dx, z, 0.421, w, h, c)
        else:
            box(x + dx, y - d, z, w, 0.421, h, c)

    unit(0, 0.234, 0.842, 0.565, "c5c3b7")
    if side:
        box(x - 0.461, y - 0.097, z, 0.055, 0.439, 0.436, "565750")
        for j in range(7):
            box(x - 0.49, y - 0.097, z - 0.181 + j * 0.06, 0.04, 0.456, 0.018, "89867a")
    else:
        lathe(x - 0.113, y - 0.438, z, [(0.221, 0), (0.222, 0.034)], "535a58", 14, True)
        for j in range(7):
            box(x - 0.116, y - 0.48, z - 0.18 + j * 0.06, 0.403, 0.012, 0.012, steel)
    for a in [-0.3, 0.3]:
        if side:
            box(x - 0.233, y + a, z - 0.321, 0.523, 0.052, 0.052, iron)
        else:
            box(x + a, y - 0.242, z - 0.319, 0.055, 0.497, 0.054, iron)


def panes(a, b, y, z, h, n, c):
    box((a + b) / 2, y, z + h / 2, b - a, 0.141, h, "252a29")
    for j in range(n):
        w = (b - a) / n
        x = a + w * (j + 0.5)
        box(x, y - 0.078, z + h / 2, w - 0.059, 0.029, h - 0.084, c)
        if not far:
            for i in range(5):
                box(
                    x + w * (i - 2) / 6,
                    y - 0.099,
                    z + h / 2,
                    0.016,
                    0.021,
                    h - 0.101,
                    "545956",
                )
    for t in [z + 0.013, z + h - 0.425, z + h - 0.017]:
        box((a + b) / 2, y - 0.112, t, b - a, 0.062, 0.059, "252626")


def flank(y, z, w, h):
    box(-0.046, y, z, 0.113, w, h, "303438")
    for i in [-1, 0, 1]:
        box(-0.119, y + i * w * 0.276, z, 0.041, 0.236 * w, h - 0.067, "666664")
    box(-0.149, y, z + h * 0.201, 0.044, w, 0.058, iron)


def balcony(z):
    box(8.424, -1.003, z, 6.294, 0.994, 0.201, "#e0dccd")
    for x in [5.304, 11.555]:
        box(x, -1.015, z + 0.598, 0.029, 0.951, 0.032, coal)
        for y in [-1.471, -1.193, -0.837, -0.578]:
            box(x, y, z + 0.351, 0.029, 0.029, 0.50, coal)
    for i in range(4):
        x = 6.082 + 1.559 * i
        for j in range(2 if far else 5):
            w = 1.494 - j * 0.278
            h = 0.493 - j * 0.093
            box(x, -1.478, z + 0.101 + h, w, 0.029, 0.024, coal)
            for k in [-1, 1]:
                box(x + w * 0.5 * k, -1.478, z + 0.101 + h / 2, 0.023, 0.029, h, coal)


for far in [False, True]:
    start(0.605, -0.55, far)
    c = "#e0dccd"
    rooms([0, 11.36], 3.91, 15.152, c, floor=0.147)
    box(2.702, 0.11, 1.951, 5.404, 0.238, 3.606, c)
    box(11.019, 0.119, 1.951, 0.628, 0.254, 3.609, c)
    box(5.68, 7.576, 12.747, 11.36, 15.152, 17.674, c)
    box(8.378, -0.335, 12.732, 5.964, 0.67, 17.644, c)
    box(2.706, 0.015, 12.718, 5.371, 0.062, 17.617, c)
    box(2.627, -0.081, 0.562, 5.229, 0.162, 0.936, "3a302c")
    for j in range(6):
        box(2.627, -0.167, 0.163 + j * 0.154, 5.213, 0.021, 0.014, coal)
    letters("CITY TOWER", 2.687, -0.119, 2.663, 2.792, 0.478, "413c33")
    letters("HOTEL", 2.691, -0.115, 2.003, 1.184, 0.334, "413c33")
    box(2.74, -0.588, 3.944, 5.512, 1.222, 0.513, c)
    box(9.509, -0.918, 3.967, 8.361, 1.956, 0.611, c)
    box(1.263, -1.242, 4.37, 0.24, 0.126, 0.136, iron)
    box(5.524, -0.317, 2.088, 0.434, 0.634, 3.479, c)
    box(8.161, -0.298, 2.021, 4.814, 0.651, 2.738, "151717")
    for a, b in [(5.803, 7.232), (9.047, 10.668)]:
        glazing(a, b, -0.686, 0.688, 2.736, "624333")
    for x in [5.813, 7.232, 9.049, 10.578]:
        box(x, -0.692, 2.106, 0.091, 0.163, 2.851, "634736")
    for j in range(4):
        step(5.636, 10.744, -0.822 - j * 0.294, 0.684 - 0.162 * j, "4a413b")
    for x in [5.717, 10.651]:
        beam((x, -2.091, 0.986), (x, -0.705, 1.667), 0.043, steel)
        for j in range(5):
            box(x, -2.091 + j * 0.345, 0.517 + j * 0.169, 0.036, 0.036, 0.935, steel)
    panes(5.814, 10.542, -0.711, 5.024, 1.969, 6, "363733")
    if not far:
        for i in range(26):
            for j in range(8):
                x = 5.933 + 0.178 * i
                z = 5.144 + 0.171 * j
                for k in [-1, 1]:
                    beam(
                        (x - 0.091, -0.859, z - 0.096 * k),
                        (x + 0.091, -0.859, z + 0.096 * k),
                        0.011,
                        "655c50",
                    )
    # Gently splayed return, constrained by the two oblique views
    block(
        [
            (x, y, z)
            for z in (0, 21.55)
            for x, y in [(-0.004, 0), (0.07, 0), (0.07, 6.424), (-4.218, 6.424)]
        ],
        c,
    )
    idx = len(mesh.parts["fabric"][0])
    for i in range(5):
        z = 7.448 + i * 3.222
        box(2.634, -0.046, z - 0.511, 5.589, 0.087, 0.058, "b7b0a0")
        if i < 4:
            balcony(z)
            panes(5.928, 8.534, -0.713, z + 0.891, 1.921, 4, "838989")
            cond(9.535, -0.671, z + 2.252)
        flank(1.131, z - 1.563, 1.595, 1.81)
        flank(5.012, z - 1.753, 1.745, 1.91)
        box(-0.547, 1.225, z - 0.551, 1.118, 2.592, 0.171, c)
        cond(-0.004, 1.663, 2.466 + i * 3.222, True)
    flank(0.985, 3.116, 1.531, 0.542)
    box(-0.411, 1.174, 3.611, 0.963, 2.414, 0.132, c)
    box(-0.078, 3.13, 10.607, 0.091, 0.091, 21.181, "a59c86")
    verts = mesh.parts["fabric"][0]
    for i in range(idx, len(verts)):
        x, y, t = verts[i]
        if x + mesh.X < 0.34 and y + mesh.Y > 0:
            verts[i] = (x - 0.657 * (y + mesh.Y), y, t)
    for x in [7.271, 8.155, 9.052]:
        box(x, -0.694, 1.994, 0.052, 0.061, 2.564, "654332")
        box(x, -0.736, 1.691, 0.023, 0.035, 0.528, "af8959")
    box(8.134, -0.682, 3.186, 4.785, 0.128, 0.119, oak)
    for i in range(4):
        box(8.112, -0.693, 0.765 + i * 0.158, 1.637, 0.053, 0.026, "383638")
    for j in range(5):
        box(11.543, -0.103, 6.542 + 3.219 * j, 0.711, 1.132, 0.145, c)
    rooms([-10.15, 0], 3.4, 15.152, c, y=6.417)
    box(-5.075, 10.784, 12.491, 10.15, 8.735, 18.182, c)
    for x in [-9.992, -6.043, -2.414, -0.159]:
        box(x, 6.098, 10.718, 0.287, 0.676, 21.436, c)
    for i in range(6):
        z = 3.27 + 2.991 * i
        box(-5.075, 6.077, z, 10.157, 0.756, 0.259, c)
        panes(-9.572, -6.563, 6.331, z + 0.438, 2.156, 3, "46494a")
        panes(-5.641, -2.888, 6.331, z + 0.438, 2.156, 3, "535356")
        panes(-2.048, -0.541, 6.331, z + 0.438, 2.156, 2, "474545")
    shutter(-5.201, 6.677, 1.71, 8.797, 3.051, "534f48")
    export("citytower", 21.51, 15.702, 21.584)
