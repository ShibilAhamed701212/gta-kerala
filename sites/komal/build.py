import sys, os

sys.path.insert(0, os.getcwd())
from mesh import *

choice = random.choice
iron = "434438"
coal = "1b1e1c"
tin = "89887b"
oak = "564334"


def roof(a, b, y, z, slope):
    mid = y + 4.98
    for side in (1, -1):
        yy = y if side == 1 else mid + 4.98
        block(
            [
                (x, yy + side * t, z + slope * t + dz)
                for dz in [-0.095, 0]
                for x, t in [(a, 0), (b, 0), (b, 4.98), (a, 4.98)]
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
            ],
            "#bdbab0",
        )
    for yy in [y + 0.44, y + 9.52]:
        box((a + b) / 2, yy, z - 0.028, b - a - 0.31, 0.18, 0.43, "#968774")
    for i in range(int((b - a) / 0.54)):
        x = a + 0.26 + i * 0.54
        beam((x, y, z - 0.135), (x, y + 0.99, z + slope - 0.135), 0.084, oak)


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
    box((a + b) / 2, y + 6, h / 2, b - a, 4, h, col)
    service_wall(a, b, y + 8, h, col, a == 37.3, 1)
    box((a + b) / 2, y + 3.98, h / 2, b - a - 0.26, 0.051, h, "161916")
    box((a + b) / 2, y + 2, 0.076, b - a, 4, 0.152, "756c59")
    for x in [a + 0.11, b - 0.11]:
        box(x, y + 2, h / 2, 0.22, 4, h, col)
    box((a + b) / 2, y + 2, h - 0.08, b - a, 4, 0.16, iron)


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


