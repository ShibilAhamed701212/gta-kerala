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


W = 13.11
pose(
    rect(
        5.022,
        8.371,
        -0.424,
        2.367,
        3.409,
        [110, 339],
        [402, 352],
        [398, 434],
        [103, 422],
    )
    + rect(
        5.131, 8.408, -0.161, 3.472, 6.572, [143, 72], [431, 63], [409, 351], [110, 337]
    )
    + rect(
        8.597,
        13.085,
        -0.399,
        1.989,
        2.918,
        [429, 385],
        [978, 390],
        [973, 497],
        [425, 475],
    )
    + [[5.777, 0, 0, 220, 644], [11.317, 0, 0, 713, 679], [8.489, 0, 0, 411, 664]],
    [6, -10.4, 2.5, 1.57, -0.18, 0.16],
)
pose(
    rect(
        5.022,
        8.371,
        -0.424,
        2.367,
        3.409,
        [557, 336],
        [880, 329],
        [878, 426],
        [553, 424],
    )
    + rect(
        5.131, 8.408, -0.161, 3.472, 6.572, [572, 59], [889, 22], [889, 320], [574, 322]
    )
    + rect(
        0.113,
        5.02,
        -0.424,
        2.367,
        3.257,
        [126, 351],
        [556, 348],
        [554, 428],
        [125, 424],
    )
    + [[5.37, 0, 0, 585, 647], [8.33, 0, 0, 861, 664], [0, 0, 6.27, 57, 92]],
    [8, -11, 2.51, 1.57, 0.24, -0.22],
)
