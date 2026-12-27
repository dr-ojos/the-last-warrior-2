"""Sculpts Shiden, the knight of dark red plates of the user's picture: a closed helmet with two horns and eyes of light, a cuirass
that falls in a V of scales, angular pauldrons, claws, black trousers and a greatsword of black steel. He has almost no ornament.

  sh tools/blender/build.sh shiden
  LOOK=<folder> DRAFT=1.6 ...       only draws the clay there, to judge the shape. NEAR=1 draws the head and the chest

The game adds the long hair, the torn cape and the gloss (src/shiden-garb.ts). He is modelled standing with the arms down and then
laid on the rest pose of the warriors: REST has the joints of src/shiden-garb.ts and both must match. The sword is baked aside.

Two tools make almost everything. `lame` is a plate that wraps a limb between two drawn borders. `badge` is a flat outline with
pointed corners whose surface climbs from the edge like a cut stone, and that is then laid on the body.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guardia import *
from guardian import hull, REST as BODY, SX, SY, HX, HY, KN, AN, SKULL, SHRINK
from guardian_boots import SPLAY, ANKLE
from kaen import form, tilt, both

EL, WR = 1.335, 1.075                                       # his arms are a little longer than those of the warriors
SWORD = (1.0, 1.0, 0)                                       # where the sword is baked: its grip is here and its point looks up
REST = {k: v for k, v in BODY.items() if k in 'hips waist torso head'.split() or k[:-1] in 'arm hip knee ankle toe'.split()}
for s, n in ((1, 'L'), (-1, 'R')): REST.update({'elbow' + n: (s * (SX + SY - EL), SY, -.051), 'hand' + n: (s * (SX + SY - WR), SY, -.051), 'pad' + n: BODY['arm' + n]})
REST['sword'] = SWORD
INK = '#0a0405'; RED = ['#150305', '#330609', '#5a0c0d', '#841813']; GOLD = ['#0f1116', '#282d36', '#4c5360', '#8a94a4']; CLOTH = ['#0b090a', '#1a1516', '#2f2626', '#52433f']
rad = np.radians

# ---------------------------------------------------------------- paint. The blue channel tells the light of the game what it is: 0 cloth, .5 lacquer, 1 gold
def red(m, seed=0, tone=0.0):
    """Worn plate: the hammer's waves, soot in the hollows, pits and scratches that shine."""
    m.ramp(.52 + tone + .20 * fbm(m.v, (12, 7, 12), 3, seed) + .16 * noise(m.v, (60, 34, 60), seed + 2) * smooth(noise(m.v, 9, seed + 5), -.2, .4) + .10 * m.n[:, 1], RED); m.paint(INK, .45 * smooth(noise(m.v, 46, seed + 21), .42, .60) * smooth(noise(m.v, 11, seed + 22), -.05, .25))
    m.paint(INK, .34 * smooth(np.abs(noise(m.v, (74, 17, 74), seed + 11)), .035, .006) * smooth(noise(m.v, 13, seed + 12), .05, .30)); m.paint('#b8402f', .42 * smooth(np.abs(noise(m.v @ turn(.5, .3, .8).astype(np.float32), (120, 9, 120), seed + 31)), .030, .004) * smooth(noise(m.v, 15, seed + 32), .12, .34)); return m.finish(rough=.24, metal=.5)
def light_(m, d, w):
    """A seam of light, `d` away from its middle: a groove with a dark lip, a red edge and a white core."""
    m.push(-.0012 * smooth(d, w * 1.5, w * .8)); m.paint(INK, .90 * smooth(d, w * 2.3, w * 1.4)); k = smooth(d, w * 1.15, w * .75); m.paint('#ff2a14', k); m.paint('#ffb08c', smooth(d, w * .50, w * .15)); return m.finish(glow=.9, metal=0, mask=k)
def burn(m, lines, w=.0026, wide=()):
    """Seams of light on a `lame`, with the lines given on the plate itself: (u, v). Each one is straight between its points."""
    q = m.uv * A(m.size); d = np.full(len(q), 9., np.float32)
    for l, fat in [(l, 1) for l in lines] + [(l, 1.5) for l in wide]:
        c = np.asarray(l, np.float32) * A(m.size)
        for a, b in zip(c[:-1], c[1:]): e = b - a; h = np.clip(((q - a) @ e) / max(float(e @ e), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - h[:, None] * e, axis=1) / fat)
    return light_(m, np.where(m.face, d, 9).astype(np.float32), w)
def dark(m, seed=0, tone=0.0): m.ramp(.40 + tone + .10 * fbm(m.v, 12, 3, seed) + .14 * m.n[:, 1], ['#1a0c0b', '#2c1210', '#44201b', '#6a3a30']); return m.finish(rough=.30, metal=.5)
def steel(m, seed=0, tone=0.0): m.ramp(.45 + tone + .12 * fbm(m.v, 10, 3, seed) + .14 * m.n[:, 1], ['#221c19', '#3c332d', '#5d5046', '#8d7c69']); return m.finish(rough=.30, metal=.8)
def gild(m, on=1.0): k = Mesh.ramp(join(m), .52 + .10 * fbm(m.v, 20, 2, 5) + .20 * m.n[:, 1], GOLD).rgb; m.rgb = lerp(m.rgb, k, np.broadcast_to(np.asarray(on, np.float32), (len(m.v),))[:, None]); return m.finish(rough=.24, metal=1, mask=on)
def gold(m, seed=0, tone=0.0): return gild(m)
def cloth(m, seed=0, folds=1.0):
    """Black cloth with short drawn folds."""
    f = fbm(m.v, (16, 34, 16), 3, seed); g = np.abs(noise(m.v + .012 * fbm(m.v, 14, 2, seed + 3)[:, None], (9, 25, 9), seed + 1)) + .30 * smooth(noise(m.v, 11, seed + 9), -.1, .3); crease = smooth(g, .16, .02) * folds; m.push(.0042 * folds * f - .0036 * crease)
    m.ramp(.38 + .62 * f + .20 * m.n[:, 1], CLOTH); m.paint(INK, .75 * smooth(crease, .55, .95)); return m.finish(rough=.92, metal=0)
def rim(m, e, w, tone=None):
    """A border `w` wide, cut in the same red plate, with its edge worn bright and a line of ink inside. `tone='silver'` makes it of dark silver."""
    if not w: return m
    if tone == 'light': return light_(m, np.abs(e - .0030), .0026)
    silver = tone == 'silver'; w = w if silver else min(w, .0042); on = smooth(e, w + .0007, w - .0007); m.push(.0013 * smooth(e, w + .0010, w - .0012))
    if silver: gild(m, on)
    m.paint('#b4bdca' if silver else '#c4402e', (.75 if silver else .55) * smooth(np.abs(e - .0011), .0011, .0003) * on); return m.paint(INK, .80 * smooth(np.abs(e - w - .0008), .0011, .0003))
def lattice(m, seed=0, row=.036, long_=.066, lean=.78):
    """Scales cut on the plate itself, that fall in a V towards the ridge like bricks laid askew. The middle stays smooth."""
    a, y = np.abs(m.uv[:, 0] - .5) * m.size[0], m.v[:, 1]; c = (y - lean * a) / row; i = np.floor(c); f = c - i; rnd = lambda k: np.abs(np.sin(k * 12.9898 + seed) * 43758.5453) % 1; d = (a + lean * y) / long_ + rnd(i) * .6 + .5 * (i % 2); j = np.floor(d); g = d - j
    see = smooth(a, .016, .034) * m.face; there = smooth(noise(m.v, (14, 20, 14), seed), -.62, -.30); near = np.minimum(np.minimum(f, 1 - f) * row * .79, np.minimum(g, 1 - g) * long_ * .79); m.push((.0034 * (1 - f) + .0012 * rnd(i * 7 + j) - .0020 * smooth(near, .0022, .0004)) * see)
    m.rgb *= lerp(1, .80 + .36 * rnd(i * 3 + j * 5), see)[:, None]; m.rgb *= lerp(1, lerp(1.12, .72, f), see)[:, None]; m.paint('#cf4e36', .55 * see * there * smooth(np.abs(f * row * .79 - .0034), .0012, .0004)); return m.paint(INK, .92 * see * there * smooth(near, .0019, .0008))
