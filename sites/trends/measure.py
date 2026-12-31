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


W = 15.99
pose(
    rect(0, W, -0.36, 7.455, 14.112, [246, 212], [816, 213], [844, 449], [237, 460])
    + rect(0, W, -0.402, 3.108, 4.513, [230, 577], [855, 556], [862, 609], [228, 629])
    + [
        [15.7, 0, 0, 850, 735],
        [0.2, 0, 0, 236, 757],
        [0.78, 0, 7.302, 271, 469],
        [15.21, 0, 7.302, 817, 458],
    ],
    [11, -26.8, 2.8, 1.73, 0.046, -0.06],
)
