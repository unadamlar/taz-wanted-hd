"""Remaster art for Taz's spin and the bits it throws: the tornado's ribbon (replaces resTex/spin), a soft dust cloud (replaces resTex/cloudgrey), a faceted rock chunk
(replaces resTex/crumb), and the flowers and leaves torn from plants in each original's colours (cartoon flowers with
four or five round petals; leaves rendered from the Remaster's 3D leaf model). Original procedural work. usage: python3 tools/look/sprites.py <out dir> [preview.png]"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import dds, props3d

TEX = os.path.join(os.path.dirname(__file__), '../../extracted/textures')

LIGHT = np.array([-0.45, -0.6, 0.66]); LIGHT /= np.linalg.norm(LIGHT)  # from the upper left, towards the viewer (y down)


def blur(a, n):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def fbm(n, rng, octaves=5):
    out = np.zeros((n, n)); amp = 1.0; tot = 0
    for o in range(octaves):
        k = 4 * 2 ** o
        g = rng.standard_normal((k + 1, k + 1))
        im = np.asarray(Image.fromarray(g.astype(np.float32)).resize((n, n), Image.BICUBIC))
        out += amp * im; tot += amp; amp *= 0.5
    return out / tot


def shade(h, scale):
    gy, gx = np.gradient(h * scale)
    nrm = np.dstack([-gx, -gy, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm


def gauss(a, sigma):
    n = a.shape[0]; f = np.fft.fftfreq(n)
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k))


def puff(n=512, seed=4):
    """A soft billowing dust cloud filling the card: round billows melted together, a lit top, a shaded underside, wispy edge."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    billows = [(0, 0.04, 0.56)]
    for i in range(8):  # a ring of billows round a big middle one, like the original's lobed outline
        a = 2 * np.pi * (i + 0.3) / 8 + rng.uniform(-0.15, 0.15); d = rng.uniform(0.5, 0.56)
        billows.append((d * np.cos(a), d * np.sin(a) * 0.82 + 0.05, rng.uniform(0.33, 0.4)))
    for i in range(5):
        a = rng.uniform(-np.pi, 0); d = rng.uniform(0.15, 0.35)  # bulges on the lit top
        billows.append((d * np.cos(a), d * np.sin(a) - 0.05, rng.uniform(0.3, 0.38)))
    hs = [r * np.sqrt(np.clip(1 - ((x - cx) ** 2 + (y - cy) ** 2) / (r * r), 0, 1)) for cx, cy, r in billows]
    h = np.log(sum(np.exp(30 * hk) for hk in hs)) / 30 - np.log(len(hs)) / 30  # a soft union: billows melt into each other
    h = gauss(np.clip(h, 0, None), 4)
    env = np.clip(h / h.max(), 0, 1)
    noise = fbm(n, rng)
    dens = env + 0.15 * noise * smooth(0.5, 0.05, env) * smooth(0.02, 0.2, gauss(env, 12))  # wisps only at the edge
    alpha = smooth(0.0, 0.6, dens) ** 0.6 * smooth(1.0, 0.9, np.maximum(np.abs(x), np.abs(y)))  # a wide feathered edge: stacked puffs blend into one cloud
    nrm = shade(h + 0.004 * gauss(noise, 2), n / 2 * 0.7)
    lam = nrm @ LIGHT
    v = 0.62 + 0.38 * np.clip(0.55 + 0.45 * lam, 0, 1) ** 1.5  # soft wrapped light: smoke scatters into its shadow side
    v *= 0.84 + 0.16 * smooth(0.95, -0.5, y)  # the underside in shadow
    v *= 1 - 0.18 * np.clip((gauss(h, 10) - h) * 25, 0, 1)  # the folds between billows
    g = np.clip(v * 1.04, 0, 1)
    rgb = np.dstack([g * 0.98, g * 0.99, g])
    return np.dstack([dds.to_srgb(rgb), alpha]).astype(np.float32)