def build():
    start(39.75, 85.7, far)
    for a, b, y, h, e, c, s in [
        (29.4, 37.3, 86.14, 3.15, 6.16, "#c0ac91", 0.29),
        (37.3, 47.1, 86.26, 3.02, 5.72, "#ebca96", 0.41),
        (47.1, 50.1, 86.13, 3.02, 5.65, "#bdbab0", 0.41),
    ]:
        box((a + b) / 2, y + 4, (h + e) / 2, b - a, 8, e - h, c)
        shop(a, b, y, h, c)
        box((a + b) / 2, y + 4, e + 0.16, b - a, 8, 0.46, c)
    roof(29.26, 37.34, 85.36, 6.36, 0.533)
    roof(37.27, 50.18, 85.24, 5.52, 0.545)
    box(33.35, 85.67, 5.66, 7.9, 0.99, 0.51, "#c0ac91")
    for x, w in [(30.04, 1.05), (32.57, 3.78), (35.95, 2.82)]:
        shutter(x, 85.98, 1.58, w, 3.04, "676961" if x < 34 else "49443c")
    shutter(32.57, 86.04, 4.26, 3.78, 2.14, "63645d")
    window(35.55, 86.03, 4.35, 1, 1.24, iron)
    board(32.4, 85.72, 3.73, 4.04, 1.28, 4)
    board(35.89, 84.74, 3.12, 2.84, 1.24, 1)
    board(35.99, 84.78, 2.1, 2.15, 0.81, 3)
    board(35, 85.72, 0.83, 0.61, 1.32, 7)
    for x in (34.68, 37.15):
        beam((x, 84.83, 3.6), (x, 86.24, 4.23), 0.04, iron)
    for x in [29.51, 49.99]:
        box(x, 90.12, 2.809, 0.239, 8.18, 5.618, "#bdbab0")
    for x in (38.72, 40.61):
        window(x, 86.18, 4.51, 0.81, 0.99, "53626a")
    for x in (43.04, 44.88):
        window(x, 86.14, 4.17, 0.74, 1.07, "a3a79d", True)
    window(48.66, 86.02, 4.12, 0.76, 0.94, iron)
    board(44.87, 86.02, 5.09, 0.95, 0.81, 5)
    board(39.62, 84.76, 3.06, 4.53, 1.21, 0)
    canopy(37.25, 42, 84.54, 4.05, 1.8, "928477")
    for x in [37.55, 41.65]:
        box(x, 85.64, 1.58, 0.21, 1.35, 3.16, "#c9b999")
    box(39.62, 85.5, 0.09, 4.1, 1.88, 0.18, "9b8b73")
    box(43.84, 85.7, 3.26, 4.45, 1.57, 0.58, "#968774")
    canopy(41.86, 46.67, 84.8, 3.59, 1.48, "676459")
    for x in (41.94, 45.84):
        box(x, 85.86, 1.49, 0.28, 0.92, 2.98, "#c9b999")
    box(43.9, 86.02, 2.83, 3.9, 0.22, 0.42, "433c32")
    shutter(46.5, 86.45, 2.35, 1.04, 1.45, "423633")
    for i in range(5):
        for j in range(3):
            box(
                46.17 + j * 0.28,
                86.12 + i * 0.16,
                0.13 + i * 0.23,
                0.277,
                0.42,
                0.24,
                ["ab885f", "603e31"][(i + j) % 2],
            )
    canopy(46.76, 50.08, 85.32, 4.44, 0.91, "66675d")
    canopy(46.51, 50.13, 84.97, 3.63, 1.33, "b6b4a1")
    for x in [47.19, 49.54]:
        box(x, 85.7, 4.03, 0.04, 0.05, 0.87, iron)
    for j in range(8):
        beam(
            (45.83 + j * 0.142, 85.33, 3.77),
            (45.83 + j * 0.142, 86.23, 4.34),
            0.142,
            choice(["38718b", "347799"]),
            0.038,
        )
    box(48.59, 86, 4.98, 1.29, 0.07, 0.064, "c6beb0")
    for x in [47.13, 49.94]:
        box(x, 85.8, 1.55, 0.28, 0.53, 3.1, "#bdbab0")
    board(48.58, 85.36, 2.88, 2.86, 0.61, 2)
    box(48.46, 85.86, 0.08, 2.81, 1.37, 0.16, "744234")
    for x in [47.48, 48.27]:
        box(x, 85.515, 1.56, 0.16, 0.018, 0.93, "475656")
    box(48, 85.56, 1.47, 1.66, 0.044, 2.62, "2c3535")
    for x in [47.25, 48.04, 48.83, 49.73]:
        box(x, 85.51, 1.45, 0.059, 0.086, 2.63, coal)
    for z in [0.2, 1.07, 2.1, 2.66]:
        box(48.49, 85.5, z, 2.51, 0.075, 0.055, coal)
    for x in [47.65, 48.43]:
        board(x, 85.45, 0.644, 0.736, 0.78, 6)
    for i in range(3):
        box(
            47.66 + i * 0.788,
            85.54,
            2.36,
            0.732,
            0.054,
            0.42,
            ["837b68", "694641", "8d876d"][i],
        )
    goods()
    for x in [41.82, 45.98, 49.8]:
        box(x, 85.33, 3.34, 0.027, 1.07, 0.038, iron)
    for x in [42.64, 43.62, 44.57, 45.28]:
        for j in range(3):
            z = 0.431 + j * 0.437
            box(x, 87.32, z, 0.657, 0.635, 0.073, "976645")
            for side in [-1, 1]:
                box(x + side * 0.284, 87.33, z - 0.215, 0.051, 0.59, 0.431, "754b34")
    for j in range(4):
        box(49.316, 86.228, 0.45 + 0.462 * j, 0.793, 0.471, 0.04, "bf9b6a")
        for k in range(3):
            box(
                49.078 + k * 0.237,
                86.178,
                0.586 + 0.462 * j,
                0.201,
                0.221,
                0.221,
                ["7b4235", "b69872", "3f4d4c"][k],
            )
    export("komal", 20.7, 8.44, 5.9)


