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


w = "f2dfd4"
board(0, "ba5668", [("India Post", 372, 388, 539, 47, w)])
board(1, "a52043", [("India Post", 492, 368, 249, 66, w)])
for i in range(2):
    d = ImageDraw.Draw(im)
    for k in range(3):
        p = []
        for j in range(101):
            u = j / 100
            p.append(
                (
                    1024 * i + 69 + u * 848 * (0.53 if i else 1),
                    232
                    - 51 * u
                    + 90 * np.exp(-(((u - 0.392) / 0.194) ** 2))
                    - u**3 * 59
                    + k * 16,
                )
            )
        d.line(p, "#482020" if not i else "#f1c579", width=10)
board(
    2,
    "bf892e",
    [
        item
        for j, t in enumerate(
            [
                "Post Office Savings Bank",
                "Postal Life Insurance",
                "Speed Post",
                "Registered Post",
                "International Money Transfer",
            ]
        )
        for item in [
            ("rect", 0, 43 + 94 * j, 1024, 48, "e9d0ca"),
            (t, 70, 57 + 94 * j, len(t) * 29, 16, "654431"),
        ]
    ],
)
board(
    3,
    "397575",
    [
        ("circle", 86, 137, 134, 167, "b5dbce"),
        ("ഇന്ത്യ പോസ്റ്റ്", 238, 152, 283, 72, "c3ded6"),
        ("പേയ്മെന്റ്സ് ബാങ്ക്", 239, 242, 284, 59, "c3ded6"),
        ("India Post", 699, 146, 194, 52, "c3ded6"),
        ("Payments Bank", 659, 231, 277, 48, "c3ded6"),
    ],
)
board(
    4,
    "ebc93e",
    [("rect", 121, 59, 766, 99, "60431e"), ("rect", 207, 273, 416, 171, "c74725")],
)


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(184, 163) * 0.014 + noise(2048, 2048) * 0.032))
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
    "ede9d9",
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
