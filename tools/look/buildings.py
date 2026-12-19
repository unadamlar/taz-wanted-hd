"""Modelled buildings that stand in for the game's low-poly ones. Game space (y up, 250 units = 1 m), built from
lofted rings. Each builder returns {material: (positions, normals, uvs, sRGB colours)} as triangle soup; the level
hides the game textures they replace. Every model contains the game's shape where Taz can touch it."""
import contextlib
import math
import numpy as np


class Mesh:
    def __init__(self, seed=1):
        self.parts = {}
        self.rng = np.random.default_rng(seed)
        self.frames = []

    @contextlib.contextmanager
    def at(self, origin, x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)):
        """Everything built inside is placed in this frame: three unit axes at right angles."""
        self.frames.append((np.asarray(origin, np.float64), np.array([x, y, z], np.float64)))
        try:
            yield
        finally:
            self.frames.pop()

    def tris(self, mat, p, n, c, uv=None):
        p = np.asarray(p, np.float64).reshape(-1, 3)
        n = np.asarray(n, np.float64).reshape(-1, 3)
        for o, b in reversed(self.frames):
            p, n = o + p @ b, n @ b
        c = np.broadcast_to(np.asarray(c, np.float32), p.shape) if np.ndim(c) == 1 else np.asarray(c, np.float32).reshape(-1, 3)
        uv = np.zeros((len(p), 2), np.float32) if uv is None else np.asarray(uv, np.float32).reshape(-1, 2)
        self.parts.setdefault(mat, []).append((p, n, uv, c))

    def done(self):
        return {m: tuple(np.concatenate(x) for x in zip(*v)) for m, v in self.parts.items()}

    def tone(self, colour, spread=0.04):
        """A colour nudged in brightness, so repeated stones and slates are not one flat tone."""
        return np.clip(np.asarray(colour, np.float32) * (1 + self.rng.uniform(-spread, spread)), 0, 1)

    def loft(self, mat, rings, colour, smooth=False, caps=(True, True), closed=True, uv_scale=900.0, inside=False):
        """Skins a stack of rings (k, m, 3) with quads. Faces point away from the stack's axis. `smooth` rounds the
        shading around each ring (columns, cones); along the stack it stays faceted."""
        r = np.asarray(rings, np.float64)
        k, m, _ = r.shape
        axis = r.mean(1)
        j = np.arange(m if closed else m - 1)
        j2 = (j + 1) % m
        P, N, U = [], [], []
        per = np.concatenate([[0], np.cumsum(np.linalg.norm(r[0][j2] - r[0][j], axis=1))])
        run = 0.0
        for i in range(k - 1):
            a, b, c_, d = r[i][j], r[i][j2], r[i + 1][j2], r[i + 1][j]
            fn = np.cross(b - a, d - a) + np.cross(d - c_, b - c_)
            ln = np.linalg.norm(fn, axis=1, keepdims=True)
            fn = fn / np.where(ln > 1e-9, ln, 1)
            out = (a + b + c_ + d) / 4 - (axis[i] + axis[i + 1]) / 2
            fn[((fn * out).sum(1) < 0) != inside] *= -1
            if smooth:
                vn = np.zeros((m, 3))
                np.add.at(vn, j, fn)
                np.add.at(vn, j2, fn)
                vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
                na, nb = vn[j], vn[j2]
            else:
                na = nb = fn
            step = np.linalg.norm(r[i + 1] - r[i], axis=1).mean()
            ua, ub = per[:-1][:len(j)], per[1:][:len(j)]
            for tri, nn, uu in (((a, b, c_), (na, nb, nb), ((ua, run), (ub, run), (ub, run + step))),
                                ((a, c_, d), (na, nb, na), ((ua, run), (ub, run + step), (ua, run + step)))):
                uu = [(v, u) for u, v in uu]  # the wood's grain runs along u: lay it along the stack
                P.append(np.stack(tri, 1))
                N.append(np.stack(nn, 1))
                U.append(np.stack([np.stack([np.broadcast_to(u, len(j)), np.broadcast_to(v, len(j))], 1) for u, v in uu], 1))
            run += step
        for end, ring, on in ((0, r[0], caps[0]), (1, r[-1], caps[1])):
            if not on or m < 3:
                continue
            cen = ring.mean(0)
            nn = np.cross(ring[1] - ring[0], ring[2] - ring[0])
            for q in range(3, m):  # a first corner in line with its neighbours gives no normal
                if np.linalg.norm(nn) > 1e-6:
                    break
                nn = np.cross(ring[1] - ring[0], ring[q] - ring[0])
            nn /= max(np.linalg.norm(nn), 1e-9)
            if nn @ (cen - axis.mean(0)) < 0:
                nn = -nn
            t = np.stack([np.broadcast_to(cen, (m, 3)), ring, ring[(np.arange(m) + 1) % m]], 1)
            P.append(t)
            N.append(np.broadcast_to(nn, t.shape))
            U.append(np.zeros((m, 3, 2)))
        self.tris(mat, np.concatenate(P), np.concatenate(N), colour, np.concatenate(U) / uv_scale)

    def wall(self, mat, half, height, colour, hole=None, depth=40.0, back=None, reveal=None):
        """A flat wall in the current frame's x-y plane, facing +z: half(b) is its half width at height b. `hole` is
        (left(b), right(b), bottom, top): a real opening with reveals `depth` deep and a `back` coloured panel behind."""
        def quad(p, nn, c, m=mat):
            p = np.asarray(p, float)
            self.tris(m, [p[0], p[1], p[2], p[0], p[2], p[3]], np.broadcast_to(np.asarray(nn, float), (6, 3)), c)
        z = (0, 0, 1)
        if hole is None:
            return quad([(-half(0), 0, 0), (half(0), 0, 0), (half(height), height, 0), (-half(height), height, 0)], z, colour)
        l, r, b0, b1 = hole
        quad([(-half(0), 0, 0), (half(0), 0, 0), (half(b0), b0, 0), (-half(b0), b0, 0)], z, colour)
        quad([(-half(b1), b1, 0), (half(b1), b1, 0), (half(height), height, 0), (-half(height), height, 0)], z, colour)
        quad([(-half(b0), b0, 0), (l(b0), b0, 0), (l(b1), b1, 0), (-half(b1), b1, 0)], z, colour)
        quad([(r(b0), b0, 0), (half(b0), b0, 0), (half(b1), b1, 0), (r(b1), b1, 0)], z, colour)
        rc = np.asarray(colour) * 0.8 if reveal is None else reveal
        quad([(l(b0), b0, 0), (l(b1), b1, 0), (l(b1), b1, -depth), (l(b0), b0, -depth)], (1, 0, 0), rc)
        quad([(r(b0), b0, 0), (r(b1), b1, 0), (r(b1), b1, -depth), (r(b0), b0, -depth)], (-1, 0, 0), rc)
        quad([(l(b0), b0, 0), (r(b0), b0, 0), (r(b0), b0, -depth), (l(b0), b0, -depth)], (0, 1, 0), rc)
        quad([(l(b1), b1, 0), (r(b1), b1, 0), (r(b1), b1, -depth), (l(b1), b1, -depth)], (0, -1, 0), rc)
        quad([(l(b0), b0, -depth), (r(b0), b0, -depth), (r(b1), b1, -depth), (l(b1), b1, -depth)], z, (0.07, 0.06, 0.06) if back is None else back, "prop")

    def box(self, mat, lo, hi, colour, bevel=8.0, turn=0.0, lean=None):
        """A block with chamfered edges. `turn` spins it about its centre's vertical; `lean` is a 3x3 applied after."""
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
        b = min(bevel, *(0.45 * (hi - lo)))
        x0, y0, z0 = lo
        x1, y1, z1 = hi

        def ring(y, g):
            return [(x0 + g, y, z0 + b + g), (x0 + b + g, y, z0 + g), (x1 - b - g, y, z0 + g), (x1 - g, y, z0 + b + g),
                    (x1 - g, y, z1 - b - g), (x1 - b - g, y, z1 - g), (x0 + b + g, y, z1 - g), (x0 + g, y, z1 - b - g)]
        rings = np.array([ring(y0, b), ring(y0 + b, 0), ring(y1 - b, 0), ring(y1, b)])
        cen = (lo + hi) / 2
        if turn:
            c, s = math.cos(turn), math.sin(turn)
            rings = (rings - cen) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + cen
        if lean is not None:
            rings = (rings - cen) @ np.asarray(lean).T + cen
        self.loft(mat, rings, colour)

    def frustum(self, mat, levels, colour, bevel=0.0, **kw):
        """Rectangular rings: levels are (y, cx, cz, half x, half z). `bevel` chamfers the four upright corners."""
        rings = []
        for y, cx, cz, hx, hz in levels:
            b = min(bevel, 0.45 * hx, 0.45 * hz)
            if bevel > 0:
                rings.append([(cx - hx, y, cz - hz + b), (cx - hx + b, y, cz - hz), (cx + hx - b, y, cz - hz), (cx + hx, y, cz - hz + b),
                              (cx + hx, y, cz + hz - b), (cx + hx - b, y, cz + hz), (cx - hx + b, y, cz + hz), (cx - hx, y, cz + hz - b)])
            else:
                rings.append([(cx - hx, y, cz - hz), (cx + hx, y, cz - hz), (cx + hx, y, cz + hz), (cx - hx, y, cz + hz)])
        self.loft(mat, np.array(rings), colour, **kw)

    def quad(self, mat, pts, colour, towards):
        """A flat four-sided face whose front looks along `towards`."""
        p = np.asarray(pts, float)
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(nn) < 1e-9:
            nn = np.cross(p[2] - p[0], p[3] - p[0])
        nn /= np.linalg.norm(nn)
        if nn @ np.asarray(towards, float) < 0:
            nn = -nn
        self.tris(mat, [p[0], p[1], p[2], p[0], p[2], p[3]], np.broadcast_to(nn, (6, 3)), colour)

    def crown(self, mat, centre, r_in, r_out, y0, y1, count, colour, fill=0.55, flare=0.0, cap=None):
        """Merlons round a tower top: `count` blocks, each `fill` of its share of the circle, leaning out by `flare`."""
        for i in range(count):
            a0 = (i + 0.5 - fill / 2) * 2 * math.pi / count
            arc = a0 + np.linspace(0, fill * 2 * math.pi / count, 5)
            rings = []
            for y, grow in ((y0, 0.0), (y1, flare)):
                pts = [(centre[0] + (r_out + grow) * math.cos(t), y, centre[1] + (r_out + grow) * math.sin(t)) for t in arc]
                pts += [(centre[0] + (r_in + grow) * math.cos(t), y, centre[1] + (r_in + grow) * math.sin(t)) for t in arc[::-1]]
                rings.append(pts)
            if cap:  # a weathered cap stone, a little wider
                top = np.array(rings[1])
                mid = top.mean(0)
                rings.append((top - mid) * 1.06 + mid + (0, 4, 0))
                rings.append((top - mid) * 1.06 + mid + (0, cap * 0.6, 0))
                rings.append((top - mid) * 0.8 + mid + (0, cap, 0))
            self.loft(mat, np.array(rings), self.tone(colour, 0.04))

    def arch(self, mat, w, h, stone, fill=None, proud=26.0, band=36.0, deep=40.0, sill=True, n=9):
        """A stone-framed round-headed opening in the current frame's x-y plane, foot at the origin, facing +z.
        `fill` colours a panel just in front of the wall; None leaves the opening empty."""
        pts = arch_points(w, h - w, w, n)
        inner = [np.array([x, v, 0.0]) for x, v in pts]
        outer = [np.array([x * (1 + band / w), v + (band if 0 < k < len(pts) - 1 else 0), 0.0]) for k, (x, v) in enumerate(pts)]
        for k in range(len(pts) - 1):
            q = [inner[k], inner[k + 1], outer[k + 1], outer[k]]
            self.loft(mat, np.array([[p - (0, 0, deep) for p in q], [p + (0, 0, proud) for p in q]]), self.tone(stone, 0.06))
        if fill is not None:
            self.loft("prop", np.array([[p - (0, 0, 10) for p in inner], [p + (0, 0, 4) for p in inner]]), fill, caps=(False, True))
        if sill:
            self.box(mat, (-w - band - 14, -30, -deep), (w + band + 14, 0, proud + 16), stone, bevel=8)

    def round(self, mat, centre, profile, colour, sides=24, squash=1.0, start=0.0, **kw):
        """Revolves (radius, y) pairs about the vertical through centre (x, z)."""
        a = start + np.arange(sides) * 2 * math.pi / sides
        rings = [np.stack([centre[0] + r * np.cos(a), np.full(sides, y), centre[1] + r * squash * np.sin(a)], 1) for r, y in profile]
        self.loft(mat, np.array(rings), colour, smooth=True, **kw)

    def beam(self, mat, a, b, size, colour, bevel=6.0, up=(0, 1, 0), **kw):
        """A chamfered bar from a to b; size is (across, along `up`)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        side = np.cross(d, up)
        if np.linalg.norm(side) < 1e-6:
            side = np.cross(d, (1, 0, 0))
        side /= np.linalg.norm(side)
        top = np.cross(side, d)
        w, h = size[0] / 2, size[1] / 2
        bv = min(bevel, 0.45 * w, 0.45 * h)
        sec = [(-w, -h + bv), (-w + bv, -h), (w - bv, -h), (w, -h + bv), (w, h - bv), (w - bv, h), (-w + bv, h), (-w, h - bv)]
        self.loft(mat, np.array([[q + side * s + top * t for s, t in sec] for q in (a, b)]), colour, **kw)

    def tube(self, mat, path, radius, colour, sides=10, **kw):
        """A round bar along a polyline; radius may be one number or one per point."""
        path = np.asarray(path, float)
        rad = np.broadcast_to(radius, len(path))
        rings = []
        for i, q in enumerate(path):
            d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            s = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.95 else (1, 0, 0))
            s /= np.linalg.norm(s)
            t = np.cross(d, s)
            a = np.arange(sides) * 2 * math.pi / sides
            rings.append(q + rad[i] * (np.cos(a)[:, None] * s + np.sin(a)[:, None] * t))
        self.loft(mat, np.array(rings), colour, smooth=True, **kw)

    def ball(self, mat, centre, radius, colour, sides=16, stacks=8, squash=1.0):
        t = np.linspace(0, math.pi, stacks + 1)[1:-1]
        prof = [(0.02 * radius, centre[1] - radius * squash)] + [(radius * math.sin(x), centre[1] - radius * squash * math.cos(x)) for x in t] + [(0.02 * radius, centre[1] + radius * squash)]
        a = np.arange(sides) * 2 * math.pi / sides
        rings = np.array([np.stack([centre[0] + r * np.cos(a), np.full(sides, y), centre[2] + r * np.sin(a)], 1) for r, y in prof])
        k, m, _ = rings.shape
        # smooth both ways: a sphere's normal is its direction from the centre
        j, j2 = np.arange(m), (np.arange(m) + 1) % m
        P, N = [], []
        sc = np.array([1, 1 / squash, 1])
        for i in range(k - 1):
            a_, b_, c_, d_ = rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]
            for tri in ((a_, b_, c_), (a_, c_, d_)):
                t3 = np.stack(tri, 1)
                nn = (t3 - np.asarray(centre)) * sc
                P.append(t3)
                N.append(nn / np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9))
        self.tris(mat, np.concatenate(P), np.concatenate(N), colour)


def srgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def slate_roof(M, mat, apex, eave_y, hx, hz, colour, courses=9, lip=22.0, tiles=9):
    """A hipped roof of overlapping slate courses, each slate its own slab, with capped hips."""
    ax, ay, az = apex
    for side in range(4):
        # this face's eave runs along `along`, the roof climbs against `out`
        out = np.array([(0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)][side], float)
        along = np.array([(1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1)][side], float)
        half, reach = (hx, hz) if side % 2 == 0 else (hz, hx)
        slope = np.array([0, ay - eave_y, 0]) - out * reach          # eave midpoint to apex
        nrm = np.cross(along, slope)
        nrm /= np.linalg.norm(nrm)
        if nrm[1] < 0:
            nrm = -nrm
        base = np.array([ax, eave_y, az]) + out * reach
        for c in range(courses):
            t0, t1 = c / courses, min(1.0, (c + 1.35) / courses)
            w0, w1 = half * (1 - t0), half * (1 - t1)
            n = max(1, round(tiles * (1 - t0)))
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                gap = 5.0
                lo = [base + slope * t0 + along * (w0 * (2 * f0 - 1) + gap), base + slope * t0 + along * (w0 * (2 * f1 - 1) - gap),
                      base + slope * t1 + along * (w1 * (2 * f1 - 1) - gap), base + slope * t1 + along * (w1 * (2 * f0 - 1) + gap)]
                lift = nrm * lip
                tilt = nrm * (lip * 0.9)
                top = [lo[0] + lift + tilt, lo[1] + lift + tilt, lo[2] + lift * 0.25, lo[3] + lift * 0.25]
                under = [q - nrm * 6 for q in lo]
                M.loft(mat, np.array([under, top]), M.tone(colour, 0.09))
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # hip caps
        a, b = np.array([ax + sx * hx, eave_y, az + sz * hz]), np.array([ax, ay, az])
        up = np.array([sx * (ay - eave_y) / hx, 2.0, sz * (ay - eave_y) / hz])
        up /= np.linalg.norm(up)
        M.beam(mat, a + up * lip * 1.4, b + up * lip * 1.4, (46, 30), np.asarray(colour) * 0.8, up=up)


def thatch(M, mat, e0, e1, r1, r0, colour, courses=3, strips=34, thick=64.0, ragged=70.0):
    """One roof slope of reed thatch between an eave edge e0-e1 and a ridge edge r0-r1: overlapping courses of
    narrow bundles, each ending at its own length, so the edge is ragged straw instead of a painted zigzag."""
    e0, e1, r0, r1 = (np.asarray(q, float) for q in (e0, e1, r0, r1))
    nrm = np.cross(e1 - e0, r0 - e0)
    nrm /= np.linalg.norm(nrm)
    if nrm[1] < 0:
        nrm = -nrm

    def at(u, v):
        return (e0 + (e1 - e0) * u) * (1 - v) + (r0 + (r1 - r0) * u) * v
    for c in range(courses):
        v0, v1 = c / courses, min(1.0, (c + 1.3) / courses)
        cuts = np.sort(np.concatenate([[0, 1], M.rng.uniform(0, 1, strips - 1)]))
        cuts = np.linspace(0, 1, strips + 1) * 0.6 + cuts * 0.4
        for a, b in zip(cuts[:-1], cuts[1:]):
            down = M.rng.uniform(0, ragged) / np.linalg.norm(at(0.5, 1) - at(0.5, 0))
            t = thick * M.rng.uniform(0.8, 1.15)
            lo = [at(a, v0 - down), at(b, v0 - down)]
            hi = [at(a, v1), at(b, v1)]
            lift = nrm * (thick * 0.25)
            ring0 = [lo[0] + lift, lo[1] + lift, lo[1] + lift + nrm * t, lo[0] + lift + nrm * t]
            ring1 = [hi[0], hi[1], hi[1] + nrm * t * 0.45, hi[0] + nrm * t * 0.45]
            M.loft(mat, np.array([ring0, ring1]), M.tone(colour, 0.15))


def arch_points(w, spring, rise, n=9):
    """Half-width w, straight sides up to `spring`, then a round or pointed head `rise` high: (x, y) from left foot to right foot."""
    a = np.linspace(math.pi, 0, n)
    return [(-w, 0.0)] + [(w * math.cos(t), spring + rise * math.sin(t)) for t in a] + [(w, 0.0)]


def merge_quads(tris):
    """Pairs triangles that share an edge and nearly a plane into quads: (bottom left, bottom right, top right, top left)
    reading along the face's longer horizontal run. Triangles without a partner are left out."""
    def key(v):
        return tuple(np.round(v, 0))
    left, quads = list(range(len(tris))), []
    nrm = [np.cross(t[1] - t[0], t[2] - t[0]) for t in tris]
    nrm = [n / max(np.linalg.norm(n), 1e-9) for n in nrm]
    while left:
        i = left.pop()
        ki = {key(v) for v in tris[i]}
        for j in left:
            kj = {key(v) for v in tris[j]}
            if len(ki & kj) == 2 and abs(nrm[i] @ nrm[j]) > 0.9:
                pts = np.array(list(ki | kj))
                if len(pts) != 4:
                    continue
                left.remove(j)
                lo = pts[np.argsort(pts[:, 1])]
                d = lo[1] - lo[0]
                ax = 0 if abs(d[0]) >= abs(d[2]) else 2
                b = sorted(lo[:2], key=lambda q: q[ax])
                t = sorted(lo[2:], key=lambda q: q[ax])
                quads.append(np.array([b[0], b[1], t[1], t[0]]))
                break
    return quads


