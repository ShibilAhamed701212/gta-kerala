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


W = 34.94
pose(
    rect(
        27.57,
        28.91,
        -0.99,
        0.546,
        5.996,
        [784, 105],
        [940, 104],
        [928, 724],
        [773, 713],
    )
    + rect(20.47, 23.91, 0, 1.36, 2.91, [84, 442], [422, 453], [419, 614], [83, 595])
    + rect(
        29.89,
        31.36,
        0,
        0.182,
        2.583,
        [1028, 490],
        [1200, 497],
        [1192, 754],
        [1026, 742],
    )
    + rect(23.89, 25.58, 0, 5.22, 6.86, [436, 42], [610, 44], [607, 211], [431, 209]),
    [26.7, -10, 2, 1.57, 0.15, -0.12],
)
