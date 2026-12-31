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


def arc(t):
    return 4.746 + 0.487 * (1 - t * t)


for far in [False, True]:
    start(8.02, 0, far)
    sky = "afcbd0"
    metal = "535966"
    gold = "d5aa62"
    rooms([0, 16.04], 7.682, 13.943, "#bdbab0", floor=1.049)
    box(8.02, 6.972, 11.246, 16.04, 13.943, 7.128, "306895")
    for a, b in [(0, 5.506), (10.126, 16.04)]:
        box((a + b) / 2, 0.166, 3.862, b - a, 0.362, 7.724, sky)
        for z in [1.176, 2.33, 3.467, 4.36, 5.244, 6.29, 7.253]:
            box((a + b) / 2, -0.025, z, b - a, 0.021, 0.023, "628284")
        for j in range(5):
            box(a + j * (b - a) / 4, -0.031, 3.862, 0.019, 0.025, 7.723, "678082")
    for n, x in enumerate([12.792, 2.873]):
        board(x, -0.083, 2.331, 4.016, 2.292, n)
    for n, x in enumerate([12.749, 2.788]):
        board(x, -0.081, 6.256, 1.304, 2.019, n + 2)
        for k in [-1, 1]:
            for j in [0, 1]:
                board(
                    x + 1.233 * k, -0.079, 5.597 + 1.311 * j, 0.748, 0.651, (n + j) % 4
                )
    for j in range(10):
        box(0.422 + j * 1.667, -0.014, 11.141, 0.024, 0.034, 5.214, "205374")
    for j in range(4):
        box(8.02, -0.024, 9.618 + j * 1.033, 15.992, 0.025, 0.021, "255a79")
    box(8.02, -0.411, 8.317, 16.14, 1.041, 1.255, metal)
    box(7.934, -0.334, 10.579, 7.943, 0.691, 2.532, "616876")
    for x, w in [(4.533, 1.141), (8.012, 4.411), (11.397, 1.017)]:
        box(x, -0.329, 12.465, w, 0.682, 1.661, "616876")
    letters("SULTHAN", 8.226, -0.777, 10.571, 4.574, 0.618, "e7e7dd")
    letters("DIAMONDS & GOLD", 8.226, -0.764, 9.941, 3.684, 0.256, "e7e7dd", True)
    mesh.group = "signs"
    for j in range(2):
        for i in range(14):

            def curve(k):
                t = k * 0.324 + 1.1 + j * 3.142
                return (
                    8.217 + 0.321 * cos(t),
                    -0.804,
                    11.862 + 0.244 * sin(t) + 0.202 * (1 - 2 * j),
                )

            beam(curve(i), curve(i + 1), 0.074, white)
    mesh.group = "fabric"
    for x in [1.501, 4.138, 11.505, 14.341]:
        beam((x, -0.867, 8.908), (x, -1.49, 9.584), 0.046, iron)
        box(x, -1.49, 9.601, 0.299, 0.258, 0.071, iron)
        box(x, -1.477, 9.561, 0.226, 0.176, 0.031, milk)
    box(7.82, 2.266, 4.254, 4.725, 0.27, 6.513, "233741")
    glazing(5.508, 10.126, 0.014, 1.056, 6.181, "42575a")
    box(7.81, -0.044, 4.749, 4.629, 0.124, 0.391, sky)
    for z in [2.226, 3.323, 4.598]:
        box(7.814, -0.041, z, 4.619, 0.082, 0.042, iron)
    for z in [1.336, 3.406, 4.044]:
        box(7.816, 0.941, z, 3.952, 0.519, 0.094, "664924")
        for j in range(8):
            x = 6.212 + 0.456 * j
            lathe(
                x,
                0.891,
                z + 0.051,
                [(0.094, 0), (0.162, 0.239), (0.093, 0.326)],
                "403126",
                8,
            )
            lathe(x, 0.721, z + 0.187, [(0.085, 0), (0.071, 0.017)], "!eabb5c", 8, True)
    for i in range(6):
        step(5.754, 9.939, -0.134 - i * 0.281, 1.053 - 0.17 * i, "423f3d")
        box(7.846, -0.419 - i * 0.281, 1.04 - 0.17 * i, 4.191, 0.048, 0.034, "ae6a5c")
    for x in [5.767, 9.926]:
        for i in range(11):
            y = -0.093 - 0.166 * i
            z = 2.122 - 0.096 * i - 0.002 * i * i
            box(x, y, z - 0.471, 0.027, 0.029, 0.942, steel)
            if i:
                beam(prev, (x, y, z), 0.049, steel)
            prev = (x, y, z)
    for j in range(24):
        t = j / 12 - 1
        u = (j + 1) / 12 - 1

        def pt(q, y):
            return (7.817 + 2.811 * q, y, arc(q))

        quad(pt(t, -2.702), pt(u, -2.702), pt(u, 0), pt(t, 0), "e6cd96")
        for y in [-2.704, -0.081]:
            beam(pt(t, y), pt(u, y), 0.059, "cbb68a")
        if j % 6 == 0:
            beam(pt(t, -2.722), pt(t, 0), 0.047, "a1855a")
    for x in [5.006, 10.628]:
        beam((x, -2.702, 4.746), (x, 0, 6.279), 0.024, steel)
    for k in [-1, 1]:
        x = 7.819 + k * 1.416
        box(x, -0.291, 2.108, 0.094, 0.113, 2.163, "9a2121")
        for i in range(5):
            beam(
                (x, -0.263, 2.139),
                (x + i * k * 0.085, -0.263, 3.133),
                0.087,
                gold if i > 2 else "ab2923",
            )
    for j in range(52):
        t = j / 25.5 - 1
        lathe(
            7.819 + t * 1.61,
            -0.311,
            3.348 - 0.281 * t * t + random.uniform(-0.07, 0.07),
            [(0.099, 0), (0.097, 0.09)],
            choice(["a32221", "ba5c35", "d49342", "6c532b"]),
            7,
            True,
        )
    for x in [7.634, 7.912]:
        box(x, -0.109, 1.963, 0.028, 0.051, 0.672, steel)
    box(7.817, -0.097, 2.367, 4.457, 0.073, 0.146, "753537")
    export("sulthan", 16.04, 13.943, 14.81)
