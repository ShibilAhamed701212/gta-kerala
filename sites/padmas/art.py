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


w = "f3f1de"
board(
    0,
    "f2d423",
    [
        ("INTERNET, LAMINATION", 309, 48, 696, 168, "242127"),
        ("BINDING, JUMBO PRINT (A0,A1,A2,A3,A4)", 135, 237, 870, 159, "332528"),
    ],
)
board(
    1,
    "222751",
    [
        ("THE KASARAGOD PUBLIC SERVANTS CO-OPERATIVE SOCIETY LTD", 371, 30, 600, 68, w),
        ("NEETHI MEDICAL STORE", 17, 159, 339, 151, w),
        ("നീതി മെഡിക്കൽ സ്റ്റോർ", 423, 140, 578, 190, w),
        ("rect", 3, 398, 1014, 96, "654566"),
        ("KASARAGOD", 594, 417, 224, 51, w),
        ("circle", 352, 187, 65, 119, w),
        ("rect", 378, 197, 14, 99, "187b57"),
        ("rect", 356, 232, 56, 26, "187b57"),
    ],
)
for i in (2, 3):
    board(
        i,
        "126882" if i == 2 else "067c99",
        [
            ("rect", 217, 339, 510, 108, "26485b"),
            ("PADMAS", 153, 67, 599, 249, w),
            (
                "DIGITAL STUDIO" if i == 2 else "DIGITAL STUDIO & VIDEO",
                244,
                361,
                456,
                65,
                w,
            ),
            ("rect", 805, 148, 176, 188, "214350"),
            ("circle", 838, 128, 109, 207, "758887"),
            ("circle", 853, 159, 78, 147, "2b4a56"),
        ],
    )
board(
    4,
    "e9eee1",
    [
        ("AVT", 357, 121, 255, 158, "00644f"),
        ("rect", 356, 295, 260, 81, "9a3540"),
        ("P R E M I U M", 368, 302, 234, 65, w),
        ("CTC DUST TEA", 403, 410, 164, 30, "292423"),
        ("rect", 672, 0, 352, 512, "ad3542"),
        ("ഏറ്റവും കടുപ്പമുള്ള", 725, 51, 191, 71, w),
        ("GURUDEV TRADERS", 703, 193, 299, 81, w),
        ("PRO: K.T. RAO & SONS", 736, 304, 242, 47, w),
        ("M.G. ROAD KASARAGOD", 721, 430, 199, 26, w),
    ],
)
board(
    5,
    "146178",
    [
        ("GURUDEV TRADERS", 108, 62, 765, 204, w),
        ("ഗുരുദേവ് ട്രേഡേഴ്സ്", 139, 342, 264, 97, w),
        ("M.G. Road, Kasaragod", 424, 354, 282, 81, w),
    ],
)
board(
    6,
    "eceae1",
    [
        ("rect", 26, 28, 174, 303, "5d7072"),
        ("rect", 32, 344, 955, 93, "066582"),
        ("GOLD", 43, 361, 148, 49, w),
    ],
)
board(7, "167699", [("Platinum", 25, 143, 478, 199, w)])


def noise(h, w):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w)).astype("f")).resize((2048, 2048))
    )[:, :, None]


Image.fromarray(
    (np.array(im) * (0.96 + noise(200, 200) * 0.017 + noise(2048, 2048) * 0.032))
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