VIEW = dict(front=(0, 1, 2, 1), back=(0, 1, 2, -1), out=(2, 1, 0, 1), into=(2, 1, 0, -1))
def score(m, view, lines, w=.0017, s=1, x=0.0, light='#ec7a55'):
    """Lines engraved on a plate as seen from one side: ink with a light edge below."""
    a, b, c, sign = VIEW[view]; u = m.v[:, a] if a == 2 else s * m.v[:, a] - x; v = m.v[:, b]; see = m.n[:, c] * sign * (s if c == 0 else 1); ok = np.flatnonzero(see > .10); d = np.full(len(m.v), 9.0, np.float32)
    for l in lines:
        q = np.asarray(spline(np.asarray(l, float), 40), np.float32); near = ok[(u[ok] > q[:, 0].min() - .02) & (u[ok] < q[:, 0].max() + .02) & (v[ok] > q[:, 1].min() - .02) & (v[ok] < q[:, 1].max() + .02)]
        for i in range(39): g = q[i + 1] - q[i]; e = np.stack([u[near], v[near]], 1) - q[i]; h = np.clip((e @ g) / max(float(g @ g), 1e-12), 0, 1); d[near] = np.minimum(d[near], np.linalg.norm(e - h[:, None] * g, axis=1))
    on = smooth(see, .10, .2); m.push(.0010 * smooth(d, w * 1.2, w * .3) * on); m.paint(INK, .85 * smooth(d, w * 1.9, w * 1.3) * on); return m.paint(light, smooth(d, w * .95, w * .55) * on)

def trace(m, lines, w=.0016, light='#ec7a55'):
    """The same on a `lame`, with the lines given on the plate itself: (u, v)."""
    q = m.uv * A(m.size); d = np.full(len(q), 9., np.float32)
    for l in lines:
        c = np.asarray(spline(np.asarray(l, float), 60), np.float32) * A(m.size)
        for a, b in zip(c[:-1], c[1:]): e = b - a; h = np.clip(((q - a) @ e) / max(float(e @ e), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - h[:, None] * e, axis=1))
    d = np.where(m.face, d, 9); m.push(.0010 * smooth(d, w * 1.2, w * .3)); m.paint(INK, .88 * smooth(d, w * 2.0, w * 1.3)); return m.paint(light, smooth(d, w * .95, w * .55))

# ---------------------------------------------------------------- tools
class Sec:
    """A limb or the trunk by its sections: (height, outwards, inwards, ahead, back). Angles go from the front, 0, to the outside, 90."""
    def __init__(self, rows, x=0.0, s=1, p=2.0):
        self.rows, self.x, self.s, self.p = rows, x, s, p; R = np.asarray(rows, float); y0 = R[::-1, 0]; self.ys = np.linspace(y0[0], y0[-1], 160); self.q = []
        for i in range(1, 5): e = np.pad(np.interp(self.ys, y0, R[::-1, i]), 9, mode='edge'); self.q.append(np.convolve(e, np.hanning(21)[1:-1] / np.hanning(21).sum(), 'valid')[:160])
    def shape(self): return form(self.rows, self.x, self.s, self.p)
    def reach(self, a, y):
        o, i, f, b = (np.interp(y, self.ys, v) for v in self.q); u, w = np.sin(a), np.cos(a); return ((np.abs(u) / np.where(u > 0, o, i)) ** self.p + (np.abs(w) / np.where(w > 0, f, b)) ** self.p) ** (-1 / self.p)
    def at(self, a, y, off=0.0):
        r = self.reach(a, y) + off; return np.stack(np.broadcast_arrays(self.x + self.s * np.sin(a) * r, y, np.cos(a) * r), -1)
def line_(q):
    if np.isscalar(q): return (lambda u: np.full(np.shape(u), float(q))), []
    k = np.asarray(q, float); return (lambda u: np.interp(u, k[:, 0], k[:, 1])), list(k[:, 0])
def apart_(v, pts):
    """Distance from each vertex to a dense line of points."""
    out = np.empty(len(v), np.float32)
    for i in range(0, len(v), 4000): out[i:i + 4000] = np.sqrt(((v[i:i + 4000, None] - pts[None]) ** 2).sum(-1).min(1))
    return out
def dense(p, step=.0010):
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, l[-1], max(int(l[-1] / step), 2)); return np.stack([np.interp(t, l, p[:, i]) for i in range(3)], 1).astype(np.float32)
def lame(bone, sec, a, top, bot, lift=.006, th=.0036, trim=.0060, sides='b', keel=(), coat=red, seed=0, tone=0.0, edge=None, step=.0020, after=None, shade_=True):
    """A plate round a limb. `a` are its angles in degrees and `top` and `bot` its borders, as heights or as points (u, height).
    `lift` is the distance to the body, one value, or from top to bottom. `keel` are ridges: (u, height, half width)."""
    A_, ka = line_([(0, a[0]), (1, a[1])] if len(a) == 2 and np.isscalar(a[0]) else a); T, kt = line_(top); B, kb = line_(bot); step = step * DRAFT; a0, a1 = A_(0.), A_(1.); ym = float(np.mean(T(np.linspace(0, 1, 9))))
    long_ = abs(rad(a1 - a0)) * float(sec.reach(np.array(rad((a0 + a1) / 2)), np.array(ym))) + 1e-6; uu = np.linspace(0, 1, 25); tall = max(float(np.linalg.norm(np.diff(sec.at(np.full(40, rad(float(A_(u)))), lerp(T(u), B(u), np.linspace(0, 1, 40)), .006), axis=0), axis=1).sum()) for u in uu); us = np.unique(np.round(np.concatenate([np.linspace(0, 1, max(int(long_ / step), 14)), ka, kt, kb, [k[0] for k in keel]]), 5)); vs = np.linspace(0, 1, max(int(tall / step), 7))
    U, V = np.meshgrid(us, vs, indexing='ij'); y = lerp(T(U), B(U), V); L = lift(U, V) if callable(lift) else np.interp(V, np.linspace(0, 1, len(np.atleast_1d(lift))), np.atleast_1d(lift)) if np.ndim(lift) else np.full(U.shape, lift)
    for u0, h, w in keel: L = L + h * np.clip(1 - np.abs(U - u0) / w, 0, 1)
    round_ = abs(a1 - a0) >= 359.9; g = rad(A_(U)); P, Q = sec.at(g, y, L), sec.at(g, y, L - th); n, k = U.shape; i = np.arange(n * k).reshape(n, k); f = lambda a, b, c, d: np.stack([x.ravel() for x in (a, b, c, d)], 1); o = i + n * k
    F = [f(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), f(o[:-1, :-1], o[:-1, 1:], o[1:, 1:], o[1:, :-1]), f(i[:-1, 0], o[:-1, 0], o[1:, 0], i[1:, 0]), f(i[:-1, -1], i[1:, -1], o[1:, -1], o[:-1, -1])]
    if round_: F[2:2] = []
    F += [f(i[0, :-1], i[0, 1:], o[0, 1:], o[0, :-1]), f(i[-1, :-1], o[-1, :-1], o[-1, 1:], i[-1, 1:])]; m = Mesh(np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]).astype(np.float32), np.concatenate(F)); c = np.stack([np.full(n * k, sec.x), y.ravel(), np.zeros(n * k)], 1)
    if np.einsum('ij,ij->i', m.n[:n * k], P.reshape(-1, 3) - c).mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
    E = dict(t=P[:, 0], b=P[:, -1], l=P[0], r=P[-1]); e = apart_(m.v, np.concatenate([dense(E[x]) for x in sides])) if sides and trim else np.full(len(m.v), 9., np.float32); front = np.r_[np.ones(n * k), np.zeros(n * k)]
    coat(m, seed, tone); m.paint(INK, .55 * (1 - front)); m.uv = np.concatenate([np.stack([U.ravel(), V.ravel()], 1)] * 2); m.size = (long_, tall); m.face = front > 0; e = np.where(front > 0, e, 9)
    if shade_: u_, v_ = m.uv.T; k = lerp(.16, 1.06, smooth(v_ * tall, -.004, min(.055, tall * .9)) ** .8) * lerp(1, .42, smooth(np.abs(u_ - .5) * 2, .45, 1.0) if not round_ else 0) * lerp(1, .62, smooth(v_, .72, 1.0) if tall > .10 else 0); m.rgb *= k[:, None]
    if after: after(m)
    rim(m, e, trim, edge); return hold(m, bone)
def hold(m, bone): return bone(m) if callable(bone) else m.bone(bone)
def outline(points, twin=False, n=14):
    """A closed outline. Each point is (x, y) or (x, y, sag): how much the side that leaves it sinks towards the inside, as a share of its length."""
    p = [(q[0], q[1], q[2] if len(q) > 2 else 0.0) for q in points]
    if twin: p = p + [(-p[i][0], p[i][1], p[i - 1][2]) for i in range(len(p) - 1, 0, -1) if abs(p[i][0]) > 1e-6] if abs(p[0][0]) < 1e-6 else p + [(-p[i][0], p[i][1], p[i - 1][2] if i else 0) for i in range(len(p) - 1, -1, -1)]
    xy = np.asarray([q[:2] for q in p], float); area = np.sum(xy[:, 0] * np.roll(xy[:, 1], -1) - np.roll(xy[:, 0], -1) * xy[:, 1]); out = []; t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i, (x, y, sag) in enumerate(p):
        a, b = xy[i], xy[(i + 1) % len(p)]; d = b - a; c = (a + b) / 2 + np.array([-d[1], d[0]]) * np.sign(area) * sag * 2; out.append(a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t * t if sag else a[None])
    return np.concatenate(out)
