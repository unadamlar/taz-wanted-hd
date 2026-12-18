"""Real 3D stand-ins for the game's flat painted cards, built where a card stands. Game space: y up, game units.
Each builder returns triangle corners: positions (n, 3), normals (n, 3), linear colours (n, 3)."""
import numpy as np


def footprint(W):
    """Base point, height and radius of a card's painted silhouette (points in game space)."""
    lo, hi = W[:, 1].min(), W[:, 1].max()
    low = W[W[:, 1] < lo + 0.2 * max(hi - lo, 1e-6)]
    base = np.array([low[:, 0].mean(), lo, low[:, 2].mean()])
    r = np.hypot(W[:, 0] - base[0], W[:, 2] - base[2]).max()
    return base, hi - lo, r


def _tube(path, radius, sides=6):
    """Round tube along a path: corners and normals."""
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.where(np.abs(t[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]])
    s = np.cross(t, ref); s /= np.linalg.norm(s, axis=1, keepdims=True)
    u = np.cross(s, t)
    a = np.linspace(0, 2 * np.pi, sides + 1)[:-1]
    spoke = np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * u[:, None]
    ring = path[:, None] + radius[:, None, None] * spoke
    I, J = np.mgrid[:len(path) - 1, :sides]
    K = (J + 1) % sides
    corner = ((I, J), (I + 1, J), (I + 1, K), (I, J), (I + 1, K), (I, K))
    return np.stack([ring[i, j] for i, j in corner], 2).reshape(-1, 3), np.stack([spoke[i, j] for i, j in corner], 2).reshape(-1, 3)


def _blade(root, d, side, length, width, droop, curl, steps=7, round_tip=0.7):
    """A curved leaf or petal: a strip from root along d, bending down, folded along its midrib. Both sides.
    round_tip under 0.5 gives a broad rounded petal, 0.7 a pointed leaf."""
    up = np.array([0, 1.0, 0])
    t = np.linspace(0, 1, steps)
    spine = root + np.outer(t * length, d) - np.outer(droop * length * t ** 2, up)
    if round_tip < 0.5:  # an ellipse is round at its tip
        w = width * np.sqrt(np.clip(4 * t * (1 - t), 0, 1)) ** 0.6 * (0.55 + 0.45 * t)
    else:
        w = width * np.sin(np.pi * np.minimum(t * 1.08, 1)) ** round_tip
    n = np.cross(d, side); n = n / np.linalg.norm(n) * np.sign(n @ up or 1)
    left, right = spine + w[:, None] * side + curl * w[:, None] * n, spine - w[:, None] * side + curl * w[:, None] * n
    P, N = [], []
    for i in range(steps - 1):
        for tri in ((spine[i], left[i], left[i + 1]), (spine[i], left[i + 1], spine[i + 1]),
                    (spine[i], spine[i + 1], right[i + 1]), (spine[i], right[i + 1], right[i])):
            q = np.array(tri)
            f = np.cross(q[1] - q[0], q[2] - q[0]); f /= max(np.linalg.norm(f), 1e-9)
            f = f if f @ up >= 0 else -f
            P += [q, q[::-1]]; N += [np.tile(f, (3, 1)), np.tile(-f, (3, 1))]
    return np.concatenate(P), np.concatenate(N)


def board(art_p, axes, depth, colour=(0.33, 0.2, 0.11)):
    """A wooden board through a sign's art plane, a little larger than the art, thinner than the art slab so the
    painted faces stay on top on both sides."""
    c = art_p.mean(0)
    h, v = axes  # the texture's own u and v on the card
    n = np.cross(h, v); n /= np.linalg.norm(n)
    v = np.cross(n, h)
    x, y = (art_p - c) @ h, (art_p - c) @ v
    hw, hh = (x.max() - x.min()) / 2 * 1.07, (y.max() - y.min()) / 2 * 1.09
    c = c + h * (x.max() + x.min()) / 2 + v * (y.max() + y.min()) / 2
    P, N = [], []
    corners = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
    for axis in range(3):
        for sgn in (-1, 1):
            q = corners[corners[:, axis] == sgn][[0, 1, 3, 2]]
            w = c + np.outer(q[:, 0] * hw, h) + np.outer(q[:, 1] * hh, v) + np.outer(q[:, 2] * depth, n)
            f = [h, v, n][axis] * sgn
            for tri in ((0, 1, 2), (0, 2, 3)):
                P.append(w[list(tri)]); N.append(np.tile(f, (3, 1)))
    P, N = np.concatenate(P), np.concatenate(N)
    return P, N, np.tile(np.asarray(colour, float), (len(P), 1))

def _faces(P, N, C):
    return np.concatenate(P), np.concatenate(N), np.concatenate(C)


def _sheet(grid, colours, wrap=False):
    """Triangles of a (rows, cols, 3) point grid with per-point colours; normals from the faces, smoothed per point.
    wrap: the grid closes round (last column = first) and a row shrunk to a point is a pole, both smooth."""
    r, c = grid.shape[:2]
    colours = np.broadcast_to(colours, grid.shape)
    I, J = np.mgrid[:r - 1, :c - 1]
    tri = [((I, J), (I + 1, J), (I + 1, J + 1)), ((I, J), (I + 1, J + 1), (I, J + 1))]
    vn = np.zeros_like(grid)
    for t in tri:
        a, b, d = (grid[i, j] for i, j in t)
        f = np.cross(b - a, d - a)
        for i, j in t:
            np.add.at(vn, (i, j), f)
    if wrap:
        vn[:, 0] = vn[:, -1] = vn[:, 0] + vn[:, -1]
        pole = np.ptp(grid, axis=1).max(1) < 1e-9
        vn[pole] = vn[pole].sum(1, keepdims=True)
    vn /= np.maximum(np.linalg.norm(vn, axis=2, keepdims=True), 1e-12)
    P = np.concatenate([np.stack([grid[i, j] for i, j in t], 2).reshape(-1, 3) for t in tri])
    N = np.concatenate([np.stack([vn[i, j] for i, j in t], 2).reshape(-1, 3) for t in tri])
    C = np.concatenate([np.stack([colours[i, j] for i, j in t], 2).reshape(-1, 3) for t in tri])
    return P, N, C


def leaf(root, axis, side, length, width, colour, droop=0.25, cup=0.18, steps=9):
    """A modelled leaf: an oval blade with a raised midrib and a real thickness, cupped and drooping to its tip.
    axis points from stalk to tip, side across; both in the leaf's plane."""
    up = np.cross(side, axis); up = up / np.linalg.norm(up) * (1 if np.cross(side, axis)[1] >= 0 else -1)
    t = np.linspace(0, 1, steps)[:, None]
    across = np.linspace(-1, 1, 7)[None, :]
    half = width / 2 * np.sin(np.pi * np.clip(t * 0.96 + 0.04, 0, 1)) ** 0.75
    spine = root + t * length * axis - (droop * length * t ** 2) * up
    lift = cup * half * across ** 2 + 0.04 * width * (1 - np.abs(across)) ** 6  # cupped, with a ridge along the midrib
    top = spine[:, None] + (half * across)[..., None] * side + lift[..., None] * up
    thick = 0.035 * width * (1 - 0.7 * t) * (1 - across ** 2)
    bot = top - thick[..., None] * up
    base = np.asarray(colour, float)
    shade = 0.82 + 0.18 * np.abs(across) ** 0.5  # the midrib a little lighter
    ctop = np.clip(base[None, None] * shade[..., None] + (1 - np.abs(across)[..., None]) ** 8 * 0.18, 0, 1)
    cbot = np.clip(base * 1.12 + 0.04, 0, 1) * np.ones_like(bot)
    P1, N1, C1 = _sheet(top, ctop)
    P2, N2, C2 = _sheet(bot[:, ::-1], cbot)
    edge = np.stack([top[:, 0], bot[:, 0]], 1), np.stack([bot[:, -1], top[:, -1]], 1)
    parts = [(P1, N1, C1), (P2, N2, C2)] + [_sheet(e, np.tile(base * 0.8, e.shape[:2] + (1,))) for e in edge]
    return _faces(*zip(*parts))


def flower(centre, radius, petal, middle, rng, petals=9, rings=2, cheap=False, round_=False):
    """A modelled flower: a cup of shaped petals (narrow at the base, round at the tip, curving up), a domed centre
    and short stamens. cheap: fewer petals and points and no stamens, for beds of many flowers (a quarter of the
    triangles). round_: a cartoon flower of five broad petals with round tips in toned-down colour (user, 2026-11-28:
    nine pointed petals read as a star); without it the petals come to points, as on the spiky plants."""
    if round_:
        petals, rings = 5, 1
        p_ = np.asarray(petal, float)
        petal = 0.8 * (0.85 * p_ + 0.15 * (p_ @ [0.3, 0.59, 0.11]))
    if cheap:
        petals = min(petals, 7)
    up = np.array([0, 1.0, 0])
    petal, middle = np.asarray(petal, float), np.asarray(middle, float)
    parts = []
    for ring, (n_, lift, length) in enumerate(((petals, 0.12, 1.0), (petals - 3, 0.45, 0.7))[:rings]):
        for k in range(n_):
            a = 2 * np.pi * (k + 0.5 * ring) / n_ + rng.uniform(-0.12, 0.12)
            d = np.array([np.cos(a), lift, np.sin(a)]); d /= np.linalg.norm(d)
            side = np.cross(d, up); side /= np.linalg.norm(side)
            t = np.linspace(0, 1, (6 if cheap else 9) if round_ else (4 if cheap else 6))[:, None]
            across = np.linspace(-1, 1, (4 if cheap else 5) if round_ else (3 if cheap else 4))[None, :]
            if round_:  # an oval past a narrow foot: the tip closes in a round curve, so most points go near it
                t = np.sin(t * np.pi / 2)
                half = radius * 0.37 * (0.4 + 0.6 * t) * np.sqrt(np.clip(1 - ((t - 0.55) / 0.45) ** 2, 0, 1)) + radius * 0.04 * (1 - t)
            else:
                half = radius * 0.4 * np.sqrt(np.clip(np.sin(np.pi * (0.12 + 0.88 * t)), 0, 1)) * (0.3 + 0.7 * t) ** 0.6  # narrow foot, broad round tip
            normal = np.cross(side, d); normal *= np.sign(normal[1] or 1)
            spine = centre + t * radius * length * d + (0.12 * radius * t ** 2) * up
            g = spine[:, None] + (half * across)[..., None] * side + (0.12 * half * across ** 2)[..., None] * normal
            col = np.clip(petal * (0.82 + 0.25 * t[..., None]) * (1.0 if ring == 0 else 0.9), 0, 1) * np.ones(g.shape)
            for sheet in (g, g[:, ::-1] - normal * radius * 0.01):
                parts.append(_sheet(sheet, col))
    th = np.linspace(0, np.pi / 2, 3 if cheap else 5)[:, None]; ph = np.linspace(0, 2 * np.pi, 9 if cheap else 13)[None, :]
    dome = centre + radius * (0.24 if round_ else 0.34) * np.stack([np.cos(th) * np.cos(ph), 0.8 * np.sin(th) * np.ones_like(ph) + 0.15, np.cos(th) * np.sin(ph)], -1)
    dcol = np.clip(middle * (0.75 + 0.35 * np.sin(th))[..., None] * np.ones(dome.shape), 0, 1)
    parts.append(_sheet(dome, dcol))
    for k in range(0 if cheap else 6):  # stamens
        a = 2 * np.pi * k / 6
        d = np.array([np.cos(a) * 0.5, 1.0, np.sin(a) * 0.5]); d /= np.linalg.norm(d)
        p, n = _tube(np.array([centre + up * radius * 0.1, centre + up * radius * 0.1 + d * radius * 0.3]), np.array([radius * 0.025, radius * 0.02]), 4)
        parts.append((p, n, np.tile(np.clip(middle * 1.1, 0, 1), (len(p), 1))))
    return _faces(*zip(*parts))


