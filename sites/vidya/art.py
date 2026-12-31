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
    "232429",
    [
        ("ജോക്കി", 21, 44, 124, 102, "eeeeea"),
        ("JOCKEY", 475, 97, 423, 183, "f1efea"),
        ("woman", 654, 307, 234, 114, "cb5271"),
        ("circle", 347, 61, 101, 246, "fafbf6"),
        ("circle", 358, 90, 81, 182, "242529"),
    ],
)
board(
    1,
    "222527",
    [
        ("JOCKEY", 332, 129, 402, 216, "f5f7f5"),
        ("EXCLUSIVE STORE", 787, 411, 211, 58, "ecedf0"),
        ("circle", 182, 101, 106, 244, "e5e8e4"),
        ("circle", 197, 122, 76, 187, "20252a"),
    ],
)
board(
    2,
    "0d806e",
    [
        ("രാംരാജ്", 52, 36, 917, 258, "f1bb27"),
        ("കോട്ടൺ - ലിനൻ", 66, 334, 852, 129, "9c4645"),
    ],
)
board(
    3,
    "087868",
    [
        ("RAMRAJ", 50, 49, 910, 252, "f7bd24"),
        ("COTTON - LINEN", 156, 336, 692, 116, "902e31"),
    ],
)
board(4, "729695", [("VIDYA BOOK HOUSE", 11, 79, 961, 359, "536665")])
board(5, "738d91", [("VIDYA ARCADE", 37, 97, 948, 317, "d6e0db")])
board(
    6,
    "a4c2c8",
    [
        ("MOVE", 27, 17, 277, 44, "374244"),
        ("rect", 228, 114, 131, 156, "489687"),
        ("rect", 592, 143, 177, 145, "a65f66"),
        ("NOT JUST FOR", 421, 388, 562, 58, "25394c"),
    ],
)
board(
    7,
    "0f8074",
    [
        ("RAMRAJ", 55, 31, 883, 220, "ebbf49"),
        ("COTTON - LINEN", 91, 306, 813, 127, "942d36"),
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
        ((a + 208) * np.array(list(bytes.fromhex(c))) / 255)
        .clip(0, 255)
        .astype("uint8")
    ).resize((768, 768)).save("/tmp/" + c + ".jpg", quality=91)
