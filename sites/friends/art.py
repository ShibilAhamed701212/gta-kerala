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
    "cdab71",
    [
        ("rect", 0, 0, 88, 512, "b45345"),
        ("rect", 900, 0, 124, 512, "b45345"),
        ("SHINE", 183, 109, 616, 231, "235079"),
        ("JEWELLERY", 294, 359, 388, 69, "805032"),
    ],
)
board(
    1,
    "202734",
    [
        ("rect", 0, 0, 287, 512, "4c88ad"),
        ("circle", 79, 229, 111, 203, "ce9b4d"),
        ("circle", 103, 265, 63, 132, "684027"),
        ("FRIENDS", 352, 64, 456, 143, "e3ce7a"),
        ("rect", 310, 253, 574, 107, "b13f33"),
        ("GOLD & SILVER", 357, 269, 493, 66, "e7c290"),
        ("M.G. ROAD, KASARAGOD", 391, 393, 398, 44, "cac8ba"),
    ],
)
board(
    2,
    "dc8297",
    [
        ("circle", 48, 90, 191, 315, "6c444c"),
        ("C", 95, 133, 103, 197, "efc2ae"),
        ("Central", 257, 179, 352, 190, "693d44"),
        ("Central", 246, 162, 352, 190, "fce0db"),
        ("SALOON", 625, 223, 354, 128, "fff4dc"),
    ],
)
board(
    3,
    "e1e6d8",
    [
        ("Online Service Centre", 105, 113, 705, 112, "174884"),
        ("Travel & Tourist", 344, 243, 283, 46, "21233e"),
        ("ALL INDIA MONEY TRANSFER ANY BANK", 87, 326, 715, 37, "243039"),
        ("rect", 868, 0, 156, 512, "1f74a2"),
    ]
    + [("rect", 889, 62 + i * 62, 90 - i % 3 * 14, 12, "c3d9ed") for i in range(7)],
)
board(4, "e6b249", [("CENTRAL   SALOON", 17, 122, 982, 260, "a22d25")])
board(
    5,
    "dcddd8",
    [
        ("TRAIN", 49, 39, 464, 35, "1a2936"),
        ("RESERVATION", 49, 90, 858, 34, "1a2936"),
        ("TICKET", 49, 136, 519, 36, "1a2936"),
        ("rect", 0, 214, 1024, 298, "223546"),
        ("MONEY", 449, 259, 505, 46, "e0dec4"),
        ("TRANSFER", 346, 332, 613, 44, "d6b96f"),
    ],
)
board(
    6,
    "8b3634",
    [
        ("circle", 103, 61, 804, 394, "bd8843"),
        ("circle", 137, 73, 732, 345, "412923"),
        ("circle", 382, 310, 257, 115, "e7c07a"),
    ],
)
board(
    7,
    "c3d4d3",
    [
        ("circle", 116, 21, 803, 257, "7a7774"),
        ("circle", 156, 32, 723, 210, "dbcbc8"),
        ("rect", 0, 314, 1024, 198, "2a3034"),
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
