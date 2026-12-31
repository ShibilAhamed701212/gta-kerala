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
                    "7c7771",
                )


for far in [False, True]:
    start(3.975, 0, far)
    blue = "204562"
    rooms([0, 4.19], 2.629, 8.41, "#968774", floor=0.406)
    rooms([4.19, 7.95], 2.29, 8.41, "#bdbab0", floor=0.163)
    box(2.095, 4.205, 3.65, 4.19, 8.41, 2.042, "a95b53")
    box(6.07, 4.205, 3.56, 3.76, 8.41, 2.54, "d2cec4")
    for x, w in [(1.304, 0.78), (3.45, 1.082)]:
        box(x, -0.062, 3.746, w, 0.128, 0.86, "202c2e")
        glazing(x - w * 0.5, x + w * 0.5, -0.143, 3.319, 0.869, steel)
        box(x, -0.052, 4.357, w, 0.104, 0.364, "555c57")
    for x in [4.626, 5.223, 5.791, 6.285]:
        box(x, -0.003, 3.612, 0.012, 0.016, 2.09, "817d75")
    box(5.975, -0.059, 3.786, 0.691, 0.142, 1.05, blue)
    box(5.975, -0.132, 3.803, 0.533, 0.041, 0.849, "293235")
    for i in range(6):
        box(5.731 + i * 0.096, -0.163, 3.462, 0.017, 0.036, 0.228, coal)
    box(5.975, -0.162, 3.569, 0.533, 0.04, 0.023, coal)
    for j in range(7):
        box(7.235, -0.083, 2.763 + j * 0.263, 1.368, 0.179, 0.242, "74544e")
    box(3.975, 4.205, 4.851, 7.95, 8.41, 0.09, "#968774")
    lean(-0.17, 8.88, -1.412, 5.152, 10.01, 0.24, "487497")
    for x in [0.028, 4.165, 7.898]:
        box(x, -0.131, 4.765, 0.091, 0.105, 0.78, steel)
        beam((x, -0.109, 4.49), (x, -1.336, 5.108), 0.074, steel)
    box(4.355, -1.415, 5.103, 9.06, 0.092, 0.146, "296391")
    board(2.092, -0.39, 2.715, 4.179, 0.71, 0)
    board(6.155, -0.58, 2.305, 3.59, 0.69, 1)
    letters("Modern", 6.293, -0.643, 2.369, 1.401, 0.262, "e5dec9", True)
    lean(0, 4.153, -0.735, 2.243, 0.747, 0.103, "42788e")
    for i in range(3):
        step(1.426, 2.944, -0.178 - 0.297 * i, 0.391 - 0.128 * i, "a9a8a1")
    for x in [0.154, 2.308, 4.005]:
        box(x, -0.018, 1.351, 0.086, 0.14, 1.928, blue)
    counter(0.154, 1.703, 0.189, 0.921, "583c26", False, z=0.407)
    counter(2.427, 3.501, 0.564, 0.89, "817665", False, z=0.407)
    counter(3.132, 4.059, -0.251, 0.778, "185690", False, z=0.123)
    for j in range(2):
        for i in range(9):
            x = 0.255 + i * 0.153
            y = 0.075 if not j else -0.362
            z = 1.329 if not j else 0.024
            lathe(
                x,
                y,
                z,
                [(0.056, 0), (0.057, 0.194), (0.022, 0.249), (0.023, 0.284)],
                choice(["1b6045", "653025", "224737"]),
                7,
            )
            lathe(
                x,
                y,
                z + 0.056,
                [(0.058, 0), (0.058, 0.102)],
                "1e5d9a" if j else choice(["be3e38", "237d48"]),
                7,
            )
    for x in [2.976, 3.172, 3.39, 3.725, 3.86, 4.01]:
        for j in range(5):
            box(
                x,
                -0.341,
                1.925 - j * 0.141,
                0.124,
                0.07,
                0.138,
                choice(["2a5783", "954427", "377152", "cb833b", "608baa"]),
            )
    for a, b in [(0.24, 4), (4.415, 7.744)]:
        box((a + b) / 2, 2.151, 1.221, b - a, 0.12, 1.973, "242222")
    for a, b in [(4.401, 5.451), (6.466, 7.678)]:
        rack(a, b, 1.414, 0.238, 5, 8, ["4e534c", "334751", "734637", "967f62"])
    for x in [4.79, 6.956]:
        counter(x - 0.351, x + 0.351, 0.037, 0.693, "785838", z=0.167)
        for i in range(7):
            box(
                x + random.uniform(-0.042, 0.042),
                -0.094,
                0.88 + 0.031 * i,
                0.446,
                0.306,
                0.031,
                choice(["afae9d", "878273", "c7bfa8", "717984"]),
            )
        beam((x - 0.36, -0.578, 0.488), (x + 0.36, -0.578, 0.805), 0.046, steel)
        for i in range(5):
            box(
                x - 0.268 + 0.126 * i,
                -0.567,
                0.653 + 0.055 * i,
                0.124,
                0.167,
                0.168,
                choice(["e8dece", "9ca9b2", "c7b79b"]),
            )
    box(6.119, -0.305, 1.894, 3.452, 0.039, 0.041, steel)
    for i in range(9):
        x = 4.778 + i * 0.366
        z = random.uniform(1.109, 1.556)
        box(x, -0.303, (z + 2.215) / 2, 0.023, 0.029, 1.574 - z, steel)
        c = choice(["a13436", "274a65", "20242c", "524942"])
        lathe(
            x,
            -0.292,
            z,
            [(0.109, 0), (0.139, 0.045), (0.132, 0.255), (0.066, 0.338)],
            c,
            8,
        )
        box(x, -0.407, z + 0.123, 0.186, 0.064, 0.123, c)
        box(x, -0.439, z + 0.172, 0.133, 0.021, 0.016, steel)
    for x in [4.898, 5.156, 6.656, 6.844, 7.157]:
        for j in range(4):
            box(
                x,
                -0.402,
                1.316 - j * 0.119,
                0.139,
                0.04,
                0.111,
                choice(["235682", "39708b", "828982", "4e6655"]),
            )
            box(x, -0.429, 1.301 - j * 0.119, 0.111, 0.02, 0.023, "cbbfa7")
    for x in [2.976, 3.172, 3.39, 3.725, 3.86, 4.01]:
        for j in range(5):
            box(x, -0.382, 1.924 - j * 0.141, 0.084, 0.019, 0.058, "a5a396")
            box(x, -0.382, 1.863 - j * 0.141, 0.122, 0.012, 0.01, iron)
    box(7.977, -0.593, 2.502, 0.059, 0.057, 5.004, steel)
    box(6.107, -0.262, 2.323, 3.478, 0.522, 0.627, blue)
    export("modern", 7.95, 8.41, 5.25)