def inside(poly, x, y):
    """Distance to an outline, positive inside."""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32); d = np.full(x.shape, 9., np.float32); odd = np.zeros(x.shape, bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        e = b - a; h = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, (x - a[0] - h * e[0]) ** 2 + (y - a[1] - h * e[1]) ** 2)
        if a[1] != b[1]: odd ^= ((a[1] > y) != (b[1] > y)) & (x < e[0] * (y - a[1]) / e[1] + a[0])
    return np.sqrt(d) * np.where(odd, 1, -1)
def badge(bone, poly, place, high=.010, slope=.45, trim=.0060, coat=red, seed=0, tone=0.0, vox=.0013, foot=.0025, lip=.0012, holes=(), after=None, edge=None):
    """A cut stone with a drawn outline: `slope` is how fast it climbs from the edge and `high` where it stops. `place` lays (across, up, out) on the body."""
    lo, hi = poly.min(0), poly.max(0); vox_ = vox * DRAFT; C = Clay((*lo, -foot), (*hi, high + lip), vox); g = [C.lo[i] + np.arange(C.n[i]) * C.vox for i in range(3)]; X, Y = np.meshgrid(g[0], g[1], indexing='ij'); d = inside(poly, X, Y); z = g[2][None, None]
    top = lip + np.minimum(high, slope * np.maximum(d, 0))
    for hx, hy, rx, ry, deep in holes: r = np.hypot((np.abs(X) - hx) / rx, (Y - hy) / ry); top = top - deep * smooth(r, 1.05, .75)
    C.d[:] = np.maximum(np.maximum(-d[:, :, None], -foot - z), (z - top[:, :, None]) * .9); m = C.skin(); flat = m.v.copy(); e = inside(poly, flat[:, 0], flat[:, 1]); m.flat = flat; up = flat[:, 2] > -foot * .5
    m.v = place(flat[:, 0], flat[:, 1], flat[:, 2]).astype(np.float32); m._n = None
    if np.einsum('ij,ij->i', m.n, (place(flat[:, 0], flat[:, 1], flat[:, 2] + .001) - m.v))[flat[:, 2] > lip * .8].mean() < 0: m = Mesh(m.v, m.q[:, ::-1]); m.flat = flat
    coat(m, seed, tone); rim(m, np.where(up, e, 9), trim, edge)
    if after: after(m, e)
    return hold(m, bone)
def on(sec, a, y, lift=.008, lean=0.0, roll=0.0, bend=0.0):
    """Lays a badge on a limb. `lean` moves it away from the body as it climbs and `bend` does it faster."""
    r = float(sec.reach(np.array(rad(a)), np.array(y))) + lift; c, d = math.cos(roll), math.sin(roll)
    def f(u, v, h): u, v = u * c - v * d, u * d + v * c; return sec.at(rad(a) + u / r, y + v, lift + h + lean * v + bend * v * v)
    return f
