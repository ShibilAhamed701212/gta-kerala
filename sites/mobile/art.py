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
    "192328",
    [
        ("BIG SALE", 52, 102, 857, 251, "d2d8d7"),
        ("Great Sale On Big Brands", 475, 396, 454, 41, "d5dddd"),
    ],
)
board(
    1,
    "084b86",
    [
        ("rect", 167, 18, 823, 251, "bfd6dd"),
        ("Clearer Selfie", 197, 121, 319, 34, "323b45"),
        ("V7+", 210, 191, 159, 37, "243040"),
        ("vivo", 181, 287, 631, 169, "ecf3fa"),
        ("MOBILE", 524, 464, 277, 34, "fafaf9"),
    ],
)
board(
    2,
    "f6f7eb",
    [
        ("USED PHONE", 103, 42, 814, 43, "a52c2c"),
        ("BUYING & SELLING", 61, 114, 893, 42, "ab3030"),
        ("rect", 140, 217, 718, 247, "79adc6"),
        ("rect", 250, 239, 230, 184, "135582"),
        ("rect", 459, 277, 230, 157, "3494d2"),
    ],
)
board(
    3,
    "101527",
    [("USED", 84, 137, 528, 236, "efefec"), ("M", 726, 156, 187, 229, "e5554f")],
)
board(
    4,
    "295580",
    [
        ("MOBILE WORLD", 51, 88, 918, 219, "f2f3ea"),
        ("MOBILES", 541, 344, 412, 78, "dde5ed"),
    ],
)
board(
    5,
    "bcc4c2",
    [("MOBILE", 256, 78, 632, 192, "1a4884"), ("WORLD", 263, 304, 613, 158, "1a4884")],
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
        ((a + 208) * np.array(list(bytes.fromhex(c))) / 255)
        .clip(0, 255)
        .astype("uint8")
    ).resize((768, 768)).save("/tmp/" + c + ".jpg", quality=91)