class Face:
    """A four-cornered game face to lay shallow ornament on: at(u, v, off) is a point u along, v up, `off` out of it."""
    def __init__(self, quad, towards):
        self.q = np.asarray(quad, float)
        n = np.cross(self.q[1] - self.q[0], self.q[3] - self.q[0])
        n /= np.linalg.norm(n)
        self.n = n if n @ np.asarray(towards, float) >= 0 else -n
        self.w = np.linalg.norm(self.q[1] - self.q[0])
        self.h = np.linalg.norm(self.q[3] - self.q[0])

    def at(self, u, v, off=0.0):
        a, b, c, d = self.q
        return (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + self.n * off

    def slab(self, M, mat, u0, u1, v0, v1, off, colour, base=0.0):
        """A flat block lying on the face: its front and four edges."""
        f = [self.at(u0, v0, off), self.at(u1, v0, off), self.at(u1, v1, off), self.at(u0, v1, off)]
        g = [self.at(u0, v0, base), self.at(u1, v0, base), self.at(u1, v1, base), self.at(u0, v1, base)]
        M.quad(mat, f, colour, self.n)
        mid = sum(f) / 4
        for k in range(4):
            e = [g[k], g[(k + 1) % 4], f[(k + 1) % 4], f[k]]
            M.quad(mat, e, np.asarray(colour) * 0.86, sum(e) / 4 - mid)

    def fret(self, M, mat, u, v0, v1, width, off, colour, base=0.0, steps=3, up=False):
        """A stepped carving, widest at the top (or at the foot with `up`): what the game painted as a flat triangle."""
        for k in range(steps):
            hw = width / 2 * (steps - k) / steps / self.w
            a, b = (v0 + (v1 - v0) * k / steps, v0 + (v1 - v0) * (k + 1) / steps) if up else (v1 - (v1 - v0) * (k + 1) / steps, v1 - (v1 - v0) * k / steps)
            self.slab(M, mat, u - hw, u + hw, a, b, off, colour, base)

    def stud(self, M, mat, u, v, size, off, colour, base=0.0):
        """A four-sided pointed stone, set on its corner."""
        c, du, dv = self.at(u, v, off), size / self.w, size / self.h
        ring = [self.at(u - du, v, base), self.at(u, v - dv, base), self.at(u + du, v, base), self.at(u, v + dv, base)]
        for k in range(4):
            tri = np.array([ring[k], ring[(k + 1) % 4], c])
            nn = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            nn /= np.linalg.norm(nn)
            M.tris(mat, tri, np.broadcast_to(nn if nn @ self.n > 0 else -nn, (3, 3)), M.tone(colour, 0.06))


def watchtower(cfg):
    """The zoo's guard tower: flared brick shaft with real quoins, a corbelled plaster lookout, timber posts and a slate roof.
    Out of Taz's reach behind the pitch wall, so only its place and size are kept."""
    M = Mesh(7)
    cx, cz = -1742.5, -14308.0
    y0, y1, y2, y3 = -4335.0, -2807.0, -2387.0, -2159.0   # ground, top of shaft, top of flare, top of parapet
    b0, b1, b2 = (510.0, 402.0), (627.0, 495.0), (720.0, 588.0)
    stone, plaster, brick = srgb("#d8cfbf"), srgb("#f1ece2"), np.array([1.0, 0.93, 0.9])
    timber, slate, dark, brass = srgb("#8a5a34"), srgb("#3d4d92"), srgb("#1d1b22"), srgb("#d9a441")

    def half(y):  # the shaft's half sizes at a height
        t = (y - y0) / (y1 - y0)
        return b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t

    M.frustum("brick", [(y0, cx, cz, *b0), (y1, cx, cz, *b1)], brick, caps=(False, False))
    M.frustum("d_stone", [(y0 - 30, cx, cz, b0[0] + 70, b0[1] + 70), (y0 + 150, cx, cz, b0[0] + 70, b0[1] + 70),
                          (y0 + 215, cx, cz, b0[0] + 22, b0[1] + 22)], stone, bevel=24)
    n_q = 13
    for i in range(n_q):  # quoins: long and short blocks alternate up each corner, and swap faces
        ya, yb = y0 + 215 + (y1 - 60 - y0 - 215) * i / n_q, y0 + 215 + (y1 - 60 - y0 - 215) * (i + 1) / n_q
        hx, hz = half((ya + yb) / 2)
        for sx in (-1, 1):
            for sz in (-1, 1):
                lx, lz = (150, 95) if (i + (sx * sz > 0)) % 2 else (95, 150)
                px, pz = cx + sx * (hx + 14), cz + sz * (hz + 14)
                M.box("d_stone", (min(px, px - sx * lx), ya + 5, min(pz, pz - sz * lz)), (max(px, px - sx * lx), yb - 5, max(pz, pz - sz * lz)), M.tone(stone, 0.06), bevel=12)

    def opening(y, w, h, face, kind="window"):
        """A stone-framed arched opening set into a shaft face: 0 front (+z), 1 right (+x), 3 left (-x)."""
        hx, hz = half(y + h / 2)
        o = np.array([(0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)][face], float)
        al = np.array([(1, 0, 0), (0, 0, -1), (-1, 0, 0), (0, 0, 1)][face], float)
        cen = np.array([cx, y, cz]) + o * ((hz if face % 2 == 0 else hx) + 6)
        pts = arch_points(w, h - w, w)
        inner = [cen + al * x + np.array([0, v, 0]) for x, v in pts]
        outer = [cen + al * x * (1 + 34 / w) + np.array([0, v + (34 if 0 < k < len(pts) - 1 else 0), 0]) for k, (x, v) in enumerate(pts)]
        for k in range(len(pts) - 1):  # frame stones
            q = [inner[k], inner[k + 1], outer[k + 1], outer[k]]
            M.loft("d_stone", np.array([[p - o * 40 for p in q], [p + o * 26 for p in q]]), M.tone(stone, 0.06))
        back = [p + o * 4 for p in inner]
        if kind == "door":  # plank door with iron straps and a ring
            M.loft("wood", np.array([[p - o * 30 for p in back], back]), timber * 0.9, caps=(False, True), uv_scale=300)
            for v in (0.25, 0.7):
                M.beam("iron", cen - al * (w - 12) + np.array([0, h * v, 0]) + o * 9, cen + al * (w - 12) + np.array([0, h * v, 0]) + o * 9, (22, 10), dark, up=o)
            M.ball("prop", cen + al * (w * 0.55) + np.array([0, h * 0.45, 0]) + o * 14, 14, brass)
        else:
            M.loft("prop", np.array([[p - o * 30 for p in back], back]), dark, caps=(False, True))
            M.beam("iron", cen + np.array([0, 4, 0]) + o * 8, cen + np.array([0, h - 6, 0]) + o * 8, (10, 10), dark)
            M.beam("iron", cen - al * w + np.array([0, (h - w) * 0.55, 0]) + o * 8, cen + al * w + np.array([0, (h - w) * 0.55, 0]) + o * 8, (10, 10), dark, up=o)
            M.box("d_stone", cen - al * (w + 50) - o * 30 + np.array([0, -34, 0]), cen + al * (w + 50) + o * 40 + np.array([0, 0, 0]), stone, bevel=8)  # sill

    opening(y0 + 215, 125, 420, 0, "door")
    opening(-3420, 62, 250, 0)
    opening(-3150, 62, 250, 1)
    opening(-3150, 62, 250, 3)
    opening(-3700, 62, 250, 2)

    # string course, corbels, then the lookout's flared plaster skirt and parapet
    M.frustum("d_stone", [(y1 - 70, cx, cz, b1[0] + 10, b1[1] + 10), (y1 - 50, cx, cz, b1[0] + 44, b1[1] + 44),
                          (y1 + 6, cx, cz, b1[0] + 44, b1[1] + 44), (y1 + 26, cx, cz, b1[0] + 16, b1[1] + 16)], stone, bevel=10)
    for face in range(4):
        o = np.array([(0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)][face], float)
        al = np.array([(1, 0, 0), (0, 0, -1), (-1, 0, 0), (0, 0, 1)][face], float)
        reach, span = (b1[1], b1[0]) if face % 2 == 0 else (b1[0], b1[1])
        n = 4 if face % 2 == 0 else 3
        for i in range(n):  # stone consoles carrying the flare
            f = (i + 0.5) / n * 2 - 1
            p = np.array([cx, 0, cz]) + o * (reach + 6) + al * (span - 150) * f
            prof = [(y1 + 20, 10), (y1 + 60, 50), (y1 + 190, 66), (y1 + 300, 96), (y1 + 330, 100)]
            M.loft("d_stone", np.array([[p + al * a_ + o * d_ + np.array([0, y_, 0]) for a_, d_ in ((-40, -20), (40, -20), (40, d), (-40, d))] for y_, d in prof]),
                   M.tone(stone, 0.05))
    M.frustum("d_stone", [(y1 + 20, cx, cz, b1[0] + 4, b1[1] + 4), (y1 + 290, cx, cz, b1[0] + 66, b1[1] + 66),
                          (y2, cx, cz, b2[0] + 6, b2[1] + 6)], plaster, bevel=26, caps=(False, False))
    wall = 74.0
    M.frustum("d_stone", [(y2, cx, cz, b2[0] + 6, b2[1] + 6), (y3, cx, cz, b2[0] + 6, b2[1] + 6)], plaster, bevel=26, caps=(False, False))
    M.frustum("d_stone", [(y3, cx, cz, b2[0] + 6 - wall, b2[1] + 6 - wall), (y2 + 70, cx, cz, b2[0] + 6 - wall, b2[1] + 6 - wall)], plaster * 0.93, bevel=10, caps=(False, False))
    M.frustum("wood", [(y2 + 60, cx, cz, b2[0] - wall + 8, b2[1] - wall + 8), (y2 + 72, cx, cz, b2[0] - wall + 8, b2[1] - wall + 8)], timber, caps=(False, True))
    for sx, sz, lx, lz in ((0, 1, b2[0] + 52, 62), (0, -1, b2[0] + 52, 62), (1, 0, 62, b2[1] + 52), (-1, 0, 62, b2[1] + 52)):  # coping
        px, pz = cx + sx * (b2[0] + 6 - wall / 2), cz + sz * (b2[1] + 6 - wall / 2)
        M.box("d_stone", (px - lx, y3 - 6, pz - lz), (px + lx, y3 + 50, pz + lz), stone, bevel=16)

    # timber frame: corner posts seated cleanly on top of the stone coping, stopping inside the ring beam
    eave, apex = -1630.0, -951.0
    hx, hz = b2[0] + 6 - wall / 2, b2[1] + 6 - wall / 2  # centred on the 124-wide stone coping
    post = [(cx + sx * hx, cz + sz * hz) for sx in (-1, 1) for sz in (-1, 1)]
    for px, pz in post:
        M.box("d_stone", (px - 52, y3 + 46, pz - 52), (px + 52, y3 + 76, pz + 52), stone * 0.96, bevel=8)  # post plinth on coping
        M.beam("wood", (px, y3 + 72, pz), (px, eave - 10, pz), (84, 84), timber, bevel=10, up=(0, 0, 1))
        for dx, dz in ((-np.sign(px - cx), 0), (0, -np.sign(pz - cz))):  # knee braces
            M.beam("wood", (px, eave - 280, pz), (px + dx * 280, eave - 16, pz + dz * 280), (52, 52), timber * 0.92, bevel=8,
                   up=(dz, 0, dx) if dx else (1, 0, 0))
    for a, b in (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))):  # ring beam
        ext = 150
        p, q = np.array([cx + a[0] * hx, eave - 10, cz + a[1] * hz]), np.array([cx + b[0] * hx, eave - 10, cz + b[1] * hz])
        d = (q - p) / np.linalg.norm(q - p)
        M.beam("wood", p - d * ext, q + d * ext, (76, 96), timber * 0.95, bevel=10)
    rx, rz = 990.0, 870.0
    for i in range(7):  # rafter tails showing under the eave
        f = (i + 0.5) / 7 * 2 - 1
        for s in (-1, 1):
            M.beam("wood", (cx + f * (hx + 60), eave + 60, cz + s * (hz - 40)), (cx + f * (rx - 60), eave - 6, cz + s * (rz - 22)), (40, 56), timber * 0.85)
            M.beam("wood", (cx + s * (hx - 40), eave + 60, cz + f * (hz + 60)), (cx + s * (rx - 22), eave - 6, cz + f * (rz - 60)), (40, 56), timber * 0.85)
    M.frustum("wood", [(eave + 8, cx, cz, rx - 10, rz - 10), (apex - 40, cx, cz, 6, 6)], timber * 0.7, caps=(False, False))  # boarding under the slates
    slate_roof(M, "d_stone", (cx, apex, cz), eave, rx, rz, slate)
    M.round("prop", (cx, cz), [(46, apex - 40), (62, apex + 10), (30, apex + 40), (20, apex + 120)], brass, sides=12)
    M.ball("prop", (cx, apex + 160, cz), 52, brass)
    M.tube("iron", [(cx, apex + 200, cz), (cx, apex + 520, cz)], [9, 5], dark, sides=6)
    flag = srgb("#d83a2e")  # pennant
    a, b, c = np.array([cx, apex + 500, cz]), np.array([cx, apex + 380, cz]), np.array([cx + 330, apex + 440, cz + 40])
    nn = np.cross(b - a, c - a)
    M.tris("prop", [a, b, c], np.broadcast_to(nn / np.linalg.norm(nn), (3, 3)), flag)

    # searchlight on the parapet's front corner, aimed down at the hub
    lx, lz = cx + b2[0] - 150, cz + b2[1] + 6 - wall / 2
    M.tube("iron", [(lx, y3 + 40, lz), (lx, y3 + 190, lz)], 16, dark, sides=8)
    aim = np.array([-0.25, -0.42, 1.0])
    aim /= np.linalg.norm(aim)
    c0 = np.array([lx, y3 + 250, lz])
    M.tube("prop", [c0 - aim * 90, c0 - aim * 50, c0 + aim * 70, c0 + aim * 95], [40, 74, 88, 94], srgb("#4a5560"), sides=14, caps=(True, False))
    M.tube("prop", [c0 + aim * 76, c0 + aim * 80], [84, 84], srgb("#f3e6b0"), sides=14)

    # ladder up the right side
    hx0, hz0 = half(y0 + 215)
    for dz in (-70, 70):
        M.beam("wood", (cx + hx0 + 60, y0 + 150, cz + dz), (cx + b1[0] + 70, y1 - 60, cz + dz), (30, 44), timber * 0.9, bevel=5, up=(1, 0, 0))
    for i in range(14):
        t = (i + 0.5) / 14
        x = cx + hx0 + 60 + (b1[0] + 10 - hx0) * t
        M.tube("wood", [(x, y0 + 150 + (y1 - 210 - y0) * t, cz - 70), (x, y0 + 150 + (y1 - 210 - y0) * t, cz + 70)], 13, timber, sides=6)
    return M.done()


