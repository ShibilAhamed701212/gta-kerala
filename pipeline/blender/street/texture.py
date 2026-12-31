"""Bake granular asphalt at 2 cm per pixel, with periodic, multi-scale wear."""

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

rng = np.random.default_rng(12)
a = rng.normal(0, 8, (2048, 2048)).astype("f")
for sigma, amp in [(2, 3), (12, 4), (95, 5)]:
    v = gaussian_filter(rng.normal(size=a.shape).astype("f"), sigma, mode="wrap")
    a += v * amp / v.std()
a += rng.choice([0, 26, -27], size=a.shape, p=[0.92, 0.045, 0.035])
Image.fromarray(np.clip(a[:, :, None] + [133, 121, 119], 0, 255).astype("uint8")).save(
    "aggregate.jpg", quality=91
)
