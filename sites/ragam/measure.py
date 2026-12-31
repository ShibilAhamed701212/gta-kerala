import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.4998932, 74.9883968, 1.9, 0.49164, 1.95701, -1.89359],
    [12.4998857, 74.9883134, 2.1, 0.64881, 1.82683, -1.82688],
]
intr = [0.8606, -0.00155, -0.00071]
marks = {
    "M of Mat": [[1050, 176], [157, 31]],
    "mat swatches left": [[1152, 185], [416, 67]],
    "swatches foot": [[1147, 310], [409, 265]],
    "striped mat": [[981, 283], [7, 211]],
    "hanging bag": [[957, 366], [31, 357]],
    "pillar": [[986, 348], [383, 353]],
}
basis = Rotation.from_euler("z", 175, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.98836) * 108560, (a - 12.4999) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 345, 58, 324, 251),
    (0, 265, 287, 256, 650),
    (0, 687, 309, 677, 523),
    (0, 909, 136, 902, 283),
    (0, 982, 325, 979, 414),
    (1, 585, 94, 585, 283),
    (1, 420, 357, 420, 442),
    (1, 779, 361, 783, 524),
    (1, 818, 275, 819, 602),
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


origin = [2.25, 11, 0]
scale = 0.68
out = [
    dict(
        position=((camera(c)[0] - origin) * scale).tolist(),
        rotation=camera(c)[1].tolist(),
        lens=intr,
    )
    for c in cams
]
# Alone. Estimate a viewing pose for comparison only, without contributing to the stereo solve.
from scipy.optimize import least_squares

points = np.array(
    [
        [-10, 11, 0.11],
        [-6.52, 11, 0.13],
        [-10, 11, 3.92],
        [-6.52, 11, 3.91],
        [-8.26, 9.39, 6.28],
        [-4.54, 9.39, 6.28],
        [-8.26, 9.39, 4],
        [-4.54, 9.39, 4],
        [-4.37, 9.98, 5.89],
        [-4.37, 9.98, 3.93],
    ]
)
pix = np.array(
    [
        [535, 630],
        [793, 596],
        [535, 341],
        [790, 341],
        [681, 72],
        [1019, 111],
        [674, 281],
        [1009, 287],
        [1044, 166],
        [1035, 328],
    ]
)


def err(t):
    q = (points - t[:3]) @ Rotation.from_rotvec(t[3:]).as_matrix().T
    return (605.5 + q[:, :2] / q[:, 2:] * 0.85 * 1211 - [0, 151.5] - pix).flatten()


t = least_squares(err, [-4, 0, 2.3, 1.57, 0.37, -0.37]).x
print(t, err(t))
out.append(
    dict(
        position=((t[:3] - origin) * scale).tolist(),
        rotation=Rotation.from_rotvec(t[3:]).as_matrix().tolist(),
        lens=[0.85, 0, 0],
        estimated=True,
    )
)
json.dump(out, open("cameras.json", "w"), indent=1)
