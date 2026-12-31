import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.5017579, 74.9907372, 2.01, 0.78240, -1.56371, 1.84456],
    [12.5017438, 74.9907342, 1.96, 1.02715, -1.45700, 1.45699],
]
intr = [0.69799, 0.0112, 0.0037]
marks = {
    "airtel TR": [[715, 427], [921, 270]],
    "airtel BR": [[715, 526], [919, 385]],
    "clock": [[612, 363], [797, 214]],
    "bags TL": [[749, 216], [964, 0]],
    "bags BL": [[730, 468], [946, 315]],
    "shelf": [[421, 694], [623, 578]],
    "shelf2": [[209, 694], [416, 579]],
    "shelf3": [[631, 694], [837, 578]],
    "red": [[737, 615], [948, 483]],
    "counter": [[415, 724], [577, 602]],
    "cabinet": [[641, 895], [804, 777]],
    "phone": [[499, 156], [642, -7]],
    "airtel logo": [[264, 402], [415, 300]],
    "Basil": [[431, 193], [562, 58]],
    "E": [[445, 282], [585, 158]],
}
basis = Rotation.from_euler("z", -106, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.99074) * 108560, (a - 12.50175) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 749, 216, 730, 468),
    (0, 729, 143, 715, 526),
    (0, 423, 517, 421, 696),
    (0, 617, 523, 644, 893),
    (1, 964, 0, 946, 315),
    (1, 919, 269, 920, 385),
    (1, 425, 379, 415, 580),
    (1, 173, 380, 150, 705),
    (1, 805, 600, 803, 777),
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


# Similarity scale estimated from camera heights, counter and packaging size.
scale = 0.4
origin = [1.697, 3.49, -1.20]
plane(1, 7.85, (105, 248), (917, 269), (919, 386))
plane(0, 8.28, (748, 218), (1091, 315), (1095, 520), (735, 471))
json.dump(
    [
        dict(
            position=(camera(c)[0] * scale - origin).tolist(),
            rotation=camera(c)[1].tolist(),
            lens=intr,
        )
        for c in cams
    ],
    open("cameras.json", "w"),
    indent=1,
)
