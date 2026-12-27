# The matter of the eruptions (src/eruption.ts): fire, smoke and liquid that Blender really simulates, saved as sheets of
# frames in public/textures/combat. A gas sheet keeps heat in red, cover in green and the light on the smoke in blue; a liquid
# one keeps the normal in red and green and cover in blue. The game gives them the colours of each enemy.
#   sh tools/blender/build.sh elementos estallido salpicadura      several minutes for the fire
import bpy, math, os, sys, random, shutil, tempfile, time
import numpy as np

OUT, NAMES = sys.argv[sys.argv.index('--') + 1], sys.argv[sys.argv.index('--') + 2:]
FRAMES, COLS, TILE = 36, 6, 256
RES, KEEP = int(os.environ.get('RES', 112)), os.environ.get('CACHE')

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.fps = 30; s.frame_start = 1
    return s

def domain(size, height, last, kind='GAS'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height / 2)); d = bpy.context.object; d.scale = (size, size, height); d.name = 'domain'
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = d.modifiers.new('fluid', 'FLUID'); m.fluid_type = 'DOMAIN'; s = m.domain_settings
    s.domain_type = kind; s.resolution_max = RES; s.cache_type = 'ALL'; s.cache_frame_start = 1; s.cache_frame_end = last
    s.cache_directory = tempfile.mkdtemp(prefix='fluid'); s.use_adaptive_timesteps = True; s.cfl_condition = 3; s.timesteps_min = 1; s.timesteps_max = 3
    return d, s

def flow(at, r, speed, normal=0., until=4, fuel=1.4, density=1., kind='BOTH', temperature=2.):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=at); o = bpy.context.object
    m = o.modifiers.new('fluid', 'FLUID'); m.fluid_type = 'FLOW'; f = m.flow_settings; f.flow_type = kind; f.flow_behavior = 'INFLOW'
    f.use_initial_velocity = True; f.velocity_coord = speed; f.velocity_normal = normal; f.subframes = 0
    if kind != 'LIQUID': f.fuel_amount = fuel; f.density = density; f.temperature = temperature; f.surface_distance = 1.
    f.use_inflow = True; f.keyframe_insert('use_inflow', frame=1); f.use_inflow = False; f.keyframe_insert('use_inflow', frame=until)
    return o

def bake(d):
    # CACHE=<folder> keeps the simulation of a gas, to change only how it is seen. Blender empties its own folder when it starts.
    if KEEP and os.path.isdir(KEEP): return
    bpy.context.view_layer.objects.active = d; d.select_set(True); t = time.time()
    bpy.ops.fluid.bake_all()
    if KEEP: shutil.copytree(os.path.join(bpy.path.abspath(d.modifiers['fluid'].domain_settings.cache_directory), 'data'), KEEP)
    print('BAKED', round(time.time() - t), 's')

# ------------------------------------------------------------ gas: read the grids and look through them
def grids(folder, frame, shape):
    import openvdb
    path = os.path.join(KEEP or os.path.join(folder, 'data'), 'fluid_data_%04d.vdb' % frame); out = {}
    for g in openvdb.readAllGridMetadata(path):
        if g.name in ('density', 'flame', 'temperature', 'heat', 'fuel'):
            grid = openvdb.read(path, g.name); a = np.zeros(shape, np.float32); grid.copyToArray(a); out[g.name] = a
    return out

def look(density, flame, smoke=9., glow=6.):
    """Seen from the front (-y): x to the right, z upwards. Returns heat, cover and light."""
    # light from the upper left and a little in front, one shear for each step down
    dens = density.copy(); shade = np.zeros_like(dens); acc = np.zeros(dens.shape[:2], np.float32); k = 26. / dens.shape[2]
    for z in range(dens.shape[2] - 1, -1, -1):
        acc = np.roll(np.roll(acc, 1 if z % 2 else 0, 0), 1 if z % 3 == 0 else 0, 1); shade[:, :, z] = acc; acc = acc + dens[:, :, z] * k
    lit = np.exp(-1.5 * shade); step = 1. / dens.shape[1]
    seen = np.ones((dens.shape[0], dens.shape[2]), np.float32); heat = np.zeros_like(seen); light = np.zeros_like(seen); cover = np.zeros_like(seen)
    # thin sheets of burning gas, not a full cloud: only where the flame changes does it shine fully
    soft = lambda a: sum(np.roll(a, k, x) * w for x in range(3) for k, w in ((-1, .25 / 3), (0, .5 / 3), (1, .25 / 3)))
    gx, gy, gz = np.gradient(flame); sheet = np.sqrt(gx * gx + gy * gy + gz * gz); sheet = np.clip(soft(sheet) * dens.shape[2] / 20., 0, 1.8); burn = flame * (.22 + sheet)
    for y in range(dens.shape[1]):
        # the lumps wear a skin of soot: the hollows between them are the hottest
        a = 1. - np.exp(-(dens[:, y] * smoke + burn[:, y] * glow) * step * 4.); e = np.minimum(flame[:, y], 1.2) ** 1.7 * (.30 + .75 * sheet[:, y]) * (1.55 - 1.15 * lit[:, y])
        heat += seen * a * e; light += seen * a * lit[:, y]; cover += seen * a; seen *= 1. - a
    return heat, cover, light / np.maximum(cover, 1e-3)