def kennel(cfg):
    """The keeper's hut: a crooked plaster cottage on a stone footing with a timber frame, a stable door whose top hatch
    stands open, a shuttered back window, a stovepipe and a red reed thatch. Walls keep the game's planes."""
    M = Mesh(11)
    f, s = np.array([0.6623, 0.0, 0.7492]), np.array([0.7492, 0.0, -0.6623])
    G, EV, AP = -3915.0, -3345.0, -2776.0
    ls, lf = (383 - 295) / 570.0, (374 - 258) / 570.0
    plaster, stone, timber, red = srgb("#f1e7dc"), srgb("#cfc6b6"), srgb("#8b5a36"), srgb("#93382b")
    dark, knob, tin = srgb("#1c1512"), srgb("#b9b9b4"), srgb("#59626b")

    def hw(y):
        return 295 + ls * (y - G)

    def hd(y):
        return 258 + lf * (y - G)

    with M.at((-6633.0, 0.0, -6287.0), s, (0, 1, 0), f):
        top = EV + 96
        c, sn = 1 / math.hypot(lf, 1), lf / math.hypot(lf, 1)
        cs, ss = 1 / math.hypot(ls, 1), ls / math.hypot(ls, 1)
        H = (top - G) / c

        def dw(b):  # the door's half width up the wall
            return 150 + 35 * b / 500.0
        FRONT = ((0, G, hd(G)), (1, 0, 0), (0, c, sn), (0, -sn, c))
        BACK = ((0, G, -hd(G)), (-1, 0, 0), (0, c, -sn), (0, -sn, -c))
        with M.at(*FRONT):
            M.wall("d_stone", lambda b: hw(G + b * c), H, plaster, hole=(lambda b: -dw(b), dw, 40, 524), depth=60)
        with M.at(*BACK):
            M.wall("d_stone", lambda b: hw(G + b * c), H, plaster, hole=(lambda b: -120, lambda b: 120, 290, 500), depth=50, back=(0.1, 0.13, 0.18))
        for sx in (-1, 1):
            with M.at((sx * hw(G), G, 0), (0, 0, -sx), (sx * ss, cs, 0), (sx * cs, -ss, 0)):
                M.wall("d_stone", lambda b: hd(G + b * cs), (top - G) / cs, plaster)
        for sz in (1, -1):  # gables
            tri = np.array([(-hw(EV), EV, sz * hd(EV)), (hw(EV), EV, sz * hd(EV)), (0, AP, sz * hd(AP))])
            nn = np.array([0, -lf, sz]) / math.hypot(lf, 1)
            M.tris("d_stone", tri, np.broadcast_to(nn, (3, 3)), plaster)
        M.frustum("d_stone", [(G - 40, 0, 0, hw(G) + 15, hd(G) + 15), (G + 58, 0, 0, hw(G + 58) + 15, hd(G + 58) + 15),
                              (G + 78, 0, 0, hw(G + 78) + 3, hd(G + 78) + 3)], stone, bevel=14, caps=(False, False))
        for sx in (-1, 1):
            for sz in (-1, 1):  # corner posts follow the lean
                M.beam("wood", (sx * (hw(G + 70) - 8), G + 70, sz * (hd(G + 70) - 8)), (sx * (hw(top) - 8), top, sz * (hd(top) - 8)), (48, 48), timber, up=(0, 0, 1))
            M.beam("wood", (sx * (hw(EV) + 2), EV - 24, -hd(EV) - 10), (sx * (hw(EV) + 2), EV - 24, hd(EV) + 10), (30, 52), timber * 0.95)  # wall plates
        for sz in (-1, 1):
            z = sz * (hd(EV) + 2)
            M.beam("wood", (-hw(EV) - 14, EV - 24, z), (hw(EV) + 14, EV - 24, z), (30, 56), timber, up=(0, 1, 0))  # tie beam
            for sx in (-1, 1):  # barge boards
                M.beam("wood", (sx * (hw(EV) + 70), EV - 60, sz * (hd(EV - 60) + 16)), (0, AP + 36, sz * (hd(AP) + 16)), (64, 26), timber * 0.9, up=(0, 0, sz))
            M.beam("wood", (0, EV, sz * (hd(EV) + 4)), (0, AP - 30, sz * (hd(AP - 30) + 4)), (40, 24), timber, up=(0, 0, sz))  # king post

        # red thatch, overhanging all round, with a rolled ridge held by rope
        eave, ridge = (500.0, -3434.0), -2690.0
        for sx in (-1, 1):
            thatch(M, "d_stone", (sx * eave[0], eave[1], -480), (sx * eave[0], eave[1], 480), (0, ridge, 640), (0, ridge, -640), red)
        for sx in (-1, 1):
            thatch(M, "d_stone", (sx * 150, ridge - 150, -655), (sx * 150, ridge - 150, 655), (-sx * 12, ridge + 72, 668), (-sx * 12, ridge + 72, -668), red * 0.86,
                   courses=1, strips=40, thick=40, ragged=45)
        for z in (-560, -280, 0, 280, 560):  # hazel rods pinning the ridge
            for sx in (-1, 1):
                M.tube("prop", [(sx * 140, ridge - 96, z), (0, ridge + 122, z)], 9, srgb("#c9ad74"), sides=6)

        # stovepipe through the right slope
        M.tube("prop", [(270, -3120, -170), (270, -2880, -170), (300, -2790, -170), (330, -2620, -170)], 36, tin, sides=10)
        M.round("prop", (330, -170), [(64, -2625), (64, -2610), (8, -2560)], tin * 0.8, sides=10)
        M.tube("prop", [(270, -3030, -170), (270, -3010, -170)], 44, tin * 0.7, sides=10)

        # stable door in the front wall: frame, plank lower leaf with its knob, and the open hatch above it
        with M.at(*FRONT):
            for sx in (-1, 1):
                M.beam("wood", (sx * (dw(0) + 22), 40, 6), (sx * (dw(520) + 22), 520, 6), (46, 44), timber, up=(0, 0, 1))
            M.beam("wood", (-236, 528, 8), (236, 548, 8), (52, 48), timber, up=(0, 0, 1))
            M.box("d_stone", (-220, -30, 0), (220, 44, 70), stone, bevel=12)  # doorstep
            n_pl = 5
            for i in range(n_pl):
                a0, a1 = -1 + 2 * i / n_pl, -1 + 2 * (i + 1) / n_pl
                M.loft("wood", np.array([[(a0 * dw(46) + 3, 46, -8), (a1 * dw(46) - 3, 46, -8), (a1 * dw(46) - 3, 46, 10), (a0 * dw(46) + 3, 46, 10)],
                                         [(a0 * dw(270) + 3, 270, -8), (a1 * dw(270) - 3, 270, -8), (a1 * dw(270) - 3, 270, 10), (a0 * dw(270) + 3, 270, 10)]]),
                       M.tone(timber * 1.12, 0.08), uv_scale=300)
            for b in (90, 276):
                M.beam("wood", (-dw(b) + 4, b, 16), (dw(b) - 4, b, 16), (34, 16), timber * 0.85, up=(0, 0, 1))
            M.ball("prop", (dw(160) * 0.62, 165, 30), 22, knob)
            # the hatch leaf, swung out on the right post
            hinge, ang = np.array([dw(400) + 4, 0, 26]), math.radians(62)
            with M.at(hinge, (math.cos(ang), 0, math.sin(ang)), (0, 1, 0), (-math.sin(ang), 0, math.cos(ang))):
                for i in range(4):
                    M.box("wood", (-300 + i * 75 + 3, 282, -8), (-300 + (i + 1) * 75 - 3, 512, 8), M.tone(timber * 1.12, 0.08), bevel=4)
                for b in (320, 474):
                    M.box("wood", (-296, b - 15, 8), (-4, b + 15, 22), timber * 0.85, bevel=4)
        # back window: frame, cross bar, sill and one open shutter
        with M.at(*BACK):
            for a in (-131, 131):
                M.beam("wood", (a, 268, 6), (a, 522, 6), (36, 40), timber, up=(0, 0, 1))
            for b in (500 + 11, ):
                M.beam("wood", (-150, b, 6), (150, b, 6), (36, 40), timber, up=(0, 0, 1))
            M.box("wood", (-170, 250, -6), (170, 284, 46), timber * 0.92, bevel=6)
            M.beam("wood", (0, 284, -4), (0, 500, -4), (18, 18), timber * 0.9, up=(0, 0, 1))
            M.beam("wood", (-120, 395, -4), (120, 395, -4), (18, 18), timber * 0.9, up=(0, 0, 1))
            for i in range(3):
                M.box("wood", (152 + i * 62 + 2, 286, 4), (152 + (i + 1) * 62 - 2, 506, 18), M.tone(timber * 1.12, 0.08), bevel=4)
            for b in (330, 462):
                M.box("wood", (156, b - 13, 18), (334, b + 13, 30), timber * 0.85, bevel=4)
    return M.done()


