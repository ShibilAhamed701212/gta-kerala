"""Run Blender in background with --python build.py. Blender axes East, North, Up."""

import bpy, json, sys, random, math
from mathutils import Vector as V
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parent))
from survey import *

out = base.parents[3] / "assets/maps/mgroad"
out.mkdir(exist_ok=True, parents=True)
j = json.load(open(base / "street.json"))
rows = j["sections"]
ss = [i["s"] for i in rows]


def val(s, key, side=None):
    return np.interp(s, ss, [(i[side] if side else i)[key] for i in rows])


def pos(s, o, h):
    return V((*(at(s) + normal(s) * o), h))


def mat(k):
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.89
    if k == "asphalt":
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(base.parent / "aggregate.jpg"))
        m.node_tree.links.new(node.outputs[0], bs.inputs[0])
    else:
        bs.inputs[0].default_value = [
            (x / 255) ** 2.2 for x in bytes.fromhex(k.split(".")[1])
        ] + [1]
    return m


def face(k, *v):
    a, b = mesh.setdefault(k, ([], []))
    b.append(tuple(range(len(a), len(a) + len(v))))
    a.extend(v)


def rod(k, a, b, r, n=6):
    d = (b - a).normalized()
    u = d.orthogonal().normalized() * r
    v = d.cross(u)
    ring = [u * math.cos(t) + v * math.sin(t) for t in np.arange(n) * math.tau / n]
    for i, q in enumerate(ring):
        p = ring[i - 1]
        face(k, a + p, a + q, b + q, b + p)
    face(k, *[a + p for p in reversed(ring)])
    face(k, *[b + p for p in ring])


def patch(k, s, t, o, p, h):
    face(k, pos(s, o, h), pos(t, o, h), pos(t, p, h), pos(s, p, h))


def box(k, s, o, z, w, d, h):
    a, b = s - w / 2, s + w / 2
    c, e = o - d / 2, o + d / 2
    patch(k, a, b, c, e, z + h)
    patch(k, a, b, e, c, z)
    for x, y, X, Y in [(a, c, b, c), (b, c, b, e), (b, e, a, e), (a, e, a, c)]:
        face(k, pos(x, y, z), pos(X, Y, z), pos(X, Y, z + h), pos(x, y, z + h))


def band(k, s, t, a, b, c, d, h=0, H=None):
    if H is None:
        H = h
    face(k, pos(s, a, h), pos(t, b, h), pos(t, d, H), pos(s, c, H))


metal = "pole.8b8981"
dark = "pole.413937"
wire = "wire.241e22"
white = "paint.d5c7ae"
rust = "pole.92694b"


