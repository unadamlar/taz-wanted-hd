"""The crates Taz is carried in: the wooden one after Gladiatoons (cityboss_outro crate01-03) and the red warning crate
under Sam's blimp (truck_crate*, shared by the boss and hub cutscenes). The game's paint at 1024 px, with real wood
grain and relief on the planks and brushed, bevelled steel on the brackets and frames. Run after tools/upscale.py, which
writes the flat upscales this starts from (kept in extracted/look/crate-flat, so a rerun starts from them again):
python3 tools/crate.py [upscaled dir] [asset library]"""
import os
import shutil
import sys
import numpy as np
from PIL import Image, ImageFilter

UP = sys.argv[1] if len(sys.argv) > 1 else "extracted/upscaled"
LIB = sys.argv[2] if len(sys.argv) > 2 else "../asset-library"
FLAT = "extracted/look/crate-flat"
FACES = ("cityboss_outro/crate02", "cityboss_outro/crate03", "boss1_intro/truck_crate01", "boss1_intro/truck_crate02",
         "boss1_intro/truck_crate")
BARS = ("cityboss_outro/crate01", "boss1_intro/truck_crate_bar")


def flat(name):
    os.makedirs(os.path.dirname(f"{FLAT}/{name}"), exist_ok=True)
    if not os.path.exists(f"{FLAT}/{name}.png"):
        shutil.copy(f"{UP}/{name}.png", f"{FLAT}/{name}.png")
    return f"{FLAT}/{name}.png"


def load(path, size):
    return np.asarray(Image.open(path).convert("RGB").resize(size, Image.LANCZOS), np.float32) / 255


def save(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{UP}/{name}.png")


def detail(path, size, turn=False, blur=24):
    """A photo's fine structure only: its brightness over a blurred copy, around 1."""
    im = Image.open(path).convert("L")
    if turn:
        im = im.transpose(Image.ROTATE_90)
    im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) + 1
    return a / (np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), np.float32) + 1)


def relief(path, size, turn=False):
    """Light from the upper left on a normal map, around 1."""
    im = Image.open(path).convert("RGB")
    if turn:
        im = im.transpose(Image.ROTATE_90)
    n = np.asarray(im.resize(size, Image.LANCZOS), np.float32) / 127.5 - 1
    if turn:  # the map's x and y swap with the picture
        n = np.stack([-n[..., 1], n[..., 0], n[..., 2]], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
    return n @ np.array([-0.45, 0.45, 0.77]) / 0.77


def brushed(size, seed):
    """Fine streaks along x, around 1: brushed steel."""
    rng = np.random.default_rng(seed)
    im = Image.fromarray((rng.random(size[::-1]) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1))
    a = np.asarray(im.resize((size[0] // 16, size[1]), Image.BILINEAR).resize(size, Image.BICUBIC), np.float32) / 255
    return 1 + (a - a.mean()) * 0.25


def bevel(mask, width):
    """Lit top-left and shaded bottom-right rims inside a mask, as a pressed steel plate."""
    m = Image.fromarray((mask * 255).astype(np.uint8))
    s = np.asarray(m.filter(ImageFilter.GaussianBlur(width)), np.float32) / 255
    gy, gx = np.gradient(s)
    return 1 + np.clip((gx + gy) * width * -3.0, -0.35, 0.35) * mask


def face(name, n=1024):
    paint = load(flat(name), (n, n))
    hsv = np.asarray(Image.fromarray((paint * 255).astype(np.uint8)).convert("HSV"), np.float32) / 255
    h, s = hsv[..., 0], hsv[..., 1]
    dark = paint.max(-1) < 0.12  # seams, outlines, the slot
    sign = (h > 0.1) & (h < 0.2) & (s > 0.5)  # warning paint stays paint
    wood = ((h < 0.1) | (h > 0.93)) & (s > 0.3) & ~dark  # brown and red planks
    steel = ~wood & ~dark & ~sign
    w = detail(f"{LIB}/polyhaven/ph-wood_planks/content/wood_planks_diff_1k.jpg", (n, n), turn=True)
    r = relief(f"{LIB}/polyhaven/ph-wood_planks/content/wood_planks_nor_gl_1k.jpg", (n, n), turn=True)
    shade = np.ones((n, n), np.float32)
    shade[wood] = (np.clip(w, 0.88, 1.2) * (0.9 + 0.1 * np.clip(r, 0.5, 1.3)))[wood]  # grain, not the photo's own plank gaps
    shade[steel] = brushed((n, n), 2)[steel]
    shade *= bevel(steel.astype(np.float32), n / 170)
    save(paint * shade[..., None], name)


def bar(name):
    """An edge bar: brushed steel, streaked along the bar."""
    size = (256, 512)
    save(load(flat(name), size) * brushed(size[::-1], 3).T[..., None], name)


if __name__ == "__main__":
    for f in FACES:
        face(f)
    for b in BARS:
        bar(b)
