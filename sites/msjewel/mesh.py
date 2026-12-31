import bpy, math, random, json
from mathutils import Vector
from math import sin, cos, pi
from pathlib import Path


def start(x, y, far):
    global X, Y, F, group, parts
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)
    X, Y, F = x, y, far
    group = "fabric"
    parts = {}


def face(p, c, uv=None):
    v, f, m, t = parts.setdefault(group, ([], [], [], []))
    f.append(list(range(len(v), len(v) + len(p))))
    v.extend([(x - X, y - Y, z) for x, y, z in p])
    m.append(c)
    t.extend(uv or [(x / 4 + y / 5, z / 4 + y / 7) for x, y, z in p])


def quad(a, b, c, d, col):
    face((a, b, c, d), col)


def block(p, c):
    for ids in [
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]:
        face([p[i] for i in ids], c)


def box(x, y, z, w, d, h, c):
    block(
        [
            (x + i * w * 0.5, y + j * d * 0.5, z + k * h * 0.5)
            for k in (-1, 1)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        c,
    )


def beam(a, b, r, c, d=None):
    a, b = Vector(a), Vector(b)
    n = (b - a).normalized()
    u = n.cross(Vector((0, 0, 1) if abs(n.z) < 0.9 else (0, 1, 0))).normalized()
    v = n.cross(u)
    block(
        [
            p + u * i * r / 2 + v * j * (d or r) / 2
            for p in [a, b]
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        c,
    )


def lathe(x, y, z, profile, c, n=10, front=False):
    def ring(r, h):
        return [
            (
                x + r * cos(2 * pi * i / n),
                y - h if front else y + r * sin(2 * pi * i / n),
                z + r * sin(2 * pi * i / n) if front else z + h,
            )
            for i in range(n)
        ]

    a = ring(*profile[0])
    face(a[::-1], c)
    for pr in profile[1:]:
        b = ring(*pr)
        for i in range(n):
            quad(a[i - 1], a[i], b[i], b[i - 1], c)
        a = b
    face(a, c)


def board(x, y, z, w, h, n):
    global group
    old = group
    group = "signs"
    box(x, y + 0.043, z, w, 0.079, h, "473f34")
    u = (n % 2) * 0.5
    v = 0.75 - (n // 2) * 0.25
    face(
        [
            (x + i * w / 2, y, z + j * h / 2)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        "board",
        [
            (u + 0.002, v + 0.002),
            (u + 0.498, v + 0.002),
            (u + 0.498, v + 0.248),
            (u + 0.002, v + 0.248),
        ],
    )
    group = old


def cable(a, b, s, r=0.013, c="262624"):
    if F:
        return
    p = Vector(a)
    for i in range(1, 10):
        t = i / 9
        q = Vector(a).lerp(Vector(b), t)
        q.z -= s * t * (1 - t) * 4
        beam(p, q, r, c)
        p = q


def export(name, w, d, h):
    global group
    group = "collision"
    box(X, Y + d / 2, h / 2, w, d, h, "clear")
    mats = {}

    def mat(c):
        if c in mats:
            return mats[c]
        m = mats[c] = bpy.data.materials.new(c)
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = 0.86
        if c.startswith("!"):
            rgb = tuple((q / 255) ** 2.2 for q in bytes.fromhex(c[1:])) + (1,)
            bs.inputs["Base Color"].default_value = rgb
            bs.inputs["Emission Color"].default_value = rgb
            bs.inputs["Emission Strength"].default_value = 0.38
            return m
        if c == "glass":
            bs.inputs["Alpha"].default_value = 0.093
            bs.inputs["Base Color"].default_value = (0.225, 0.28, 0.275, 1)
            bs.inputs["Roughness"].default_value = 0.27
            m.surface_render_method = "BLENDED"
            return m
        if c == "clear":
            bs.inputs["Alpha"].default_value = 0
            m.surface_render_method = "BLENDED"
        elif c == "board" or c.startswith("#"):
            node = m.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(
                str(Path("boards.jpg" if c == "board" else "plaster.jpg").resolve()),
                check_existing=True,
            )
            out = node.outputs["Color"]
            if c.startswith("#"):
                node.image = bpy.data.images.load(
                    "/tmp/" + c[1:] + ".jpg", check_existing=True
                )
            m.node_tree.links.new(out, bs.inputs["Base Color"])
        else:
            bs.inputs["Base Color"].default_value = tuple(
                (int(c[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)
            ) + (1,)
        return m

    total = 0
    for key, (v, f, m, t) in parts.items():
        me = bpy.data.meshes.new(key)
        me.from_pydata(v, [], f)
        ob = bpy.data.objects.new(key, me)
        bpy.context.collection.objects.link(ob)
        lut = {}
        for c in dict.fromkeys(m):
            lut[c] = len(lut)
            me.materials.append(mat(c))
        for i, p in enumerate(me.polygons):
            p.material_index = lut[m[i]]
            total += len(p.vertices) - 2
        me.uv_layers.new().data.foreach_set("uv", [x for pair in t for x in pair])
    bpy.ops.export_scene.gltf(
        filepath=str(Path(name + ("-far" if F else "") + ".glb").resolve()),
        export_yup=True,
        export_format="GLB",
    )
    print("TRIS", total)