def flat(c, R, bow=0.0): return lambda u, v, h: A(c) + np.stack([u, v, h - bow * u * u], -1) @ np.asarray(R).T
def spike(bone, path, W, H, face=(0, 0, 1), coat=red, seed=0, tone=0.0, trim=0.0, n=60, W2=None):
    """A blade along a line, with a ridge on both faces. `W` and `H` are its widths and thicknesses along it. `face` is where the flat side looks."""
    p = np.asarray(spline(np.asarray(path, float), n)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = np.linspace(0, 1, n); w = np.interp(t, np.linspace(0, 1, len(W)), W); w2 = w if W2 is None else np.interp(t, np.linspace(0, 1, len(W2)), W2); h = np.interp(t, np.linspace(0, 1, len(H)), H); rows = []
    for q, d, a_, b_, k in zip(p, T, w, w2, h): a = np.cross(d, A(face)); a /= np.linalg.norm(a); b = np.cross(a, d); rows.append([q + a * a_, q + a * a_ * .5 + b * k * .62, q + b * k, q - a * b_ * .5 + b * k * .62, q - a * b_, q - a * b_ * .5 - b * k * .62, q - b * k, q + a * a_ * .5 - b * k * .62])
    m = loft(rows, 5); k = len(m.v) // n; j = np.tile(np.arange(k), n) / 5; edge = np.minimum(np.abs((j + 2) % 4 - 2), 9); wide = np.repeat(np.maximum((w + w2) / 2, 1e-4), k); coat(m, seed, tone); e = edge * wide * .5
    if trim: gild(m, smooth(e, trim, trim * .7)); m.paint(INK, .8 * smooth(np.abs(e - trim * 1.12), trim * .22, trim * .08))
    return hold(m, bone)

# ---------------------------------------------------------------- the body
TRUNK = Sec([(1.665, .044, .044, .042, .048), (1.62, .050, .050, .046, .058), (1.595, .074, .074, .052, .070), (1.572, .118, .118, .068, .086), (1.545, .150, .150, .092, .100), (1.50, .163, .163, .114, .108), (1.45, .161, .161, .120, .106), (1.40, .147, .147, .112, .099),
    (1.34, .132, .132, .100, .090), (1.28, .121, .121, .090, .081), (1.235, .118, .118, .087, .079), (1.18, .130, .130, .091, .092), (1.12, .144, .144, .090, .112), (1.08, .138, .138, .084, .118), (1.04, .098, .098, .060, .102), (1.015, .074, .074, .042, .086), (.998, .040, .040, .020, .056), (.988, .012, .012, .006, .020)], p=2.25)
LEG = [(1.19, .030, .036, .034, .050), (1.14, .062, .060, .066, .088), (1.08, .080, .076, .082, .100), (1.02, .093, .083, .092, .099), (.95, .095, .074, .094, .087), (.87, .085, .058, .086, .072), (.79, .066, .043, .069, .056), (.72, .052, .040, .057, .046), (.66, .046, .041, .055, .040), (.61, .044, .040, .051, .044),
    (.55, .054, .045, .047, .064), (.48, .061, .049, .045, .076), (.41, .056, .045, .042, .070), (.32, .042, .035, .037, .050), (.23, .031, .028, .031, .035), (.15, .028, .027, .030, .031), (.09, .029, .029, .033, .035)]
ARM = [(1.582, .022, .022, .022, .022), (1.565, .036, .034, .038, .038), (1.54, .045, .040, .046, .046), (1.50, .043, .039, .045, .045), (1.45, .041, .038, .043, .043), (1.40, .040, .036, .040, .040), (1.335, .037, .034, .038, .037), (1.30, .038, .034, .039, .036), (1.24, .035, .031, .035, .033), (1.17, .029, .027, .029, .028), (1.11, .025, .024, .026, .025), (1.06, .023, .023, .025, .024)]
PAD = [(1.596, .006, .010, .006, .006), (1.592, .032, .046, .034, .034), (1.582, .050, .066, .054, .054), (1.560, .059, .070, .064, .064), (1.534, .065, .070, .072, .072), (1.489, .068, .068, .075, .075), (1.434, .066, .066, .074, .074), (1.374, .060, .062, .068, .068)]
SKIRT = [(1.23, .122, .122, .092, .086), (1.17, .136, .136, .100, .106), (1.10, .158, .158, .108, .120), (1.00, .190, .190, .114, .122), (.87, .204, .204, .112, .118)]
legs, arms, pads = ({s: Sec(r, s * x, s) for s in (1, -1)} for r, x in ((LEG, HX), (ARM, SX), (PAD, SX)))
def core(m): y = m.v[:, 1]; t, h = smooth(y, 1.30, 1.42), smooth(y, 1.26, 1.18); return weigh(m, torso=t, hips=h, waist=np.clip(1 - t - h, 0, 1))
def trunk_():
    c = Clay((-.18, .90, -.14), (.18, 1.68, .14), .0022).add(TRUNK.shape(), k=0); m = cloth(c.skin().relax(1), 3); y = m.v[:, 1]
    return core(m)
def cuirass():
    out = []; P = lambda *a, **k: out.append(lambda: lame(*a, **k))
    # The belly: one plate that follows the muscle, cut by seams of light like ribs that hang from two veins.
    veins = [[(.5 + k * .175, .20), (.5 + k * .150, .30), (.5 + k * .138, .42), (.5 + k * .122, .60), (.5 + k * .118, .76), (.5 + k * .128, 1)] for k in (1, -1)]; ribs = []
    for i, (v0, x0) in enumerate(((.41, .140), (.565, .126), (.715, .118), (.865, .118))):
        for k in (1, -1): ribs += [[(.5, v0 + .055), (.5 + k * .035, v0 + .005), (.5 + k * .080, v0 - .030), (.5 + k * x0, v0 - .050)], [(.5 + k * x0, v0 - .050), (.5 + k * (x0 + .045), v0 - .060), (.5 + k * (x0 + .085), v0 - .015), (.5 + k * (x0 + .135), v0 - .028)]]
    def belly(m):
        a = (m.uv[:, 0] - .5); b = m.uv[:, 1]; row = ((b + .30 * np.minimum(np.abs(a), .135) - .465) / .152) % 1; m.push(.0050 * np.sin(np.pi * row) ** .7 * smooth(np.abs(a), .135, .100) * smooth(np.abs(a), .0, .016) * smooth(b, .34, .42) * m.face); burn(m, ribs, .0026, veins)
    P(core, TRUNK, (-104, 104), [(0, 1.470), (.5, 1.500), (1, 1.470)], [(0, 1.196), (.5, 1.166), (1, 1.196)], (.008, .010, .010, .009), trim=0, keel=[(.5, .006, .06)], seed=11, tone=-.02, step=.0013, after=belly)
    P(core, TRUNK, (92, 268), [(0, 1.470), (.5, 1.520), (1, 1.470)], [(0, 1.196), (.5, 1.180), (1, 1.196)], (.006, .010, .010, .009), trim=0, keel=[(.5, .008, .10)], seed=12, step=.0014, after=lambda m: burn(m, [[(.5, .30), (.5, 1)]] + [[(.5 + k * .24, v - .07), (.5 + k * .10, v - .055), (.5, v)] for v in (.45, .62, .79, .95) for k in (1, -1)], .0020))
    # The breast: two plates that meet on a ridge, with the emblem of light: two wings that open from a point.
    WINGS = outline([(0, .006), (.026, .046, .05), (.034, .033), (.088, .050, -.05), (.098, .080, .04), (.112, .062), (.132, .044, .04), (.108, .022, .03), (.104, .001, .08), (.078, .011), (.062, -.010, .06), (.036, -.010, .04), (.014, -.036, .04), (0, -.080)], True)
    def emblem(m):
        x, y = (m.uv[:, 0] - .5) * m.size[0], m.v[:, 1] - 1.507; d = np.where(m.face, inside(WINGS, x * 1.10, y), -9); k = smooth(d, -.0002, .0008); m.push(-.0022 * smooth(d, -.0010, .0014)); m.paint(INK, .92 * smooth(np.abs(d + .0022), .0022, .0010)); m.paint('#ff2412', k); m.paint('#ff5a30', .8 * smooth(d, .0030, .0080)); m.paint('#ffa880', .7 * smooth(d, .0100, .0190)); m.finish(glow=.92, metal=0, mask=k)
        trace(m, [[(.27, .98), (.33, .70), (.30, .52)], [(.73, .98), (.67, .70), (.70, .52)], [(.12, .62), (.19, .72), (.25, .66)], [(.88, .62), (.81, .72), (.75, .66)]], .0010, '#8a2a1c')
    P(core, TRUNK, (-76, 76), [(0, 1.500), (.12, 1.556), (.30, 1.574), (.5, 1.566), (.70, 1.574), (.88, 1.556), (1, 1.500)], [(0, 1.476), (.12, 1.446), (.25, 1.418), (.30, 1.413), (.38, 1.421), (.5, 1.380), (.62, 1.421), (.70, 1.413), (.75, 1.418), (.88, 1.446), (1, 1.476)],
        lambda u, v: .012 + .016 * np.sin(np.pi * np.clip(v, 0, 1)) ** .8 * np.sin(np.pi * np.clip(np.abs(u - .5) * 2, 0, 1)) ** .7 + .006 * v, trim=.0042, sides='b', edge='light', keel=[(.5, .012, .22)], seed=21, tone=.04, step=.0012, after=emblem)
    P(core, TRUNK, (112, 248), [(0, 1.500), (.12, 1.552), (.5, 1.572), (.88, 1.552), (1, 1.500)], [(0, 1.476), (.18, 1.430), (.5, 1.375), (.82, 1.430), (1, 1.476)], (.012, .020, .020), trim=.0042, sides='b', edge='light', keel=[(.5, .008, .2)], seed=22, tone=.05)
    # Gorget: steps that climb the neck up to the helmet, and a jagged plate on each side of it.
    P('torso', TRUNK, (-80, 80), 1.610, [(0, 1.584), (.3, 1.566), (.5, 1.532), (.7, 1.566), (1, 1.584)], (.008, .014, .024), trim=.0040, sides='bt', keel=[(.5, .010, .24)], seed=23, tone=.06, after=lambda m: burn(m, [[(.5 + k * .04, .92), (.5 + k * .13, .55), (.5 + k * .17, .62), (.5 + k * .26, .40)] for k in (1, -1)], .0021)); P('torso', TRUNK, (60, 300), 1.612, 1.566, (.008, .018), trim=.0040, sides='bt', seed=24)
    NECK = Sec([(1.70, .078, .078, .080, .090), (1.66, .070, .070, .072, .080), (1.60, .066, .066, .064, .072), (1.55, .078, .078, .084, .084)])
    P('torso', NECK, (28, 332), [(0, 1.612), (.2, 1.640), (.5, 1.650), (.8, 1.640), (1, 1.612)], [(0, 1.580), (.5, 1.606), (1, 1.580)], (.004, .008), trim=.0036, sides='tb', seed=25, tone=-.04)
    return out
def waist_():
    out = []; P = lambda *a, **k: out.append(lambda: lame(*a, **k)); hips = 'hips'
    # Three chevrons close the belly in front, and a plain belt goes round behind.
    P(hips, TRUNK, (-180, 180), 1.200, 1.140, (.007, .010), trim=.0036, sides='bt', seed=43, tone=-.08, coat=dark)
    for i, y in enumerate((1.128, 1.158, 1.190)): P(hips, TRUNK, (-64, 64), [(0, y + .024), (.5, y - .008), (1, y + .024)], [(0, y - .022), (.5, y - .064), (1, y - .022)], (.012 + .004 * i, .013 + .004 * i, .011 + .004 * i), trim=.0036, sides='b', seed=41 + i, tone=-.04 + .04 * i, keel=[(.5, .008, .3)])
    # Skirts of plate on both hips: three lames each, that open over the thigh, longer outside, with light on their edges.
    for s in (1, -1):
        Q = Sec(SKIRT, 0, s, 2.25); rows = [([(0, 1.000), (.35, .985), (1, 1.010)], [(0, .985), (.22, .955), (.45, .930), (1, .880)], .012, .024), ([(0, 1.085), (.35, 1.070), (1, 1.095)], [(0, 1.036), (.27, .988), (.55, 1.006), (1, 1.012)], .020, .034), ([(0, 1.166), (.4, 1.186), (1, 1.206)], [(0, 1.096), (.30, 1.046), (.62, 1.072), (1, 1.086)], .028, .044)]
        for i, (top, bot, l0, l1) in enumerate(rows): P(hang_, Q, (22 + 2 * (2 - i), 142), top, bot, lambda u, v, l0=l0, l1=l1, i=i: lerp(l0, l1, v) + .010 * np.clip(1 - np.abs(u - .30) / .3, 0, 1) * v, trim=.0040, sides='b', edge='light', seed=44 + i + 3 * s, tone=(-.06, -.01, .05)[i], step=.0014, after=lambda m, i=i: studs(m, [(.08, .22), (.40, .16), (.88, .20)] if i == 2 else [(.93, .5)]))
    return out
def hang_(m):
    """The skirts follow each thigh, so that a long step does not go through them."""
    x, y = m.v[:, 0], m.v[:, 1]; a = .72 * smooth(y, 1.16, .99); l = smooth(x, -.05, .05); return weigh(m, hips=1 - a, hipL=a * l, hipR=a * (1 - l))
def studs(m, at_):
    """Rivets on a plate."""
    q = m.uv * A(m.size)
    for u, v in at_: d = np.where(m.face, np.linalg.norm(q - A(u, v) * A(m.size), axis=1), 9); m.push(.0020 * smooth(d, .0042, .0018)); m.paint(INK, .85 * smooth(np.abs(d - .0052), .0014, .0005)); m.paint('#d8705a', .75 * smooth(d, .0024, .0010))
    return m

# ---------------------------------------------------------------- arms
def arm_(s, n):
    S, D = arms[s], pads[s]; ar, el, pd = 'arm' + n, 'elbow' + n, 'pad' + n; x = s * SX; out = []; P = lambda *a, **k: out.append(lambda: lame(*a, **k)); B = lambda *a, **k: out.append(lambda: badge(*a, **k))
    def sleeve(): c = Clay((x - .06, 1.04, -.06), (x + .06, 1.62, .06), .0019).add(S.shape(), k=0); m = cloth(c.skin().relax(1), 51 + s, 1.25); a = smooth(m.v[:, 1], EL - .024, EL + .028); return weigh(m, **{ar: a, el: 1 - a})
    out.append(sleeve)
    # Pauldron: a tall dome with a ridge, whose lower edge runs out to a sharp wing with light on it. A leaf of steel guards the neck.
    def dome(u, v): w = np.clip(1 - np.abs(u - .5) / .5, 0, 1); return .004 + .022 * np.sin(np.pi * np.clip(v, 0, 1) ** .7) * w ** .5 + .062 * w ** 3.2 * v ** 3.4
    P(pd, D, (-70, 250), 1.5952, [(0, 1.520), (.10, 1.486), (.24, 1.468), (.38, 1.436), (.5, 1.428), (.62, 1.436), (.76, 1.468), (.90, 1.486), (1, 1.520)], dome, trim=.0044, sides='b', edge='light', seed=61, tone=.08, step=.0012, keel=[(.5, .010, .06), (.24, .005, .05), (.76, .005, .05)], after=lambda m: (trace(m, [[(.24, .02), (.22, .5), (.26, .86)], [(.76, .02), (.78, .5), (.74, .86)]], .0011, '#8e2418'), studs(m, [(.17, .60), (.31, .70), (.69, .70), (.83, .60)])))
    P(pd, D, (-76, 34), [(0, 1.560), (.4, 1.588), (1, 1.584)], [(0, 1.478), (.35, 1.452), (.62, 1.486), (1, 1.530)], (.012, .020, .024), trim=.0040, sides='tblr', seed=62, tone=.12, keel=[(.42, .008, .4)], after=lambda m: studs(m, [(.25, .55)]))
    out.append(lambda: spike('torso', [(s * .118, 1.560, .004), (s * .121, 1.606, .000), (s * .127, 1.650, -.006), (s * .139, 1.692, -.012)], [.024, .034, .036, .031, .019, .0010], [.0060, .0060, .0055, .0045, .0035, .0006], (s * .45, 0, .9), red, 63, .10))
    # Upper arm: steps that end in a hook on the outside.
    for i, y in enumerate((1.452, 1.424, 1.396, 1.368)): P(ar, S, (-52, 226), y + .034, [(0, y + .004), (.25, y + .004), (.5, y - .010), (.75, y + .004), (1, y + .004)], lambda u, v: .004 + (.007 + .008 * np.clip(1 - np.abs(u - .5) / .20, 0, 1)) * v, trim=.0036, sides='blr', seed=67 + i, tone=.03 - .03 * i)
    # Forearm: a shell with a ridge, the pointed guard of the elbow and a cuff that opens over the hand.
    P(el, S, (-180, 180), 1.312, 1.098, (.005, .010, .008, .006), trim=0, step=.0014, seed=71, keel=[(.75, .007, .12)], after=lambda m: burn(m, [[(.585, .30), (.590, .74)], [(.735, .22), (.720, .66)]] + [[(.587, v), (.728, v - .085)] for v in (.32, .43, .54, .65, .74)], .0017))
    for i, (y, l) in enumerate([(1.340, .010), (1.296, .014)]): P(el, S, (-96, 276), [(0, y), (.36, y + .004), (.5, y + (.066 if i == 0 else .024)), (.64, y + .004), (1, y)], [(0, y - .036), (.34, y - .040), (.5, y - (.030 if i == 0 else .078)), (.66, y - .040), (1, y - .036)], lambda u, v, i=i, l=l: l + (.052 - .016 * i) * np.clip(1 - np.abs(u - .5) / .16, 0, 1) ** 1.3 * (1 - v if i == 0 else 1 - .5 * v) + .003 * v, trim=.0042, sides='bt', seed=72 + i, tone=.07 - .04 * i)
    P(el, S, (-180, 180), [(0, 1.150), (.5, 1.150), (.75, 1.166), (1, 1.150)], [(0, 1.092), (.25, 1.076), (.5, 1.092), (.62, 1.086), (.75, 1.052), (.88, 1.086), (1, 1.092)], (.008, .013, .021), trim=.0042, sides='b', edge='light', seed=76, tone=.05, keel=[(.75, .008, .10)])
    out.append(lambda: hand_(s, n)); return out
def hand_(s, n):
    """A closed gauntlet, with room for the grip of the sword."""
    x = s * SX; o = lambda a, y, z: (x + s * a, WR + y, z); c = Clay((x - .060, WR - .175, -.060), (x + .060, WR + .035, .075), .0015); c.add(ball(o(0, .004, 0), (.022, .030, .024)), ball(o(.010, -.036, .002), (.0165, .040, .040)), k=.012); T = [o(-.006, -.014, .022), o(-.028, -.038, .036), o(-.028, -.070, .046), o(-.008, -.088, .050)] if s < 0 else [o(-.006, -.014, .022), o(-.026, -.040, .044), o(-.028, -.076, .056), o(-.018, -.110, .056)]
    c.add(limb(T, [.0125, .0125, .0110, .0080 if s < 0 else .0016]), k=.004)
    for i in range(4):
        z = .034 - i * .0225
        # The left one hangs half open, with the points of a claw. The other closes on the grip.
        J_, R_ = ([o(.016, -.042, z), o(.026, -.082, z * 1.25), o(.020, -.122, z * 1.50), o(-.002, -.150, z * 1.60), o(-.034, -.170, z * 1.52)], [.0112, .0104, .0092, .0072, .0010]) if s > 0 else ([o(.018, -.042, z), o(.029, -.066, z), o(.017, -.097, z), o(-.011, -.099, z), o(-.026, -.077, z), o(-.020, -.054, z)], [.0114, .0116, .0108, .0102, .0092, .0060])
        c.add(limb(J_, R_, n=22), k=.0015); c.add(slab(o(.034, -.066, z), (.010, .024, .0185), tilt(s * .10), .004), k=.002)
    m = dark(c.skin().relax(1), 78, .06); b = m.bumps(5); m.paint(INK, .92 * smooth(-b, .0004, .0011)); m.paint('#b4382a', .6 * smooth(b, .0006, .0012)); q = (m.v - A(o(0, 0, 0))) * A(s, 1, 1); p = smooth(q[:, 0], .012, .016) * smooth(q[:, 1], -.052, -.048) * smooth(q[:, 1], -.010, -.014) * smooth(np.abs(q[:, 2]), .034, .031); m.push(.0028 * p); m.paint(INK, .9 * smooth(np.abs(p - .5), .42, .1)); return m.bone('hand' + n)

# ---------------------------------------------------------------- legs
def leg_(s, n):
    S = legs[s]; x = s * HX; hp, kn, an, to = ('%s%s' % (k, n) for k in ('hip', 'knee', 'ankle', 'toe')); out = []; P = lambda *a, **k: out.append(lambda: lame(*a, **k)); B = lambda *a, **k: out.append(lambda: badge(*a, **k)); mid = lambda m: weigh(m, **{hp: np.full(len(m.v), .45), kn: np.full(len(m.v), .55)})
    def flesh_():
        c = Clay((x - .115, .10, -.12), (x + .115, 1.21, .115), .0022).add(S.shape(), k=0); m = cloth(c.skin().relax(1), 81 + s, .45); v = m.v; up = v[:, 1]
        # Tight cloth: the folds are born at the groin and at the back of the knee, and the muscle is drawn with a few long strokes.
        q = np.arctan2(up - 1.055, s * (v[:, 0] - x) + .085); w = smooth(up, .90, 1.00) * smooth(up, 1.13, 1.08); f = np.abs(np.sin(q * 7 + 1.3 * noise(v, 12, 5))); m.push(-.0045 * w * smooth(f, .38, .0)); m.paint(INK, .85 * w * smooth(f, .20, .05))
        for line in ([(.050, 1.05), (.046, .95), (.022, .83), (.012, .76)], [(-.040, 1.00), (-.026, .90), (-.010, .80)]): score(m, 'front', [line], .0022, s=s, x=HX, light='#3a2d2b')
        a = smooth(up, KN - .030, KN + .036); return weigh(m, **{hp: a, kn: 1 - a})
    out.append(flesh_)
    # Red plates climb the thigh almost to the hip: higher on the outside and low at the groin, so that he can bend. Three lames, each
    # one under the next, and the point of the knee over them.
    P(hp, S, (-62, 128), [(0, .930), (.22, .985), (.50, 1.050), (.70, 1.078), (.88, 1.062), (1, 1.010)], [(0, .880), (.35, .860), (.5, .842), (.75, .880), (1, .905)], (.004, .009, .014), trim=.0042, sides='t', seed=80, edge='light', tone=-.03, keel=[(.36, .010, .30)], step=.0014)
    P(hp, S, (-80, 118), [(0, .850), (.25, .895), (.42, .962), (.65, .915), (1, .935)], [(0, .770), (.3, .752), (.42, .735), (.65, .765), (1, .800)], (.009, .015, .020), trim=.0042, sides='t', seed=81, edge='light', tone=.01, keel=[(.42, .012, .34)], step=.0014)
    P(hp, S, (-84, 96), [(0, .752), (.25, .792), (.48, .858), (.75, .806), (1, .778)], [(0, .694), (.5, .676), (1, .694)], (.015, .021, .026), trim=.0042, sides='t', edge='light', seed=82, tone=.05, keel=[(.48, .012, .5)], step=.0014)
    P(kn, S, (-96, 112), [(0, .690), (.12, .722), (.3, .706), (.5, .748), (.7, .706), (.90, .770), (1, .700)], [(0, .640), (.2, .606), (.34, .572), (.5, .480), (.66, .572), (.8, .606), (1, .640)], lambda u, v: np.interp(v, [0, .3, .65, 1], [.024, .027, .018, .012]) + .030 * np.clip(1 - np.abs(u - .90) / .10, 0, 1) * (1 - v), trim=.0042, sides='tblr', seed=83, tone=.04, keel=[(.5, .017, .30)], step=.0014)
    # Greave: a shell with a ridge, two chevrons of gold and a hook under the knee.
    P(kn, S, (-180, 180), [(0, .575), (.5, .615), (1, .575)], .128, (.004, .006, .006, .005, .004), trim=0, step=.0014, seed=85, keel=[(.5, .007, .10)], after=lambda m: (trace(m, [[(.38, .30), (.43, .55), (.445, .80), (.44, 1)]], .0020, '#8e2418'), trace(m, [[(.62, .32), (.575, .60), (.565, 1)], [(.0, .1), (.0, 1)], [(1, .1), (1, 1)], [(.75, .15), (.70, .5), (.73, 1)], [(.25, .15), (.30, .5), (.27, 1)]], .0014)))
    P(kn, S, (-150, 150), [(0, .500), (.3, .470), (.5, .520), (.7, .470), (1, .500)], [(0, .420), (.3, .400), (.5, .270), (.7, .400), (1, .420)], (.008, .012, .010), trim=.0042, sides='b', edge='light', seed=86, keel=[(.5, .009, .22)], tone=.02); P(kn, S, (52, 140), [(0, .640), (.5, .668), (1, .640)], [(0, .560), (.5, .440), (1, .560)], (.016, .018, .012), trim=.0042, sides='tblr', seed=88, keel=[(.5, .010, .5)], tone=-.03)
    P(kn, S, (-180, 180), [(0, .176), (.25, .170), (.5, .216), (.75, .170), (1, .176)], [(0, .118), (.25, .146), (.36, .142), (.5, .100), (.64, .142), (.75, .146), (1, .118)], (.007, .012, .022), trim=.0042, sides='t', edge='light', seed=89, keel=[(.5, .008, .16)], tone=.05)
    # Sabaton: long and pointed, in steps, over a low heel.
    c_, d_ = math.cos(SPLAY), math.sin(SPLAY); W = lambda a, y, z: np.stack(np.broadcast_arrays(s * (ANKLE[0] + a * c_ + z * d_), y, z * c_ - a * d_), -1)
    def boot():
        Z_ = [-.080, -.066, -.040, 0, .040, .080, .120, .160, .200, .236]; z = np.linspace(-.080, .236, int(300 / DRAFT)); w, t, b = (np.interp(z, Z_, v) for v in ([.012, .028, .035, .037, .039, .042, .040, .032, .018, .0012], [.070, .092, .118, .136, .112, .084, .062, .044, .027, .0065], [.036, .032, .030, .026, .012, .001, 0, 0, .001, .003]))
        ker = np.hanning(15) / np.hanning(15).sum(); w, t = (np.convolve(np.pad(q, 7, mode='edge'), ker, 'valid') for q in (w, t)); k = int(150 / DRAFT); f = np.linspace(0, 2 * np.pi, k, endpoint=False); X = np.sin(f)[None] * w[:, None]; up = np.cos(f)[None]; Y = np.where(up > 0, b[:, None] + .010 + (t - b - .010)[:, None] * np.maximum(up, 0) ** .82, b[:, None] + .010 * (1 + np.minimum(up, 0) * 1.0)); Y += .006 * np.clip(1 - np.abs(X) / .012, 0, 1) * (up > 0) * smooth(z, .02, .06)[:, None]
        i = np.arange(len(z) * k).reshape(len(z), k); q = np.stack([v.ravel() for v in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])], 1); m = Mesh(W(X, Y, z[:, None]).reshape(-1, 3).astype(np.float32), q)
        if (m.n[:, 1] * (Y.ravel() - .04)).mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
        red(m, 91, .04); zz, xx, yy = np.repeat(z, k), X.ravel(), Y.ravel(); h = zz + .75 * (t.repeat(k) - yy); high = smooth(yy, .012, .018)
        for z0 in (.040, .086, .140): d = h - z0; m.push(.0036 * smooth(d, .001, -.001) * smooth(d, -.034, -.004) * high); m.paint('#c24a34', high * smooth(np.abs(d + .0012), .0018, .0008)); m.paint(INK, .92 * high * smooth(np.abs(d - .0014), .0016, .0006))
        m.paint(INK, .85 * smooth(yy, b.repeat(k) + .013, b.repeat(k) + .009)); a = smooth(zz, .105, .150); return weigh(m, **{an: 1 - a, to: a})
    out.append(boot); F = lambda *v: hull([tuple(W(*w)) for w in v])
    def heel(): h = F(*[(k * a, y, z) for a, y, z in ((.026, .044, -.078), (.030, .044, -.030), (.025, 0, -.080), (.027, 0, -.036)) for k in (1, -1)]); return red(Clay(h.lo, h.hi, .0014).add(h, k=0).skin(), 92, -.12).bone(an)
    out.append(heel); FOOT = Sec([(.20, .034, .034, .038, .044), (.14, .036, .036, .044, .052), (.10, .038, .038, .066, .062), (.05, .038, .038, .080, .070)], x, s); P(an, FOOT, (92, 268), [(0, .118), (.5, .138), (1, .118)], [(0, .080), (.5, .046), (1, .080)], (.004, .008, .010), trim=.0044, sides='blr', seed=93, keel=[(.5, .005, .3)])
    return out

