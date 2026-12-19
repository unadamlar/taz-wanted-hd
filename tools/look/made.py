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
            "weathered_clay": weathered_clay, "city_glass": city_glass, "city_glass_warm": city_glass_warm,
            "city_energy": city_energy}[kind](px)


def city_glass(px=1024, warm=False, seed=7):
    """Curtain-wall facade tile: three glazed bays across, two floors up, dark metal mullions and spandrel bands,
    with mirror streaks and a scattering of lit office windows (warm or cool)."""
    rng = np.random.default_rng(seed)
    u = (np.arange(px, dtype=np.float32) + 0.5) / px
    v = (np.arange(px, dtype=np.float32) + 0.5) / px
    U, V = np.meshgrid(u, v)
    cols, rows = 3, 2
    cu, cv = U * cols, V * rows
    ci = np.floor(cu).astype(int) % cols
    ri = np.floor(cv).astype(int) % rows
    fu, fv = cu - np.floor(cu), cv - np.floor(cv)
    mull = (fu < 0.065) | (fu > 0.935) | (fv < 0.075) | (fv > 0.925)
    slab = fv < 0.225
    frame = mull | slab
    # pane interior coordinates 0..1
    pu = np.clip((fu - 0.065) / 0.87, 0, 1)
    pv = np.clip((fv - 0.225) / 0.70, 0, 1)
    fine = _noise(px, 0.7, seed + 1)
    cloud = _noise(px, 2.1, seed + 2)
    streak = np.clip(0.5 + 0.5 * np.sin((pu * 2.2 + pv * 1.1 + cloud * 0.6) * np.pi * 2), 0, 1)
    # mirror reflections on the glass: dark blue/teal with soft diagonal glints
    if warm:
        base = np.array((0.095, 0.095, 0.135), np.float32)
        glint = np.array((0.48, 0.38, 0.28), np.float32)
        lit = [(1.00, 0.74, 0.34), (1.00, 0.62, 0.22), (0.96, 0.82, 0.52), (0.72, 0.88, 1.00)]
    else:
        base = np.array((0.045, 0.105, 0.190), np.float32)
        glint = np.array((0.28, 0.50, 0.68), np.float32)
        lit = [(0.62, 0.88, 1.00), (0.48, 0.74, 0.98), (0.98, 0.82, 0.48), (1.00, 0.66, 0.30)]
    col = base[None, None, :] * (0.72 + 0.46 * streak[..., None]) + glint[None, None, :] * (0.10 + 0.18 * streak ** 2)[..., None]
    # pane bevel / inner shadow near frames
    edge = np.minimum(np.minimum(pu, 1 - pu), 0.55 * np.minimum(pv, 1 - pv))
    col *= (0.70 + 0.30 * np.clip(edge / 0.12, 0, 1))[..., None]
    # lit offices: each cell gets a deterministic look; some have blinds / mullions
    lit_cells = rng.random((rows, cols)) < (0.55 if warm else 0.46)
    for r in range(rows):
        for c in range(cols):
            if not lit_cells[r, c]:
                continue
            m = (ci == c) & (ri == r)
            kind = int(rng.integers(len(lit)))
            bright = float(rng.uniform(0.55, 1.05))
            ccol = np.array(lit[kind], np.float32) * bright
            local = np.broadcast_to(ccol, (px, px, 3)).copy()
            # soft interior gradient and horizontal blinds in some offices
            grad = 0.68 + 0.32 * (1 - pv) + 0.08 * np.sin(pu * np.pi)
            if rng.random() < 0.45:
                blinds = 0.78 + 0.22 * (0.5 + 0.5 * np.cos(pv * np.pi * 2 * 14))
                grad *= blinds
            local *= grad[..., None]
            # dark furniture / partition silhouette in some windows
            if rng.random() < 0.35:
                part = pu < rng.uniform(0.25, 0.55)
                local[part] *= 0.35
            if rng.random() < 0.25:
                sill = pv < rng.uniform(0.12, 0.3)
                local[sill] *= 0.6
            col = np.where(m[..., None], local, col)
    metal = np.array((0.105, 0.125, 0.17), np.float32) if not warm else np.array((0.14, 0.115, 0.085), np.float32)
    mcol = metal[None, None, :] * (0.72 + 0.42 * fine[..., None])
    # bright top edge on mullions and a darker spandrel line
    mcol = np.where((slab & (fv > 0.195))[..., None], mcol * 1.28, mcol)
    col = np.where(frame[..., None], mcol, col)
    col = np.clip(col, 0, 1).astype(np.float32)
    height = np.where(frame, 0.62, 0.48).astype(np.float32) + 0.04 * fine
    return col, _normal(height, 10.0)


def city_glass_warm(px=1024):
    return city_glass(px, warm=True, seed=19)


def city_energy(px=512):
    """Blue-white plasma streaks: dark electrical blue with branching bright veins and hot cores."""
    a = _noise(px, 1.8, 71)
    b = _noise(px, 0.9, 72)
    c = _noise(px, 2.5, 73)
    d = _noise(px, 1.2, 74)
    vein1 = np.clip(1.0 - np.abs(a - 0.5) / (0.025 + 0.07 * b), 0, 1) ** 2
    vein2 = np.clip(1.0 - np.abs(d - 0.5) / (0.035 + 0.09 * c), 0, 1) ** 2
    veins = np.clip(vein1 * 0.85 + vein2 * 0.55, 0, 1)
    glow = np.clip(0.30 + 0.55 * c + 0.25 * b, 0, 1)
    col = np.zeros((px, px, 3), np.float32)
    col += glow[..., None] * np.array((0.015, 0.075, 0.22), np.float32)
    col += veins[..., None] * np.array((0.22, 0.80, 1.00), np.float32)
    core = np.clip(veins * 1.35 - 0.35, 0, 1) ** 2
    col += core[..., None] * np.array((0.95, 1.00, 1.00), np.float32)
    col = np.clip(col, 0, 1).astype(np.float32)
    return col, _normal(0.6 * a + 0.4 * d, 18.0)
