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
    "e7dc89",
    [
        ("G-TEC EDUCATION", 410, 22, 540, 77, "464739"),
        ("Corp. Office: PEACE CENTRE, SINGAPORE", 91, 113, 529, 32, "353a37"),
        ("rect", 49, 177, 826, 282, "fffceb"),
        ("SAP", 88, 206, 96, 89, "438e9c"),
        ("ACCA", 218, 218, 113, 74, "c7484d"),
        ("Tally", 361, 208, 112, 88, "413936"),
        ("QuickBooks", 623, 211, 201, 66, "458673"),
        ("Adobe", 109, 357, 137, 51, "9c4650"),
        ("Microsoft", 448, 354, 187, 64, "35373c"),
        ("Microsoft", 645, 354, 184, 64, "3f504b"),
    ],
)
board(
    1,
    "176693",
    [("circle", 47, 109, 317, 295, "ffffff"), ("pepsi", 386, 171, 551, 167, "fafdf9")],
)
board(
    2,
    "202539",
    [
        ("Amul", 90, 26, 433, 138, "eeeee4"),
        ("circle", 299, 281, 279, 259, "d3a6a5"),
        ("circle", 606, 246, 333, 357, "ecd5b1"),
    ],
)
board(
    3,
    "cee3da",
    [
        ("circle", 133, 263, 283, 163, "464f52"),
        ("circle", 174, 283, 199, 124, "c9dad0"),
        ("rect", 291, 307, 483, 29, "5e6c70"),
        ("rect", 690, 188, 78, 166, "465053"),
        ("rect", 630, 178, 250, 25, "3e3d3d"),
        ("rect", 221, 124, 57, 191, "576059"),
        ("rect", 125, 100, 287, 31, "484c4f"),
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