# ---------------------------------------------------------------- head
FACE = [(1.800, .006, .006, .006, .006), (1.794, .022, .022, .026, .030), (1.780, .037, .037, .044, .056), (1.755, .049, .049, .060, .076), (1.725, .054, .054, .070, .083), (1.692, .054, .054, .076, .078), (1.665, .051, .051, .079, .066), (1.640, .043, .043, .078, .054), (1.618, .030, .030, .073, .044), (1.600, .012, .012, .066, .036)]
HEAD_ = {s: Sec(FACE, 0, s, 1.72) for s in (1, -1)}
def head_():
    Fc = HEAD_[1]; out = []; P = lambda *a, **k: out.append(lambda: lame('head', *a, **k)); B = lambda *a, **k: out.append(lambda: badge('head', *a, **k))
    def skull(): c = Clay((-.07, 1.59, -.10), (.07, 1.81, .10), .0013).add(Fc.shape(), k=0); m = c.skin(); m.paint('#0b0809'); m.paint(RED[1], smooth(m.v[:, 1], 1.785, 1.79)).finish(rough=.9, metal=0); return m.bone('head')
    out.append(skull)
    # Bowl with the seams of its plates, the band of the brow that falls in a point between the eyes and a pointed crest.
    seams = lambda m: trace(m, [[(.5 + k * .11, .62), (.5 + k * .08, .42), (.5 + k * .13, .22), (.5 + k * .10, .06)] for k in (1, -1)] + [[(.5 + k * .30, .60), (.5 + k * .27, .30), (.5 + k * .30, .05)] for k in (1, -1)] + [[(0, .05), (0, .95)], [(1, .05), (1, .95)]], .0009, '#2a0504')
    P(Fc, (-180, 180), 1.7985, 1.690, (0, .003, .004, .005), trim=0, seed=101, tone=.05, keel=[(.5, .005, .06)], after=seams, step=.0018)
    # The crest climbs to a point in front of the hair.
    P(Fc, (-40, 40), [(0, 1.776), (.5, 1.796), (1, 1.776)], [(0, 1.722), (.25, 1.716), (.5, 1.700), (.75, 1.716), (1, 1.722)], (.012, .013, .012), trim=.0028, sides='lrb', seed=100, tone=.10, keel=[(.5, .017, .5)], step=.0014)
    out.append(lambda: spike('head', [(0, 1.722, .074), (0, 1.768, .064), (0, 1.812, .034), (0, 1.862, -.010)], [.040, .042, .026, .0006], [.013, .015, .013, .0006], (0, .45, .9), red, 110, .12))
    # The mask: one plate with a ridge, from the brow to the chin, and the cheeks behind it.
    P(Fc, (-58, 58), [(0, 1.722), (.25, 1.716), (.5, 1.702), (.75, 1.716), (1, 1.722)], [(0, 1.640), (.16, 1.616), (.32, 1.600), (.5, 1.574), (.68, 1.600), (.84, 1.616), (1, 1.640)], lambda u, v: .007 + .012 * np.clip(1 - np.abs(u - .5) / .5, 0, 1) * np.interp(v, [0, .3, 1], [.8, .8, 1]), trim=.0026, sides='b', seed=102, tone=.02, keel=[(.5, .010, .40)], step=.0011, after=lambda m: trace(m, [[(.5 + k * .10, .60), (.5 + k * .09, .96)] for k in (1, -1)] + [[(.5 + k * .20, .56), (.5 + k * .17, .90)] for k in (1, -1)] + [[(.5 + k * .30, .48), (.5 + k * .27, .82)] for k in (1, -1)], .0010, '#6a1a12'))
    # Eyes: two narrow blades of light that meet in a V on the ridge.
    def gaze_(m):
        q = (m.uv - A(.5, 0)) * A(m.size); q[:, 0] = np.abs(q[:, 0]); d = np.where(m.face, inside(EYE, q[:, 0], -q[:, 1]), -9); k = smooth(d, -.0002, .0005); m.push(-.0020 * k); m.paint(INK, .95 * smooth(d, -.0046, -.0022)); m.paint('#ff2412', k); m.paint('#ffffff', smooth(d, .0006, .0016)); return m.finish(glow=.95, metal=0, mask=k)
    EYE = outline([(0, -.045), (.004, -.037), (.018, -.021, .06), (.053, -.003, .05), (.042, -.022, .06), (.018, -.033, .04), (.004, -.044)])
    plain = out.pop(); out.append(lambda: gaze_(plain()))
    for s in (1, -1):
        H_ = HEAD_[s]; g = lambda *v, s=s: [(s * a, y, z) for a, y, z in v]
        P(H_, (46, 112), [(0, 1.728), (.5, 1.744), (1, 1.738)], [(0, 1.628), (.18, 1.606), (.32, 1.630), (.48, 1.622), (.66, 1.652), (1, 1.668)], (.010, .016, .015), trim=.0030, sides='lbr', seed=104, tone=.06, step=.0014, keel=[(.35, .005, .3)], after=lambda m: trace(m, [[(.30, .04), (.36, .5), (.22, .92)], [(.62, .05), (.60, .6)]], .0010, '#8e2418'))
        P(H_, (98, 180), [(0, 1.704), (1, 1.700)], [(0, 1.654), (.4, 1.640), (1, 1.628)], (.005, .008, .012), trim=.0036, sides='b', seed=105, step=.0018)
        # Horns: wide at the temple, close to the bowl, with the points bent inwards.
        out.append(lambda g=g: spike('head', g((.058, 1.700, .030), (.078, 1.742, .028), (.092, 1.780, .018), (.092, 1.822, .008), (.073, 1.878, -.002)), [.012, .025, .029, .019, .0004], [.0085, .0105, .0090, .0055, .0004], (s * .55, 0, .85), red, 106, .06, .0016))
        out.append(lambda g=g: spike('head', g((.056, 1.690, .020), (.070, 1.684, .004), (.080, 1.698, -.018)), [.012, .011, .0004], [.005, .0045, .0004], (s * .6, 0, .8), red, 107, .0, .0014)); out.append(lambda g=g: spike('head', g((.052, 1.660, .020), (.064, 1.652, .004), (.074, 1.662, -.016)), [.011, .010, .0004], [.005, .0045, .0004], (s * .6, 0, .8), red, 108, -.02, .0014))
    return out