def castle(cfg):
    """The aquarium's sandcastle gatehouse: leaning rose walls on a wet base, round corner turrets, a stone gate arch and
    tunnel between the gate cheeks, a corbelled battlement and a round keep with its own crown. The game's flag, pole,
    banner, chains and chain holes stay."""
    M = Mesh(23)
    rose, pale, wet, lilac, cap, navy = srgb("#de3f72"), srgb("#eb568a"), srgb("#b5315c"), srgb("#d6d2f2"), srgb("#b3ace0"), srgb("#10143a")
    Y0, Y1, Y2, Y3 = -3895.0, -3075.0, -2880.0, -2665.0   # ledge, roof terrace, crenel sill, merlon tops
    FLOOR = -4295.0
    FACES = (((0, 0, 1), (1, 0, 0)), ((1, 0, 0), (0, 0, -1)), ((0, 0, -1), (-1, 0, 0)), ((-1, 0, 0), (0, 0, 1)))  # outward, along

    def half(y):  # the upper walls lean out as they rise
        return 912.5 + (y - Y0) * 70.0 / (Y1 - Y0)

    def W(face, a, y, d=0.0):
        o, al = (np.array(v, float) for v in FACES[face])
        return o * (half(y) + d) + al * a + np.array([0.0, y, 0.0])

    def wall_frame(face, a, y):
        """A frame lying on a leaning wall: x along it, y up it, z out of it."""
        o, al = (np.array(v, float) for v in FACES[face])
        t = 70.0 / (Y1 - Y0)
        c, sn = 1 / math.hypot(t, 1), t / math.hypot(t, 1)
        return W(face, a, y), al, o * sn + np.array([0, c, 0]), o * c - np.array([0, sn, 0])

    with M.at((-1717.5, 0.0, 8587.5), (1, 0, 0), (0, 1, 0), (0, 0, -1)):
        # wet lower block with a battered skirt at the waterline
        M.frustum("d_stone", [(-5050, 0, 0, 1075, 1075), (-4600, 0, 0, 1075, 1075), (-4400, 0, 0, 990, 990), (FLOOR - 4, 0, 0, 990, 990)], wet, caps=(False, False))
        for face in (1, 2, 3):  # the front stays open above the bridge: the gate's cheeks and tunnel stand there
            o, al = (np.array(v, float) for v in FACES[face])
            M.quad("d_stone", [o * 990 + al * a_ + (0, y_, 0) for a_, y_ in ((-990, FLOOR - 4), (990, FLOOR - 4), (990, Y0 - 30), (-990, Y0 - 30))], wet, o)
        for face in (1, 2, 3):  # stone water table along the ledge
            o, al = (np.array(v, float) for v in FACES[face])
            M.beam("d_stone", o * 968 - al * 1010 + (0, Y0 - 14, 0), o * 968 + al * 1010 + (0, Y0 - 14, 0), (78, 70), lilac, bevel=18)
        # upper walls
        gate_w, spring, rise = 400.0, -3610.0, 400.0
        gx = -7.5   # the gate's centre line
        for face in (1, 2, 3):
            M.quad("d_stone", [W(face, -half(Y0), Y0), W(face, half(Y0), Y0), W(face, half(Y1), Y1), W(face, -half(Y1), Y1)], rose, FACES[face][0])
        pts = [(gx + x, Y0 + v) for x, v in arch_points(gate_w, spring - Y0, rise, 13)]
        M.quad("d_stone", [W(0, -half(Y0), Y0), W(0, gx - gate_w, Y0), W(0, gx - gate_w, Y1), W(0, -half(Y1), Y1)], rose, (0, 0, 1))
        M.quad("d_stone", [W(0, gx + gate_w, Y0), W(0, half(Y0), Y0), W(0, half(Y1), Y1), W(0, gx + gate_w, Y1)], rose, (0, 0, 1))
        for (xa, ya), (xb, yb) in zip(pts[1:-2], pts[2:-1]):
            M.quad("d_stone", [W(0, xa, ya), W(0, xb, yb), W(0, xb, Y1), W(0, xa, Y1)], rose, (0, 0, 1))
        M.quad("d_stone", [(-half(Y1), Y1, -half(Y1)), (half(Y1), Y1, -half(Y1)), (half(Y1), Y1, half(Y1)), (-half(Y1), Y1, half(Y1))], lilac * 0.92, (0, 1, 0))

        # gate: cheeks either side, a deep stone arch between them, and the tunnel narrowing to the dark door
        for x0, x1 in ((-1012.5, gx - gate_w - 8), (gx + gate_w + 8, 1017.5)):
            M.box("d_stone", (x0, FLOOR - 60, 600), (x1, Y0 - 34, 1018), lilac, bevel=10)
            M.box("d_stone", (x0 - 16, Y0 - 44, 590), (x1 + (16 if x1 > 0 else 0) - (0 if x1 > 0 else 0), Y0, 1034), cap, bevel=16)
            M.box("d_stone", (x0 - 10, FLOOR - 60, 1000), (x1, FLOOR + 70, 1030), cap, bevel=12)
        ring_f = [(gx + x, FLOOR + v) for x, v in arch_points(gate_w, spring - FLOOR, rise, 13)]
        ring_b = [(gx + 0.0 + x, FLOOR + v) for x, v in arch_points(262.5, 518.0, 262.5, 13)]
        zf, zb, zd = 1012.0, -322.5, -372.5
        dusk = rose * 0.5
        M.loft("d_stone", np.array([[(x, y, zf) for x, y in ring_f], [(x, y, 600.0) for x, y in ring_f]]), lilac * 0.85, caps=(False, False), inside=True, closed=False)
        M.loft("d_stone", np.array([[(x, y, 600.0) for x, y in ring_f], [(x, y, zb) for x, y in ring_b]]), dusk, caps=(False, False), inside=True, closed=False)
        M.loft("d_stone", np.array([[(x, y, zb) for x, y in ring_b], [(x, y, zd) for x, y in ring_b]]), lilac * 0.6, caps=(False, False), inside=True, closed=False)
        M.tris("prop", [q for k in range(1, len(ring_b) - 1) for q in ((ring_b[0][0], ring_b[0][1], zd), (ring_b[k][0], ring_b[k][1], zd), (ring_b[k + 1][0], ring_b[k + 1][1], zd))],
               np.broadcast_to((0.0, 0.0, 1.0), (3 * (len(ring_b) - 2), 3)), navy)
        M.quad("d_stone", [(gx - gate_w - 8, FLOOR + 1, 1034), (gx + gate_w + 8, FLOOR + 1, 1034), (gx + gate_w + 8, FLOOR + 1, 600), (gx - gate_w - 8, FLOOR + 1, 600)], lilac * 0.8, (0, 1, 0))
        M.quad("d_stone", [(gx - gate_w - 8, FLOOR + 1, 600), (gx + gate_w + 8, FLOOR + 1, 600), (gx + 270, FLOOR + 1, zd), (gx - 270, FLOOR + 1, zd)], lilac * 0.8, (0, 1, 0))
        n_v = len(ring_f) - 1
        for k in range(n_v):  # voussoirs of the gate arch, above the cheeks
            (xa, ya), (xb, yb) = ring_f[k], ring_f[k + 1]
            if max(ya, yb) <= Y0 - 30:
                continue
            ya, yb = max(ya, Y0 - 40), max(yb, Y0 - 40)
            def out(x, y):
                d = np.array([x - gx, max(y - spring, 0.0)])
                d = d / max(np.linalg.norm(d), 1e-9) if y > spring else np.array([np.sign(x - gx), 0.0])
                return x + d[0] * 96, y + d[1] * 96
            (xc, yc), (xd, yd) = out(xb, yb), out(xa, ya)
            key = 30 if k == n_v // 2 else 0
            M.loft("d_stone", np.array([[(xa, ya, 880), (xb, yb, 880), (xc, yc, 880), (xd, yd, 880)],
                                        [(xa, ya, 1020 + key), (xb, yb, 1020 + key), (xc, yc, 1020 + key), (xd, yd, 1020 + key)]]), M.tone(lilac if k % 2 else cap, 0.04))

        # corner turrets, banded, rising through the battlement to their own small crowns
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = (sx * 985.0, sz * 985.0)
                M.round("d_stone", c, [(210, -4700), (210, -4470), (172, -4330), (172, Y2 - 60), (215, Y2 + 60), (215, Y3 - 40)], pale, sides=20, caps=(False, False))
                for y in (-3560, -3180):
                    M.round("d_stone", c, [(176, y - 34), (192, y - 22), (192, y + 22), (176, y + 34)], lilac, sides=20, caps=(False, False))
                M.round("d_stone", c, [(215, Y3 - 44), (238, Y3 - 30), (238, Y3 + 10), (150, Y3 + 10)], lilac, sides=20, caps=(False, False))
                M.round("d_stone", c, [(150, Y3 - 60), (4, Y3 - 60)], lilac * 0.9, sides=20, caps=(False, False))
                M.crown("d_stone", c, 150, 238, Y3 + 6, Y3 + 150, 7, lilac, flare=14, cap=30)

        # battlement: corbels carrying a stone walk, then leaning merlons with cap stones
        for face in range(4):
            o, al = (np.array(v, float) for v in FACES[face])
            n_c = 11
            for i in range(n_c):
                a = (i + 0.5) / n_c * 2 - 1
                p0 = al * a * 800 + (0, 0, 0)
                prof = [(Y1 - 150, 6), (Y1 - 96, 60), (Y1 - 40, 132), (Y1 + 20, 150)]
                M.loft("d_stone", np.array([[o * (half(y) - 14) + p0 + al * w_ + (0, y, 0) for w_ in (-44, 44)] + [o * (half(y) + d) + p0 + al * w_ + (0, y, 0) for w_ in (44, -44)] for y, d in prof]),
                       M.tone(lilac, 0.05))
            M.beam("d_stone", o * 1040 - al * 1150 + (0, (Y1 + Y2) / 2 + 4, 0), o * 1040 + al * 1150 + (0, (Y1 + Y2) / 2 + 4, 0), (224, Y2 - Y1 - 16), lilac, bevel=20)
            for a0, a1 in ((-452, -148), (148, 452)):
                mid, hw_ = (a0 + a1) / 2, (a1 - a0) / 2
                lv = []
                for y, grow, shrink in ((Y2 - 6, 0, 0), (Y3, 65, 0), (Y3 + 6, 78, -12), (Y3 + 30, 78, -12), (Y3 + 62, 60, 26)):
                    cen = o * (1033.5 + grow) + al * mid
                    hx, hz = (hw_ - shrink, 103.5 - shrink) if face % 2 == 0 else (103.5 - shrink, hw_ - shrink)
                    lv.append((y, cen[0], cen[2], hx, hz))
                M.frustum("d_stone", lv[:2], M.tone(lilac, 0.04), bevel=14)
                M.frustum("d_stone", lv[2:], cap, bevel=14)

        # chain holes: stone frames round the game's dark squares
        for a in (-702.5, 722.5):
            with M.at(*wall_frame(0, a, -3388.0)):
                for lo, hi in (((-160, -150, 0), (-122, 150, 40)), ((122, -150, 0), (160, 150, 40)), ((-160, 118, 0), (160, 156, 44)), ((-170, -160, 0), (170, -118, 52))):
                    M.box("d_stone", lo, hi, M.tone(lilac, 0.05), bevel=9)
        # arrow slits on the sides and back
        for face, spots in ((1, (-430, 430)), (3, (-430, 430)), (2, (-520, 0, 520))):
            for a in spots:
                with M.at(*wall_frame(face, a, -3640.0)):
                    M.arch("d_stone", 36, 300, lilac, fill=navy, proud=22, band=30)

        # the keep: round, tapering, with a stone base ring, a belt, a tall window and a corbelled crown
        K = (-7.5, 27.5)
        M.round("d_stone", K, [(590, Y1 - 10), (418, -2215)], rose, sides=32, caps=(False, False))
        M.round("d_stone", K, [(628, Y1 - 6), (628, Y1 + 44), (596, Y1 + 90)], lilac, sides=32, caps=(False, False))
        M.round("d_stone", K, [(516, -2700), (526, -2684), (518, -2640), (504, -2626)], lilac, sides=32, caps=(False, False))
        t = (590 - 418) / (Y1 + 2215.0)
        c, sn = 1 / math.hypot(t, 1), t / math.hypot(t, 1)
        r0 = 590 + t * (Y1 - -2990)
        with M.at((K[0], -2990, K[1] + r0 + 2), (1, 0, 0), (0, c, -sn), (0, sn, c)):
            M.arch("d_stone", 70, 420, lilac, fill=navy, proud=30, band=40)
        for ang in (math.radians(160), math.radians(20), math.radians(-90)):  # slits round the back
            ca, sa = math.cos(ang), math.sin(ang)
            r1 = 590 + t * (Y1 - -2900)
            with M.at((K[0] + ca * (r1 + 2), -2900, K[1] + sa * (r1 + 2)), (-sa, 0, ca), (-ca * sn, c, -sa * sn), (ca * c, sn, sa * c)):
                M.arch("d_stone", 30, 240, lilac, fill=navy, proud=20, band=26)
        M.round("d_stone", K, [(418, -2235), (452, -2205), (560, -2060), (640, -1995), (640, -1960)], lilac, sides=32, caps=(False, False))
        for i in range(16):  # small corbels under the crown
            a = (i + 0.5) * 2 * math.pi / 16
            ca, sa = math.cos(a), math.sin(a)
            with M.at((K[0] + ca * 480, -2150, K[1] + sa * 480), (-sa, 0, ca), (0, 1, 0), (ca, 0, sa)):
                M.loft("d_stone", np.array([[(-30, 0, -40), (30, 0, -40), (30, 0, 10), (-30, 0, 10)], [(-30, 90, -40), (30, 90, -40), (30, 90, 92), (-30, 90, 92)],
                                            [(-30, 150, -40), (30, 150, -40), (30, 150, 150), (-30, 150, 150)]]), M.tone(cap, 0.05))
        M.round("d_stone", K, [(640, -1960), (640, -1790), (486, -1790), (486, -1960)], lilac, sides=32, caps=(False, False))
        M.round("d_stone", K, [(486, -1962), (4, -1962)], lilac * 0.9, sides=32, caps=(False, False))
        M.crown("d_stone", K, 486, 640, -1794, -1580, 8, lilac, flare=22, cap=44)
    return M.done()


