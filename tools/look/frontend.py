"""Title island props, in the local coordinates of the game's moving parts."""
import bmesh
import numpy as np
import dds
from props3d import _sheet, _tube, disc


def rgb(hexcode):
    return np.array(list(bytes.fromhex(hexcode))) / 255


def box(at, size, bevel, colour):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = np.array(v.co) * size + at
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=4, affect='EDGES')
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.normal_update()
    corners = [v for f in bm.faces for v in f.verts]
    p, n = (np.array([getattr(v, attr) for v in corners]) for attr in ('co', 'normal'))
    bm.free()
    return p, n, np.broadcast_to(rgb(colour), p.shape)


def stud(at, radius, depth, colour, axis=(0, 0, -1)):
    return disc(np.array(at), radius, np.array(axis), depth / 2, rgb(colour), 24)


def rod(a, b, r, colour):
    p, n = _tube(np.array([a, b], float), np.broadcast_to(r, 2), 20)
    return p, n, np.broadcast_to(rgb(colour), p.shape)


def television():
    # Front width tapers from 294.67 to 210.47 over the animated face's 206.65 height.
    yield box((0, 0, 89), (300, 214, 172), 20, '525ec0')
    yield box((0, 0, 11), (308, 218, 20), 8, '8495f4')
    for x in (-97, 97):
        for z in (38, 135):
            yield rod((x, -98, z), (x * 1.15, -208, z), (13, 7), 'f1bb70')
            yield stud((x * 1.15, -206, z), 9, 6, '292746', (0, 1, 0))
    yield stud((0, 111, 92), 31, 14, '27348e', (0, 1, 0))
    for sign in (-1, 1):
        tip = (sign * 93, 251, 92)
        yield rod((0, 114, 92), tip, (5, 3), '394698')
        yield stud(tip, 9, 10, '26327f')
    for i in range(7):
        yield box((150, 33 - i * 11, 89), (12, 6, 79), 2, '232444')


def dials():
    # The three painted centres lie on the top-right triangle of tv01.gif.
    # Map the 384px reference to the three corners in cabinet space.
    uv = np.array([[0, 0, 1], [1, 0, 1], [.878788, .989899, 1]])
    face = np.array([[-147.33, 103.32], [147.33, 103.32], [105.24, -103.32]])
    to_face = np.linalg.solve(uv, face)
    for u, v, r, a in [(309, 113, 22, .45), (300, 180, 30, -1.05), (305, 237, 17, -.48)]:
        turn = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for p, n, c in (stud((0, 0, -2), r, 5, '202364'),
                        stud((0, 0, -6), r * .78, 4, 'b1b8ea'),
                        box((0, 0, -9), (r * 1.55, r * .48, 4), 1.8, 'f8faff')):
            p, n = p @ turn, n @ turn
            p[:, :2] = ((p[:, :2] * [1, -1] + [u, v]) / 384) @ to_face[:2] + to_face[2]
            yield p, n, c


def acme():
    yield box((0, 0, 0), (164, 151, 164), 9, 'ed0811')
    for y in (-74, 74):
        yield box((0, y, 0), (180, 17, 180), 5, 'ff2410')
    for x in (-75, 75):
        yield box((x, 0, -80), (13, 135, 14), 4, 'ff3018')
        for y in (-56, 56):
            yield stud((x, y, -89), 5, 5, 'ffe271')
    yield box((0, 0, -83), (130, 77, 9), 4, '9e0a13')
    yield stud((0, 86, 0), 31, 10, '461e25', (0, 1, 0))
    yield stud((0, 92, 0), 23, 6, 'f8ba46', (0, 1, 0))


def handle():
    yield rod((1, 36, 3), (1, 150, 3), 13, 'a3a8b7')
    yield rod((-95, 150, 3), (95, 150, 3), 17, '252237')
    for sign in (-1, 1):
        for x, r, c in [(23, 20, 'e6ad40'), (93, 21, '39354a')]:
            yield stud((sign * x, 150, 3), r, 9, c, (1, 0, 0))
        for x in range(34, 89, 10):
            yield stud((sign * x, 150, 3), 18, 3, '484256', (1, 0, 0))