# ---------------------------------------------------------------- sword
def sword_():
    O = lambda u, v, h: A(SWORD) + np.stack([u, v, h], -1); out = []; back = lambda f: (lambda u, v, h: f(-u, v, -h))
    # A blade as wide as his chest is deep: it is born split in two prongs, one at each side of the guard, and ends like a chisel. The frame is steel and the rest is light.
    B_ = outline([(0, .345), (-.026, .150), (-.060, .075), (-.108, .030), (-.112, .110, .02), (-.098, .300), (-.086, .700), (-.074, 1.130), (.012, 1.440), (.074, 1.200), (.086, .700), (.098, .300), (.112, .110, .02), (.108, .030), (.060, .075), (.026, .150)])
    def blade():
        half = []
        for k, f in enumerate((O, back(O))):
            def tint(m, e, k=k):
                u, v = m.flat[:, 0] * (1 - 2 * k), m.flat[:, 1]; dark(m, 6, .02); core_ = smooth(e, .0125, .0142); m.push(-.0024 * core_); m.paint(INK, .92 * smooth(np.abs(e - .0122), .0022, .0010)); m.paint('#d06a56', .6 * smooth(e, .0022, .0008))
                # The light: hotter in the middle, with long threads that run to the point.
                q = np.stack([u, v, 0 * u], 1); flow = fbm(q + .012 * noise(q, 14, 3)[:, None], (26, 3.2, 1), 3, 7); thread = smooth(np.abs(noise(q + .02 * noise(q, 9, 5)[:, None], (34, 4.5, 1), 9)), .05, .0); hot = np.clip(smooth(e, .012, .052) * .85 + .45 * flow - .25 * smooth(v, .9, 1.4), 0, 1)
                c = lerp(A(srgb('#d8120c')[:3]), A(srgb('#ff4a22')[:3]), smooth(hot, .05, .45)[:, None]); c = lerp(c, A(srgb('#ffb48a')[:3]), smooth(hot, .55, .95)[:, None]); c = lerp(c, A(srgb('#fff0e0')[:3]), (.7 * thread * smooth(hot, .25, .7))[:, None]); m.rgb = lerp(m.rgb, c.astype(np.float32), core_[:, None]); m.finish(glow=.95, metal=0, mask=core_)
            q = B_ if k == 0 else (B_ * A(-1, 1))[::-1]; half.append(badge('sword', q, f, .0130, .60, 0, dark, 121, vox=.0021, foot=.0008, lip=.0008, after=tint))
        return join(*half)
    # The guard: a collar of steel that holds both prongs, with a stone of light.
    G = outline([(0, .020), (.030, .040), (.086, .034, .04), (.118, .010), (.110, .062, .08), (.060, .092, .04), (.030, .170), (0, .215)], True); GEM = outline([(0, .066), (.017, .098), (0, .136), (-.017, .098)])
    def stone(m, e): d = inside(GEM, m.flat[:, 0], m.flat[:, 1]); k = smooth(d, -.0004, .0006); m.paint(INK, .9 * smooth(np.abs(d + .0022), .0022, .0010)); m.paint('#ff3a1c', k); m.paint('#ffd8c0', smooth(d, .004, .009)); m.finish(glow=.92, metal=0, mask=k)
    def guard(): return join(*[badge('sword', G, f, .021, .50, .0060, dark, 122, vox=.0016, foot=.001, tone=.05, edge='silver', after=stone) for f in (O, back(O))])
    def grip_(): m = Clay((SWORD[0] - .03, SWORD[1] - .19, -.03), (SWORD[0] + .03, SWORD[1] + .06, .03), .0014).add(limb([O(0, -.170, 0), O(0, .045, 0)], [.0130, .0145]), k=0).skin(); p = m.v - A(SWORD); t = np.arctan2(p[:, 0], p[:, 2]); w = np.abs(np.sin(p[:, 1] * 150 + t * .5)); m.ramp(.30 + .5 * w, ['#0c0708', '#1d0d0d', '#351513', '#4e1d18']); m.push(.0012 * w); m.paint(INK, smooth(w, .22, .08)); return m.finish(rough=.5, metal=.5).bone('sword')
    out += [blade, guard, grip_, lambda: join(*[badge('sword', outline([(0, -.154, .1), (.026, -.184, .12), (0, -.242, .1), (-.026, -.184, .12)]), f, .014, .7, 0, gold, 124, foot=.001) for f in (O, back(O))])]; return out

