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


W = 12
pose(
    rect(0, 12, -0.35, 8.06, 9.27, [360, 112], [1078, 95], [1079, 172], [356, 182])
    + rect(0, 6.58, -0.59, 3.13, 4.41, [353, 405], [749, 417], [748, 495], [348, 480])
    + rect(
        6.58, 12, -0.59, 3.13, 4.41, [749, 417], [1086, 424], [1086, 509], [748, 495]
    )
    + [
        [0, 0, 0, 343, 661],
        [6.58, 0, 0, 742, 698],
        [12, 0, 0, 1075, 727],
        [12, 0, 9.27, 1078, 95],
    ],
    [4, -17, 2, 1.57, -0.16, 0.16],
)
