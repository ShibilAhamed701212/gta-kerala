import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.5038193, 74.9931139, 2, 0.82459, -1.61160, 1.65225],
    [12.5037562, 74.9930868, 2, 0.93320, -1.56345, 1.56343],
]
intr = [0.80315, 0.00507, 0.00291]
marks = {
    "white": [[1144, 284], [256, 220]],
    "red": [[1167, 511], [257, 482]],
    "gym": [[930, 475], [54, 438]],
    "column": [[916, 176], [81, 98]],
    "blue": [[851, 95], [53, 8]],
    "ac": [[1066, 379], [264, 334]],
}
basis = Rotation.from_euler("z", -114.4, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.9931) * 108560, (a - 12.5038) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 1144, 284, 1167, 511),
    (0, 915, 176, 930, 475),
    (0, 208, 444, 205, 545),
    (0, 585, 450, 585, 545),
    (1, 271, 228, 257, 482),
    (1, 751, 240, 746, 487),
    (1, 1075, 43, 1075, 208),
    (1, 295, 490, 275, 784),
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


origin = [6.475, 7.66, 0.50]
out = [
    dict(
        position=(camera(c)[0] - origin).tolist(),
        rotation=camera(c)[1].tolist(),
        lens=intr,
    )
    for c in cams
]
# Pose only for comparison of the independent frame, fixed geometry.
from scipy.optimize import least_squares


def residual(p):
    q = (
        np.array(
            [
                [3.1, 7.07, 2.61],
                [6.37, 7.07, 2.61],
                [6.37, 7.07, 4.05],
                [3.03, 7.01, 4.36],
                [4.79, 6.99, 3.86],
                [6.43, 7.66, 0.51],
                [9.56, 7.66, 0.77],
                [3.82, 7.13, 4.55],
            ]
        )
        - p[:3]
    ) @ Rotation.from_rotvec(p[3:]).as_matrix().T
    return (
        q[:, :2] / q[:, 2:] * 1211 * 0.85
        + [605.5, 454]
        - [
            [372, 449],
            [880, 462],
            [877, 249],
            [362, 143],
            [648, 256],
            [840, 771],
            [1180, 739],
            [498, 159],
        ]
    ).ravel()


p = least_squares(residual, [3, 0.2, 2, 1.57, -0.3, 0.3]).x
print(p, residual(p))
out.append(
    dict(
        position=(p[:3] - origin).tolist(),
        rotation=Rotation.from_rotvec(p[3:]).as_matrix().tolist(),
        lens=[0.85, 0, 0],
    )
)
json.dump(out, open("cameras.json", "w"), indent=1)
