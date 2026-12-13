"""Terrain transitions traced from the game's paint, with the sharp teeth softened in UV space."""
import numpy as np


def smoothstep(a, b, values):
    t = np.clip((values - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(values, sigmas, wraps):
    for axis, sigma in enumerate(sigmas):
        radius = max(int(np.ceil(sigma * 3)), 1)
        offsets = np.arange(-radius, radius + 1)
        weights = np.exp(-0.5 * (offsets / sigma) ** 2)
        weights /= weights.sum()
        rows = np.moveaxis(values, axis, 0)
        pad = [(radius, radius)] + [(0, 0)] * (rows.ndim - 1)
        source = np.pad(rows, pad, mode="wrap" if wraps[axis] else "edge")
        rows = sum(weight * source[i:i + len(rows)] for i, weight in enumerate(weights))
        values = np.moveaxis(rows, 0, axis)
    return values


def painted_mask(rgb, kind):
    red, green, blue = np.moveaxis(rgb, -1, 0)
    if kind == "grass":
        return smoothstep(0.04, 0.17, green - np.maximum(red, blue))
    if kind == "snow":
        return smoothstep(0.66, 0.85, np.minimum(np.minimum(red, green), blue))
    return smoothstep(0.56, 0.73, green / np.maximum(red, 0.06)) * smoothstep(0.51, 0.68, green) * (1 - smoothstep(0.03, 0.13, blue - green))


def repaint(rgba, kind):
    """Return paint and the softened mask. Paint far from the boundary keeps its source detail."""
    h, w = rgba.shape[:2]
    # The filter acts on broad colour shapes. Bound its work on large upscaled source art.
    stride = max(1, max(h, w) // 256)
    rgba = rgba[::stride, ::stride].copy()
    h, w = rgba.shape[:2]
    rgb = rgba[..., :3]
    mask = painted_mask(rgb, kind) * (rgba[..., 3] > 0.5)
    if (mask > 0.95).mean() < 0.025 or (mask < 0.05).mean() < 0.025:
        return None
    wraps = (np.abs(mask[0] - mask[-1]).mean() < 0.17, np.abs(mask[:, 0] - mask[:, -1]).mean() < 0.17)
    sigmas = (max(1.4, h * 0.068), max(1.4, w * 0.073))
    field = blur(mask, sigmas, wraps)
    cover = smoothstep(0.42, 0.58, field)

    if kind == "cap":
        # Continue the existing red strata up through the area previously occupied by the painted yellow teeth.
        # Each column samples its own rock colour to keep the vertical creases.
        # The dark triangles under the yellow paint belong to the old painted silhouette too.
        # A level sample below that band keeps the red stripes without copying those shadows.
        paint_depth = max(int(h * 0.41), 1)
        rock = rgb[np.maximum(np.arange(h), paint_depth)]
        rock = rock * (1 - 0.12 * smoothstep(0.06, 0.40, field))[..., None]
        cap = (mask > 0.93) & (np.arange(h)[:, None] < h * 0.18)
        cap_colour = np.median(rgb[cap] if cap.any() else rgb[mask > 0.93], axis=0)
        rgba[..., :3] = rock * (1 - cover[..., None]) + cap_colour * cover[..., None]
        return rgba, field, cap_colour

    wide_sigmas = tuple(v * 1.55 for v in sigmas)
    wide = blur(mask, wide_sigmas, wraps)

    def extend(core):
        weights = blur(core, wide_sigmas, wraps)
        sample = blur(rgb * core[..., None], wide_sigmas, wraps) / np.maximum(weights[..., None], 1e-7)
        fallback = np.median(rgb[core], axis=0)
        return np.where(weights[..., None] > 0.007, sample, fallback)

    # A narrow band between the materials uses colours from the actual grass, soil, snow or path on its own side.
    # The painted outline inside the band is removed with the zigzags.
    near = smoothstep(0.003, 0.08, wide) * (1 - smoothstep(0.92, 0.997, wide))
    base_core, top_core = (mask < 0.05) & (wide < 0.13), (mask > 0.95) & (wide > 0.87)
    base = extend(base_core if base_core.any() else mask < 0.05)
    top = extend(top_core if top_core.any() else mask > 0.95)
    new = base * (1 - cover[..., None]) + top * cover[..., None]
    rgba[..., :3] = rgb * (1 - near[..., None]) + new * near[..., None]
    return rgba, field, None


def sample(field, uv, repeat):
    """Bilinear samples in the game's top-down UV coordinates."""
    h, w = field.shape
    coord = uv * (w, h) - 0.5
    ix, iy = np.floor(coord).astype(int).T
    dx, dy = (coord - np.floor(coord)).T
    ix0, ix1 = (ix % w, (ix + 1) % w) if repeat[0] else (ix.clip(0, w - 1), (ix + 1).clip(0, w - 1))
    iy0, iy1 = (iy % h, (iy + 1) % h) if repeat[1] else (iy.clip(0, h - 1), (iy + 1).clip(0, h - 1))
    return (1 - dy) * ((1 - dx) * field[iy0, ix0] + dx * field[iy0, ix1]) + dy * ((1 - dx) * field[iy1, ix0] + dx * field[iy1, ix1])


def clip_at(triangles, threshold, above=True):
    """Clip triangles to a scalar in the last vertex column, keeping position and UV interpolants."""
    keep = triangles[..., -1] >= threshold if above else triangles[..., -1] <= threshold
    counts = keep.sum(1)
    parts = [triangles[counts == 3]]

    def cut(a, b):
        t = (threshold - a[:, -1]) / (b[:, -1] - a[:, -1])
        return a + (b - a) * t[:, None]

    for i in range(3):
        order = np.roll(np.arange(3), -i)
        a, b, c = triangles[(counts == 1) & keep[:, i]][:, order].transpose(1, 0, 2)
        parts.append(np.stack([a, cut(a, b), cut(a, c)], axis=1))
        a, b, c = triangles[(counts == 2) & ~keep[:, i]][:, order].transpose(1, 0, 2)
        first = cut(a, b)
        parts.append(np.stack([first, b, c], axis=1))
        parts.append(np.stack([first, c, cut(a, c)], axis=1))
    return np.concatenate(parts)


def relief(faces, field, kind, repeat):
    """Shallow rounded snow rims and sand caps on the captured terrain, with the source planes underneath."""
    # Subdivide the source faces in game units. Clip the new triangles along the softly traced material boundary.
    if kind == "snow":
        lo, hi = 0.68, 0.988
        def height(uv, f):
            return 0.9 + 16 * smoothstep(lo, 0.84, f) * (1 - smoothstep(0.87, hi, f))
    else:
        lo, hi = 0.60, 1.0
        def height(uv, f):
            return 1.5 + 46 * smoothstep(lo, 0.92, f) * smoothstep(0, 0.13, uv[:, 1])

    parts = []
    eps = np.array([0.5 / field.shape[1], 0.5 / field.shape[0]])
    for p, uv in faces:
        p, uv = np.asarray(p), np.asarray(uv)
        normal = -np.cross(p[1] - p[0], p[2] - p[0])
        length = np.linalg.norm(normal)
        if length < 1e-5:
            continue
        normal /= length
        if (kind == "snow" and normal[1] < 0.52) or (kind == "cap" and abs(normal[1]) > 0.55):
            continue
        uv_frame = np.c_[uv, np.ones(3)]
        if abs(np.linalg.det(uv_frame)) < 1e-8:
            continue
        tangent, bitangent, _ = np.linalg.solve(uv_frame, p)
        stretch = np.linalg.norm(p - np.roll(p, 1, axis=0), axis=1).max()
        divisions = max(3, min(48, int(np.ceil(stretch / (45 if kind == "snow" else 32)))))
        i, j = np.mgrid[:divisions+1, :divisions+1]
        valid = i + j <= divisions
        ij = np.stack([i[valid], j[valid]], axis=1)
        index = np.full(valid.shape, -1, dtype=int)
        index[valid] = np.arange(len(ij))
        t = ij / divisions
        q = p[0] + t @ (p[1:] - p[0])
        tex = uv[0] + t @ (uv[1:] - uv[0])
        f = sample(field, tex, repeat)
        lower = (i + j < divisions)
        upper = (i + j < divisions - 1)
        tris = np.concatenate([np.stack([index[i[lower], j[lower]], index[i[lower]+1, j[lower]], index[i[lower], j[lower]+1]], 1),
                               np.stack([index[i[upper]+1, j[upper]], index[i[upper]+1, j[upper]+1], index[i[upper], j[upper]+1]], 1)])
        bounds = f[tris]
        tris = tris[(bounds.max(1) > lo) & (bounds.min(1) <= hi)]
        if not len(tris):
            continue
        clipped = clip_at(np.c_[q, tex, f][tris], lo)
        if kind == "snow":
            clipped = clip_at(clipped, hi, above=False)
        # Smooth normals from the gradient of the same height profile that lifts the edge.
        points = clipped.reshape(-1, 6)
        uvs = points[:, 3:5]
        pts = points[:, :3] + height(uvs, points[:, 5])[:, None] * normal
        duv = np.diag(eps)
        slopes = [(height(uvs + d, sample(field, uvs + d, repeat)) - height(uvs - d, sample(field, uvs - d, repeat))) / (2 * e)
                  for d, e in zip(duv, eps)]
        ns = np.cross(tangent + slopes[0][:, None] * normal, bitangent + slopes[1][:, None] * normal)
        ns *= np.sign(ns @ normal)[:, None]
        ns /= np.maximum(np.linalg.norm(ns, axis=1, keepdims=True), 1e-9)
        valid = np.linalg.norm(np.cross(pts[1::3]-pts[::3], pts[2::3]-pts[::3]), axis=1) > 1e-5
        valid = np.repeat(valid, 3)
        parts.append((pts[valid], ns[valid]))
    return tuple(np.concatenate(items) for items in zip(*parts)) if parts else None


def hedge_paint():
    """One painted strip for the length of the snow bank."""
    y, x = np.mgrid[:256, :1024]
    # Two overlapping rows of broad, irregular lobes leave the middle open.
    paint = np.full(x.shape, 0.81)
    for row, value in ((84, 0.92), (174, 0.68)):
        border = row + 14 * np.sin(x / 53) + 10 * np.cos(x / 21) + 5 * np.sin(x / 9)
        mask = smoothstep(-3, 3, (border - y) if row == 84 else (y - border))
        paint += (value - paint) * mask

    # Paired brush strokes, each with a curved spine and pointed ends.
    for cx, cy, tilt, size in [(111, 121, -0.5, 23), (295, 148, 0.4, 17), (461, 107, -0.3, 24),
                               (685, 141, 0.6, 21), (843, 113, -0.6, 16), (958, 165, 0.2, 20)]:
        for side, length in ((-1, size), (1, size * 0.74)):
            angle = tilt + side * 0.72
            u = ((x - cx) * np.sin(angle) - (y - cy) * np.cos(angle)) / length
            v = ((x - cx) * np.cos(angle) + (y - cy) * np.sin(angle)) / length
            arc = u * (1 - u)
            mask = smoothstep(0, 0.06, arc * 0.8 - abs(v + side * arc * 0.42))
            paint += (0.97 - paint) * mask
    return np.repeat(paint[..., None], 3, axis=2).astype(np.float32)
