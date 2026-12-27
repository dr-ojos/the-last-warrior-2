"""Blender helpers for sculpted armour: solids from numpy, painted materials and flat renders.

A panel is modelled lying flat, in x and y, with its relief in z. Rendered from above
with an orthographic camera it gives the colour and the normal map of a game surface.
"""
import bpy, math, numpy as np
from mathutils import Vector

tau = math.tau
def odd(i):
    x = math.sin(i * 127.1 + 11.7) * 43758.5453
    return x - math.floor(x)
def srgb(h, a=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (a,)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    # The specialised kernels take minutes to compile and these renders take seconds.
    if hasattr(prefs, 'kernel_optimization_level'): prefs.kernel_optimization_level = 'OFF'
    for d in prefs.devices: d.use = True
    s.cycles.device = 'GPU'; s.cycles.use_light_tree = False
    return s

class Solid:
    """Vertices, quads and one tone per vertex, joined into a single object."""
    def __init__(self): self.v, self.f, self.k, self.n = [], [], [], 0
    def grid(self, P, k=.5, close=False, keep=None):
        """`keep` says which vertices stay. A face goes when it loses one."""
        r, c = P.shape[:2]
        i = np.arange(r * c).reshape(r, c)
        if close: i = np.concatenate([i, i[:, :1]], 1)
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        if keep is not None: q = q[keep.reshape(-1)[q].all(1)]
        self.f.append(q + self.n); self.v.append(P.reshape(-1, 3)); self.k.append(np.broadcast_to(k, (r, c)).reshape(-1)); self.n += r * c
    def tube(self, path, radius, k=.5, sides=10, flat=1.0):
        """`path` is n×3. `radius` is one number or n numbers. `flat` squeezes the height."""
        p = np.asarray(path, float); n = len(p); r = np.broadcast_to(np.asarray(radius, float), (n,))
        t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        up = np.array([0, 0, 1.0]); s = np.cross(t, up); l = np.linalg.norm(s, axis=1, keepdims=True)
        s = np.where(l > 1e-4, s / np.maximum(l, 1e-9), [1.0, 0, 0]); b = np.cross(s, t)
        a = np.linspace(0, tau, sides, endpoint=False)
        ring = p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * s[:, None] + flat * np.sin(a)[None, :, None] * b[:, None])
        # Closed ends, so that the voxel skin sees a solid.
        ring = np.concatenate([np.repeat(p[:1, None], sides, 1), ring, np.repeat(p[-1:, None], sides, 1)])
        self.grid(ring, k, True)
    def ball(self, c, r, k=.5, n=16, spin=0.0):
        r = np.broadcast_to(np.asarray(r, float), (3,))
        th = np.linspace(0, math.pi, n); ph = np.linspace(0, tau, n * 2, endpoint=False)
        x, y, z = np.sin(th)[:, None] * np.cos(ph) * r[0], np.sin(th)[:, None] * np.sin(ph) * r[1], np.cos(th)[:, None] * np.ones_like(ph) * r[2]
        co, si = math.cos(spin), math.sin(spin)
        self.grid(np.stack([c[0] + x * co - y * si, c[1] + x * si + y * co, c[2] + z], -1), k, True)
    def build(self, name, mat=None, smooth=True):
        v, f, k = np.concatenate(self.v), np.concatenate(self.f), np.concatenate(self.k)
        m = bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co', v.ravel())
        m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel()); m.polygons.add(len(f))
        m.polygons.foreach_set('loop_start', np.arange(0, f.size, 4)); m.update(calc_edges=True)
        a = m.attributes.new('tone', 'FLOAT', 'POINT'); a.data.foreach_set('value', k)
        if smooth: m.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
        o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o)
        if mat: m.materials.append(mat)
        return o

def spline(points, n=24):
    """Catmull-Rom through the points, as an n×d array."""
    p = np.asarray(points, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for t in np.linspace(0, len(p) - 3 - 1e-6, n):
        i = int(t); f = t - i; a, b, c, d = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)