def flower(petal_rgb, petals=5, n=512, size=0.7, seed=1, middle=(0.88, 0.62, 0.1)):
    """A cartoon flower seen from above: round petals overlapping round a domed middle, matte like a real petal (soft
    light, fine lines and grain along each petal, no shine), with a dark rim."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    x, y = x / size, y / size
    r = np.hypot(x, y); th = np.arctan2(y, x)
    h = np.full((n, n), -1.0); tint = np.ones((n, n)); vein = np.zeros((n, n)); lines = np.zeros((n, n))
    rot = rng.uniform(0, 2 * np.pi)
    for k in range(petals):
        a = rot + 2 * np.pi * k / petals + rng.uniform(-0.06, 0.06)
        u = x * np.cos(a) + y * np.sin(a); w = -x * np.sin(a) + y * np.cos(a)  # along and across the petal
        L = 1.0 * rng.uniform(0.94, 1.0)
        t = u / L
        W = (0.55 if petals <= 4 else 0.46) * (0.45 + 0.55 * np.clip(t, 0, 1))  # narrow foot, round wide tip
        inside = np.clip(1 - ((t - 0.55) / 0.45) ** 2 - (w / W) ** 2, 0, 1)
        tip = np.clip(1 - ((t - 0.55) / 0.45) ** 2, 0, 1)
        hk = np.where(inside > 0, 0.05 + 0.10 * np.sqrt(inside) * (0.4 + 0.6 * tip) + 0.06 * t + 0.002 * k, -1)  # cupped, rising to the tip
        top = hk > h
        h = np.where(top, hk, h); tint = np.where(top, 0.72 + 0.4 * np.clip(t, 0, 1), tint)
        vein = np.where(top, np.exp(-(w / 0.02) ** 2) * np.clip(t * 1.5, 0, 1) * (t < 0.8), vein)
        lines = np.where(top, (0.5 + 0.5 * np.cos(9 * np.pi * w / W)) ** 3 * np.clip(1.2 - t, 0, 1), lines)  # fine lines fanning out from the foot
    mask = (h > -1).astype(float)
    mid_r = 0.27
    dome = np.clip(1 - (r / mid_r) ** 2, 0, 1)
    bumps = np.clip(blur(rng.random((n, n)) > 0.985, 3) * 8, 0, 1)  # pollen dots
    hm = 0.2 + 0.05 * np.sqrt(dome) + 0.004 * bumps * dome
    inmid = dome > 0
    h = np.where(inmid, hm, h); mask = np.maximum(mask, inmid)
    hs = np.where(mask > 0, h, 0)
    hs = blur(hs, 1)
    nrm = shade(hs, n / 2 / size * 0.9)  # flatter than the shape: a balloon's strong shading reads as plastic
    light = 0.4 + 0.65 * np.clip(0.5 + 0.5 * (nrm @ LIGHT), 0, 1) ** 1.3
    grain = gauss(fbm(n, rng), 1)
    ao = np.clip(1 - 6 * np.maximum(blur(hs, 6) - hs, 0), 0.55, 1)  # under the petal on top
    base = np.where(inmid[..., None], np.asarray(middle) * (0.95 + 0.15 * dome[..., None]) * (1 - 0.3 * bumps[..., None]),
                    np.asarray(petal_rgb) * tint[..., None] * (1 - 0.18 * vein[..., None]) * (1 - 0.08 * lines[..., None]))
    base = base * (1 + 0.08 * grain[..., None])
    grey = base @ [0.3, 0.59, 0.11]
    base = 0.8 * (0.85 * base + 0.15 * grey[..., None])  # toned down from the original card's full brightness
    ring = np.exp(-((r - mid_r) / 0.025) ** 2)[..., None]
    rgb = base * light[..., None] * ao[..., None] * (1 - 0.2 * ring)
    soft = blur(mask, 2)
    rgb *= (0.45 + 0.55 * smooth(0.5, 0.85, blur(mask, 3)))[..., None]  # dark rim
    al = smooth(0.35, 0.65, soft)
    return np.dstack([dds.to_srgb(np.clip(rgb, 0, 1)), al]).astype(np.float32)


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


def streak(n=256, seed=7):
    """The tornado's ribbon (replaces resTex/spin; the game tints it brown, white or black and fades its ends): a soft
    brush stroke of fine wind lines along its length, fuller than the original's thin ramp, tapering to a point at both ends."""
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[0:n, 0:n] / n
    t = np.abs(v * 2 - 1)
    lines = np.zeros((n, n))
    for k, amp in ((9, 0.5), (23, 0.3), (61, 0.2)):  # wind lines: bands across the width that drift and swell along the length
        g = np.asarray(Image.fromarray(rng.random((k, 1)).astype(np.float32)).resize((1, n), Image.BICUBIC))
        ph = np.asarray(Image.fromarray(rng.uniform(0, 2 * np.pi, (k, 1)).astype(np.float32)).resize((1, n), Image.BICUBIC))
        lines += amp * np.clip(g + 0.25 * np.sin(2 * np.pi * u + ph), 0, 1)
    wide = np.sin(np.pi * u) ** 0.4  # one card is one whole ribbon: it swells in the middle and runs out to a point
    alpha = smooth(1.0, 0.25, t / np.maximum(wide, 1e-3)) * (0.7 + 0.3 * smooth(0.25, 0.75, lines))
    g = (0.76 + 0.18 * smooth(0.3, 0.8, lines)) * (1.04 - 0.12 * v)  # matte: lighter along the top
    return np.dstack([g, g, g, alpha]).astype(np.float32)


