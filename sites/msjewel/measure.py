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


W = 14.23
pose(
    rect(0.18, 2.358, -0.32, 2.68, 3.862, [559, 52], [924, 109], [922, 249], [546, 234])
    + rect(
        0.192, 2.172, 0, 0.204, 2.565, [556, 257], [826, 268], [827, 555], [558, 605]
    )
    + [
        [4.81, 0.025, 0.304, 1075, 538],
        [4.81, 0, 2.647, 1072, 265],
        [2.601, -0.78, 3.366, 917, 133],
    ],
    [0.46, -5.64, 1.49, 1.56, -0.34, 0.31],
)
pose(
    rect(4.818, 7.505, 0, 0.283, 2.687, [531, 235], [839, 243], [841, 554], [558, 613])
    + rect(4.54, 4.825, 0, 0.283, 2.69, [464, 229], [536, 231], [552, 617], [485, 639])
    + [
        [7.899, 0, 0, 936, 616],
        [7.898, -0.293, 3.435, 989, 79],
        [7.899, -0.293, 2.686, 979, 227],
        [3.694, -0.326, 3.27, 306, 91],
        [6.811, -0.326, 2.899, 813, 176],
    ],
    [2, -5, 1.7, 1.49, -0.31, 0.28],
)
pose(
    rect(7.987, 14.23, -0.463, 2.864, 3.716, None, None, [900, 179], None)
    + [
        [10.016, -0.394, 2.77, 221, 150],
        [11.27, -0.394, 2.775, 511, 162],
        [13.318, -0.21, 2.682, 769, 206],
        [13.339, -0.21, 1.567, 768, 465],
        [14.19, 0, 0.17, 848, 644],
        [11.43, 0, 0.209, 437, 667],
        [9.394, 0, 0.212, 155, 748],
        [12.258, -0.482, 3.082, 709, 104],
    ],
    [9, -5, 1.77, 1.54, -0.23, 0.23],
    (0.8588, 0.00003, -0.00003),
)
