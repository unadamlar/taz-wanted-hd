"""Build the moving scenery for the opening. Run with the path to the Remaster look folder."""

import itertools
import shutil
import sys
from math import cos, hypot, sin, tau
from pathlib import Path
from random import Random
from struct import pack

root = Path(sys.argv[1])
out = root / "scene00"
(out / "tex").mkdir(parents=True, exist_ok=True)
rng = Random(23)
materials, bindings, props, anchors = [], [], [], []


def material(name, tint, scene=0, tile=0, strength=0, rough=0.8):
    tex = name if scene else ""
    normal = tex + "_n" if scene else ""
    for f in (tex, normal):
        if f:
            shutil.copyfile(root / f"scene{scene:02}" / "tex" / (f + ".dds"), out / "tex" / (f + ".dds"))
    materials.append(
        pack("<32s32s32sHH7f", name.encode(), tex.encode(), normal.encode(), 0, 3, tile, *tint, rough, strength, 0.1)
    )
    return len(materials) - 1


def surface(mat, hashes, mask=4):
    for h in hashes.split():
        bindings.append(pack("<QIIff", int(h, 16), mat, mask, -1, 0))


material("paint", (1, 1, 1))
material("light", (7, 5, 3))
surface(
    material("paving", (3.4, 3.6, 4), 8, 840, 1.15, 0.55),
    "ccd7fbd285351783 0dd0116b24374c51 6902def00196697f 7fcc7c55881bc5e5 a99cf29f22703089",
)
surface(
    material("asphalt", (7, 7, 8), 8, 660, 1.2, 0.4),
    "706cc7d594f6f059 f28b5d68e27a3833 908d8f17989dab37 4918a5346b247ea3 809b8696089f4cd7 c7106922be0010f5 b6787f8ae66da09d",
)
surface(
    material("d_wall", (2, 2, 2), 8, 460, 1.25),
    "f97af226961d2995 03bc850428235893 0e7ad8861600b6ed c73f98951c851b33 6fe27d62ce379945 df7f294b04429f8b 70cf129492a973ed 9e55fa08b1cdd375 a66368fe26307c8f 64a4bd36dcee6bfb",
)
surface(
    material("d_stone", (1.7, 1.8, 2), 3, 380, 1.3),
    "42d4cd0d345a3e2f 5e917596a96c6d2b 975497ba6399d08b 4b7dd4470f4341e5",
)
grass = material("lawn", (0.55, 2.65, 1.65), 3, 430, 1)
surface(grass, "21916d1e8e9bc745 5376ed38e956e8f3 cddc5c1f8c0f0af7", 0)
surface(
    grass, "180cceeb81ee6dd7 959e78096309f843 3c27ddb6650bcf31 e1c32de446e24d8d ec0efaf7441a3589 7e1131553d98c9f3", 1
)
surface(material("snowfield", (1, 1, 1), 4, 510, 1.7), "5933e075342c0f23 89b2bf20f22e19cd")
surface(material("dirt", (1.65, 1.4, 1.1), 3, 530, 1.1), "188e564d7fc5c2fd", 0)
surface(material("d_rock", (1.8, 1.8, 1.85), 3, 300, 1.15), "662b2dac45f5ebfd 9033766db2cd588d")
surface(material("wood", (1.4, 1.4, 1.5), 3, 260, 0.8), "e6d1d3837cf4252f 7289a161523e44f5 d9471f5ab5b1d0f9")
glows = []
for power, lo, hi, hashes in [
    (2.35, 0.16, 0.7, "c94978dd59abb8c3 6acbf9c0ab7b7785"),
    (
        1.15,
        0,
        0.35,
        "26db8b2ab759b8e9 1da8a80052cee391 cca84d6574779a09 093ea1449ce33e1f 96614593681b45bf c2b8bbfe48eae117 1740e3a50ec0e07f",
    ),
    (1.25, 0.45, 0.8, "e6d1d3837cf4252f 4cd3742cd5aa036b 6473a4f1c7075545 43cbd4c01d5d23e7"),
]:
    glows.extend(pack("<Q3fI", int(h, 16), power, lo, hi, 2) for h in hashes.split())

# A profile spins about y. Each set uses its own local coordinates.
parts = [([], []), ([], [])]
iron, brass, warm = 0x263552, 0xE69933, 0xFFE999


