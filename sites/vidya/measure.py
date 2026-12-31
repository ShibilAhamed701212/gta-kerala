import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.5003209, 74.9892244, 2.24, 1.50323, 0.50848, -0.40304],
    [12.5004013, 74.9892815, 2.18, 1.48191, 0.59590, -0.59163],
    [12.5005499, 74.9894045, 1.58, 1.28004, 1.04129, -1.07952],
]
intr = [1.07117, 0.00423, 0.00089]
marks = {
    "gold trim": [[784, 210], [193, 149]],
    "joint": [[768, 448], [191, 431]],
    "bar": [[777, 381], [190, 347]],
    "logo": [[924, 405], [403, 368]],
    "column": [[981, 600], [566, 603], [127, 566]],
    "back": [None, [904, 40], [333, 101]],
    "ramraj": [None, [948, 196], [321, 224]],
    "logo2": [None, [730, 211], [185, 264]],
    "Jockey": [[620, 462], [57, 464]],
    "right": [None, [948, 365], [321, 374]],
}
basis = Rotation.from_euler("z", 55, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.98928) * 108560, (a - 12.5004) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 784, 216, 775, 444),
    (0, 59, 342, 42, 565),
    (0, 986, 469, 984, 600),
    (1, 193, 153, 191, 431),
    (1, 728, 208, 732, 347),
    (1, 922, 209, 939, 435),
    (1, 562, 452, 566, 599),
    (2, 320, 230, 322, 274),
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
basis = basis @ Rotation.align_vectors([[0.0001, 0.03, 1]], [[0, 0, 1]])[0].as_matrix()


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


origin = [-1.39, 17.4, 0.435]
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
