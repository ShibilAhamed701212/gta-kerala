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


teal = "1479a0"
brown = "512d19"
cream = "efe1b9"
silver = "c8c7bc"
for far in [False, True]:
    start(1.697, 3.49, far)
    box(1.697, 7.001, 0.088, 6.692, 7.26, 0.176, "#968774")
    box(1.697, 10.517, 2.344, 6.692, 0.232, 4.688, "#c0ac91")
    for x in [-1.521, 1.893, 4.924]:
        box(x, 6.923, 2.34, 0.232, 7.312, 4.68, "#c9b999")
    box(1.697, 6.162, 4.802, 6.809, 9.064, 0.254, "e0c89d")
    box(1.835, 6.183, 4.583, 0.243, 9.018, 0.297, "e0c89d")
    box(1.697, 1.71, 4.971, 6.782, 0.16, 0.288, "#bdbab0")
    box(1.697, 3.443, 3.656, 6.683, 0.253, 2.128, "#968774")
    box(3.455, 3.57, 1.614, 2.932, 0.173, 2.261, "372018")
    box(3.455, 3.531, 0.37, 2.935, 1.041, 0.74, "#655d52")
    box(3.455, 3.271, 0.766, 2.942, 0.642, 0.068, "704c34")
    box(3.455, 2.869, 0.167, 2.913, 0.296, 0.334, "#968774")
    for j in range(36 if not far else 19):
        z = 0.771 + j * (0.055 if not far else 0.104)
        box(
            3.455,
            3.467,
            z,
            2.882,
            0.085,
            0.051 if not far else 0.096,
            random.choice(["532f20", "50311f", "48291b"]),
        )
        if not far:
            box(3.455, 3.415, z + 0.018, 2.876, 0.022, 0.012, "694534")
    for x in [2.053, 4.831]:
        box(x, 3.385, 1.712, 0.095, 0.116, 2.051, brown)
        box(x, 3.314, 1.712, 0.015, 0.032, 2.061, "8e6c4f")
    box(3.46, 3.311, 2.732, 2.896, 0.513, 0.183, "e6d4b9")
    for j in range(7):
        lathe(2.149 + 0.439 * j, 3.149, 2.623, [(0.049, 0), (0.049, 0.024)], cream)
    board(3.468, 3.309, 3.581, 2.826, 1.419, 1)
    board(0.196, 3.14, 3.807, 3.288, 1.64, 7)
    letters("Basil", -0.508, 3.094, 4.056, 1.553, 0.464, "e15d38", True)
    letters("WATCHES & MOBILE", -0.424, 3.104, 3.598, 1.711, 0.272, "fff5dd", True)
    board(-0.451, 3.073, 3.283, 1.797, 0.203, 5)
    board(0.197, 3.103, 2.754, 3.288, 0.491, 0)
    box(0.161, 4.043, 1.473, 3.134, 0.166, 2.581, "bcb6a1")
    for x in [-1.341, -0.236, 0.661, 1.638]:
        box(x, 3.512, 1.348, 0.039, 0.057, 2.405, teal)
    for j in range(5):
        box(0.707, 3.743, 1.708 + 0.212 * j, 1.858, 0.462, 0.025, silver)
        if not far:
            for i in range(11):
                x = -0.157 + i * 0.169
                box(
                    x,
                    3.738,
                    1.801 + j * 0.212,
                    random.uniform(0.112, 0.158),
                    0.21,
                    random.uniform(0.116, 0.2),
                    random.choice(
                        [
                            "bac9c6",
                            "72855a",
                            "8da743",
                            "554841",
                            "ded4c3",
                            "c35445",
                            "212025",
                        ]
                    ),
                )
                box(x, 3.622, 1.782 + j * 0.212, 0.071, 0.023, 0.043, "e1ddba")
    box(-0.814, 3.745, 1.729, 1.065, 0.144, 1.727, "ded7cc")
    for j in range(6):
        for i in range(0 if far else 9):
            if j == 5 and i < 3:
                continue
            x = -1.247 + i * 0.115
            z = 1.433 + j * 0.174
            box(x, 3.578, z, 0.108, 0.032, 0.167, "e4c62d")
            box(
                x,
                3.552,
                z,
                0.084,
                0.035,
                0.139,
                random.choice(["292a28", "928775", "c8b693", "484c4d", "1b363c"]),
            )
            if not far:
                box(x, 3.529, z + 0.058, 0.022, 0.009, 0.02, "232728")
                box(x, 3.53, z - 0.054, 0.047, 0.009, 0.012, cream)
    box(0.709, 3.502, 1.703, 1.902, 0.062, 0.031, teal)
    box(0.726, 3.539, 2.119, 1.845, 0.013, 0.823, "glass")
    box(0.001, 3.221, 0.504, 2.564, 0.639, 0.977, teal)
    board(0.002, 2.821, 0.659, 2.498, 0.677, 2)
    for a, b, h in [(-1.263, 0.392, 1.252), (0.392, 1.26, 1.684)]:
        box((a + b) / 2, 3.184, h, b - a, 0.59, 0.036, teal)
        box((a + b) / 2, 2.914, (h + 1) * 0.5, b - a, 0.027, h - 1, "glass")
        for x in [a, b]:
            box(x, 2.89, (h + 1) / 2, 0.039, 0.043, h - 1, teal)
        for j in range(6):
            x = a + (j + 0.5) * (b - a) / 6
            box(x, 3.034, 1.101, 0.106, 0.114, 0.167, "27282b")
            lathe(x, 2.986, 1.121, [(0.041, 0), (0.041, 0.022)], "cdb982", 10, True)
            lathe(x, 2.963, 1.121, [(0.033, 0), (0.033, 0.009)], "55595b", 10, True)
    board(0.631, 2.842, 1.252, 0.329, 0.452, 6)
    board(1.023, 2.831, 1.271, 0.306, 0.471, 3)
    board(1.836, 3.121, 2.021, 0.244, 0.253, 4)
    board(1.836, 3.19, 1.523, 0.174, 0.706, 3)
    for x in [2.343, 3.975]:
        beam((x, 3.14, 2.704), (x, 3.137, 2.419), 0.011, brown)
        board(x, 3.086, 2.353, 0.219, 0.203, 4)
    lathe(3.792, 2.749, 4.583, [(0.05, 0), (0.075, 0.069), (0.056, 0.128)], "#bdbab0")
    # detail
    letters(
        "OLD BUS STAND, M.G. ROAD", -0.438, 3.097, 3.116, 1.008, 0.051, "fff1c9", True
    )
    letters("KASARAGOD", -0.438, 3.097, 3.047, 0.822, 0.052, "fff1c9", True)
    box(0.711, 3.924, 1.419, 1.973, 0.049, 0.684, "d4d3c3")
    for j in range(2):
        for i in range(0 if far else 12):
            x = -0.121 + i * 0.148
            z = 1.291 + j * 0.233
            box(
                x,
                3.847,
                z,
                0.13,
                0.103,
                0.207,
                random.choice(["4d5058", "e1dfd3", "b3865a", "d7dcd7", "c3b4a0"]),
            )
            box(
                x,
                3.789,
                z,
                0.072,
                0.019,
                0.139,
                random.choice(["736657", "26282d", "daac75", "cce0db"]),
            )
    for i in range(0 if far else 5):
        x = -0.193 + 0.145 * i
        lathe(
            x,
            3.574,
            1.951,
            [(0.049, 0), (0.048, 0.084), (0.033, 0.104), (0.028, 0.14)],
            "a3c457",
        )
        lathe(x, 3.574, 2.091, [(0.028, 0), (0.028, 0.027)], silver)
    for i in range(11):
        box(
            1.536,
            3.546,
            0.786 + i * 0.075,
            0.167,
            0.334,
            0.062,
            random.choice(["cdbca7", "e0cb3b", "b9573b", "4c9290"]),
        )
    for i in range(7):
        box(-1.183 + i * 0.202, 3.51, 1.254, 0.122, 0.026, 0.149, "e7dccc")
        box(-1.181 + i * 0.202, 3.486, 1.241, 0.078, 0.028, 0.118, "212c2d")
    for x in [-1.209, -1.081]:
        lathe(x, 3.566, 2.332, [(0.048, 0), (0.049, 0.018)], "332e22", 10, True)
    box(-1.144, 3.565, 2.351, 0.252, 0.019, 0.011, "624831")
    for x in [-0.897, 0.643, 1.284]:
        box(x, 3.498, 2.5, 0.491, 0.093, 0.037, "fff5d2")
    for x in [2.14, 4.716]:
        for i in range(0 if far else 13):
            lathe(
                x,
                3.306,
                2.919 + i * 0.099,
                [(0.01, 0), (0.01, 0.014)],
                "928c78",
                6,
                True,
            )
    box(0.007, 2.878, 0.984, 2.574, 0.168, 0.031, teal)
    box(0.121, 3.697, 2.546, 3.28, 0.864, 0.052, "dbcdaf")
    box(1.678, 3.432, 2.581, 6.396, 0.284, 0.087, "c1a989")
    box(1.423, 3.328, 0.793, 0.041, 0.092, 1.461, teal)
    if far:
        box(-0.8, 3.538, 1.868, 1.053, 0.049, 0.899, "9a915c")
    for j in range(2):
        box(
            3.448,
            2.719 + j * 0.207,
            0.134 + j * 0.157,
            2.91,
            0.211,
            0.268 + j * 0.314,
            "#968774",
        )
    for x in [-1.137, -0.622, 0.215, 1.33]:
        box(x, 3.461, 2.477, 0.08, 0.08, 0.036, "f2ead9")
    for j in range(9):
        box(
            -0.139 + j * 0.084,
            3.615,
            2.219,
            0.071,
            0.059,
            0.102,
            random.choice(["7c3527", "d89d2f", "462d1a"]),
        )
    export("basil", 6.692, 7.141, 4.924)
