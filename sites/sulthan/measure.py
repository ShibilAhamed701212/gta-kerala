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


W = 16.04
pose(
    rect(
        10.79,
        14.807,
        -0.094,
        1.181,
        3.479,
        [670, 604],
        [968, 605],
        [995, 791],
        [669, 792],
    )
    + rect(
        5.54,
        10.133,
        -0.124,
        1.071,
        4.509,
        [305, 526],
        [620, 526],
        [610, 801],
        [251, 801],
    )
    + rect(0, W, -0.921, 7.724, 8.925, None, [1045, 218], [1054, 299], None)
    + rect(3.972, 11.91, -0.672, 9.105, 11.109, None, None, [771, 207], [244, 211])
    + [[10.79, 0, 5.231, 669, 472], [14.807, 0, 5.231, 956, 472]],
    [9.21, -12.867, 1.778, 1.347, 0.039, -0.078],
)
