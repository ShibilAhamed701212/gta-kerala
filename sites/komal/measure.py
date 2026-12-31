import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.4996843, 74.9874973, 2, 1.50856, 0.32508, -0.33472],
    [12.4996851, 74.9874531, 1.94, 1.57599, 0.09740, -0.11224],
    [12.4996817, 74.9874018, 1.92, 1.52456, 0.29419, -0.32211],
]
intr = [0.73940, 0.01163, 0.00295]
marks = {
    "KL left": [[424, 381], [534, 325]],
    "KL right": [[621, 385], [808, 330]],
    "KL sill": [[423, 630], [541, 617]],
    "KL door": [[604, 643], [780, 624]],
    "gold": [[297, 246], [318, 153], [1063, 134]],
    "window": [[208, 300], [179, 213], [889, 211]],
    "eave": [[655, 186], [826, 110]],
    "column": [None, [110, 390], [835, 404]],
    "column right": [None, [418, 397], [1201, 410]],
    "Komal right": [None, [27, 311], [789, 311]],
    "rack": [None, [197, 530], [946, 552]],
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


plane(
    2,
    85.7,
    (50, 622),
    (285, 622),
    (443, 632),
    (804, 648),
    (70, 188),
    (467, 155),
    (864, 87),
    (540, 235),
    (720, 226),
    (285, 383),
)
plane(2, 84.76, (409, 317), (787, 425), (225, 345), (405, 432))
plane(
    1,
    85.7,
    (424, 376),
    (521, 360),
    (819, 379),
    (545, 110),
    (10, 63),
    (828, 72),
    (419, 290),
)
plane(1, 86.3, (646, 219), (712, 297), (379, 304), (320, 217))
print(cross([None, [418, 397], [1201, 410]]))
origin = [39.75, 85.7, 0]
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