def leaf(M, root, axis, side, length, width, colour, droop=0.3, fold=0.4):
    """A broad jungle leaf folded along its midrib, with paler veins: flat facets, both sides. axis runs stalk to tip."""
    axis, side = np.asarray(axis, float) / np.linalg.norm(axis), np.asarray(side, float) / np.linalg.norm(side)
    up = np.cross(side, axis)
    up = up / np.linalg.norm(up) * (1 if up[1] >= 0 else -1)
    t = np.linspace(0, 1, 10)[:, None]
    ac = np.array([-1, -0.5, 0, 0.5, 1.0])[None, :]
    half = width / 2 * np.sin(np.pi * np.clip(t, 0.02, 1) ** 0.75) ** 0.8
    spine = np.asarray(root, float) + t * length * axis - (droop * length * t ** 2) * up
    g = spine[:, None] + (half * ac)[..., None] * side + (fold * half * np.abs(ac))[..., None] * up
    base = np.asarray(colour, float)
    i, j = np.mgrid[:9, :4]
    quad = np.stack([g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]], 2).reshape(-1, 4, 3)
    shade = (0.94 + 0.09 * (i % 2) + np.where((j == 1) | (j == 2), 0.1, 0.0)).reshape(-1, 1)   # vein bands, lighter by the midrib
    nn = np.cross(quad[:, 1] - quad[:, 0], quad[:, 3] - quad[:, 0]) + np.cross(quad[:, 3] - quad[:, 2], quad[:, 1] - quad[:, 2])
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    nn[nn @ up < 0] *= -1
    tri = quad[:, [0, 1, 2, 0, 2, 3]]
    for sgn, tone in ((1, 1.0), (-1, 0.72)):
        M.tris("prop", (tri - sgn * 1.5 * nn[:, None]).reshape(-1, 3), np.repeat(nn * sgn, 6, 0), np.repeat(np.clip(base * shade * tone, 0, 1), 6, 0))


def leaves(M, root, spread, lift, n, length, width, colour, droop=0.3, start=0.0, arc=2 * math.pi):
    """A tuft of leaves fanning out from a point: `spread` and `lift` set how flat they lie."""
    for k in range(n):
        a = start + arc * (k + 0.5) / n + M.rng.uniform(-0.15, 0.15)
        leaf(M, root, (math.cos(a) * spread, lift * M.rng.uniform(0.8, 1.2), math.sin(a) * spread), (-math.sin(a), 0.0, math.cos(a)),
             length * M.rng.uniform(0.8, 1.1), width, M.tone(colour, 0.1), droop=droop)