def disc(centre, radius, normal, thick, colour=(0.62, 0.64, 0.68), sides=32):
    """A metal disc: front and back faces and a rim."""
    n = normal / np.linalg.norm(normal)
    h = np.cross(n, [0, 1.0, 0]); h = h / np.linalg.norm(h) if np.linalg.norm(h) > 1e-6 else np.array([1.0, 0, 0])
    v = np.cross(n, h)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    ring = centre + radius * (np.cos(a)[:, None] * h + np.sin(a)[:, None] * v)
    P, N = [], []
    for s in (1, -1):
        f, c = ring + s * thick * n, centre + s * thick * n
        for i in range(sides):
            tri = np.array([c, f[i], f[i + 1]]) if s > 0 else np.array([c, f[i + 1], f[i]])
            P.append(tri); N.append(np.tile(s * n, (3, 1)))
    for i in range(sides):
        q = np.array([ring[i] + thick * n, ring[i] - thick * n, ring[i + 1] - thick * n, ring[i + 1] + thick * n])
        out = (ring[i] + ring[i + 1]) / 2 - centre; out /= np.linalg.norm(out)
        P += [q[[0, 1, 2]], q[[0, 2, 3]]]; N += [np.tile(out, (3, 1))] * 2
    P, N = np.concatenate(P), np.concatenate(N)
    return P, N, np.tile(np.asarray(colour, float), (len(P), 1))


def plank(path, half_w, half_d, normal=(0, 0, 1.0)):
    """A sawn board along a path: flat faces, half_w across in the plane normal to `normal`, half_d deep, ends capped.
    Both windings, so it shows from either side under any material."""
    z = np.asarray(normal, float)
    t = np.gradient(path, axis=0)
    s = np.cross(z, t); s /= np.linalg.norm(s, axis=1, keepdims=True)
    ring = np.stack([path + a * half_w * s + d * half_d * z for a, d in ((1, 1), (-1, 1), (-1, -1), (1, -1))], 1)
    face = np.stack([np.broadcast_to(z, s.shape), -s, -np.broadcast_to(z, s.shape), s], 1)
    P, N = [], []
    for i in range(len(path) - 1):
        for j in range(4):
            k = (j + 1) % 4
            P += [ring[[i, i + 1, i + 1], [j, j, k]], ring[[i, i + 1, i], [j, k, k]]]
            N += [face[[i, i + 1, i + 1], [j, j, j]]] * 2
    for i, sg in ((0, -1), (-1, 1)):
        cap = np.tile(sg * t[i] / np.linalg.norm(t[i]), (3, 1))
        P += [ring[i, [0, 1, 2]], ring[i, [0, 2, 3]]]; N += [cap, cap]
    P, N = np.concatenate(P), np.concatenate(N)
    return np.r_[P, P.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)], np.r_[N, N]


def pole(top, bottom, radius, colour=(0.55, 0.57, 0.6)):
    p, n = _tube(np.array([top, bottom]), np.array([radius, radius]), 8)
    return p, n, np.tile(np.asarray(colour, float), (len(p), 1))


def spindle(top, bottom, radius, colour, sides=12):
    """A turned baluster from top to bottom, radius at its bulb: collars and beads at both ends, a bulb low down."""
    s = np.r_[0, 0.06, 0.07, 0.11, 0.12, 0.17, np.linspace(0.21, 0.87, 12), 0.91, 0.93, 0.94, 1]
    bulb = 0.34 + 0.66 * np.clip(np.sin(np.pi * (s[6:18] - 0.21) / 0.66), 0, 1) ** 0.7
    f = np.r_[0.5, 0.5, 0.62, 0.62, 0.5, 0.3, bulb, 0.3, 0.55, 0.5, 0.5]
    p, n = _tube(top + np.outer(s, bottom - top), radius * f, sides)
    return p, n, np.tile(np.asarray(colour, float), (len(p), 1))


def _ribbed(path, radius, colour, ribs=14, depth=0.05, sides=42, cap=True):
    """A ribbed succulent trunk along a path with a rounded top: corners, normals, colours."""
    t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.where(np.abs(t[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]])
    s = np.cross(t, ref); s /= np.linalg.norm(s, axis=1, keepdims=True)
    u = np.cross(s, t)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    rib = 1 + depth * (np.abs(np.cos(ribs * a / 2)) * 2 - 1)  # rounded ribs with narrow grooves
    r = radius[:, None] * rib[None]
    grid = path[:, None] + r[..., None] * (np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * u[:, None])
    col = np.asarray(colour, float) * (0.72 + 0.28 * (rib[None, :, None] - 1 + depth) / (2 * depth)) * np.ones(grid.shape)
    return _sheet(grid[:, ::-1], col)


def _stem(path, radius, pal, ribs, side, phase, depth=0.14):
    """A saguaro stem along a path in one plane (side: that plane's normal, so the ribs don't twist round bends).
    Each rib is a rounded ridge with a narrow light crest between soft grooves.
    pal: (rings, 3, 3) groove, body and stripe colours per ring."""
    t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    s = np.cross(side, t); s /= np.linalg.norm(s, axis=1, keepdims=True)
    u = np.cross(t, s)
    f = np.r_[np.tile([0, 0.12, 0.36, 0.5, 0.64, 0.88], ribs), 0]  # place across a rib: groove at 0, crest at 0.5
    a = 2 * np.pi * (np.r_[np.repeat(np.arange(ribs), 6), ribs] + f) / ribs + phase
    rib = 1 - depth * (1 - np.sin(np.pi * f)) ** 2
    grid = path[:, None] + (radius[:, None] * rib)[..., None] * (np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * u[:, None])
    w = np.array([[1, 0, 0], [0.3, 0.7, 0], [0, 1, 0], [0, 0.4, 0.6], [0, 1, 0], [0.3, 0.7, 0]])[np.r_[np.tile(np.arange(6), ribs), 0]]
    col = np.einsum("jc,icx->ijx", w, pal)
    return _sheet(grid[:, ::-1], col[:, ::-1], wrap=True)


def _dome(end, tangent, radius, n=6):
    """Centreline points and radii of a round cap over a stem's end."""
    th = np.linspace(0, np.pi / 2, n + 1)[1:]
    return end + np.outer(radius * np.sin(th), tangent), radius * np.cos(th)


def saguaro(base, height, radius, colour, rng, arms=None):
    """A cartoon saguaro: a ribbed trunk with a round domed top, darker at its foot, and arms with a round elbow and
    domed ends: one to three at random, or one per (angle, height fraction, reach) in arms. Muted olive with soft
    grooves and a faint light crest per rib (sRGB): the painted cactus's dark grooves and bright stripes read as a watermelon."""
    up = np.array([0, 1.0, 0])
    c = np.asarray(colour, float)
    g = c @ (0.3, 0.59, 0.11); c = 0.85 * (c + 0.6 * (g * np.array((0.82, 1.0, 0.62)) - c))  # a saguaro's muted olive, not paint green
    pal = np.stack([c * 0.62, c * 0.9, np.clip(c * 1.05 + (0.05, 0.05, 0.02), 0, 1)])
    k = np.array([0, 0.04, 0.1, 0.18, 0.3, 0.48, 0.66, 0.84, 1.0])
    trunk_h = height - radius
    dp, dr = _dome(base + up * trunk_h, up, radius * 0.96)
    path = np.r_[base + np.outer(k * trunk_h, up), dp]
    prof = np.r_[radius * (1.04 - 0.08 * k), dr]
    foot = np.r_[np.clip(k / 0.2, 0, 1), np.ones(len(dr))] ** 0.7  # the foot is darker and a little olive
    tp = pal[None] * (0.6 + 0.4 * foot)[:, None, None]
    tp = tp + (1 - foot)[:, None, None] * 0.12 * (np.array([0.3, 0.27, 0.12]) - tp)
    parts = [_stem(path, prof, tp, 10, np.array([1.0, 0, 0]), rng.uniform(0, 2 * np.pi))]
    for j in range(rng.integers(1, 4) if arms is None else len(arms)):
        if arms is None:
            a = rng.uniform(0, 2 * np.pi) if j == 0 else a + np.pi * rng.uniform(0.7, 1.3)
            y0, reach = height * rng.uniform(0.35, 0.6), radius * rng.uniform(1.8, 2.6)
        else:
            a, y0, reach = arms[j][0], height * arms[j][1], arms[j][2]
        out = np.array([np.cos(a), 0, np.sin(a)])
        ar = radius * 0.68
        rise = max(height * rng.uniform(0.25, 0.38), 2.5 * ar)
        e = min(0.5 * reach, 0.45 * rise, 1.6 * ar)  # elbow radius
        root = base + up * y0
        h = np.outer(np.linspace(0, 1, 4)[:-1], out * (reach - e) + up * 0.2 * ar)  # out from the trunk's axis, rising a little
        corner = root + out * (reach - e) + up * 0.2 * ar
        ph = np.linspace(0, np.pi / 2, 7)
        elbow = corner + up * e + e * (np.outer(np.sin(ph), out) - np.outer(np.cos(ph), up))
        top = corner + out * e + up * (rise - ar)
        stem = np.r_[root + h, elbow, elbow[-1] + np.outer(np.linspace(0, 1, 4)[1:], top - elbow[-1])]
        cp, cr = _dome(top, up, ar * 0.96, 5)
        pr = np.r_[np.full(len(stem), ar), cr]
        parts.append(_stem(np.r_[stem, cp], pr, np.broadcast_to(pal, (len(pr), 3, 3)), 8, np.cross(out, up), rng.uniform(0, 2 * np.pi)))
    return _faces(*zip(*parts))


def prickly_pear(height, rng):
    """Overlapping pads on the broad, shallow cactus beside the tracks."""
    parts = []
    for x, y, z, angle, scale in [(0, 0, 0, 0, 0.63), (-0.12, 0.33, 0, -0.75, 0.44),
                                   (0.13, 0.27, 0, 0.84, 0.43), (0, 0.51, 0, 0.23, 0.44),
                                   (-0.25, 0.57, 0, -0.18, 0.24), (0.21, 0.49, 0, 0.1, 0.27)]:
        axis = np.array([np.sin(angle), np.cos(angle), 0])
        root = height * np.array([x, y - 0.5, z])
        length = height * scale
        t = np.linspace(0, 1, 13)
        radius = length * (0.27 + 0.12 * t) * np.sqrt(4 * t * (1 - t))
        p, n, c = _ribbed(root + np.outer(t * length, axis), radius, np.array([0.3, 0.63, 0.25]), ribs=8, depth=0.035, sides=32)
        p[:, 2] *= 0.56
        n[:, 2] /= 0.56
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
        parts.append((p, n, c * (0.84 + 0.33 * p[:, 1:2] / height)))
        if y >= 0.49:
            parts.append(flower(root + axis * length, height * 0.084, (1, 0.32, 0.28), (1, 0.8, 0.12), rng, petals=7, rings=1))
    return _faces(*zip(*parts))


def barrel(base, height, radius, colour, flower_colour, rng):
    """A barrel cactus: a squat ribbed dome with a ring of small flowers on top."""
    k = np.linspace(0, 1, 12)
    prof = radius * np.sqrt(np.clip(1 - (k * 1.05 - 0.05) ** 2 * 0.8, 0.02, 1)) * (0.75 + 0.25 * np.sin(np.pi * np.minimum(k * 1.6, 1)))
    prof[-1] = radius * 0.05
    parts = [_ribbed(base + np.outer(k * height, [0, 1.0, 0]), prof, colour, ribs=16, depth=0.07)]
    for j in range(5):
        a = 2 * np.pi * j / 5
        c = base + np.array([np.cos(a) * radius * 0.35, height * 0.97, np.sin(a) * radius * 0.35])
        parts.append(flower(c, radius * 0.22, flower_colour, (0.95, 0.8, 0.2), rng, petals=5, rings=1))
    return _faces(*zip(*parts))


