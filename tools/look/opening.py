"""Build the moving scenery for the opening. Run with the path to the Remaster look folder."""

import itertools
import shutil
import sys
from math import cos, hypot, sin, tau
from pathlib import Path
from random import Random
from struct import pack

import numpy as np
import props3d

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
surface(
    grass, "21916d1e8e9bc745 5376ed38e956e8f3 cddc5c1f8c0f0af7 8d566b470a40efe5 9348ac14ccedfcb9 58a7e3ddb7556a95", 0
)
surface(
    grass, "180cceeb81ee6dd7 959e78096309f843 3c27ddb6650bcf31 e1c32de446e24d8d ec0efaf7441a3589 7e1131553d98c9f3", 0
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


def attach(key, texture, z_up=False):
    data, indices, subs = bytearray(), [], []
    for mat, (vertices, faces) in enumerate(parts):
        if not faces:
            continue
        base = len(data) // 36
        subs.append(pack("<III", mat, len(indices), len(faces)))
        for pos, normal, col in vertices:
            if z_up:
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


def box(x, y, z, w, h, depth, colour, light=False):
    verts, indices = parts[light]
    for axis in range(3):
        for side in (-1, 1):
            base = len(verts)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                d = (side, u, v)
                pos = tuple(
                    c + size * d[(i - axis) % 3] / 2 for i, (c, size) in enumerate(zip((x, y, z), (w, h, depth)))
                )
                verts.append((pos, tuple(side if i == axis else 0 for i in range(3)), colour))
            for j in (0, 1, 2, 0, 2, 3):
                indices.append(base + (j * side) % 4)


# The uphill row slides into place as the camera reverses. Build out the painted fronts.
for i, x in enumerate(range(-1800, 1801, 450)):
    bottom = -300 + 0.06 * x
    height = 770 + (i % 3) * 114
    box(x, bottom + height / 2, 898, 448, height, 114, (0x674A88, 0x38467A, 0x8B4F72)[i % 3])
    for y in (bottom + 225, bottom + height - 31, bottom + height):
        box(x, y, 838, 463, 24, 75, 0x8483A9)
    box(x - 109, bottom + 110, 826, 122, 220, 32, 0x15163A)
    for j in range(3):
        for k in range(3):
            xx, yy = x + (j - 1) * 137, bottom + 325 + k * (height - 405) / 3
            box(xx, yy, 830, 95, 137, 33, 0x15163A)
            lit = (i * 3 + j + k * 2) % 5 < 2
            for dx in (-20, 20):
                box(xx + dx, yy, 810, 33, 109, 10, 0xFFC368 if lit else 0x325694, lit)
            box(xx, yy - 70, 810, 112, 14, 52, 0xADA0B8)
attach(0xF74AC75F60EF61AA, 0x00B1EEE1C0F449BD, True)

# Night street. The camera looks uphill, then back at the shop.
for x, y, z in [(3550, -5546, -3240), (3540, -5520, -1460), (3540, -5280, 55), (3600, -4900, 2200)]:
    lamp(x, y, z, 690)
for z in (-3790, -3190):
    planter(2650, -5546, z)
for x, z in [(2950, 680), (2980, 2070), (3020, 3510), (3210, 4830)]:
    y = -5220 + z * 0.23
    lamp(x, y, z, 740)
    planter(x - 205, y, z + 145)
# Recessed shop windows beside the stairs and up the hill.
for x, y, z in [(2110, -5180, -1510), (2110, -5180, -1120), (2700, -4840, -535), (2700, -4730, -105)]:
    box(x, y, z, 66, 412, 325, 0x32304E)
    for dz in (-72, 72):
        box(x + 36, y, z + dz, 14, 346, 118, 0xFFA048, True)
        for dy in (-82, 82):
            box(x + 46, y + dy, z + dz, 12, 14, 126, iron)
    box(x + 46, y - 214, z, 114, 35, 348, 0x9988B2)
    for i in range(7):
        box(x + 84, y + 204, z + (i - 3) * 50, 124, 37, 50, 0xB23C57 if i % 2 else 0xFBD38A)
attach(0x998490CC00223091, 0x0DD0116B24374C51)

# Two sliding wall sections. Keep the centre clear for the chase.
for key in (0x85A4A76D24F3C9F3, 0xAA58C4ACCBA87D9D):
    for x in range(-3270, 3500, 1440):
        turn(x, 107, 361, [(0, 29), (25, 23), (42, 11), (400, 11), (411, 0)], 0x912F1D)
        oval(x, 442, 361, 63, 79, 0xFF4716, True, 0.6)
        for h in (370, 509):
            turn(x, h, 361, [(0, 34), (12, 35), (15, 0)], brass)
    for i in range(8):
        x, z = -3200 + 850 * i + rng.uniform(-120, 120), rng.uniform(910, 1600)
        h = rng.uniform(630, 1140)
        turn(x, -340, z, [(0, 52), (h, 18)], 0x753C2A, 8)
        for k, col in enumerate((0x155A4B, 0x23774D, 0x459959)):
            r = h * (0.32 - k * 0.06)
            turn(x, -340 + h * (0.46 + 0.19 * k), z, [(0, 0), (0, r), (r * 0.38, r * 0.62), (r * 1.65, 0)], col)
    attach(key, 0x5E917596A96C6D2B)


# Each hillside rotates with its set. Grow the gameplay flowers along the local ground normal.
def flowers(key, tex, centre, normal):
    up = np.array(normal) / np.linalg.norm(normal)
    right = np.cross(up, [1, 0, 0])
    right /= np.linalg.norm(right)
    basis = np.array([right, up, np.cross(right, up)])
    palette = [(0.96, 0.06, 0.09), (0.98, 0.72, 0.08), (0.94, 0.92, 0.83), (0.14, 0.24, 0.95)]
    verts, indices = parts[0]
    petals = Random(key)
    for k, (x, z) in enumerate(((-82, -18), (18, 54), (92, -45), (-12, -75))):
        h = 47 + 13 * sin(k * 4)
        turn(x, 0, z, [(-52, 4), (h, 2)], 0x478035, 6)
        pos, normals, rgb = props3d.flower(
            np.array([x, h, z]), 42 + 7 * cos(k * 4), palette[k], (0.95, 0.8, 0.2), petals, cheap=True, round_=True
        )
        colours = (np.clip(rgb, 0, 1) ** (1 / 2.2) * 255).round().astype(int) @ [65536, 256, 1]
        indices.extend(range(len(verts), len(verts) + len(pos)))
        verts.extend(zip(pos, normals, colours))
    positions, normals, colours = zip(*verts)
    verts[:] = zip(centre + np.array(positions) @ basis, np.array(normals) @ basis, colours)
    attach(key, tex)


tex = 0x180CCEEB81EE6DD7
flowers(0x984BEC501EDFAA5C, tex, (374, -1112, -199), (0.434, -0.587, 0.684))
flowers(0xCA1ECB09EA52A408, tex, (1882, 1253, -582), (0.809, 0.0, 0.588))
flowers(0x26269E6D6409ACFA, tex, (-1146, -360, -593), (0.001, 0.674, -0.739))
flowers(0xAB2FDB90A25F072F, tex, (3279, -364, -593), (0.001, 0.674, -0.739))
tex = 0x959E78096309F843
flowers(0xD458EBCA04ADAD95, tex, (499, -1501, -686), (0.465, -0.684, 0.562))
flowers(0x0479E319986C4F26, tex, (1002, -1112, -718), (0.59, -0.587, 0.554))
flowers(0x68925E01CDA2C661, tex, (1193, 1253, 152), (0.637, 0.0, 0.771))
flowers(0x0B44072472C25E32, tex, (1276, -1663, -2405), (0.681, -0.718, 0.141))
flowers(0xD0F8D698990FF686, tex, (624, -362, -593), (0.001, 0.674, -0.739))
flowers(0xA14371BA4581CDB0, tex, (1066, -362, -593), (0.001, 0.674, -0.739))
flowers(0x4FE828E103166A8F, tex, (-3359, -358, -593), (0.001, 0.674, -0.739))
flowers(0x4EDE232AB172152D, tex, (-704, -361, -593), (0.001, 0.674, -0.739))
flowers(0x8B4471FE5DD4CF27, tex, (-2916, -359, -593), (0.001, 0.674, -0.739))
tex = 0xEC0EFAF7441A3589
flowers(0xF0B696944412A838, tex, (-382, 1002, 894), (0.248, -0.062, 0.967))
flowers(0x083417BAE7B9D362, tex, (-133, -890, 173), (0.312, -0.533, 0.787))
tex = 0x7E1131553D98C9F3
flowers(0x0F33F8BF9779EAAB, tex, (-367, -1663, -416), (0.253, -0.726, 0.639))
flowers(0x2077E9E1CB1B3468, tex, (2115, -1753, 2599), (0.561, -0.457, 0.69))
tex = 0x3C27DDB6650BCF31
flowers(0x12D4F6FBD77C5596, tex, (3279, -181, -316), (0.001, 0.96, -0.281))
flowers(0xCE63C78BBC291086, tex, (-1146, -177, -316), (0.001, 0.96, -0.281))
flowers(0xED04E17AC1F02B36, tex, (1509, -179, -316), (0.001, 0.96, -0.281))
tex = 0xE1C32DE446E24D8D
flowers(0x7E085A3543C172AE, tex, (2836, -364, -593), (0.001, 0.674, -0.739))
flowers(0x2E11BA1DB34302BB, tex, (-703, -177, -316), (0.001, 0.96, -0.281))
flowers(0xFB95DCA8A2FF2ABF, tex, (2394, -180, -316), (0.001, 0.96, -0.281))
flowers(0x708DE4C1310FA9BA, tex, (-261, -361, -593), (0.001, 0.674, -0.739))
flowers(0x9AA1B70463099E41, tex, (624, -178, -316), (0.001, 0.96, -0.281))
flowers(0x9AA1FE087BABDB9E, tex, (-3358, -175, -316), (0.001, 0.96, -0.281))
flowers(0x9BA1EBF6490269E1, tex, (1952, -179, -316), (0.001, 0.96, -0.281))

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


# The jackpot is painted into just 106 x 20 texels on the moving cabinet.
def jackpot():
    gold, amber, ink = 0xAF9647, 0xAA6925, 0x140E35
    box(6, 84.2, 78, 159, 0.7, 26, gold, True)
    box(5, 84.6, 78, 156, 0.5, 20.5, ink)
    turn(-72, 85, 78, [(-1, 17.5), (0, 17.5), (0.25, 16.8), (0.25, 0)], gold, 64, True)
    turn(-72, 85.3, 78, [(0, 14.5), (0, 0)], ink, 64)

    # Two matching halves of the S, swept along a cubic curve.
    box(-72, 85.6, 78, 1.8, 0.4, 24, gold, True)
    verts, indices = parts[1]
    for side in (-1, 1):
        base = len(verts)
        for i in range(33):
            t = i / 32
            u = 1 - t
            x, z = 6 * t**3 - 43 * t * u * u, 5 * t**3 + 41 * t * t * u + 3 * t * u * u
            dx, dz = 18 * t * t - 43 * u * u + 86 * t * u, 76 * t * u - 26 * t * t + 3 * u * u
            k = 1.75 / hypot(dx, dz)
            for s in (-k, k):
                pos = (-72 + side * (x + s * dz), 85.85, 78 + side * (z - s * dx))
                verts.append((pos, (0, 1, 0), gold))
            if i:
                a = base + 2 * i
                indices.extend((a - 2, a - 1, a, a, a - 1, a + 1))

    # Seven-segment lamps, with a half-width space for each separator.
    x = -51
    for digit in "07,979,794,779":
        if digit == ",":
            box(x + 2.6, 85, 72.5, 2, 0.5, 2.8, amber, True)
            box(x + 2.1, 85, 70.7, 1, 0.5, 1, amber, True)
            x += 5.2
            continue
        for segment in {"0": "abcdef", "7": "abc", "9": "abcdfg", "4": "bcfg"}[digit]:
            if segment in "agd":
                box(x + 5.2, 85, 84 - 6 * "agd".index(segment), 6.4, 0.5, 1.6, amber, True)
            else:
                dx = 3.2 if segment in "bc" else -3.2
                dz = 3 if segment in "bf" else -3
                box(x + 5.2 + dx, 85, 78 + dz, 1.6, 0.5, 5.2, amber, True)
        x += 10.4
    attach(0xF2258B0596FA5A97, 0x43CBD4C01D5D23E7)


jackpot()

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
