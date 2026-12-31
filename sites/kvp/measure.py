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


W = 6.86
pose(
    rect(
        0.057,
        2.998,
        -0.49,
        2.315,
        3.021,
        [956, 413],
        [1172, 405],
        [1174, 456],
        [957, 460],
    )
    + rect(
        0.066,
        2.961,
        0.162,
        4.139,
        7.627,
        [947, 85],
        [1152, 66],
        [1157, 314],
        [955, 322],
    )
    + [
        [0.056, -0.26, 0, 958, 611],
        [3.041, -0.26, 0, 1168, 623],
        [0, -0.907, 7.994, 899, 43],
    ],
    [1.15, -13.19, 2.76, 1.57, 0.443, -0.409],
)