def temple(cfg):
    """The safari gate: plinths with urns, the stair risers and a colonnade of four stepped pylons under stone lintels.
    Where Taz can touch (plinths, risers, the walls beside the pond) the game's own faces are redrawn as stone and carry
    carving a few units deep; the pylons and lintels above his reach are new shapes. The painted purple triangles are
    stepped stone inlay, the painted leaves real ones."""
    M = Mesh(31)
    stone, pale, band, dark = srgb("#d3c8e8"), srgb("#e4dcf2"), srgb("#9f89c6"), srgb("#4a2c76")
    soil, green = srgb("#3a2a22"), srgb("#3f9a3a")
    ZC = -1456.0
    BAYS = (10137.0, 13555.0, 16971.0, 20384.0)   # where each pylon's foot starts
    PLINTHS = ((6522.5, -633.0, -3545.0), (6522.5, -2310.0, -3545.0), (8674.5, -539.5, -3419.0), (8674.5, -2387.5, -3419.0))  # centre x, z, top
    tris = []
    for f in cfg["game"]:
        f = np.asarray(f, float)
        tris += [f[[0, k, k + 1]] for k in range(1, len(f) - 1)]
    walls, plinths, risers = [], [], []
    for t in tris:
        c, size = t.mean(0), np.ptp(t, 0)
        if c[0] > 9100:
            if t[:, 1].max() <= -3020:
                walls.append(t)
        elif size[1] > 500:
            plinths.append(t)
        elif size[1] < 130 and (size[0] < 1 or size[2] < 100) and max(size[0], size[2]) > 500:
            risers.append(t)

    def away(t, c):
        n = np.cross(t[1] - t[0], t[2] - t[0])
        n /= max(np.linalg.norm(n), 1e-9)
        return n if n @ (t.mean(0) - c) >= 0 else -n

    def body(c):  # the middle of the wall a point belongs to
        bx = min(BAYS, key=lambda b: abs(c[0] - b - 500)) + 500
        return np.array([bx, -3450.0, ZC + math.copysign(1240.0, c[2] - ZC)])

    def box_of(c):
        px, pz, top = min(PLINTHS, key=lambda q: abs(c[0] - q[0]) + abs(c[2] - q[1]))
        return np.array([px, top - 460, pz])

    def riser_out(t):
        return np.array([-1.0, 0, 0]) if np.ptp(t[:, 0]) < 1 else np.array([0, 0, math.copysign(1.0, t[:, 2].mean() - ZC)])

    for group, out, col in ((walls, lambda t: away(t, body(t.mean(0))), stone), (plinths, lambda t: away(t, box_of(t.mean(0))), stone),
                            (risers, riser_out, pale)):
        for t in group:
            M.tris("d_stone", t, np.broadcast_to(out(t), (3, 3)), col, t[:, [0, 1]] / 900.0 + t[:, [2, 2]] / 900.0)

    def frieze(F, v0, v1, step, width, proud, skip=None):
        """A purple band with stepped inlay at a steady spacing along the face."""
        F.slab(M, "d_stone", 0.0, 1.0, v0, v1, proud, band)
        n = max(1, int(F.w // step))
        for i in range(n):
            u = (i + 0.5) / n
            if skip is None or not skip(u):
                F.fret(M, "d_stone", u, v0 + 0.12 * (v1 - v0), v1 - 0.12 * (v1 - v0), width, proud * 2.2, dark, base=proud)

    def diamond(F, u, v, size, proud, base=0.0):
        """A stepped rhombus with a pale stud in its middle."""
        dv = size / F.h
        F.fret(M, "d_stone", u, v - dv, v, 2 * size, proud, dark, base=base, up=True)
        F.fret(M, "d_stone", u, v, v + dv, 2 * size, proud, dark, base=base)
        F.stud(M, "d_stone", u, v, size * 0.3, proud + size * 0.14, pale, base=proud)

    # the walls beside the pond: base course, frieze, coping; a stepped rhombus under each pylon
    for q in merge_quads(walls):
        c = q.mean(0)
        s = math.copysign(1.0, c[2] - ZC)
        inner = abs(c[2] - ZC) < 1250
        F = Face(q, (0, 0, -s if inner else s))
        if abs(F.n[0]) > 0.5 or F.w < 200:
            continue
        F.slab(M, "d_stone", 0.0, 1.0, 0.0, 0.085, 5.0, stone * 0.88)
        frieze(F, 0.68, 0.84, 235.0, 150.0, 2.5)
        top = [F.at(0, 1, 6) - (0, 36, 0), F.at(1, 1, 6) - (0, 36, 0)]
        M.beam("d_stone", top[0], top[1], (64, 72), pale, bevel=16)
        if 700 < F.w < 850 and any(abs(c[0] - b - 385) < 60 for b in BAYS):
            diamond(F, 0.5, 0.36, 120.0, 6.0)

    # plinths: base course, frieze, a cap that keeps the top's height, leaves climbing the two outer faces, and an urn
    for q in merge_quads(plinths):
        cen = box_of(q.mean(0))
        F = Face(q, q.mean(0) - cen)
        F.slab(M, "d_stone", 0.0, 1.0, 0.0, 0.1, 6.0, stone * 0.88)
        frieze(F, 0.66, 0.82, 270.0, 160.0, 3.0)
        if F.n[0] < -0.5 or F.n[2] * (cen[2] - ZC) > 0.5:
            t_ = (F.q[1] - F.q[0]) / F.w
            for lean_, ln, wd in ((-0.75, 300, 170), (-0.36, 430, 210), (0.0, 520, 230), (0.36, 430, 210), (0.75, 300, 170)):
                leaf(M, F.at(0.5, 0.1, 8) + t_ * lean_ * 110, np.array([0, 1.0, 0]) + t_ * lean_ + F.n * 0.08, t_, ln, wd, M.tone(green, 0.1), droop=0.13)
    for (px, pz, top), ux in zip(PLINTHS, (6589.0, 6589.0, 8741.0, 8741.0)):
        hx, hz = 419.5, 268.0
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):  # cap: a splayed slab whose top is the game's top
            o = np.array([(a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2])
            ring = lambda g, y: [(px + a[0] * (hx + g), y, pz + a[1] * (hz + g)), (px + b[0] * (hx + g), y, pz + b[1] * (hz + g))]
            lo, mid, hi, inn = ring(0, top - 92), ring(30, top - 60), ring(30, top), ring(0, top)
            for r0, r1, tw in ((lo, mid, o - (0, 0.6, 0)), (mid, hi, o), (hi, inn, (0, 1, 0))):
                M.quad("d_stone", [r0[0], r0[1], r1[1], r1[0]], pale, tw)
        px = ux
        M.round("d_stone", (px, pz), [(165, top), (172, top + 24), (120, top + 50), (138, top + 74), (224, top + 132), (262, top + 255), (250, top + 330),
                                     (232, top + 372), (252, top + 392), (258, top + 410), (240, top + 424)], pale, sides=24, caps=(False, False))
        M.round("d_stone", (px, pz), [(240, top + 424), (206, top + 418), (200, top + 384)], pale * 0.9, sides=24, caps=(False, False), inside=True)
        M.round("prop", (px, pz), [(200, top + 386), (3, top + 392)], soil, sides=24, caps=(False, False), inside=True)
        M.round("d_stone", (px, pz), [(262, top + 226), (269, top + 236), (269, top + 284), (260, top + 294)], band, sides=24, caps=(False, False))

    # stair risers: a purple course with a row of dentils
    for q in merge_quads(risers):
        t = (q[0] + q[1] + q[2] + q[3]) / 4
        F = Face(q, (-1, 0, 0) if np.ptp(q[:, 0]) < 1 else (0, 0, math.copysign(1.0, t[2] - ZC)))
        F.slab(M, "d_stone", 0.0, 1.0, 0.22, 0.8, 2.0, band)
        n = max(1, int(F.w // 150))
        for i in range(n):
            u = (i + 0.5) / n
            F.slab(M, "d_stone", u - 34 / F.w, u + 34 / F.w, 0.34, 0.68, 5.0, dark, base=2.0)

    # pylons and lintels, out of reach
    cx = 500.0
    for bay in BAYS:
        for s in (1, -1):
            with M.at((bay, 0.0, ZC), (1, 0, 0), (0, 1, 0), (0, 0, s)):
                for y0, y1, hx, w0, w1 in ((-3044, -2700, 860, 880, 1440), (-2700, -2350, 700, 865, 1400), (-2350, -1990, 540, 845, 1340)):
                    wc, hw = (w0 + w1) / 2, (w1 - w0) / 2
                    M.frustum("d_stone", [(y0, cx, wc, hx, hw), (y1 - 40, cx, wc - 10, hx - 22, hw - 8)], M.tone(stone, 0.03), bevel=26, caps=(False, False))
                    M.box("d_stone", (cx - hx - 2, y1 - 46, w0 - 28), (cx + hx + 2, y1 + 10, w1 + 12), pale, bevel=16)
                    for sx in (-1, 1):
                        F = Face([(cx + sx * hx, y0, w0 + 40), (cx + sx * hx, y0, w1 - 40), (cx + sx * (hx - 22), y1 - 46, w1 - 58), (cx + sx * (hx - 22), y1 - 46, w0 + 22)], (sx, 0, 0))
                        frieze(F, 0.42, 0.78, 240.0, 150.0, 7.0)
                    for sw, wf, wt in ((-1, w0, w0 - 2), (1, w1, w1 - 18)):
                        F = Face([(cx - hx + 40, y0, wf), (cx + hx - 40, y0, wf), (cx + hx - 62, y1 - 46, wt), (cx - hx + 62, y1 - 46, wt)], (0, 0, sw))
                        frieze(F, 0.42, 0.78, 240.0, 150.0, 7.0, skip=lambda u, hx=hx: abs(u - 0.5) * 2 * hx < 250 and hx < 600)
                ya, yb, ca, cb, ha, hb, xa, xb = -1990.0, -1010.0, 1085.0, 960.0, 245.0, 225.0, 310.0, 255.0
                M.frustum("d_stone", [(ya - 30, cx, ca, xa, ha), (yb, cx, cb, xb, hb)], stone, bevel=30, caps=(False, False))
                faces = [Face([(cx + sx * xa, ya, ca - ha + 40), (cx + sx * xa, ya, ca + ha - 40), (cx + sx * xb, yb, cb + hb - 40), (cx + sx * xb, yb, cb - hb + 40)], (sx, 0, 0)) for sx in (-1, 1)]
                faces += [Face([(cx - xa + 40, ya, ca + sw * ha), (cx + xa - 40, ya, ca + sw * ha), (cx + xb - 40, yb, cb + sw * hb), (cx - xb + 40, yb, cb + sw * hb)], (0, 0, sw)) for sw in (-1, 1)]
                for F in faces:
                    F.slab(M, "d_stone", 0.2, 0.8, 0.05, 0.95, 8.0, band)
                    for v in (0.2, 0.5, 0.8):
                        diamond(F, 0.5, v, 96.0, 22.0, base=8.0)
                M.frustum("d_stone", [(yb, cx, cb, xb, hb), (yb + 50, cx, cb, 320, 290), (yb + 95, cx, cb, 320, 290), (yb + 110, cx, cb, 300, 270)], pale, bevel=20, caps=(False, True))
                for sx in (-1, 1):
                    for sw in (-1, 1):  # a roof comb of four stepped blocks
                        ox, ow = cx + sx * 230, cb + sw * 200
                        M.box("d_stone", (ox - 56, yb + 104, ow - 56), (ox + 56, yb + 200, ow + 56), stone, bevel=12)
                        M.box("d_stone", (ox - 34, yb + 196, ow - 34), (ox + 34, yb + 262, ow + 34), pale, bevel=10)
                leaves(M, (cx, yb + 112, cb), 1.0, 0.75, 7, 600, 250, green, droop=0.55)
                for sx in (-1, 1):  # tufts where the tower meets its top step
                    leaves(M, (cx + sx * (xa + 60), ya + 14, ca), 1.0, 0.9, 3, 420, 200, green, droop=0.4, start=(0 if sx > 0 else math.pi) - 1.0, arc=2.0)
        with M.at((bay, 0.0, ZC)):
            M.box("d_stone", (cx - 240, -1400, -860), (cx + 240, -1130, 860), stone, bevel=28)
            M.box("d_stone", (cx - 190, -1136, -600), (cx + 190, -1076, 600), pale, bevel=14)
            M.box("d_stone", (cx - 275, -1500, -190), (cx + 275, -1010, 190), pale, bevel=24)
            for sx in (-1, 1):
                F = Face([(cx + sx * 240, -1385, -700), (cx + sx * 240, -1385, 700), (cx + sx * 240, -1145, 700), (cx + sx * 240, -1145, -700)], (sx, 0, 0))
                frieze(F, 0.18, 0.82, 230.0, 160.0, 7.0, skip=lambda u: abs(u - 0.5) < 0.16)
                F = Face([(cx + sx * 275, -1500, -190), (cx + sx * 275, -1500, 190), (cx + sx * 275, -1010, 190), (cx + sx * 275, -1010, -190)], (sx, 0, 0))
                F.slab(M, "d_stone", 0.12, 0.88, 0.1, 0.9, 8.0, band)
                diamond(F, 0.5, 0.5, 130.0, 24.0, base=8.0)
            for sw in (-1, 1):
                for k, (w_in, y_lo, hx) in enumerate(((520, -1520, 215), (620, -1640, 195), (710, -1760, 175))):  # corbels stepping down to each pylon
                    M.box("d_stone", (cx - hx, y_lo, sw * w_in), (cx + hx, y_lo + 124, sw * 840), M.tone(pale if k % 2 else stone, 0.03), bevel=16)
                leaves(M, (cx, -1090, sw * 230), 1.0, 0.5, 3, 520, 230, green, droop=0.5, start=(0 if sw > 0 else math.pi) + math.pi / 2 - 0.9, arc=1.8)
    return M.done()



def safari_temple_roof(cfg):
    """Zooney Tunes' entrance hall: a hipped stone roof over the three open portals, upper walls closing the bays
    above the low side walls, and end panels under the hips, with purple triangle inlay like the arch bands.
    Game space: x across the hall, z along it (outer portal at -8250, exit gate at -14900), y up."""
    M = Mesh(53)
    stone, pale, band, dark = srgb("#d3c8e8"), srgb("#e4dcf2"), srgb("#9f89c6"), srgb("#4a2c76")
    under, top, moss = srgb("#c9bee2"), srgb("#ded4f0"), srgb("#3f9a3a")
    cx = -4979.0
    hx = 1705.0              # eave half width, x -6684 .. -3274
    zf, zb = -7900.0, -15350.0
    zrf, zrb = zf - 1000.0, zb + 1000.0   # ridge ends (the hips)
    y_ue, y_ru = 3030.0, 3830.0           # eaves and ridge, underside
    thick = 150.0
    y_ut, y_rt = y_ue + thick, y_ru + thick

    def frac(x, z):
        side = 1.0 - abs(x - cx) / hx
        front = (z - zf) / (zrf - zf)
        back = (zb - z) / (zb - zrb)
        return max(0.0, min(side, front, back))

    def pt(x, z, below=False, off=0.0):
        f = frac(x, z)
        if below:
            return np.array([x, y_ue + (y_ru - y_ue) * f + off, z])
        return np.array([x, y_ut + (y_rt - y_ut) * f + off, z])

    def face(pts, colour, up):
        p = [np.asarray(q, float) for q in pts]
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        nn /= max(np.linalg.norm(nn), 1e-9)
        if nn[1] * (1 if up else -1) < 0:
            nn = -nn
        for k in range(1, len(p) - 1):
            M.tris("d_stone", [p[0], p[k], p[k + 1]], np.tile(nn, (3, 1)), colour)

    # Eave corners and ridge ends, top and underside.
    A, B = (cx - hx, zf), (cx + hx, zf)
    C, D = (cx + hx, zb), (cx - hx, zb)
    rf, rb = (cx, zrf), (cx, zrb)
    # Top slopes.
    face([pt(*A), pt(*D), pt(*rb), pt(*rf)], top, True)
    face([pt(*B), pt(*C), pt(*rb), pt(*rf)], top, True)
    face([pt(*A), pt(*B), pt(*rf)], top, True)
    face([pt(*D), pt(*C), pt(*rb)], top, True)
    # Ceiling slopes.
    face([pt(*A, below=True), pt(*D, below=True), pt(*rb, below=True), pt(*rf, below=True)], under, False)
    face([pt(*B, below=True), pt(*C, below=True), pt(*rb, below=True), pt(*rf, below=True)], under, False)
    face([pt(*A, below=True), pt(*B, below=True), pt(*rf, below=True)], under, False)
    face([pt(*D, below=True), pt(*C, below=True), pt(*rb, below=True)], under, False)
    # Eave fascia around the four sides.
    for a, b, nrm in ((A, B, (0, 0, 1)), (B, C, (1, 0, 0)), (C, D, (0, 0, -1)), (D, A, (-1, 0, 0))):
        top0, top1 = pt(*a), pt(*b)
        bot0, bot1 = pt(*a, below=True), pt(*b, below=True)
        p = [top0, top1, bot1, bot0]
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        nn /= max(np.linalg.norm(nn), 1e-9)
        if nn @ np.asarray(nrm, float) < 0:
            nn = -nn
        M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(nn, (6, 1)),
               pale)
        # A purple drip band under the eave lip, on the vertical fascia.
        q = [p[0] - (0, 44, 0), p[1] - (0, 44, 0), p[1] - (0, 92, 0), p[0] - (0, 92, 0)]
        q = [q[0] + nn * 5, q[1] + nn * 5, q[2] + nn * 5, q[3] + nn * 5]
        M.tris("d_stone", [q[0], q[1], q[2], q[0], q[2], q[3]], np.tile(nn, (6, 1)),
               np.tile(band, (6, 1)))

    # Purple stepping triangles along the eaves, top and ceiling, on all four slopes.
    def tri(p1, p2, p3, colour, below, off):
        face([pt(*p1, below=below, off=off), pt(*p2, below=below, off=off), pt(*p3, below=below, off=off)],
             colour, not below)

    for below, off in ((False, 9.0), (True, -9.0)):
        # Long sides: bases near the eave, tips toward the ridge.
        for sgn, xe in ((-1, cx - hx), (1, cx + hx)):
            z = zf - 430.0
            while z > zb + 430.0:
                if z - 170 > zrb and z + 170 < zrf:
                    d_base, d_tip = 520.0, 250.0
                    xb, xt = xe - sgn * d_base, xe - sgn * d_tip
                    tri((xb, z - 150), (xb, z + 150), (xt, z), dark, below, off)
                    tri((xb - sgn * 110, z - 90), (xb - sgn * 110, z + 90), (xb - sgn * 10, z), band, below, off)
                z -= 430.0
        # Hip ends: three triangles across each end, tips toward the ridge.
        for z_e, sgn in ((zf, 1), (zb, -1)):
            for xo in (-620.0, 0.0, 620.0):
                zb0 = z_e - sgn * 520.0
                zt = z_e - sgn * 250.0
                tri((cx + xo - 170, zb0), (cx + xo + 170, zb0), (cx + xo, zt), dark, below, off)
                tri((cx + xo - 70, zb0 - sgn * 110), (cx + xo + 70, zb0 - sgn * 110), (cx + xo, zb0 - sgn * 10), band, below, off)

    # Ridge beam, hip beams and a stepped crest at each end of the ridge.
    M.beam("d_stone", pt(cx, zrf - 80) + (0, 30, 0), pt(cx, zrb + 80) + (0, 30, 0), (170, 90), pale, bevel=20)
    for xe, ze, xr, zr_ in ((cx - hx, zf, cx, zrf), (cx + hx, zf, cx, zrf), (cx - hx, zb, cx, zrb), (cx + hx, zb, cx, zrb)):
        a = np.array([xe, y_ut, ze]) + (0, 20, 0)
        b = np.array([xr, y_rt, zr_]) + (0, 20, 0)
        M.beam("d_stone", a, b, (74, 58), stone * 0.92, bevel=12)
    for zc in (zrf, zrb):
        M.box("d_stone", (cx - 190, y_rt - 10, zc - 190), (cx + 190, y_rt + 120, zc + 190), pale, bevel=18)
        M.box("d_stone", (cx - 120, y_rt + 108, zc - 120), (cx + 120, y_rt + 240, zc + 120), stone, bevel=14)
        M.box("d_stone", (cx - 58, y_rt + 228, zc - 58), (cx + 58, y_rt + 340, zc + 58), pale, bevel=10)
        leaves(M, (cx, y_rt + 332, zc), 0.8, 1.3, 5, 260, 115, moss, droop=0.35)
    # A little moss and leaves on the hips, where the roof meets the arches.
    for xe, ze in ((cx - hx, zf), (cx + hx, zf), (cx - hx, zb), (cx + hx, zb)):
        leaves(M, (xe + (70 if xe < cx else -70), y_ut + 30, ze + (90 if ze > zrb else -90)),
               1.2, 0.45, 4, 230, 100, moss, droop=0.55)

    # Upper side walls: the old low walls only reach ~830 high between the portals, so these continue from
    # inside that wall up to the roof, leaning in like the original buttress faces, full length so the portal
    # piers stand in front of them.
    def wall(x_out, x_in0, x_in1, normal):
        side_top = 1.0 - abs(x_in1 - cx) / hx
        side_out = 1.0 - abs(x_out - cx) / hx
        y_bot, y_knee = 780.0, 1950.0
        nrm_in = np.array(normal, float)
        nrm_out = -nrm_in
        zs = {zf, zb, zrf, zrb}
        for sf in (side_top, side_out):
            zc1 = zf + sf * (zrf - zf)
            zc2 = zb - sf * (zb - zrb)
            zs |= {z for z in (zc1, zc2) if zb < z < zf}
        zs = sorted(zs, reverse=True)
        for z0, z1 in zip(zs, zs[1:]):
            # inner face: slanted lower part, then vertical to just inside the roof slab
            yt0, yt1 = pt(x_in1, z0, True, 58)[1], pt(x_in1, z1, True, 58)[1]
            lower = [np.array([x_in0, y_bot, z0]), np.array([x_in1, y_knee, z0]), np.array([x_in1, y_knee, z1]), np.array([x_in0, y_bot, z1])]
            upper = [np.array([x_in1, y_knee, z0]), np.array([x_in1, yt0, z0]), np.array([x_in1, yt1, z1]), np.array([x_in1, y_knee, z1])]
            for p, col in ((lower, stone), (upper, stone)):
                nn = np.cross(p[1] - p[0], p[2] - p[0])
                nn /= max(np.linalg.norm(nn), 1e-9)
                if nn @ nrm_in < 0:
                    nn = -nn
                M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(nn, (6, 1)), np.tile(col, (6, 1)))
            # outer face, vertical, pale like the exterior of the portals
            ot0, ot1 = pt(x_out, z0, True, 58)[1], pt(x_out, z1, True, 58)[1]
            p = [np.array([x_out, y_bot, z0]), np.array([x_out, ot0, z0]), np.array([x_out, ot1, z1]), np.array([x_out, y_bot, z1])]
            nn = np.cross(p[1] - p[0], p[2] - p[0])
            nn /= max(np.linalg.norm(nn), 1e-9)
            if nn @ nrm_out < 0:
                nn = -nn
            M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(nn, (6, 1)), np.tile(pale, (6, 1)))
        # Inner frieze: a purple band and a row of dark triangles just below it, proud but still behind the
        # portal faces so those keep their own carving.
        xf = x_in1 + (7.0 if nrm_in[0] > 0 else -7.0)
        band_y = 2220.0
        for z0 in np.arange(zf - 320.0, zb + 320.0, -360.0):
            z1 = max(zb, z0 - 360.0)
            if z0 - 360.0 < zb:
                z1 = zb
            p = [np.array([xf, band_y, z0]), np.array([xf, band_y + 70.0, z0]),
                 np.array([xf, band_y + 70.0, z1]), np.array([xf, band_y, z1])]
            nn = np.cross(p[1] - p[0], p[2] - p[0])
            nn /= max(np.linalg.norm(nn), 1e-9)
            if nn @ nrm_in < 0:
                nn = -nn
            M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(nn, (6, 1)), np.tile(band, (6, 1)))
            zm = (z0 + z1) / 2
            pp = [np.array([xf, band_y, z0 + 25.0]), np.array([xf, band_y, z1 - 25.0]),
                  np.array([xf, band_y - 215.0, zm])]
            n2 = np.cross(pp[1] - pp[0], pp[2] - pp[0])
            n2 /= max(np.linalg.norm(n2), 1e-9)
            if n2 @ nrm_in < 0:
                n2 = -n2
            M.tris("d_stone", pp, np.tile(n2, (3, 1)), np.tile(dark, (3, 1)))
        # Exterior frieze on the plain outer face, matching the arches round the corner.
        xfo = x_out + (-normal[0]) * 7.0
        for z0 in np.arange(zf - 320.0, zb + 320.0, -360.0):
            z1 = max(zb, z0 - 360.0)
            if z0 - 360.0 < zb:
                z1 = zb
            p = [np.array([xfo, band_y, z0]), np.array([xfo, band_y + 70.0, z0]),
                 np.array([xfo, band_y + 70.0, z1]), np.array([xfo, band_y, z1])]
            nn = np.cross(p[1] - p[0], p[2] - p[0])
            nn /= max(np.linalg.norm(nn), 1e-9)
            if nn @ nrm_out < 0:
                nn = -nn
            M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(nn, (6, 1)), np.tile(band, (6, 1)))
            zm = (z0 + z1) / 2
            pp = [np.array([xfo, band_y, z0 + 25.0]), np.array([xfo, band_y, z1 - 25.0]),
                  np.array([xfo, band_y - 215.0, zm])]
            n2 = np.cross(pp[1] - pp[0], pp[2] - pp[0])
            n2 /= max(np.linalg.norm(n2), 1e-9)
            if n2 @ nrm_out < 0:
                n2 = -n2
            M.tris("d_stone", pp, np.tile(n2, (3, 1)), np.tile(dark, (3, 1)))
    wall(-6440.0, -5910.0, -5795.0, (1, 0, 0))
    wall(-3518.0, -4048.0, -4163.0, (-1, 0, 0))

    # End panels closing the gap between the portals' peaks and the hip roof.
    for zc, inward in ((-8120.0, -1), (-14980.0, 1)):
        z0, z1 = (zc - 40.0, zc + 40.0) if inward < 0 else (zc - 40.0, zc + 40.0)
        xL, xR = -6440.0, -3518.0
        xs = np.linspace(xL, xR, 19)
        ytop = [pt(x, zc, True, 56)[1] for x in xs]
        # The face toward the tunnel.
        zf_in = z0 if inward < 0 else z1
        for a, b, ya, yb in zip(xs[:-1], xs[1:], ytop[:-1], ytop[1:]):
            p = [np.array([a, 2500.0, zf_in]), np.array([b, 2500.0, zf_in]), np.array([b, yb, zf_in]), np.array([a, ya, zf_in])]
            nn = np.array([0.0, 0.0, float(inward)])
            M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(nn, (6, 1)), np.tile(stone, (6, 1)))
        # Outer face, hidden by the portals but closing the slab.
        zf_out = z1 if inward < 0 else z0
        out_n = np.array([0.0, 0.0, -float(inward)])
        for a, b, ya, yb in zip(xs[:-1], xs[1:], ytop[:-1], ytop[1:]):
            p = [np.array([a, 2500.0, zf_out]), np.array([b, 2500.0, zf_out]), np.array([b, yb, zf_out]), np.array([a, ya, zf_out])]
            M.tris("d_stone", [p[0], p[1], p[2], p[0], p[2], p[3]], np.tile(out_n, (6, 1)), np.tile(pale, (6, 1)))
    return M.done()


