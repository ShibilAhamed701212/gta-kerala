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
                    "a08e76",
                )


for far in [False, True]:
    start(6, 0, far)
    rose = "c57476"
    rooms([0, 6.58, 12], 3.32, 10.4, plaster, floor=0.23)
    box(6, 5.2, 5.92, 12, 10.4, 5.2, rose)
    box(6, 5.2, 8.55, 12, 10.4, 0.06, "#bdbab0")
    for x in [0.1, 11.9]:
        box(x, 5.2, 8.89, 0.2, 10.4, 0.68, rose)
    box(6, 10.3, 8.89, 11.6, 0.2, 0.68, rose)
    box(6, -0.125, 8.665, 12, 0.45, 1.21, "be7a77")
    for i in range(1, 8):
        box(i * 1.5, -0.352, 8.665, 0.013, 0.009, 1.18, "ab7572")
    letters("Kundadukkam", 6.39, -0.412, 8.596, 6.25, 0.601, milk, True)
    box(6, -0.06, 7.805, 11.94, 0.12, 0.49, "b5aa94")
    for x, w in [(1.45, 1.31), (10.47, 1.69)]:
        box(x, -0.091, 6.96, w, 0.17, 2, coal)
        for j in range(10):
            box(
                x,
                -0.197,
                6.066 + j * 0.19,
                w,
                0.157,
                0.146,
                "b9af97" if j < 4 else "817b70",
            )
    for j in range(7):
        x = 3.185 + 0.842 * j
        for k in range(2):
            box(
                x,
                -0.077,
                6.37 + k * 0.789,
                0.83,
                0.112,
                0.778,
                (
                    "6994a9"
                    if j in (1, 5) and k == 0
                    else choice(["243833", "253539", "324641"])
                ),
            )
            box(x, -0.149, 6.755 + k * 0.789, 0.84, 0.031, 0.026, coal)
        box(x - 0.421, -0.141, 6.77, 0.023, 0.039, 1.58, coal)
    for x in [2.75, 4.65, 6.55, 8.45]:
        box(x, -0.26, 7.815, 0.183, 0.48, 0.49, "b5afa0")
    for a, b, n in [(0, 6.58, 0), (6.58, 12, 1)]:
        x = (a + b) / 2
        box(x, -0.23, 4.45, b - a, 0.46, 2.761, "8b867a")
        board(x, -0.59, 3.77, b - a, 1.28, n)
        board(x, -0.72, 5.29, b - a, 1.524, n + 2)
        box(x, -0.49, 4.469, b - a, 0.57, 0.126, "dbd4bb")
        box(x, -0.304, 3.06, b - a, 0.638, 0.11, iron)
    letters("Sabash", 3.13, -0.656, 3.95, 2.713, 0.756, "be3e47", True)
    letters("Malabar Desserts", 9.72, -0.645, 3.987, 3.99, 0.45, "e0e3de", True)
    mesh.group = "signs"
    for dx in [-0.241, 0.241]:
        box(7.18 + dx, -0.638, 3.793, 0.019, 0.033, 0.493, white)
    for z in [3.54, 4.046]:
        box(7.18, -0.638, z, 0.5, 0.033, 0.019, white)
    for i in range(10):

        def handle(k):
            return (
                7.18 + 0.128 * cos(k * 0.314),
                -0.638,
                4.046 + 0.144 * sin(k * 0.314),
            )

        beam(handle(i), handle(i + 1), 0.019, white)
    mesh.group = "fabric"
    step(0, 12, -0.268, 0.218, "b37758")
    for x in [0.206, 11.71]:
        box(x, -0.064, 1.65, 0.321, 0.144, 2.843, "a44d47" if x < 1 else milk)
    for a, b in [(0.24, 6.45), (6.72, 11.7)]:
        box((a + b) / 2, 2.26, 1.58, b - a, 0.09, 2.71, "171516")
        if a < 1 and not far:
            rack(
                a,
                b,
                1.896,
                1.18,
                4,
                11,
                ["56291f", "301c18", "502c1d", "262223", "52443b"],
                0.348,
            )
        box((a + b) / 2, -0.104, 2.913, b - a, 0.043, 0.04, steel)
    for i, c in enumerate(
        [
            "382132",
            "a32225",
            "1a1720",
            "362837",
            "9e2d31",
            "1c2a54",
            "47373e",
            "188495",
            "831c24",
            "007576",
            "e04b11",
            "b79b83",
            "ac2458",
        ]
    ):
        x = 0.524 + 0.471 * i
        z = 2.34 - random.random() * 0.37 - (0.29 if i in [5, 8, 12] else 0)
        box(x, -0.114, (z + 3.37) * 0.5, 0.021, 0.022, 2.98 - z - 0.39, iron)
        lathe(
            x,
            -0.119,
            z,
            [(0.137, 0), (0.183, 0.05), (0.177, 0.414), (0.104, 0.503)],
            c,
            8,
        )
        if not far:
            box(x, -0.284, z + 0.134, 0.248, 0.049, 0.174, c)
            box(x, -0.311, z + 0.205, 0.238, 0.015, 0.017, steel)
            box(x, -0.299, z + 0.34, 0.078, 0.019, 0.034, milk)
    for i in range(12):
        x = 0.81 + i * 0.155
        box(
            x,
            0.11,
            0.721,
            0.141,
            0.363,
            0.89,
            choice(["27252c", "292932", "343137", "48202a"]),
        )
        box(x, -0.081, 1.058, 0.136, 0.039, 0.051, steel)
    rack(0.68, 2.72, 0.138, 1.2, 1, 9, ["392829", "543e41", "713527", "342c3c"], 0.233)
    for i in range(6):
        x = 3.64 + (i % 2) * 0.139
        z = 1.83 + (i // 2) * 0.203
        lathe(x, -0.28, z, [(0.078, 0), (0.081, 0.04)], "858280", 8, True)
        box(x, -0.331, z, 0.05, 0.026, 0.098, coal)
    for i in range(9):
        x = 8.21 + i * 0.37
        lathe(
            x,
            1.42,
            1.43,
            [(0.117, 0), (0.112, 0.355), (0.086, 0.395)],
            choice(["522d18", "4a3524", "291514"]),
            8,
        )
    box(9.61, 1.42, 1.4, 3.2, 0.36, 0.044, oak)
    rack(
        3.71,
        5.66,
        -0.038,
        0.256,
        5,
        10,
        ["c78274", "bb664b", "dfaf93", "e3cbb9", "ae4350"],
        0.194,
    )
    counter(5.65, 6.48, 0.155, 1.013, steel, z=0.23)
    counter(8.21, 11.48, 0.073, 1.041, "57342c", z=0.23)
    for j in range(2 if not far else 1):
        for i in range(23):
            x = 8.314 + i * 0.137
            y = -0.114 + j * 0.166
            z = 1.27
            lathe(
                x,
                y,
                z,
                [(0.051, 0), (0.053, 0.206), (0.026, 0.25), (0.026, 0.331)],
                choice(["69381b", "763216", "835522", "2b3926"]),
                7,
            )
            if not far:
                lathe(
                    x,
                    y,
                    z + 0.061,
                    [(0.055, 0), (0.055, 0.071)],
                    choice([milk, "b29851", "aa4833"]),
                    7,
                )
    for i in range(4):
        for j in range(7):
            box(
                10.89 + i * 0.127,
                -0.18,
                1.79 + j * 0.128,
                0.115,
                0.088,
                0.119,
                choice(["cf9f1c", "a46510", "d9b655"]),
            )
    export("kundadukkam", 12, 10.4, 9.27)
