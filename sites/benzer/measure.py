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


W = 9.01
pose(
    rect(
        3.177,
        8.919,
        -0.377,
        3.054,
        3.566,
        [377, 404],
        [989, 412],
        [994, 467],
        [375, 457],
    )
    + rect(
        3.241,
        8.903,
        -0.638,
        5.186,
        5.838,
        [348, 180],
        [1030, 167],
        [1006, 227],
        [367, 244],
    )
    + [
        [3.27, 0, 1.019, 375, 654],
        [5.988, 0, 0.36, 667, 737],
        [6.096, 0, 5.177, 678, 233],
        [0.101, 0, 3.452, 41, 415],
        [0.112, 0, 1.089, 48, 638],
    ],
    [5, -9.8, 2, 1.57, 0.052, -0.05],
)