def turn(x, y, z, profile, colour, sides=10, light=False, depth=1):
    verts, indices = parts[light]
    for (h, r), (top, radius) in itertools.pairwise(profile):
        base = len(verts)
        length = hypot(top - h, r - radius)
        for k in range(sides):
            a = tau * k / sides
            c, s = cos(a), sin(a)
            normal = (c * (top - h) / length, (r - radius) / length, s * (top - h) / length)
            for dy, size in ((h, r), (top, radius)):
                verts.append(((x + size * c, y + dy, z + size * s * depth), normal, colour))
            a, b = base + 2 * k, base + 2 * ((k + 1) % sides)
            indices.extend((a, a + 1, b, b, a + 1, b + 1))


def oval(x, y, z, radius, height, colour, light=False, depth=1):
    turn(
        x,
        y,
        z,
        [(height * sin(i * tau / 12), radius * cos(i * tau / 12)) for i in range(-3, 4)],
        colour,
        10,
        light,
        depth,
    )


def attach(key, texture, paris=False):
    data, indices, subs = bytearray(), [], []
    for mat, (vertices, faces) in enumerate(parts):
        if not faces:
            continue
        base = len(data) // 36
        subs.append(pack("<III", mat, len(indices), len(faces)))
        for pos, normal, col in vertices:
            if paris:  # z up
                pos, normal = [(x, -z, y) for x, y, z in (pos, normal)]
            data.extend(pack("<6fI2f", *pos, *normal, 0xFF000000 | col, pos[0] / 100, pos[1] / 100))
        indices.extend(base + i for i in faces)
        vertices.clear()
        faces.clear()
    anchors.append((key, texture, len(props)))
    props.append(
        pack("<III", len(data) // 36, len(indices), len(subs))
        + data
        + pack(f"<{len(indices)}I", *indices)
        + b"".join(subs)
    )


def lamp(x, y, z, height):
    turn(
        x,
        y,
        z,
        [(0, 48), (22, 49), (28, 34), (92, 26), (110, 13), (height - 90, 9), (height - 80, 38), (height - 67, 44)],
        iron,
    )
    for h in (30, 94, height - 85):
        turn(x, y + h, z, [(0, 32), (9, 33), (12, 26)], brass)
    oval(x, y + height - 21, z, 46, 61, warm, True)
    turn(x, y + height, z, [(18, 57), (29, 58), (51, 21), (76, 6), (78, 0)], iron)


def fir(x, y, z, h):
    turn(x, y, z, [(0, h * 0.049), (h * 0.63, h * 0.025)], 0x643A28, 7)
    for i, col in enumerate((0x125555, 0x127066, 0x268565, 0x48A45B)):
        r = h * (0.27 - 0.04 * i)
        b = y + h * (0.12 + i * 0.182)
        turn(x, b, z, [(0, 0), (0, r), (0.12 * h, r * 0.51), (0.36 * h, 0)], col, 9)
        turn(x, b, z, [(0.055 * h, r * 0.88), (0.16 * h, r * 0.47), (0.378 * h, 0)], 0xDEF6FF, 9)


def planter(x, y, z):
    turn(x, y, z, [(0, 99), (28, 100), (36, 74), (125, 111), (130, 125), (153, 125), (154, 0)], 0xB25A38, 12)
    turn(x, y, z, [(119, 112), (130, 115)], brass, 12)
    oval(x, y + 187, z, 144, 82, 0x287449)
    for k in range(24):
        a = k * tau / 24
        oval(
            x + 125 * cos(a),
            y + rng.uniform(181, 235),
            z + 125 * sin(a),
            23,
            20,
            rng.choice((0xFF5267, 0xFFB32D, 0xFFF9E5)),
        )


# Night street. The camera looks uphill, then back at the shop.
for x, y, z in [(3550, -5546, -3240), (3540, -5520, -1460), (3540, -5280, 55), (3600, -4900, 2200)]:
    lamp(x, y, z, 690)
for z in (-3790, -3190):
    planter(2650, -5546, z)
attach(0x998490CC00223091, 0x0DD0116B24374C51)

# Two sliding wall sections. Keep the centre clear for the chase.
for key in (0x85A4A76D24F3C9F3, 0xAA58C4ACCBA87D9D):
    for x in range(-3270, 3500, 1440):
        turn(x, 107, 361, [(0, 29), (25, 23), (42, 11), (400, 11), (411, 0)], 0x912F1D)
        oval(x, 442, 361, 63, 79, 0xFF4716, True, 0.6)
        for h in (370, 509):
            turn(x, h, 361, [(0, 34), (12, 35), (15, 0)], brass)
    for i in range(42):
        x, z = rng.uniform(-3500, 3500), rng.uniform(720, 1840)
        h = rng.uniform(210, 730)
        col = rng.choice((0x125555, 0x296952, 0x3D9162, 0x347D52))
        oval(x, h - 340, z, 295, 270, col)
        oval(x + 137, h - 210, z, 205, 151, col)
        oval(x - 61, h - 111, z, 189, 145, col)
    attach(key, 0x5E917596A96C6D2B)

# Paris promenade.
for x in (275, 1710, 2530, 3260):
    lamp(x, -2286, -960, 655)
    planter(x + 175, -2286, -940)
for x in (-475, 2240, 3050):
    planter(x, -2286, -1820)
    oval(x, -1775, -1820, 210, 310, 0x327953)
    turn(x, -2150, -1820, [(0, 22), (480, 19)], 0x6E452A)
attach(0x4B570492B8F63888, 0x975497BA6399D08B, True)

# Snow-covered market square.
for x, z in [
    (-1300, 220),
    (-1030, 390),
    (210, 970),
    (470, 1010),
    (825, 980),
    (1250, 1030),
    (1750, 1280),
    (2130, -1790),
]:
    fir(x, -15, z, rng.uniform(495, 920))
    oval(x, 0, z, 260, 62, 0xDCEEFF)
for x, z in [(-900, 10), (805, 380), (1750, -1580)]:
    lamp(x, 0, z, 465)
attach(0xE06CA1264B9CCCCA, 0x89B2BF20F22E19CD)

# Gilded columns and illuminated scallops along the casino wall.
for x in range(-1120, 1800, 410):
    turn(x, -726, 1050, [(0, 66), (45, 64), (55, 39), (1010, 38), (1032, 68), (1080, 68)], brass, 12)
    for i in range(12):
        oval(x + i * 34, 155 - 92 * sin(i * tau / 24), 989, 13, 13, warm, True)
    for y in range(-630, 70, 62):
        oval(x, y, 1006, 10, 10, 0xFF9428, True)
attach(0x9845ABA0326225BD, 0xE6D1D3837CF4252F)

# The last path rolls like a wheel. Root stones and flowering tufts just inside its rim.
for k in range(112):
    for side in (-1, 1):
        angle = tau * (k + rng.uniform(-0.27, 0.27)) / 112
        z = side * rng.uniform(350, 414)
        x, y = 2108 * cos(angle), 2108 * sin(angle)
        oval(x, y, z, rng.uniform(32, 64), rng.uniform(34, 66), rng.choice((0x987663, 0x7C6861, 0x756B56)))
        if rng.random() < 0.44:
            oval(x * 1.015, y * 1.015, z, 49, 44, rng.choice((0x639A32, 0x6EAB36, 0x3E974F)))
            for i in range(4):
                a = angle + rng.uniform(-0.015, 0.015)
                oval(
                    2180 * cos(a),
                    2180 * sin(a),
                    z + rng.uniform(-30, 30),
                    12,
                    12,
                    rng.choice((0xFFCE38, 0xFFA848, 0xFFF9DC, 0xF64231)),
                )
attach(0xFD736BA8A2BC06A5, 0x188E564D7FC5C2FD)

# Lamps light the pools where the actors stop.
lights = [
    (-19120, -5140, 2070, 880, 2.1, 1.15, 0.42, -1),
    (-19600, -5170, 3020, 950, 0.32, 1.25, 2.4, -1),
    (-19050, -4890, 4510, 1530, 3.5, 1.3, 0.32, -1),
    (-28300, -4250, 8190, 1440, 1.3, 0.6, 3, -1),
    (332, 1290, 15300, 890, 3.2, 1.27, 0.26, -1),
    (530, 1390, 14400, 835, 0.6, 0.35, 3.4, -1),
]
with (out / "scene.bin").open("wb") as f:
    f.write(pack("<4sIII", b"TZLK", 3, 0, 0))
    for section in (
        materials,
        bindings,
        props,
        [],
        [pack("<8f", *l) for l in lights],
        glows,
        [],
        [pack("<QQI", *a) for a in sorted(anchors)],
    ):
        f.write(pack("<I", len(section)))
        f.writelines(section)

(out / "level.ini").write_text("""[level]
sun_dir = -0.52 0.76 -0.39
sun_color = 1.55 1.34 1.05
sky_ambient = 0.58 0.70 0.92
ground_ambient = 0.41 0.32 0.34
char_fill = 0.39 0.35 0.34
char_keep = 0.53
fog_color = 0.29 0.46 0.73
fog_start = 3200
fog_end = 38500
exposure = 1.22
bloom_threshold = 1.02
bloom_strength = 0.41
saturation = 1.21
contrast = 1.12
desaturate = 0.08
""")
