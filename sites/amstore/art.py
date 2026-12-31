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


w = "e6dfcb"
board(
    0,
    "282c43",
    [
        ("MEGHA TOOLS", 208, 136, 604, 97, w),
        ("rect", 278, 259, 410, 87, "a82d2c"),
        ("SALES & SERVICE", 291, 273, 382, 52, "e5b852"),
        ("NEAR CITY TOWER, KASARAGOD", 222, 356, 519, 25, w),
    ]
    + [("circle", 36 + i % 2 * 58, 35 + i * 87, 78, 77, "365085") for i in range(5)]
    + [
        ("rect", 177 + i * 113, 412, 103, 44, c)
        for i, c in enumerate(["81302c", "dfab39", "39745a", "a6332b", "ebcb48"])
    ],
)
board(
    1,
    "cfcfd0",
    [
        ("rect", 261, 7, 467, 501, "7c253a"),
        ("A.M STORE", 286, 78, 417, 261, "d5b044"),
        ("KASARAGOD", 431, 416, 124, 41, w),
        ("കർഷകശ്രീ", 56, 97, 181, 144, "363646"),
        ("മിൽക്ക്", 122, 251, 124, 112, "363646"),
        ("കർഷകശ്രീ", 743, 93, 153, 135, "363646"),
    ],
)
board(
    2,
    "dac578",
    [("Idea", 245, 89, 364, 338, "332d25"), ("4G", 682, 191, 129, 199, "332d25")],
)
board(3, "b5c1c8", [("ELECTRICAL", 241, 113, 629, 166, "1d4564")])
board(4, "255084", [("C.R.I.", 198, 96, 355, 171, w), ("PUMPS", 343, 292, 189, 61, w)])


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(80, 70) * 0.014 + noise(2048, 2048) * 0.032))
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
