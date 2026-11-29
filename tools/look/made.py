"""Tiling surfaces made here instead of taken from an asset set: (sRGB colour, tangent normal), both 0..1."""
import numpy as np


def _noise(n, power, seed):
    f = np.fft.fftfreq(n)
    r = np.hypot(f[:, None], f[None, :])
    r[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))) / r ** power).real
    return (a - a.min()) / (a.max() - a.min())


def _normal(h, strength):
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    v = np.dstack([-gx * strength, -gy * strength, np.ones_like(h)])
    return ((v / np.linalg.norm(v, axis=2, keepdims=True) + 1) / 2).astype(np.float32)


def snow(px):
    """Soft drifts with fine grain; hollows go a little blue."""
    drift, grain = _noise(px, 2.3, 1), _noise(px, 0.8, 2)
    t = np.clip((drift - 0.3) / 0.4, 0, 1)[..., None]
    colour = np.array((0.80, 0.88, 0.97)) * (1 - t) + np.array((1.0, 1.0, 1.0)) * t
    return (colour * (0.97 + 0.03 * grain[..., None])).astype(np.float32), _normal(drift + 0.05 * grain, px / 14)


def sand(px):
    """Wind ripples and fine grain, grey so the game's painted colour stays."""
    v = np.mgrid[0:px, 0:px][0] / px
    warp = _noise(px, 2.2, 3) * 3.0
    ripple = 0.5 + 0.5 * np.sin(2 * np.pi * (5 * v + warp))
    grain = _noise(px, 0.7, 4)
    shade = (0.92 + 0.05 * ripple + 0.1 * (grain - 0.5))[..., None]
    return np.repeat(shade, 3, 2).astype(np.float32), _normal(0.35 * ripple + 0.12 * grain, px / 22)


def turf(px):
    """Soft mottling and fine grain, grey: the soil between blades of a lawn the game paints one colour."""
    patch, grain = _noise(px, 1.8, 5), _noise(px, 0.6, 6)
    shade = (0.8 + 0.25 * patch + 0.25 * (grain - 0.5))[..., None]
    return np.repeat(shade, 3, 2).astype(np.float32), _normal(0.3 * patch + 0.2 * grain, px / 20)


def smooth(px):
    """No grain or relief: painted plastic and glass that only needs a shine."""
    return np.full((px, px, 3), 0.5, np.float32), np.dstack([np.full((px, px), 0.5, np.float32)] * 2 + [np.ones((px, px), np.float32)])


def painted_metal(px):
    """Cloudy worn paint with small scuffs and fine surface grain; neutral so each sheet keeps its colour."""
    patch, scuff, grain = _noise(px, 2.0, 81), _noise(px, 1.2, 82), _noise(px, 0.4, 83)
    # Soft patches remain visible at a distance, while the finer scuffs and shallow pitting read up close.
    worn = np.clip((scuff - 0.54) / 0.24, 0, 1)
    shade = np.clip(0.66 + 0.42 * patch + 0.14 * (grain - 0.5) - 0.15 * worn, 0.4, 1.0)
    height = 0.18 * patch + 0.22 * grain - 0.12 * worn
    return np.repeat(shade[..., None], 3, 2).astype(np.float32), _normal(height, px / 24)


def weathered_clay(px):
    """Broken, nearly horizontal layers with a fine matte grain."""
    y = np.arange(px)[:, None] / px
    patch = _noise(px, 2.2, 46)
    grain = _noise(px, 0.8, 47)
    seams = 0.5 + 0.5 * np.cos(2 * np.pi * (7 * y + 0.55 * patch))
    layers = (seams ** 5) * np.clip((patch - 0.24) * 2.1, 0, 1)
    shade = 0.76 + 0.14 * patch + 0.08 * grain - 0.16 * layers
    height = 0.26 * patch + 0.18 * grain - 0.16 * layers
    return np.repeat(shade[..., None], 3, 2).astype(np.float32), _normal(height, px / 30)


def tile(kind, px):
    return {"snow": snow, "sand": sand, "smooth": smooth, "turf": turf, "painted_metal": painted_metal,
            "weathered_clay": weathered_clay}[kind](px)
