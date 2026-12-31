import numpy as np
from scipy.spatial.transform import Rotation
import json

cams = [
    [12.4998675, 74.9885682, 1.86, 0.82159, -1.6948, 1.62694],
    [12.499891, 74.9886113, 1.91, 0.79265, -1.66401, 1.69066],
    [12.4999524, 74.9887241, 2.23, 0.5114, -1.9468, 2.01192],
]
intr = [0.80413, 0.00753, -0.00345]
marks = {
    "Rahman R": [[146, 440], [374, 478], [948, 522]],
    "Rahman L": [None, [158, 358], [655, 347]],
    "Kadavath": [None, [162, 399], [650, 398]],
    "Best": [[186, 393], [417, 426], [978, 463]],
    "Best R": [[356, 381], [638, 412]],
    "Brothers": [[343, 390], [628, 425]],
    "Brothers R": [[523, 446], [867, 492]],
    "window": [[411, 305], [620, 335], [966, 370]],
    "milma": [[553, 336], [913, 365]],
    "tiles": [[479, 289], [705, 317], [1056, 361]],
    "blue eave": [[452, 72], [747, 71]],
    "gutter": [[165, 126], [386, 123], [894, 108]],
    "vegetables": [[626, 640], [922, 721]],
    "column": [[259, 460], [463, 495], [888, 532]],
    "Coils": [[221, 265], [437, 278], [924, 296]],
    "roof": [[834, 184], [1187, 189]],
    "pink window": [[681, 281], [975, 309]],
}
basis = Rotation.from_euler("z", 207, degrees=True).as_matrix()


def camera(row):
    a, b, z, *r = row
    return (
        np.array([(b - 74.9887) * 108560, (a - 12.4999) * 111195, z]) @ basis,
        Rotation.from_rotvec(r).as_matrix() @ basis,
    )


verticals = [
    (0, 554, 338, 550, 444),
    (0, 824, 332, 821, 445),
    (0, 843, 445, 849, 649),
    (0, 623, 464, 625, 617),
    (0, 413, 309, 411, 376),
    (1, 914, 366, 911, 487),
    (1, 746, 328, 747, 416),
    (1, 457, 490, 456, 622),
    (1, 868, 419, 869, 490),
    (2, 654, 348, 642, 503),
    (2, 966, 371, 948, 519),
    (2, 292, 380, 289, 472),
    (2, 951, 359, 943, 467),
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


plane(
    0,
    13.25,
    (844, 416),
    (1208, 427),
    (868, 661),
    (1173, 677),
    (844, 202),
    (1174, 168),
    (942, 331),
    (1206, 305),
    (1206, 401),
)
origin = [13.32, 13.25, -1.85]
C, R = camera(cams[0])
json.dump(
    [dict(position=(C - origin).tolist(), rotation=R.tolist(), lens=intr)],
    open("cameras.json", "w"),
    indent=1,
)
