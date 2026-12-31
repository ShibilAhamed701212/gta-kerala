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
    "c96155",
    [
        ("GLASS & PLATE AGENCIES", 53, 134, 895, 196, "e6e6e2"),
        ("WHOLESALE & RETAIL", 387, 359, 243, 51, "f1e3d6"),
        ("RAILWAY STATION ROAD, KASARAGOD", 235, 433, 561, 46, "efdfd1"),
    ],
)
board(
    1,
    "b92531",
    [
        ("MILK MAGIC", 61, 103, 428, 251, "f1e8e3"),
        ("JUICE CENTRE", 156, 399, 184, 52, "eab153"),
        ("rect", 495, 126, 397, 236, "e3d550"),
        ("TASTY AVIL MILK", 518, 162, 361, 138, "2e291e"),
        ("circle", 883, 57, 97, 384, "c1c4c0"),
    ],
)
board(
    2,
    "b0975e",
    [
        ("MILK MAGIC JUICE CENTRE", 94, 48, 816, 64, "f4ebdf"),
        ("ടേസ്റ്റി അവിൽ മിൽക്ക്", 129, 162, 744, 105, "6b2721"),
        ("SODA", 412, 355, 153, 63, "fff9cc"),
    ]
    + [("circle", x, 346, 108, 122, "7c9a4f") for x in [22, 176, 732, 896]],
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