def cloth(u, v, size, along_u, top, folds, amp, steps=(24, 12)):
    """A hanging banner over a card's texture rectangle u=(u0, u1), v=(v0, v1): corners (u, v, offset) and normals as
    solid.plate gives them, waved into folds across it (along u if along_u) that deepen away from its top edge
    (texture coordinate top on the hanging axis)."""
    a_r, d_r = (u, v) if along_u else (v, u)
    A, D = np.meshgrid(np.linspace(*a_r, steps[0]), np.linspace(*d_r, steps[1]), indexing="ij")
    fa = (A - a_r[0]) / (a_r[1] - a_r[0])
    fd = np.abs(D - top) / (d_r[1] - d_r[0])
    k = 2 * np.pi * folds
    w = amp * (0.25 + 0.75 * fd)
    Z = w * np.sin(k * fa)
    slope = w * np.cos(k * fa) * k / ((a_r[1] - a_r[0]) * size[0 if along_u else 1])
    grid = np.stack([A, D, Z], -1) if along_u else np.stack([D, A, Z], -1)
    nrm = np.stack([-slope, np.zeros_like(slope), np.ones_like(slope)], -1) if along_u else np.stack([np.zeros_like(slope), -slope, np.ones_like(slope)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    I, J = np.mgrid[:steps[0] - 1, :steps[1] - 1]
    corner = ((I, J), (I + 1, J), (I + 1, J + 1), (I, J), (I + 1, J + 1), (I, J + 1))
    return np.stack([grid[i, j] for i, j in corner], 2).reshape(-1, 3), np.stack([nrm[i, j] for i, j in corner], 2).reshape(-1, 3)


def bulb(centre, radius, colour, down=(0, -1.0, 0)):
    """A round light bulb hanging from a wire: a glassy sphere with a dark socket on its wire side."""
    d = np.asarray(down, float); d /= np.linalg.norm(d)
    h = np.cross(d, [1.0, 0, 0]); h = h / np.linalg.norm(h) if np.linalg.norm(h) > 1e-6 else np.array([0, 0, 1.0])
    v = np.cross(d, h)
    th = np.linspace(0, np.pi, 7)[:, None]; ph = np.linspace(0, 2 * np.pi, 11)[None, :]
    g = centre + radius * (np.cos(th)[..., None] * -d + (np.sin(th) * np.cos(ph))[..., None] * h + (np.sin(th) * np.sin(ph))[..., None] * v)
    c = np.clip(np.asarray(colour, float) * (0.75 + 0.35 * np.cos(th / 2))[..., None], 0, 1) * np.ones(g.shape)
    p, n = _tube(np.array([centre - d * radius * 0.7, centre - d * radius * 1.3]), np.array([radius * 0.45, radius * 0.4]), 6)
    parts = [_sheet(g, c), (p, n, np.tile([0.12, 0.12, 0.13], (len(p), 1)))]
    return _faces(*zip(*parts))


def pine(base, height, radius, needle, snow, rng):
    """A stylized fir: stacked tiers with scalloped, drooping skirts and a real underside, thick snow caps poured over
    each tier, a short trunk. Each tree keeps its paint's colour (user's pick over snow-white tiers, 2026-11-25)."""
    needle, snow = np.asarray(needle, float), np.asarray(snow, float)
    tiers = int(np.clip(round(height / radius * 1.2), 3, 5))
    lobes = 9
    cols = lobes * 4
    a = np.linspace(0, 2 * np.pi, cols + 1)[None]
    ph = rng.uniform(0, 2 * np.pi)
    trunk_h = 0.14 * height
    parts = []
    p, n = _tube(np.array([base, base + [0, trunk_h + 0.1 * height, 0]]), np.array([0.13, 0.1]) * radius, 8)
    parts.append((p, n, np.tile([0.32, 0.2, 0.12], (len(p), 1))))
    span = height - trunk_h
    for i in range(tiers):
        f = i / (tiers - 1)  # 0 top tier, 1 bottom
        R = radius * (0.38 + 0.62 * f)
        top = base[1] + height - span * (0.0 if i == 0 else 0.22 + 0.74 * (i - 0.4) / tiers)
        h = span * (0.42 if i == 0 else 0.36 + 0.06 * f)
        t = np.linspace(0, 1, 8)[:, None]
        wave = np.cos(lobes * a + ph + i)
        r = R * t ** 0.85 * (1 + 0.1 * wave * t ** 3)
        y = top - h * t - 0.1 * h * (0.5 + 0.5 * wave) * t ** 4
        shade = (0.72 + 0.4 * (1 - t) - 0.12 * f)[..., None]
        col = np.clip(needle * shade, 0, 1) * np.ones(r.shape + (3,))
        g = np.stack([base[0] + r * np.cos(a), y, base[2] + r * np.sin(a)], -1)
        parts.append(_sheet(g, col, wrap=True))
        # underside: from the rim back in and up to the trunk, darker
        u = np.linspace(0, 1, 4)[:, None]
        ru = r[-1:] * (1 - 0.85 * u)
        yu = y[-1:] + 0.28 * h * u ** 0.7
        gu = np.stack([base[0] + ru * np.cos(a), yu, base[2] + ru * np.sin(a)], -1)
        parts.append(_sheet(gu[:, ::-1], np.clip(needle * 0.45, 0, 1) * np.ones(gu.shape)))
        # a snow cap with drips down the scallops, sitting just proud of the tier
        ts = np.linspace(0, 1, 6)[:, None]
        reach = 0.42 + 0.2 * (0.5 + 0.5 * np.cos(lobes * a + ph + i)) ** 3 + 0.06 * np.sin(3 * lobes * a)
        tt = ts * reach
        rs = R * tt ** 0.85 * (1 + 0.1 * np.cos(lobes * a + ph + i) * tt ** 3) * 1.035 + 0.012 * R
        ys = top - h * tt + 0.03 * h * (1 - ts) + 0.015 * h
        gs = np.stack([base[0] + rs * np.cos(a), ys, base[2] + rs * np.sin(a)], -1)
        cs = np.clip(snow * (0.92 + 0.1 * (1 - ts))[..., None], 0, 1) * np.ones(gs.shape)
        parts.append(_sheet(gs, cs, wrap=True))
        parts.append(_sheet(np.stack([gs[-1], gs[-1] + [0, -0.035 * h, 0] - 0.02 * R * np.stack([np.cos(a[0]), 0 * a[0], np.sin(a[0])], -1)], 0)[:, ::-1], np.clip(snow * 0.82, 0, 1) * np.ones((2,) + gs.shape[1:])))
    return _faces(*zip(*parts))


def icicles(width, tops, lengths, radius, ice, snow):
    """A snow lip along a ledge with icicles hanging from it, in a card's own metric frame: x along the ledge (0..width),
    y down from the ledge, z out of the card. tops[i], lengths[i]: where icicle i hangs from and how long it is."""
    ice, snow = np.asarray(ice, float), np.asarray(snow, float)
    parts = []
    x = np.linspace(-0.5 * radius, width + 0.5 * radius, 16)
    lip = np.c_[x, 0.1 * radius + 0.25 * radius * np.sin(x / max(radius, 1e-6) * 0.7), np.zeros(len(x))]  # a lumpy roll of snow
    p, n = _tube(lip, 1.1 * radius * (1 + 0.2 * np.sin(x / max(radius, 1e-6) * 1.3)), 8)
    parts.append((p, n, np.tile(snow, (len(p), 1))))
    for x, L in zip(tops, lengths):
        if L < 1.5 * radius:
            continue
        k = np.linspace(0, 1, 6)
        path = np.c_[np.full(6, x), 0.5 * radius + k * L, 0.15 * radius * np.sin(k * 3)]
        r = radius * (1 - k) ** 1.1 * (1 + 0.18 * np.sin(k * 11)) + 0.03 * radius
        p, n = _tube(path, r, 7)
        parts.append((p, n, np.clip(ice[None] * (1.05 - 0.3 * (p[:, 1:2] / (L + radius))), 0, 1)))  # deeper blue towards the tip
    return _faces(*zip(*parts))


def star_tier(centre, radius, drop, bands, points=10, depth=0.38, thick=0.08, phase=0.0, tip_lift=0.15):
    """One thick star leaf in crisp planar facets, two per point, creased along each point's ridge and valley: straight
    sharp edges, the paint's colour bands (body, pale inner line, dark outline) as hard stripes of even width along the
    edges, a dark wall round the rim and a dark underside. drop: how far the valleys sit below the middle (negative cups
    it); the tips sit tip_lift of that higher. bands: (colour, inner edge as a share of the radius) from the middle out."""
    cen = np.asarray(centre, float)
    up, e1, e2 = np.array([0, 1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    a = phase + np.pi * np.arange(2 * points + 1) / points
    r = np.where(np.arange(2 * points + 1) % 2 == 0, radius, radius * (1 - depth))
    h = np.where(np.arange(2 * points + 1) % 2 == 0, -drop * (1 - tip_lift), -drop)
    rim = cen + (r * np.cos(a))[:, None] * e1 + (r * np.sin(a))[:, None] * e2 + h[:, None] * up
    dark = np.asarray(bands[-1][0], float)
    under = np.clip(np.asarray(bands[0][0], float) * 0.4, 0, 1)
    T, C, F = [], [], []  # corners, colours, the side each triangle faces
    for k in range(2 * points):  # facet from the middle to rim[k], rim[k + 1]
        A, B = rim[k] - cen, rim[k + 1] - cen
        edges = [b[1] for b in bands[1:]] + [1.0]
        for (col, s0), s1 in zip(bands, edges):
            q = [cen + s0 * A, cen + s1 * A, cen + s1 * B, cen + s0 * B]
            T += [q[0], q[1], q[2], q[0], q[2], q[3]] if s0 > 0 else [cen, q[1], q[2]]
            C += [col] * (6 if s0 > 0 else 3)
            F += [up] * (2 if s0 > 0 else 1)
        lo = -thick * radius * up
        a2, b2 = cen + lo + 0.97 * A, cen + lo + 0.97 * B
        T += [rim[k], rim[k] + lo, rim[k + 1] + lo, rim[k], rim[k + 1] + lo, rim[k + 1]]  # the rim's wall
        C += [dark * 0.8] * 6
        F += [A + B] * 2
        T += [cen + lo * 2.5, b2, a2]  # underside, a shallow cone down to the stem
        C += [under] * 3
        F += [-up]
    P = np.array(T)
    t = P.reshape(-1, 3, 3)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    n *= np.where((n * np.array(F)).sum(1) < 0, -1, 1)[:, None]
    return P, np.repeat(n, 3, 0), np.array(C)


def starbush(base, height, radius, bands, rng):
    """Overlapping rosette of curled blades, retaining the star plant's purple and lilac."""
    purple, lilac = bands[0][0], bands[1][0]
    parts = []
    phase = rng.uniform(0, 2 * np.pi)
    for layer, count in enumerate((10, 8, 5)):
        for i in range(count):
            angle = phase + 2 * np.pi * (i + rng.uniform(-0.12, 0.12)) / count
            side = np.array([-np.sin(angle), 0, np.cos(angle)])
            reach = radius * (1 - 0.29 * layer) * rng.uniform(0.82, 1.04)
            rise = height * (0.50 + 0.25 * layer) * rng.uniform(0.88, 1.06)
            axis = np.array([reach * np.cos(angle), rise, reach * np.sin(angle)])
            length = np.linalg.norm(axis)
            tint = (purple * (0.70 + 0.13 * layer) + lilac * (0.04 + 0.04 * layer)) * rng.uniform(0.82, 1.12)
            parts.append(leaf(base, axis / length, side, length, radius * (0.60 - 0.10 * layer),
                              tint, droop=rng.uniform(0.23, 0.35) / (1 + layer), cup=0.36, steps=6))
        phase += 2.4
    return _faces(*zip(*parts))


def _inset(E, w):
    """The polyline E (x along, y down) moved up by w, mitred at its corners so the band between stays w wide."""
    d = np.diff(E, axis=0)
    n = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1, keepdims=True)  # each segment's side towards the top
    na, nb = np.r_[n[:1], n], np.r_[n, n[-1:]]
    m = (na + nb) / np.maximum(1 + (na * nb).sum(1, keepdims=True), 0.25)
    q = E + w * m
    q[:, 1] = np.maximum(q[:, 1], 0.02 * E[:, 1].max())
    return q


def fringe(edge, bands, widths, thick, curl, tip):
    """A zigzag fringe in a card's metric frame (x along, y down from its top edge, z out of the card): a thick sheet with
    a rounded roll along the top, crisp teeth creased down their middles, their points curling out by curl, and on both
    faces the paint's hard colour bands following the zigzag (body, pale line, dark outline), the back face darker.
    edge: the zigzag's corners (x, y), left to right; tip: 1 at a point, 0 at a notch, per corner; widths: pale, dark."""
    E = np.asarray(edge, float)
    H = E[:, 1].max()
    body, pale, dark = (np.asarray(b, float) for b in bands)
    rows = [np.c_[E[:, 0], np.zeros(len(E))], _inset(E, widths[0] + widths[1]), _inset(E, widths[1]), E]
    cols = [body, pale, dark]
    out = lambda q: curl * H * (q[:, 1] / H) ** 2 * (0.4 + 0.6 * np.asarray(tip)) + 0.18 * thick * np.asarray(tip) * q[:, 1] / H
    T, C, F = [], [], []
    for face in (1, -1):
        for k in range(3):
            a, b = rows[k], rows[k + 1]
            A = np.c_[a, out(a) + face * thick / 2]
            B = np.c_[b, out(b) + face * thick / 2]
            for i in range(len(E) - 1):
                T += [A[i], B[i], B[i + 1], A[i], B[i + 1], A[i + 1]]
                C += [cols[k]] * 6
                F += [(0, 0, face)] * 2
    lo, hi = np.c_[E, out(E) - thick / 2], np.c_[E, out(E) + thick / 2]
    for i in range(len(E) - 1):  # the edge's wall
        T += [lo[i], hi[i], hi[i + 1], lo[i], hi[i + 1], lo[i + 1]]
        C += [dark * 0.8] * 6
        F += [(E[i, 1] - E[i + 1, 1], E[i + 1, 0] - E[i, 0], 0)] * 2  # away from the top
    P = np.array(T)
    t = P.reshape(-1, 3, 3)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    n *= np.where((n * np.array(F)).sum(1) < 0, -1, 1)[:, None]
    r = 0.75 * thick
    p, nn = _tube(np.array([[E[0, 0], r, 0], [E[-1, 0], r, 0]]), np.full(2, r), 10)
    return np.r_[P, p], np.r_[np.repeat(n, 3, 0), nn], np.r_[np.array(C), np.tile(body, (len(p), 1))]


def _bank_line(rim):
    line = np.vstack([np.linspace(a, b, int(np.linalg.norm(b - a) / 8), endpoint=False)
                      for a, b in zip(rim, rim[1:])] + [rim[-1:]])
    out = np.cross([0, 1, 0], np.gradient(line, axis=0))
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    return line, out


def bank(rim):
    """Sweep a rolled grass edge along the shoreline, sharing corners across bends."""
    line, out = _bank_line(rim)
    x = line[:, 0]
    depth = 1 + 0.14 * np.sin(x / 32) + 0.09 * np.cos(x / 13)
    grid = np.array([line + out * z + np.outer(depth * y, [0, 1, 0])
                     for z, y in [(-26, -4), (-14, 6), (0, 7), (10, 1), (12, -14), (8, -31), (-2, -40)]])
    colours = np.array([[69, 111, 29], [81, 132, 28], [91, 147, 32], [78, 130, 23],
                        [64, 110, 22], [83, 91, 27], [129, 73, 29]]) / 255
    return _sheet(grid, colours[:, None, :])


def shore(foot):
    """Wet earth at the waterline, a shallow shelf and broken foam along the outside edge."""
    line, out = _bank_line(foot)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    swell = 1 + .21 * np.sin(s / 62) + .11 * np.cos(s / 19)
    def row(z, y):
        return line + out * (swell * z)[:, None] + np.outer(swell * y, [0, 1, 0])
    grid = np.array([row(-4, 13), row(2, 9), row(6, 4), row(10, 0), row(22, -4), row(55, -14), row(120, -60), row(195, -170)])
    colours = np.array([[255, 164, 64], [245, 152, 64], [180, 99, 45], [109, 68, 47],
                        [83, 180, 193], [54, 160, 216], [32, 96, 206], [16, 51, 185]]) / 255
    bed = _sheet(grid, colours[:, None, :])
    yield "prop", bed, np.zeros((len(bed[0]), 2))
    width = np.clip(12 + 10 * np.sin(s / 26) + 6 * np.cos(s / 11), 0.1, 26)
    foam = _sheet(np.array([row(10, 1), row(10 + width, 1)]), np.array([.82, 1, 1]))
    uv = np.stack([np.c_[s / 100, np.full_like(s, v), s * 0] for v in (.79, .04)])
    yield "foam", foam, _sheet(uv, 1)[0][:, :2]


def painted_turf(triangles, uvs, normals, depth, grass, soil, rng):
    """Sod over an opaque wall's painted grass band. UV v runs down from its top. Clip a rounded
    lip to each source triangle; welded corner normals keep adjacent patches joined on bent walls.
    The wall and its walkable top stay in place. Depth is the sod thickness in game units, colours are sRGB."""
    grass, soil = np.asarray(grass), np.asarray(soil)
    parts = []

    def clip(poly, axis, at, sign):
        out = []
        for a, b in zip(poly, np.roll(poly, -1, axis=0)):
            da, db = sign * (a[axis] - at), sign * (b[axis] - at)
            if da >= -1e-9:
                out.append(a)
            if (da < 0) != (db < 0):
                out.append(a + (b - a) * da / (da - db))
        return np.array(out)

    for p, uv, ns in zip(triangles, uvs, normals):
        A = np.c_[uv, np.ones(3)]
        if abs(np.linalg.det(A)) < 1e-8:
            continue
        inv = np.linalg.inv(A)
        frame = inv @ p
        limit = min(0.85, depth / max(np.linalg.norm(frame[1]), 1))
        # Fixed UV cells make the silhouette agree across the source triangle diagonals.
        step = 35 / max(np.linalg.norm(frame[0]), 1)
        lo, hi = uv[:, 0].min(), uv[:, 0].max()
        for x in np.arange(np.floor(lo / step) * step, hi, step):
            strip = clip(clip(uv, 0, x, 1), 0, x + step, -1)
            if len(strip) < 3:
                continue
            for j in range(8):
                poly = clip(strip, 1, limit * j / 8, 1)
                if len(poly) < 3:
                    continue
                poly = clip(poly, 1, limit * (j + 1) / 8, -1)
                if len(poly) < 3:
                    continue
                bc = np.c_[poly, np.ones(len(poly))] @ inv
                q, n = bc @ p, bc @ ns
                n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
                s = np.clip(poly[:, 1] / limit, 0, 1)
                bulge = depth * 0.4
                q += n * (4 + bulge * np.sin(np.pi * s) ** 0.7)[:, None]
                blend = np.clip((s - 0.65) / 0.35, 0, 1)[:, None]
                grain = (0.95 + 0.05 * np.sin(q[:, 0] / 17 + np.sin(q[:, 2] / 23)))[:, None]
                c = ((grass * (1 - 0.32 * s[:, None])) * (1 - blend) + soil * blend) * grain
                for k in range(1, len(q) - 1):
                    ix = [0, k, k + 1]
                    # Surface normals include the rounded lip's slope, rather than lighting it as a flat wall.
                    fn = np.cross(q[k] - q[0], q[k + 1] - q[0])
                    ln = np.linalg.norm(fn)
                    if ln < 1e-6:
                        continue
                    fn *= (1 if fn @ n[ix].mean(0) >= 0 else -1) / ln
                    parts.append((q[ix], np.tile(fn, (3, 1)), c[ix]))
        # Blades only along actual top edges, never the triangles' internal diagonals.
        for i in range(3):
            k = (i + 1) % 3
            if max(abs(uv[i, 1]), abs(uv[k, 1])) > 0.015:
                continue
            length = np.linalg.norm(p[k] - p[i])
            for t in (np.arange(18, length, 22) + rng.uniform(-7, 7, len(np.arange(18, length, 22)))) / max(length, 1):
                root = p[i] * (1 - t) + p[k] * t
                out = ns[i] * (1 - t) + ns[k] * t
                out /= max(np.linalg.norm(out), 1e-9)
                root += out * 12
                h = rng.uniform(28, 80)
                side = np.cross(out, [0, 1, 0])
                lean = rng.uniform(-0.7, 0.7)
                spine = np.array([root + (out * 0.65 + side * lean) * h * a + [0, h * (1.6 * a - 2 * a * a), 0] for a in np.linspace(0, 1, 5)])
                width = rng.uniform(3, 6) * (1 - np.linspace(0, 1, 5))
                grid = np.stack([spine - width[:, None] * side, spine + width[:, None] * side], 1)
                bp, bn, bc = _sheet(grid, grass * rng.uniform(0.85, 1.15))
                bn[np.linalg.norm(bn, axis=1) < 1e-6] = out
                parts.append((bp, bn, bc))
    return _faces(*zip(*parts)) if parts else None


def painted_moss(triangles, uvs, normals, rgba, colour=(0.28, 0.60, 0.12), spacing=32.0):
    """Rounded, textured moss colonies over green paint on opaque cliff faces. Clip to the source UVs,
    build out horizontally, and leave the wall and every walkable height in place."""
    rgba = rgba[::max(1, max(rgba.shape[:2]) // 256), ::max(1, max(rgba.shape[:2]) // 256)]
    r, g, b, a = rgba.transpose(2, 0, 1)
    mask = (g > 1.2 * r) & (g > 1.2 * b) & (g > 0.10) & (a > 0.5)
    if not mask.any():
        return None
    def neighbours(x):
        pad = np.pad(x, ((1, 1), (0, 0)), mode="edge")
        return [np.roll(pad[j:j + x.shape[0]], i, 1) for j in range(3) for i in (-1, 0, 1)]
    for _ in range(2):  # bury the dark outline as well as the green fill
        mask = np.maximum.reduce(neighbours(mask))
    distance, inside = np.zeros(mask.shape, float), mask.copy()
    for _ in range(20):
        distance += inside
        inside = np.minimum.reduce(neighbours(inside))
    h, w = mask.shape
    def sample(uv):
        x, y = (uv[:, 0] % 1) * w, np.clip(uv[:, 1] * h - 0.5, 0, h - 1)
        ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
        dx, dy = x - ix, y - iy
        return ((1 - dy) * ((1 - dx) * distance[iy, ix % w] + dx * distance[iy, (ix + 1) % w]) +
                dy * ((1 - dx) * distance[np.minimum(iy + 1, h - 1), ix % w] + dx * distance[np.minimum(iy + 1, h - 1), (ix + 1) % w]))
    def clip(poly, axis, at, sign):
        out = []
        for aa, bb in zip(poly, np.roll(poly, -1, axis=0)):
            da, db = sign * (aa[axis] - at), sign * (bb[axis] - at)
            if da >= 0: out.append(aa)
            if (da < 0) != (db < 0): out.append(aa + (bb - aa) * da / (da - db))
        return np.array(out)
    parts, tufts = [], set()
    colour = np.asarray(colour)
    for p, uv, ns in zip(triangles, uvs, normals):
        axis = p[1] - p[0]
        fn = np.cross(axis, p[2] - p[0])
        if np.linalg.norm(fn) < 1e-6: continue
        axis /= np.linalg.norm(axis)
        side = np.cross(fn / np.linalg.norm(fn), axis)
        xy = (p - p[0]) @ np.array([axis, side]).T
        inv = np.linalg.inv(np.c_[xy, np.ones(3)])
        # A metric grid stays bounded even when the source UV triangle is almost a line.
        lo, hi = xy.min(0), xy.max(0)
        tex = np.c_[uv, np.ones(3)]
        if abs(np.linalg.det(tex)) < 1e-10: continue
        frame = np.linalg.inv(tex) @ p
        pixel = min(np.linalg.norm(frame[0]) / w, np.linalg.norm(frame[1]) / h)
        for x in np.arange(np.floor(lo[0] / spacing) * spacing, hi[0], spacing):
            strip = clip(clip(xy, 0, x, 1), 0, x + spacing, -1)
            if len(strip) < 3: continue
            ys = np.arange(np.floor(strip[:, 1].min() / spacing) * spacing, strip[:, 1].max(), spacing)
            for y in ys:
                poly = clip(strip, 1, y, 1)
                if len(poly) < 3: continue
                poly = clip(poly, 1, y + spacing, -1)
                if len(poly) < 3: continue
                bc = np.c_[poly, np.ones(len(poly))] @ inv
                poly = clip(np.c_[poly, sample(bc @ uv)], 2, 0.45, 1)
                if len(poly) < 3: continue
                bc = np.c_[poly[:, :2], np.ones(len(poly))] @ inv
                q, n = bc @ p, bc @ ns
                n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
                edge = np.clip((poly[:, 2] - 0.45) * pixel / 18, 0, 1)
                ripple = np.sin(q[:, 0] / 47 + np.sin(q[:, 2] / 37)) * np.sin(q[:, 1] / 39)
                fine = np.sin(q[:, 0] / 9 + q[:, 1] / 7 + np.sin(q[:, 2] / 11))
                lift = 3 + np.minimum(poly[:, 2] * pixel * 0.8, 40) + edge * (8 * ripple + 3 * fine)
                q += n * lift[:, None]
                c = colour * (0.88 + 0.12 * ripple + 0.08 * fine)[:, None]
                root, out = q.mean(0), n.mean(0)
                key = tuple(np.floor(root / 64).astype(int))
                seed = float(np.sin(np.dot(key, [12.9898, 78.233, 37.719])) * 43758.5453) % 1
                if poly[:, 2].mean() > 2 and key not in tufts and seed < 0.35 and np.linalg.norm(out) > 0.5:
                    tufts.add(key)
                    out /= np.linalg.norm(out)
                    side = np.cross(out, [0, 1, 0])
                    for turn in (-0.45, 0.0, 0.45):
                        d = out * 0.55 + side * turn - [0, 0.75, 0]
                        d /= np.linalg.norm(d)
                        bp, bn = _blade(root + out * 5, d, side, 24 + 22 * seed, 2.5, 0.65, 0.1, steps=4, round_tip=0.4)
                        parts.append((bp, bn, np.broadcast_to(colour * (0.82 + 0.25 * seed), bp.shape)))
                for k in range(1, len(q) - 1):
                    ix = [0, k, k + 1]
                    fn = np.cross(q[k] - q[0], q[k + 1] - q[0])
                    ln = np.linalg.norm(fn)
                    if ln < 1e-6: continue
                    fn *= (1 if fn @ n[ix].mean(0) >= 0 else -1) / ln
                    parts.append((q[ix], np.tile(fn, (3, 1)), np.clip(c[ix], 0, 1)))
    return _faces(*zip(*parts)) if parts else None


def grille(rect, cell, frame, pitch, bar, x0, frame_col, wire_col, edge_col):
    """A welded mesh panel in a card's metric frame (x along u, y along v, z out): a bevelled frame with bolt heads on both
    faces and a diagonal lattice of straps (wide bars) or wires inside, one direction over the other. cell: the world size
    of one texture repeat; rect (x0, x1, y0, y1): the part of it this card shows, framed only along the repeat's own edges.
    pitch: spacing of the lattice along x; x0: where a bar crosses the repeat's middle row. Wires face out in wire_col
    and turn to edge_col round their sides, as the paint's wires have an outline and a glow round them."""
    fc, wc, ec = (np.asarray(c_, float) for c_ in (frame_col, wire_col, edge_col))
    xa, xb, ya, yb = rect
    W, H = cell
    parts = []
    r = frame / 2
    on = lambda a, b: abs(a - b) < 0.02 * max(W, H)
    beams = [((xa, ya + r), (xb, ya + r), on(ya, 0)), ((xa, yb - r), (xb, yb - r), on(yb, H)),
             ((xa + r, ya), (xa + r, yb), on(xa, 0)), ((xb - r, ya), (xb - r, yb), on(xb, W))]
    for a, b, keep in beams:
        if not keep:
            continue
        p, n = plank(np.c_[np.array([a, b], float), np.zeros(2)], r, 0.55 * r)
        parts.append((p, n, np.tile(fc, (len(p), 1))))
        for t in (0.1, 0.5, 0.9):
            for z in (1, -1):
                c = np.array([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z * 0.55 * r])
                parts.append(disc(c, 0.3 * r, np.array([0, 0, z * 1.0]), 0.14 * r, np.clip(fc * 1.25 + 0.1, 0, 1), 5))
    lo = np.array([xa + (frame * 0.8 if on(xa, 0) else 0), ya + (frame * 0.8 if on(ya, 0) else 0)])
    hi = np.array([xb - (frame * 0.8 if on(xb, W) else 0), yb - (frame * 0.8 if on(yb, H) else 0)])
    flat = bar > 0.04 * min(W, H)
    for sgn, z in ((1, 0.25), (-1, -0.25)):
        for k in range(-int(2 * W / pitch) - 2, int(2 * W / pitch) + 3):
            c = x0 + k * pitch  # bar through (c, H / 2), slope sgn
            t = np.array([lo[0] - c, hi[0] - c, (lo[1] - H / 2) * sgn, (hi[1] - H / 2) * sgn])
            s0, s1 = max(min(t[0], t[1]), min(t[2], t[3])), min(max(t[0], t[1]), max(t[2], t[3]))
            if s1 - s0 < bar:
                continue
            path = np.array([[c + s, H / 2 + sgn * s, z * bar * (0.7 if flat else 1.2)] for s in (s0, s1)])
            if flat:
                p, n = plank(path, bar / 2, 0.22 * bar)
            else:
                p, n = _tube(path, np.full(2, bar / 2), 6)
            parts.append((p, n, ec + (wc - ec) * n[:, 2:] ** 2))
    return _faces(*zip(*parts)) if parts else None


def lip(length, height, repeat, top_col, body_col, neon):
    """A raised walkway edge in a card's metric frame (x 0..length, y 0..height downward, z out both ways): a rounded
    rail on top, a deep panel below with one recessed lit channel per texture repeat, a thin rail at the foot."""
    tc, bc, nc = (np.asarray(c, float) for c in (top_col, body_col, neon))
    d = 0.16 * height
    parts = []
    tube = lambda y, r, c: (lambda pn: parts.append((pn[0], pn[1], np.tile(c, (len(pn[0]), 1)))))(_tube(np.array([[0, y, 0], [length, y, 0]], float), np.full(2, r), 10))
    tube(0.13 * height, 0.15 * height, tc)
    tube(0.96 * height, 0.05 * height, np.clip(bc * 1.3, 0, 1))
    box = lambda x0, x1, y0, y1, dz, c: (lambda pn: parts.append((pn[0], pn[1], np.tile(c, (len(pn[0]), 1)))))(
        plank(np.array([[x0, (y0 + y1) / 2, 0], [x1, (y0 + y1) / 2, 0]], float), (y1 - y0) / 2, dz))
    box(0, length, 0.24 * height, 0.5 * height, d, bc)
    box(0, length, 0.72 * height, 0.95 * height, d, bc)
    n = max(1, int(round(length / repeat)))
    for i in range(n + 1):
        x = i * length / n
        box(max(x - 0.05 * repeat, 0), min(x + 0.05 * repeat, length), 0.5 * height, 0.72 * height, d, bc)
    box(0, length, 0.5 * height, 0.72 * height, 0.25 * d, np.clip(bc * 0.35, 0, 1))  # the channel's back
    for i in range(n):
        x0, x1 = (i + 0.05) * length / n + 0.02 * repeat, (i + 0.95) * length / n - 0.02 * repeat
        for z in (1, -1):
            p, nn = _tube(np.array([[x0, 0.61 * height, z * 0.55 * d], [x1, 0.61 * height, z * 0.55 * d]]), np.full(2, 0.06 * height), 8)
            parts.append((p, nn, np.tile(nc, (len(p), 1))))
    return _faces(*zip(*parts))


def profiled(path, half_w, half_d, bands, chamfer=0.25, edge=0.45, normal=(0, 0, 1.0)):
    """A board with chamfered long edges along a path in a card's plane (z out of it), coloured across its width by the
    paint's own bands as hard stripes on both faces: the paint's pale edge lines land near the chamfers, its dark outline
    on the edge walls. half_w: a number or one per point (0 at a picket's point).
    bands: (colour, t0, t1) across the width, t from -1 to 1 along the path's left side (z x tangent).
    normal: z, one for all or one per point (a beam that follows a run of cards round its corners)."""
    path = np.asarray(path, float)
    hw = np.broadcast_to(np.asarray(half_w, float), len(path))
    z = np.broadcast_to(np.asarray(normal, float), path.shape)
    t_ = np.gradient(path, axis=0)
    t_ /= np.linalg.norm(t_, axis=1, keepdims=True)
    s = np.cross(z, t_)
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    cols = [np.asarray(c, float) for c, _, _ in bands]
    cut = sorted({round(float(x), 4) for _, a, b in bands for x in (a, b)} | {-1.0, 1.0})
    ts = np.array(sorted(set(cut) | {round(-1 + chamfer, 4), round(1 - chamfer, 4)}))
    prof = [(t, half_d * (edge + (1 - edge) * min(1.0, (1 - abs(t)) / chamfer))) for t in ts]
    band = lambda t: cols[next((i for i, (_, a, b) in enumerate(bands) if a <= t <= b), int(np.argmin([min(abs(t - a), abs(t - b)) for _, a, b in bands])))]
    ring = []  # cross-section corners (t, z) round the board: front left to right, back right to left
    ring += [(t, zz, band(0.5 * (t + prof[min(i + 1, len(prof) - 1)][0]))) for i, (t, zz) in enumerate(prof)]
    ring += [(t, -zz, band(0.5 * (t + prof[max(i - 1, 0)][0]))) for i, (t, zz) in reversed(list(enumerate(prof)))]
    wall = [np.clip(band(1.0) * 0.75, 0, 1), np.clip(band(-1.0) * 0.75, 0, 1)]
    P, C, F = [], [], []
    at = lambda i, t, zz: path[i] + t * hw[i] * s[i] + zz * z[i]
    m = len(ring)
    for j in range(m):
        (t0, z0, c0), (t1, z1, _) = ring[j], ring[(j + 1) % m]
        side_wall = abs(t0 - t1) < 1e-6
        col = wall[0 if t0 > 0 else 1] if side_wall else c0
        out = np.array([t0 + t1, 0, z0 + z1]) if not side_wall else np.array([np.sign(t0), 0, 0])
        for i in range(len(path) - 1):
            a, b, c, d = at(i, t0, z0), at(i + 1, t0, z0), at(i + 1, t1, z1), at(i, t1, z1)
            P += [a, b, c, a, c, d]
            C += [col] * 6
            o = out[0] * s[i] + out[2] * z[i]
            F += [o, o]
    end = np.clip(min(cols, key=lambda c: c.sum()) * 0.7, 0, 1)
    for i, sg in ((0, -1), (len(path) - 1, 1)):
        q = [at(i, t, zz) for t, zz, _ in ring]
        for j in range(1, m - 1):
            P += [q[0], q[j], q[j + 1]]
            C += [end] * 3
            F += [sg * t_[i]]
    P = np.array(P)
    tri = P.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ok = np.linalg.norm(n, axis=1) > 1e-9
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    n *= np.where((n * np.array(F)).sum(1) < 0, -1, 1)[:, None]
    k = np.repeat(ok, 3)
    return P[k], np.repeat(n, 3, 0)[k], np.array(C)[k]


# ---- hanging moss skirt: organic shaggy moss draping over a plateau's ledge (thick at the lip, fraying into uneven
# tapering curtains and ragged strands below — never bulbous droplets). Colours here are sRGB.
U = 250.0


def _tones(colour):
    """Vibrant matte moss tones around a dyed-lawn colour (hex): shadow, base, light, two neighbouring hues."""
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(*(int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    f = lambda dh, ss, vv: np.array(colorsys.hsv_to_rgb((h + dh) % 1, min(s * ss, 1), min(v * vv, 1)))
    return dict(deep=f(0.015, 0.95, 0.72), base=f(0, 0.90, 1.02), light=f(-0.015, 0.55, 1.18), a=f(0.035, 0.88, 1.05), b=f(-0.04, 0.85, 0.98))


def _mix(a, b, t):
    t = np.asarray(t, float)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def _moss_curtain(x0, y0, z0, length, width, thick, top_col, tip_col, rng, rows=8):
    """A soft, shaggy hanging moss mat/curtain: broad and irregular with organic bumpy surface, mottled colour, and
    soft uneven ragged bottom — reads as velvety fibrous moss rather than smooth icicles or bulbous droplets."""
    t = np.linspace(0, 1, rows)[:, None]
    u = np.linspace(-1, 1, 7)[None, :]
    f1, ph1 = rng.uniform(0.7, 1.5), rng.uniform(0, 2 * np.pi)
    f2, ph2 = rng.uniform(1.6, 3.0), rng.uniform(0, 2 * np.pi)
    sway = 0.03 * length * np.sin(t * np.pi * f1 + ph1) * (t ** 0.7)
    # stay broad through most of the hang, with an uneven, softly scalloped bottom (not a sharp icicle cone)
    wob = 0.85 + 0.15 * np.sin(t * np.pi * f2 + ph2)
    taper = np.where(t < 0.70, 1.0 - 0.25 * (t / 0.70), 0.75 * np.sqrt(np.clip(1 - ((t - 0.70) / 0.30) ** 2, 0.02, 1.0)))
    half_w = 0.5 * width * taper * wob
    # bumpy fibrous moss relief on the surface (breaks up smooth plastic/ice shading)
    bump = rng.uniform(-0.22, 0.22, (rows, 7)) * thick * (1 - 0.5 * u ** 2)
    pillow = np.sqrt(np.clip(1 - u ** 2, 0, 1)) * thick * (0.55 + 0.45 * np.sin(np.pi * np.clip(t * 0.8 + 0.15, 0, 1)))
    # irregular ragged bottom length across u so each curtain ends in soft staggered moss tufts
    rag = 1.0 - 0.22 * (u ** 2) + rng.uniform(-0.12, 0.12, (1, 7)) * (1 - 0.5 * u ** 2)
    gx = x0 + sway + half_w * u
    gy = y0 + t * length * np.clip(rag, 0.65, 1.12)
    gz = z0 + pillow + bump
    grid = np.stack([gx, gy, gz], 2)
    mottle = rng.uniform(0.86, 1.12, (rows, 7, 1))
    shade = (0.86 + 0.14 * (1 - u ** 2)) * (0.95 + 0.08 * (1 - t))
    col = np.clip(_mix(top_col, tip_col, np.clip(t, 0, 1)) * shade[..., None] * mottle, 0, 1)
    P, N, C = _sheet(grid, col)
    if N[:, 2].sum() < 0:
        N = -N
    N = N * [0.85, 0.85, 0.9] + np.array([0.0, -0.35, 0.25])  # -y in card frame is UP in world space
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return P, N, C


def rounded_moss(colour, xs, depth, rng):
    """A single cushion of moss with a rounded lip and short, joined lobes below it."""
    if xs[-1] - xs[0] <= 1e-3:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3))

    height = max(float(np.percentile(depth, 80)), 1.0)
    overlap = min(30.0, (xs[-1] - xs[0]) * 0.05)
    x = np.linspace(xs[0] - overlap, xs[-1] + overlap, max(8, int(np.ceil((xs[-1] - xs[0] + 2 * overlap) / 7)) + 1))[None, :]
    t = np.linspace(0, 1, 17)[:, None]
    phases = rng.uniform(0, 2 * np.pi, 3)
    phase = x / (0.095 * U) + phases[0] + 1.1 * np.sin(x / (0.30 * U) + phases[1])
    lobe = 0.5 + 0.5 * np.cos(phase)
    swell = 0.5 + 0.5 * np.cos(x / (0.26 * U) + phases[2])
    # Keep joins at a similar depth where adjacent source cards meet.
    end_fade = np.clip(np.minimum(x - xs[0], xs[-1] - x) / (0.20 * U), 0, 1)
    drop = height * (0.42 + end_fade * ((0.10 + 0.17 * swell) * lobe + 0.20 * (swell - 0.6) + 0.035 * np.sin(phase * 2.6)))
    y = -0.08 * height + (drop + 0.08 * height) * t
    # The surface rolls out from the lawn and back to the cliff, with shallow relief in each lobe.
    roll = np.sin(np.pi * t ** 0.75)
    grain = np.sin(x / (0.033 * U) + 1.2 * np.sin(t * 12) + phases[2]) * np.sin(t * 27 + 2.4 * swell)
    patch = np.cos(phase * 1.7 + t * 4) * np.cos(t * 14 - 1.6 * lobe)
    z = height * (0.018 + roll * (0.08 + end_fade * (0.028 * lobe + 0.025 * swell + 0.013 * grain + 0.015 * patch)))
    grid = np.stack([np.broadcast_to(x, y.shape), y, z], 2)
    tones = _tones(colour)
    top = _mix(tones["base"], tones["light"], 0.13)
    colours = _mix(top, tones["deep"], 0.62 * t) * (0.93 + 0.065 * swell + 0.048 * grain + 0.045 * patch)[..., None]
    p, n, c = _sheet(grid, np.clip(colours, 0, 1))
    n = -n + np.array([0.0, -0.23, 0.30])  # orient the card normal outward and soften the underside
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return p, n, c


def hang_moss(colour, xs, depth, rng):
    """Lush overhanging moss draping over a plateau's ledge in a card's metric frame (x along, y down from top lip, z
    out of card): a bumpy velvety moss carpet rolling seamlessly over the rim from the dyed lawn grass, layered with
    broad overlapping shaggy moss curtains and staggered mossy tufts."""
    T = _tones(colour)
    xs, depth = np.asarray(xs, float), np.asarray(depth, float)
    H = max(float(depth.max()), 1.0)
    span = xs[-1] - xs[0]
    if span <= 1e-3:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3))
    hue = [T["base"], T["a"], T["b"]][int(rng.integers(0, 3))]
    reach = lambda x, lo, hi: max(np.interp(x, xs, depth) * rng.uniform(lo, hi), 0.24 * H * rng.uniform(0.8, 1.2))
    def along(gap):
        base = np.arange(xs[0] + 0.15 * gap, xs[-1] - 0.1 * gap, gap)
        if not len(base):
            return np.array([(xs[0] + xs[-1]) / 2])
        return np.clip(base + rng.uniform(-0.32, 0.32, len(base)) * gap, xs[0], xs[-1])
    parts = []

    # 1. Continuous overhanging moss lip: rolls smoothly over the rim from the dyed lawn grass with bumpy moss texture
    s = np.linspace(0, 1, 9)
    p1, p2, p3 = rng.uniform(0, 6.28, 3)
    blanket_h = H * (0.34 + 0.11 * np.sin(xs / (0.24 * U) + p1) + 0.07 * np.sin(xs / (0.10 * U) + p2) + 0.04 * np.sin(xs / (0.045 * U) + p3))
    y_b = -0.10 * H + blanket_h[None, :] * s[:, None]
    s_hi = np.maximum(s - 0.24, 0.0) / 0.76
    roll = np.where(s < 0.24, 0.02 + 0.16 * (s / 0.24) ** 0.7, 0.18 - 0.11 * (s_hi ** 1.1))
    bump_b = rng.uniform(-0.02, 0.025, (len(s), len(xs))) * H * np.sin(np.pi * s)[:, None]
    z_b = (H * roll)[:, None] * (0.88 + 0.12 * np.sin(xs / (0.14 * U) + p2))[None, :] + bump_b
    mottle_b = rng.uniform(0.88, 1.10, (len(s), len(xs), 1))
    col_b = np.clip(_mix(_mix(hue, T["light"], 0.28), _mix(hue, T["deep"], 0.30), np.clip(s * 0.9, 0, 1))[:, None] * mottle_b, 0, 1)
    P, N, C = _sheet(np.stack([np.broadcast_to(xs, y_b.shape), y_b, z_b], 2), col_b)
    if N[:, 2].sum() < 0:
        N = -N
    N = N * [0.85, 0.85, 0.9] + np.array([0.0, -0.35, 0.25])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    parts.append((P, N, C))

    # 2. Primary broad shaggy moss curtains: wide, overlapping, softly scalloped organic mats
    for x in along(0.16 * U):
        L = reach(x, 0.38, 0.80)
        w = rng.uniform(0.20, 0.34) * U
        t0 = [hue, T["a"], T["b"]][int(rng.integers(0, 3))] * rng.uniform(0.86, 1.02)
        tip = _mix(t0, T["deep"], rng.uniform(0.15, 0.35))
        parts.append(_moss_curtain(x, -0.02 * H, 0.05 * H, L, w, rng.uniform(0.05, 0.085) * H, t0, tip, rng, rows=7))

    # 3. Secondary layered shaggy moss tufts: varied heights and widths creating soft irregular depth
    for x in along(0.11 * U):
        L = reach(x, 0.22, 0.58)
        w = rng.uniform(0.11, 0.20) * U
        t0 = [hue, T["a"], T["b"]][int(rng.integers(0, 3))] * rng.uniform(0.92, 1.08)
        tip = _mix(t0, T["light"], rng.uniform(0.25, 0.5))
        parts.append(_moss_curtain(x, rng.uniform(-0.04, 0.08) * H, 0.09 * H, L, w, rng.uniform(0.04, 0.07) * H, t0, tip, rng, rows=6))

    return _faces(*zip(*parts))


def hedge(faces):
    """A clipped hedge under each of the two snow banks."""
    banks = [[], []]
    tops, walls, parts = set(), set(), []
    up = np.array([0., 1., 0.])
    for p, uv, label in faces:
        wall = "snowentrance" in label
        for a, b in zip(p, np.roll(p, 1, axis=0)):
            if not wall or (a[1] + b[1]) / 2 > p[:, 1].mean():
                (walls if wall else tops).add(tuple(sorted((tuple(a.round(1)), tuple(b.round(1))))))
        if wall:
            banks[int(p[:, 0].mean() > -3600)].extend(p)
    for bank in banks:
        if not bank:
            continue
        x, y, z = np.array(bank).T
        # A soft rectangular section follows the step in the snow cap.
        high = y > y.max() - 10
        centre = (x[high].min() + x[high].max()) / 2
        half = np.ptp(x[high]) / 2
        path = np.linspace(z.min() - 22, z.max() + 14, 208)[:, None]
        step = np.clip((path - z[high].max() + 20) / 55, 0, 1)
        top = y.max() - 11 - 51 * step
        bottom = y.min() - 19
        end = np.minimum(path - path.min(), path.max() - path)
        taper = np.sqrt(1 - np.maximum(0, 1 - end / 60) ** 2)
        theta = np.linspace(0, 2 * np.pi, 81)
        u, v = np.cos(theta), np.sin(theta)
        u, v = (np.sign(t) * np.abs(t) ** 0.55 for t in (u, v))
        wave = np.sin(path / 41 + 2 * v) + 0.45 * np.sin(path / 22 - 3 * v)
        # A few broad scallops in the clipped surface, shaded into the same mesh.
        scallop = np.cos(path / 14 + 2 * np.sin(path / 36) + 3 * v)
        band = np.sin(6 * v + 0.9 * np.sin(path / 48) + 0.46 * scallop)
        width = half + 51 - 22 * step - 22 * v + 5 * wave + 2 * band
        grid = np.stack([centre + taper * width * u,
                         (top + bottom) / 2 + taper * (top - bottom) / 2 * v,
                         np.broadcast_to(path, wave.shape)], axis=2)
        shade = np.interp(v, [-1, -0.6, -0.1, 0.35, 0.7, 1], [0.55, 0.85, 1, 1, 0.69, 0.5])
        colour = (shade + 0.02 * wave)[..., None] * [0.42, 0.73, 0.23]
        parts.append(_sheet(grid[:, ::-1], colour[:, ::-1], wrap=True))
    foliage, parts = _faces(*zip(*parts)), []
    for edge in sorted(walls & tops):
        a, b = np.array(edge)
        length = np.linalg.norm(b - a)
        if length < 10 or abs(a[1] - b[1]) > length * 0.58:
            continue
        t = np.linspace(0, 1, 2 + int(length / 15))
        path = a + t[:, None] * (b - a)
        x, _, z = path.T
        radius = 40 + 4 * np.sin(x / 46 + z / 32) + 3 * np.cos(z / 17 - x / 22)
        path[:, 1] += 14 - radius
        # Round the ends so the snow wraps around corners without open seams.
        axis = (b - a) / length
        side = np.cross(up, axis)
        side /= np.linalg.norm(side)
        theta = np.linspace(0, 2 * np.pi, 17)[:, None]
        section = np.cos(theta) * side + np.sin(theta) * up
        cap = np.linspace(np.pi / 2, 0, 5)[:-1, None, None]
        offset = np.sin(cap) * axis
        ends = np.cos(cap) * section
        grid = np.concatenate([path[0] + radius[0] * (ends - offset),
                               path[:, None] + radius[:, None, None] * section,
                               path[-1] + radius[-1] * (ends + offset)[::-1]])
        q, n, _ = _sheet(grid[:, ::-1], 1, wrap=True)
        parts.append((q, n, np.array([0.97, 0.99, 1]) - np.maximum(-n[:, 1:2], 0) * [0.24, 0.16, 0.07]))
    return foliage, _faces(*zip(*parts))


def verge(faces):
    """Follow the foot of the cliff along the sandy shoulder."""
    rng = np.random.default_rng(128)
    flat, walls = set(), {}
    for p, uv, label in faces:
        wall = 'wwrock' in label
        for a, b in zip(p, np.roll(p, 1, axis=0)):
            key = tuple(sorted((tuple(a.round(1)), tuple(b.round(1)))))
            if wall:
                walls[key] = p.mean(0)[1]
            else:
                flat.add(key)

    parts = []
    az = np.linspace(0, 2 * np.pi, 7)
    for edge in sorted(flat.intersection(walls)):
        a, b = np.array(edge)
        mid = (a[1] + b[1]) / 2
        if walls[edge] < mid:
            continue
        length = np.linalg.norm(b - a)
        if length < 10 or abs(a[1] - b[1]) > length * 0.58:
            continue
        count = int(np.ceil(length / 108))
        for j in range(count):
            if rng.random() < 0.34:
                continue
            centre = a + (b - a) * (j + rng.uniform(0.3, 0.7)) / count
            for k in range(3):
                r = rng.uniform(22, 47) if not k else rng.uniform(6, 21)
                offset = (0, 0, 0) if not k else (rng.uniform(-39, 39), -2, rng.uniform(-39, 39))
                colour = np.array([0.82, 0.45, 0.27]) * rng.uniform(0.78, 1.15)
                height = r * rng.uniform(0.47, 0.74)
                angle = az + rng.uniform(0, 2 * np.pi)
                rim = np.c_[np.sin(angle), np.zeros_like(az), np.cos(angle)]
                rim *= rng.uniform(0.78, 1.18, (len(az), 1))
                rim[-1] = rim[0]
                profile = [(0.8, -1), (1, 0), (0.61, 0.85), (0, 1)]
                grid = np.array([centre + offset + rim * (r * w) + [0, h * height, 0] for w, h in profile])
                p, n, c = _sheet(grid[:, ::-1], colour, wrap=True)
                parts.append((p, n, c * (0.86 + 0.14 * n[:, 1:2])))
    if parts:
        return _faces(*zip(*parts))


def popup_gate():
    """The sliding roadblock in its own local space. The two sets of wires cross on opposite faces."""
    from frontend import box, stud
    for side in (-1, 1):
        yield box((side * 420, 0, 0), (70, 376, 68), 9, "a4b5df")
        yield box((side * 420, -166, 0), (95, 48, 96), 7, "63759a")
        yield box((0, side * 166, 0), (790, 44, 58), 6, "99a9d2")
        for face in (-1, 1):
            for y in (-117, 129):
                yield stud((side * 420, y, face * 35), 14, 8, "4c5980", (0, 0, face))
        for x in range(-500, 501, 80):
            lo, hi = max(-146, -390 - x), min(146, 390 - x)
            if hi <= lo:
                continue
            path = np.array([[x + y, y * side, 4 * side] for y in (lo, hi)], float)
            p, n = _tube(path, np.full(2, 4.5), 6)
            yield p, n, np.broadcast_to((0.79, 0.84, 0.97), p.shape)


def brass_posts():
    """The four posts share the moving exhibit's pivot. Keep the existing rope attachment heights."""
    profile = [(0, -135), (118, -135), (123, -131), (123, -124), (117, -118), (91, -113),
               (47, -111), (36, -103), (31, -95), (21, -91), (18, -85), (18, 30), (26, 34), (26, 42)]
    profile += [(50 * np.cos(t), 86 + 50 * np.sin(t)) for t in np.linspace(-1.05, np.pi / 2, 17)]
    t = np.linspace(0, 2 * np.pi, 33)
    rim = np.c_[np.sin(t), np.zeros_like(t), np.cos(t)]
    for x in (-845, 832):
        for z in (-837, 836):
            grid = np.array([rim * r + [x, y, z] for r, y in profile])
            p, n, c = _sheet(grid[:, ::-1], (1, 0.79, 0.24), wrap=True)
            foot = np.clip((p[:, 1:2] + 135) / 21, 0, 1)
            yield p, n, c * (0.44 + 0.56 * foot)


def street_tree():
    """Branching crowns above the existing pots and trunks."""
    from frontend import rod
    rng = np.random.default_rng(59)
    yield rod((0, -160, 0), (0, 245, 0), 33, "815337")
    for x, y, z, r in [(-115, 123, 32, 146), (98, 182, -67, 151), (48, 239, 100, 130), (-28, 381, 8, 177)]:
        yield rod((0, min(y - 176, 120), 0), (x, y, z), 22, "905d36")
        for j in range(6):
            a = j * 2 * np.pi / 5
            centre = np.array([x, y, z]) + r * np.array([0.57 * np.sin(a), rng.uniform(-0.2, 0.2), 0.57 * np.cos(a)]) if j else np.array([x, y + 0.47 * r, z])
            t = np.linspace(-np.pi / 2, np.pi / 2, 7)
            axis = centre + np.outer(np.sin(t) * r * 0.75, [0., 1., 0.])
            green = np.array([0.24, 0.69, 0.29]) * rng.uniform(0.9, 1.18)
            yield _ribbed(axis, np.cos(t) * r * 0.76, green, ribs=5, depth=0.03, sides=12)


# ---- remastered brick ground: real bevelled pavers over the game's flat painted brick
def _cross2(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _hull2(points):
    pts = sorted({(round(float(x), 3), round(float(z), 3)) for x, z in points})
    lo = []
    for p in pts:
        while len(lo) >= 2 and _cross2(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and _cross2(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    poly = np.array(lo[:-1] + up[:-1], float)
    area = sum(poly[i, 0] * poly[(i + 1) % len(poly), 1] - poly[(i + 1) % len(poly), 0] * poly[i, 1] for i in range(len(poly)))
    return poly if area > 0 else poly[::-1]


def _offset_convex(poly, d):
    out, n = [], len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        e0 = p1 - p0; e0 /= np.linalg.norm(e0)
        e1 = p2 - p1; e1 /= np.linalg.norm(e1)
        n0, n1 = np.array([-e0[1], e0[0]]), np.array([-e1[1], e1[0]])
        A = np.array([n0, n1])
        out.append(np.linalg.solve(A, [d + n0 @ p0, d + n1 @ p1]))
    return np.array(out)


def _inside_convex(p, poly, eps=1e-6):
    e = np.roll(poly, -1, 0) - poly
    v = np.asarray(p) - poly
    return bool((e[:, 0] * v[:, 1] - e[:, 1] * v[:, 0] >= -eps).all())


def _line_hit(p, q, a, b):
    d, e = q - p, b - a
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-12:
        return q
    t = ((a[0] - p[0]) * e[1] - (a[1] - p[1]) * e[0]) / den
    return p + d * float(np.clip(t, 0.0, 1.0))


def _clip_convex(subject, clip):
    """Sutherland-Hodgman clip of a convex 2D polygon to a convex CCW polygon."""
    out = [np.asarray(p, float) for p in subject]
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        if not out:
            return []
        inp, out = out, []
        for j in range(len(inp)):
            cur, prev = inp[j], inp[j - 1]
            ci, pi = _cross2(a, b, cur) >= -1e-7, _cross2(a, b, prev) >= -1e-7
            if ci:
                if not pi:
                    out.append(_line_hit(prev, cur, a, b))
                out.append(cur)
            elif pi:
                out.append(_line_hit(prev, cur, a, b))
    return out


def _pick(rng, palette):
    pal = np.asarray(palette, float)
    return np.clip(pal[rng.integers(len(pal))] * rng.uniform(0.94, 1.06) + rng.normal(0, 0.012, 3), 0, 1)


def _bev_quad(corners, normal, lift, thick, bevel, base, rng):
    """One bevelled paver over a footprint quad: flat top, chamfered rim, vertical sides below the surface."""
    corners = np.asarray(corners, float)
    normal = np.asarray(normal, float); normal /= np.linalg.norm(normal)
    c = corners.mean(0)
    top = []
    for i in range(4):
        p = corners[i]
        a, b = corners[i - 1] - p, corners[(i + 1) % 4] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < 1e-6 or lb < 1e-6:
            top.append(p.copy()); continue
        a, b = a / la, b / lb
        bis = a + b; bl = np.linalg.norm(bis)
        sin_h = np.sqrt(np.clip((1 - a @ b) / 2, 0, 1))
        shift = min(bevel / max(sin_h, 0.4), 0.42 * min(la, lb))
        top.append(p + bis / max(bl, 1e-9) * shift)
    top = np.array(top)
    top_lift = top + normal * lift
    mid = corners + normal * (lift - bevel)
    bot = corners + normal * (lift - thick)
    base = np.asarray(base, float)
    top_c = np.clip(base[None] * rng.uniform(0.96, 1.04, (4, 1)) + rng.normal(0, 0.008, (4, 3)), 0, 1)
    cham_c = np.clip(base[None] * rng.uniform(1.02, 1.07, (4, 1)) + 0.010, 0, 1)
    side_c = np.clip(np.broadcast_to(base, (4, 3)) * 0.68, 0, 1)
    P, N, C = [], [], []

    def quad(p, nv, cols):
        nv = np.asarray(nv, float); nv = nv / max(np.linalg.norm(nv), 1e-9)
        P.extend([p[0], p[1], p[2], p[0], p[2], p[3]])
        N.extend([nv, nv, nv, nv, nv, nv])
        C.extend([cols[0], cols[1], cols[2], cols[0], cols[2], cols[3]])

    quad(top_lift, normal, top_c)
    for k in range(4):
        k2 = (k + 1) % 4
        out = (mid[k] + mid[k2]) / 2 - (c + normal * (lift - bevel))
        out -= normal * (out @ normal)
        out /= max(np.linalg.norm(out), 1e-9)
        quad([top_lift[k], top_lift[k2], mid[k2], mid[k]], normal * 0.72 + out * 0.62,
             [cham_c[k], cham_c[k2], cham_c[k2], cham_c[k]])
        quad([mid[k], mid[k2], bot[k2], bot[k]], out, [side_c[k], side_c[k2], side_c[k2], side_c[k]])
    return np.array(P), np.array(N), np.array(C)


def brick_patio(faces, rng):
    """A herringbone brick lawn with a single-course raised border, over the captured flat shape."""
    pts = np.array([(p[0], p[2]) for f in faces for p in f], float)
    poly = _hull2(pts)
    base_y = float(np.median([p[1] for f in faces for p in f]))
    up = np.array([0.0, 1.0, 0.0])
    centre = poly.mean(0)
    B, gap, bw, margin = 112.0, 7.0, 116.0, 4.0
    clip_poly = _offset_convex(poly, margin + bw - 5.0)
    light = [(0.76, 0.62, 0.56), (0.82, 0.65, 0.57), (0.70, 0.55, 0.50), (0.78, 0.60, 0.54), (0.74, 0.57, 0.51)]
    dark = [(0.54, 0.26, 0.21), (0.58, 0.29, 0.22), (0.49, 0.22, 0.18), (0.42, 0.18, 0.15), (0.62, 0.33, 0.25)]
    P, N, C = [], [], []
    gy = base_y + 1.8  # sand mortar bed: any opening between the real bricks reads as a joint
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        tri = np.array([[centre[0], gy, centre[1]], [a[0], gy, a[1]], [b[0], gy, b[1]]], float)
        P.append(tri); N.append(np.tile(up, (3, 1)))
        C.append(np.tile(np.array([0.40, 0.33, 0.27]) * rng.uniform(0.94, 1.06), (3, 1)))
    a = np.radians(45.0)
    e1 = np.array([np.cos(a), np.sin(a)])
    e2 = np.array([-np.sin(a), np.cos(a)])
    p1, p2 = (poly - centre) @ e1, (poly - centre) @ e2
    for i in range(int(np.floor(p1.min() / B)) - 2, int(np.ceil(p1.max() / B)) + 2):
        for j in range(int(np.floor(p2.min() / B)) - 2, int(np.ceil(p2.max() / B)) + 2):
            d = (i + j) % 4
            if d == 0:
                c2 = centre + e1 * ((i + 1) * B) + e2 * ((j + 0.5) * B)
                ax_u, ax_v = e1, e2
            elif d == 2:
                c2 = centre + e1 * ((i + 0.5) * B) + e2 * ((j + 1) * B)
                ax_u, ax_v = e2, e1
            else:
                continue
            L, W = 2 * B - gap, B - gap
            cs = [c2 + ax_u * (su * L / 2) + ax_v * (sv * W / 2) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            cut = _clip_convex(cs, clip_poly)
            if len(cut) < 3:
                continue
            if len(cut) == 4 and all(_inside_convex(q, clip_poly) for q in cs):
                p, n, c = _bev_quad(np.array([[q[0], base_y, q[1]] for q in cs]), up, 6.5 + rng.uniform(-0.6, 0.6), 15, 4.0, _pick(rng, light), rng)
                P.append(p); N.append(n); C.append(c)
            else:
                area = 0.5 * abs(sum(cut[i][0] * cut[(i + 1) % len(cut)][1] - cut[(i + 1) % len(cut)][0] * cut[i][1] for i in range(len(cut))))
                if area < 220.0:
                    continue
                y_top = base_y + 6.5 + rng.uniform(-0.4, 0.4)
                base = _pick(rng, light)
                vc = np.clip(base[None] * rng.uniform(0.97, 1.03, (len(cut), 1)), 0, 1)
                pts3 = [np.array([q[0], y_top, q[1]]) for q in cut]
                for j in range(1, len(cut) - 1):
                    P.append(np.array([pts3[0], pts3[j], pts3[j + 1]]))
                    N.append(np.tile(up, (3, 1)))
                    C.append(np.array([vc[0], vc[j], vc[j + 1]]))
                cc = np.mean(cut, 0)
                for j in range(len(cut)):
                    a2, b2 = cut[j], cut[(j + 1) % len(cut)]
                    out = (a2 + b2) * 0.5 - cc
                    if np.linalg.norm(out) < 1e-6:
                        out = np.array([b2[1] - a2[1], -(b2[0] - a2[0])])
                    out = out / max(np.linalg.norm(out), 1e-9)
                    nv2 = np.array([out[0], 0.0, out[1]])
                    ta, tb = pts3[j], pts3[(j + 1) % len(cut)]
                    ba, bb = np.array([a2[0], base_y + 1.2, a2[1]]), np.array([b2[0], base_y + 1.2, b2[1]])
                    P.append(np.array([ta, tb, bb])); P.append(np.array([ta, bb, ba]))
                    N.append(np.tile(nv2, (3, 1))); N.append(np.tile(nv2, (3, 1)))
                    sc = np.clip(base * 0.68, 0, 1)
                    C.append(np.tile(sc, (3, 1))); C.append(np.tile(sc, (3, 1)))
    O, I = _offset_convex(poly, margin), _offset_convex(poly, margin + bw)
    nv = len(poly)
    for i in range(nv):
        o0, o1, i0, i1 = O[i], O[(i + 1) % nv], I[i], I[(i + 1) % nv]
        Le = float(np.linalg.norm(o1 - o0))
        nseg = max(1, int(round(Le / 205.0)))
        g = 5.0 / Le
        for k in range(nseg):
            t0, t1 = k / nseg, (k + 1) / nseg
            ta, tb = t0 + (g if k > 0 else 0.0), t1 - (g if k < nseg - 1 else 0.0)
            if tb - ta < 0.05:
                continue
            cs = [o0 + (o1 - o0) * ta, o0 + (o1 - o0) * tb, i0 + (i1 - i0) * tb, i0 + (i1 - i0) * ta]
            p, n, c = _bev_quad(np.array([[q[0], base_y, q[1]] for q in cs]), up, 10.5 + rng.uniform(-0.36, 0.36), 21, 5, _pick(rng, dark), rng)
            P.append(p); N.append(n); C.append(c)
    if not P:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3))
    return np.concatenate(P), np.concatenate(N), np.concatenate(C)


def _quad_pairs(faces):
    quads, i = [], 0
    while i + 1 < len(faces):
        a, b = np.asarray(faces[i]), np.asarray(faces[i + 1])
        ka = {tuple(np.round(p, 1)) for p in a}
        kb = {tuple(np.round(p, 1)) for p in b}
        if len(ka & kb) >= 2:
            seen, pts = set(), []
            for p in list(a) + list(b):
                key = tuple(np.round(p, 1))
                if key not in seen:
                    seen.add(key); pts.append(p)
            if len(pts) == 4:
                quads.append(np.array(pts))
                i += 2
                continue
        i += 1
    return quads


def brick_edging(faces, rng):
    """Bevelled brick coping along the captured sloped garden edges, with a low dark sod lip over the top."""
    dark = [(0.54, 0.26, 0.21), (0.58, 0.29, 0.22), (0.49, 0.22, 0.18), (0.42, 0.18, 0.15), (0.60, 0.36, 0.30)]
    grass = [(0.15, 0.28, 0.07), (0.12, 0.23, 0.055), (0.18, 0.31, 0.085), (0.14, 0.26, 0.065)]
    P, N, C = [], [], []
    for q4 in _quad_pairs(faces):
        order = np.argsort(-q4[:, 1])
        hi, lo = q4[order[:2]], q4[order[2:]]
        if np.linalg.norm(hi[0] - lo[0]) + np.linalg.norm(hi[1] - lo[1]) > np.linalg.norm(hi[0] - lo[1]) + np.linalg.norm(hi[1] - lo[0]):
            lo = lo[::-1]
        A, B = hi[0], hi[1]
        D, Cc = lo[0], lo[1]
        nrm = np.cross(B - A, D - A)
        if np.linalg.norm(nrm) < 1e-6:
            continue
        nrm /= np.linalg.norm(nrm)
        if nrm[1] < 0:
            nrm = -nrm

        def pt(t, s):
            return (A + (B - A) * t) * (1 - s) + (D + (Cc - D) * t) * s

        L = 0.5 * (np.linalg.norm(B - A) + np.linalg.norm(Cc - D))
        if L < 30:
            continue
        # dark mortar/soil bed under the full strip so joints never show the painted slope
        bed = np.array([pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1)]) + nrm * 1.6
        for k in (0, 1):
            tri = (0, 1, 2) if k == 0 else (0, 2, 3)
            P.append(bed[list(tri)]); N.append(np.tile(nrm, (3, 1)))
            C.append(np.tile(np.array([0.30, 0.20, 0.17]), (3, 1)))
        nseg = max(1, int(round(L / 185.0)))
        gt = 4.0 / L
        for k in range(nseg):
            t0, t1 = k / nseg + (gt / 2 if k > 0 else 0.0), (k + 1) / nseg - (gt / 2 if k < nseg - 1 else 0.0)
            corners = np.array([pt(t0, 0.0), pt(t1, 0.0), pt(t1, 1.0), pt(t0, 1.0)])
            p, n, c = _bev_quad(corners, nrm, 10.0, 24, 5, _pick(rng, dark), rng)
            P.append(p); N.append(n); C.append(c)
        # thin dark sod overhang over the top edge so it reads as turf, not a ribbon
        m = max(2, int(round(L / 44.0)))
        ts = np.linspace(0, 1, m + 1)
        depths = rng.uniform(0.02, 0.09, m + 1)
        depths[1:-1:2] += 0.045
        depths = np.clip(depths, 0.015, 0.14)
        lift_g = 10.5
        gcols = [_pick(rng, grass) for _ in range(m + 1)]
        for i in range(m):
            a0, a1 = pt(ts[i], -0.01), pt(ts[i + 1], -0.01)
            b0, b1 = pt(ts[i], depths[i]), pt(ts[i + 1], depths[i + 1])
            top4 = np.array([a0 + nrm * lift_g, a1 + nrm * lift_g, b1 + nrm * (lift_g - 1.2), b0 + nrm * (lift_g - 1.2)])
            cols4 = [gcols[i], gcols[i + 1], gcols[i + 1], gcols[i]]
            for k in (0, 1):
                tri = (0, 1, 2) if k == 0 else (0, 2, 3)
                P.append(top4[list(tri)]); N.append(np.tile(nrm, (3, 1))); C.append(np.array([cols4[j] for j in tri]))
            bot0, bot1 = b0 + nrm * (lift_g - 7.0), b1 + nrm * (lift_g - 7.0)
            wall = np.array([top4[2], top4[3], bot0, bot1])
            dn = b0 - a0
            dn = dn / max(np.linalg.norm(dn), 1e-9)
            wn = dn * 0.8 + nrm * 0.35
            wn /= np.linalg.norm(wn)
            for k in (0, 1):
                tri = (0, 1, 2) if k == 0 else (0, 2, 3)
                P.append(wall[list(tri)]); N.append(np.tile(wn, (3, 1))); C.append(np.tile(np.array([0.08, 0.17, 0.05]), (3, 1)))
    if not P:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3))
    return np.concatenate(P), np.concatenate(N), np.concatenate(C)