def paint(name):
    """The original card's main colour (linear): the brighter half of its opaque, not yellow texels (not the outline),
    brightened like export.py's flowers."""
    path = next(os.path.join(r, f) for r, _, fs in os.walk(TEX) for f in fs if f.lower() == name + '.png')
    a = np.asarray(Image.open(path).convert('RGBA'), float) / 255
    c = a[a[..., 3] > 0.5][:, :3]
    c = c[~((np.minimum(c[:, 0], c[:, 1]) > 2.5 * c[:, 2]) & (c[:, 1] > 0.55 * c[:, 0]))]
    lum = c @ [0.3, 0.59, 0.11]
    c = dds.to_linear(np.median(c[lum >= np.median(lum)], 0))
    return np.clip(c * min(1.5, 1 / max(c.max(), 1e-3)), 0, 1)


def render(P, N, C, tilt, yaw=0.0, n=256, ss=2):
    """A lit, outlined sprite of a triangle soup seen from above at tilt degrees, z-buffered."""
    cy, sy = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    Y = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    a = np.radians(tilt)
    cam = np.array([[1, 0, 0], [0, -np.cos(a), np.sin(a)], [0, np.sin(a), np.cos(a)]])  # screen x right, y down, z to viewer
    M = cam @ Y
    p, nr = P @ M.T, N @ M.T
    lo, hi = p.min(0), p.max(0); s = 0.9 * n * ss / (hi - lo)[:2].max()
    xy = (p[:, :2] - (lo + hi)[:2] / 2) * s + n * ss / 2
    m = n * ss
    h = LIGHT + [0, 0, 1]; h /= np.linalg.norm(h)
    z = np.full((m, m), -1e9); rgb = np.zeros((m, m, 3)); cov = np.zeros((m, m))
    T = len(p) // 3
    for t in range(T):
        v = xy[3 * t:3 * t + 3]; d = p[3 * t:3 * t + 3, 2]
        x0, y0 = np.floor(v.min(0)).astype(int).clip(0, m - 1); x1, y1 = np.ceil(v.max(0)).astype(int).clip(0, m - 1)
        gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
        e = (v[1, 0] - v[0, 0]) * (v[2, 1] - v[0, 1]) - (v[2, 0] - v[0, 0]) * (v[1, 1] - v[0, 1])
        if abs(e) < 1e-9: continue
        w1 = ((gx - v[0, 0]) * (v[2, 1] - v[0, 1]) - (v[2, 0] - v[0, 0]) * (gy - v[0, 1])) / e
        w2 = ((v[1, 0] - v[0, 0]) * (gy - v[0, 1]) - (gx - v[0, 0]) * (v[1, 1] - v[0, 1])) / e
        w0 = 1 - w1 - w2
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any(): continue
        W = np.stack([w0, w1, w2], -1)
        zz = W @ d
        win = inside & (zz > z[y0:y1 + 1, x0:x1 + 1])
        if not win.any(): continue
        nn = W[win] @ nr[3 * t:3 * t + 3]; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        nn *= np.where(nn[:, 2:] < 0, -1, 1)  # both sides of a petal lit as seen
        lam = np.clip(nn @ LIGHT, 0, 1)
        col = (W[win] @ C[3 * t:3 * t + 3]) * (0.34 + 0.76 * lam)[:, None] + 0.22 * np.clip(nn @ h, 0, 1)[:, None] ** 24
        z[y0:y1 + 1, x0:x1 + 1][win] = zz[win]
        rgb[y0:y1 + 1, x0:x1 + 1][win] = col
        cov[y0:y1 + 1, x0:x1 + 1][win] = 1
    fill = blur(rgb * cov[..., None], 3 * ss) / np.maximum(blur(cov, 3 * ss), 1e-6)[..., None]
    rgb = np.where(cov[..., None] > 0, rgb, fill)
    cov = np.clip((blur(cov, 3 * ss) - 0.5) * 4 + 0.5, 0, 1)  # the polygon corners of the silhouette rounded off
    rgb = rgb * (0.45 + 0.55 * np.clip((blur(cov, ss) - 0.5) * 3, 0, 1) ** 0.5)[..., None]  # a thin dark rim keeps the shape readable when small
    rgb = (rgb * cov[..., None]).reshape(n, ss, n, ss, 3).mean((1, 3)); al = cov.reshape(n, ss, n, ss).mean((1, 3))
    rgb = rgb / np.maximum(al[..., None], 1e-6)
    return np.dstack([dds.to_srgb(rgb), al]).astype(np.float32)


