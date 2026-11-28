"""Remaster art for the bits Taz's spin throws: a lit dust puff (replaces resTex/cloudgrey), a faceted rock chunk
(replaces resTex/crumb), and the flowers and leaves torn from plants, rendered from the same 3D models as the Remaster's
flower beds in each original's colours. Original procedural work. usage: python3 tools/look/sprites.py <out dir> [preview.png]"""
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


FLOWERS = {'flowerblue': 6, 'flowerpink': 6, 'fblu': 9, 'fred': 9, 'fpurp': 9, 'fgre': 9}  # petals: the hub's broad four-petal flowers get fewer
LEAVES = ('leafgreen', 'leafblue', 'leafpurple', 'leafred', 'leaftree')
MIDDLE = np.array((0.95, 0.72, 0.12))


def flower_sprite(name):
    P, N, C = props3d.flower(np.zeros(3), 1.0, paint(name), MIDDLE, np.random.default_rng(5), petals=FLOWERS[name],
                             rings=1 if FLOWERS[name] < 9 else 2)
    return render(P, N, C, tilt=62, yaw=10)


def leaf_sprite(name):
    P, N, C = props3d.leaf(np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 1.0, 0.55, paint(name), droop=0.15)
    return render(P, N, C, tilt=70, yaw=40)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    imgs = {"cloudgrey": puff(), "crumb": crumb()}
    imgs.update({k: flower_sprite(k) for k in FLOWERS}); imgs.update({k: leaf_sprite(k) for k in LEAVES})
    for name, im in imgs.items():
        dds.write_dxt(os.path.join(out, name + ".dds"), dds.mips(im) if name == "cloudgrey" else dds.mips(im, cut=0.5), b"DXT5")
    if len(sys.argv) > 2:
        from PIL import Image
        row = []
        for im in imgs.values():
            im = np.array(Image.fromarray((im * 255).astype(np.uint8)).resize((256, 256)))
            bg = np.array([90, 140, 100])
            row.append((im[..., :3] * (im[..., 3:] / 255) + bg * (1 - im[..., 3:] / 255)).astype(np.uint8))
        Image.fromarray(np.hstack(row)).save(sys.argv[2])
