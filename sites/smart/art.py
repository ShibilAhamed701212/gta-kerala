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
    "e5e6e1",
    [
        ("S-", 356, 131, 141, 171, "247ea9"),
        ("Mart", 496, 134, 289, 151, "ac3b36"),
        ("Ring tone", 541, 321, 232, 55, "2b384b"),
        ("MG Road Kasaragod", 411, 417, 311, 23, "333743"),
        ("rect", 855, 138, 92, 295, "2d3642"),
        ("rect", 864, 166, 74, 238, "78cbe8"),
    ]
    + [
        (t, x, y, r, r * 2, c)
        for x, y, r, c in [
            (91, 72, 166, "142739"),
            (102, 94, 144, "c6bea3"),
            (113, 116, 122, "233443"),
            (187, 223, 106, "29445a"),
            (197, 243, 86, "968472"),
        ]
        for t in ["circle"]
    ],
)
board(
    1,
    "ededeb",
    [
        ("FATHIMA", 91, 78, 788, 102, "9e3934"),
        ("ONLINE SERVICE", 42, 193, 936, 85, "bc3e39"),
        ("rect", 25, 361, 967, 97, "283152"),
        ("FLIGHT TICKET   RAILWAY", 52, 379, 907, 51, "eeeae4"),
    ],
)
board(
    2,
    "ece5d4",
    [
        ("rect", 177, 62, 658, 202, "c45140"),
        ("HKM", 222, 78, 559, 157, "fcf4dc"),
        ("LADIES & KIDS", 131, 306, 764, 107, "393139"),
    ],
)
board(
    3,
    "17305a",
    [("circle", x, 108, 207, 297, "477999") for x in [44, 401, 752]]
    + [("circle", x, 131, 174, 247, "202f46") for x in [62, 415, 768]],
)
board(
    4,
    "dfe9ef",
    [
        ("RINGTONE", 158, 38, 701, 78, "ba275f"),
        ("ELECTRONICS", 193, 129, 636, 54, "b22756"),
    ]
    + [
        ("rect", 36 + i * 194, 213, 159, 268, c)
        for i, c in enumerate(["3b9edb", "eee14d", "386599", "5379a6", "c66039"])
    ],
)
board(5, "314848", [("DUBAI MOBILE", 44, 101, 909, 287, "c8dcd6")])
board(6, "185376", [("VIP", 312, 172, 402, 141, "d8d1cb")])
board(7, "fff23e", [("Rs. 30", 111, 122, 770, 256, "252129")])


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
