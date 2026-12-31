import sys, os

sys.path.insert(0, os.getcwd())
from mesh import *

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
                for x, t in [(a, 0), (b, 0), (b, 4.98), (a, 4.98)]
            ],
            "#655d52",
        )
        if far:
            continue
        for j in range(16):
            t = j * 0.31
            for i in range(round((b - a) / 0.245)):
                w = (b - a) / round((b - a) / 0.245)
                x = a + i * w
                base = z + slope * t + random.uniform(0.015, 0.038)
                c = choice(["716356", "6b6658", "82796a", "746d5f", "645f53", "817563"])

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


black = "252424"
rose = "b18273"
light = "d4c5a8"


def peak(x):
    for side in [-1, 1]:

        def P(t, y, h=0):
            return (x + side * t, 14.44 + y, 7.63 - 0.607 * t + h)

        block(
            [
                P(t, y, h)
                for h in [-0.075, 0]
                for t, y in [(0, 0), (1.815, 0), (1.815, 8.71), (0, 8.71)]
            ],
            "#655d52",
        )
        if not far:
            for j in range(6):
                for i in range(36):
                    t = j * 0.3
                    y = i * 0.242
                    c = choice(["776457", "6a5246", "765a47", "807063"])
                    for a, b, u, v in [
                        (0, 0.058, 0.044, 0),
                        (0.058, 0.195, 0, 0),
                        (0.195, 0.242, 0, 0.045),
                    ]:
                        face(
                            [
                                P(t, y + a, u + 0.012),
                                P(t + 0.326, y + a, u + 0.039),
                                P(t + 0.326, y + b, v + 0.039),
                                P(t, y + b, v + 0.012),
                            ][::side],
                            c,
                        )
        beam(P(0, -0.025, -0.111), P(1.84, -0.025, -0.111), 0.143, black, 0.166)
        for i in range(12):
            t = (i + 0.5) * 0.137
            z = 7.548 - t * 0.607
            box(x + side * t, 14.473, (z + 6.117) / 2, 0.134, 0.074, z - 6.117, black)
            h = z - 0.565
            if h > 6.112:
                box(x + side * t, 14.422, h + 0.067, 0.127, 0.038, 0.146, "bdbca3")
                lathe(
                    x + side * t,
                    14.402,
                    h,
                    [(0.064, 0), (0.064, 0.022)],
                    "bdbca3",
                    8,
                    True,
                )
                if not far:
                    lathe(
                        x + side * t,
                        14.373,
                        h,
                        [(0.014, 0), (0.014, 0.027)],
                        black,
                        6,
                        True,
                    )
        for z in [6.055, 6.234]:
            box(x, 14.541, z, 3.59, 0.147, 0.098, black)
    for y in [14.565, 23.02]:
        face([(x - 1.75, y, 6.001), (x + 1.75, y, 6.001), (x, y, 7.598)], black)
    box(x, 18.8, 5.986, 3.51, 8.57, 0.128, black)


def rail(a, b, y, z, c):
    for h in [0.067, 0.565]:
        box((a + b) / 2, y, z + h, b - a, 0.093, 0.071, c)
    n = int((b - a) / 0.079)
    for i in range(n):
        x = a + (i + 0.45) * (b - a) / n
        box(x, y, z + 0.29, 0.022, 0.036, 0.51, c)
        if not far:
            for h in [0.163, 0.385]:
                box(x, y, z + h, 0.039, 0.041, 0.094, c)


def bucket(x, y, z, r, h, c):
    lathe(
        x,
        y,
        z,
        [
            (r * 0.716, 0),
            (r, h * 0.911),
            (r * 1.049, h * 0.931),
            (r * 1.049, h),
            (r * 0.919, h),
            (r * 0.86, h * 0.65),
        ],
        c,
        8 if far else 14,
    )
    if not far:
        for j in range(8):

            def p(a):
                return (
                    x + r * 0.91 * cos(a * pi / 8),
                    y - r * 0.86,
                    z + h * 0.8 - r * 0.76 * sin(a * pi / 8),
                )

            beam(p(j), p(j + 1), 0.009, tin)


