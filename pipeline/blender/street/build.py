"""Run Blender in background with --python build.py. Blender axes East, North, Up."""

import bpy, json, sys, random, math
from mathutils import Vector as V
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base))
from survey import *

out = base.parents[2] / "assets/maps/mgroad"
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
        node.image = bpy.data.images.load(str(base / "aggregate.jpg"))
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
    rng = random.Random(56)
    for A, B in zip(rows, rows[1:]):
        s, t = A["s"], B["s"]
        n = math.ceil((t - s) / (0.75 if far else 0.31))
        for u, v in zip(np.linspace(s, t, n + 1), np.linspace(s, t, n + 1)[1:]):
            a, b = [val(x, "edge", "right") for x in (u, v)]
            c, d = [val(x, "edge", "left") for x in (u, v)]
            band("asphalt" if A["photo"] else "ground.897d78", u, v, -a, -b, c, d)
            band("ground.917e70", u, v, -18, -18, 16, 16, -0.035)
            if A["lane"]:
                for i in ([-0.15, 0.15] if "double" in A["lane"] else [0]):
                    l, r = [val(x, "centre") + i for x in (u, v)]
                    if far or rng.random() > 0.008:
                        band(
                            "paint." + rng.choice(["b9ac9c", "a89b8d", "93877f"]),
                            u,
                            v,
                            l - 0.044,
                            r - 0.044,
                            l + 0.044,
                            r + 0.044,
                            0.004,
                        )
                    if not far and int(u / 1.8) != int(v / 1.8):
                        box(white, u, l, 0.006, 0.117, 0.105, 0.013)
                        box("paint.9b4232", u, l, 0.02, 0.076, 0.06, 0.005)
            for side, sg, L, R in [("left", 1, c, d), ("right", -1, -a, -b)]:
                x, y = A[side], B[side]
                if x["paint"] is not None and y["paint"] is not None:
                    q = [np.interp(i, [s, t], [x["paint"], y["paint"]]) for i in (u, v)]
                    band(white, u, v, q[0], q[1], q[0] + 0.085, q[1] + 0.085, 0.006)
                lane = any(
                    sg == ret["side"]
                    and abs((u + v) * 0.5 - ret["s"]) < ret["width"] * 0.5
                    for ret in j["returns"]
                )
                if lane:
                    continue
                if not far and A["photo"]:
                    w = rng.uniform(0.08, 0.28)
                    band("ground.998475", u, v, L, R, L - sg * w, R - sg * w, 0.003)
                if not x["footpath"]:
                    continue
                e, f = [sg * val(i, "extent", side) for i in (u, v)]
                ramp = sg < 0 and (336.7 < u < 340.6 or 315.3 < u < 316.3)
                H = 0.19
                if ramp:
                    band(
                        "drain.ac9686",
                        u,
                        v,
                        L,
                        R,
                        L + sg * 0.81,
                        R + sg * 0.81,
                        0.005,
                        H,
                    )
                    L += sg * 0.81
                    R += sg * 0.81
                else:
                    k = "kerb." + rng.choice(
                        ["453e39", "564c46"]
                        if int(u / 0.31) % 2
                        else ["bfae95", "dfceba"]
                    )
                    band(k, u, v, L, R, L + sg * 0.024, R + sg * 0.024, 0, H - 0.024)
                    band(
                        k,
                        u,
                        v,
                        L + sg * 0.024,
                        R + sg * 0.024,
                        L + sg * 0.065,
                        R + sg * 0.065,
                        H - 0.024,
                        H,
                    )
                    band(
                        k,
                        u,
                        v,
                        L + sg * 0.065,
                        R + sg * 0.065,
                        L + sg * 0.18,
                        R + sg * 0.18,
                        H,
                    )
                    if not far:
                        for _ in range(3):
                            m = rng.random()
                            z = rng.uniform(0.035, 0.157)
                            p = pos(
                                u + (v - u) * m,
                                L + (R - L) * m + sg * (z * 0.14 - 0.003),
                                z,
                            )
                            face(
                                "kerb.867568",
                                p,
                                p + V((0.022, 0, 0.017)),
                                p + V((0.01, 0.016, -0.01)),
                            )
                    L += sg * 0.18
                    R += sg * 0.18
                band("footpath.825b51", u, v, L, R, e, f, H)
                if not far:
                    for i in range(
                        max(
                            0,
                            int(min(x["footpath"], abs(e - L), abs(f - R)) / 0.26) - 1,
                        )
                    ):
                        if i > 16:
                            break
                        g = sg * 0.26 * i
                        band(
                            "footpath."
                            + rng.choice(["ab7765", "a26e5c", "a57364", "9c6658"]),
                            u + 0.005,
                            v - 0.005,
                            L + g,
                            R + g,
                            L + g + sg * 0.252,
                            R + g + sg * 0.252,
                            H + 0.003,
                        )
            if not far and A["photo"] and rng.random() < 0.12:
                o = rng.uniform(-a + 1, c - 1)
                p = u
                for _ in range(rng.randint(3, 13)):
                    q = p + rng.uniform(0.045, 0.2)
                    r = o + rng.uniform(-0.14, 0.14)
                    band("asphalt.504646", p, q, o, r, o + 0.013, r + 0.009, 0.002)
                    p, o = q, r
            if not far and A["photo"] and rng.random() < 0.11:
                o = rng.uniform(-a + 1, c - 1)
                pts = [
                    pos(
                        u + 0.6 * math.cos(i) * radius,
                        o + 0.34 * math.sin(i) * radius,
                        0.001,
                    )
                    for i in np.arange(0, 6.2, 0.4)
                    for radius in [0.45 + 0.25 * (rng.random() + rng.random())]
                ]
                for i, p in enumerate(pts):
                    face("asphalt.796c68", pos(u, o, 0.001), pts[i - 1], p)
    for ret in j["returns"]:
        s = ret["s"]
        r = ret["width"] / 2
        for i in range(25):
            o = -val(s, "edge", "right") - i
            w = r + max(0, 1 - i * 0.45)
            patch(
                "ground.958376" if i > 6 else "drain.998577",
                s - w,
                s + w,
                o - 1,
                o,
                -0.012,
            )
    for obj in j["objects"]:
        s, o, h, k = [obj[x] for x in ("s", "offset", "height", "kind")]
        if k == "railing":
            for i in range(5):
                t = o - i * 0.68
                rod(metal, pos(s, t, 0.19), pos(s, t, 1.16), 0.032)
            for z in (0.47, 1.16):
                rod(metal, pos(s, o, z), pos(s, o - 2.72, z), 0.034)
            continue
        for x in ([s - 1.12, s + 1.12] if k == "transformer" else [s]):
            rod(
                metal if k in ("solar", "cable pole", "cross pole") else "pole.645954",
                pos(x, o, 0),
                pos(x + 0.12, o + 0.05, h),
                0.105 if k in ("pole", "transformer") else 0.069,
                8,
            )
            if not far:
                for z in (0.28, 0.39, 2.5, 4.3, 5.3):
                    if z < h:
                        rod(
                            dark,
                            pos(x + 0.12 * z / h, o + 0.05 * z / h, z),
                            pos(x + 0.12 * z / h, o + 0.05 * z / h, z + 0.045),
                            0.118,
                        )
        if k == "transformer":
            for z in (3.1, 4.55, 7.9):
                box(dark, s, o, z, 3, 0.18, 0.12)
            box("pole.535451", s, o, 3.22, 1.42, 0.94, 0.89)
            for i in range(12):
                box(dark, s - 0.63 + 0.114 * i, o, 3.31, 0.035, 1.09, 0.69)
            for i in [-0.55, 0, 0.55]:
                rod(dark, pos(s + i, o, 4.1), pos(s + i, o, 4.89), 0.048)
                for z in range(6):
                    box(dark, s + i, o, 4.16 + 0.06 * z, 0.14, 0.14, 0.03)
                rod(wire, pos(s + i, o, 4.83), pos(s + 1.5 * i, o, 8), 0.023)
        if k in ("solar", "cross pole"):
            box(metal, s, o, 3.3, 0.46, 0.31, 0.54)
            for sign in (-1, 1):
                rod(
                    metal,
                    pos(s - 0.32, o, 4.6),
                    pos(s + 0.32, o, 4.6 + 0.66 * sign),
                    0.034,
                )
        if k == "solar":
            for i in (-0.56, 0.56):
                band(
                    "pole.414655",
                    s + i - 0.54,
                    s + i + 0.54,
                    o - 0.8,
                    o - 0.8,
                    o + 0.8,
                    o + 0.8,
                    6.2,
                    6.75,
                )
                for d in range(5):
                    rod(
                        metal,
                        pos(s + i - 0.5 + d * 0.25, o - 0.8, 6.22),
                        pos(s + i - 0.5 + d * 0.25, o + 0.8, 6.77),
                        0.014,
                    )
        if k == "cable pole" and not far:
            for a in np.arange(0, 6.28, 0.15):

                def loop(t):
                    return pos(
                        s + 0.31 * math.cos(t), o + 0.14, 3.95 + 0.42 * math.sin(t)
                    )

                rod(wire, loop(a), loop(a + 0.15), 0.036)
        if "sign" in k or k == "no parking":

            def point(x, z):
                return pos(s + x, o, h + z)

            rod(
                rust if k == "rust sign" else white,
                pos(s, o - 0.03, h),
                pos(s, o + 0.03, h),
                0.23,
                24,
            )
            if k == "no parking":
                for a, b in [
                    ((-0.07, -0.12), (-0.07, 0.13)),
                    ((-0.07, 0.13), (0.07, 0.13)),
                    ((0.07, 0.13), (0.07, 0)),
                    ((0.07, 0), (-0.07, 0)),
                ]:
                    rod(
                        dark,
                        pos(s + a[0], o + 0.042, h + a[1]),
                        pos(s + b[0], o + 0.042, h + b[1]),
                        0.02,
                    )
                rod(
                    "paint.b84639",
                    pos(s - 0.2, o + 0.06, h + 0.2),
                    pos(s + 0.2, o + 0.06, h - 0.2),
                    0.022,
                )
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
    name = "street-1" + ("-far" if far else "")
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
            x, y = pos(s + i, o - 1.36 if rail else o, 0)[:2]
            nx, ny = normal(s + i)
            items.append(
                dict(
                    kind=item["kind"],
                    x=round(x, 3),
                    z=round(-y, 3),
                    width=0.24,
                    depth=2.8 if rail else 0.24,
                    yaw=round(math.atan2(-nx, ny), 6),
                )
            )
    (out / "collision.json").write_text(
        json.dumps(
            dict(
                frame="x east, z south, metres. Centres, yaw about Y in radians, width along local X.",
                street_1=items,
            ),
            indent=2,
        )
        + "\n"
    )


collisions()
