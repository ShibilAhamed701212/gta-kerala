import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.4996329, 74.9872036, 2.08, 1.51152, 0.13132, -0.16690],
    [12.4996344, 74.9871725, 1.97, 1.60171, 0.11189, -0.12066],
    [12.4996341, 74.9871613, 1.95, 1.58065, 0.24481, -0.20077],
]
intr = [0.72106, 0.01648, -0.01826]
marks = {
    "online": [[508, 375], [943, 255]],
    "window": [[611, 257], [990, 133]],
    "ticket": [[586, 588], [955, 499]],
    "Central R": [[496, 481], [876, 383], [1201, 401]],
    "Central L": [None, [580, 291], [861, 297]],
    "step": [None, [570, 630], [836, 652]],
    "AC": [None, [458, 223], [723, 226]],
    "Friends R": [None, [551, 324], [830, 330]],
    "Friends L": [None, [292, 324], [548, 326]],
    "window L": [None, [197, 218], [454, 220]],
    "bucket": [[518, 639], [896, 555]],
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


origin = [16.1, 77.9, 0.25]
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