def cabinet():
    yield box((0, 65, 0), (204, 119, 204), 9, 'f9bc59')
    for y, w, h, c in [(8, 217, 19, 'c48230'), (20, 210, 6, 'f1b84b'), (114, 214, 8, 'e8a43c'),
                       (124, 226, 14, 'b67327')]:
        yield box((0, y, 0), (w, h, w), h * .38, c)
    for side in (-1, 1):
        yield box((0, 67, side * 102), (161, 67, 9), 4, 'ffda80')
        yield box((side * 102, 67, 0), (9, 67, 161), 4, 'bb7529')
        for i in range(-3, 4):
            yield box((side * 108, 67, i * 19), (8, 67 - i*i*3, 9), 3, 'ffd455')
        for z in (-94, 94):
            yield rod((side * 94, 20, z), (side * 94, 115, z), 12, 'ffb618')
    yield stud((0, 132, 0), 100, 5, '292139', (0, 1, 0))
    yield stud((-6, 142, 1), 4, 22, 'ffd45d', (0, 1, 0))


def horn():
    # A flared bell with a rolled edge. Each ring has its own brass shade inside the bore.
    a = np.linspace(0, 2 * np.pi, 81)
    radial = np.stack([np.zeros_like(a), np.cos(a), np.sin(a)], 1)
    rings = [(20, 24, 'a3440e'), (-28, 38, 'cb6c0d'), (-65, 61, 'eb9010'), (-96, 95, 'ffb916'),
             (-111, 126, 'ffd14c'), (-114, 145, 'e79317'), (-117, 150, 'fff190'), (-123, 151, 'ffda42'),
             (-128, 147, 'f7a519'), (-128, 141, 'd9790b'), (-122, 135, 'ffe569'), (-115, 115, 'ffd032'),
             (-106, 93, 'ffda28'), (-93, 71, 'ffc40c'), (-75, 51, 'ffa807'), (-54, 35, 'f78a07'),
             (-32, 23, 'dc6708'), (-29, 0, 'b94604')]
    grid = np.array([[x, 232, 0] + r * radial for x, r, _ in rings])
    grid[:, :, 0] -= (grid[:, :, 1] - 232) * .08
    colours = np.array([rgb(c) for _, _, c in rings])[:, None, :] * (0.94 + .06*np.cos(10*a) + .13*np.maximum(0, np.cos(a-2.2))**12)[None, :, None]
    # Raised fluting catches light on the brass, narrowing into the throat.
    grid[10:16] += (1.7 * np.cos(10*a))[None, :, None] * radial
    colours[10:12] += np.maximum(0, np.cos(a))[:, None]**5 * [.25, .23, .6]
    yield _sheet(grid, colours, wrap=True)
    for k in range(0, 80, 8):
        path = grid[10:16, k].copy()
        path[:, 0] -= 1
        p, n = _tube(path, np.array([.5, 1.7, 2, 1.6, 1, .2]), 8)
        yield p, n, np.broadcast_to(rgb('ffd559'), p.shape)
    t = np.linspace(0, np.pi / 2, 20)
    path = np.c_[20 + 57*np.sin(t), 175 + 57*np.cos(t), t*0]
    path = np.vstack([path, [77, 75, 0], [60, 33, 0], [0, -8, 0], [0, -64, 0]])
    side = np.cross(np.gradient(path, axis=0), [0, 0, 1])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    yield _sheet(path[:, None] + 24 * (side[:, None] * np.cos(a)[None, :, None] + radial[None] * [0, 0, 1]), rgb('faba24'), wrap=True)
    for y in (85, 165):
        yield stud((77, y, 0), 28, 10, 'ffd658', (0, 1, 0))


def model(builder, paint, label):
    p, n, c = (np.concatenate(t) for t in zip(*builder()))
    if builder == television:
        p[:, 0] *= (252.57 + .408 * np.clip(p[:, 1], -103.323, 103.323)) / 294.67
        p, n, c = (np.concatenate(t) for t in zip((p, n, c), *dials()))
        p[:, 2] += 11.11 - .1075 * np.clip(p[:, 1], -103.323, 103.323)
        basis = np.array([[.454056, 0, -.890973], [0, 1, 0], [.890973, 0, .454056]])
        p, n = p @ basis + [-350.09, -445.972, -486.036], n @ basis
    u, m = np.zeros((len(p), 2)), np.full(len(p), paint)
    if builder == acme:
        quad = np.array([[-1, 1], [1, 1], [-1, -1], [1, 1], [1, -1], [-1, -1]])
        p = np.vstack([p, np.c_[quad * [61, 34], np.full(6, -88)]])
        n = np.vstack([n, np.tile([0, 0, -1], (6, 1))])
        c = np.vstack([c, np.ones((6, 3))])
        u = np.vstack([u, .5 + quad * [.39, -.22]])
        m = np.r_[m, np.full(6, label)]
    return p, n, dds.to_linear(c), u, m
