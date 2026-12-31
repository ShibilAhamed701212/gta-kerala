"""MG Road, Kasaragod. Coordinates in metres, pavement z=G. See site.json and Mapillary credits."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from arch import Building, math, random

name = Path(__file__).parent.name
b = Building(name, "Aramana Jewellers, Akshaya e Centre and Dress Code", name)
box = b.box


def print_board(c, key, x, r, z, t, y):
    b.sign(key, f"sign_{name}_{key}.png")
    box(c, "iron", x, r, y, y + 0.115, z, t, "f")
    b.face(
        c,
        key,
        [(x, y, z), (r, y, z), (r, y, t), (x, y, t)],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )


b.mat("plaster", 0xB1AB9A, scan="cream_weathered", uv=3)
b.mat("paving", 0x93897B, scan="forecourt", uv=2.4)
b.mat("iron", 0x363339, 0.55, 0.3)
b.mat("dark", 0x141319, 0.95)
b.mat("milk", 0xE4E0D8)


def paints(**colours):
    for m, h in colours.items():
        b.mat(m, h)


b.mat("steel", 0xB8B7AB, 0.28, 0.74)
b.mat("glass", 0x344548, 0.14, 0.04, alpha=0.34)
b.mat("lamp", 0xE6F2FF, emit=1.65)


def rect(c, m, x, r, z, t, y):
    b.face(c, m, [(x, y, z), (r, y, z), (r, y, t), (x, y, t)])


def drip(a, d, z, y, count, length):
    for i in range(count):
        x = random.uniform(a, d)
        w = random.uniform(0.004, 0.021)
        b.face(
            "Wear",
            "grime",
            [
                (x, y, z),
                (x + w * 0.34, y, z - random.random() ** 3 * length),
                (x + w, y, z),
            ],
        )


def rail(c, x, y, z, X, Y, Z, n, h=0.99):
    for j in range(n + 1):
        f = j / n
        a = x + (X - x) * f
        d = y + (Y - y) * f
        t = z + (Z - z) * f
        b.tube(c, "steel", [(a, d, t), (a, d, t + h + 0.045)], 0.029, 7)
        b.tube(c, "steel", [(a, d, t), (a, d, t + 0.085)], 0.06, 7)
    for u in (0.33, 0.67, 1):
        b.tube(
            c,
            "steel",
            [(x, y, z + u * h), (X, Y, Z + u * h)],
            0.038 if u == 1 else 0.017,
            8,
        )


import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b)
b.mat("stone", 0xC8AE82, scan="cream_weathered", uv=2.3, tint=0xF7EBD6)
b.mat("lattice", 0xA9A59B);b.mat("sheetred", 0x96604F);b.mat("led", 0xE8402F, emit=1.2);b.mat("sheetgrey", 0x8D9494, 0.5, 0.25)
W = 17.2
G = -5.3
paints(
    grime=0x746E61,
    red=0xAD343A,
    bronze=0x79342E,
    gold=0xD2B97E,
    ivory=0xF6F5ED,
    wood=0xB28361,
    slate=0x48535A,
    oxide=0x74493E,
    blue=0x2884CC,
    coral=0xE76451,
    lime=0xB5CB36,
    aqua=0x4FBFD8,
)
box("Rear", "plaster", -5.09, W, 7.7, 11.3, G, 5.6)
box("Rear", "plaster", 1.15, 12.6, 5.9, 7.8, G, 1.3)
box("Return", "plaster", 11, 16, 11.25, 13, G, 5.4)
# upper rooms: offices with half drawn blinds, partitions and tube lights
box("Upper", "roomwall", -5.09, W, 5.4, 7.75, 1.4, 5.55)
box("Upper", "ceil", -5.09, W, 2.9, 5.5, 5.42, 5.55);box("Upper", "plaster", -5.09, W, 1.2, 7.8, 1.2, 1.42)
for x in (-1.6, 3.3, 7.55, 11.85, 16.0):
    box("Upper", "roomwall", x, x + 0.1, 2.6, 5.45, 1.42, 5.42)
for x in (-0.3, 4.6, 9, 13.2):
    box("Upper", "tube", x, x + 1.2, 3.6, 3.65, 5.28, 5.33)
    box("Upper", "shelf", x + 0.2, x + 1.9, 4.9, 5.35, 1.42, 3.0);fill.goods(b, x + 0.25, x + 1.85, 4.95, 5.3, 3.0, 0.4)
for i, x in enumerate([-1.33, 0.79, 3.0, 5.15, 8.15, 9.3, 12.2, 13.3]):
    h = [1.3, 0.5, 1.0, 1.6, 0.7, 1.2, 0.6, 1.4][i]
    box("Blinds", ["k5", "k9", "ceil"][i % 3], x, x + 1.0, 2.5, 2.53, 3.45 - h * 0.6, 5.3)
    for j in range(int(h * 0.6 / 0.07)):
        box("Wear", "grime", x, x + 1.0, 2.492, 2.5, 3.45 - j * 0.07, 3.458 - j * 0.07)
for x, w, z, k in [(0.2, 0.5, 1.75, "k9"), (1.9, 0.42, 1.9, "k3"), (4.0, 0.6, 1.72, "k2"), (8.6, 0.55, 1.8, "k9"), (10.4, 0.4, 1.95, "k1")]:
    box("Wear", k, x, x + w, 2.31, 2.33, z, z + w * 1.35)
for x in (-5.09, 16.88):
    box("Party", "plaster", x, x + 0.32, 1.2, 7.8, G, 5.4)
box("Fascia", "ivory", 0, 12.5, 0, 4.38, 0, 1.75)
for x in (0.28, 9):
    for z in (0.39, 0.55):
        box("Inlay", "gold", x, x + 3.22, -0.035, 0, z, z + 0.033)


def emblem(c, x, y, z, r):
    for a, w in [(0.57, 0.25), (0.86, 0.12)]:
        b.ring(c, "gold", x, z, a * r, r * w, y - 0.12, y)
    box(c, "gold", x + 0.81 * r, x + 0.98 * r, y - 0.12, y, z - 0.97 * r, z)


def brand(c, d, x, y, z, s, m):
    # Round single-storey a, open shoulder r, double arch m and single n.
    for i, ch in enumerate("aramana"):
        u = x + s * [0, 0.85, 1.28, 2.14, 3.2, 4.04, 4.82][i]

        def stroke(t, h):
            box(c, m, u + t * s, u + (t + 0.136) * s, y - 0.105, y, z, z + h * s)

        if ch == "a":
            b.ring(
                c,
                m,
                u + 0.38 * s,
                z + 0.38 * s,
                0.266 * s,
                0.114 * s,
                y - 0.105,
                y,
                n=24,
            )
            stroke(0.64, 0.76)
        else:
            stroke(0, 0.76)
            w = 0.443 if ch == "m" else 0.558
            for j in range(2 if ch == "m" else 1):
                b.ring(
                    c,
                    m,
                    u + (0.065 + (j + 0.5) * w) * s,
                    z + (0.691 - w / 2) * s,
                    (w / 2 - 0.065) * s,
                    0.13 * s,
                    y - 0.105,
                    y,
                    12,
                    0,
                    math.pi,
                )
                if ch != "r":
                    stroke((j + 1) * w, 0.7 - w / 2)
    b.text(
        d,
        m if d == c else "iron",
        "JEWELLERS",
        x,
        x + 5.6 * s,
        z - 0.78 * s,
        z - 0.24 * s,
        y,
        0.077,
        "Helvetica.ttc",
        spacing=1.56,
    )


emblem("Seal", 4.04, -0.02, 0.89, 0.43)
brand("Script", "Jewellers", 5, -0.02, 0.84, 0.686, "red")
print_board("Date", "date", 10.67, 11.8, 1.186, 1.407, -0.09)


# Two pitched sheet roofs and the short lip above the jewellery sign.
def roof(x, r, y, z, m):
    end = 1.17 if m == "wood" else 3

    def pitch(a, d, t):
        return (a, d, t + (0.51 * (d - y) if m == "wood" else 0))

    box("Sheet", "steel" if m=="steel" else "sheetred" if m=="sheetred" else "sheetgrey", x, r, y, end, z - 0.066, z, M=pitch)
    box("Rim", m, x, r, y - 0.055, y, z - 0.09, z + 0.015)
    for i in range(int((r - x) / 0.176)):
        a = x + i * 0.176
        box("Hardware", "oxide" if m=="sheetred" else "slate", a, a + 0.043, y, end, z - 0.102, z - 0.061, M=pitch)
    for i in range(int((r - x) / 2.1)):
        a = x + 0.25 + i * 2.1
        box(
            "Purlins", "iron", a, a + 0.077, y + 0.18, end, z - 0.18, z - 0.104, M=pitch
        )


roof(-3.42, 19.25, -1.65, 5.93, "sheetred")
roof(-3.5, 18, -2.38, 4.15, "wood")
roof(-0.19, 12.83, -0.4, 1.81, "steel")
for x in (-3, 1.6, 6.6, 11.3, 16):
    box("Frame", "iron", x, x + 0.105, -1.33, -1.2, 4.14, 5.9)
    b.tube("Frame", "iron", [(x, -2.21, 4.17), (x, -1.28, 5.49)], 0.042)
b.glazing("Gallery", "iron", "glass", -1.39, 16, 1.5, 5.36, 2.36, 16, [3.4])
for x in (-0.7, 3.2, 7.15, 7.73, 11.78, 15.94):
    box("Pillars", "wood" if x < 7.7 else "milk", x, x + 0.31, 1.32, 2.95, 1.46, 5.48)
print_board("Services", "services", -1.52, 7.34, 3.51, 5.75, 1.06)
print_board("Tailor", "tailor", 7.72, 15.84, 3.69, 5.22, 1.06)
print_board("Advertisement", "arha", 14.34, 16.09, 1.51, 3.46, 1.5)
box("Sill", "milk", 12.48, W, 1, 4, 1.27, 1.52)
box("Wing", "blue", -5.09, -0.62, -2.4, 2.93, 0, 1.86)
b.text("Mobile", "milk", "vivo", -4.91, -0.81, 0.53, 1.49, -2.41, 0.11, "Helvetica.ttc")
b.text(
    "Mobile", "milk", "MOBILES", -3.1, -1.2, 0.15, 0.39, -2.41, 0.082, "Helvetica.ttc"
)
# Marble surround, patterned narrow reveals, sliding entrance.
for x, X in ((-0.6, 4), (5.57, 12.5)):
    box("Showroom", "stone", x, X, 4.43, 6, -3.56, 0)
box("Showroom", "roomwall", 4, 5.57, 5.95, 6, -3.56, 0);box("Showroom", "tube", 4.2, 5.4, 5.3, 5.34, -0.2, -0.15)
box("Showroom", "shelf", 4.05, 5.5, 5.55, 5.9, -3.56, -2.5);box("Showroom", "roomfloor", 4, 5.57, 4.4, 6, -3.6, -3.55)
for x in (-0.3, 1.26, 2.92, 5.92, 7.17, 10.55, 11.6):
    box("Flutes", "lattice", x, x + 0.62, 4.31, 4.44, -3.25, 0)
    for j in range(13):
        rect("Wear", "grime", x + j * 0.047, x + j * 0.047 + 0.01, -3.24, -0.03, 4.307)
    for j in range(68):
        rect("Wear", "ivory", x + 0.01, x + 0.6, -3.23 + j * 0.047, -3.22 + j * 0.047, 4.306)
for x in (0.36, 2.0, 3.65, 6.62, 7.92, 10.4, 11.27):
    box("Joints", "bronze", x, x + 0.018, 4.415, 4.44, -3.5, 0)
box("Joints", "wood", 3.86, 5.71, 4.33, 4.45, -0.09, 0.0)
for x in (3.86, 5.57):
    box("Joints", "wood", x, x + 0.14, 4.33, 4.45, -3.53, 0)
box("Copy board", "stone", 7.95, 10.42, 4.33, 4.43, -2.75, -0.35)
b.glazing("Entry", "steel", "glass", 4, 5.57, -3.53, -0.09, 4.23, 2, [-0.36])
emblem("Inset", 9.16, 4.3, -1.19, 0.4)
brand("Copy", "Copy", 8.05, 4.3, -2.07, 0.39, "bronze")
for i in range(9):
    z = G + (i + 1) * 0.196
    y = 1.06 + i * 0.34
    box("Stairs", "milk", 1.19, 6.14, y, 4.53, G, z)
    box("Hardware", "steel", 1.19, 6.14, y - 0.012, y + 0.02, z - 0.022, z)
for x in (1.28, 6.05):
    rail("Balustrade", x, 1.1, G + 0.18, x, 3.82, -3.54, 6)
for a, r, t, k in [(-4.75, 1.15, -3, 6), (6.2, 12.5, -3.4, 5), (12.62, W - 0.36, 1.2, 7)]:
    fill.room(b, a, r, 4.9, 7.65, G, t, shelves=k if t > 0 else 4, counter=a < 6 or a > 12, tubes=2)
box("Upper", "plaster", -4.77, 1.2, 4.9, 7.75, -3.05, 0)
b.glazing("Stores", "iron", "glass", 12.62, W - 0.36, G + 2.7, 1.2, 4.95, 5, [-1.0])
# red dot sign of the hotel, hung under the blue wing
box("Dots", "iron", -2.6, -0.72, 2.0, 2.1, -1.35, -0.35)
for li, word in enumerate(["HOTEL"]):
    F5 = dict(H="101101111101101", O="111101101101111", T="111010010010010", E="111100110100111", L="100100100100111")
    for q, ch in enumerate(word):
        for p, on in enumerate(F5[ch]):
            if on == "1":
                x = -2.5 + q * 0.35 + (p % 3) * 0.1;z = -0.5 - (p // 3) * 0.15
                box("Dots", "led", x, x + 0.07, 1.98, 2.0, z - 0.07, z)
print_board("Hotel", "hotel", -3.45, -1.13, -3.95, -3.08, 3.41)
print_board("Manavatty", "left", -1.12, 2.3, -3.96, -3.14, 3.47)
print_board("Plastics", "toys", 6.21, 10.72, -4, -3.32, 3.61)
random.seed(11)
fill.stall(b, 6.3, 12.4, 1.9, 3.6, G, 4);fill.hang(b, 6.4, 12.3, 3.3, -4.05, 17, 0.5)
fill.stall(b, 12.9, 14.6, 3.2, 4.6, G, 3);fill.stall(b, -4.4, -2.2, 3.7, 4.7, G, 2)
drip(0, 12.5, 1.73, -0.005, 160, 0.46)
box("Forecourt", "paving", -6, W, 0, 6, G - 0.14, G)

b.text(
    "Mobile",
    "milk",
    "vivo",
    -2.32,
    -0.1,
    0.56,
    1.51,
    -0.63,
    0.1,
    "Helvetica.ttc",
    M=lambda x, y, z: (-y - 1.24, x, z),
)
for x in (2.35, 3.26):
    box("Counter", "wood", x, x + 0.88, 3.52, 4.25, -3.53, -2.57)
    box("Counter", "dark", x + 0.056, x + 0.79, 3.5, 3.52, -3.26, -2.67)
for i in range(9):
    x = 12.8 + i * 0.394
    box("Stock", ["red", "steel", "blue"][i % 3], x, x + 0.31, 4.71, 5, -1.26, -0.4)
    b.tube(
        "Hardware",
        "steel",
        [(x, 4.75, -0.48), (x + 0.15, 4.75, -0.27), (x + 0.31, 4.75, -0.48)],
        0.024,
    )

box("Forecourt", "paving", -2, W + 2, -4, 0, G - 0.14, G)
b.context.add("Forecourt")
# rain pipe between the two roofs, air conditioners and pipes on the side walls
b.tube("Pipes", "ivory", [(6.5, -1.7, 5.86), (6.62, -1.9, 5.5), (6.5, -2.1, 5.2), (6.5, -2.2, 4.3)], 0.055)
for sx, X in ((-1, -5.09), (1, 17.2)):
    for y, z in ((7.6, 2.6), (9.4, -1.2)):
        box("Pipes", "k9", min(X, X + sx * 0.32), max(X, X + sx * 0.32), y, y + 0.85, z, z + 0.6);box("Pipes", "slate", min(X + sx * 0.32, X + sx * 0.33), max(X + sx * 0.32, X + sx * 0.33), y + 0.08, y + 0.6, z + 0.06, z + 0.54)
    b.tube("Pipes", "k5", [(X + sx * 0.07, 8.9, G), (X + sx * 0.07, 8.9, 5.3)], 0.05)
b.far = {c for c, _ in b.low} - {"Goods", "Shelving", "Dots", "Blinds", "Joints", "Forecourt", "Stock", "Wear", "Hardware", "Folds"}
b.finish(G)
