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
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 108
        )
        mask = Image.new("L", (3200, 170))
        ImageDraw.Draw(mask).text((0, 0), t, font=font, fill=255)
        a.paste("#" + c, (x, y, x + w, y + h), mask.crop(mask.getbbox()).resize((w, h)))
    im.paste(a, (1024 * (n % 2), 512 * (n // 2)))


board(
    0,
    "e0d3b9",
    [
        ("rect", 0, 0, 1024, 190, "d79e67"),
        ("circle", 50, 27, 90, 159, "887d64"),
        ("KOMAL’S", 181, 37, 622, 134, "ad4333"),
        ("GIFT CENTER", 181, 230, 615, 56, "b2504c"),
        ("HOUSE OF HOME NEEDS AND GIFT ARTICLES", 209, 321, 551, 33, "4e3328"),
    ]
    + [
        (
            "circle",
            x + j * 9,
            410 - j * 61,
            61,
            53,
            ["85857a", "608381", "534e47", "505557"][j],
        )
        for x in [9, 84, 810, 887]
        for j in range(4)
    ],
)
board(
    1,
    "116cb4",
    [
        ("rect", 0, 420, 1024, 92, "143453"),
        ("circle", 176, 38, 308, 343, "26374c"),
        ("Jio", 208, 140, 240, 135, "fffefa"),
        ("DIGITAL", 520, 137, 249, 61, "ffeeee"),
        ("LIFE", 520, 213, 125, 60, "ffeeee"),
        ("GLOBAL MOBILE", 28, 445, 240, 34, "ebeeee"),
    ],
)
board(
    2,
    "292627",
    [
        ("circle", 169, 68, 94, 238, "b9a57c"),
        ("KL14", 273, 75, 319, 219, "dfb460"),
        ("BEAUTY", 621, 79, 216, 87, "ece3cb"),
        ("CARE", 621, 188, 153, 94, "ece3cb"),
        ("AC", 793, 203, 53, 69, "c34637"),
        ("All types of Gents Beauty Care Services", 186, 362, 662, 40, "b4ad9f"),
    ],
)
board(
    3,
    "db8261",
    [
        ("airtel", 177, 67, 635, 190, "f7d5c1"),
        ("Payments Bank", 240, 306, 550, 72, "edcfc0"),
    ],
)
board(
    4,
    "d7d6c7",
    [
        ("rect", 0, 302, 1024, 220, "323832"),
        ("White City", 322, 99, 419, 146, "847b6b"),
        ("GOLD & SILVER", 331, 376, 393, 57, "dbdcca"),
        ("circle", 32, 55, 295, 387, "8b9287"),
        ("circle", 71, 106, 212, 280, "dedbc9"),
    ],
)
board(5, "c2bba4", [("GOLD COVERING", 42, 124, 955, 86, "314953")])
board(
    6,
    "b6c5c4",
    [
        ("circle", 165, 33, 689, 390, "364040"),
        ("circle", 235, 108, 557, 335, "a9b2b0"),
        ("rect", 100, 413, 810, 99, "405053"),
    ],
)
board(
    7,
    "1f3550",
    [
        ("GLOBAL", 40, 24, 925, 64, "c64a40"),
        ("MOBILE", 40, 110, 925, 55, "e1e5db"),
        ("rect", 201, 220, 563, 243, "7ba5bf"),
    ],
)


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.9 + noise(80, 70) * 0.035 + noise(2048, 2048) * 0.032))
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
for c in ["ebca96", "c9b999", "bdbab0", "968774", "877965", "655d52", "c0ac91"]:
    Image.fromarray(
        ((a + 235) * np.array(list(bytes.fromhex(c))) / 255)
        .clip(0, 255)
        .astype("uint8")
    ).resize((768, 768)).save("/tmp/" + c + ".jpg", quality=91)