# ---------------------------------------------------------------- from the sculpture to the game
def lay(m):
    """From standing with the arms down to the rest pose of the warriors."""
    v = m.v.copy(); k = ''.join(m.w); s = 1 if 'L' in k else -1
    if 'sword' in m.w: pass
    elif set(m.w) == {'head'}: v = (v + A(0, 0, SKULL[2] + .016) - A(SKULL)) / SHRINK + A(SKULL)
    elif any(b in k for b in ('arm', 'elbow', 'hand')): a, b = v[:, 0] - s * SX, v[:, 1] - SY; v = np.stack([s * SX - s * b, SY + s * a, v[:, 2] - .051], 1)
    elif 'pad' in k: v[:, 2] -= .051
    elif any(b in k for b in ('knee', 'ankle', 'toe')): v[:, 2] += np.interp(v[:, 1], [AN, KN, HY], [-.029, .015, 0])
    else: v[:, 2] += np.interp(v[:, 1], [1.12, 1.172, 1.264, 1.371, 1.493, 1.631], [.005, .010, -.002, -.017, -.033, -.052])
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
def pose(some):
    """The stance of the picture, to compare both."""
    J_ = {'hips': (0, 1.12, 0), 'waist': (0, 1.25, 0), 'torso': (0, 1.38, 0), 'head': (0, 1.62, -.016), 'sword': SWORD}; up = {'waist': 'hips', 'torso': 'waist', 'head': 'torso'}; R = {'head': turn(.06, -.06, 0), 'torso': turn(-.02, 0, 0)}
    for s, n in ((1, 'L'), (-1, 'R')):
        J_.update({'pad' + n: (s * SX, SY, 0), 'arm' + n: (s * SX, SY, 0), 'elbow' + n: (s * SX, EL, 0), 'hand' + n: (s * SX, WR, 0), 'hip' + n: (s * HX, HY, 0), 'knee' + n: (s * HX, KN, 0), 'ankle' + n: (s * HX, AN, 0), 'toe' + n: (s * HX, .02, .12)}); up.update({'pad' + n: 'torso', 'arm' + n: 'torso', 'elbow' + n: 'arm' + n, 'hand' + n: 'elbow' + n, 'hip' + n: 'hips', 'knee' + n: 'hip' + n, 'ankle' + n: 'knee' + n, 'toe' + n: 'ankle' + n})
        R.update({'pad' + n: turn(0, 0, s * .10), 'arm' + n: turn(.08, 0, s * .24), 'elbow' + n: turn(-.30, 0, s * -.02) if s < 0 else turn(-2.0, 0, -.55), 'hip' + n: turn(-.10, s * .16, s * .17), 'knee' + n: turn(.20, 0, 0), 'ankle' + n: turn(-.10, 0, s * -.17)})
    W = {}
    def world(k):
        if k not in W: r = R.get(k, np.eye(3)); j = A(J_[k]); W[k] = (r, j - r @ j) if k not in up else (world(up[k])[0] @ r, world(up[k])[0] @ (j - r @ j) + world(up[k])[1])
        return W[k]
    r, d = world('handR'); hold_ = A(-SX, WR - .076, 0); B_ = r @ np.stack([A(0, 0, 1), A(.52, -.74, .42) / np.linalg.norm(A(.52, -.74, .42)), A(1, 0, 0)], 1); B_[:, 0] = np.cross(B_[:, 1], A(.5, 0, .86)); B_[:, 0] /= np.linalg.norm(B_[:, 0]); B_[:, 2] = np.cross(B_[:, 0], B_[:, 1]); W['sword'] = (B_, r @ hold_ + d - B_ @ A(SWORD))
    for m in some:
        tot = np.maximum(sum(m.w.values()), 1e-6); v, nn = np.zeros_like(m.v), np.zeros_like(m.v); n0 = m.n
        for k, w in m.w.items(): r, d = world(k); w = (w / tot)[:, None]; v += w * (m.v @ r.T.astype(np.float32) + d.astype(np.float32)); nn += w * (n0 @ r.T.astype(np.float32))
        m.v, m._n = v.astype(np.float32), (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-6)).astype(np.float32)
    return some
