from PIL import Image, ImageDraw, ImageFont
import numpy as np

rng = np.random.default_rng(23)
im = Image.new("RGB", (2048, 2048), "#333534")


def board(n, bg, lines):
    a = Image.new("RGB", (1024, 512), "#" + bg)
    d = ImageDraw.Draw(a)
    for t, x, y, w, h, c in lines:
        if t in ("rect", "circle"):
            (d.rectangle if t == "rect" else d.ellipse)((x, y, x + w, y + h), "#" + c)
            continue
        font = ImageFont.truetype(
            (
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
                if t.isascii()
                else "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
            ),
            108,
        )
        mask = Image.new("L", (3200, 170))
        ImageDraw.Draw(mask).text((0, 0), t, font=font, fill=255)
        a.paste("#" + c, (x, y, x + w, y + h), mask.crop(mask.getbbox()).resize((w, h)))
    im.paste(a, (1024 * (n % 2), 512 * (n // 2)))


import math

for i, bg in enumerate(["214837", "60232e", "402435", "123b3c"]):
    a = Image.new("RGB", (1024, 512), "#" + bg)
    d = ImageDraw.Draw(a)
    d.ellipse(
        (99, -151, 932, 564), fill=["#133128", "#782c29", "#452331", "#1f4d4e"][i]
    )
    for j in range(3):
        for k in range(41):
            t = k / 40 * math.pi
            x = 512 + (186 + j * 49) * math.cos(t)
            y = 12 + (275 + j * 46) * math.sin(t)
            r = 8 + j * 3
            d.ellipse(
                (x - r, y - r, x + r, y + r), fill="#edd39c", outline="#906633", width=2
            )
    for k in range(13):
        t = 0.59 + k * 0.164
        x = 512 + 331 * math.cos(t)
        y = 13 + 427 * math.sin(t)
        for r, c in [
            (37, "#d6a753"),
            (29, "#fbddc3"),
            (23, "#4b906f"),
            (13, "#e5c487"),
        ]:
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    im.paste(a, (i % 2 * 1024, i // 2 * 512))


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(80, 70) * 0.035 + noise(2048, 2048) * 0.032))
    .clip(0, 255)
    .astype("uint8")
).save("boards.jpg", quality=94)
a = (
    noise(2048, 2048) * 8
    + noise(270, 310) * 7
    + noise(53, 85) * 7
    + noise(10, 19) * 10
    - np.maximum(0, noise(8, 300) - 1) * 21
)
Image.fromarray((a[:, :, 0] + 208).clip(0, 255).astype("uint8")).convert("RGB").save(
    "plaster.jpg", quality=89
)
for c in [
    "efc6ae",
    "ebca96",
    "c9b999",
    "bdbab0",
    "968774",
    "877965",
    "655d52",
    "c0ac91",
]:
    Image.fromarray(
        ((a + 235) * np.array(list(bytes.fromhex(c))) / 255)
        .clip(0, 255)
        .astype("uint8")
    ).resize((768, 768)).save("/tmp/" + c + ".jpg", quality=91)
