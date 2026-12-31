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
    "e33531",
    [
        ("BASIL MOBILE", 26, 198, 221, 81, "fff1da"),
        ("SALES & SERVICE", 58, 319, 148, 43, "fafae8"),
        ("circle", 382, 77, 84, 205, "fff3da"),
        ("circle", 378, 152, 61, 176, "e33531"),
        ("airtel", 472, 36, 274, 302, "fff7ea"),
        ("THE SMARTPHONE NETWORK", 390, 386, 363, 55, "fbecd4"),
    ],
)
board(
    1,
    "211a16",
    [
        ("SHAHALA", 202, 167, 591, 134, "e56328"),
        ("B A G S", 381, 315, 292, 67, "db6425"),
        ("rect", 255, 329, 123, 5, "c57135"),
        ("rect", 702, 329, 119, 5, "c57135"),
        ("Near Old Bus Stand, Kasaragod", 131, 418, 786, 26, "ddd6bd"),
    ],
)
board(
    2,
    "e8b071",
    [
        ("Basil Mobile", 457, 53, 535, 99, "d33e36"),
        ("rect", 444, 173, 570, 85, "151c36"),
        ("SALES & SERVICE", 472, 188, 502, 51, "fffdef"),
        ("rect", 35, 52, 385, 441, "191c2a"),
        ("rect", 60, 95, 107, 336, "77bcc4"),
        ("Watches", 187, 111, 213, 44, "e3c359"),
        ("Mobiles", 181, 194, 214, 44, "edd584"),
    ],
)
board(
    3,
    "f6df7a",
    [
        ("BASIL", 149, 53, 713, 41, "3f322e"),
        ("MOBILE", 151, 127, 706, 59, "412a1d"),
        ("rect", 133, 236, 749, 19, "595047"),
        ("rect", 143, 318, 724, 11, "634a39"),
        ("rect", 143, 361, 724, 11, "634a39"),
        ("rect", 143, 409, 724, 11, "634a39"),
    ],
)
board(
    4,
    "b4382a",
    [("rect", 25, 99, 951, 217, "e89523"), ("airtel", 247, 143, 655, 131, "faf2e1")],
)
board(5, "29201c", [("Sales & Service", 96, 94, 827, 319, "f7d679")])
board(
    6,
    "384871",
    [
        ("rect", 32, 85, 954, 61, "bb3e27"),
        ("rect", 31, 178, 955, 181, "ede1cc"),
        ("BASIL", 179, 218, 662, 79, "274368"),
        ("rect", 31, 389, 953, 60, "c34c3e"),
    ],
)
from math import cos, sin, pi

a = Image.new("RGB", (1024, 512))
d = ImageDraw.Draw(a)
for x in range(1024):
    for y in range(0, 512, 3):
        d.rectangle(
            (x, y, x, y + 2),
            tuple(
                np.interp(x + y * 0.26, [0, 259, 584, 841, 1100], c).astype(int)
                for c in [
                    [32, 170, 233, 244, 185],
                    [90, 174, 200, 199, 77],
                    [132, 121, 95, 138, 49],
                ]
            ),
        )
for x, angle in [(655, 4), (775, -13)]:
    q = Image.new("RGBA", (132, 325), "#372e24")
    g = ImageDraw.Draw(q)
    g.rectangle((7, 32, 123, 204), "#d5cdb0")
    for j in range(3):
        for i in range(3):
            g.rectangle(
                (12 + 38 * i, 57 + 42 * j, 42 + 38 * i, 86 + 42 * j),
                ["#cd7553", "#7c9393", "#e6c779"][i],
            )
    for j in range(4):
        for i in range(3):
            g.rectangle(
                (12 + 38 * i, 232 + 21 * j, 42 + 38 * i, 247 + 21 * j), "#b7b297"
            )
    q = q.rotate(angle, expand=True)
    a.paste(q, (x, 88), q)
for r, c in [(164, "#766957"), (154, "#aaa68a"), (141, "#ece2c3")]:
    d.ellipse((871 - r, 456 - r * 0.79, 871 + r, 456 + r * 0.79), c)
for i in range(12):
    t = i * pi / 6
    d.line(
        (871 + 123 * sin(t), 456 - 98 * cos(t), 871 + 106 * sin(t), 456 - 85 * cos(t)),
        fill="#665645",
        width=6,
    )
d.line((815, 425, 871, 456, 909, 360), fill="#463d34", width=8)
im.paste(a, (1024, 1536))


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.9 + noise(80, 70) * 0.019 + noise(2048, 2048) * 0.032))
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
        ((a + 208) * np.array(list(bytes.fromhex(c))) / 255)
        .clip(0, 255)
        .astype("uint8")
    ).resize((768, 768)).save("/tmp/" + c + ".jpg", quality=91)
