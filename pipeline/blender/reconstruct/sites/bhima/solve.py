"""Run from reconstruct with python3 sites/bhima/solve.py to reproduce the eye-height bounds."""

import json
import sys
from pathlib import Path
from unittest.mock import patch
from scipy.optimize import least_squares
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import calibrate


def solve():
    data = json.loads((here / "landmarks.json").read_text())

    def eye_bounds(fun, x, **kw):
        # One shared focal length followed by six pose values for each camera.
        lo = np.full_like(x, -np.inf)
        hi = -lo
        i = len(data["unknown"]) + 3
        lo[i::6] = 1.4
        hi[i::6] = 1.6
        return least_squares(fun, x, bounds=(lo, hi), **kw)

    with patch.object(calibrate, "least_squares", eye_bounds):
        result = calibrate.solve(here.name, data)
    (here / "cameras.json").write_text(json.dumps(result, indent=1))
    print(result)


if __name__ == "__main__":
    solve()
