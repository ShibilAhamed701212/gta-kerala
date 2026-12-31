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


cream = "f5efe7"
rose = "b75962"
wine = "851931"
gold = "e4b372"
for far in [False, True]:
    start(6.475, 7.66, far)
    box(6.475, 12.2, 4.65, 6.75, 9.24, 5.16, "#968774")
    box(6.475, 12.19, 0.059, 6.75, 9.25, 0.118, "d9c3a8")
    box(6.475, 16.7, 1.07, 6.75, 0.24, 2.14, "#655d52")
    for x, c in [
        (3.228, cream),
        (3.48, wine),
        (6.17, wine),
        (6.4, cream),
        (9.545, wine),
        (9.725, wine),
    ]:
        box(x, 12.18, 1.08, 0.25, 9.15, 2.16, c)
    box(6.475, 7.41, 3.91, 6.74, 0.55, 3.641, "762537")
    for i in range(4):
        box(3.827 + i * 0.677, 7.703, 1.125, 0.685, 0.032, 1.969, "glass")
        box(6.91 + i * 0.759, 7.703, 1.125, 0.77, 0.032, 1.969, "glass")
    for x in [3.53, 4.64, 5.9, 6.67, 7.56, 8.58, 9.48]:
        box(x, 7.669, 1.118, 0.025, 0.032, 1.98, "442e26")
    box(4.809, 7.66, 0.177, 2.712, 0.125, 0.097, wine)
    box(5.21, 7.606, 0.956, 0.023, 0.051, 0.306, "c0ada2")
    board(5.59, 7.647, 1.48, 0.39, 0.27, 1)
    for x in [4.1, 7.28]:
        box(x, 8.56, 0.54, 1.112, 0.61, 0.831, "d1cfc1")
        box(x, 8.56, 1.039, 1.111, 0.613, 0.226, "glass")
        box(x, 8.56, 1.169, 1.133, 0.627, 0.02, "beb8a6")
    for x in [4.82, 8.05]:
        box(x, 10.2, 1.14, 3.195, 0.29, 1.99, "623929")
        for j in range(3):
            box(x, 9.916, 0.78 + j * 0.44, 3.13, 0.301, 0.043, gold)
            if not far:
                for k in range(10):
                    u = x - 1.364 + 0.298 * k
                    lathe(
                        u,
                        9.885,
                        0.807 + 0.44 * j,
                        [(0.094, 0), (0.115, 0.17), (0.056, 0.255)],
                        "372322",
                    )
                    for i in range(8):
                        t = i * 0.39
                        lathe(
                            u + 0.086 * cos(t),
                            9.777,
                            0.923 + 0.44 * j - 0.072 * sin(t),
                            [(0.012, 0), (0.012, 0.026)],
                            gold,
                            6,
                            True,
                        )
        for j in range(5):
            box(x - 1.02 + 0.51 * j, 7.489, 2.073, 0.102, 0.084, 0.052, "ffe8aa")
    box(7.388, 7.63, 0.725, 1.707, 0.034, 0.296, "888988")
    for j in range(2):
        box(7.388, 7.6, 0.67 + j * 0.143, 1.71, 0.032, 0.024, "505353")
    for a, b in [(3.1, 3.36), (3.36, 4.39), (4.39, 5.39), (5.39, 6.37)]:
        box((a + b) / 2, 7.142, 3.023, b - a - 0.01, 0.152, 1.813, rose)
    for j in range(3):
        box(6.95 + j * 1.16, 7.134, 2.831, 1.152, 0.158, 1.428, "951729")
    box(8.109, 7.01, 3.655, 3.481, 0.371, 0.041, "65212c")
    for j in range(38):
        box(6.404 + j * 0.092, 7.002, 3.682, 0.028, 0.37, 0.03, "732631")
    letters("MARIYAM GOLD", 4.744, 7.033, 2.948, 2.759, 0.262, "83ba94")
    board(4.744, 6.996, 2.584, 1.181, 0.129, 0)
    mesh.group = "signs"
    lathe(
        4.74,
        7.056,
        3.385,
        [(0.146, 0), (0.148, 0.056), (0.126, 0.078)],
        "f8dfc5",
        6,
        True,
    )
    for r in [0.302, 0.244]:
        for j in range(28):

            def q(i):
                t = 0.32 + i * 0.201
                return (6.949 + r * cos(t), 7.01, 2.858 + r * sin(t))

            beam(q(j), q(j + 1), 0.035, cream)
    box(7.093, 7.012, 2.835, 0.294, 0.052, 0.032, cream)
    mesh.group = "fabric"
    letters("CITY GOLD", 8.725, 7.01, 3.039, 2.128, 0.293, cream, True)
    letters("KIDS JEWELLERY", 8.745, 7.01, 2.64, 2.073, 0.137, cream, True)
    box(3.416, 7.666, 5.293, 0.793, 1.28, 2.853, cream)
    for a, b in [(3.816, 4.247), (5.29, 5.91), (7.006, 7.627), (8.74, 9.627)]:
        box((a + b) / 2, 7.127, 4.821, b - a, 0.059, 1.85, "4c3930")
        for j in range(20):
            box((a + b) / 2, 7.075, 4.061 + j * 0.067, b - a, 0.067, 0.043, "e3d1ba")
        box((a + b) / 2, 7.077, 6.054, b - a, 0.118, 1.239, cream)
        box((a + b) / 2, 7.077, 3.977, b - a, 0.118, 0.181, rose)
    for a, b in [(4.247, 5.29), (5.91, 7.006), (7.627, 8.74), (9.627, 9.85)]:
        for j in range(3):
            box(
                (a + b) / 2, 7.068, 4.364 + j * 0.924, b - a - 0.009, 0.146, 0.914, rose
            )
    box(6.477, 7.387, 6.83, 6.752, 0.926, 0.332, cream)
    box(6.47, 12, 7.219, 6.85, 9.81, 0.137, "#bdbab0")
    box(2.869, 8.21, 2.92, 0.453, 0.719, 0.581, "#c9b999")
    lathe(2.859, 7.84, 2.92, [(0.194, 0), (0.194, 0.028)], "443c39", 16, True)
    for j in range(9):
        box(2.855, 7.799, 2.76 + 0.04 * j, 0.39, 0.022, 0.013, "877569")
    cable((2.831, 7.97, 2.631), (3.151, 7.881, 2.311), 0.17, 0.026)
    box(3.006, 8.244, 5.29, 0.04, 2.36, 2.71, "737b84")
    for z in [4.63, 5.77]:
        box(2.983, 8.244, z, 0.018, 2.37, 0.022, "323638")
    for y in [9.19, 10.76, 12.5, 14.3, 16.592]:
        box(3.076, y, 4.61, 0.105, 0.182, 5.155, "#655d52")
    for z in [2.27, 4.29, 6.39]:
        box(3.063, 12.39, z, 0.083, 8.823, 0.195, "#655d52")
    box(3.487, 7.559, 2.08, 0.82, 0.226, 0.058, "67252a")
    box(7.886, 8.02, 0.578, 0.429, 0.494, 0.901, "ece9db")
    for j in range(2):
        beam(
            (4.622, 6.966, 3.398 + j * 0.103),
            (4.862, 6.966, 3.273 + j * 0.103),
            0.009,
            "bb9162",
        )
    export("mariyam", 6.75, 9.16, 7.27)
