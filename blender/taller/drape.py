"""Folds from Blender's cloth solver, for the clothes of Xiákè.

Gravity points to -y and the viewer sits at +z, so that a settled cloth can be rendered from above like any other panel.
"""
import bpy, numpy as np
from kit import tau

def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def settle(rest, start, pin, close=False, frames=70, bend=.6, mass=.35, drag=1.0, inside=None, tension=18.0, gravity=9.8):
    """`rest` and `start` are rows×cols×3. `pin` holds one weight per vertex, 1 for the hand that holds the cloth."""
    r, c = rest.shape[:2]; i = np.arange(r * c).reshape(r, c)
    if close: i = np.concatenate([i, i[:, :1]], 1)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    m = bpy.data.meshes.new('cloth'); m.from_pydata(rest.reshape(-1, 3).tolist(), [], f.tolist())
    o = bpy.data.objects.new('cloth', m); bpy.context.collection.objects.link(o)
    o.shape_key_add(name='rest'); k = o.shape_key_add(name='start'); k.data.foreach_set('co', start.reshape(-1).astype(np.float32)); k.value = 1
    g = o.vertex_groups.new(name='pin'); w = np.broadcast_to(pin, (r, c)).reshape(-1)
    for n in np.nonzero(w > .01)[0]: g.add([int(n)], float(w[n]), 'REPLACE')
    s = bpy.context.scene; s.gravity = (0, -gravity, 0); s.frame_start, s.frame_end = 1, frames
    d = o.modifiers.new('cloth', 'CLOTH'); q = d.settings
    q.quality = 7; q.mass = mass; q.air_damping = drag; q.vertex_group_mass = 'pin'; q.rest_shape_key = m.shape_keys.key_blocks['rest']
    q.tension_stiffness = q.compression_stiffness = tension; q.shear_stiffness = tension * .5; q.bending_stiffness = bend
    d.point_cache.frame_start, d.point_cache.frame_end = 1, frames
    d.collision_settings.use_self_collision = True; d.collision_settings.self_distance_min = .012
    if inside is not None:
        # A body under the cloth: rows×sides×3.
        n, a = inside.shape[:2]; j = np.arange(n * a).reshape(n, a); j = np.concatenate([j, j[:, :1]], 1)
        b = bpy.data.meshes.new('body'); b.from_pydata(inside.reshape(-1, 3).tolist(), [], np.stack([j[:-1, :-1], j[:-1, 1:], j[1:, 1:], j[1:, :-1]], -1).reshape(-1, 4).tolist())
        body = bpy.data.objects.new('body', b); bpy.context.collection.objects.link(body); body.modifiers.new('hit', 'COLLISION'); body.collision.thickness_outer = .02
    for n in range(1, frames + 1): s.frame_set(n)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; v = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', v)
    for x in [o] + ([body] if inside is not None else []): bpy.data.objects.remove(x)
    return v.reshape(r, c, 3)

def finer(P, k, wrap=False):
    """Catmull-Rom between the rows and columns of the simulated grid."""
    def along(A, n, loop):
        m = len(A); t = np.linspace(0, m if loop else m - 1, n, endpoint=not loop); i = np.minimum(t.astype(int), m - 1 if loop else m - 2); f = (t - i).reshape((-1,) + (1,) * (A.ndim - 1))
        at = (lambda j: A[j % m]) if loop else (lambda j: A[np.clip(j, 0, m - 1)])
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    r, c = P.shape[:2]
    return np.swapaxes(along(np.swapaxes(along(P, (r - 1) * k + 1, False), 0, 1), c * k if wrap else (c - 1) * k + 1, wrap), 0, 1)

def sleeve(R, H, cols, rows, short=.86, cuff=.5, twist=0.0, seed=1, body=.5, **kw):
    """A tube longer than the limb inside: it is gathered between the two rings that hold it.
    `R` is the radius by height (0 top, 1 cuff). Returns angle, height and radius after settling."""
    rng = np.random.default_rng(seed); a = np.linspace(0, tau, cols, endpoint=False); v = np.linspace(0, 1, rows); A, V = np.meshgrid(a, v)
    r = R(V); rest = np.stack([np.sin(A) * r, H * (1 - V), np.cos(A) * r], -1)
    wob = 1 + .05 * np.sin(3 * A + 9 * V + rng.random() * 6) + .04 * np.sin(5 * A - 13 * V + rng.random() * 6)
    s = np.where(V > .97, cuff, 1) * r * np.where((V > .02) & (V < .97), wob, 1); B = A + twist * V
    start = np.stack([np.sin(B) * s, H * short * (1 - V) , np.cos(B) * s], -1)
    leg = np.stack([np.sin(A[::6, ::4]) * body * r[::6, ::4] * .9, H * 1.2 * (1 - V[::6, ::4]) - .1 * H, np.cos(A[::6, ::4]) * body * r[::6, ::4] * .9], -1)
    P = settle(rest, start, (V < .02) | (V > .97), close=True, inside=leg, **kw)
    return P, A, V
