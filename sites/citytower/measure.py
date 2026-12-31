import numpy as np, json
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

out = []


def pose(points, seed, lens=(0.85, 0, 0)):
    """Fit a comparison pose to projected landmarks. All XYZ fixed."""
    marks = np.asarray(points, float)

    def R(p):
        return Rotation.from_rotvec(p[3:]).as_matrix()

    def residual(p):
        q = (marks[:, :3] - p[:3]) @ R(p).T
        uv = q[:, :2] / q[:, 2:]
        r = (uv * uv).sum(1, keepdims=True)
        return (
            uv * 1211 * lens[0] * (1 + lens[1] * r + lens[2] * r * r)
            + [605.5, 454]
            - marks[:, 3:]
        ).flatten()

    p = least_squares(residual, seed, loss="soft_l1", f_scale=18).x
    print(p.round(2), "median px", round(np.median(abs(residual(p))), 1))
    out.append(
        dict(
            position=(p[:3] - [W / 2, 0, 0]).tolist(),
            rotation=R(p).tolist(),
            lens=lens,
            estimated=True,
        )
    )
    json.dump(out, open("cameras.json", "w"), indent=1)


def rect(a, b, y, z, h, tl, tr, br, bl):
    return [
        [x, y, t, *p]
        for x, t, p in [(a, h, tl), (b, h, tr), (b, z, br), (a, z, bl)]
        if p
    ]


cams = [
    [12.5059444, 74.9941565, 2.11, 1.32965, 0.99868, -0.99869],
    [12.5058856, 74.9941193, 1.89, 1.38766, 1.06691, -1.04225],
]
intr = [0.75525, 0.00694, 0.00158]
basis = Rotation.from_euler("z", 61.64, degrees=True).as_matrix()
verticals = [
    (0, 127, 189, 65, 882),
    (0, 460, 390, 431, 847),
    (0, 848, 103, 842, 599),
    (1, 408, 53, 391, 768),
    (1, 770, 257, 764, 521),
    (1, 1157, 126, 1158, 461),
]
marks = dict(
    foot=[[65, 882], [391, 768]],
    corner=[[109, 392], [400, 268]],
    hood=[[139, 633], [470, 507]],
    end=[[445, 647], [761, 524]],
    light=[[150, 567], [479, 450]],
    city=[[167, 685], [481, 569]],
    tower=[[356, 728], [676, 609]],
    glass=[[498, 414], [806, 278]],
    glassR=[[809, 571], [1123, 432]],
    rail=[[494, 327], [808, 185]],
    railR=[[882, 385], [1206, 229]],
    bed=[[520, 197], [821, 44]],
    bedR=[[682, 343], [990, 195]],
    ac=[[744, 255], [1056, 96]],
    sideAC=[[58, 699], [364, 590]],
    roof=[[16, 408], [295, 321]],
    door=[[488, 655], [809, 530]],
    right=[[843, 600], [1157, 460]],
)


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.99389) * 108560, (a - 12.505807) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


def up():
    A = []
    for i, x, y, u, v in verticals:
        C, R = camera(cams[i])

        def ray(x, y):
            r = ([x, y] - np.array([605.5, 454])) / 1211 / intr[0]
            return R.T @ np.r_[r / (1 + intr[1] * (r @ r)), 1]

        d = np.cross(ray(x, y), ray(u, v))
        A.append(d / np.linalg.norm(d))
    n = np.linalg.svd(A)[2][-1]
    return n * np.sign(n[2])


print(up())
basis = basis @ Rotation.align_vectors([up()], [[0, 0, 1]])[0].as_matrix()


def cross(m):
    A = []
    B = []
    for row, p in zip(cams, m):
        if p is None:
            continue
        C, R = camera(row)
        f, k, l = intr
        n = (np.array(p) - [605.5, 454]) / 1211 / f
        v = n
        for _ in range(6):
            v = n / (1 + k * (v @ v) + l * (v @ v) ** 2)
        d = R.T @ np.r_[v, 1]
        M = np.eye(3) - np.outer(d, d) / (d @ d)
        A.extend(M)
        B.extend(M @ C)
    X = np.linalg.lstsq(A, B, rcond=None)[0]
    return X, np.linalg.norm(A @ X - B)


for k, m in marks.items():
    X, e = cross(m)
    print(k, X.round(3), round(e, 3))


def plane(i, y, *points):
    C, R = camera(cams[i])
    for x, z in points:
        n = ([x, z] - np.array([605.5, 454])) / 1211 / intr[0]
        d = R.T @ np.r_[n / (1 + intr[1] * (n @ n)), 1]
        print(x, z, (C + (y - C[1]) / d[1] * d).round(2))


# Re-estimate baseline direction from paired rays, preserving its length.
original = camera
C0, R0 = original(cams[0])
C1, R1 = original(cams[1])


def direction(R, p):
    v = (np.array(p) - [605.5, 454]) / 1211 / intr[0]
    q = v
    for _ in range(5):
        q = v / (1 + intr[1] * (q @ q) + intr[2] * (q @ q) ** 2)
    return R.T @ np.r_[q, 1]


N = np.array(
    [
        np.cross(direction(R0, a), direction(R1, b))
        for k, (a, b) in marks.items()
        if k != "roof"
    ]
)
v = np.linalg.svd(N)[2][-1]
baseline = v * ((C1 - C0) @ v)
print("correction", baseline - (C1 - C0))


def camera(row):
    return (C0, R0) if row == cams[0] else (C0 + baseline, R1)


p = {k: cross(m)[0] for k, m in marks.items()}
angle = np.arctan2(*(p["right"] - p["foot"])[1::-1])
axes = Rotation.from_euler("z", angle).as_matrix()


def local(P):
    return (P - p["foot"]) @ axes * 0.51


for k, Q in p.items():
    print(k, local(Q).round(2), round(cross(marks[k])[1], 2))
for c in cams:
    print(local(camera(c)[0]))
W = 21.51
for row in cams:
    C, R = camera(row)
    out.append(
        dict(
            position=(local(C) - [0.605, -0.55, 0]).tolist(),
            rotation=(R @ axes).tolist(),
            lens=intr,
        )
    )
# Last frame was captured sideways. Fit it only after the stereo geometry.
p0 = (
    Rotation.from_euler("z", -90, degrees=True)
    * Rotation.from_rotvec([1.42, 0.29, -0.29])
).as_rotvec()
pose(
    [
        [x + 10.15, y + 0.55, z, u, v]
        for x, y, z, u, v in [
            (0, 0, 0, 979, 582),
            (0, 0, 3.86, 806, 586),
            (5.78, -0.72, 7, 616, 349),
            (10.8, -0.72, 5, 694, 91),
            (5.91, -0.7, 10.25, 458, 359),
            (8.5, -0.7, 8.35, 543, 219),
            (9.45, -0.78, 9.8, 467, 184),
            (5.91, -0.7, 19.93, 26, 403),
            (8.5, -0.7, 18.04, 86, 277),
            (0, 0, 17.63, 143, 628),
        ]
    ],
    [16.1, -20.5, 3.7, *p0],
)
