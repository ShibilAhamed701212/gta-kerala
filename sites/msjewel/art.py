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


board(
    0,
    "fff1a4",
    [
        ("rect", 0, 0, 219, 512, "dbb887"),
        ("SAI LOTTERIES", 271, 104, 701, 177, "d2453e"),
        ("AGENCIES", 388, 313, 381, 73, "4b3535"),
        ("rect", 99, 364, 881, 13, "419263"),
    ],
)
board(
    1,
    "171719",
    [("M S GOLD", 41, 91, 943, 281, "ffdbc1"), ("rect", 30, 426, 942, 31, "fc4717")],
)
board(
    2,
    "242344",
    [("MS Jewellery", 45, 249, 287, 89, "ebe9df")]
    + [("circle", i * 155 + 366, 91, 119, 286, "cdab72") for i in range(4)]
    + [("circle", i * 155 + 381, 61, 89, 253, "232443") for i in range(4)],
)
board(3, "333233", [("MS", 54, 43, 903, 404, "f1bf4a")])
board(
    4,
    "343840",
    [("MS", 61, 44, 741, 198, "ffc657"), ("Jewellery", 66, 274, 889, 167, "ffc657")],
)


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