def build(far):
    global mesh
    mesh = {}
    rng = random.Random(61)
    for a, b in zip(rows, rows[1:]):
        s, t = a["s"], b["s"]
        n = math.ceil((t - s) / (0.75 if far else 0.32))
        points = np.linspace(s, t, n + 1)
        for u, v in zip(points, points[1:]):
            left, right = (
                [val(x, "edge", side) for x in (u, v)] for side in ("left", "right")
            )
            L, R = left
            c, e = right
            band("ground.938278", u, v, -23, -23, 19, 19, -0.031)
            band("asphalt" if a["photo"] else "ground.887c74", u, v, -c, -e, L, R)
            if a["lane"]:
                if (u - 523) % 6 < 2.68:
                    band(
                        "paint.cfc1a6", u, v, L - 4.2, R - 4.2, L - 4.1, R - 4.1, 0.004
                    )
                band(
                    "paint.c6bca9",
                    u,
                    v,
                    L - 1.48,
                    R - 1.48,
                    L - 1.405,
                    R - 1.405,
                    0.003,
                )
            if not far and a["photo"]:
                for A, B, k in [(L, R, -1), (-c, -e, 1)]:
                    w = k * rng.uniform(0.09, 0.37)
                    band("ground.9a8473", u, v, A, B, A + w, B + w, 0.003)
                if rng.random() < 0.22:
                    x = u
                    y = rng.uniform(-c + 0.35, L - 0.35)
                    for step in range(8):
                        Y = y + rng.uniform(-0.12, 0.12)
                        band(
                            "asphalt.554c43",
                            x,
                            x + 0.11,
                            y,
                            Y,
                            y + 0.014,
                            Y + 0.01,
                            0.001,
                        )
                        y = Y
                        x += 0.11
            if 452.9 < u < 455.1:
                band("ground.ad886e", u, v, -c, -e, -37, -37, 0)
                continue
            if not a["right"]["footpath"]:
                continue
            E, H = [
                max(val(x, "extent", "right"), val(x, "edge", "right") + 0.2)
                for x in (u, v)
            ]
            band(
                "footpath.986858" if u < 474 else "footpath.a3988c",
                u,
                v,
                -c,
                -e,
                -E,
                -H,
                0.19,
            )
            band("kerb.8a7b68", u, v, -c, -e, -c, -e, 0, 0.19)
            if far or u >= 474:
                continue
            for i in range(int(min(E - c, H - e) / 0.27)):
                m = rng.choice(["ba8371", "aa7564", "b67866"])
                if 455.1 < u < 465:
                    m = ["ad9a80", "cdbb98", "cab999"][
                        (i + round((u - s) * n / (t - s))) % 3
                    ]
                y = i * 0.27
                band(
                    "footpath." + m,
                    u + 0.004,
                    v - 0.004,
                    -c - y,
                    -e - y,
                    -c - y - 0.261,
                    -e - y - 0.261,
                    0.193,
                )
    for obj in j["objects"]:
        s, o, h, k = [obj[x] for x in ("s", "offset", "height", "kind")]
        if k == "railing":
            for x in (s - 1.35, s, s + 1.35):
                for i in range(3):
                    rod(
                        dark if i % 2 == 0 else white,
                        pos(x, o, 0.19 + i * h / 3),
                        pos(x, o, 0.19 + (i + 1) * h / 3),
                        0.031,
                    )
            for z in (0.19 + h, 0.19 + h * 0.57, 0.19 + h * 0.14):
                for i in range(6):
                    x = s - 1.35 + i * 0.45
                    rod(
                        dark if i % 2 == 0 else white,
                        pos(x, o, z),
                        pos(x + 0.45, o, z),
                        0.028,
                    )
            continue
        rod(
            metal if k != "pole" else rust,
            pos(s, o, 0.02),
            pos(s + 0.14, o, h),
            0.105,
            8,
        )
        for z in [2.7, 3.5, 4.6, 5.1]:
            rod(
                dark,
                pos(s + 0.14 * z / h, o, z),
                pos(s + 0.14 * z / h, o, z + 0.052),
                0.113,
            )
        if k in ["cross pole", "cable pole"]:
            for z in (4.6, 5.1):
                rod(metal, pos(s - 0.53, o, z), pos(s + 0.57, o, z), 0.035)
            for angle in np.arange(0, math.tau, 0.18):

                def loop(t):
                    return pos(
                        s + 0.48 * math.cos(t), o + 0.1, 4.36 + 0.69 * math.sin(t)
                    )

                rod(wire, loop(angle), loop(angle + 0.18), 0.03)
    w = j["wires"]
    poles = [next(i for i in j["objects"] if i["s"] == x) for x in w["supports"]]
    for a, b in zip(poles, poles[1:]):
        for z in w["heights"][:: 3 if far else 1]:
            p, q = [
                pos(
                    i["s"] + 0.08,
                    i["offset"] + 0.04,
                    z + w["rise_at_support"].get(str(i["s"]), 0),
                )
                for i in (a, b)
            ]

            def cable(t):
                return p.lerp(q, t) - V(
                    (0, 0, (q - p).length * w["sag_fraction"] * 4 * t * (1 - t))
                )

            for i in range(12):
                rod(wire, cable(i / 12), cable((i + 1) / 12), 0.007, 4)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k, (verts, faces) in mesh.items():
        m = bpy.data.meshes.new(k)
        m.from_pydata(verts, [], faces)
        m.materials.append(mat(k))
        if k == "asphalt":
            uv = m.uv_layers.new()
            for loop in m.loops:
                x, y, z = verts[loop.vertex_index]
                uv.data[loop.index].uv = (
                    (x + 0.31 * y) / 40.96,
                    (y - 0.31 * x) / 40.96,
                )
        o = bpy.data.objects.new(k, m)
        bpy.context.collection.objects.link(o)
    name = "street-2" + ("-far" if far else "")
    bpy.ops.export_scene.gltf(
        filepath=str(out / (name + ".glb")), export_yup=True, export_image_format="AUTO"
    )
    print(name, sum(len(f) - 2 for _, faces in mesh.values() for f in faces))


for far in (True, False):
    build(far)


def collisions():
    items = []
    for item in j["objects"]:
        s, o = item["s"], item["offset"]
        rail = item["kind"] == "railing"
        for i in ([-1.12, 1.12] if item["kind"] == "transformer" else [0]):
            x, y = pos(s + i, o, 0)[:2]
            nx, ny = normal(s + i)
            items.append(
                dict(
                    kind=item["kind"],
                    x=round(x, 3),
                    z=round(-y, 3),
                    width=2.76 if rail else 0.24,
                    depth=0.24,
                    yaw=round(math.atan2(-nx, ny), 6),
                )
            )
    (out / "collision-2.json").write_text(
        json.dumps(
            dict(
                frame="x east, z south, metres. Centres, yaw about Y in radians, width along local X.",
                street_2=items,
            ),
            indent=2,
        )
        + "\n"
    )


collisions()
