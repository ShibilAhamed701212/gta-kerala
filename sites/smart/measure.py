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


W = 14.8
pose(
    [
        [0, 0, 3.11, 1154, 438],
        [0, 0, 0.14, 1198, 695],
        [0, 0, 3.65, 1147, 374],
        [0, 0, 6.3, 1113, 61],
        [0, 1.65, 3.08, 1053, 450],
        [0, 1.65, 0.62, 1062, 644],
        [0, 5.52, 2.911, 851, 473],
        [0, 5.52, 3.351, 849, 433],
        [0, 1.66, 4.11, 1046, 357],
        [0, 4.87, 4.11, 873, 389],
    ],
    [-7, -3, 2.1, 1.45, -0.55, 0.55],
    (0.86060, -0.00155, -0.00071),
)
pose(
    rect(0.39, 3.62, -0.49, 2.905, 4.475, None, [1043, 44], [1056, 254], [567, 249])
    + rect(0.38, 3.55, 0, 0.15, 2.81, [519, 286], [972, 279], None, [528, 719])
    + [
        [0, 0, 0.14, 451, 724],
        [0, 0, 3.615, 402, 232],
        [0, 1.65, 0.655, 351, 601],
        [0, 1.65, 2.674, 336, 318],
        [0, 5.57, 0.16, 155, 612],
        [0, 5.57, 2.91, 151, 346],
        [4.01, -0.47, 3.992, 1088, 105],
    ],
    [-2, -5, 1.9, 1.55, -0.31, 0.33],
)
pose(
    rect(5.64, 11.85, -0.51, 2.96, 4.144, None, [1010, 182], [1013, 306], [0, 213])
    + rect(5.82, 6.78, 0, 0.18, 2.986, [29, 221], [223, 239], [214, 764], [45, 789])
    + [
        [11.71, 0, 0.14, 1009, 664],
        [12.44, -0.45, 3.422, 1061, 240],
        [12.44, -0.45, 2.61, 1063, 366],
        [9.14, -0.31, 1.142, 713, 537],
    ],
    [4, -4, 1.8, 1.52, -0.4, 0.4],
)
pose(
    rect(12.44, 14.785, -0.45, 2.61, 3.422, None, None, [568, 143], None)
    + [
        [14.646, 0, 0.16, 484, 592],
        [14.646, 0, 2.55, 498, 182],
        [14.246, -0.175, 1.009, 445, 473],
        [14.28, -0.165, 0.187, 447, 632],
        [13.321, -0.17, 1.012, 233, 496],
        [14.81, 0, 2.548, 554, 187],
        [14.81, 0, 0.16, 553, 606],
    ],
    [12, -4, 1.8, 1.62, -0.32, 0.34],
)
