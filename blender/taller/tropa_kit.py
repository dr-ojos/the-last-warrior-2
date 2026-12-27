"""The workshop of the common demons (tropa.py): bodies, clothes, plates, heads and weapons that all of them share.

Each demon is modelled standing with the arms down, on the joints of the warriors, and then laid on their rest pose. What he
holds is baked aside: the weapon at ARMA, the shield or the bow at ZURDA, both with their long side up.
The blue channel of the third picture tells the light of the game what it is: 0 cloth, .25 skin, .5 lacquer and 1 metal.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shiden
from shiden import *
from guardian import EL, WR
from kaen import TRUNK as SLIM_, ARM as ARM_, THIGH

ARMA, ZURDA = (1.6, 1.0, 0), (-1.6, 1.0, 0)
REST = {k: v for k, v in BODY.items() if k in 'hips waist torso head'.split() or k[:-1] in 'arm elbow hip knee ankle toe'.split()}
# The arms of the soldier end at the hip. Those of the demons are longer, so that the fist hangs at mid thigh, and a broad one
# needs them longer still, or they look short beside his chest. Every piece is sculpted on the short arm and `long_arms`
# stretches them together. `Build` sets the length, which must match REACH in src/tropa-garb.ts.
ARMS = 1.40; ELBOW = WRIST = 0
def set_arms(big):
    global ARMS, ELBOW, WRIST
    ARMS = round(1.40 + .5 * max(0, big - 1), 2); ELBOW, WRIST = SY - (SY - EL) * ARMS, SY - (SY - WR) * ARMS
    for s, n in ((1, 'L'), (-1, 'R')): REST.update({'elbow' + n: (s * (SX + SY - ELBOW), SY, -.051), 'hand' + n: (s * (SX + SY - WRIST), SY, -.051), 'pad' + n: BODY['arm' + n]})
set_arms(1)
def long_arms(m):
    f = sum((w for k, w in m.w.items() if k[:-1] in ('arm', 'elbow', 'hand')), np.zeros(len(m.v))) / np.maximum(sum(m.w.values()), 1e-6)
    if not np.any(f > 0): return m
    v = m.v.copy(); v[:, 1] -= f * (ARMS - 1) * np.clip(SY - v[:, 1], 0, SY - WR); o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
REST.update(pelo=BODY['head'], capa=BODY['torso'], arma=ARMA, zurda=ZURDA)
INK = '#07060a'; shiden.INK = INK; twice = lambda f: [f(1, 'L'), f(-1, 'R')]
hexes = lambda h: A(srgb(h)[:3])
def tones(h, dark=.16, light=1.75, cool=(.86, .84, 1.12)):
    """Four values of one colour: a cold shadow, the colour, and a light that turns a little pale."""
    c = hexes(h); return [c * dark * A(cool), c * .52 * A(cool), c, np.clip(c * light + .012, 0, 1)]
def ramp(m, x, stops):
    cs = np.stack([hexes(c) if isinstance(c, str) else A(c) for c in stops]); t = np.clip(x, 0, 1) * (len(cs) - 1); i = np.minimum(t.astype(int), len(cs) - 2); m.rgb = lerp(cs[i], cs[i + 1], (t - i)[:, None]).astype(np.float32); return m

# ---------------------------------------------------------------- paint
def rim_(m, e, w, edge=None):
    """The border of a plate: worn and pale, or a band of the colour `edge`, with a line of ink inside."""
    if not w: return m
    if edge:
        on = smooth(e, w + .0008, w - .0008); m.push(.0014 * smooth(e, w + .0010, w - .0012)); m.rgb = lerp(m.rgb, hexes(edge) * (.80 + .5 * np.clip(m.n[:, 1:2], 0, 1)), on[:, None]).astype(np.float32); m.finish(metal=1, mask=on); m.paint(INK, .42 * on * smooth(np.sin(m.v @ A(1, 1.25, 1) * 2 * np.pi / .0125), .45, .85)); return m.paint(INK, .85 * smooth(np.abs(e - w - .0010), .0014, .0004))
    pale = np.clip(m.rgb * 2.1 + .03, 0, 1); m.rgb = lerp(m.rgb, pale, (.75 * smooth(np.abs(e - .0014), .0017, .0005))[:, None]).astype(np.float32); return m.paint(INK, .60 * smooth(np.abs(e - min(w, .0050)), .0013, .0004))
shiden.rim = rim_
# The ornament of the armours of the heroes (panels.py): plates cut in scales and tied, gold curls in relief and woven silk.
def _curl():
    t = np.linspace(0, 1, 26); a = .6 + t * 9.2; q = np.stack([np.cos(a), np.sin(a)], 1) * (.58 * (1 - t) + .06)[:, None] + A(.06, .22); tail = np.stack([np.linspace(.54, -.62, 12), .55 - 1.45 * np.linspace(0, 1, 12) ** .75], 1)
    leaf = lambda x, y, dx, dy: np.stack([np.linspace(x, x + dx, 6), y + dy * np.linspace(0, 1, 6) ** 1.6], 1); return [(tail[::-1], .10, .16), (q, .16, .07), (leaf(-.30, -.36, -.58, .34), .07, .15), (leaf(-.05, -.18, .66, -.52), .06, .15), (leaf(.10, -.62, -.02, -.32), .06, .13)]
CURL = _curl(); BUDS = ((-.62, .62, .13), (-.20, .98, .12), (.34, 1.02, .11))
def curls(m, spots, colour, relief=.0014):
    """Curls of gold leaf. Each spot is (x, height, size, side), in metres over the unrolled plate. They are drawn on the plane
    that touches the cloth there, so that a flared hem does not stretch them."""
    X, Y = (m.uv[:, 0] - .5) * m.size[0], (1 - m.uv[:, 1]) * m.size[1]; d = np.full(len(m.v), 9., np.float32); ids = np.flatnonzero(m.face); mid = m.v[ids].mean(0)
    for x0, y0, k, s_ in spots:
        c = ids[np.argmin((X[ids] - x0) ** 2 + (Y[ids] - y0) ** 2)]; c = m.v[c]; close = ids[np.linalg.norm(m.v[ids] - c, axis=1) < k * 1.8]; nn = m.n[close].mean(0); nn /= np.linalg.norm(nn) + 1e-9
        t = np.cross(A(0, 1, 0), nn); t /= np.linalg.norm(t) + 1e-9; up_ = np.cross(nn, t); q = m.v - c; x, y = q @ t / (k * s_), q @ up_ / k; near = close[(np.abs(x[close]) < 1.5) & (np.abs(y[close]) < 1.5)]
        if not len(near): continue
        P = np.stack([x[near], y[near]], 1); best = np.full(len(near), 9.)
        for path, w0, w1 in CURL:
            w = np.linspace(w0, w1, len(path))
            for i in range(len(path) - 1): g = path[i + 1] - path[i]; e = P - path[i]; h = np.clip((e @ g) / max(float(g @ g), 1e-9), 0, 1); best = np.minimum(best, np.linalg.norm(e - h[:, None] * g, axis=1) - lerp(w[i], w[i + 1], h))
        for bx, by, br in BUDS: best = np.minimum(best, np.hypot(P[:, 0] - bx, P[:, 1] - by) - br)
        d[near] = np.minimum(d[near], best * k)
    on = smooth(d, .0006, -.0006); m.paint(INK, .9 * smooth(d, .0032, .0014)); m.push(relief * on); m.rgb = lerp(m.rgb, hexes(colour) * (.86 + .42 * np.clip(m.n[:, 1:2], 0, 1)), on[:, None]).astype(np.float32); return m.finish(rough=.35, metal=1, mask=on)
def bright(m, k=2.0):
    """The pale tone of a plate, for its ornament when it has no other colour."""
    c = np.clip(m.rgb.mean(0) * k + .02, 0, 1); return '#%02x%02x%02x' % tuple(int(255 * v) for v in np.where(c <= .0031, c * 12.92, 1.055 * c ** (1 / 2.4) - .055))
def scales(m, wide=.030, cord=None):
    """Cuts a plate in scales: a joint of ink, a pale edge beside it and the two knots that tie it."""
    n_ = max(2, round(m.size[0] / wide)); u, v = m.uv.T; t = u * n_; q = ((t + .5) % 1) - .5; w = m.size[0] / n_; d = np.abs(q) * w; on = m.face * smooth(np.minimum(t, n_ - t), .3, .5)
    m.paint(bright(m, 2.3), .60 * on * smooth(np.abs(q * w - .0034), .0018, .0006)); m.push(-.0016 * on * smooth(d, .0026, .0008)); m.paint(INK, .92 * on * smooth(d, .0021, .0010)); k = on * smooth(np.hypot(d, (np.abs(((v * m.size[1] / .017) % 1) - .5)) * .017), .0044, .0032) * smooth(v, .12, .2) * smooth(v, .92, .84)
    if cord: m.push(.0012 * k); m.paint(cord, k)
    return m
def damask(m, X, Y, on, k=.30, size=.092):
    """Waves woven in the cloth, tone on tone, as in the scarves and robes of the heroes."""
    x, y = X / size, Y / (size * .5); best = np.zeros(len(m.v)); done = np.zeros(len(m.v), bool)
    for j in (0, 1, 2):
        row = np.floor(y) - j; cx = np.floor(x - .5 * (row % 2)) + .5 + .5 * (row % 2); r_ = np.hypot((x - cx), (y - row) * .5); inside = (r_ < .5) & ~done; best = np.where(inside, np.maximum.reduce([smooth(np.abs(r_ - c), .030, .012) for c in (.46, .32, .18)]), best); done |= inside
    pale = np.clip(m.rgb * 2.3 + .012, 0, 1); m.rgb = lerp(m.rgb, pale, (k * best * on)[:, None]).astype(np.float32); return m
def lacquer(colour, metal=.5, wear=1.0, wood=0.0):
    T = tones(colour)
    def f(m, seed=0, tone=0.0):
        p = m.v; ramp(m, .52 + tone + .16 * fbm(p, (11, 6, 11), 3, seed) + .14 * m.n[:, 1] + wood * .20 * noise(p, (60, 5, 60), seed + 4), T); m.paint(INK, .24 * wear * smooth(noise(p, 42, seed + 21), .44, .62) * smooth(noise(p, 10, seed + 22), -.05, .25))
        g = wear * .55 * smooth(np.abs(noise(p @ turn(.5, .3, .8).astype(np.float32), (110, 8, 110), seed + 31)), .030, .004) * smooth(noise(p, 14, seed + 32), .14, .34); m.rgb = lerp(m.rgb, np.clip(T[3] * 1.3, 0, 1), g[:, None]).astype(np.float32); return m.finish(rough=.4, metal=metal)
    return f
def iron(colour='#5b6070', wear=1.0): return lacquer(colour, 1.0, wear)
def cloth(colour, folds=1.0, stripes=None, metal=0.0, weave=(17, 4.2, 17)):
    """Cloth with folds drawn by the brush: ink in the creases and a pale crest beside them."""
    T = tones(colour, .22, 1.6)
    def f(m, seed=0, tone=0.0):
        p = m.v; h = fbm(p, weave, 3, seed); g = np.abs(noise(p + .010 * fbm(p, 12, 2, seed + 3)[:, None], tuple(w * .7 for w in weave), seed + 1)) + .34 * smooth(noise(p, (9, 5, 9), seed + 9), -.22, .16); crease = smooth(g, .085, .015) * folds
        ramp(m, .48 + tone + .30 * h * folds + .20 * m.n[:, 1], T)
        if stripes: stripes(m)
        m.push(folds * (.0022 * np.clip(h + .8, 0, 2) + .0030 * (1 - crease)))  # always outwards: a thin sheet pushed in shows its other face
        m.paint(INK, .16 * smooth(crease, .45, .95)); return m.finish(rough=.92, metal=metal)
    return f
def hide(colour):
    c_ = hexes(colour); g_ = float(c_ @ A(.30, .55, .15)); T = [np.clip(lerp(g_ * k, t, .84), 0, 1) for k, t in zip((.22, .5, 1, 1.5), tones(colour, .24, 1.5, (.92, .80, 1.05)))]
    def f(m, seed=0, tone=0.0): ramp(m, .54 + tone + .14 * fbm(m.v, (9, 4, 9), 3, seed) + .20 * m.n[:, 1], T); return m.finish(rough=.7, metal=.25)
    return f
def dressed(robe, under, skin=None, open_=.075):
    """Paints the trunk under a robe: its own colour at the sides, the inner kimono in the opening and skin on the neck and in the middle."""
    def f(m):
        x, y, z = m.v.T; k = smooth(np.abs(x), open_ + .012, open_) * (z > -.03); m.rgb = lerp(hexes(robe) * .8, hexes(under), k[:, None]).astype(np.float32); v_ = .34 * np.maximum(y - 1.42, 0); m.paint(INK, .7 * smooth(np.abs(np.abs(x) - v_), .0030, .0010) * k)
        if skin: n = np.maximum(smooth(y, 1.594, 1.606) * smooth(np.abs(x), .085, .075), k * smooth(np.abs(x) - v_, .001, -.002) * (y > 1.42)); m.rgb = lerp(m.rgb, hexes(skin), n[:, None]).astype(np.float32); m.finish(metal=.25, mask=n)
    return f
def ember(m, d, w, colour, core='#fff0d8'):
    """A seam of light, `d` away from its middle."""
    m.push(-.0014 * smooth(d, w * 1.6, w * .8)); m.paint(INK, .85 * smooth(d, w * 2.2, w * 1.4)); k = smooth(d, w * 1.1, w * .7); m.paint(colour, k); m.paint(core, .85 * smooth(d, w * .5, w * .15)); return m.finish(glow=.9, metal=0, mask=k)
def cracks(m, colour, freq, seed, on=1.0, w=.045):
    d = cells(m.v + .004 * fbm(m.v, 50, 2, seed)[:, None], freq, seed)[0]; k = on * smooth(noise(m.v, freq * .45, seed + 3), -.12, .12); e = k * smooth(d, w, w * .55); m.push(-.0020 * k * smooth(d, w * 2, w * .6)); m.paint(INK, k * smooth(d, w * 2.4, w * 1.5)); m.paint(colour, e); m.paint('#fff0d8', e * smooth(d, w * .35, 0) * .6); return m.finish(glow=.9, metal=0, mask=e)
def brush(m, view, lines, colour, w=.0024, s=1, x=0.0, sink=.0024):
    """Strokes on the body as seen from one side, thin at both ends."""
    a, b, c, sign = VIEW[view]; u = m.v[:, a] if a == 2 else s * m.v[:, a] - x; v = m.v[:, b]; see = m.n[:, c] * sign * (s if c == 0 else 1); ok = np.flatnonzero(see > .10); d = np.full(len(m.v), 9.0, np.float32)
    for l in lines:
        q = np.asarray(spline(np.asarray(l, float), 40), np.float32); t_ = np.linspace(0, 1, 40); wide = w * np.sin(np.pi * np.clip(t_ * .94 + .03, 0, 1)) ** .7; near = ok[(u[ok] > q[:, 0].min() - .02) & (u[ok] < q[:, 0].max() + .02) & (v[ok] > q[:, 1].min() - .02) & (v[ok] < q[:, 1].max() + .02)]
        for i in range(39): g = q[i + 1] - q[i]; e = np.stack([u[near], v[near]], 1) - q[i]; h = np.clip((e @ g) / max(float(g @ g), 1e-12), 0, 1); d[near] = np.minimum(d[near], np.linalg.norm(e - h[:, None] * g, axis=1) - lerp(wide[i], wide[i + 1], h))
    on = smooth(d, .0005, -.0005) * smooth(see, .10, .22)
    if sink: m.push(-sink * smooth(d, .0045, -.0005) * smooth(see, .1, .3))
    m.rgb = lerp(m.rgb, hexes(colour) if isinstance(colour, str) else A(colour), on[:, None]).astype(np.float32); return m

# ---------------------------------------------------------------- the build: eight and a half heads, long legs, shoulders of two heads and a half
def scaled(rows, w, d=None, only=None):
    d = w if d is None else d; return [(y, o * w, i * w, f * d, b * d) for y, o, i, f, b in rows]
def reach_(y): return float(np.interp(y, [1.100, 1.347, 1.605], [WR, EL, 1.605]))
class Build:
    """`big` widens the frame, `belly` the waist and `lean` thins the limbs. The joints stay where the skeleton has them."""
    def __init__(self, big=1.0, belly=1.0, limbs=None):
        belly = belly + .10; set_arms(big)
        L = limbs or big; self.big, self.limbs = big, L; W = 1.06 * (1 + (big - 1) * .75); waist = lambda y: 1 + (belly - 1) * math.exp(-((y - 1.24) / .10) ** 2)
        self.trunk_rows = [(y, o * W * waist(y), i * W * waist(y), f * W * 1.05 * (waist(y) ** 1.5), b * W) for y, o, i, f, b in SLIM_]; self.arm_rows = [(reach_(y), *(v * 1.10 * L for v in r)) for y, *r in ARM_]; self.leg_rows = [(y, o * 1.08 * L, i * 1.04 * min(L, 1.1), f * 1.08 * L, b * 1.08 * L) for y, o, i, f, b in THIGH]
        self.T = Sec(self.trunk_rows, p=2.25); self.A = {s: Sec(self.arm_rows, s * SX, s) for s in (1, -1)}; self.L = {s: Sec(self.leg_rows, s * HX, s) for s in (1, -1)}; self.w = W
        self.S = Sec([(1.27, .118 * W, .118 * W, .092 * W, .084 * W), (1.17, .138 * W, .138 * W, .102 * W, .108 * W), (1.10, .158 * W, .158 * W, .112 * W, .122 * W), (1.00, .186 * W, .186 * W, .126 * W, .132 * W), (.86, .206 * W, .206 * W, .140 * W, .150 * W), (.70, .222 * W, .222 * W, .152 * W, .170 * W), (.45, .240 * W, .240 * W, .166 * W, .190 * W), (.10, .262 * W, .262 * W, .182 * W, .215 * W)], p=2.2)
        P_ = [(1.602, .010, .012, .010, .010), (1.594, .036, .046, .038, .038), (1.580, .052, .060, .056, .056), (1.555, .061, .064, .066, .066), (1.50, .064, .062, .070, .070), (1.43, .062, .058, .068, .068), (1.36, .058, .054, .064, .064)]; self.P = {s: Sec(scaled(P_, 1.02 * L), s * SX, s) for s in (1, -1)}
def blend(m, table, y=None):
    """Weights from the height: table = [(height, joint)], from the top down, with soft seams half way."""
    y = m.v[:, 1] if y is None else y; hs = [h for h, _ in table]
    for i, (h, k) in enumerate(table):
        w = np.ones(len(y), np.float32)
        if i: w = w * smooth(y, hs[i - 1] + .0, h) if hs[i - 1] != h else w
        if i + 1 < len(table): w = w * smooth(y, hs[i + 1], h)
        m.w[k] = m.w.get(k, 0) + w.astype(np.float32)
    return m
def core(m): return blend(m, [(1.43, 'torso'), (1.32, 'waist'), (1.21, 'hips')])
def trunk_w(m): return blend(m, [(1.655, 'head'), (1.575, 'torso'), (1.43, 'torso'), (1.32, 'waist'), (1.21, 'hips')])
def sway(m, most=.88):
    """What hangs from the belt follows each thigh, and further down each shin."""
    x, y = m.v[:, 0], m.v[:, 1]; a = most * smooth(y, 1.15, .95); k = .72 * smooth(y, .74, .40); l = smooth(x, -.09, .09); return weigh(m, hips=1 - a, hipL=a * l * (1 - k), hipR=a * (1 - l) * (1 - k), kneeL=a * l * k, kneeR=a * (1 - l) * k)

# ---------------------------------------------------------------- bodies
CHEST = [[(.150, 1.470), (.105, 1.434), (.050, 1.426), (.002, 1.384)], [(.056, 1.360), (.068, 1.300), (.058, 1.215), (.034, 1.120)], [(.002, 1.318), (.030, 1.322), (.060, 1.342)], [(.002, 1.250), (.030, 1.250), (.060, 1.272)], [(.118, 1.372), (.094, 1.330), (.086, 1.270)], [(.128, 1.420), (.108, 1.402), (.092, 1.372)], [(.150, 1.560), (.095, 1.552), (.030, 1.568)]]
CHEST_LIGHT = [[(.040, 1.540), (.090, 1.530), (.138, 1.506)], [(.014, 1.296), (.034, 1.300), (.050, 1.288)], [(.016, 1.354), (.034, 1.358), (.046, 1.340)], [(.108, 1.300), (.092, 1.245), (.104, 1.190)]]
BACK = [[(.030, 1.545), (.078, 1.520), (.122, 1.462), (.096, 1.408), (.044, 1.424)], [(.140, 1.430), (.108, 1.320), (.050, 1.215), (.016, 1.150)], [(.046, 1.410), (.040, 1.290), (.026, 1.170)]]
BACK_LIGHT = [[(.052, 1.500), (.088, 1.470), (.094, 1.440)], [(.116, 1.400), (.092, 1.320), (.062, 1.258)], [(.050, 1.602), (.100, 1.580), (.140, 1.562)]]
def fit(lines, w): return [[(x * w, y) for x, y in l] for l in lines]
def torso_(B, coat, seed=3, after=None, muscle=1.0, plain=False):
    """The trunk of a person: chest, ribs, belly and back, with the muscles drawn over it."""
    W = B.w
    def f():
        c = Clay((-.25 * W, .97, -.20 * W), (.25 * W, 1.68, .21 * W), .0024).add(B.T.shape(), k=0); u = lambda *v: (v[0] * W, v[1], v[2] * W)
        if not plain: c.add(*[x for s in (1, -1) for x in [ball(u(s * .070, 1.498, .054), (.082 * W, .056, .050 * W), tilt(s * .28)), ball(u(s * .112, 1.405, -.020), (.046 * W, .140, .060 * W), tilt(s * -.13)), limb([u(s * .018, 1.640, -.034), u(s * .080, 1.602, -.036), u(s * .165, 1.585, -.014)], [.028 * W, .036 * W, .028 * W]), ball(u(s * .080, 1.500, -.066), (.066 * W, .078, .036 * W), tilt(s * .35)), limb([u(s * .026, 1.12, -.062), u(s * .027, 1.26, -.050), u(s * .032, 1.42, -.074)], [.020, .022, .026]), ball(u(s * .034, 1.315, .058), (.034, .070, .024)), ball(u(s * .030, 1.180, .052), (.032, .080, .022), tilt(s * .16))]], k=.016)
        m = coat(c.skin().relax(1), seed)
        if not plain and muscle:
            pale = np.clip(m.rgb.mean(0) * 1.9 + .02, 0, 1)
            for s in (1, -1): brush(m, 'front', fit(CHEST, W), INK, .0025 * muscle, s); brush(m, 'back', fit(BACK, W), INK, .0025 * muscle, s); brush(m, 'front', fit(CHEST_LIGHT, W), pale, .0040, s, sink=0); brush(m, 'back', fit(BACK_LIGHT, W), pale, .0042, s, sink=0); brush(m, 'out', [[(.040, 1.440), (.020, 1.360), (.004, 1.270), (.016, 1.190)], [(-.030, 1.400), (-.022, 1.310), (-.026, 1.220)]], INK, .0024 * muscle, s)
            brush(m, 'front', [[(0, 1.378), (0, 1.250), (0, 1.120)]], INK, .0022); brush(m, 'back', [[(0, 1.58), (0, 1.40), (0, 1.20)]], INK, .0028)
        if after: after(m)
        return trunk_w(m)
    return [f]
def arm_(B, s, n, coat, seed=11, after=None, muscle=1.0):
    S = B.A[s]; x = s * SX; k = 1.10 * B.limbs
    def f():
        r = .075 * k; c = Clay((x - r, WR - .02, -r), (x + r, 1.62, r), .0021).add(S.shape(), k=0); c.add(ball((x + s * .012, 1.540, 0), (.050 * k, .064, .056 * k)), ball((x - s * .001, 1.455, .024 * k), (.036 * k, .062, .032 * k)), ball((x + s * .006, 1.462, -.025 * k), (.036 * k, .072, .032 * k)), ball((x + s * .012 * k, 1.315, .010 * k), (.030 * k, .066, .032 * k)), k=.014)
        m = coat(c.skin().relax(1), seed + s)
        if muscle: pale = np.clip(m.rgb.mean(0) * 1.9 + .02, 0, 1); brush(m, 'out', [[(.036 * k, 1.560), (.022 * k, 1.500), (.002, 1.470), (-.026 * k, 1.512), (-.034 * k, 1.560)], [(.010, 1.468), (.006, 1.420), (.012, 1.385)], [(.028 * k, 1.350), (.012, 1.300), (.004, 1.230)]], INK, .0022, s); brush(m, 'front', [[(.018 * k, 1.500), (.020 * k, 1.450), (.006 * k, 1.405)], [(-.012 * k, 1.350), (.008 * k, 1.290), (.004, 1.220)]], INK, .0022, s, SX); brush(m, 'out', [[(.012, 1.560), (.014, 1.530)], [(.018 * k, 1.325), (.014 * k, 1.280)]], pale, .0038, s, sink=0)
        if after: after(m)
        return blend(m, [(EL + .035, 'arm' + n), (EL - .030, 'elbow' + n)])
    return f
def hand_(s, n, coat, seed=78, claws=None, wide=1.0):
    """A fist closed on a grip."""
    def f():
        x = s * SX; o = lambda a, y, z: (x + s * a * wide, WR + y, z * wide); c = Clay((x - .066 * wide, WR - .125, -.062 * wide), (x + .066 * wide, WR + .035, .078 * wide), .0016)
        c.add(ball(o(0, .004, 0), (.024 * wide, .030, .026 * wide)), ball(o(.010, -.036, .002), (.018 * wide, .040, .042 * wide)), k=.012); c.add(limb([o(-.006, -.014, .022), o(-.028, -.038, .036), o(-.028, -.070, .046), o(-.008, -.088, .050)], [.0130 * wide, .0130 * wide, .0115 * wide, .0084 * wide]), k=.004)
        for i in range(4): z = .036 - i * .0238; c.add(limb([o(.018, -.042, z), o(.030, -.066, z), o(.018, -.097, z), o(-.011, -.099, z), o(-.027, -.077, z), o(-.020, -.054, z)], [.0118 * wide, .0122 * wide, .0114 * wide, .0106 * wide, .0096 * wide, .0060 * wide], n=22), k=.0015)
        m = coat(c.skin().relax(1), seed); b = m.bumps(5); m.paint(INK, .85 * smooth(-b, .0005, .0012))
        if claws: q = np.linalg.norm(m.v - A(o(-.022, -.066, 0)), axis=1); m.paint(claws, .9 * smooth(m.v[:, 1], WR - .060, WR - .055) * smooth(m.v[:, 1], WR - .046, WR - .052) * smooth(s * (m.v[:, 0] - x), -.018 * wide, -.026 * wide))
        return m.bone('hand' + n)
    return f
def leg_(B, s, n, coat, seed=17, after=None, muscle=1.0, top=1.17):
    """A bare leg, for those who show it."""
    S = B.L[s]; x = s * HX
    def f():
        c = Clay((x - .12 * B.limbs, .10, -.12 * B.limbs), (x + .12 * B.limbs, top, .12 * B.limbs), .0025).add(S.shape(), k=0); m = coat(c.skin().relax(1), seed + s)
        if muscle: brush(m, 'front', [[(.046, 1.02), (.040, .90), (.020, .76), (.012, .70)], [(-.030, .92), (-.020, .80), (-.022, .70)], [(-.020, .668), (0, .655), (.022, .668)], [(.012, .58), (.006, .42), (.002, .26)]], INK, .0024, s, HX); brush(m, 'out', [[(.020, .98), (.012, .84), (-.004, .70)], [(-.050, .54), (-.030, .42), (-.012, .30)]], INK, .0024, s); brush(m, 'back', [[(.010, .60), (.004, .48), (.012, .38)]], INK, .0024, s, HX)
        if after: after(m)
        return blend(m, [(KN + .045, 'hip' + n), (KN - .040, 'knee' + n)])
    return f
def foot_(s, n, coat, sole, strap=None, bare=False, claws='#d8ccb0', seed=91, big=1.0):
    """A tabi on a straw sandal, or a bare foot with claws."""
    c_, d_ = math.cos(SPLAY), math.sin(SPLAY); W = lambda a, y, z: np.stack(np.broadcast_arrays(s * (ANKLE[0] + a * c_ + z * d_), y, z * c_ - a * d_), -1); P = lambda a, y, z: tuple(float(v) for v in W(a * big, y, z))
    def f():
        q = W(np.array([-.07, .07, -.07, .07]) * big, 0, np.array([-.10, -.10, .24, .24])); c = Clay((q[:, 0].min(), -.004, q[:, 2].min()), (q[:, 0].max(), .20, q[:, 2].max()), .0021)
        c.add(limb([P(0, .175, -.004), P(0, .110, -.010), P(0, .070, -.012)], [.031 * big, .034 * big, .036 * big]), ball(P(0, .048, -.050), (.031 * big, .036, .036)), limb([P(0, .082, .010), P(.002, .062, .065), P(.003, .044, .115)], [.036 * big, .036 * big, .030 * big]), k=.022)
        if bare:
            for i, (a, l) in enumerate(((-.022, .185), (-.004, .190), (.014, .182), (.030, .164))): c.add(limb([P(a * .8, .042, .110), P(a * 1.1, .034, .145), P(a * 1.2, .020, l)], [.0165, .0150, .0100]), k=.006)
        else: c.add(limb([P(-.012, .044, .110), P(-.016, .034, .165)], [.021 * big, .0175 * big]), limb([P(.018, .042, .105), P(.022, .032, .155)], [.024 * big, .0190 * big]), k=.006)
        m = coat(c.skin().relax(1), seed + s); y = m.v[:, 1]; b = m.bumps(5); m.paint(INK, .8 * smooth(-b, .0006, .0016)); z = m.v[:, 2]
        if strap:
            for h in (.030, .075): d = np.abs(z + .55 * (y - .05) - h); k = smooth(d, .0068, .0052) * (y > .022); m.push(.0022 * k); m.paint(strap, k); m.paint(INK, .8 * smooth(np.abs(d - .0070), .0016, .0006) * (y > .022))
        return weigh(m, **{'ankle' + n: smooth(z, .150, .095), 'toe' + n: smooth(z, .095, .150)})
    out = [f]
    if sole:
        def g():
            Z = np.linspace(-.088, .192, 40); w = np.interp(Z, [-.088, -.075, -.03, .04, .10, .15, .18, .192], [.012, .028, .036, .038, .046, .042, .028, .010]) * big; pts = np.concatenate([np.stack([w + .002, Z], 1), np.stack([-w + .006 * (Z > .05), Z], 1)[::-1]]); m = badge('ankle' + n, pts, lambda u, v, h: W(u, .004 + h, v), .016, 2.2, 0, sole, 95, vox=.0024, foot=.003); z = m.v[:, 2]; m.w = {}; m.paint(INK, .6 * smooth(np.sin(z * 520), .6, .95)); return weigh(m, **{'ankle' + n: smooth(z, .150, .095), 'toe' + n: smooth(z, .095, .150)})
        out.append(g)
    if bare and claws:
        for a, l in ((-.026, .185), (-.005, .190), (.017, .182), (.036, .164)): out.append(lambda a=a, l=l: spike('toe' + n, [P(a, .024, l - .012), P(a, .022, l + .012), P(a, .006, l + .030)], [.007, .006, .0005], [.006, .005, .0005], (0, 1, 0), horn(claws), 96, n=12))
    return out
def horn(colour='#cfc2a2'):
    T = tones(colour, .30, 1.3)
    def f(m, seed=0, tone=0.0): ramp(m, .55 + tone + .2 * m.n[:, 1] + .2 * noise(m.v, 26, seed), T); return m.finish(rough=.5, metal=.25)
    return f

# ---------------------------------------------------------------- clothes
BAGGY = [(1.20, .034, .040, .040, .056), (1.14, .070, .062, .074, .094), (1.06, .096, .080, .098, .112), (.95, .112, .082, .112, .114), (.84, .118, .080, .116, .116), (.74, .118, .078, .116, .120), (.66, .112, .074, .110, .122), (.59, .096, .068, .092, .112), (.535, .070, .056, .066, .084), (.505, .054, .046, .050, .064), (.49, .050, .044, .046, .060)]
WIDE = BAGGY[:3] + [(.95, .124, .084, .120, .126), (.80, .142, .086, .136, .146), (.62, .160, .086, .152, .166), (.42, .178, .088, .168, .188), (.24, .194, .090, .184, .208), (.17, .200, .090, .190, .214)]
SLACK = [(y, min(o, .106), min(i, .076), min(f, .098), min(b, .108)) for y, o, i, f, b in WIDE]
def trousers(B, s, n, coat, rows=BAGGY, pleats=11, seed=81, after=None):
    """Wide trousers tied under the knee, or loose to the ankle, with pleats that gather where they are tied."""
    k = 1 + (B.limbs - 1) * .7; R = [(y, o * k, i * min(k, 1.06), f * k, b * k) for y, o, i, f, b in rows]; S = Sec(R, s * HX, s); low = rows[-1][0]; x = s * HX
    def f():
        r = (.235 if low < .4 else .175) * k; c = Clay((x - r, low - .01, -r), (x + r, 1.21, r), .0027).add(S.shape(), k=0); m = c.skin().relax(1); p = m.v; y = p[:, 1]; a = np.arctan2(s * (p[:, 0] - x), p[:, 2]); wob = noise(p, (7, 4, 7), seed + s); g = np.sin(a * pleats + 2.2 * wob + 1.8 * (y - .8)); deep = (np.interp(y, [low, low + .06, .80, 1.02, 1.14], [1, .95, .55, .45, .15]) if low > .4 else np.interp(y, [low, .80, 1.05, 1.16], [1.7, 1.2, .7, .2])) * (.6 + .6 * noise(p, (9, 5, 9), seed + 7)); fold = np.sign(g) * np.abs(g) ** .7
        coat(m, seed + s); damask(m, a * .13, y, np.ones(len(y)), .30); m.push(.0085 * k * fold * deep); m.rgb *= (1 + .34 * fold * np.clip(deep, 0, 1))[:, None]; m.paint(INK, .72 * smooth(g, -.80, -.97) * smooth(deep, .22, .55)); m.rgb *= lerp(.62, 1.08, smooth(y, low, 1.05))[:, None]
        if after: after(m)
        w = blend(m, [(KN + .075, 'hip' + n), (KN - .055, 'knee' + n)]); follow = smooth(y, 1.15, .95) * (.88 + .12 * smooth(y, .95, .80)); m.w['hips'] = m.w['hip' + n] * (1 - follow); m.w['hip' + n] = m.w['hip' + n] * follow; return w   # as `sway`, or the thigh comes through the skirt
    return f
def wraps(B, s, n, coat, y0=.515, y1=.150, turns=9, lift=.004, seed=85, tie=None):
    """Bandages round the shin."""
    S = B.L[s]
    def after(m):
        u, v = m.uv.T; t = v * turns + u; f = t % 1; m.push(.0024 * (f - .5) * m.face); m.paint(INK, .85 * m.face * smooth(np.minimum(f, 1 - f), .10, .03)); m.rgb *= (.78 + .4 * f)[:, None]
        if tie:
            for h in (.06, .52): k = smooth(np.abs(v - h - .02 * np.sin(u * 6.28)), .020, .015) * m.face; m.push(.0020 * k); m.paint(tie, k)
    return lambda: lame('knee' + n, S, (-180, 180), y0, y1, (lift + .003, lift, lift), trim=0, coat=coat, seed=seed, after=after, step=.0026, shade_=False)
def bandage(B, s, n, coat, y0, y1, turns=7, bone=None, lift=.014, seed=66):
    S = B.A[s]
    def after(m): u, v = m.uv.T; t = v * turns + u; f = t % 1; m.push(.0020 * (f - .5) * m.face); m.paint(INK, .8 * m.face * smooth(np.minimum(f, 1 - f), .12, .03)); m.rgb *= (.80 + .36 * f)[:, None]
    return lambda: lame(bone or 'elbow' + n, S, (-180, 180), y0, y1, lift, trim=0, coat=coat, seed=seed, after=after, step=.0024, shade_=False)
def torn(n, y, depth, seed=0, sharp=1.6):
    """A border torn into long points, as (u, height)."""
    g = np.random.default_rng(seed); u = np.concatenate([[0], np.sort(np.clip(np.linspace(0, 1, 2 * n + 1)[1:-1] + g.uniform(-.22, .22, 2 * n - 1) / (2 * n), .01, .99)), [1]]); return [(float(a), float(y - depth * (g.uniform(.45, 1) if i % 2 else g.uniform(-.12, .18)))) for i, a in enumerate(u)]
def skirt(B, a, top, hem, coat, lift=.010, flare=.0, pleats=6, deep=.010, seed=44, edge=None, trim=0, most=.8, after=None, sec=None, sides='b', bone=None):
    """A cloth that hangs from the belt, between two angles. `hem` is a height or a torn border."""
    def L(u, v): return lift + flare * v + deep * v ** .8 * np.sin(u * pleats * 2 * np.pi + 1.3 + 1.2 * np.sin(v * 2 + seed)) + deep * v
    def aft(m):
        u, v = m.uv.T; g = np.sin(u * pleats * 2 * np.pi + 1.3 + 1.2 * np.sin(v * 2 + seed)); m.rgb *= (1 + .30 * g * np.clip(v * 2, 0, 1))[:, None]; m.paint(INK, .6 * smooth(g, -.86, -.98) * smooth(v, .1, .35) * m.face); m.rgb *= lerp(1.06, .66, v)[:, None]
        if m.size[1] > .16:
            X, Y = (u - .5) * m.size[0], (1 - v) * m.size[1]; damask(m, X, Y, m.face * smooth(v, .02, .10))
            if edge and trim and not after: n_ = max(1, round(m.size[0] / .105)); curls(m, [((i + .5) / n_ * m.size[0] - m.size[0] / 2, m.size[1] * .30, .026, 1 if i % 2 else -1) for i in range(n_)], edge)
        if after: after(m)
    return lambda: lame(bone or (lambda m: sway(m, most)), sec or B.S, a, top, hem, L, th=.0040, trim=trim, edge=edge, sides=sides, coat=coat, seed=seed, after=aft, step=.0027, shade_=False)
def belt(B, coat, y=1.175, h=.045, lift=.012, seed=43, after=None): return lambda: lame('hips', B.T, (-180, 180), y + h / 2, y - h / 2, (lift, lift + .006, lift), trim=0, coat=coat, seed=seed, after=after, step=.0026, shade_=False)
def rope(path, r, coat, bone, twist=34, n=80, closed=False, seed=5):
    """A thick twisted rope."""
    p = np.asarray(spline(np.asarray(list(path) + ([path[0]] if closed else []), float), n)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); R = np.broadcast_to(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)), (n,)); rows = []; k = 18; up = A(0, 1, .01)
    for q, d, a, w in zip(p, T, l, R): x = np.cross(d, up); x = x / max(np.linalg.norm(x), 1e-6); y = np.cross(x, d); t = np.arange(k) / k * 2 * np.pi; rr = w * (1 + .20 * np.abs(np.sin(1.5 * t + a * twist))); rows.append(q + np.outer(np.cos(t) * rr, x) + np.outer(np.sin(t) * rr, y))
    def f(): m = loft(rows, 1); t = np.tile(np.arange(k) / k * 2 * np.pi, n); a = np.repeat(l, k); g = np.abs(np.sin(1.5 * t + a * twist)); coat(m, seed); m.rgb *= (.62 + .55 * g)[:, None]; m.paint(INK, .85 * smooth(g, .26, .08)); return hold(m, bone)
    return f
def hoop(sec, y, r, coat, bone, lift=.010, dip=0.0, **k): return rope([tuple(sec.at(np.array(rad(a)), np.array(y - dip * (.5 + .5 * math.cos(rad(a)))), lift)) for a in range(0, 360, 24)], r, coat, bone, closed=True, n=120, **k)
def beads(path, r, coat, bone, n, seed=7):
    p = np.asarray(spline(np.asarray(path, float), n)); return [lambda q=q, i=i: coat(Clay(q - r * 1.1, q + r * 1.1, r * .11).add(ball(tuple(q), (r, r, r)), k=0).skin(), seed + i).bone(bone) for i, q in enumerate(p)]
def tiger(m, seed=4):
    """The skin that a demon wears."""
    p = m.v; g = np.sin(p[:, 1] * 95 + 3.4 * noise(p, (16, 5, 16), seed) + 2.2 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 3)); m.paint('#140d0a', .95 * smooth(g + .55 * noise(p, 20, seed + 2), .55, .80)); return m

# ---------------------------------------------------------------- plates
def sode(B, s, n, coat, rows=4, top=1.592, step=.046, edge=None, lace=None, a=(8, 172), lift=.016, flare=.006, seed=61, high=None):
    """A shoulder guard of lames that follows the arm: small, as in the plates of the heroes."""
    D = B.P[s]; out = []
    for i in range(rows):
        y = top - i * step
        def aft(m, i=i):
            if lace: u, v = m.uv.T; c = np.abs(((u * 9) % 1) - .5); k = smooth(c, .20, .12) * smooth(v, .30, .45) * smooth(v, .98, .90) * m.face; m.push(.0014 * k); m.paint(lace, .95 * k); m.paint(INK, .8 * m.face * smooth(np.abs(c - .21), .05, .02) * smooth(v, .30, .45))
            else: scales(m, .030, edge or bright(m))
        out.append(lambda i=i, y=y, aft=aft: lame('pad' + n, D, (a[0] + 3 * i, a[1] - 3 * i), [(0, y - .012), (.5, y), (1, y - .012)], [(0, y - step - .010), (.5, y - step - .016), (1, y - step - .010)], (lift + flare * i, lift + flare * i + .010), trim=.0058, sides='b' if i < rows - 1 else 'blr', edge=edge, coat=coat, seed=seed + i, tone=.10 - .05 * i, after=aft, step=.0020))
    if high: out.append(lambda: lame('pad' + n, D, (-30, 205), 1.6005, [(0, 1.560), (.5, 1.535), (1, 1.560)], (.010, .020), trim=.0055, edge=edge, coat=coat, seed=seed + 9, tone=.10, keel=[(.5, .008, .3)], after=lambda m: curls(m, [(0, m.size[1] * .52, .021, s)], edge or bright(m)), step=.0020))
    return out
def cuirass_(B, coat, edge=None, lace=None, rows=5, keel=.010, seed=21, after=None, back=True, top=1.520, room=.0):
    """A breastplate over lames that go round the body, with laces drawn on them."""
    out = []; T = B.T
    def tie(m):
        if lace: u, v = m.uv.T; c = np.abs(((u * 22) % 1) - .5); k = smooth(c, .17, .10) * smooth(v, .25, .42) * smooth(v, .97, .88) * m.face; m.push(.0012 * k); m.paint(lace, .95 * k)
        else: scales(m, .036, edge or bright(m))
    def chest(m):
        if after: after(m)
        else: curls(m, [(t * .092 * B.w, m.size[1] * .52, .036, t) for t in (1, -1)], edge or bright(m))
    def blade(m): curls(m, [(t * .070 * B.w, m.size[1] * .55, .036, t) for t in (1, -1)], edge or bright(m))
    y0, y1 = 1.405, 1.190; h = (y0 - y1) / (rows - 1)
    for i in range(rows - 1): y = y0 - i * h; out.append(lambda i=i, y=y: lame(core, T, (-180, 180), y + .014, y - h - .004, (room + .013 + .001 * i, room + .019 + .001 * i), trim=.0052, sides='b', edge=None, coat=coat, seed=seed + i, tone=-.02 - .035 * i, after=tie, step=.0022, shade_=True))
    out.append(lambda: lame(core, T, (-78, 78), [(0, 1.470), (.16, 1.525), (.32, 1.565), (.42, top), (.58, top), (.68, 1.565), (.84, 1.525), (1, 1.470)], [(0, 1.400), (.5, 1.375), (1, 1.400)], lambda u, v: room + .017 + .004 * np.sin(np.pi * np.clip(v, 0, 1)) ** .8, trim=.0062, sides='tb', edge=edge, keel=[(.5, keel + .004, .55)], coat=coat, seed=seed + 7, tone=.06, after=chest, step=.0020))
    if back: out.append(lambda: lame(core, T, (100, 260), [(0, 1.470), (.20, 1.545), (.5, 1.575), (.80, 1.545), (1, 1.470)], [(0, 1.400), (.5, 1.385), (1, 1.400)], (room + .014, room + .022, room + .018), trim=.0062, sides='tb', edge=edge, coat=coat, seed=seed + 8, tone=.02, after=blade, step=.0022))
    for s in (1, -1): out.append(lambda s=s: lame('torso', Sec(T.rows, 0, s, 2.25), (18, 158), [(0, 1.600), (.5, 1.620), (1, 1.600)], [(0, 1.556), (.5, 1.586), (1, 1.556)], (.010, .014), trim=.0050, sides='bt', edge=edge, coat=coat, seed=seed + 11, tone=-.04, step=.0030))
    return out
def tassets(B, coat, edge=None, lace=None, panels=((0, 25), (52, 27), (104, 27), (156, 25), (208, 27), (260, 27), (312, 27)), rows=3, top=1.172, step=.062, flare=.020, seed=51):
    """The skirt of plates, in panels that swing with the legs."""
    out = []
    for j, (c, w) in enumerate(panels):
        for i in range(rows):
            y = top - i * step
            def aft(m):
                if lace: u, v = m.uv.T; q = np.abs(((u * 5) % 1) - .5); k = smooth(q, .19, .11) * smooth(v, .28, .42) * smooth(v, .97, .88) * m.face; m.push(.0012 * k); m.paint(lace, .95 * k)
                else: scales(m, .034, edge or bright(m))
            out.append(lambda c=c, w=w, i=i, y=y, j=j, aft=aft: lame(sway, B.S, (c - w, c + w), y + .010, [(0, y - step), (.5, y - step - .012), (1, y - step)], (.012 + flare * i * .5, .018 + flare * (i + 1) * .5), trim=.0052, sides='b' if i < rows - 1 else 'blr', edge=edge if i == rows - 1 else None, coat=coat, seed=seed + 7 * j + i, tone=.02 - .05 * i, after=aft, step=.0024))
    return out
def greave(B, s, n, coat, edge=None, y=(.560, .150), seed=85, knee=True, lift=.010):
    def aft(m): scales(m, .046, edge or bright(m)); curls(m, [(t * .036, m.size[1] * h, .025, t) for h in (.40, .68) for t in (1, -1)], edge or bright(m))
    S = B.L[s]; out = [lambda: lame('knee' + n, S, (-112, 112), [(0, y[0] - .035), (.5, y[0] + .020), (1, y[0] - .035)], [(0, y[1] + .010), (.5, y[1] - .010), (1, y[1] + .010)], (lift, lift + .003, lift), trim=.0055, sides='tblr', edge=edge, keel=[(.5, .009, .16)], coat=coat, seed=seed, after=aft, step=.0020)]
    if knee: out.append(lambda: lame('knee' + n, S, (-80, 80), [(0, KN + .030), (.5, KN + .072), (1, KN + .030)], [(0, KN - .030), (.5, KN - .078), (1, KN - .030)], (lift + .012, lift + .022, lift + .012), trim=.0055, sides='tblr', edge=edge, keel=[(.5, .014, .34)], coat=coat, seed=seed + 1, tone=.08, step=.0026))
    return out
def bracer(B, s, n, coat, edge=None, y=(1.320, 1.170), seed=71, back_=True, lift=.005):
    S = B.A[s]; out = [lambda: lame('elbow' + n, S, (-180, 180), y[0], y[1], (lift, lift + .003, lift + .002), trim=.0052, sides='tb', edge=edge, keel=[(.75, .007, .12)], coat=coat, seed=seed, after=lambda m: (scales(m, .040, edge or bright(m)), curls(m, [(.25 * m.size[0], m.size[1] * .50, .025, s)], edge or bright(m))), step=.0019)]
    if back_: out.append(lambda: lame('hand' + n, S, (30, 150), [(0, WR + .030), (1, WR + .030)], [(0, WR - .020), (.5, WR - .062), (1, WR - .020)], (lift + .012, lift + .026), trim=.0045, sides='tblr', edge=edge, coat=coat, seed=seed + 1, tone=.04, step=.0022))
    return out

# ---------------------------------------------------------------- heads
HEAD_ROWS = FACE
def skull_(coat, seed=101, w=1.0):
    def f(): c = Clay((-.07 * w, 1.58, -.10), (.07 * w, 1.81, .10), .0016).add(form(scaled(HEAD_ROWS, w), 0, 1, 1.9), k=0); c.add(limb([(0, 1.600, -.020), (0, 1.650, -.012)], [.046, .044]), k=.02); return coat(c.skin(), seed).bone('head')
    return [f]
def demon_face(coat, eye='#ffd45a', w=1.0, angry=1.0, snout=0.0, brow=1.0, mouth='open', fangs='#e9dfc4', seed=102, one=False, lines=INK, tusk=1.0, chin=1.0, after=None):
    """The face of a demon, cut like a mask of the theatre: heavy brows that fall to the nose, high cheeks and a mouth that shows the fangs."""
    out = []; W = w
    def f():
        c = Clay((-.080 * W, 1.565, -.02), (.080 * W, 1.80, .150 + snout), .00125); c.add(form(scaled(HEAD_ROWS, W * 1.06, 1.06), 0, 1, 1.9), k=0); L = []
        for s in (1, -1):
            if not one: L += [limb([(s * .005, 1.706, .092), (s * .026 * W, 1.716 + .004 * angry, .092), (s * .050 * W, 1.734 + .012 * angry, .066), (s * .058 * W, 1.736 + .016 * angry, .040)], [.0090 * brow, .0118 * brow, .0092 * brow, .004])]
            L += [ball((s * .040 * W, 1.676, .062), (.020 * W, .013, .022), tilt(s * .45)), limb([(s * .044 * W, 1.664, .050), (s * .040 * W, 1.630, .056), (s * .022 * W, 1.602, .064)], [.011, .012, .012]), ball((s * .012, 1.668, .100 + snout), (.0095, .0080, .0100))]
        if one: L += [limb([(-.052 * W, 1.752, .050), (-.030 * W, 1.742, .082), (0, 1.728, .101), (.030 * W, 1.742, .082), (.052 * W, 1.752, .050)], [.005, .0110 * brow, .0125 * brow, .0110 * brow, .005]), limb([(-.034, 1.690, .078), (0, 1.683, .093), (.034, 1.690, .078)], [.004, .006, .004])]
        L += [limb([(0, 1.716 if not one else 1.684, .088), (0, 1.692 if not one else 1.678, .102 + snout), (0, 1.674, .112 + snout)], [.0060, .0085, .0120]), ball((0, 1.640, .070 + snout * .7), (.036 * W, .027, .034)), ball((0, 1.600 - .004 * (chin - 1), .070 + snout * .4), (.021 * chin, .017 * chin, .020))]
        c.add(*L, k=.008)
        if mouth == 'open': c.cut(limb([(-.037 * W, 1.655, .070 + snout * .5), (-.020 * W, 1.640, .102 + snout), (0, 1.636, .112 + snout), (.020 * W, 1.640, .102 + snout), (.037 * W, 1.655, .070 + snout * .5)], [.006, .0125, .0135, .0125, .006]), k=.004)
        eyes_ = [(0, 1.707, .092)] if one else [(s * .0265 * W, 1.6985, .083) for s in (1, -1)]; R = (.027, .0135, .020) if one else (.0170 * W, .0068, .016)
        for e in eyes_: c.cut(ball(e, R, tilt(0 if one else (1 if e[0] > 0 else -1) * .34 * angry)), k=.003)
        for e in eyes_: c.add(ball((e[0], e[1], e[2] - (.012 if one else .013)), (R[0] * 1.05, R[1] * 1.3, .016)), k=.001)
        m = coat(c.skin().relax(1), seed); p = m.v; b = m.bumps(6); m.paint(lines, .88 * smooth(-b, .0006, .0018)); m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.7 + .02, 0, 1), (.7 * smooth(b, .0010, .0028))[:, None]).astype(np.float32)
        if mouth == 'open': q = np.hypot((p[:, 1] - 1.640 - .30 * np.maximum(np.abs(p[:, 0]) - .012, 0)) / .0125, np.maximum(np.abs(p[:, 0]) - .034 * W, 0) / .004); deep = smooth(q, 1.05, .85) * (p[:, 2] > .055) * smooth(m.n[:, 2] + .4 * smooth(-b, .0002, .001), 1.2, .5); m.paint('#2a0508', deep)
        for e in eyes_:
            t = (0 if one else (1 if e[0] > 0 else -1) * .34 * angry); dx, dy = p[:, 0] - e[0], p[:, 1] - e[1]; u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t); q = np.hypot(u / R[0], v / R[1]); near = p[:, 2] > .045; m.paint('#050306', .98 * near * smooth(q, 1.50, 1.18)); k = near * smooth(q, .98, .88); m.paint(eye, k)
            if one: m.paint('#1a0505', near * smooth(np.hypot(u / .0062, v / .0125), 1.05, .9)); k = k * smooth(np.hypot(u / .0062, v / .0125), .9, 1.05)
            else: m.paint('#fffbe8', near * smooth(np.hypot(u / (R[0] * .42), v / (R[1] * .62)), 1, .6) * .9)
            m.finish(glow=.95, metal=0, mask=k)
        for s in (1, -1): brush(m, 'front', [[(.020 * W, 1.676), (.034 * W, 1.660), (.040 * W, 1.636)], [(.010, 1.742), (.022 * W, 1.752), (.036 * W, 1.764)]] if not one else [[(.026 * W, 1.668), (.038 * W, 1.655), (.042 * W, 1.634)]], lines, .0020, s)
        if after: after(m)
        return m.bone('head')
    out.append(f)
    if mouth == 'open':
        ivory = horn(fangs); z = .098 + snout
        for s in (1, -1):
            out.append(lambda s=s: spike('head', [(s * .021 * W, 1.625, z - .008), (s * .024 * W, 1.646, z), (s * .026 * W, 1.658 + .014 * tusk, z - .001)], [.0052, .0046, .0004], [.0048, .0040, .0004], (0, 0, 1), ivory, 110, n=14)); out.append(lambda s=s: spike('head', [(s * .013, 1.654, z + .003), (s * .013, 1.642, z + .005), (s * .012, 1.630, z + .003)], [.0046, .0040, .0004], [.0040, .0034, .0004], (0, 0, 1), ivory, 111, n=12))
            for a in (.0045,): out.append(lambda s=s, a=a: spike('head', [(s * a, 1.652, z + .006), (s * a, 1.641, z + .006)], [.0042, .0024], [.0034, .0020], (0, 0, 1), ivory, 112, n=8)); out.append(lambda s=s, a=a: spike('head', [(s * a * 2.1, 1.622, z + .001), (s * a * 2.1, 1.633, z + .003)], [.0042, .0022], [.0034, .0018], (0, 0, 1), ivory, 113, n=8))
    return out
def horns(paths, coat, w=.016, seed=120, rings=True):
    """Horns with rings at the root. `paths` are given for the left side."""
    out = []
    for path, both_ in paths:
        for s in ((1, -1) if both_ else (1,)):
            def f(s=s, path=path):
                p = np.asarray(spline(np.asarray([(s * x, y, z) for x, y, z in path], float), 46)); t = np.linspace(0, 1, 46); r = w * (1 - t) ** .72 + .0004; r = r * (1 + (.07 * np.sin(t * 70) * smooth(t, .55, .30) if rings else 0)); m = limb_mesh(p, r); coat(m, seed); q = np.repeat(t, 14); m.rgb *= lerp(.42, 1.12, smooth(q, .02, .55))[:, None]
                if rings: m.paint(INK, .75 * np.repeat(smooth(np.sin(t * 70), -.70, -.95) * smooth(t, .55, .35), 14))
                return m.bone('head')
            out.append(f)
    return out
def limb_mesh(p, r, k=14):
    """A round tube along dense points."""
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rows = []; x = np.cross(T[0], A(.2, .1, 1)); x /= np.linalg.norm(x); t = np.arange(k) / k * 2 * np.pi
    for q, d, w in zip(p, T, r): x = x - d * (x @ d); x = x / np.linalg.norm(x); y = np.cross(d, x); rows.append(q + np.outer(np.cos(t) * w, x) + np.outer(np.sin(t) * w, y))
    return loft(rows, 1)
def tube(path, r, coat, bone, seed=0, n=50, k=14, after=None):
    def f():
        p = np.asarray(spline(np.asarray(path, float), n)); q = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)); m = coat(limb_mesh(p, q, k), seed); m.t = np.repeat(np.linspace(0, 1, n), k)
        if after: after(m)
        return hold(m, bone)
    return f
def hair_(colour, tip=None, streak=1.0, glow=False):
    T = tones(colour, .30, 2.0)
    def f(m, seed=0, tone=0.0):
        n = len(m.v); k = 40; t = np.repeat(np.linspace(0, 1, n // k), k); j = np.tile(np.arange(k), n // k); g = np.random.default_rng(seed).uniform(0, 6); q = np.sin(j * .785 * 1.0 + g) * .5 + np.sin(j * 1.9 + g * 2) * .3; ramp(m, .42 + tone + .24 * m.n[:, 1] + .16 * q * streak + .10 * m.n[:, 2], T); band = smooth(np.abs(t - .34 - .03 * q), .075, .045) * smooth(m.n[:, 1] + .5 * m.n[:, 2], .1, .45); m.rgb = lerp(m.rgb, np.clip(T[3] * 1.25 + .02, 0, 1), (.65 * band)[:, None]).astype(np.float32)
        if tip: m.paint(tip, smooth(t + .10 * q, .52, .80));
        if glow: m.finish(glow=.9, mask=smooth(t + .10 * q, .30, .60))
        return m.finish(rough=.7, metal=.0 if glow else .1)
    return f
def lock(coat, path, w, seed, thick=.42, bone=None, n=34):
    """One tuft: wide, flat and pointed, that swings from its root."""
    def f():
        m = spike(lambda q: q, path, [w * .55, w, w * .92, w * .55, .0006], [w * thick * .6, w * thick, w * thick * .8, w * thick * .45, .0005], face=(0, .35, 1) if abs(path[0][2]) < .06 else (0, .6, -1), coat=coat, seed=seed, n=n); t = np.repeat(np.linspace(0, 1, n), len(m.v) // n); k = smooth(t, .15, .95) * .9
        if bone: return m.bone(bone)
        return weigh(m, head=1 - k, pelo=k)
    return f
def mane_(coat, rows, seed=130, w=.026):
    """A mane in tufts. Each row: (count, from angle, to angle, height of the root, (out, up, back, fall), length, width). Angles go from the front to the back, on both sides."""
    out = []; g = np.random.default_rng(seed); H = Sec(HEAD_ROWS, 0, 1, 1.9)
    for r, (n, a0, a1, y, (o, u, b, fall), length, width) in enumerate(rows):
        for i in range(n):
            a = rad(lerp(a0, a1, (i + .5) / n) + g.uniform(-5, 5)); p = H.at(np.array(a), np.array(y + g.uniform(-.006, .006)), -.006); d = A(math.sin(a) * o, u, math.cos(a) * o - b); d = d / np.linalg.norm(d); l = length * g.uniform(.80, 1.16); q, pts, turn_ = p, [tuple(p)], g.uniform(-1, 1)
            for j in range(1, 7):
                k = np.clip(fall * .20 * j * (.5 + 1.1 * length), 0, .92); v = d * (1 - k) + A(math.sin(a) * .10, -1, -.10 if math.cos(a) < .3 else .0) * k; v = v / np.linalg.norm(v); side = np.cross(v, A(0, .3, 1)); side = side / max(np.linalg.norm(side), 1e-6); q = q + v * l / 6 + side * l * .035 * math.sin(j * 1.25 + turn_ * 3); pts.append(tuple(q))
            out.append(lock(coat, pts, width * g.uniform(.85, 1.15), seed + 17 * r + i))
    return out
def cap(coat, seed=129, low=1.650, front=1.772, side=58):
    """What covers the skull under a mane."""
    F = Sec(HEAD_ROWS, 0, 1, 1.9); return [lambda: lame('head', F, (0, 360), 1.7985, [(0, front), (side * .8 / 360, front - .004), (side * 1.15 / 360, 1.700), ((side + 34) / 360, low), (.5, low - .02), (1 - (side + 34) / 360, low), (1 - side * 1.15 / 360, 1.700), (1 - side * .8 / 360, front - .004), (1, front)], (.002, .0065, .006), trim=0, coat=coat, seed=seed, step=.0030, shade_=False)]
def strap(B, pts, r, coat, lift=.012, bone=None, **k):
    """A rope or a band that lies on the trunk: points as (angle, height)."""
    return rope([tuple(B.T.at(np.array(rad(a)), np.array(y), lift)) for a, y in pts], r, coat, bone or core, closed=True, n=120, **k)
def bowl(coat, edge=None, y=1.700, lift=.008, ribs=9, seed=103, top=1.7985, peak=.0):
    """The bowl of a helmet, with its ribs."""
    F = Sec(HEAD_ROWS, 0, 1, 1.9)
    def aft(m): u, v = m.uv.T; c = np.abs(((u * ribs * 2) % 1) - .5) / (ribs * 2) * m.size[0]; k = smooth(c, .0024, .0010) * m.face * smooth(v, .02, .12); m.push(.0018 * k); m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.9 + .02, 0, 1), (.8 * k)[:, None]).astype(np.float32); m.paint(INK, .7 * m.face * smooth(np.abs(c - .0032), .0013, .0005))
    return [lambda: lame('head', F, (-180, 180), top, y, lambda u, v: lift + .010 * np.sin(np.pi * np.clip(v, 0, 1)) + peak * (1 - v) ** 3, trim=.0055, edge=edge, coat=coat, seed=seed, after=aft, step=.0022, shade_=False)]
def neckguard(coat, edge=None, lace=None, rows=4, y=1.702, step=.027, flare=.030, lift=.014, gap=52, seed=106):
    """The lames that fall from the helmet and open over the shoulders."""
    F = Sec(HEAD_ROWS, 0, 1, 1.9); C = Sec([(1.80, .058, .058, .078, .086), (1.60, .058, .058, .078, .086)], 0, 1, 2.0); out = []
    def aft(m):
        if lace: u, v = m.uv.T; c = np.abs(((u * 16) % 1) - .5); k = smooth(c, .18, .11) * smooth(v, .28, .42) * smooth(v, .97, .88) * m.face; m.push(.0012 * k); m.paint(lace, .95 * k)
    for i in range(rows): h = y - i * step; out.append(lambda i=i, h=h: lame('head', C, (gap - 4 * i, 360 - gap + 4 * i), h + .006, h - step, (lift + flare * i * .5, lift + flare * (i + 1) * .5), trim=.0048, sides='b' if i < rows - 1 else 'blr', edge=edge if i == rows - 1 else None, coat=coat, seed=seed + i, tone=.04 - .04 * i, after=aft, step=.0026))
    return out
def visor(coat, edge=None, y=1.724, out_=.030, seed=109):
    F = Sec(HEAD_ROWS, 0, 1, 1.9); return [lambda: lame('head', F, (-66, 66), [(0, y - .002), (.5, y + .010), (1, y - .002)], [(0, y - .016), (.5, y - .010), (1, y - .016)], (.010, .010 + out_), trim=.0040, sides='b', edge=edge, coat=coat, seed=seed, step=.0020)]
def cheeks(coat, seed=114, fangs='#e9dfc4', edge=None, nose=True):
    """A half mask of plate: jaw, cheeks and a painted snarl."""
    F = Sec(HEAD_ROWS, 0, 1, 1.9); ivory = horn(fangs)
    def snarl(m):
        x, y = (m.uv[:, 0] - .5) * m.size[0], m.v[:, 1]; d = np.abs(y - 1.641 + 5.5 * np.abs(x) ** 1.75); k = m.face * smooth(d, .0078, .0062) * smooth(np.abs(x), .044, .038); m.push(-.0020 * k); m.paint('#120406', k); t = np.abs(((x * 95) % 1) - .5); tooth = k * smooth(d, .0062, .0048) * smooth(t, .46, .36); m.push(.0026 * tooth); m.paint(fangs, tooth)
        for s in (1, -1): brush(m, 'front', [[(.016, 1.672), (.034, 1.662), (.046, 1.640)], [(.012, 1.612), (.026, 1.616), (.040, 1.626)]], INK, .0018, s)
    out = [lambda: lame('head', F, (-84, 84), [(0, 1.690), (.22, 1.682), (.40, 1.676), (.5, 1.690), (.60, 1.676), (.78, 1.682), (1, 1.690)], [(0, 1.630), (.25, 1.600), (.5, 1.582), (.75, 1.600), (1, 1.630)], lambda u, v: .007 + .012 * np.clip(1 - np.abs(u - .5) / .5, 0, 1) * np.sin(np.pi * np.clip(.25 + .6 * v, 0, 1)), trim=.0036, sides='tb', edge=edge, coat=coat, seed=seed, after=snarl, step=.0014)]
    if nose: out.append(lambda: coat(Clay((-.02, 1.66, .06), (.02, 1.71, .13), .0012).add(limb([(0, 1.700, .092), (0, 1.682, .106), (0, 1.672, .108)], [.006, .010, .011]), k=0).skin(), seed + 1).bone('head'))
    return out
def gaze(colour, y=1.7005, x=.0265, w=.0165, h=.0050, angle=.36, z=0.0, one=False):
    """Two blades of light over a dark face."""
    F = Sec(HEAD_ROWS, 0, 1, 1.9); out = []
    for s in (1, -1):
        def f(s=s):
            m = badge('head', outline([(-w, -h * .3), (0, h, .1), (w * 1.25, h * 1.7), (w * .5, -h * .7, .1)]), lambda u, v, d: F.at(np.arcsin(np.clip((s * x + s * (u * math.cos(angle) - v * math.sin(angle))) / .062, -1, 1)), y + u * math.sin(angle) + v * math.cos(angle), .006 + d + z), .0020, .6, 0, dark, 118, vox=.0007, foot=.002); m.paint(colour); e = np.abs(m.flat[:, 1]) / h; m.paint('#fffbe8', .85 * smooth(e, .55, .15) * smooth(np.abs(m.flat[:, 0]), w * .8, w * .3)); return m.finish(glow=.95, metal=0)
        out.append(f)
    return out
def hood(coat, seed=140, depth=.030, tail=1.52, gap=44, peak=.030):
    """A deep hood that falls on the shoulders."""
    C = Sec([(1.835, .010, .010, .016, .020), (1.825, .034, .034, .050, .060), (1.800, .058, .058, .076, .092), (1.76, .072, .072, .088, .108), (1.70, .076, .076, .086, .106), (1.64, .080, .080, .080, .098), (1.59, .110, .110, .086, .104), (1.555, .165, .165, .100, .115), (1.50, .190, .190, .115, .125)], 0, 1, 2.0)
    def aft(m): u, v = m.uv.T; g = np.sin(u * 40 + 3 * np.sin(v * 5)); m.push(.0030 * g * m.face * smooth(v, .3, .7)); m.paint(INK, .6 * m.face * smooth(g, -.8, -.97) * smooth(v, .35, .6))
    def w(m): y = m.v[:, 1]; return weigh(m, head=smooth(y, 1.590, 1.650), torso=smooth(y, 1.650, 1.590))
    return [lambda: lame(w, C, [(0, gap - 8), (.06, gap), (.5, 180), (.94, 360 - gap), (1, 368 - gap)], 1.832, torn(9, tail + .02, .05, seed), lambda u, v: .004 + depth * np.clip(1 - np.minimum(u, 1 - u) / .10, 0, 1) * np.sin(np.pi * np.clip(v * 1.15, 0, 1)), th=.005, trim=.006, sides='lrb', coat=coat, seed=seed, after=aft, step=.0028, shade_=False)] + [lambda: lame('head', C, (-gap - 10, gap + 10), 1.832, [(0, 1.688), (.22, 1.735), (.5, 1.760 - peak * .1), (.78, 1.735), (1, 1.688)], lambda u, v: .007 + depth * np.clip(v, 0, 1) ** 1.1 * (1 - .25 * np.abs(2 * u - 1) ** 2), th=.005, trim=.006, sides='b', coat=coat, seed=seed + 1, step=.0024, shade_=False)]
def scarf(coat, seed=150, tails=0, fat=.018):
    N = Sec([(1.66, .066, .066, .072, .078), (1.60, .078, .078, .086, .086), (1.55, .100, .100, .100, .100)], 0, 1, 2.0); out = [lambda i=i: lame('torso', N, (-180, 180), [(0, 1.655 - .012 * i), (.5, 1.640 - .040 * i), (1, 1.655 - .012 * i)], [(0, 1.600 - .012 * i), (.5, 1.572 - .040 * i), (1, 1.600 - .012 * i)], lambda u, v, i=i: .004 + fat * (.55 + .30 * i) * np.sin(np.pi * np.clip(v, 0, 1)) ** .6 + .0045 * np.sin(v * 13 + 2.5 * np.sin(u * 12.57 + i)), th=.005, trim=0, coat=coat, seed=seed + i, step=.0026, shade_=False, after=lambda m: m.paint(INK, .5 * m.face * smooth(np.sin(m.uv[:, 1] * 13 + 2.5 * np.sin(m.uv[:, 0] * 12.57)), -.86, -.98))) for i in range(2)]
    for i in range(tails): s = 1 if i else -1; out.append(lambda i=i, s=s: banner('capa', [(s * .030, 1.590, -.100), (s * .070, 1.500, -.165), (s * .100, 1.36, -.215), (s * .085, 1.18, -.270), (s * .130, 1.02, -.330)], [.030, .042, .046, .040, .012], coat, seed + 7 + i, torn_=True))
    return out
def banner(bone, path, W, coat, seed=0, torn_=False, face=(0, 0, 1), n=46, after=None):
    """A strip of cloth along a line."""
    p = np.asarray(spline(np.asarray(path, float), n)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(W)), W); U = np.linspace(-1, 1, 13); P = []; g = np.random.default_rng(seed)
    cut = g.uniform(.0, .10, 13) if torn_ else np.zeros(13)
    for i, (q, d, a) in enumerate(zip(p, T, w)): x = np.cross(d, A(face)); x /= np.linalg.norm(x); y = np.cross(x, d); t = i / (n - 1); P.append(q + U[:, None] * a * x + (.18 * a * np.sin(U * 4 + t * 7 + seed))[:, None] * y + d * (-cut * t ** 3 * (n * .012))[:, None])
    P = np.stack(P); Nn = np.stack([np.cross(T[i], np.cross(T[i], A(face))) for i in range(n)]); Nn = Nn / np.linalg.norm(Nn, axis=1, keepdims=True); Q = P + Nn[:, None] * .004; i = np.arange(n * 13).reshape(n, 13); o = i + n * 13; f = lambda a, b, c, d: np.stack([x.ravel() for x in (a, b, c, d)], 1)
    F = [f(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), f(o[:-1, :-1], o[:-1, 1:], o[1:, 1:], o[1:, :-1]), f(i[:-1, 0], o[:-1, 0], o[1:, 0], i[1:, 0]), f(i[:-1, -1], i[1:, -1], o[1:, -1], o[:-1, -1]), f(i[0, :-1], i[0, 1:], o[0, 1:], o[0, :-1]), f(i[-1, :-1], o[-1, :-1], o[-1, 1:], i[-1, 1:])]; m = Mesh(np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]).astype(np.float32), np.concatenate(F)); mid = np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]).mean(0)
    if np.einsum('ij,ij->i', m.n[:n * 13], -Nn.repeat(13, 0)).mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
    coat(m, seed); m.t = np.tile(np.repeat(np.linspace(0, 1, n), 13), 2); m.u = np.tile(U, 2 * n)
    if after: after(m)
    return hold(m, bone)
def cloak(B, coat, y=1.590, hem=.62, a=(96, 264), seed=160, pleats=5, flare=.16, depth=.14, points=7, trim=0, edge=None):
    """A cape over the back that swings on its own joint."""
    C = Sec([(1.62, .120, .120, .06, .070), (1.56, .185 * B.w, .185 * B.w, .10, .105 * B.w), (1.45, .200 * B.w, .200 * B.w, .12, .125 * B.w), (1.2, .215 * B.w, .215 * B.w, .13, .150 * B.w), (.5, .25 * B.w, .25 * B.w, .15, .20)], 0, 1, 2.2)
    def w(m): k = smooth(m.v[:, 1], y - .04, y - .30); return weigh(m, torso=1 - k, capa=k)
    return [skirt(B, a, y, torn(points, hem, depth, seed), coat, .012, flare, pleats, .016, seed, sec=C, bone=w, trim=trim, edge=edge)]

# ---------------------------------------------------------------- weapons, looking up from the grip
O = lambda x, y, z=0: (ARMA[0] + x, ARMA[1] + y, ARMA[2] + z)
Z_ = lambda x, y, z=0: (ZURDA[0] + x, ZURDA[1] + y, ZURDA[2] + z)
def haft(y0, y1, r, coat, seed=170, bone='arma', at_=O, k=12): return tube([at_(0, y0), at_(0, (y0 + y1) / 2), at_(0, y1)], r, coat, bone, seed, 40, k)
def gripping(colour='#1b1a22', cord='#8c2a20', y0=-.10, y1=.10, r=.018, bone='arma', at_=O):
    """A grip with the cord crossed over it."""
    def aft(m): p = m.v - A(at_(0, 0)); a = np.arctan2(p[:, 0], p[:, 2]); t = p[:, 1] / .026; d = np.minimum(np.abs(((t + a / np.pi) % 1) - .5), np.abs(((t - a / np.pi) % 1) - .5)); k = smooth(d, .10, .16); m.push(.0016 * k); m.paint(cord, k); m.paint(INK, .8 * smooth(np.abs(d - .12), .03, .01))
    return tube([at_(0, y0), at_(0, (y0 + y1) / 2), at_(0, y1)], r, cloth(colour, .3), bone, 171, 70, 24, aft)
def ring(y, r, h, coat, bone='arma', at_=O, seed=172): return tube([at_(0, y - h / 2), at_(0, y - h / 4), at_(0, y + h / 4), at_(0, y + h / 2)], [r * .86, r, r, r * .86], coat, bone, seed, 16, 20)
def pommel(y, r, coat, bone='arma', at_=O): return lambda: coat(Clay(A(at_(0, y)) - r * 1.3, A(at_(0, y)) + r * 1.3, r * .10).add(ball(at_(0, y), (r, r * .8, r)), k=0).skin(), 173).bone(bone)
def steel_(colour='#8f98ab', hot=None):
    """A blade: dark body, the line of the temper and an edge that shines. For `spike`."""
    T = tones(colour, .25, 1.45)
    def f(m, seed=0, tone=0.0):
        n = len(m.v); k = 40; j = np.tile(np.arange(k), n // k) / 5; t = np.repeat(np.linspace(0, 1, n // k), k); side = np.minimum(np.abs(j - 4), 8 - np.abs(j - 4)); near = np.minimum(j, 8 - j); ramp(m, .40 + tone + .10 * noise(m.v, (30, 9, 30), seed), T); wave = .95 + .22 * np.sin(t * 46) * .5 + .10 * np.sin(t * 101); m.rgb = lerp(m.rgb, np.clip(T[3] * 1.2, 0, 1), smooth(near, wave + .12, wave - .12)[:, None]).astype(np.float32); m.paint(INK, .35 * smooth(np.abs(near - wave - .10), .12, .03)); m.finish(rough=.25, metal=1)
        if hot: q = smooth(near, .55, .20); m.paint(hot, q); m.finish(glow=.9, metal=0, mask=q)
        return m
    return f
def blade(L=.90, w=.019, curve=.045, y0=.150, coat=None, seed=180, tip=.10, h=.0052):
    """A curved sword with its edge towards +X."""
    n = 9; P = [O(-curve * (i / (n - 1)) ** 2 * 1.0 + .0, y0 + L * i / (n - 1)) for i in range(n)]; c = coat or steel_(); return lambda: spike('arma', P, [w] * 7 + [w * .82, .0006], [h] * 7 + [h * .7, .0005], (0, 0, 1), c, seed, n=70, W2=[w * .62] * 7 + [w * .66, .0006])
def crescent(points, W, h, coat, seed=185, bone='arma', at_=O, W2=None, n=60): return lambda: spike(bone, [at_(*p) for p in points], W, [h * .8, h, h, h * .7, .0006], (0, 0, 1), coat, seed, n=n, W2=W2)

# ---------------------------------------------------------------- from the sculpture to the game
def lay(m):
    v = m.v.copy(); k = set(m.w); j = ''.join(k); s = 1 if 'L' in j else -1
    if k & {'arma', 'zurda'}: pass
    elif k <= {'head', 'pelo'}: v = (v + A(0, 0, SKULL[2] + .016) - A(SKULL)) / SHRINK + A(SKULL)
    elif any(b in j for b in ('arm', 'elbow', 'hand')): a, b = v[:, 0] - s * SX, v[:, 1] - SY; v = np.stack([s * SX - s * b, SY + s * a, v[:, 2] - .051], 1)
    elif 'pad' in j: a, b = v[:, 0] - s * SX, v[:, 1] - SY; v = np.stack([s * SX - s * b, SY + s * a, v[:, 2] - .051], 1)
    elif any(b in j for b in ('ankle', 'toe')) and 'hip' not in j: v[:, 2] += -.029
    else: v[:, 2] += np.interp(v[:, 1], [AN, KN, 1.12, 1.172, 1.264, 1.371, 1.493, 1.631], [-.029, .015, .005, .010, -.002, -.017, -.033, -.052])
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
def pose(some, tip=(.45, -.60, .66)):
    """A quiet stance with the weapon low, to judge the whole figure."""
    J_ = {'hips': (0, 1.12, 0), 'waist': (0, 1.25, 0), 'torso': (0, 1.38, 0), 'head': (0, 1.62, -.016), 'pelo': (0, 1.62, -.016), 'capa': (0, 1.38, 0)}; up = {'waist': 'hips', 'torso': 'waist', 'head': 'torso', 'pelo': 'head', 'capa': 'torso'}; R = {'head': turn(.04, -.10, 0)}
    for s, n in ((1, 'L'), (-1, 'R')):
        J_.update({'pad' + n: (s * SX, SY, 0), 'arm' + n: (s * SX, SY, 0), 'elbow' + n: (s * SX, ELBOW, 0), 'hand' + n: (s * SX, WRIST, 0), 'hip' + n: (s * HX, HY, 0), 'knee' + n: (s * HX, KN, 0), 'ankle' + n: (s * HX, AN, 0), 'toe' + n: (s * HX, .02, .12)}); up.update({'pad' + n: 'torso', 'arm' + n: 'torso', 'elbow' + n: 'arm' + n, 'hand' + n: 'elbow' + n, 'hip' + n: 'hips', 'knee' + n: 'hip' + n, 'ankle' + n: 'knee' + n, 'toe' + n: 'ankle' + n})
        R.update({'pad' + n: turn(0, 0, s * .16), 'arm' + n: turn(.10, 0, s * .30), 'elbow' + n: turn(-.42, 0, s * -.05), 'hip' + n: turn(-.10, s * .18, s * .13), 'knee' + n: turn(.20, 0, 0), 'ankle' + n: turn(-.10, 0, s * -.13)})
    W = {}
    def world(k):
        if k not in W: r = R.get(k, np.eye(3)); j = A(J_[k]); W[k] = (r, j - r @ j) if k not in up else (world(up[k])[0] @ r, world(up[k])[0] @ (j - r @ j) + world(up[k])[1])
        return W[k]
    def held(hand, side_, base, d_):
        r, d = world(hand); y = A(d_) / np.linalg.norm(A(d_)); x = np.cross(y, A(-side_ * .5, 0, .86)); x /= np.linalg.norm(x); q = np.stack([x, y, np.cross(x, y)], 1); W[base[0]] = (q, r @ A(side_ * SX, WRIST - .076, 0) + d - q @ A(base[1]))
    held('handR', -1, ('arma', ARMA), tip); held('handL', 1, ('zurda', ZURDA), (0, 1, .1)); out = []
    for m in some:
        tot = np.maximum(sum(m.w.values()), 1e-6); v, nn = np.zeros_like(m.v), np.zeros_like(m.v); n0 = m.n
        for k, w in m.w.items(): r, d = world(k); w = (w / tot)[:, None]; v += w * (m.v @ r.T.astype(np.float32) + d.astype(np.float32)); nn += w * (n0 @ r.T.astype(np.float32))
        o = Mesh(v.astype(np.float32), m.q); o._n = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-6)).astype(np.float32); o.rgb, o.orm, o.w = m.rgb.copy(), m.orm, m.w; out.append(o)
    return out
def gloss_(rgb, orm, N):
    """The light of the game (src/tropa-garb.ts), to judge the clay with it."""
    key = N @ A(-.50, .62, .60); lit, deep = smooth(key, .27, .34), smooth(key, -.02, -.12); metal = orm[:, 2]; hard = smooth(metal, .35, .5); cool = lerp(A(.36, .33, .47), A(1.10, 1.06, 1.02), lit[:, None]); col = rgb * cool * (1 - .30 * deep)[:, None]; col = col * (1 + .28 * smooth(key, .80, .86) * (.4 + hard))[:, None]
    band_ = N[:, 0] + .22 * N[:, 1]; glare = smooth(band_, -.52, -.47) * smooth(band_, -.26, -.31) * smooth(N[:, 2], .1, .4); col = col + (np.clip(rgb * 1.3 + .05, 0, 1) * (hard * .60 * glare)[:, None]); col = col + (hard * smooth(metal, .7, .9) * .45 * smooth(key, .965, .978))[:, None]
    back = N @ A(.90, .16, -.10); col = col + (rgb * .5 + A(.03, .04, .08)) * (.8 * smooth(back, .72, .78))[:, None]; return lerp(col, rgb * 1.25, np.clip(orm[:, :1] * 1.5, 0, 1))
shiden.gloss = gloss_
def value(flat_):
    """Dark at the feet and light at the head, so that the eye goes up."""
    for m in flat_:
        if not set(m.w) & {'arma', 'zurda'}: m.rgb *= lerp(.66, 1.06, smooth(m.v[:, 1], .10, 1.45))[:, None]
    return flat_
