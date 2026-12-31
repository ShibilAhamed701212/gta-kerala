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


W = 13.03
pose(
    rect(
        2.46, 8.25, -0.765, 2.915, 3.799, [298, 466], [622, 457], [614, 512], [291, 515]
    )
    + rect(
        2.39,
        6.414,
        -0.225,
        5.797,
        7.425,
        [310, 262],
        [535, 244],
        [534, 339],
        [310, 354],
    )
    + rect(
        11.908,
        13.03,
        -0.222,
        2.024,
        2.697,
        [899, 539],
        [1015, 536],
        [1022, 575],
        [896, 580],
    )
    + [[3.181, 0, 0, 355, 698], [10.293, 0, 0, 764, 678], [8.137, 0, 7.122, 596, 267]],
    [6, -17, 3, 1.55, -0.06, 0.08],
)
