"""Remaster art for the bits Taz's spin throws: a lit dust puff (replaces resTex/cloudgrey) and a faceted rock chunk
(replaces resTex/crumb). Original procedural work. usage: python3 tools/look/sprites.py <out dir> [preview.png]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import dds

LIGHT = np.array([-0.45, -0.6, 0.66]); LIGHT /= np.linalg.norm(LIGHT)  # from the upper left, towards the viewer (y down)


def blur(a, n):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def puff(n=256, seed=3):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    h = np.zeros((n, n))
    lobes = []
    for _ in range(16):  # a lumpy cluster, wider than tall, with small lobes round the edge
        a = rng.uniform(0, 2 * np.pi); d = rng.uniform(0, 0.55) ** 0.8
        lobes.append((0.9 * d * np.cos(a) * 0.9, 0.62 * d * np.sin(a) + 0.08, rng.uniform(0.14, 0.34) * (1.1 - 0.5 * d)))
    for cx, cy, r in lobes:
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        h = np.maximum(h, np.sqrt(np.maximum(r * r - d2, 0)) * 1.0)
    h = blur(h, 4)
    mask = np.clip(h / 0.08, 0, 1)
    gy, gx = np.gradient(h * n / 2)
    nrm = np.dstack([-gx * 3.2, -gy * 3.2, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    lam = np.clip(nrm @ LIGHT, 0, 1)
    wrap = 0.5 + 0.5 * (nrm @ LIGHT)                 # soft terminator: smoke scatters light into its shadow side
    shade = 0.22 + 0.78 * (0.45 * wrap + 0.55 * lam)
    shade *= 0.72 + 0.28 * np.clip(1.4 - (y + 1) * 0.7, 0, 1)  # darker underside
    shade = np.clip(shade * 1.08, 0, 1)
    alpha = np.clip(mask * 1.15, 0, 1) ** 1.2
    alpha *= np.clip(1 - np.maximum(np.abs(x), np.abs(y)) ** 8, 0, 1)
    g = dds.to_srgb(shade)
    return np.dstack([g, g, g, alpha]).astype(np.float32)


def crumb(n=128, seed=11):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    z = np.full((n, n), 1e9); fid = np.zeros((n, n), int); normals = []
    for i in range(16):
        a = rng.uniform(0, 2 * np.pi); e = rng.uniform(0.55, 0.95)
        nv = np.array([np.cos(a) * np.sin(e), np.sin(a) * np.sin(e), np.cos(e)])
        zi = (0.5 - nv[0] * x - nv[1] * y) / max(nv[2], 0.2)
        better = zi < z; z = np.where(better, zi, z); fid = np.where(better, i, fid); normals.append(nv)
    mask = (z > 0.0).astype(float)
    shade = np.array([max(0.0, nv @ LIGHT) for nv in normals])[fid]
    shade = 0.35 + 0.75 * shade
    edge = np.abs(blur(fid.astype(float), 1) - fid) > 0.01
    shade = np.where(edge, shade * 0.75, shade)
    shade *= 0.93 + 0.07 * rng.standard_normal((n, n)).clip(-1, 1)
    col = np.array([0.70, 0.44, 0.22])
    rgb = dds.to_srgb(np.clip(shade[..., None] * col, 0, 1))
    a = np.clip(blur(mask, 1) * 1.0, 0, 1) * np.clip(1 - np.maximum(np.abs(x), np.abs(y)) ** 10, 0, 1)
    return np.dstack([rgb, a]).astype(np.float32)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    imgs = {"cloudgrey": puff(), "crumb": crumb()}
    for name, im in imgs.items():
        dds.write_dxt(os.path.join(out, name + ".dds"), dds.mips(im, cut=0.5) if name == "crumb" else dds.mips(im), b"DXT5")
    if len(sys.argv) > 2:
        from PIL import Image
        row = []
        for im in imgs.values():
            im = np.array(Image.fromarray((im * 255).astype(np.uint8)).resize((256, 256)))
            bg = np.array([90, 140, 100])
            row.append((im[..., :3] * (im[..., 3:] / 255) + bg * (1 - im[..., 3:] / 255)).astype(np.uint8))
        Image.fromarray(np.hstack(row)).save(sys.argv[2])
