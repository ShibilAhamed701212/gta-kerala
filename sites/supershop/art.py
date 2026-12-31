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


w = "f1eee1"
board(
    0,
    "e6e6e0",
    [
        ("rect", 0, 0, 1024, 24, "008886"),
        ("ആശ്വാസ്", 143, 109, 399, 158, "228878"),
        ("കമ്മ്യൂണിറ്റി ഫാർമസി", 432, 266, 417, 71, "b4423d"),
        ("circle", 893, 149, 84, 133, "118d88"),
        ("rect", 911, 192, 51, 29, w),
        ("rect", 929, 172, 16, 73, w),
        ("rect", 0, 389, 1024, 123, "c44b45"),
        ("മരുന്നുകൾക്ക് 13% മുതൽ 65% വരെ വിലക്കുറവ്", 34, 419, 956, 62, w),
    ],
)
board(
    1,
    "e2ddcc",
    [
        ("rect", 0, 0, 354, 512, "e9b635"),
        ("Eastern", 82, 152, 244, 142, w),
        ("T.H", 449, 66, 63, 67, "323338"),
        ("ENTERPRISES", 364, 204, 217, 71, "2a2c2c"),
        ("rect", 607, 0, 417, 512, "18b8a3"),
        ("Eastea", 634, 142, 213, 128, w),
        ("circle", 889, 116, 88, 267, "117754"),
    ],
)


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(80, 70) * 0.011 + noise(2048, 2048) * 0.032))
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
