import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.4996858, 74.9875648, 2.14, 1.58569, 0.44928, -0.40198],
    [12.4996843, 74.9874973, 2, 1.50856, 0.32508, -0.33472],
    [12.4996851, 74.9874531, 1.94, 1.57599, 0.09740, -0.11224],
]
intr = [0.73940, 0.01163, 0.00295]
marks = {
    "electronics": [[235, 301], [621, 343], [862, 282]],
    "electronics end": [[404, 304], [939, 341], [1210, 288]],
    "glass top": [[326, 171], [707, 177], [899, 105]],
    "glass end": [[421, 268], [876, 312], [1086, 257]],
    "step": [[271, 511], [605, 628], [785, 601]],
    "T P": [[418, 276], [965, 296]],
    "curtain": [[557, 66], [1084, 37]],
    "basket": [[419, 528], [918, 652]],
}


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.987) * 108560, (a - 12.499) * 111195, z]),
        Rotation.from_rotvec(r).as_matrix(),
    )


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
        d = R.T @ np.r_[n / (1 + 0.01163 * (n @ n)), 1]
        print(x, z, (C + (y - C[1]) / d[1] * d).round(2))


origin = [54.39, 85.55, 0.19]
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
