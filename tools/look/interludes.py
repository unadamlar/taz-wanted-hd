"""Build the two standalone story sets from installed Remaster materials and game fingerprints.
Usage: python3 tools/look/interludes.py <taz-hd>
"""
import re
import shutil
import sys
from pathlib import Path
from struct import pack

import numpy as np
from PIL import Image
import dds
import space

root = Path(sys.argv[1])
look = root / "look"
names = {}
for line in (root / "fingerprints.tsv").read_text().splitlines():
    key, path, *_ = line.split("\t")
    names[int(key, 16)] = Path(path).stem.lower()


def build(scene, lighting, surfaces, lights):
    folder = look / f"scene{scene}"
    tex = folder / "tex"
    tex.mkdir(parents=True, exist_ok=True)
    materials, binds, glows = [], [], []
    for source, tile, scale, tint, rough, pattern in surfaces:
        name = tile.encode()
        for suffix in (".dds", "_n.dds"):
            shutil.copyfile(look / f"scene{source:02}" / "tex" / (tile + suffix), tex / (tile + suffix))
        matches = [h for h, n in names.items() if re.fullmatch(pattern, n)]
        if not matches:
            raise ValueError(pattern)
        binds.extend(pack("<QIIff", h, len(materials), 4, -1, 0) for h in matches)
        materials.append(pack("<32s32s32sHH7f", name, name, name + b"_n", 0, 3, scale, *tint, rough, 1, 0.1))
    for h, n in names.items():
        if re.fullmatch(lights, n):
            glows.append(pack("<Q3fI", h, 1.65, 0.32, 0.85, 2))
    with (folder / "scene.bin").open("wb") as f:
        f.write(pack("<4sIII", b"TZLK", 3, 0, 0))
        for section in (materials, binds, [], [], [], glows):
            f.write(pack("<I", len(section)))
            f.writelines(section)
    (folder / "level.ini").write_text("[level]\n" + lighting)
    print(f"scene {scene}: {len(binds)} surface bindings, {len(glows)} glows")


build(34, """sun_dir = -0.54 0.65 -0.53
sun_color = 1.60 1.44 1.22
sky_ambient = 0.53 0.65 0.94
ground_ambient = 0.34 0.29 0.46
char_fill = 0.40 0.34 0.43
char_keep = 0.54
fog_color = 0.025 0.033 0.10
fog_start = 60000
fog_end = 600000
exposure = 1.26
bloom_threshold = 1.0
bloom_strength = 0.48
saturation = 1.18
contrast = 1.08
""", [
    (30, "d_metal", 235, (1.7, 1.8, 2), 0.32, "satellite.*|pestspace(9|1[0-9])|antanae_panel.*|plane(body1|doors|engines)|tazlift.*"),
    (3, "d_rock", 330, (1.8, 1.8, 1.85), 0.85, "rock_big.*|tazwall[0-9]+a?|monolith.*"),
    (3, "wood", 260, (1.45, 1.45, 1.5), 0.76, "tazwood.*|woodcrate.*|woodplank"),
    (3, "lawn", 420, (1.9, 2.4, 1.6), 0.9, "grass_new.*|grass02|grassjoiner2|tazfern0[1-6]a?"),
], "satellite04_lens|voltage01|milkyway.*|pestmilky.*|planetring02")
# Tasmania uses half-resolution copies of three Planet X panels, plus four of its own.
by_name = {v: k for k, v in names.items()}
for i in range(1, 8):
    stem = f"pestspace{i}"
    target = look / f"scene34/tex/paint_{by_name[stem]:016x}.dds"
    if i in (4, 5, 6):
        base = by_name[{4: "space02", 5: "space03", 6: "space01"}[i]]
        shutil.copyfile(look / f"scene30/tex/paint_{base:016x}.dds", target)
    else:
        paint = Image.open(root / f"textures/tasmania_intro/{stem}.png").convert("RGB")
        planets = [dict(c=(331, 228), r=69, atm=(0.22, 0.21, 1), reach=1.38)] if i == 7 else []
        rgb = space.panel(np.asarray(paint, np.float32) / 255, planets, 2048 if planets else 1024, i)
        dds.write_dxt(target, dds.mips(np.dstack((rgb, np.ones(rgb.shape[:2], np.float32)))), b"DXT1")

build(35, """sun_dir = 0.557 0.616 0.557
sun_color = 1.66 1.44 1.11
sky_ambient = 0.61 0.69 0.82
ground_ambient = 0.34 0.32 0.31
char_fill = 0.38 0.33 0.32
char_keep = 0.50
fog_color = 0.48 0.67 0.89
fog_start = 20000
fog_end = 420000
exposure = 1.30
bloom_threshold = 0.98
bloom_strength = 0.40
saturation = 1.22
contrast = 1.10
""", [
    (3, "lawn", 430, (1.9, 2.45, 1.65), 0.91, "zoohubgrass.*|tazcagegrass|grass|grassy|tazfern0[1-6]a?"),
    (8, "asphalt", 660, (7, 7, 8), 0.4, "citytarmac.*"),
    (8, "paving", 840, (3.4, 3.6, 4), 0.55, "citypave.*"),
    (3, "d_rock", 330, (1.8, 1.8, 1.85), 0.85, "tazwall[0-9]+a?"),
    (3, "dirt", 530, (1.8, 1.6, 1.35), 0.85, "zoohubpath[0-9]?|zoopathjoiner"),
    (3, "d_stone", 370, (1.8, 1.8, 2), 0.81, "zoohubwall.*|hutbrick.*|safrockcream.*"),
    (3, "wood", 260, (1.4, 1.4, 1.5), 0.72, "tazwood.*|fencewood.*|safwarmwood.*|zoohubjetty.*|animalcrate.*|truck_crate.*"),
    (30, "d_metal", 200, (1.8, 1.8, 2), 0.32, "tazcage[0-9]?|tazcagelock.*|snowbeam.*|gate|cratesteel"),
], "chubgladlights.*|chubneon.*|wineon.*|showlights|truck_headlights.*|frontlight|trafficlight.*|yosamitvlogo")