def mood(m):
    """The painter's light of the picture: he comes out of the dark, with the feet almost black, and his eyes redden the metal round them."""
    if 'sword' in m.w: return
    m.rgb *= lerp(.55 + .45 * smooth(m.v[:, 1], .10, 1.10), 1, smooth(m.orm[:, 0], .2, .6))[:, None]
    if 'head' not in m.w: return
    d = np.minimum(*[np.linalg.norm((m.v - A(s * .034, 1.698, .080)) * A(1, 1.5, 1), axis=1) for s in (1, -1)]); k = smooth(d, .036, .012) * (m.orm[:, 2] > .2); m.paint('#d21d10', .75 * k); m.finish(glow=.34, mask=k)
def gloss(rgb, orm, N):
    """The light of the game (src/shiden-garb.ts), to judge the clay with it."""
    key = N @ A(-.55, .62, .56); lit, deep = smooth(key, .30, .40), smooth(key, .02, -.10); metal = orm[:, 2]; hard = smooth(metal, .2, .4); col = rgb * (.40 + .72 * lit - .24 * deep + .30 * hard * smooth(key, .45, .95))[:, None]; warm = lerp(A(srgb('#a3231a')[:3]), A(srgb('#8a94a4')[:3]), smooth(metal, .7, .95)[:, None])
    band_ = N[:, 0] + .22 * N[:, 1]; glare = smooth(band_, -.52, -.47) * smooth(band_, -.24, -.29) * smooth(N[:, 2], .1, .4); col = lerp(col, warm, (hard * .50 * glare)[:, None]); col = lerp(col, A(.78, .13, .08), (hard * .70 * smooth(key, .978, .986))[:, None])
    back = N @ A(.86, .10, .20); col = lerp(col, warm * .62, (hard * .55 * smooth(back, .74, .78) * smooth(back, .92, .88))[:, None]); return lerp(col, rgb * 1.25, np.clip(orm[:, :1] * 1.5, 0, 1))
def sheet(path, m, views, centre, span, size):
    from mathutils import Matrix
    scene = reset(); scene.cycles.device = 'CPU'; n = len(views); c = A(centre); ink = m.v + m.n * .0026
    def emit(name):
        a = bpy.data.materials.new(name); a.use_nodes = True; a.cycles.emission_sampling = 'NONE'; t = a.node_tree; t.nodes.clear(); q = t.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'rgb'; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(q.outputs['Color'], e.inputs[0]); g = t.nodes.new('ShaderNodeNewGeometry'); x = t.nodes.new('ShaderNodeMixShader'); k = t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(k.outputs[0], x.inputs[1] if name == 'ink' else x.inputs[2]); t.links.new(e.outputs[0], x.inputs[2] if name == 'ink' else x.inputs[1]); t.links.new((x if name == 'ink' else e).outputs[0], o.inputs[0]); return a
    cel_, line = emit('cel'), emit('ink')
    for i, (yaw, pitch) in enumerate(views):
        R = turn(pitch) @ turn(0, -yaw); col = gloss(m.rgb, m.orm, m.n @ R.T); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = A((i - (n - 1) / 2) * span, 0, 0) - R @ c
        for v, cc, mat in ((m.v, col, cel_), (ink, np.full_like(m.v, .004), line)): o = to_blender('o', v, m.q, dict(rgb=np.clip(cc, 0, 1))); o.data.materials.append(mat); o.matrix_world = Matrix(M.tolist())
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(n * span, span * size[0] / size[1]) * max(1, size[1] / size[0]); cam.location = (0, 0, 20); scene.camera = cam
    scene.world = bpy.data.worlds.new('w'); scene.world.use_nodes = True; scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.8, .8, .8, 1)
    r = scene.render; r.resolution_x, r.resolution_y = size; r.image_settings.file_format = 'PNG'; scene.cycles.samples = 12; scene.cycles.use_denoising = False; scene.cycles.transparent_max_bounces = 24; scene.view_settings.view_transform = 'Standard'; r.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; view = os.environ.get('LOOK'); clock = time.time(); parts = [trunk_, *cuirass(), *waist_(), *head_(), *sword_()]
    for s_, n_ in ((1, 'L'), (-1, 'R')): parts += arm_(s_, n_) + leg_(s_, n_)
    flat_ = crew(*parts); [mood(m) for m in flat_]; print('PANEL shiden', len(flat_), sum(len(m.v) for m in flat_), round(time.time() - clock), flush=True)
    if view:
        some = pose(flat_)
        if os.environ.get('ONE'): sheet(f'{view}/one.png', join(*some), ((.40, .03),), (-.10, .92, 0), 1.33, (1330, 2000))
        elif os.environ.get('NEAR'): sheet(f'{view}/near.png', join(*[m for m in some if m.v[:, 1].max() > 1.20 and 'sword' not in m.w]), ((.35, .04), (-.35, .04), (2.7, .10)), (0, 1.50, 0), .72, (2000, 1000))
        else: sheet(f'{view}/body.png', join(*some), ((.40, .03), (-.10, .03), (1.57, .04), (3.14, .06)), (0, .95, 0), 1.02, (2000, 1000))
    else: cast(out, 'shiden', join(*[lay(m) for m in flat_]), {k: at(*v) for k, v in REST.items()}, tris=88000, size=int(os.environ.get('PAGE', 2560)), reach=.006, dark=.12, apart=True, flat=1.38, shade=True, focus=((-.15, 1.60, -.30), (.15, 2.10, .15), 1.7))
    print('TRIANGLES done', round(time.time() - clock), flush=True)
