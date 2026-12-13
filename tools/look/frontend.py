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
    bmesh.ops.bevel(bm, geom=list(bm.edges), profile=.5, offset=bevel, segments=4 if bevel >= 2 else 1, affect='EDGES')
    return mesh(bm, colour)


def mesh(bm, colour):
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
    yield box((0, 0, 89), (314, 224, 172), 26, '3843b0')
    yield box((0, 0, 15), (325, 235, 27), 13, '647fff')
    for x in (-97, 97):
        for z in (38, 135):
            yield rod((x, -98, z), (x * 1.15, -208, z), (13, 7), 'f1bb70')
            yield stud((x * 1.15, -206, z), 9, 6, '292746', (0, 1, 0))
    yield stud((0, 111, 92), 31, 14, '27348e', (0, 1, 0))
    for sign in (-1, 1):
        tip = (sign * 93, 251, 92)
        yield rod((0, 114, 92), tip, (5, 3), '394698')
        yield stud(tip, 12, 12, '192168')
        yield stud(np.add(tip, [0, 0, -7]), 8, 4, '96caff')
    for i in range(7):
        yield box((157, 33 - i * 11, 89), (12, 6, 79), 2, '232444')


def on_panel(grid):
    # tv01's two triangles meet on the diagonal from top left to bottom right.
    uv = np.array([[0, 0, 1], [1, 0, 1], [.878788, .989899, 1], [.111111, .99495, 1]])
    face = np.array([[-147.33, 103.32], [147.33, 103.32], [105.24, -103.32], [-105.23, -103.32]])
    points = np.c_[grid[:, :2] / 384, np.ones(len(grid))]
    lower = points[:, 1] * .878788 > points[:, 0] * .989899
    for mask, tri in [(lower, [0, 2, 3]), (~lower, [0, 1, 2])]:
        grid[mask, :2] = points[mask] @ np.linalg.solve(uv[tri], face[tri])
    return grid


def bezel():
    # Rounded glass surround in the same 384px reference as the dials.
    a = np.linspace(0, 2 * np.pi, 81)
    x, y = (np.sign(t) * np.abs(t)**.2 for t in (np.cos(a), np.sin(a)))
    rings = [(17, 1, '14185c'), (15, -5, '333db6'), (11, -10, '789aff'),
             (7, -11, 'c9f3ff'), (4, -10, '717ac7'), (1, -8, '171843'), (-3, -1, '101235')]
    grid = []
    for w, z, _ in rings:
        v = 192 + (139 + w) * y
        u = 249 + w - (1 - x) * (107 + w - 13 * y)
        grid.append(np.stack([u, v, np.full_like(u, z)], 1))
    grid = np.array(grid)
    on_panel(grid.reshape(-1, 3))
    yield _sheet(grid, np.array([rgb(c) for _, _, c in rings])[:, None], wrap=True)
    for i in range(3):
        yield box((76, -46 - 5*i, -2), (30 - i*4, 3, 5), 1.4, '222571')


def dials():
    for u, v, r, a in [(309, 113, 22, .45), (300, 180, 30, -1.05), (305, 237, 17, -.48)]:
        turn = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for p, n, c in (stud((0, 0, -2), r + 2, 6, '131654'),
                        stud((0, 0, -6), r * .85, 5, '6281ef'),
                        stud((0, 0, -9), r * .72, 4, '202772'),
                        box((0, 0, -13), (r * 1.55, r * .44, 6), 2, 'ffdf72')):
            p, n = p @ turn, n @ turn
            yield on_panel(p * [1, -1, 1] + [u, v, 0]), n, c


