# Blender: replaces the zoo hub elephant's blob (tools/models.sh with NOSPRINGS=1 made springs.blend) with a modelled one: a
# metaball body, head, four legs and trunk fused into one skin, plus ears, tusks, tail, eyes and toenails as real shapes.
# Bone weights come from the nearest points of the original, so it moves as the game's model does. Same bind space (x across,
# y length with the head at -y, z up; 1 = 100 game units here). Pack it with tools/meshpack.py.
# usage: blender -b <springs.blend> -P tools/elephant.py -- <out.blend>
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Euler, Vector, kdtree

out = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects['model']
old = ob.data
G = 100.0
K = 0.575  # a metaball's surface sits at about this fraction of its size

tree = kdtree.KDTree(len(old.vertices))
for v in old.vertices: tree.insert(v.co, v.index)
tree.balance()
oldw = [[(g.group, g.weight) for g in v.groups] for v in old.vertices]
untextured = next(m for m in old.materials if m.get('batch') == max(x.get('batch', 0) for x in old.materials))

# ---- the fused skin
mb = bpy.data.metaballs.new('skin'); mb.resolution = mb.render_resolution = 0.13; mb.threshold = 0.6
mo = bpy.data.objects.new('skin', mb); bpy.context.scene.collection.objects.link(mo)
def ball(c, r, s=(1, 1, 1)):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = 1; e.stiffness = 2
    e.size_x, e.size_y, e.size_z = (r * k / K for k in s)
ball((0, 1.3, 6.1), 4.0, (0.95, 1.1, 1.0))
ball((0, -3.9, 6.5), 2.7, (0.95, 0.95, 1.05))                       # head
ball((0, -2.6, 6.2), 3.0, (0.95, 1.0, 1.0))                          # neck, so the head grows out of the shoulders
for sx in (-1, 1):
    for y, top in ((-2.4, 3.6), (3.9, 3.6)):                         # front legs, rear legs: thigh, knee, foot
        ball((sx * 2.0, y, top), 1.55, (1, 1, 1.1))
        ball((sx * 1.95, y, 2.1), 1.3, (1, 1, 1.2))
        ball((sx * 1.95, y, 0.75), 1.45, (1, 1.12, 0.62))
trunk = [(5.4, 5.3, 1.3), (6.6, 4.3, 1.1), (7.5, 3.1, 0.95), (8.0, 2.0, 0.82), (8.15, 1.0, 0.7), (7.9, 0.5, 0.58)]
for y, z, r in trunk:
    ball((0, -y, z), r)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
skin = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))

bm = bmesh.new(); bm.from_mesh(skin)
bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
colour = {}
def paint(verts, rgb):
    for v in verts: colour[v] = rgb
GREY, WHITE, BLACK, TUFT = (0.5,) * 3, (1.0,) * 3, (0.02,) * 3, (0.34,) * 3
for v in bm.verts: colour[v] = GREY

def shape(c, s, rot=(0, 0, 0), rgb=GREY, seg=24):
    """An ellipsoid (radii s) at c, turned by rot, as a smooth blob of the given colour."""
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    vs = res['verts']
    bmesh.ops.scale(bm, vec=s, verts=vs)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Euler(rot).to_matrix(), verts=vs)
    bmesh.ops.translate(bm, vec=c, verts=vs)
    paint(vs, rgb)

def tube(path, radii, rgb=GREY, seg=14):
    """A swept tube through the points of path."""
    rings = []
    for i, p in enumerate(path):
        t = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        a = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        u = t.cross(a).normalized(); w = t.cross(u)
        ring = [bm.verts.new(Vector(p) + (u * math.cos(k / seg * 6.2832) + w * math.sin(k / seg * 6.2832)) * radii[i]) for k in range(seg)]
        paint(ring, rgb); rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    for ring, tip in ((rings[0], path[0]), (rings[-1], path[-1])):
        c = bm.verts.new(tip); paint([c], rgb)
        for k in range(seg): bm.faces.new((ring[k], ring[(k + 1) % seg], c))

def bend(a, b, c, n=9):  # a quadratic curve through three points
    return [tuple((1 - t) ** 2 * Vector(a) + 2 * t * (1 - t) * Vector(b) + t * t * Vector(c)) for t in np.linspace(0, 1, n)]

for sx in (-1, 1):
    shape((sx * 3.5, -3.9, 5.9), (1.75, 0.16, 2.75), (0, 0, -sx * 0.3), GREY)       # ears: big thin flaps
    shape((sx * 3.5, -4.02, 5.9), (1.55, 0.1, 2.5), (0, 0, -sx * 0.3), (0.43,) * 3)  # their paler inner side
    tube(bend((sx * 1.0, -6.1, 5.0), (sx * 1.7, -7.7, 4.2), (sx * 1.9, -8.2, 5.6)), [0.3, 0.2, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05][:9], WHITE)  # tusks
    shape((sx * 1.35, -6.35, 7.0), (0.42, 0.42, 0.42), rgb=WHITE)
    shape((sx * 1.38, -6.72, 6.95), (0.2, 0.17, 0.2), rgb=BLACK, seg=14)
    shape((sx * 1.33, -6.3, 7.2), (0.46, 0.45, 0.33), (0.35 * sx, 0, 0), GREY)
    for lx, ly in ((sx * 2.0, -2.4), (sx * 1.95, 3.9)):                                      # four toenails each foot
        for k in range(4):
            shape((lx + (k - 1.5) * 0.5, ly - 1.55, 0.55), (0.2, 0.17, 0.26), rgb=WHITE, seg=12)
tube(bend((0, 5.7, 6.4), (0, 6.5, 5.2), (0, 6.3, 3.6)), [0.22, 0.17, 0.16, 0.14, 0.12, 0.11, 0.1, 0.09, 0.09], GREY)
shape((0, 6.3, 3.3), (0.22, 0.3, 0.55), rgb=TUFT, seg=12)
bm.normal_update()
bm.to_mesh(skin)
bm.verts.index_update()
pcol = [colour[v] for v in bm.verts]
bm.free()

me = skin
for p in me.polygons: p.use_smooth = True
mesh_pts = [v.co.copy() * G for v in me.vertices]
for v, c in zip(me.vertices, mesh_pts): v.co = c
ob.data = me
ob.vertex_groups.clear()
names = [f'bone{i:02d}' for i in range(17)]
vg = [ob.vertex_groups.new(name=n) for n in names]
for v in me.vertices:
    near = tree.find_n(v.co, 4)
    acc = {}
    for co, i, d in near:
        for g, w in oldw[i]:
            acc[g] = acc.get(g, 0) + w / (d + 5.0) ** 2
    top = sorted(acc.items(), key=lambda kv: -kv[1])[:3]
    tot = sum(w for _, w in top)
    for g, w in top: vg[g].add([v.index], w / tot, 'REPLACE')
me.materials.clear(); me.materials.append(untextured)
me.uv_layers.new(name='UVMap').data.foreach_set('uv', [0.0] * 2 * len(me.loops))  # untextured
attr = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER')
cc = []
for l in me.loops: cc += list(pcol[l.vertex_index]) + [1.0]
attr.data.foreach_set('color', cc)
print('elephant: %d vertices, %d faces' % (len(me.vertices), len(me.polygons)))
me.name = 'model'
bpy.ops.wm.save_as_mainfile(filepath=out)
