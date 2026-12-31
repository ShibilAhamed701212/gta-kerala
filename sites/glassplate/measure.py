import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.4992551, 74.9868495, 1.89, 1.18344, -1.26681, 1.29908],
    [12.4993253, 74.9868587, 2.11, 1.03434, -1.44832, 1.44827],
]
intr = [0.85694, -0.00094, -0.00279]
marks = {
    "peak A": [[142, 48], [461, 66]],
    "peak B": [[390, 40], [716, 76]],
    "valley": [[259, 123], [591, 150]],
    "board right": [[473, 298], [886, 334]],
    "board lower": [[474, 389], [889, 417]],
    "stool": [[305, 558], [654, 580]],
    "milk": [[487, 367], [890, 395]],
    "juice counter": [[708, 612], [1016, 605]],
    "column": [[850, 621], [1138, 608]],
    "pot": [[226, 184], [527, 210]],
    "rail": [[166, 255], [474, 280]],
    "roof edge": [[489, 190], [813, 222]],
    "milk window": [[854, 324], [1115, 348]],
}
basis = Rotation.from_euler("z", 259, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.98685) * 108560, (a - 12.4993) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 474, 299, 474, 388),
    (0, 860, 244, 854, 321),
    (0, 855, 437, 848, 607),
    (0, 403, 163, 399, 298),
    (1, 885, 336, 888, 417),
    (1, 935, 261, 934, 342),
    (1, 589, 203, 588, 329),
    (1, 804, 214, 804, 321),
]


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


origin = [1.17, 14.35, -0.394]
json.dump(
    [
        dict(
            position=(camera(c)[0] - origin).tolist(),
            rotation=camera(c)[1].tolist(),
            lens=intr,
        )
        for c in cams
    ],
    open("cameras.json", "w"),
    indent=1,
)
