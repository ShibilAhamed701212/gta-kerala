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


W = 12.18
pose(
    rect(0, 12.18, -0.876, 2.431, 3.895, None, [1142, 262], [1126, 378], None)
    + rect(8.509, 9.61, 0, 0.29, 2.19, [781, 402], [873, 405], [875, 587], [782, 588])
    + rect(
        4.083, 6.915, 0.745, 4.072, 4.97, [376, 163], [624, 180], [624, 247], [376, 239]
    )
    + [
        [11.37, 0, 0, 1033, 602],
        [3.886, 0, 2.261, 366, 399],
        [7.574, 0, 2.261, 701, 404],
    ],
    [7.6, -11.1, 2, 1.57, 0.12, -0.13],
)