def acme():
    yield box((0, 0, 0), (164, 151, 164), 9, 'ed0811')
    for y in (-74, 74):
        yield box((0, y, 0), (180, 17, 180), 5, 'ff2410')
    for x in (-75, 75):
        yield box((x, 0, -80), (13, 135, 14), 4, 'ff3018')
        for y in (-56, 56):
            yield stud((x, y, -89), 5, 5, 'ffe271')
    yield box((0, 0, -86), (150, 92, 10), 4.5, 'ffbd20')
    yield box((0, 0, -91), (142, 82, 7), 3, '1d112c')
    # Follow the painted plunger's uneven strokes, thickened for the distant camera.
    letters = [
        [(0, 1), (12, 57), (19, 59), (34, 0), (23, -1), (15, 41), (8, 2)],
        [(8, 14), (8, 21), (23, 23), (24, 15)],
        [(60, 41), (54, 46), (49, 45), (46, 37), (46, 18), (49, 11), (54, 10),
         (61, 17), (61, 6), (56, 1), (48, 0), (41, 4), (37, 13), (36, 31),
         (38, 45), (44, 54), (52, 57), (59, 54), (62, 49)],
        [(66, 0), (65, 58), (75, 56), (83, 34), (90, 55), (99, 57), (102, 3),
         (92, 0), (91, 35), (83, 14), (74, 36), (75, 1)],
        [(107, 3), (108, 55), (131, 57), (130, 45), (117, 47), (117, 34),
         (128, 36), (127, 25), (116, 26), (116, 11), (131, 13), (132, 0)],
    ]
    bm = bmesh.new()
    for outline in letters:
        bm.faces.new([bm.verts.new((x - 66, y - 29, -95)) for x, y in outline])
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=2)
    yield mesh(bm, 'fff7c0')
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
    for y, w, h, c in [(8, 217, 19, 'a73b14'), (20, 210, 6, 'f1b84b'), (114, 214, 8, 'e8a43c'),
                       (124, 226, 14, '8b3516')]:
        yield box((0, y, 0), (w, h, w), h * .38, c)
    for side in (-1, 1):
        yield box((0, 67, side * 102), (161, 67, 9), 4, 'ffa72b')
        yield box((side * 102, 67, 0), (9, 67, 161), 4, '66132a')
        for i in range(-3, 4):
            yield box((side * 108, 67, i * 19), (8, 67 - i*i*3, 9), 3, 'ffcd35')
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
    flare = (grid[:, :, 1:] - [232, 0]) / 150
    petals = np.cos(10*a)
    grid[:, :, 1:] += 6 * flare * petals[None, :, None] * np.linalg.norm(flare, axis=2, keepdims=True)**3
    grid[:, :, 0] -= (grid[:, :, 1] - 232) * .08
    colours = np.array([rgb(c) for _, _, c in rings])[:, None, :] * (.91 + .09*petals)[None, :, None]
    # Painted reflections on the lip and across the lower half of the bell.
    colours[9:15, np.cos(a) < -.24] = rgb('ffdb27')
    colours[10:13, np.cos(a) > .3] = rgb('ff9804')
    colours[10, np.cos(a) > .5] = rgb('fffac2')
    colours[7, :] = rgb('fff287')
    colours[8, :] = rgb('ff9e00')
    grid[10:16] += (3 * petals)[None, :, None] * radial
    yield _sheet(grid, colours, wrap=True)
    for k in range(0, 80, 8):
        path = grid[10:16, k].copy()
        path[:, 0] -= 1
        p, n = _tube(path, np.array([.5, 2.3, 3, 2.4, 1.3, .2]), 8)
        yield p, n, np.broadcast_to(rgb('ffec6e'), p.shape)
    t = np.linspace(0, np.pi / 2, 20)
    path = np.c_[20 + 57*np.sin(t), 175 + 57*np.cos(t), t*0]
    path = np.vstack([path, [77, 75, 0], [60, 33, 0], [0, -8, 0], [0, -64, 0]])
    side = np.cross(np.gradient(path, axis=0), [0, 0, 1])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    yield _sheet(path[:, None] + 24 * (side[:, None] * np.cos(a)[None, :, None] + radial[None] * [0, 0, 1]), rgb('faba24'), wrap=True)
    for y in (85, 165):
        yield stud((77, y, 0), 28, 10, 'ffd658', (0, 1, 0))


def model(builder, paint):
    p, n, c = (np.concatenate(t) for t in zip(*builder()))
    if builder == television:
        p[:, 0] *= (252.57 + .408 * np.clip(p[:, 1], -103.323, 103.323)) / 294.67
        p, n, c = (np.concatenate(t) for t in zip((p, n, c), *bezel(), *dials()))
        p[:, 2] += 11.11 - .1075 * np.clip(p[:, 1], -103.323, 103.323)
        basis = np.array([[.454056, 0, -.890973], [0, 1, 0], [.890973, 0, .454056]])
        p, n = p @ basis + [-350.09, -445.972, -486.036], n @ basis
    u, m = np.zeros((len(p), 2)), np.full(len(p), paint)
    return p, n, dds.to_linear(c), u, m
