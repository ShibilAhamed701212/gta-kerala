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
    [12.499678, 74.987571, 1.84, 0.55128, 1.90166, -1.90166],
    [12.4996761, 74.9874212, 2.12, 0.56374, 1.83464, -1.84714],
]
intr = [0.8507, 0.00048, 0.00002]
basis = Rotation.from_euler("z", 187.2, degrees=True).as_matrix()
marks = {
    "Emerald": [[902, 225], [405, 144]],
    "bottom": [[904, 341], [406, 307]],
    "yellow": [[921, 295], [424, 244]],
    "blue": [[1097, 304], [750, 280]],
    "left": [[922, 375], [425, 350]],
    "right": [[1098, 364], [745, 359]],
    "awning": [[1195, 205], [832, 155]],
    "corner": [[1101, 311], [755, 297]],
}
verticals = [
    (0, 579, 176, 584, 327),
    (0, 902, 225, 904, 341),
    (0, 1101, 307, 1099, 392),
    (1, 405, 144, 406, 308),
    (1, 426, 242, 425, 352),
    (1, 750, 280, 743, 592),
    (1, 986, 283, 967, 599),
]


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.9875) * 108560, (a - 12.49968) * 111195, z]) @ basis,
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


W = 23.5
pose(
    rect(0, 6.5, -0.62, 2.824, 3.332, None, [997, 302], [994, 371], None)
    + [
        [3.423, -0.62, 2.991, 453, 309],
        [1.327, -0.62, 3.139, 128, 244],
        [6.52, 0, 0.16, 918, 708],
        [3.423, 0, 0.16, 516, 825],
        [3.487, 0, 2.651, 556, 381],
        [7.996, -0.33, 3.939, 1114, 230],
        [8.531, -0.33, 2.749, 1175, 396],
    ],
    [1, -4, 1.85, 1.48, -0.32, 0.32],
    (0.8588, 0.00003, -0.00003),
)
pose(
    rect(6.49, 12.877, -0.34, 2.733, 4.017, None, [981, 107], [997, 332], [124, 256])
    + rect(9.469, 9.862, 0, 0.19, 2.658, [549, 329], [595, 331], [614, 728], [565, 756])
    + [
        [6.568, 0, 0.17, 103, 860],
        [12.724, 0, 0.18, 934, 661],
        [16.574, -0.375, 2.734, 1158, 375],
        [16.609, 0, 0.13, 1163, 638],
    ],
    [5, -5, 1.85, 1.47, -0.44, 0.45],
)
for c in cams:
    C, R = camera(c)
    out.append(
        dict(
            position=((C - [-11, 22.5, -7.2]) * 0.25).tolist(),
            rotation=R.tolist(),
            lens=intr,
        )
    )
json.dump(out, open("cameras.json", "w"), indent=1)
