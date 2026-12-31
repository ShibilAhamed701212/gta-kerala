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
    "272931",
    [
        ("Mangala", 57, 98, 886, 233, "e5e1d4"),
        ("Jewellery", 372, 340, 526, 131, "ecbc78"),
    ],
)
board(
    1,
    "d82a34",
    [
        ("KADAVATH", 58, 75, 917, 257, "e7d76f"),
        ("TEXTILES", 342, 367, 393, 75, "efe9de"),
        ("M.G. ROAD, KASARAGOD", 26, 442, 261, 35, "f4ede2"),
    ],
)
board(
    2,
    "dedfd0",
    [
        ("rect", 0, 0, 511, 421, "1b774c"),
        ("rect", 510, 0, 514, 421, "d4c938"),
        ("MEDIMIX", 614, 193, 362, 86, "47541c"),
        ("RAHMAN STORE", 34, 446, 508, 61, "26291d"),
    ]
    + [("rect", 407 + j * 99, 122, 71, 178, "6e9b71") for j in range(2)]
    + [("rect", 408 + j * 99, 216, 71, 61, "dbc86b") for j in range(2)],
)
board(
    3,
    "c72144",
    [
        ("Best Bakery", 178, 76, 639, 263, "ffefcf"),
        ("BAKERY & FRUITS", 375, 371, 306, 49, "fff1d6"),
    ]
    + [
        (
            "circle",
            x + j % 3 * 46,
            407 - j * 39,
            65,
            81,
            ["7aa336", "eba931", "cf4631"][j % 3],
        )
        for x in (0, 850)
        for j in range(8)
    ],
)
board(
    4,
    "a77153",
    [
        ("Brothers", 344, 89, 581, 169, "ffeed2"),
        ("FOOTWEAR", 433, 284, 411, 79, "fffde7"),
    ]
    + [("circle", 39 + j * 58, 241 - j * 95, 233, 110, "9ab4bc") for j in range(2)],
)
board(
    5,
    "e3ebdf",
    [
        ("rect", 0, 0, 315, 443, "1c419b"),
        ("circle", 83, 59, 146, 162, "e1eddb"),
        ("Y", 132, 103, 49, 76, "20509d"),
        ("milma", 47, 267, 231, 76, "e8eee4"),
        ("P.K. VEGETABLES & BANANA", 193, 459, 646, 41, "254782"),
    ]
    + [
        (
            "rect",
            376 + i * 136,
            175 - i % 2 * 79,
            107,
            161 + i % 2 * 52,
            ["60b994", "2172ae", "2461a1", "65b5c7"][i],
        )
        for i in range(4)
    ],
)
board(
    6,
    "73716a",
    [
        ("rect", 0, 143, 502, 369, "4486a1"),
        ("RAINCOAT+", 131, 256, 273, 67, "b6b6ad"),
        ("BINGO!", 671, 222, 245, 73, "b39f81"),
    ],
)
board(
    7,
    "c4d1cb",
    [
        ("circle", 50, 34, 210, 384, "c47852"),
        ("rect", 75, 150, 169, 96, "306589"),
        ("rect", 302, 141, 615, 59, "597c98"),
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
