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
    "bf4130",
    [
        ("rect", 0, 351, 1023, 164, "f4eee3"),
        ("WINNERS", 274, 389, 373, 77, "27242b"),
        ("rect", 772, 73, 239, 225, "fff9e8"),
        ("VKC PRIDE", 792, 119, 191, 63, "7d4544"),
        ("CELEBRATE HARD WORK", 793, 209, 194, 26, "3c4141"),
        ("circle", 544, 52, 97, 257, "242d3b"),
        ("rect", 531, 97, 119, 51, "dec7b3"),
        ("rect", 531, 209, 119, 32, "dec7b3"),
    ],
)
board(
    1,
    "328dc2",
    [
        ("rect", 141, 0, 757, 512, "f6ebd5"),
        ("rect", 165, 12, 709, 489, "333639"),
        ("rect", 318, 23, 219, 477, "faf6ea"),
        ("circle", 356, 65, 138, 213, "cbab72"),
        ("circle", 368, 82, 114, 172, "f4f2da"),
        ("GOLD", 363, 349, 106, 56, "504136"),
        ("PNM", 618, 102, 198, 171, "f6eddc"),
        ("GOLD & SILVER", 602, 313, 237, 66, "fff1e2"),
    ],
)
board(2, "fff7e4", [("K.T. KUNHIKANNAN VAIDYAR'S", 17, 103, 977, 276, "7b302b")])
board(3, "f4dcc0", [("PHARMACY", 265, 112, 681, 291, "733b30")])
board(4, "434249", [("GOLD & SILVER", 378, 401, 537, 63, "fffaee")])
board(
    5,
    "a6443a",
    [
        ("XL MOBILE", 99, 64, 807, 148, "cec45d"),
        ("SALES AND SERVICE", 62, 248, 876, 58, "f7d6aa"),
        ("rect", 61, 343, 927, 422, "ede0c5"),
        ("MONEY TRANSFER", 92, 367, 784, 28, "284169"),
    ],
)
board(
    6,
    "dabf58",
    [
        ("ALL INDIA MONEY TRANSFER", 23, 83, 541, 61, "25406a"),
        ("ANY BANK, ANY TIME", 43, 211, 457, 63, "2e4664"),
        ("ONLY 5 MINUTES", 76, 366, 388, 58, "284371"),
        ("rect", 590, 0, 1024, 511, "306397"),
        ("MONEY TRANSFER", 605, 176, 391, 84, "e9c75f"),
    ],
)
board(7, "191925", [("GOLD & SILVER", 41, 152, 953, 222, "ffc03b")])


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(80, 70) * 0.035 + noise(2048, 2048) * 0.032))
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
