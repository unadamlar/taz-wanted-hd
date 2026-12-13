"""Blender side of the look export: bakes the kit's node materials into tiling albedo + normal
tiles, and the world (with the far hill panels) into a sky panorama. Results are cached as .npz."""
import bpy, math
import numpy as np
from pathlib import Path
import kit, dds


def use_gpu(sc):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "NONE"):
        try:
            prefs.compute_device_type = kind
            break
        except TypeError:
            pass
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != "CPU"
    sc.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
    print("bake: device", sc.cycles.device, [d.name for d in prefs.devices if d.use])


def _plane(size, vertical, z0=0.0):
    """Quad over [0, size]^2 in world space, with the attributes the kit's graphs read."""
    co = [(0, 0, z0), (size, 0, z0), (size, 0, z0 + size), (0, 0, z0 + size)] if vertical else \
         [(0, 0, z0), (size, 0, z0), (size, size, z0), (0, size, z0)]
    me = bpy.data.meshes.new("bake_plane")
    me.from_pydata(co, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    for name, typ, val in (("kit_h", "FLOAT", 1.0), ("kit_ao", "FLOAT", 1.0), ("kit_tip", "FLOAT", 1.0)):
        me.attributes.new(name, typ, "POINT").data.foreach_set("value", [val] * 4)
    me.attributes.new("kit_gdir", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [1, 0, 0] * 4)
    ob = bpy.data.objects.new("bake_plane", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _bake(ob, mat, n, kind):
    img = bpy.data.images.new("bake_" + kind, n, n, float_buffer=True, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    mat.node_tree.nodes.active = node
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    if kind == "albedo":
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=0, use_clear=True)
    else:
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", margin=0, use_clear=True)
    px = np.empty(n * n * 4, np.float32)
    img.pixels.foreach_get(px)
    if kind == "albedo" and not px.reshape(-1, 4)[:, :3].any():
        raise RuntimeError("bake came out black (GPU out of memory? try --cpu): " + mat.name)
    mat.node_tree.nodes.remove(node)
    bpy.data.images.remove(img)
    return px.reshape(n, n, 4)[::-1, :, :3].copy()  # top row first


def _seamless(a, n):
    """Crossfade the strip past the tile back over its start, on both axes."""
    ov = a.shape[0] - n
    if ov <= 0:
        return a
    w = (np.arange(ov) + 0.5) / ov
    a = a.copy()
    a[:ov] = a[:ov] * w[:, None, None] + a[n:n + ov] * (1 - w)[:, None, None]
    a[:, :ov] = a[:, :ov] * w[None, :, None] + a[:, n:n + ov] * (1 - w)[None, :, None]
    return a[:n, :n]


def bake_tile(cache, name, mat, tile, px, vertical=True, overlap=0.125, samples=8, seamless=True, z0=0.0):
    """Albedo (sRGB) and tangent normal (0..1) of a material over a `tile`-sized square."""
    f = Path(cache) / (name + ".npz")
    if f.exists():
        d = np.load(f)
        return d["albedo"], d["normal"]
    sc = bpy.context.scene
    sc.cycles.samples = samples
    ov = int(round(px * overlap)) if seamless else 0
    n = px + ov
    ob = _plane(tile * n / px, vertical, z0)
    alb, nor = _bake(ob, mat, n, "albedo"), _bake(ob, mat, n, "normal")
    bpy.data.objects.remove(ob)
    if not alb.max():
        raise RuntimeError("black bake: " + name)  # Cycles can come back empty, and a black tile ships silently
    alb, nor = _seamless(alb, px), _seamless(nor, px)
    alb = dds.to_srgb(alb).astype(np.float32)
    v = nor * 2 - 1
    v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6)
    nor = ((v + 1) / 2).astype(np.float32)
    np.savez_compressed(f, albedo=alb.astype(np.float16), normal=nor.astype(np.float16))
    print("bake: %s %dpx, tile %.2f, mean albedo %s" % (name, px, tile, (alb.reshape(-1, 3).mean(0) * 255).astype(int)))
    return alb, nor


def _render_pano(sc, path, n, transparent):
    r = sc.render
    r.film_transparent = transparent
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = np.empty(n * (n // 2) * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    Path(path).unlink()
    return px.reshape(n // 2, n, 4)[::-1].copy()


def bake_sky(cache, sc, eye, n=8192, panels=False, night=True):
    """Equirect of what a camera sees beyond the level, scene-linear: the world, with the far hill panels over it.
    The panels on the +y side carry the game's painted sun and are hidden in the dressing, so the -y hills are
    mirrored across the x axis to close the ring; below the horizon is the hills' own ground colour."""
    f = Path(cache) / "sky.npz"
    if f.exists():
        return np.load(f)["sky"]
    panels_ob = [o for o in bpy.data.objects if o.type == "MESH" and
                 any(s.material and s.material.name.startswith("backdrop:") for s in o.material_slots)]
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = True
    cd = bpy.data.cameras.new("sky_cam")
    cd.type = "PANO"
    cd.panorama_type = "EQUIRECTANGULAR"
    cam = bpy.data.objects.new("sky_cam", cd)
    sc.collection.objects.link(cam)
    cam.location = eye  # the game's sky box follows the camera sideways but not up, so street level sees its skyline high
    cam.rotation_euler = (math.pi / 2, 0, 0)  # image centre looks along +y
    sc.camera = cam
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.pixel_aspect_x = n, n // 2, 100, 1.0
    r.use_compositing = False
    sc.cycles.samples = 16
    r.image_settings.file_format = "OPEN_EXR"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "32"
    world = _render_pano(sc, str(Path(cache) / "sky_world.exr"), n, False)[..., :3]
    for o in panels_ob:
        o.hide_render = False
    hills = _render_pano(sc, str(Path(cache) / "sky_hills.exr"), n, True)
    h, w = hills.shape[:2]
    if panels:  # the level's own painted sky, whole
        sky = world * (1 - hills[..., 3:]) + hills[..., :3]
        if night:  # the box's ceiling is one dark colour with a hard edge against the panels: fade across it, and give it stars
            ceil = np.median(sky[:h // 10].reshape(-1, 3), 0)
            edge = np.minimum((sky[:h // 2].sum(2) > ceil.sum() * 1.6).argmax(0) + 6, h // 2)
            rim = np.median(sky[edge, np.arange(w)], 0)
            for x in range(w):
                a = max(edge[x] - h // 9, 0)
                t = ((np.arange(a, edge[x]) - a + 1) / (edge[x] - a))[:, None] ** 2
                sky[:a, x], sky[a:edge[x], x] = ceil, ceil * (1 - t) + rim * t
            rng = np.random.default_rng(8)
            for x, y, v in zip(rng.integers(0, w, 1400), (np.arccos(rng.uniform(0.2, 1, 1400)) / np.pi * h).astype(int), rng.uniform(0.3, 0.9, 1400)):
                if y < edge[x] - 8:
                    sky[y:y + 2, x:x + 2] = v
    else:
        mid = np.arange(w // 4, 3 * w // 4)
        hills[:, mid] = hills[:, (3 * w // 2 - 1 - mid) % w]
        sky = world * (1 - hills[..., 3:]) + hills[..., :3]
        below = h // 2 + max(2, h // 180)
        band = hills[h // 2 + 1:below]
        ground = np.median(band[band[..., 3] > 0.5][..., :3], axis=0)
        sky[below:] = ground
    np.savez_compressed(f, sky=sky.astype(np.float16))
    return sky


def fill_ceiling(sky):
    """A day level's painted walls end in one flat colour: the sky above them takes it, so the top of the box doesn't show."""
    h, w = sky.shape[:2]
    above = np.abs(sky - np.median(sky[:h // 16].reshape(-1, 3), 0)).sum(2) < 0.02
    first = above[h // 16:].argmin(0) + h // 16 + 10  # past the soft edge of the panel
    top = np.median(sky[first, np.arange(w)], 0)
    sky = sky.copy()
    sky[np.arange(h)[:, None] < first] = top
    return sky


def sea_below(sky, deep, horizon=None, seed=3):
    """A painted box whose lower half is one flat sea colour: deepen it away from the horizon and give it long wave streaks.
    horizon: first recolour that flat sea (not what is painted on it) to meet a real water surface's far colour."""
    h, w = sky.shape[:2]
    if horizon is not None:
        low = sky[h // 2:]
        near = np.clip(1.5 - np.abs(low - np.median(low.reshape(-1, 3), 0)).sum(2, keepdims=True) / 0.06, 0, 1)
        sky = sky.copy()
        sky[h // 2:] = low * (1 - near) + np.asarray(horizon, np.float32) * near
    below = (np.arange(h // 2, h) + 0.5) / h * 180 - 90  # degrees under the horizon
    m = np.clip(below / 30, 0, 1)[:, None, None] ** 0.7
    rng = np.random.default_rng(seed)
    small = rng.normal(size=(96, 512)).astype(np.float32)
    ry, rx = np.linspace(0, 95, h - h // 2), np.linspace(0, 511, w)
    y0, x0 = np.floor(ry).astype(int), np.floor(rx).astype(int)
    fy, fx = (ry - y0)[:, None], (rx - x0)[None]
    y1, x1 = np.minimum(y0 + 1, 95), (x0 + 1) % 512
    n = (small[y0][:, x0] * (1 - fx) + small[y0][:, x1] * fx) * (1 - fy) + (small[y1][:, x0] * (1 - fx) + small[y1][:, x1] * fx) * fy
    streak = 1 + 0.07 * n[..., None] * (1 - 0.6 * m)
    sky = sky.copy()
    sky[h // 2:] = (sky[h // 2:] * (1 - m) + np.asarray(deep, np.float32) * m) * streak
    return sky


def cube_faces(sky, size=1024):
    """Six faces in D3D order, sampled by game-space direction (game (x, y, z) = Blender (x, z, y))."""
    t = (np.arange(size) + 0.5) / size * 2 - 1
    u, v = np.meshgrid(t, t)
    one = np.ones_like(u)
    dirs = [(one, -v, -u), (-one, -v, u), (u, one, v), (u, -one, -v), (u, -v, one), (-u, -v, -one)]
    h, w = sky.shape[:2]
    out = []
    for gx, gy, gz in dirs:
        bx, by, bz = gx, gz, gy  # game -> Blender
        r = np.sqrt(bx * bx + by * by + bz * bz)
        # Cycles equirect: longitude 0 at -Y is image centre, x to the right
        lon = np.arctan2(bx, by)
        lat = np.arcsin(np.clip(bz / r, -1, 1))
        px = ((lon / (2 * np.pi) + 0.5) * w - 0.5) % w
        py = np.clip((0.5 - lat / np.pi) * h - 0.5, 0, h - 1)
        x0, y0 = np.floor(px).astype(np.int32), np.floor(py).astype(np.int32)
        fx, fy = (px - x0)[..., None], (py - y0)[..., None]
        x1, y1 = (x0 + 1) % w, np.minimum(y0 + 1, h - 1)
        out.append((sky[y0, x0] * (1 - fx) + sky[y0, x1] * fx) * (1 - fy) + (sky[y1, x0] * (1 - fx) + sky[y1, x1] * fx) * fy)
    return out


def island_shore(sky, horizon):
    """Replace the Water Park's painted pyramids and their upside-down copies together."""
    mid, width = sky.shape[0] // 2, sky.shape[1]
    y = np.arange(180)[:, None]
    x = np.arange(width)[None] * (2 * np.pi / width)
    land = sky[mid - 180:mid][::-1]
    # The clouds sit above the islands. Continue the sky gradient through the yellow peaks.
    clear = np.zeros_like(land)
    clear[..., 1] = np.minimum(0.57, 0.73 - 0.0017 * y)
    clear[..., 2] = 0.99
    # Carry the clouds down behind peaks that used to cut into their lower edge.
    peaks = (land[..., 0] > 0.2) & (land[..., 2] < 0.75)
    top = np.where(peaks, y, 0).max(0)
    above = land[np.minimum(top + 6, len(land) - 1), np.arange(width)]
    backdrop = np.where(y[..., None] <= top[None, :, None] + 3, above, land)
    # Reconstruct the sun rings hidden by the old dunes from their unobstructed right half.
    radius = np.hypot((np.arange(width) - 102 + width // 2) % width - width // 2, y - 63)
    rings = land[63, 102:422].copy()
    original = land.copy()
    land[:] = clear + (backdrop - clear) * np.clip((y - 81) / 10, 0, 1)[..., None]
    sun = rings[np.minimum(radius.round().astype(int), 319)]
    sun += (original - sun) * np.clip((y - 82) / 20, 0, 1)[..., None]
    land += (sun - land) * np.clip((331 - radius) / 21, 0, 1)[..., None]
    water = sky[mid:mid + 100]
    sky[mid:] = horizon
    rng = np.random.default_rng(42)
    ridge = np.zeros_like(x)
    for i in range(10):
        centre = (i + rng.uniform(-0.2, 0.2)) * np.pi / 5
        span = rng.uniform(0.09, 0.24)
        height = rng.uniform(42, 105)
        for offset, radius, lift in ((0, 0.85, 1), (-0.56, 0.63, rng.uniform(0.34, 0.87)), (0.79, 0.54, rng.uniform(0.24, 0.62))):
            d = (x - centre - span * offset + np.pi) % (2 * np.pi) - np.pi
            ridge = np.maximum(ridge, height * lift * np.maximum(0, 1 - (d / (span * radius)) ** 2) ** 1.65)
    ridge *= 1 + 0.10 * np.sin(64 * x) + 0.05 * np.cos(161 * x)
    leaves = np.abs(np.sin(286 * x + 0.75 * np.sin(102 * x)))
    canopy = ridge + np.minimum(ridge, 3.5 + 2 * np.cos(135 * x)) * leaves
    beach = np.minimum(10, ridge * 0.35)
    colour = np.where((y < beach)[..., None], [0.98, 0.77, 0.38],
                      np.where((y > 0.53 * ridge + 6 * np.sin(71 * x))[..., None],
                               [0.21, 0.58, 0.47], [0.08, 0.41, 0.37]))
    colour *= (0.97 + 0.07 * np.sin(93 * x) + 0.04 * np.sin(228 * x))[..., None]
    alpha = np.clip((canopy - y) / 2, 0, 1)
    land += (colour - land) * alpha[..., None]
    # Compress and ripple the reflection, fading it into the water before the painted sea ends.
    depth = y[:len(water)]
    sample = np.maximum(0, 1.54 * depth + 3 * np.sin(2.4 * depth + 32 * x)).astype(int)
    ix = np.arange(width)
    ripple = alpha[sample, ix] * 0.55 * np.clip(1 - depth / 73, 0, 1)
    water += (land[sample, ix] - water) * ripple[..., None]
    return sky
