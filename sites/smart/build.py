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
        box(t, (d + y) / 2, h / 2, 0.21, d - y, h, paint)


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


blue = "163052"
cream = "#ebca96"
for far in [False, True]:
    start(7.4, 0, far)
    rooms([0, 3.69, 5.685, 11.847, 14.8], 3.12, 8.92, cream)
    box(7.4, 5.018, 4.73, 14.8, 7.803, 3.325, "#efc6ae")
    box(8.22, 0.534, 4.811, 13.166, 1.231, 3.272, "#c9b999")
    roof(-0.263, 14.996, -0.514, 6.294, 0.439)
    for x in [2.7, 4.828, 7.896, 10.29, 13.07]:
        window(x, -0.125, 5.18, 1.09, 1.32, oak)
    for y in [1.612, 4.934, 7.47]:
        box(-0.064, y, 4.98, 0.127, 1.069, 1.664, "483934")
    box(-0.321, 4.436, 3.368, 0.738, 8.944, 0.253, "#c0ac91")
    for y in [0.078, 3.017, 5.945, 8.788]:
        box(-0.571, y, 4.958, 0.24, 0.269, 3.132, cream)
    for z in [3.609, 4.327]:
        box(-0.591, 4.421, z, 0.157, 8.764, 0.081, "796049")
    for j in range(23 if far else 46):
        lathe(
            -0.591,
            0.18 + j * (0.378 if far else 0.189),
            3.608,
            [
                (0.048, 0),
                (0.061, 0.158),
                (0.027, 0.337),
                (0.053, 0.542),
                (0.045, 0.709),
            ],
            "#877965",
            5,
        )
    for a, b, c in [
        (0.391, 1.631, blue),
        (1.921, 3.184, "c9c4b2"),
        (3.49, 5.46, "6d503e"),
        (5.76, 7.006, "726b47"),
        (7.23, 8.699, "654435"),
    ]:
        y = (a + b) / 2
        box(-0.039, y, 1.598, 0.096, b - a, 2.472, c)
        if a > 3.2:
            for j in range(26):
                box(-0.098, y, 0.421 + j * 0.091, 0.043, b - a, 0.022, iron)
        elif a < 1:
            for i in range(4):
                for j in range(9):
                    box(
                        -0.107,
                        a + 0.185 + 0.262 * i,
                        0.721 + 0.189 * j,
                        0.064,
                        0.215,
                        0.149,
                        choice(["!284a6b", "!c7ac55", "!7e8453", "!606566"]),
                    )
            box(-0.157, y, 1.501, 0.022, 1.211, 1.783, "glass")
        else:
            box(-0.16, y, 0.651, 0.241, b - a, 0.862, blue)
    side(-0.533, 2.638, 2.869, 1.578, 0.481, 5, -1)
    for j in range(3):
        beam(
            (-0.443, 2.197 + j * 2.117, 3.024),
            (-0.443, 4.309 + j * 2.117, 3.024),
            0.886,
            "a34532",
            0.078,
        )
    step(0.04, 3.631, -0.212, 0.131)
    box(1.922, 1.882, 1.557, 3.41, 0.172, 2.831, "!9da5a1")
    rack(1.16, 2.598, 1.635, 0.573, 6, 8, ["!6f4247", "!325768", "!283544", "!a98d63"])
    for x in [0.74, 3.058]:
        box(x, 0.527, 1.69, 0.811, 0.418, 2.069, blue)
        for j in range(7):
            box(x, 0.249, 1.04 + 0.199 * j, 0.77, 0.289, 0.022, steel)
            if not far:
                for k in range(5):
                    dial(x - 0.306 + k * 0.153, 0.161, 1.135 + 0.199 * j, 0.066)
        glazing(x - 0.395, x + 0.395, 0.069, 0.97, 1.651, blue)
    for x in [0.325, 3.495]:
        box(x, 0.031, 1.584, 0.121, 0.173, 2.986, blue)
    for a, b, y, n in [(0.414, 1.613, -0.128, 3), (2.084, 3.267, 0.515, 4)]:
        counter(a, b, y, 1.073, blue)
        board((a + b) / 2, y - 0.358, 0.518, b - a, 0.693, n)
        if not far:
            for k in range(11):
                dial(a + 0.064 + k * 0.105, y - 0.193, 1.032, 0.045)
    for x in [0.713, 1.23, 1.735, 2.263, 2.79, 3.303]:
        box(x, 0.789, 2.816, 0.052, 1.511, 0.057, "!ffffe2")
    board(2.005, -0.49, 3.69, 3.23, 1.57, 0)
    board(4.697, -0.47, 3.45, 1.919, 1.084, 1)
    shutter(4.685, 0.017, 2.654, 1.798, 0.534, "921f27")
    counter(3.921, 5.388, 0.499, 0.982, "7e3229")
    box(4.711, 1.16, 1.572, 1.804, 0.186, 1.822, "467781")
    box(4.692, 1.014, 1.422, 1.369, 0.1, 0.608, "28292a")
    lean(0.062, 5.678, -0.847, 4.506, 1.84, 0.303, "784433")
    lean(5.628, 14.891, -1.191, 4.301, 1.761, 0.227, "a16a49")
    for i in range(17):
        h = 0.166 * (i + 1)
        box(6.283, 0.185 + i * 0.244, h / 2, 0.968, 0.251, h, "#c0ac91")
    box(6.845, 2.314, 1.481, 0.135, 4.644, 2.962, "674237")
    shutter(6.315, 0.044, 2.665, 1.02, 0.628, "543c32")
    mesh.group = "signs"
    box(8.745, -0.449, 3.552, 6.21, 0.154, 1.184, "a03e37")
    mesh.group = "fabric"
    letters("FATHIMA GARMENTS", 8.782, -0.563, 3.605, 5.426, 0.638, "e0b44f", True)
    board(13.612, -0.45, 3.016, 2.345, 0.812, 2)
    for x in [5.92, 8.92, 11.55, 13.899]:
        beam((x, -0.476, 4.088), (x, 0.256, 4.276), 0.046, iron)
    counter(7.158, 8.695, 0.274, 1.012, blue)
    board(7.921, -0.076, 0.53, 1.51, 0.732, 6)
    counter(9.635, 11.138, 0.343, 0.921, "ddd5be", False)
    rack(
        7.019, 11.666, 1.86, 0.443, 6, 13, ["!678b91", "!b08162", "!493643", "!d9d4be"]
    )
    box(9.171, -0.113, 2.809, 4.799, 0.037, 0.038, iron)
    for i, c in enumerate(["914264", "e98b49", "293754", "e3cec1", "564554", "c0b29b"]):
        x = 7.388 + i * 0.502
        h = 1.507 if i < 4 else 0.76
        garment(x, -0.159, 2.681 - h, 0.372, h, c, i == 5)
        if not far:
            for j in range(9):
                for k in range(3):
                    box(
                        x + 0.088 * (k - 1) + 0.021 * sin(j),
                        -0.338 + 0.037 * abs(k - 1),
                        2.612 - (j + 0.4) * h / 10,
                        0.025,
                        0.033,
                        0.031,
                        choice(["ecbb8f", "ece1c2", "dd6966"]),
                    )
    for i in range(6):
        box(
            10.325 + i * 0.215,
            -0.146,
            2.368,
            0.179,
            0.074,
            0.542,
            choice(["254269", "b5938a", "e3ddc7"]),
        )
    for i in range(5):
        lathe(
            8.672 + i * 0.176,
            -0.414,
            0.461,
            [(0.022, 0), (0.111, 0.619), (0.043, 0.863), (0.013, 1.021)],
            choice(["a44a26", "6c284b", "21344a"]),
        )
    rack(12.2, 14.46, 1.843, 0.274, 5, 8, ["!804634", "!b4a83a", "!355076"])
    for j in range(2):
        x = 12.086 + j * 1.377
        for k in [-1, 1]:
            box(x + 0.466 * k, -0.031, 0.441, 0.037, 0.482, 0.633, white)
        box(x, -0.031, 0.868, 1.027, 0.551, 0.336, "b18862" if j else white)
        board(x, -0.379, 0.87, 0.41, 0.234, 7)
        for i in range(5):
            garment(
                x - 0.414 + i * 0.221,
                0.28,
                1.679,
                0.183,
                0.521,
                choice(["921e43", "584148", "32405e", "323733"]),
                i % 2,
            )
    for j in range(3):
        for k in [-1, 1]:
            box(
                14.372 + k * 0.073,
                0.095,
                1.264 + j * 0.293,
                0.113,
                0.082,
                0.245,
                ["ee8e85", "458372", "ba5670"][j],
            )
    box(1.924, 0.156, 2.637, 3.051, 0.098, 0.293, "!e4eadc")
    letters("NOKIA", 2.08, 0.082, 2.652, 0.591, 0.119, "233268", True)
    letters("SAMSUNG", 2.947, 0.082, 2.652, 0.687, 0.119, "293974", True)
    board(0.17, -0.045, 2.347, 0.351, 0.831, 3)
    for i in range(8):
        box(1.864, 0.123 + i * 0.163, 2.812, 2.661, 0.054, 0.048, "!fefff6")
    for j in range(9):
        box(
            7.447 + j * 0.132,
            0.066,
            1.041,
            0.121,
            0.22,
            0.091,
            choice(["995133", "557674", "655a85"]),
        )
    for i in range(3):
        box(
            13.133 + i * 0.313,
            0.341,
            1.449,
            0.273,
            0.088,
            0.374,
            ["!c79f3c", "!324675", "!232326"][i],
        )
        box(13.133 + i * 0.313, 0.295, 1.502, 0.154, 0.023, 0.09, "!e4dabf")
    for i in range(6):
        box(
            10.387 + i * 0.209,
            -0.142,
            1.764,
            0.158,
            0.141,
            0.253,
            choice(["932622", "84333f", "25374c"]),
        )
    for y in [1.612, 4.934, 7.47]:
        for i in range(6):
            box(-0.149, y - 0.432 + i * 0.174, 4.975, 0.049, 0.033, 1.644, iron)
        for z in [4.224, 4.981, 5.769]:
            box(-0.159, y, z, 0.063, 1.116, 0.057, oak)
    export("smart", 14.8, 8.92, 6.45)