def build():
    start(1.17, 14.35, far)
    for a, b, y, h, c in [
        (-4.8, 2.01, 14.72, 6.009, "#c0ac91"),
        (2.01, 7.14, 14.671, 5.713, "#c9b999"),
    ]:
        w = b - a
        m = (a + b) / 2
        box(m, 20.08, h / 2, w, 5.93, h, c)
        for x in [a + 0.097, b - 0.097]:
            box(x, 15.942, h / 2, 0.194, 2.894, h, c)
        box(m, 15.506, 0.121, w, 3.24, 0.241, "#968774")
        box(m, 15.982, 3.52, w, 3.028, 0.195, rose)
        box(m, 16.677, 1.822, w - 0.37, 0.13, 3.259, "191c19")
        for x in [m - 1.25, m + 0.46]:
            box(x, 17.071, 4.44, 0.92, 0.131, 1.683, "2a2420")
        for j in range(3):
            box(m, 16.013, 1.048 + j * 0.669, w - 0.37, 0.34, 0.04, oak)
    peak(-2.966)
    peak(0.528)
    roof(1.925, 7.74, 14.14, 5.506, 0.655)
    box(4.596, 18.792, 5.528, 5.139, 8.296, 0.181, "#968774")
    for x in [-4.51, -2.79, -1.113, 0.472, 1.937]:
        box(x, 14.919, 4.858, 0.081, 0.079, 2.293, oak)
        box(x, 14.862, 4.23, 0.131, 0.17, 1.13, rose)
    for x in [-3.654, -1.951, -0.321, 1.204]:
        rail(x - 0.73, x + 0.73, 14.911, 4.174, "c59680")
    box(-1.29, 14.95, 3.891, 6.512, 0.22, 0.618, rose)
    for z in [4.773, 5.155, 5.476]:
        box(-2.045, 15.121, z, 4.979, 0.431, 0.047, oak)
        for j in range(0, 10, 2 if far else 1):
            if random.random() < 0.26:
                continue
            lathe(
                -4.369 + j * 0.431,
                15.07,
                z + 0.021,
                [(0.112, 0), (0.179, 0.058), (0.174, 0.169), (0.128, 0.224)],
                choice(["bfb9ad", "a1a29b", "ded6be"]),
                8,
            )
    for x in [2.314, 6.941]:
        box(x, 14.727, 4.51, 0.318, 0.323, 1.847, rose)
        for z in [3.626, 5.237, 5.488]:
            box(x, 14.694, z, 0.438, 0.404, 0.122, rose)
    for i in range(3):
        x = 3.153 + i * 1.434
        rail(x - 0.683, x + 0.683, 14.759, 3.942, "79766f")
        box(x, 16.94, 4.652, 0.791, 0.32, 1.31, black)
        for j in range(10):
            box(x - 0.65 + j * 0.14, 14.774, 4.873, 0.02, 0.019, 0.909, "695547")
    for x in [3.869, 5.306]:
        box(x, 14.727, 4.76, 0.064, 0.112, 1.677, oak)
    box(4.566, 14.702, 3.724, 4.544, 0.17, 0.463, "bf9081")
    lean(-4.558, 2.18, 12.712, 3.546, 2.261, 0.231, "5a6153")
    lean(2.237, 7.4, 12.567, 3.25, 2.135, 0.197, "68706b")
    panel(-4.54, 2.237, 12.529, 12.529, 2.902, 3.872, 0)
    panel(2.354, 6.824, 12.721, 12.721, 2.68, 3.201, 1)
    for x in [-4.62, -1.14, 1.909]:
        box(x, 14.458, 1.816, 0.17, 0.29, 3.401, oak)
        box(x, 14.438, 0.779, 0.18, 0.31, 1.017, "354340")
    box(-2.84, 14.928, 1.791, 3.35, 0.021, 3.041, "glass")
    box(-2.788, 14.855, 1.777, 0.077, 0.108, 3.026, oak)
    box(0.689, 14.237, 0.134, 3.359, 0.643, 0.268, "b4ad92")
    for x in [2.413, 6.812]:
        box(x, 14.409, 1.798, 0.19, 0.31, 3.263, "#bdbab0")
    box(4.57, 14.269, 0.191, 4.576, 0.671, 0.217, "444c4c")
    box(4.616, 14.763, 1.697, 4.161, 0.041, 2.768, "glass")
    for x in [2.622, 3.769, 6.685]:
        box(x, 14.555, 1.568, 0.058, 0.14, 2.558, "55312e")
    for z in [0.332, 0.751]:
        box(3.137, 14.431, z, 1.162, 0.521, 0.047, "762829")
    for j in range(2):
        for i in range(0, 11, 2 if far else 1):
            x = 2.676 + i * 0.092
            z = 0.359 + j * 0.42
            lathe(
                x,
                14.293,
                z,
                [(0.038, 0), (0.039, 0.228), (0.017, 0.274), (0.015, 0.32)],
                "407184",
                6,
            )
    box(5.773, 14.694, 0.788, 1.701, 0.682, 1.013, "603c2b")
    board(5.75, 14.33, 0.687, 1.564, 0.64, 2)
    for j in range(2):
        for i in range(0, 10, 2 if far else 1):
            lathe(
                5.087 + i * 0.143,
                14.455,
                1.029 + j * 0.281,
                [(0.057, 0), (0.061, 0.177), (0.049, 0.249)],
                choice(["836838", "d4c69e", "477952", "4e768c"]),
                7,
            )
    for x in [
        -3.937,
        -3.406,
        -2.403,
        -1.871,
        -0.679,
        0.316,
        0.758,
        1.167,
        1.617,
        2.138,
    ]:
        z = 0.263 if x < 2 else 0.228
        if x == -0.679:
            for i in range(3):
                box(x, 14.103, z + 0.137 + i * 0.281, 0.514, 0.442, 0.271, "94714b")
            z += 0.843
        for i in range(1 if x > 2 else (2 if far else random.randint(2, 9))):
            bucket(
                x,
                14.129,
                z + i * 0.076,
                0.209,
                0.395,
                choice(["a64221", "383d60", "982c25", "c85723"]),
            )
    for j in range(0, 6, 2 if far else 1):
        for k in range(4):
            lathe(
                0.489 + j * 0.225,
                14.981,
                0.886 + k * 0.201,
                [(0.086, 0), (0.106, 0.145), (0.09, 0.197)],
                "9c9e98",
                7,
            )
    for x in [-1.319, 1.839]:
        for j in range(3):
            box(
                x + j * 0.064,
                14.14,
                1.85 + j * 0.16,
                0.122,
                0.085,
                0.309,
                choice(["a24842", "509943", "25627c"]),
            )
    box(1.122, 15.022, 0.564, 1.546, 0.59, 0.646, "726c5d")
    box(5.733, 14.197, 1.008, 1.66, 0.29, 0.057, oak)
    box(3.93, 15.376, 1.461, 0.752, 0.613, 2.165, "4f332c")
    box(3.93, 15.059, 1.62, 0.624, 0.045, 1.526, "1e3037")
    box(-0.332, 14.079, 0.74, 0.41, 0.372, 0.073, "be4e1e")
    for dx in [-1, 1]:
        for dy in [-1, 1]:
            beam(
                (-0.332 + dx * 0.189, 14.079 + dy * 0.175, 0.266),
                (-0.332 + dx * 0.137, 14.079 + dy * 0.111, 0.722),
                0.046,
                "b34514",
            )
    for x in [-4.61, 6.97]:
        box(x, 14.336, 5.452, 0.033, 0.048, 1.366, iron)
        box(x, 14.583, 5.295, 0.04, 0.538, 0.041, iron)
    if not far:
        for j in range(3):
            for i in range(11):
                x = -4.106 + i * 0.229
                lathe(
                    x,
                    14.611,
                    0.811 + j * 0.417,
                    [(0.092, 0), (0.119, 0.184), (0.093, 0.24)],
                    choice(["686965", "254561", "843c28", "647070"]),
                    8,
                )
            box(-2.93, 14.618, 0.784 + j * 0.417, 2.604, 0.347, 0.059, oak)
        for i in range(5):
            for j in range(4):
                lathe(
                    0.009 + i * 0.307,
                    15.885,
                    1.086 + j * 0.55,
                    [(0.11, 0), (0.137, 0.238), (0.069, 0.32)],
                    choice(["5e6663", "374244", "655036"]),
                    7,
                )
        for i in range(8):
            bucket(
                -0.726,
                14.09,
                1.396 + i * 0.058,
                0.168,
                0.209,
                ["c64f25", "2c4772"][i % 2],
            )
        beam((-1.197, 12.492, 2.924), (-1.197, 12.492, 2.64), 0.067, "b9bab4")
        for x in [-3.566, -2.393, -1.595]:
            for i in range(3):
                bucket(
                    x,
                    14.474,
                    0.245 + i * 0.21,
                    0.22,
                    0.352,
                    choice(["855034", "2c5374", "304e4c"]),
                )
    for j in range(7):
        cable(
            (-4.631, 14.36, 5.711 + j * 0.064),
            (7.006, 14.31, 5.14 + j * 0.155),
            0.21 + j * 0.066,
        )
    export("glassplate", 11.94, 8.694, 5.898)


for far in [False, True]:
    build()
