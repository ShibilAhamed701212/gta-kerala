import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.5004013, 74.9892815, 2.18, 1.48191, 0.59590, -0.59163],
    [12.5005499, 74.9894045, 1.58, 1.28004, 1.04129, -1.07952],
]
intr = [1.07117, 0.00423, 0.00089]
marks = {
    "ramraj": [[948, 196], [321, 224]],
    "arcade": [[904, 40], [333, 101]],
    "corner": [[948, 365], [321, 374]],
    "brother": [[1111, 286], [958, 261]],
}
basis = Rotation.from_euler("z", 55, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.98928) * 108560, (a - 12.5004) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 193, 153, 191, 431),
    (0, 728, 208, 732, 347),
    (0, 922, 209, 939, 435),
    (0, 562, 452, 566, 599),
    (1, 299, 307, 297, 389),
    (1, 848, 247, 845, 427),
    (1, 806, 442, 810, 630),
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
basis = basis @ Rotation.align_vectors([[-0.029, 0.03, 1]], [[0, 0, 1]])[0].as_matrix()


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


# Front plane depth constrained by provided approx 8.1 m span and level roof.
plane(
    1,
    12.66,
    (272, 281),
    (871, 208),
    (300, 309),
    (844, 425),
    (289, 390),
    (486, 467),
    (550, 287),
    (831, 262),
)
plane(0, 18, (1023, 351), (1045, 479), (1044, 516))
origin = [14.36, 13.33, -0.275]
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