def painted(name, tones, ink='#0d0508', shine='#ffffff', wear=None, scale=1.0, patch=1.0, wear_at=.52, hammer=.35, scratch=.5, ao=.35, glow=None, lift=.60, strokes=.62, soft=.07, slant=(.55, 1.5, 1), lamp=1.0):
    """Hand painted look: patches of tone, ink in the cavities, worn edges, scratches and small dents.
    `tones` goes from dark to light. `soft` blends them and `slant` stretches the strokes.
    `lamp` is how much light is painted in: a solid seen from every side takes little."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.cycles.emission_sampling = 'NONE'  # paint, not lamps
    t = m.node_tree; t.nodes.clear(); N, L = t.nodes, t.links
    def node(kind, **kw):
        n = N.new('ShaderNode' + kind)
        for k, v in kw.items():
            if k in n.inputs: n.inputs[k].default_value = v
            else: setattr(n, k, v)
        return n
    def mth(op, a, b=0.0, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if hasattr(v, 'node'): L.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    def step(x, lo, hi):
        n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; L.new(x, n.inputs['Value'])
        n.inputs['From Min'].default_value = lo; n.inputs['From Max'].default_value = hi
        return n.outputs['Result']
    def mix(f, a, b):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'node'): L.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[2]
    co = node('TexCoord').outputs['Object']
    def noise(s, detail=3.0, warp=0.0, stretch=None, turn=0.0):
        n = node('TexNoise', Scale=s / scale, Detail=detail, Distortion=warp)
        if stretch:
            mp = node('Mapping'); mp.inputs['Scale'].default_value = stretch; mp.inputs['Rotation'].default_value = (0, 0, turn); L.new(co, mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector'])
        else: L.new(co, n.inputs['Vector'])
        return n.outputs[0]
    tone = node('Attribute', attribute_name='tone').outputs['Fac']
    # Relief of the metal: soft hammering and long scratches.
    cut = mth('MAXIMUM', step(noise(2.2, 1, .2, (.35, 9, 1), .5), .70, .74), step(noise(2.0, 1, .2, (.3, 10, 1), -.7), .715, .75))
    height = mth('SUBTRACT', mth('MULTIPLY', noise(4.5, 3), hammer), mth('MULTIPLY', cut, .10 * scratch))
    bump = node('Bump', Strength=.55, Distance=.10 * scale); L.new(height, bump.inputs['Height'])
    normal = bump.outputs[0]
    # Tone.
    # Broad soft strokes that slant like a brush, not blotches.
    f = mth('ADD', mth('MULTIPLY', mth('SUBTRACT', noise(1.5 * patch, 4, .3, slant, .55), .5), strokes), mth('ADD', mth('MULTIPLY', mth('SUBTRACT', tone, .5), .55), lift))
    colour = srgb(tones[0])
    for i, c in enumerate(tones[1:]):
        at = (i + 1) / len(tones); colour = mix(step(f, at - soft, at + soft), colour, srgb(c))
    # Painted light from the upper left.
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L.new(normal, dot.inputs[0]); dot.inputs[1].default_value = Vector((-.42, .58, .70)).normalized()
    lum = dot.outputs['Value']
    colour = mix(mth('MULTIPLY', mth('SUBTRACT', 1.0, step(lum, .28, .46)), .72 * lamp), colour, srgb(tones[0]))
    colour = mix(mth('MULTIPLY', step(lum, .905, .945), .85 * lamp), colour, srgb(shine))
    colour = mix(mth('MULTIPLY', cut, .55 * scratch), colour, srgb(tones[0]))
    occ = node('AmbientOcclusion', samples=8, only_local=False); occ.inputs['Distance'].default_value = .55 * scale
    dark = occ.outputs['AO']
    # Worn edges: where a rounded normal departs from the real one, outside the cavities.
    bev = node('Bevel', samples=6); bev.inputs['Radius'].default_value = .035 * scale
    d2 = N.new('ShaderNodeVectorMath'); d2.operation = 'DOT_PRODUCT'; L.new(bev.outputs[0], d2.inputs[0]); L.new(node('NewGeometry').outputs['Normal'], d2.inputs[1])
    edge = mth('MULTIPLY', mth('SUBTRACT', 1.0, step(d2.outputs['Value'], .90, .985)), step(noise(3.2, 4), wear_at, wear_at + .05))
    colour = mix(mth('MULTIPLY', edge, step(dark, .55, .75)), colour, srgb(wear or shine))
    colour = mix(mth('MULTIPLY', mth('SUBTRACT', 1.0, step(dark, ao + .20, .97)), .62), colour, srgb(tones[0]))
    colour = mix(mth('SUBTRACT', 1.0, step(dark, ao - .10, ao + .05)), colour, srgb(ink))
    if glow: colour = srgb(glow)
    pack = N.new('ShaderNodeVectorMath'); pack.operation = 'MULTIPLY_ADD'; L.new(normal, pack.inputs[0]); pack.inputs[1].default_value = (.5,) * 3; pack.inputs[2].default_value = (.5,) * 3
    em, out = node('Emission'), node('OutputMaterial'); em.name = 'paint'; L.new(em.outputs[0], out.inputs[0])
    swap = node('Mix', data_type='RGBA'); swap.name = 'swap'; swap.inputs[0].default_value = 0
    if hasattr(colour, 'node'): L.new(colour, swap.inputs[6])
    else: swap.inputs[6].default_value = colour
    L.new(pack.outputs[0], swap.inputs[7]); L.new(swap.outputs[2], em.inputs[0])
    return m

def shoot(path, box, width, samples=48, cut=False):
    """Renders the box (x0, y0, x1, y1) from above: `path`-color.webp and `path`-normal.webp.
    `cut` leaves what the piece does not cover transparent, for torn cloth."""
    s = bpy.context.scene; x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in s.collection.objects: s.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.location = ((x0 + x1) / 2, (y0 + y1) / 2, 20); cam.data.clip_end = 60; s.camera = cam
    r = s.render; r.resolution_x = width; r.resolution_y = round(width * h / w); r.resolution_percentage = 100
    r.film_transparent = False; r.image_settings.file_format = 'WEBP'; r.image_settings.color_mode = 'RGB'; r.filter_size = 1.1
    s.world = s.world or bpy.data.worlds.new('world'); s.world.use_nodes = True; behind = s.world.node_tree.nodes['Background'].inputs[0]
    s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.use_adaptive_sampling = False
    for kind, value, view in (('color', 0, 'Standard'), ('normal', 1, 'Raw')):
        for m in bpy.data.materials:
            if m.use_nodes and 'swap' in m.node_tree.nodes: m.node_tree.nodes['swap'].inputs[0].default_value = value
        s.view_settings.view_transform = view; s.cycles.samples = samples if value == 0 else max(16, samples // 2)
        behind.default_value = (.5, .5, 1, 1) if value else srgb('#4a2f10')
        r.film_transparent = cut and not value; r.image_settings.color_mode = 'RGBA' if r.film_transparent else 'RGB'; r.image_settings.quality = 90 if value else 84
        r.filepath = f'{path}-{kind}.webp'; bpy.ops.render.render(write_still=True)
