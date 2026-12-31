import numpy as np, json
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

out = []


def pose(points, seed, lens=(0.85, 0, 0)):
    """Fit a comparison pose to projected landmarks. All XYZ fixed."""
    marks = np.asarray(points, float)

    def R(p):
        return Rotation.from_rotvec(p[3:]).as_matrix()

    def residual(p):
        q = (marks[:, :3] - p[:3]) @ R(p).T
        uv = q[:, :2] / q[:, 2:]
        r = (uv * uv).sum(1, keepdims=True)
        return (
            uv * 1211 * lens[0] * (1 + lens[1] * r + lens[2] * r * r)
            + [605.5, 454]
            - marks[:, 3:]
        ).flatten()

    p = least_squares(residual, seed, loss="soft_l1", f_scale=18).x
    print(p.round(2), "median px", round(np.median(abs(residual(p))), 1))
    out.append(
        dict(
            position=(p[:3] - [W / 2, 0, 0]).tolist(),
            rotation=R(p).tolist(),
            lens=lens,
            estimated=True,
        )
    )
    json.dump(out, open("cameras.json", "w"), indent=1)


def rect(a, b, y, z, h, tl, tr, br, bl):
    return [
        [x, y, t, *p]
        for x, t, p in [(a, h, tl), (b, h, tr), (b, z, br), (a, z, bl)]
        if p
    ]


W = 7.95
pose(
    rect(4.36, 7.95, -0.58, 1.96, 2.65, [409, 279], [775, 292], [774, 358], [407, 345])
    + rect(0, 4.18, -0.39, 2.36, 3.07, None, [376, 241], [375, 312], None)
    + rect(5.63, 6.32, 0, 3.262, 4.31, [530, 122], [600, 123], [597, 226], [529, 224])
    + [
        [4.33, 0, 0, 401, 533],
        [7.89, 0, 0, 746, 543],
        [2.26, 0, 0.4, 180, 503],
        [7.91, 0, 4.54, 770, 102],
    ],
    [5.5, -10.3, 1.6, 1.57, 0.02, -0.02],
)