def goods():
    for x, n in [
        (42.38, 4),
        (42.88, 4),
        (43.34, 3),
        (43.98, 3),
        (44.92, 2),
        (45.32, 3),
    ]:
        w = 0.88 if x == 43.98 else 0.435
        for j in range(n):
            c = choice(["39535a", "8c8a7b", "2d5159", "757672"])
            z = 0.38 * j + 0.22
            y = 85.35 + 0.09 * j
            for dx in [-1, 1]:
                for dy in [-1, 1]:
                    if not far or dy < 0:
                        box(
                            x + dx * (w / 2 - 0.022),
                            y + dy * 0.18,
                            z,
                            0.038,
                            0.036,
                            0.37,
                            c,
                        )
            box(x, y, z + 0.168, w, 0.41, 0.04, c)
            if not far:
                box(x, y - 0.18, z - 0.048, w, 0.031, 0.032, c)
    box(45.79, 85.27, 0.488, 0.55, 0.43, 0.946, "#968774")
    for j in range(5):
        box(
            45.79,
            85.27,
            1.02 + 0.125 * j,
            0.53,
            0.37,
            0.119,
            choice(["a99275", "958f7a", "a38473"]),
        )
    for i in range(3):
        for j in range(4):
            x = 40.74 + i * 0.32
            lathe(
                x,
                85.03,
                0.19 + 0.295 * j,
                [(0.116, 0), (0.16, 0.16), (0.11, 0.262), (0.14, 0.29)],
                choice(["a7a69d", "909696", "878983"]),
                6 if far else 12,
            )
    for i in range(9):
        x = 37.69 + i * 0.236
        box(x, 85.47, 0.46, 0.022, 0.03, 0.64, iron)
        if not far:
            for z in [0.2, 0.49, 0.79]:
                lathe(
                    x,
                    85.47,
                    z,
                    [
                        (0.081, 0),
                        (0.109, 0.10),
                        (0.086, 0.117),
                        (0.098, random.uniform(0.13, 0.24)),
                    ],
                    choice([tin, "a1967b", "888e89"]),
                )
            r = random.uniform(0.11, 0.176)
            lathe(
                x,
                84.49 + random.uniform(-0.09, 0.12),
                r,
                [(r * 0.7, 0), (r, 0.072), (r * 0.86, 0.077), (r * 0.65, 0.024)],
                "bbb7a4",
                14,
                True,
            )
            box(x, 85.47, z - 0.013, 0.24, 0.31, 0.026, iron)
    for i in range(20):
        x = random.uniform(37.7, 41.35)
        y = random.uniform(85.3, 86.55)
        z = random.uniform(1.09, 2.26)
        box(x, y, (z + 2.59) / 2, 0.012, 0.01, 2.59 - z, oak)
        lathe(
            x,
            y,
            z,
            [(0.103, 0), (0.122, 0.045), (0.067, 0.19), (0.03, 0.251)],
            choice(["937343", "745039", tin, "a69d85", "744139"]),
            6,
        )
    if far:
        return
    for i in range(3):
        for x in [39.48]:
            box(x, 86.85, 0.58 + i * 0.61, 3.5, 0.51, 0.052, oak)
            for j in range(12):
                box(
                    x - 1.55 + j * 0.28,
                    86.78,
                    0.792 + i * 0.61,
                    0.237,
                    0.27,
                    random.uniform(0.16, 0.41),
                    choice(["635038", "2b2929", "3f4241", "534744"]),
                )
    for i in range(3):
        x = [43.25, 43.71, 44.35][i]
        z = random.uniform(1.49, 2.09)
        box(x, 86.57, (2.61 + z) / 2, 0.012, 0.016, 2.61 - z, iron)
        for j in range(10):

            def ring(q):
                return (x + 0.116 * cos(q * pi / 5), 86.57, z + 0.135 * sin(q * pi / 5))

            beam(ring(j), ring(j + 1), 0.018, "b7b0a1")
    for i in range(47):
        x = random.uniform(37.49, 46.9)
        h = random.uniform(0.04, 0.47)
        box(x, 86.251, 5.46 - h / 2, 0.018, 0.026, h * 0.53, "a68967")


for far in [False, True]:
    build()
