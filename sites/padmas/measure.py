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


W = 20.54
pose(
    rect(
        7.02, 11.54, -0.83, 2.94, 4.09, [370, 436], [1003, 456], [1000, 625], [364, 589]
    )
    + rect(
        7.98, 11.59, -0.1, 5.97, 6.73, [559, 94], [1029, 82], [1028, 177], [559, 197]
    )
    + rect(7.79, 11.34, -0.2, 3.91, 4.61, [532, 367], [960, 371], None, None)
    + [
        [7.38, 0, 2.62, 422, 620],
        [7.38, 0, 3.8, 426, 471],
        [7.45, -0.38, 6.32, 443, 150],
        [7.45, -0.38, 4.93, 432, 324],
        [12.39, 0, 2.95, 1094, 600],
    ],
    [8.8, -8, 2.9, 1.57, 0, 0],
)