LATTICE = np.random.default_rng(3).random((32, 32, 32)).astype(np.float32)
def noise(p):
    i = np.floor(p).astype(np.int32); f = p - i; f = f * f * (3 - 2 * f); i &= 31; j = (i + 1) & 31; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + LATTICE[(j if a else i)[..., 0], (j if b else i)[..., 1], (j if c else i)[..., 2]] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return o
def fray(density, flame, t):
    """Fine turbulence, smaller than the cells of the simulation. It opens with the burst and rolls inside it."""
    n = density.shape; at = np.stack(np.meshgrid(*[np.arange(k, dtype=np.float32) for k in n], indexing='ij'), -1); mass = density + flame
    near = mass.copy()
    for x in range(3): near = np.maximum(near, np.maximum(np.roll(near, 5, x), np.roll(near, -5, x)))
    on = near > .01; p = at[on]; q = (p - np.array([n[0] / 2, n[1] / 2, 0], np.float32)) / n[2] / (.42 + .95 * t) + 40
    a = noise(q * 7 + np.array([0, 0, -1.6 * t], np.float32)); b = noise(q * 15 + a[:, None] * 1.4 - np.array([0, 0, 3 * t], np.float32)); c = noise(q * 33 + b[:, None] * 1.6); d = noise(q * 64 + c[:, None])
    # the lumps are pushed out of round before they are eaten
    push = np.stack([a - .5 + .7 * (b - .5), noise(q * 9 + 11.) - .5 + .7 * (c - .5), noise(q * 9 + 23.) - .5 + .7 * (b - .5)], -1) * n[2] * (.05 + .16 * t)
    i = np.clip(np.round(p + push), 0, np.array(n) - 1).astype(np.int32); i = (i[:, 0], i[:, 1], i[:, 2]); e, f = density[i], flame[i]
    billow = 1 - np.abs(2 * (a * .42 + b * .30 + c * .18 + d * .10) - 1); bite = .46 * a + .30 * b + .16 * c + .08 * d
    dens, fire = np.zeros_like(density), np.zeros_like(flame); thin = np.clip(1 - e / .55, 0, 1)
    dens[on] = np.clip(e - (bite - .38) * (.15 + .55 * thin) * .7, 0, None) * (.55 + .9 * bite) * (e > .004); fire[on] = np.clip(f * (.10 + 2.0 * np.clip(billow - .32, 0, 1)) - .20 * np.clip(bite - .46, 0, 1) * 5 * (.6 + t) * f, 0, None)
    return dens, fire

def fit(img, tile):
    """nearest power is not needed: box average down or bilinear up to a square tile"""
    h, w = img.shape; y = np.linspace(0, h - 1, tile); x = np.linspace(0, w - 1, tile); y0 = np.floor(y).astype(int); x0 = np.floor(x).astype(int)
    y1 = np.minimum(y0 + 1, h - 1); x1 = np.minimum(x0 + 1, w - 1); fy = (y - y0)[:, None]; fx = (x - x0)[None]
    return (img[y0][:, x0] * (1 - fx) + img[y0][:, x1] * fx) * (1 - fy) + (img[y1][:, x0] * (1 - fx) + img[y1][:, x1] * fx) * fy

