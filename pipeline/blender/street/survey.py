import json, numpy as np, math
from pathlib import Path

axis = json.load(open(Path(__file__).with_name("axis.json")))


def en(p):
    return (np.array(p) - axis["origin"])[..., ::-1] * [108560, 111195]


P = en(axis["mg_lat_lon"])
S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def at(s):
    return np.array([np.interp(s, S, p) for p in P.T])


def normal(s):
    x, y = at(s + 3) - at(s - 3)
    return np.array([-y, x]) / math.hypot(x, y)


def project(p):
    s = min(np.arange(0, S[-1], 0.05), key=lambda s: np.linalg.norm(at(s) - p))
    return np.round([s, (p - at(s)) @ normal(s)], 2)


def rot(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = (
        math.cos(yaw),
        math.sin(yaw),
        math.cos(pitch),
        math.sin(pitch),
        math.cos(roll),
        math.sin(roll),
    )
    f = np.array([sy * cp, cy * cp, sp])
    r = np.array([cy, -sy, 0])
    u = np.cross(r, f)
    return cr * r + sr * u, -sr * r + cr * u, f


def probe(q, u, v, h=0):
    r, t, f = rot(*q[3:6])
    a = (u - 605.5) * r + (454 - v) * t + q[6] * f
    return q[:2] + a[:2] * (h - q[2]) / a[2]
