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
    "e7e6dc",
    [("Electronics & Mobiles", 220, 365, 602, 72, "34608a")]
    + [("rect", x, 54, 49, 156, "639db9") for x in [26, 92, 876, 938]]
    + [("circle", x, 250, 72, 88, "81b0c9") for x in [92, 929]],
)
board(
    1,
    "ebe8d5",
    [
        ("T.P. COIR CENTRE", 44, 39, 919, 132, "b8826c"),
        ("rect", 0, 228, 1024, 7, "737366"),
        ("M.A. Bazar, M.G. Road, Kasaragod", 88, 306, 842, 56, "473e36"),
    ],
)
board(
    2,
    "e1dcc2",
    [
        ("SAMSUNG", 203, 92, 615, 176, "263e63"),
        ("rect", 0, 314, 1024, 198, "5577a3"),
        ("The Phone Shop", 163, 349, 700, 113, "e4ded4"),
    ],
)
board(
    3,
    "b5bfcb",
    [
        ("rect", 0, 412, 1024, 100, "9d3b36"),
        ("WATCH SALES & SERVICES", 27, 442, 965, 45, "eee6ce"),
    ]
    + [
        ("circle", x + dx, 42 + dy, w, h, c)
        for x in [80, 560]
        for dx, dy, w, h, c in [
            (0, 0, 351, 162, "191d23"),
            (31, 19, 289, 125, "545963"),
            (72, 37, 204, 91, "272e3a"),
            (169, 43, 15, 42, "fffef0"),
            (172, 81, 83, 6, "fffef0"),
        ]
    ]
    + [("rect", x, 237, 82, 132, "303440") for x in range(79, 998, 190)],
)
board(
    4,
    "d5cdac",
    [
        ("circle", 110, 51, 757, 170, "172937"),
        ("circle", 150, 284, 723, 168, "344353"),
        ("rect", 229, 90, 496, 75, "778991"),
    ],
)
board(
    5,
    "ced7d4",
    [
        ("rect", 24, 62, 369, 416, "8194a1"),
        ("circle", 35, 168, 335, 215, "e2e5da"),
        ("rect", 631, 190, 95, 266, "2f3841"),
        ("circle", 547, 81, 258, 142, "4e555b"),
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