def save(name, tiles):
    rows = math.ceil(len(tiles) / COLS); sheet = np.zeros((rows * TILE, COLS * TILE, 4), np.float32); sheet[..., 3] = 1
    edge = np.minimum(np.arange(TILE), np.arange(TILE)[::-1]) / 7.; edge = np.clip(edge, 0, 1); rim = np.minimum.outer(edge, edge)
    for i, t in enumerate(tiles):
        r, c = divmod(i, COLS); y = (rows - 1 - r) * TILE
        for k in range(3): sheet[y:y + TILE, c * TILE:(c + 1) * TILE, k] = np.clip(t[..., k], 0, 1) * (rim if t.shape[-1] == 3 or k == 2 else 1)
    im = bpy.data.images.new(name, COLS * TILE, rows * TILE, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.join(OUT, name + '.png'); im.file_format = 'PNG'; im.save(); print('PANEL', name, len(tiles))

def gas(name, d, s, first, last, crop, smoke, glow, gain, pace=1.):
    folder = bpy.path.abspath(s.cache_directory); shape = tuple(round(v / max(d.dimensions) * RES) for v in d.dimensions)
    tiles, peak = [], 0
    for f in (first + (last - first) * np.linspace(0, 1, FRAMES) ** pace).round().astype(int):
        g = grids(folder, int(f), shape); zero = np.zeros(shape, np.float32)
        h, c, l = look(*fray(g.get('density', zero), g.get('flame', zero), len(tiles) / FRAMES), smoke, glow); peak = max(peak, float(h.max()))
        x0, x1, z0, z1 = crop; n, m = h.shape; cut = lambda a: a[int(x0 * n):int(x1 * n), int(z0 * m):int(z1 * m)].T
        h, c, l = cut(h), cut(c), cut(l); tiles.append(np.stack([fit(1 - np.exp(-gain * h), TILE), fit(c, TILE), fit(l, TILE)], -1))
    print('peak', peak, shape); save(name, tiles)
    shutil.rmtree(folder, ignore_errors=True)

def estallido():
    """a burst on the ground: lumps thrown outwards that roll over themselves, burn and leave their smoke"""
    clean(); random.seed(5); last = 44; d, s = domain(5., 5., last)
    s.vorticity = .42; s.flame_vorticity = 1.; s.burning_rate = .38; s.flame_smoke = 1.; s.flame_max_temp = 3.4; s.flame_ignition = 1.5; s.alpha = .45; s.beta = 1.5; s.use_dissolve_smoke = True; s.dissolve_speed = 24
    for k in range(19):
        a = k * 2.39996; e = .05 + 1.45 * ((k + .5) / 19) ** .8; out = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); v = 19. + 13. * random.random()
        flow((out[0] * .34, out[1] * .34, .20 + out[2] * .34), .07 + .08 * random.random(), tuple(v * c for c in out), 2., 4 + k % 3, fuel=1.9)
    s.time_scale = .8; bake(d); gas('estallido', d, s, 2, last, (.13, .87, 0., .74), 17., 5., 2.2, 1.2)

def salpicadura():
    """liquid thrown up from a blow: sheets that tear into threads and drops"""
    clean(); random.seed(8); last = 24; d, s = domain(4.4, 3.6, last, 'LIQUID')
    s.use_mesh = True; s.mesh_scale = 2; s.mesh_particle_radius = 1.6; s.mesh_concave_upper = 2.4; s.mesh_smoothen_pos = 2; s.flip_ratio = .97; s.particle_radius = 1.3; s.use_diffusion = True; s.surface_tension = .08
    for k in range(17):
        a = k * 2.39996; e = .70 + .80 * random.random(); v = 6.5 + 6.5 * random.random(); out = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
        flow((out[0] * .32, out[1] * .32, .16 + .12 * random.random()), .09 + .07 * random.random(), tuple(v * c for c in out), 0., 3 + k % 3, kind='LIQUID')
    bake(d); s2 = bpy.context.scene
    for o in bpy.data.objects:
        if o != d: o.hide_render = True
    m = bpy.data.materials.new('n'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); g = t.nodes.new('ShaderNodeNewGeometry'); v = t.nodes.new('ShaderNodeVectorTransform')
    v.vector_type = 'NORMAL'; v.convert_from = 'WORLD'; v.convert_to = 'CAMERA'; k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = (.5, .5, .5); k.inputs[2].default_value = (.5, .5, .5)
    t.links.new(g.outputs['Normal'], v.inputs[0]); t.links.new(v.outputs[0], k.inputs[0]); t.links.new(k.outputs[0], e.inputs['Color']); t.links.new(e.outputs[0], out.inputs[0]); d.data.materials.clear(); d.data.materials.append(m)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 3.5; cam = bpy.data.objects.new('c', c); s2.collection.objects.link(cam); pitch = .38; cam.location = (0, -9 * math.cos(pitch), 1.50 + 9 * math.sin(pitch)); cam.rotation_euler = (math.pi / 2 - pitch, 0, 0); s2.camera = cam
    s2.render.engine = 'CYCLES'; s2.cycles.samples = 12; s2.cycles.use_denoising = False; s2.cycles.max_bounces = 0; s2.render.film_transparent = True; s2.view_settings.view_transform = 'Raw'; s2.render.resolution_x = s2.render.resolution_y = TILE; s2.render.image_settings.file_format = 'OPEN_EXR'; s2.render.image_settings.color_mode = 'RGBA'
    tiles = []; tmp = tempfile.mkdtemp()
    for f in (2 + (last - 2) * np.linspace(0, 1, FRAMES) ** 1.1).round().astype(int):
        s2.frame_set(int(f)); s2.render.filepath = os.path.join(tmp, 'f.exr'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(s2.render.filepath, check_existing=False); a = np.array(im.pixels[:], np.float32).reshape(TILE, TILE, 4); bpy.data.images.remove(im)
        al = np.maximum(a[..., 3:], 1e-4); n = np.where(a[..., 3:] > .01, a[..., :2] / al, .5); tiles.append(np.concatenate([n, a[..., 3:], a[..., 3:]], -1))
    save('salpicadura', tiles); shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    for n in NAMES: t = time.time(); globals()[n](); print('TOTAL', n, round(time.time() - t))
