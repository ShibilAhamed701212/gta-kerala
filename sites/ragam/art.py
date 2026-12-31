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
    "d0c5ae",
    [
        ("circle", 129, 146, 124, 208, "30313a"),
        ("RAGAM", 291, 116, 609, 164, "32272a"),
        ("JEWELLERS", 396, 298, 388, 91, "32272a"),
        ("M.G. ROAD KASARAGOD", 442, 423, 263, 24, "32272a"),
    ],
)
board(
    1,
    "2386c4",
    [
        ("NANMA MEDICALS", 52, 56, 897, 116, "f0eef3"),
        ("M.G. ROAD, KASARAGOD", 316, 190, 406, 35, "e8ebef"),
        ("നന്മ മെഡിക്കൽസ്", 52, 266, 902, 103, "f1eff3"),
        ("+", 821, 383, 121, 104, "f0f0eb"),
        ("+", 88, 383, 121, 104, "f2f0ef"),
    ],
)
board(
    2,
    "777355",
    [
        ("circle", 51, 24, 182, 346, "e2dccc"),
        ("circle", 64, -91, 161, 366, "777355"),
        ("DEENAR", 268, 67, 454, 137, "f4efdf"),
        ("DEENAR", 274, 73, 442, 125, "1474b1"),
        ("JEWELLERY", 470, 247, 429, 126, "f8efdc"),
        ("M.G. ROAD, KASARAGOD", 674, 421, 284, 37, "f1ecda"),
    ],
)
board(
    3,
    "eee1a3",
    [
        ("MAT", 391, 56, 225, 152, "be3335"),
        ("CENTER", 319, 227, 374, 135, "b62435"),
        ("M.G. ROAD KASARAGOD", 352, 401, 292, 41, "363129"),
    ]
    + [
        (
            "rect",
            42 + i * 48,
            96 + j * 32,
            44,
            32,
            (
                ["22498b", "94352c", "959894", "2277a2", "184d78"][i]
                if j % 2
                else "8ac6cc"
            ),
        )
        for i in range(5)
        for j in range(10)
    ]
    + [
        (
            "rect",
            735 + 31 * i,
            48,
            29,
            184,
            ["7987ad", "d2b789", "c68d4a", "a6c8d8"][i % 4],
        )
        for i in range(9)
    ]
    + [
        (
            "rect",
            821 - j * 12,
            278 + j * 32,
            139,
            32,
            ["33354b", "324688", "b8645b", "6294aa", "274991"][j],
        )
        for j in range(5)
    ],
)
board(4, "1e3c5a", [("CROWN", 118, 131, 717, 164, "ded4ba")])
board(
    5,
    "efdfa2",
    [
        ("MANGALORE", 209, 78, 696, 135, "c58b64"),
        ("Fruit Stall", 326, 243, 456, 103, "695744"),
        ("WHOLESALE & RETAIL", 406, 383, 311, 52, "664936"),
        ("circle", 21, 229, 164, 191, "e0ad48"),
        ("circle", 115, 264, 166, 187, "efd281"),
        ("circle", 821, 303, 136, 164, "5e824d"),
        ("circle", 922, 311, 92, 132, "de9c35"),
        ("circle", 768, 392, 97, 111, "85962a"),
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