def ice_gate(cfg):
    """The ice palace's tunnel mouth as a built arch: jambs and a ring of cut ice blocks with a keystone, a snow cap and
    icicles, standing where the game painted block lines round the hole. The opening is nowhere narrower than the game's;
    the snow mound behind keeps the game's shape."""
    M = Mesh(41)
    ices = (srgb("#86cdf0"), srgb("#6fbfea"), srgb("#a5dcf6"), srgb("#7cc6ee"))
    snow, deep = srgb("#f6fafe"), srgb("#4f9fdc")
    Z0, FLOOR, SPRING, A, RISE, T = -1432.0, -4300.0, -3400.0, 480.0, 475.0, 210.0
    XF, XB = -12195.0, -12640.0   # the arch's face and how far it runs back into the mound

    def outline(grow, n=11):
        """(z, y) round the opening from the left foot to the right, pushed out by `grow`; block joints fall on these."""
        pts = [(Z0 - A - grow, FLOOR + (SPRING - FLOOR) * k / 4) for k in range(5)]
        pts += [(Z0 - (A + grow) * math.cos(t), SPRING + (RISE + grow) * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)[1:-1]]
        return pts + [(Z0 + A + grow, FLOOR + (SPRING - FLOOR) * k / 4) for k in range(4, -1, -1)]

    inner, outer = outline(0.0), outline(T)
    n = len(inner) - 1
    for k in range(n):
        key = k == n // 2
        proud = (46.0 if key else M.rng.uniform(0, 16))
        grow = 40.0 if key else M.rng.uniform(-8, 14)
        q = [np.array(inner[k]), np.array(inner[k + 1]), np.array(outer[k + 1]), np.array(outer[k])]
        mid = sum(q) / 4
        q[2], q[3] = q[2] + (q[2] - mid) / np.linalg.norm(q[2] - mid) * grow, q[3] + (q[3] - mid) / np.linalg.norm(q[3] - mid) * grow
        gap = [mid + (v - mid) * (1 - 9.0 / np.linalg.norm(v - mid)) for v in q]         # a joint between blocks
        face = [mid + (v - mid) * (1 - 34.0 / np.linalg.norm(v - mid)) for v in q]       # the bevel
        rings = [[(XB, y, z) for z, y in gap], [(XF + proud - 22, y, z) for z, y in gap], [(XF + proud, y, z) for z, y in face]]
        M.loft("d_ice", np.array(rings), M.tone(ices[k % 4] if not key else ices[2], 0.04), caps=(False, True))
    # the soffit behind the joints, so no gap shows the mound, and a deep blue reveal
    M.loft("d_ice", np.array([[(XB, y, z) for z, y in inner], [(XF - 30, y, z) for z, y in inner]]), deep, caps=(False, False), closed=False, inside=True)
    back = outline(T - 20)
    M.loft("d_ice", np.array([[(XB + 10, y, z) for z, y in back], [(XF - 34, y, z) for z, y in back]]), deep * 0.9, caps=(False, False), closed=False)
    # snow lying on the arch, thick at the crown and thinning down the haunches
    top = [(z, y) for z, y in outline(T + 6, 21) if y > SPRING + 60]
    lay = []
    for dx, lift, sink in ((XB, 30, 0), (XF - 150, 120, 0), (XF + 10, 130, 0), (XF + 62, 70, 30), (XF + 50, 0, 46)):
        lay.append([(dx, y + lift * max(0.12, math.sin(math.pi * i / (len(top) - 1))) ** 0.7 - sink, z) for i, (z, y) in enumerate(top)])
    M.loft("d_ice", np.array(lay), snow, smooth=True, caps=(False, False), closed=False)
    # icicles under the snow's lip and along the soffit's edge
    for i in range(1, len(top) - 1, 2):
        z, y = top[i]
        ln = M.rng.uniform(90, 230) * (0.6 + 0.4 * math.sin(math.pi * i / (len(top) - 1)))
        M.round("d_ice", (XF + 44, z + M.rng.uniform(-20, 20)), [(3, y - 40 - ln), (15, y - 40 - ln * 0.45), (24, y - 30), (20, y + 6)], ices[2], sides=7, caps=(False, False))
    return M.done()