FLOWERS = {'flowerblue': 4, 'flowerpink': 4, 'fblu': 5, 'fred': 5, 'fpurp': 5, 'fgre': 5}  # petals: the hub's flowers had four
LEAVES = ('leafgreen', 'leafblue', 'leafpurple', 'leafred', 'leaftree')


def half(im):
    """512 to 256, averaging colour by coverage."""
    n = im.shape[0] // 2
    a = im[..., 3:]; c = (im[..., :3] * a).reshape(n, 2, n, 2, 3).mean((1, 3)); a = a.reshape(n, 2, n, 2, 1).mean((1, 3))
    return np.dstack([c / np.maximum(a, 1e-6), a]).astype(np.float32)


def leaf_sprite(name):
    P, N, C = props3d.leaf(np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 1.0, 0.55, paint(name), droop=0.15)
    return render(P, N, C, tilt=70, yaw=40)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    imgs = {"cloudgrey": half(puff()), "crumb": crumb(), "spin": streak()}
    imgs.update({k: half(flower(paint(k), p)) for k, p in FLOWERS.items()}); imgs.update({k: leaf_sprite(k) for k in LEAVES})
    for name, im in imgs.items():
        dds.write_dxt(os.path.join(out, name + ".dds"), dds.mips(im) if name in ("cloudgrey", "spin") else dds.mips(im, cut=0.5), b"DXT5")
    if len(sys.argv) > 2:
        from PIL import Image
        row = []
        for im in imgs.values():
            im = np.array(Image.fromarray((im * 255).astype(np.uint8)).resize((256, 256)))
            bg = np.array([90, 140, 100])
            row.append((im[..., :3] * (im[..., 3:] / 255) + bg * (1 - im[..., 3:] / 255)).astype(np.uint8))
        Image.fromarray(np.hstack(row)).save(sys.argv[2])
