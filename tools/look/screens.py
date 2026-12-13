"""Bake the Remaster's screen materials. Run with the installed taz-hd folder."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

from loadscreens import NAMES, smooth

root = Path(sys.argv[1])
source = root / "textures"
output = root / "look/screens"
hud = """bonusbox captured checkpoint_icon clock destructibles02 dollar flag flagexit gallerylocked galleryunlocked
mapcomplete mapcross postit redcross redtick scrapaper scrollerarrowleft scrollerarrowright starating
tazfast tazgrowl tazscared tazshout taztongue yellowcross yellowtick""".split()


def blur(mask, radius):
    image = Image.fromarray(np.uint8(np.clip(mask, 0, 1) * 255))
    return np.asarray(image.filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255


def foil(rgb, mask, width):
    # A raised enamel edge with light falling from the upper left.
    level = blur(mask, width)
    dy, dx = np.gradient(level)
    slope = np.clip((dx + dy) * width, -0.5, 0.5) * mask
    rgb *= 1 + np.minimum(slope, 0)[..., None] * 0.78
    rgb += (1 - rgb) * np.maximum(slope, 0)[..., None] * (1.1, 1.03, 0.84)


def paper(rgb, x, y, mask):
    h, w = mask.shape
    rng = np.random.default_rng(42)
    fibre = rng.normal(0, 1, (h // 3, w // 12)).astype(np.float32)
    fibre = np.asarray(Image.fromarray(fibre).resize((w, h), Image.Resampling.BICUBIC))
    light = 1 - 0.18 * ((x - 0.44) ** 2 + (y - 0.38) ** 2)
    rgb += mask[..., None] * ((light + fibre * 0.009)[..., None] * (1.0, 0.963, 0.86) - 0.96)


def bake(path):
    name = path.stem
    rel = path.relative_to(source)
    target = output / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    image = Image.open(path)
    w, h = image.size
    x = (np.arange(w, dtype=np.float32)[None, :] + 0.5) / w
    y = (np.arange(h, dtype=np.float32)[:, None] + 0.5) / h
    rgb = np.asarray(image.convert("RGB"), np.float32) / 255
    r, g, b = rgb.transpose(2, 0, 1)
    if rel.parts[0] == "resTex":
        ink = smooth(0.08, 0.35, rgb.max(2))
        if "A" in image.getbands():
            ink *= np.asarray(image.getchannel("A"), np.float32) / 255
        foil(rgb, ink, w * 0.029)
        rgb *= 1 - (0.20 * y * ink)[..., None]
        sheen = np.exp(-((y + 0.21 * x - 0.39) / 0.095) ** 2)
        rgb += (1 - rgb) * (0.28 * sheen * ink)[..., None]
    elif rel.parts[0].startswith("gallery_"):
        # Keep the original drawings. Lift the pale pencil lines against a warm sketchbook stock.
        page = smooth(0.77, 1, rgb.min(2))
        rgb -= (1 - rgb) * (0.7 * smooth(0.4, 0.84, rgb.min(2)))[..., None]
        paper(rgb, x, y, page)
    elif path.parent.name == "maps":
        foil(rgb, smooth(0.07, 0.44, rgb.max(2)), 11)
        # Keep the route colours and marker coordinates readable through the folds.
        crease = np.abs((x * 3 + 0.02 * y + 0.5) % 1 - 0.5)
        folds = (0.055 * np.exp(-crease * 28) - 0.10 * np.exp(-crease * 85))
        rgb *= (1.04 + folds - 0.39 * ((x - 0.5) ** 2 + (y - 0.43) ** 2))[..., None]
        rgb += (1 - rgb) * (0.055 * np.exp(-crease * 38))[..., None]
    elif name in ("guide", "boss", "bonus", "gallery"):
        page = smooth(0.46, 0.76, rgb.min(2)) * (1 - smooth(0.12, 0.20, rgb.max(2) - rgb.min(2)))
        # Gilt beside the binding, inset along the curved outside edge.
        inset = blur((page > 0.43).astype(np.float32), 16)
        gold = smooth(0.75, 0.82, inset) * (1 - smooth(0.90, 0.94, inset))
        # Only the outer margins get foil. The stars and spine also contain pale paint.
        gold *= (abs(x - 0.5) > 0.27) | (y < 0.23) | (y > 0.72)
        gold *= (x > 0.08) & (x < 0.92) & (y > 0.11) & (y < 0.89)
        paper(rgb, x, y, page)
        rgb *= (1 - 0.46 * (1 - page) * ((x - 0.5) ** 2 + (y - 0.43) ** 2 + 0.11))[..., None]
        if name != "gallery":
            rgb *= (1 - page * 0.17 * np.exp(-abs(x - 0.5) * 84))[..., None]
        rgb += (np.array((0.79, 0.51, 0.16), np.float32) - rgb) * (gold * 0.78)[..., None]
    elif name == "credits":
        sky = np.exp(-(((x - 0.15) / 0.34) ** 2 + ((y - 0.29) / 0.37) ** 2))
        windows = smooth(0.56, 0.94, rgb.max(2))
        halo = 0.64 * blur(windows, 14) + 0.32 * blur(windows, 56)
        rgb += (1 - rgb) * (halo[..., None] * (1, 0.82, 0.43) + sky[..., None] * (0.02, 0.09, 0.24))
    elif name in ("shewins", "tazwins") or name.startswith("splash"):
        blue = smooth(0.07, 0.38, b - r)
        gold = smooth(0.4, 0.82, r - b) * smooth(0.38, 0.8, g)
        glow = blur(gold, 17)
        foil(rgb, gold, 6)
        rgb += (1 - rgb) * (glow * 0.94)[..., None] * (1, 0.55, 0.09)
        rgb += (1 - rgb) * (blue * np.exp(-((y - 0.2) ** 2 + (x - 0.5) ** 2) * 7))[..., None] * (0.04, 0.23, 0.42)
    elif name == "languageselect":
        rgb *= (1.09 - 0.5 * ((x - 0.45) ** 2 + (y - 0.3) ** 2))[..., None]
        rgb += (1 - rgb) * np.exp(-((x - 0.37) ** 2 + y ** 2) * 6)[..., None] * (0.45, 0.39, 0.27)
    else:
        return
    out = Image.fromarray(np.uint8(np.clip(rgb * 255 + 0.5, 0, 255)))
    if "A" in image.getbands():
        out.putalpha(image.getchannel("A"))
    out.save(target, compress_level=3)
    print(rel, flush=True)


files = [p for p in (source / "splshscr/splashpc").rglob("*.png") if p.stem not in NAMES]
files += [source / f"resTex/{name}.png" for name in hud]
files += sorted(source.glob("gallery_*/*.png"))
with ThreadPoolExecutor(3) as pool:
    list(pool.map(bake, files))