def lagoon_castle(cfg):
    """Looney Lagoon's castle, including its separate round side tower. Its rotated footprint, bridge
    opening, terrace and keep heights come from the lagoon capture, rather than the zoo gatehouse."""
    M = Mesh(31)
    rose, pink, wet, stone, cap, dark = [srgb(c) for c in ("#de3f72", "#eb568a", "#b5315c", "#d6d2f2", "#b3ace0", "#18132f")]
    a = math.radians(23)
    with M.at((15585, 0, -7152), (-math.sin(a), 0, math.cos(a)), (0, 1, 0), (math.cos(a), 0, math.sin(a))):
        cx, cz = 410.0, 126.0
        floor, terrace = -1481.0, -267.0
        gate_x, gate_r, spring = 420.0, 405.0, -800.0
        # The battered foundation and the bridge's two cheeks contain the original collision shape.
        M.frustum("d_stone", [(-2240, cx, cz + 64, 1170, 1180), (floor, cx, cz, 1000, 1000)], wet, bevel=30, caps=(False, False))
        faces = (((0, 0, -1), (-1, 0, 0)), ((1, 0, 0), (0, 0, -1)), ((0, 0, 1), (1, 0, 0)), ((-1, 0, 0), (0, 0, 1)))

        def W(face, x, y, proud=0):
            out, along = map(np.array, faces[face])
            half = 925 + ((-1079 - y) * 75 / 402 if y < -1079 else (y + 1079) * 70 / 812)
            return np.array([cx, y, cz]) + out * (half + proud) + along * x

        def roof(c, radius, y):
            ring = [(c[0] + radius * math.cos(t), y, c[1] + radius * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)]
            p = [v for a, b in zip(ring, ring[1:]) for v in ((c[0], y, c[1]), a, b)]
            M.tris("d_stone", p, np.tile((0, 1, 0), (len(p), 1)), stone * 0.88)

        # Three walls and a real opening in the front; the game's chains, banner and bridge stay.
        for face in (1, 2, 3):
            M.quad("d_stone", [W(face, -1000, floor), W(face, 1000, floor), W(face, 1000, terrace), W(face, -1000, terrace)], rose, faces[face][0])
            for y, size in ((-1080, 66), (-415, 30)):
                M.beam("d_stone", W(face, -1030, y, 20), W(face, 1030, y, 20), (size, size), stone, bevel=12)
        front = cz - 990
        arch = np.array([(gate_x + x, floor + y, front) for x, y in arch_points(gate_r, spring - floor, gate_r, 17)])
        for x0, x1 in ((cx - 1020, gate_x - gate_r), (gate_x + gate_r, cx + 1020)):
            M.box("d_stone", (x0, floor - 15, front - 16), (x1, terrace, front + 240), rose, bevel=12)
            M.box("d_stone", (x0 - 16, -1115, front - 34), (x1 + 16, -1045, front + 250), stone, bevel=15)
        for p, q in zip(arch[1:-2], arch[2:-1]):
            M.quad("d_stone", [p, q, (q[0], terrace, front), (p[0], terrace, front)], rose, (0, 0, -1))
        # Deep tunnel and pale stone voussoirs, leaving the bridge floor at its original height.
        back = arch.copy(); back[:, 2] += 1250
        M.loft("d_stone", np.stack([arch, back]), rose * 0.55, closed=False, inside=True, caps=(False, False))
        with M.at((gate_x, floor, front - 26), (-1, 0, 0), (0, 1, 0), (0, 0, -1)):
            M.arch("d_stone", gate_r, spring - floor + gate_r, stone, band=94, deep=160, proud=35, sill=False, n=17)
        M.quad("d_stone", [(cx - 1000, terrace, cz - 1000), (cx + 1000, terrace, cz - 1000), (cx + 1000, terrace, cz + 1000), (cx - 1000, terrace, cz + 1000)], stone * 0.9, (0, 1, 0))
        for face, (out, along) in enumerate(faces):
            out, along = np.array(out), np.array(along)
            for t in np.linspace(-840, 840, 9):
                p = np.array([cx, terrace - 45, cz]) + out * 1030 + along * t
                M.box("d_stone", p - [42, 110, 42], p + [42, 40, 42], stone, bevel=12)
            M.beam("d_stone", np.array([cx, -180, cz]) + out * 1030 - along * 1060, np.array([cx, -180, cz]) + out * 1030 + along * 1060, (170, 180), stone, bevel=18)
            for t in (-730, -365, 0, 365, 730):
                p = np.array([cx, 30, cz]) + out * 1030 + along * t
                M.box("d_stone", p - [108, 120, 108], p + [108, 120, 108], stone, bevel=14)
                M.box("d_stone", p + [-120, 120, -120], p + [120, 150, 120], cap, bevel=10)
        # Four turrets give the curtain wall depth without narrowing the gate.
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = (cx + sx * 985, cz + sz * 985)
                M.round("d_stone", c, [(190, -1750), (163, -1079), (163, -30), (215, 70), (215, 150)], pink, sides=24, caps=(False, False))
                for y in (-920, -490):
                    M.round("d_stone", c, [(165, y - 25), (184, y - 12), (184, y + 20), (165, y + 32)], stone, sides=24, caps=(False, False))
                M.round("d_stone", c, [(215, 140), (235, 150), (235, 190), (145, 190)], stone, sides=24, caps=(False, False))
                M.crown("d_stone", c, 145, 235, 185, 325, 7, stone, flare=10, cap=24)
        # The tall central keep retains the lagoon's original 1,249-unit crown height.
        c = (420, 150)
        M.round("d_stone", c, [(590, terrace), (405, 599)], rose, sides=40, caps=(False, False))
        M.round("d_stone", c, [(625, terrace), (625, terrace + 45), (580, terrace + 88)], stone, sides=40, caps=(False, False))
        M.round("d_stone", c, [(410, 590), (500, 710), (620, 825), (620, 1041), (510, 1041)], stone, sides=40, caps=(False, False))
        M.crown("d_stone", c, 510, 625, 1036, 1225, 10, stone, flare=12, cap=24)
        roof(c, 510, 1041)
        with M.at((420, 30, -350), (-1, 0, 0), (0, 1, 0), (0, 0, -1)):
            M.arch("d_stone", 65, 360, stone, fill=dark, band=38, deep=40)
        # The separate octagonal side tower sits on the adjacent sand bank.
        c = (-1787, 150)
        M.round("d_stone", c, [(555, -800), (550, -512), (402, 459)], pink, sides=32, caps=(False, False))
        M.round("d_stone", c, [(405, 450), (470, 540), (570, 715.9), (570, 957), (450, 957)], stone, sides=32, caps=(False, False))
        M.crown("d_stone", c, 450, 570, 952, 1183, 8, stone, flare=12, cap=24)
        roof(c, 450, 957)
    return M.done()


def station(cfg):
    """The west hub's bent sheet-metal roof and clapboard ticket office. The captured roof tiers supply the
    envelope, while individual lapped metal sheets, seams, fasteners and timber make the construction visible.
    The clock tower, signs, platform and entrance keep their own geometry."""
    M = Mesh(62)
    blue = [srgb(c) for c in ("#4782c9", "#48467f", "#507db5", "#3f679f")]
    seam, iron, wood = srgb("#7395c4"), srgb("#b3ab8e"), srgb("#5d351d")

    def triangles(faces):
        return [np.asarray(f)[[0, k, k + 1]] for f in faces for k in range(1, len(f) - 1)]

    # Coplanar triangles across a tier's real seams must not pair into crossed quads.
    roof_quads = [q for faces in cfg["game"]["roof"].values() for q in merge_quads(triangles(faces))]
    for q in roof_quads:
        F = Face(q, (0, 1, 0))
        # The dark underside closes the seams and keeps the original collision envelope covered.
        M.quad("station_metal", q, blue[1] * 0.65, F.n)
        M.quad("d_plank", q - F.n * 16, wood, -F.n)
        across = max(1, round(F.w / 460))
        courses = max(1, round(F.h / 420))
        for row in range(courses):
            v0, v1 = row / courses, min(1.0, (row + 1) / courses + 28 / F.h)
            # Alternate the joints of neighbouring courses, including half sheets at the gables.
            cuts = sorted({0.0, 1.0, *[min(1.0, max(0.0, (i + (0.5 if row % 2 else 0)) / across)) for i in range(across + 1)]})
            upper = [u if u in (0, 1) else u + M.rng.uniform(-48, 48) / F.w for u in cuts]
            for col, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
                if (u1 - u0) * F.w < 30:
                    continue
                colour = M.tone(blue[(col + row + round(q.mean(0)[2] / 1800)) % len(blue)], 0.055)
                # The downhill edge stands proud of the uphill end, like a folded sheet lapping its neighbour.
                ut0, ut1 = upper[col:col + 2]
                top = [F.at(u0, v0, 26), F.at(u1, v0, 26), F.at(ut1, v1, 9), F.at(ut0, v1, 9)]
                lower = [p - F.n * 7 for p in top]
                M.loft("station_metal", [lower, top], colour)
                M.beam("station_metal", top[0] + F.n * 3, top[1] + F.n * 3, (10, 7), seam * 0.85, bevel=2, up=F.n)
                # A folded standing seam runs up each sheet; it is narrower than the painted pale stripe.
                M.beam("station_metal", top[0] + F.n * 2, top[3] + F.n * 2, (8, 12), colour * 0.8, bevel=2, up=F.n)
                for v, lift, left, right in ((v0 + 24 / F.h, 26, u0, u1), (v1 - 24 / F.h, 10, ut0, ut1)):
                    for u in (left + 24 / F.w, right - 24 / F.w):
                        p = F.at(u, v, lift)
                        M.tube("prop", [p, p + F.n * 3], 16, iron * 0.55, sides=8)
                        M.tube("prop", [p + F.n * 3, p + F.n * 11], 11, iron, sides=6)
        # Sawn fascia under each tier: the metal sheets sit above it, with visible depth at the eaves.
        M.beam("d_plank", q[0] - F.n * 20, q[1] - F.n * 20, (48, 40), wood, bevel=7, up=F.n)

    # Clip each captured wall triangle into horizontal clapboards. Using the original points keeps the
    # splayed walls and the ticket openings exact; adjoining triangles use the same board colour and profile.
    green, pale, base = srgb("#7a9d24"), srgb("#d8be59"), srgb("#b5a253")

    def clip(poly, y, above):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            ia, ib = (a[1] >= y, b[1] >= y) if above else (a[1] <= y, b[1] <= y)
            if ia: out.append(a)
            if ia != ib: out.append(a + (b - a) * ((y - a[1]) / (b[1] - a[1])))
        return out

    for t in triangles([f for faces in cfg["game"]["siding"].values() for f in faces]):
        n = np.cross(t[1] - t[0], t[2] - t[0])
        n /= max(np.linalg.norm(n), 1e-9)
        if n[0] > 0: n = -n
        M.tris("d_plank", t, np.broadcast_to(n, t.shape), green * 0.72, t[:, [2, 1]] / 400)
        if abs(n[1]) > 0.8:  # the narrow ledge over the ticket door stays at its original height
            continue
        cuts = sorted({*range(math.floor(t[:, 1].min() / 100) * 100, math.ceil(t[:, 1].max() / 100) * 100 + 1, 100), 3270})
        for y0, y1 in zip(cuts, cuts[1:]):
            lo, hi = y0 + 2, y1 - 2
            p = clip(clip(list(t), lo, True), hi, False)
            if len(p) < 3: continue
            p = np.asarray(p)
            lift = 5 + 13 * (hi - p[:, 1]) / (hi - lo)
            face = p + n * lift[:, None]
            paint = base if p[:, 1].mean() < 3270 else pale if 3660 < p[:, 1].mean() < 3780 else green
            colour = paint * (0.96 + 0.06 * math.sin(y0 / 100 * 2.4))
            for k in range(1, len(face) - 1):
                tri = face[[0, k, k + 1]]
                M.tris("d_plank", tri, np.broadcast_to(n, tri.shape), colour, tri[:, [2, 1]] / 400)
            for k in range(len(p)):
                j = (k + 1) % len(p)
                edge = [p[k], p[j], face[j], face[k]]
                if np.linalg.norm(np.cross(p[j] - p[k], face[k] - p[k])) > 1e-5:
                    M.quad("d_plank", edge, colour * 0.8, (p[k] + p[j]) / 2 - p.mean(0))
    return M.done()


def painted_courses(faces, columns, rows, rise, wall=False):
    """Raise painted courses into lapped shingles or siding, keeping the capture's UVs and outline."""
    def clip(poly, axis, bound, direction):
        kept = []
        for a, b in zip(poly, np.roll(poly, -1, axis=0)):
            da, db = (a[axis] - bound) * direction, (b[axis] - bound) * direction
            if da >= 0:
                kept.append(a)
            if (da < 0 < db) or (db < 0 < da):
                kept.append(a + (b - a) * (da / (da - db)))
        return np.array(kept)

    def intervals(lo, hi, steps):
        for k in range(math.floor(lo), math.ceil(hi)):
            for a, b in zip(steps, steps[1:]):
                if k + a < hi and k + b > lo:
                    yield k + a, k + b, k

    m = Mesh()
    scale = np.array([columns, rows])
    for points, uv in faces:
        uv = np.asarray(uv) * (1, -1) + (0, 1)
        normal = -np.cross(points[1] - points[0], points[2] - points[0])
        normal /= max(np.linalg.norm(normal), 1e-9)
        if (wall and abs(normal[1]) > 0.28) or (not wall and normal[1] < 0.22):
            continue
        face = np.c_[uv * scale, points]
        u0, v0 = face[:, :2].min(0)
        u1, v1 = face[:, :2].max(0)
        if min(u1 - u0, v1 - v0) < 1e-5:
            continue
        for left, right, column in intervals(u0, u1, (0, 0.08, 0.92, 1)):
            strip = clip(clip(face, 0, left, 1), 0, right, -1)
            if len(strip) < 3:
                continue
            for top, bottom, row in intervals(v0, v1, (0, 0.10, 0.86, 1)):
                tile = clip(clip(strip, 1, top, 1), 1, bottom, -1)
                if len(tile) < 3:
                    continue
                u, v = tile[:, :2].T - np.array([[column], [row]])
                shoulder = np.clip(np.minimum(u, 1 - u) / 0.08, 0, 1)
                lap = np.interp(v, (0, 0.10, 0.86, 1), (0, 0.28, 1, 0))
                p = tile[:, 2:] + (1.5 + rise * shoulder * lap)[:, None] * normal
                for k in range(1, len(tile) - 1):
                    ids = [0, k, k + 1]
                    tri = p[ids]
                    n = -np.cross(tri[1] - tri[0], tri[2] - tri[0])
                    size = np.linalg.norm(n)
                    if size > 1e-5:
                        m.tris("paint", tri, np.tile(n / size, (3, 1)), (1, 1, 1), tile[ids, :2] / scale)
    return m.done().get("paint")


BUILDERS = {"watchtower": watchtower, "kennel": kennel, "castle": castle, "temple": temple, "ice_gate": ice_gate, "lagoon_castle": lagoon_castle,
            "station": station, "safari_temple_roof": safari_temple_roof}


def build(cfg):
    return {name: BUILDERS[name](c) for name, c in cfg.items()}
