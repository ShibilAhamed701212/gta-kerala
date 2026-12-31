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
    "e2decc",
    [
        ("rect", 303, 400, 404, 66, "fbf5e5"),
        ("BOOTS 'n' BAGS", 318, 409, 380, 48, "2b2423"),
    ],
)
board(
    1,
    "161e24",
    [
        ("MD", 72, 209, 84, 48, "efd399"),
        ("Desserts Food Stuff", 245, 304, 260, 59, "ede7d9"),
        ("Dry Fruits & Spices", 644, 305, 265, 58, "ede7d9"),
        ("M G ROAD KASARAGOD", 711, 444, 224, 28, "ede6da"),
    ],
)
board(
    2,
    "e3bd80",
    [
        ("rect", 0, 431, 1024, 80, "ede0c7"),
        ("SABASH BOOTS  N  BAGS", 279, 451, 476, 35, "c89663"),
        ("Walkaroo", 638, 284, 338, 106, "fff2d4"),
    ]
    + [
        item
        for i in range(4)
        for item in [
            ("circle", 51 + i * 163, 87, 143, 244, "e0e2d6"),
            ("rect", 92 + i * 163, 166, 54, 84, "59808a"),
            ("circle", 80 + i * 163, 215, 108, 44, "406579"),
        ]
    ],
)
board(
    3,
    "dbe5dc",
    [
        ("rect", 0, 238, 1024, 12, "9fb0ac"),
        ("The Cake Maker's Shop", 126, 354, 841, 111, "383636"),
    ]
    + [
        item
        for i in range(8)
        for item in [
            ("circle", 39 + i * 125, 136, 86, 56, "74969d"),
            ("rect", 46 + i * 125, 71, 72, 93, "a5babe"),
            ("circle", 46 + i * 125, 49, 72, 52, "eef0d7"),
        ]
    ],
)


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(190, 190) * 0.015 + noise(2048, 2048) * 0.032))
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
