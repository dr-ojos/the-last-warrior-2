"""The workshop of the armours that Masa sells to Xiákè (xia_arneses.py): paints, plates, hats, limbs of machine and the drawing of the clay.

It goes on from the harness of Rai (rai.py): the same joints, the same tools and the same light of the enemies' template. An armour is one body.
What is worn on the head hangs from the joint `casco`, a twin of the head, so that the game can take it off and show his own face.
The groups that end in `*` are only for the drawing: the loose cloth, which the game simulates (src/xia-harness.ts).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rai as R
from rai import *

rng = np.random.default_rng
STAND = {k: v for k, v in R.STAND.items() if k not in ('escudo', 'espada', 'plume', 'cape')}; STAND['casco'] = STAND['head']; REST = {k: v for k, v in R.REST.items() if k != 'escudo'}; REST['casco'] = REST['head']; UP['casco'] = 'torso'
# The arms of the skeleton end at the hip. In these armours they are as long as docs/proporciones-humanas.md asks: the elbow at the waist, the wrist
# at the crotch and the tips of the fingers at mid thigh. Everything is sculpted on the short arm and `long_arms` takes it to its place. ARMS must match
# the one in src/xia-harness.ts, which lengthens the bones of Xiákè while he wears them.
ARMS = 1.41
def reach_y(y): return y - (ARMS - 1) * np.clip(SY - y, 0, SY - WR)
for n_ in 'LR':
    for J_ in (STAND, REST): J_['elbow' + n_] = (J_['elbow' + n_][0], float(reach_y(EL)), J_['elbow' + n_][2]); J_['hand' + n_] = (J_['hand' + n_][0], float(reach_y(WR)), J_['hand' + n_][2])
def long_arms(m):
    f = sum((w for k, w in m.w.items() if k[:-1] in ('arm', 'elbow', 'hand')), np.zeros(len(m.v))) / np.maximum(sum(m.w.values()), 1e-6)
    if not np.any(f > 0): return m
    y = np.full(len(m.v), m.pin, np.float32) if hasattr(m, 'pin') else m.v[:, 1]; v = m.v.copy(); v[:, 1] += f * (reach_y(y) - y); m.v = v.astype(np.float32); m._n = None; return m
def pinned(jobs, y):
    """A round piece on the arm goes down whole: it is not stretched."""
    def more(j):
        def f(): m = j(); m.pin = float(y); return m
        return f
    return [more(j) for j in jobs]

# ---------------------------------------------------------------- paints
def roll(m, e, w, edge=None):
    """The border of a plate in gold, in another colour (a painted bead) or only worn."""
    if not w or not edge or edge == GOLD_: return R.roll(m, e, w, edge)
    k = np.clip(e / w, 0, 1); on_ = smooth(e, w + .0005, w - .0005); c = hexes(edge); m.push(.0020 * np.maximum(np.sin(np.pi * k), 0) ** .7 * on_); m.rgb = lerp(m.rgb, c * (.72 + .55 * np.clip(m.n[:, 1:2], -.3, 1)), on_[:, None]).astype(np.float32); m.finish(rough=.42, metal=.4, mask=on_); return m.paint(INK, .9 * smooth(np.abs(e - w - .0009), .0015, .0005))
shiden.rim = roll
hexes = tk.hexes
def enamel(stops, tone=.50, rough=.30, metal=.5, hatch=.16, stain='#050508', wear=.6): return R.metal_(stops, tone, rough, metal, hatch, stain, wear)
JET_ = enamel(['#030304', '#0b0b0e', '#18191e', '#33363d', '#666a72'], .42); COAL = enamel(['#050506', '#111216', '#23262d', '#3f444e', '#6a707c'], .46, .42, .6, .26); SNOW = None; ASH = enamel(['#3a3a42', '#66666e', '#95959b', '#c2c1c2', '#e6e3de'], .56, .44, .45, .22, '#3c3a44', .6)
RUST = enamel(['#060505', '#13100f', '#25201e', '#443a34', '#7a6a5c'], .44, .52, .7, .40, '#050304', 1.0); SUN = enamel(['#7a2408', '#b8430e', '#e8641a', '#f78a3a', '#ffc083'], .52, .40, .3, .14, '#5a1a06', .5); BRASSY = enamel(['#2a1a0c', '#5c3f1c', '#94702f', '#c39a4c', '#ecd08a'], .52, .36, .9, .25, '#22140a', .7)
def sheen(coat, colour='#a9b0ba', k=.42, low='#3d434e'):
    """Lacquer in the drawing of an anime: a soft window of light at one side of each form and a dim one at the other."""
    def f(m, seed=0, tone=0.0):
        coat(m, seed, tone); n = m.n; w = noise(m.v, (9, 4, 9), seed + 40); a = n @ unit(A(-.50, .34, .80)) + .03 * w; b = n @ unit(A(.80, .05, .55)) + .03 * w; m.paint(low, .55 * smooth(b, .90, .965)); m.paint(colour, k * smooth(a, .925, .975)); m.paint('#eef2f6', k * .7 * smooth(a, .982, .994)); return m
    return f
JET = sheen(JET_)
def chrome(m, seed=0, tone=0.0):
    """Black glass metal: the reflections of a studio, painted in broad bands that follow the form, with their edges cut."""
    v = m.v; b = m.bumps(9); n = m.n; r = n[:, 1] * .86 + .30 * n[:, 0] * np.sign(-v[:, 0].mean() + 1e-6) + .16 * fbm(v, (13, 7, 13), 3, seed); f = n[:, 2]
    ramp(m, .30 + tone + .35 * n[:, 1] + .1 * f, ['#020203', '#07080b', '#101218', '#1d212b']); m.paint('#2c3342', .85 * smooth(r, .16, .24) * smooth(r, .52, .44)); m.paint('#9aa6bb', .92 * smooth(r, .58, .63) * smooth(r, .92, .86)); m.paint('#eef3fa', .95 * smooth(r, .70, .735) * smooth(r, .82, .79)); m.paint('#55473a', .60 * smooth(r, -.42, -.50) * smooth(r, -.80, -.68)); m.paint('#010102', .85 * smooth(-b, .0006, .0024)); m.rgb *= (1 + .9 * smooth(b, .0006, .0026))[:, None]; return m.finish(rough=np.clip(.15 + .10 * fbm(v, 40, 2, seed + 3), .08, .4), metal=.9)
def gilt(m, seed=0, tone=0.0): GOLD(m, seed, tone); r = m.n[:, 1] * .86 + .3 * m.n[:, 0]; m.paint('#fff0c4', .75 * smooth(r, .62, .68) * smooth(r, .88, .80)); return m.finish(rough=.22, metal=1)
def porcelain(m, seed=0, tone=0.0):
    """White lacquer in broad clean tones: a violet shade, a thin line in the cuts and a few hairs of wear."""
    v = m.v; b = m.bumps(8); ramp(m, .66 + tone + .10 * fbm(v, (9, 5, 9), 3, seed) + .20 * (m.n @ KEY), ['#77748c', '#b0adbd', '#dcd9de', '#f3f0f0', '#fffdf9']); m.paint('#4a4658', .75 * smooth(-b, .0005, .0024)); m.rgb *= (1 + .16 * smooth(b, .0006, .0028))[:, None]; q = v @ turn(.5, .3, .8).astype(np.float32); m.paint('#8f8b9c', .35 * smooth(np.abs(noise(q, (100, 8, 100), seed + 4)), .020, .004) * smooth(noise(v, 13, seed + 5), .22, .42)); return m.finish(rough=np.clip(.32 + .16 * fbm(v, 40, 3, seed + 8), .16, .7), metal=.45)
SNOW = porcelain
def rubber(m, seed=0, tone=0.0): v = m.v; b = m.bumps(7); ramp(m, .42 + tone + .14 * fbm(v, (20, 9, 20), 3, seed) + .16 * m.n[:, 1], ['#040405', '#0d0e11', '#1b1d22', '#33363e']); m.paint('#010102', .8 * smooth(-b, .0005, .0022)); m.rgb *= (1 + .7 * smooth(b, .0005, .0022))[:, None]; return m.finish(rough=.62, metal=.12)
cloth = tk.cloth
def linen(colour, dark=.30, light=1.5):
    """Cloth of an anime drawing: broad soft folds, a hard line in the deepest ones and the weave."""
    T = tk.tones(colour, dark, light)
    def f(m, seed=0, tone=0.0):
        v = m.v; b = m.bumps(9); ramp(m, .52 + tone + 55 * np.clip(b, -.005, .005) + .16 * fbm(v, (12, 5, 12), 3, seed) + .16 * m.n[:, 1], T); m.rgb = lerp(m.rgb, T[0] * .55, (.8 * smooth(-b, .0014, .0044))[:, None]).astype(np.float32); line = np.abs(noise(v + .012 * fbm(v, 14, 2, seed + 2)[:, None], (13, 5, 13), seed + 6)); m.rgb = lerp(m.rgb, T[0], (.45 * smooth(line, .040, .010))[:, None]).astype(np.float32); return m.finish(rough=np.clip(.86 + .1 * fbm(v, 60, 2, seed), .7, 1), metal=0)
    return f

# ---------------------------------------------------------------- what is drawn on a plate. They go in `after`
def also(*f):
    def g(m):
        for x in f: x and x(m)
    return g
def XY(m): u, v = m.uv.T; return (u - .5) * m.size[0], v * m.size[1]
def laced(colour, at=.010, wide=.0075, pitch=.0050):
    """A row of slanted stitches, `at` metres under the upper border."""
    def f(m): X, Y = XY(m); d = Y - at; t = X / pitch + d / wide * .8; g = np.abs(t % 1 - .5); on_ = m.face * smooth(np.abs(X), m.size[0] * .5 - .006, m.size[0] * .5 - .009); k = on_ * smooth(np.abs(d), wide * .5, wide * .40) * smooth(g, .42, .28); m.paint(INK, .8 * on_ * smooth(np.abs(d), wide * .66, wide * .5)); m.push(.0011 * k); m.paint(colour, k); m.rgb *= (1 + .4 * k * smooth(g, .25, .05))[:, None]; m.finish(rough=.8, metal=0, mask=k)
    return f
def corded(colour, h=.022, pitch=.0088, rows=2):
    """The thick silk that closes a row of plates: `rows` lines of short upright cords over the lower border."""
    def f(m): X, Y = XY(m); y = (m.size[1] - Y - .0035) / h; on_ = m.face * smooth(y, -.02, .04) * smooth(y, 1.02, .96); q = (y * rows) % 1; t = (X / pitch + .5 * np.floor(y * rows)) % 1; g = np.minimum(t, 1 - t); k = on_ * smooth(g, .07, .20) * smooth(np.minimum(q, 1 - q), .03, .14); m.paint(INK, .92 * on_); m.push(.0030 * k * np.sin(np.pi * t) ** .6); T = tk.tones(colour, .3, 1.45); c = lerp(T[1], T[3], np.clip(.35 + .5 * np.sin(np.pi * t) + .25 * q, 0, 1)[:, None]); m.rgb = lerp(m.rgb, c, k[:, None]).astype(np.float32); m.finish(rough=.8, metal=0, mask=on_)
    return f
def studs(colour, spots, r=.0042):
    """Heads of nails at places given in metres (from the middle, from the top)."""
    def f(m):
        X, Y = XY(m)
        for x, y in spots: d = np.hypot(X - x, Y - y) * m.face + 9 * (1 - m.face); k = smooth(d, r, r * .8); m.paint(INK, .85 * smooth(d, r * 1.6, r * 1.1)); m.push(.0022 * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))); m.paint(colour, k); m.rgb *= (1 + .5 * k * smooth(m.n[:, 1], .1, .6))[:, None]; m.finish(rough=.35, metal=.7, mask=k)
    return f
def seams(*lines, w=.0016, colour=None, light='#8a93a4'):
    """Cuts between two pieces of a shell, given on the plate (u, v): ink with a pale lip, or a line of colour."""
    def f(m):
        d = np.where(m.face, far(m.uv * A(m.size), [np.asarray(l, float) * A(m.size) for l in lines]), 9)
        if colour: m.paint(INK, .85 * smooth(d, w * 2.0, w * 1.2)); m.push(.0010 * smooth(d, w * 1.2, w * .4)); m.paint(colour, smooth(d, w * 1.05, w * .75)); return
        m.push(-.0016 * smooth(d, w * 1.2, w * .3)); m.paint(INK, .92 * smooth(d, w, w * .55)); m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.7 + hexes(light) * .10, 0, 1), (.55 * smooth(np.abs(d - w * 1.8), w * .8, w * .2))[:, None]).astype(np.float32)
    return f
def patch(poly, colour=None, deep=0.0, high=0.0, coat=None, line=.0016, seed=5):
    """A field with its own colour, drawn as a closed outline in metres (from the middle, from the top)."""
    P = np.asarray(poly, float)
    def f(m):
        X, Y = XY(m); e = np.where(m.face, inside(P, X, Y), -9); k = smooth(e, -.0004, .0005)
        if coat: q = Mesh(m.v, m.q); q._n = m.n; coat(q, seed); m.rgb = lerp(m.rgb, q.rgb, k[:, None]).astype(np.float32); m.orm = lerp(m.orm, q.orm, k[:, None]).astype(np.float32)
        else: m.paint(colour, k)
        m.push((high - deep) * smooth(e, -.0004, .0016)); m.paint(INK, .9 * smooth(np.abs(e), line, line * .35))
    return f
def cracked(m, freq=40, seed=3, w=.060, stain='#9b97a6', on_=1.0):
    """The glaze of old porcelain, cut in small scales."""
    d, who = cells(m.v * A(1, 1.12, 1), freq, seed); k = m.face * on_; m.push(-.0006 * k * smooth(d, w, w * .3)); m.paint(stain, .62 * k * smooth(d, w * .8, w * .30)); m.rgb *= lerp(1, .955 + .07 * who, k)[:, None]
def waves(colour, size=.070, k=1.0, on_=None):
    """Seigaiha: rows of scales of the sea, woven tone on tone."""
    def f(m): X, Y = XY(m); tk.damask(m, X, -Y, m.face * (1 if on_ is None else on_(m)), k, size)
    return f

# ---------------------------------------------------------------- the body under it. Sections of the warriors, leaner than Rai
def wide(rows, k, d=None): d = k if d is None else d; return [(y, o * k, i * k, f * d, b * d) for y, o, i, f, b in rows]
TRUNK = [(y, o, i, f, b) for y, o, i, f, b in [(1.62, .070, .070, .062, .078), (1.585, .104, .104, .080, .100), (1.55, .150, .150, .102, .116), (1.50, .176, .176, .130, .128), (1.45, .178, .178, .143, .127), (1.40, .168, .168, .137, .119), (1.35, .152, .152, .123, .109), (1.30, .138, .138, .110, .100), (1.25, .130, .130, .101, .095), (1.20, .135, .135, .102, .102), (1.15, .148, .148, .109, .116), (1.10, .160, .160, .117, .128), (1.04, .166, .166, .122, .133), (.96, .170, .170, .125, .135)]]
TS = Sec(TRUNK, 0, 1, 2.25); SIDE = {s: Sec(TRUNK, 0, s, 2.25) for s in both}
ARM = [(1.622, .004, .004, .004, .004), (1.617, .026, .028, .030, .030), (1.602, .046, .044, .050, .050), (1.55, .064, .054, .069, .067), (1.48, .064, .052, .071, .067), (1.42, .056, .048, .062, .060), (1.37, .049, .045, .052, .053), (1.32, .054, .046, .056, .053), (1.26, .050, .042, .050, .048), (1.20, .038, .036, .040, .038), (1.155, .031, .029, .034, .032), (1.10, .034, .032, .038, .036), (1.05, .034, .032, .038, .036)]
LEG = [(1.12, .098, .074, .104, .112), (1.00, .104, .074, .112, .108), (.90, .101, .071, .110, .097), (.80, .090, .067, .101, .084), (.72, .076, .061, .083, .071), (.65, .063, .055, .069, .062), (.60, .060, .053, .065, .063), (.54, .064, .054, .061, .075), (.46, .068, .055, .058, .086), (.38, .061, .050, .055, .078), (.28, .047, .042, .048, .058), (.20, .039, .037, .043, .045), (.12, .041, .039, .049, .047)]
AS, LS = {s: Sec(ARM, s * SX, s, 2.05) for s in both}, {s: Sec(LEG, s * HX, s, 2.1) for s in both}
HEAD = [(1.846, .004, .004, .004, .004), (1.840, .028, .028, .031, .038), (1.822, .049, .049, .055, .065), (1.796, .0620, .0620, .071, .080), (1.766, .0680, .0680, .080, .086), (1.736, .0685, .0685, .084, .084), (1.706, .0660, .0660, .084, .076), (1.678, .0595, .0595, .083, .062), (1.652, .0480, .0480, .078, .050), (1.630, .0330, .0330, .066, .040), (1.618, .0120, .0120, .040, .030)]; HS = Sec(HEAD, 0, 1, 2.0)
SKIRT = Sec([(1.24, .140, .140, .112, .106), (1.17, .158, .158, .124, .128), (1.10, .178, .178, .138, .144), (1.00, .202, .202, .158, .164), (.86, .224, .224, .178, .184), (.70, .240, .240, .194, .202), (.45, .262, .262, .215, .226), (.10, .292, .292, .240, .256)], 0, 1, 2.2)
PADS = {s: Sec([(1.640, .010, .012, .010, .010), (1.632, .040, .050, .044, .044), (1.615, .058, .066, .064, .064), (1.585, .070, .070, .076, .076), (1.53, .076, .070, .083, .081), (1.46, .076, .066, .082, .079), (1.38, .070, .060, .075, .072), (1.30, .066, .056, .070, .067)], s * (SX + .004), s, 2.1) for s in both}
from types import SimpleNamespace
B = SimpleNamespace(T=TS, A=AS, L=LS, P=PADS, S=SKIRT, w=1.0, limbs=1.0)
core_w = lambda m: blend(m, [(1.440, 'torso'), (1.330, 'waist'), (1.215, 'hips')])
neck_w = lambda m: blend(m, [(1.665, 'head'), (1.585, 'torso')])
bend_ = lambda n: (lambda m: (lambda k: weigh(m, **{'arm' + n: k, 'elbow' + n: 1 - k}))(smooth(m.v[:, 1], EL - .035, EL + .035)))
knee_ = lambda n: (lambda m: (lambda k: weigh(m, **{'hip' + n: k, 'knee' + n: 1 - k}))(smooth(m.v[:, 1], KN - .045, KN + .045)))
pad_ = lambda n, a=.56: (lambda m: weigh(m, torso=np.full(len(m.v), 1 - a), **{'arm' + n: np.full(len(m.v), a)}))
half = lambda **w: (lambda m: weigh(m, **{k: np.full(len(m.v), v) for k, v in w.items()}))
creases = lambda deep=.0032, k=40: (lambda u, v: .001 + deep * np.abs(np.sin(v * k + .8 * np.sin(u * 6.3 + v * 9))) ** .6)
def drawn(amp=.007, seed=0, long_=2.2, tilt_=.6, puff=None, base=.004):
    """Folds of a real sleeve or trouser leg: sharp crests that cross it aslant, deep where it is gathered. `puff(v)` swells it."""
    def f(u, v):
        a = np.asarray(u) * 2 * np.pi; sh = np.broadcast_shapes(np.shape(u), np.shape(v)); a = np.broadcast_to(a, sh); w = np.broadcast_to(v, sh); q = np.stack([np.cos(a + tilt_ * w * 3).ravel(), np.sin(a + tilt_ * w * 3).ravel(), (w * long_ * 3 + .55 * np.sin(a + seed)).ravel()], 1).astype(np.float32)
        r = (1 - np.abs(noise(q, (.62, .62, 1.9), seed + 3))) ** 3; r2 = (1 - np.abs(noise(q, (1.1, 1.1, 3.4), seed + 9))) ** 4; h = (amp * (.72 * r + .42 * r2)).reshape(sh); return base + h + (puff(w) if puff else 0)
    return f
def sway(m): return tk.sway(m, .84)
def traps(coat):
    """The slope from the neck to the shoulders, under the collar and the shoulder guards."""
    def f():
        c = Clay((-.21, 1.49, -.14), (.21, 1.70, .12), .0024)
        for s in both: c.add(limb([(s * .030, 1.672, -.030), (s * .068, 1.634, -.030), (s * .118, 1.600, -.022), (s * .172, 1.578, -.006)], [.040, .050, .050, .044]), limb([(s * .040, 1.560, .030), (s * .100, 1.565, .040), (s * .165, 1.560, .024)], [.050, .052, .044]), limb([(s * .040, 1.560, -.050), (s * .110, 1.560, -.050), (s * .165, 1.560, -.030)], [.050, .052, .044]), k=.03)
        m = coat(c.skin().relax(1), 71); x = np.abs(m.v[:, 0]); a = .40 * smooth(x, .11, .19); L = m.v[:, 0] > 0; return weigh(m, torso=1 - a, armL=a * L, armR=a * ~L)
    return [f]
def under(trunk=None, arm=None, leg=None, to=.150, neck=None):
    """The tight suit below everything."""
    out = []
    if trunk: out.append(plate(core_w, TS, (-180, 180), 1.618, 1.02, creases(.0016, 34), 1, trunk, None, 0, step=.0030))
    if neck: N = Sec([(1.70, .054, .054, .056, .066), (1.66, .053, .053, .056, .070), (1.62, .055, .055, .060, .076), (1.58, .068, .068, .070, .090), (1.55, .092, .092, .084, .102)], 0, 1, 2.0); out.append(plate(neck_w, N, (-180, 180), 1.695, 1.545, lambda u, v: .001 + .002 * np.abs(np.sin(v * 24)), 2, neck, None, 0, step=.0024))
    for s, n in ((1, 'L'), (-1, 'R')):
        if arm: out.append(plate(bend_(n), AS[s], (-180, 180), 1.585, 1.150, creases(), 3 + s, arm, None, 0, step=.0026)); out.append(plate('hand' + n, AS[s], (-180, 180), 1.165, 1.092, (.002, .004), 5 + s, arm, None, 0, step=.0022))
        if leg: out.append(plate(knee_(n), LS[s], (-180, 180), 1.10, to, creases(.0022, 60), 8 + s, leg, None, 0, step=.0030))
    return out
def arm_set(f): return [j for s, n in ((1, 'L'), (-1, 'R')) for j in f(s, n)]

# ---------------------------------------------------------------- tools
def boss(bone, c, *a, **k): return pinned([R.boss(bone, c, *a, **k)], A(c)[1])[0]
def turned(bone, prof, coat, th=.0045, seed=0, step=.0024, warp=None, ragged=None, after=None, facets=0, trim=0, edge=None, most=1000):
    """What a lathe makes, for a hat or a dish: `prof` goes from the axis to the rim as (radius, height). `ragged(angle)` takes a share of the rim away."""
    p = np.asarray(prof, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; step = step * DRAFT_; n = max(int(l[-1] / step), 8); t = np.linspace(0, l[-1], n); r, y = np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1]); ker = np.hanning(7) / np.hanning(7).sum(); y = np.convolve(np.pad(y, 3, mode='edge'), ker, 'valid'); r = np.maximum(r, .0004)
    k = int(min(2 * np.pi * r.max() / step, most / DRAFT_)); a = np.linspace(0, 2 * np.pi, k, endpoint=False); V, AA = np.meshgrid(t / l[-1], a, indexing='ij'); rr = np.broadcast_to(r[:, None], V.shape).copy(); yy = np.broadcast_to(y[:, None], V.shape).copy()
    if facets: c = np.pi / facets; rr = rr * lerp(1, np.cos(c) / np.cos((a % (2 * c)) - c), smooth(V, .03, .2))
    if ragged is not None: rr = rr * (1 - ragged(a)[None] * smooth(V, .55, 1.0))
    P = np.stack([np.sin(AA) * rr, yy, np.cos(AA) * rr], -1); dn = np.zeros_like(P); dy, dr = np.gradient(y), np.gradient(r); q = np.hypot(dy, dr) + 1e-9; dn[..., 0] = np.sin(a)[None] * (dy / q)[:, None]; dn[..., 1] = -(dr / q)[:, None]; dn[..., 2] = np.cos(a)[None] * (dy / q)[:, None]; Q = P + dn * th
    if warp: P, Q = warp(P), warp(Q)
    i = np.arange(n * k).reshape(n, k); o = i + n * k; f = lambda a_, b_, c_, d_: np.stack([x.ravel() for x in (a_, b_, c_, d_)], 1); nx = lambda z: np.roll(z, -1, 1); F = [f(i[:-1], i[1:], nx(i)[1:], nx(i)[:-1]), f(o[:-1], nx(o)[:-1], nx(o)[1:], o[1:]), f(i[-1:], o[-1:], nx(o)[-1:], nx(i)[-1:])]
    m = Mesh(np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]).astype(np.float32), np.concatenate(F))
    if m.n[:n * k, 1].mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
    m.uv = np.concatenate([np.stack([AA.ravel() / (2 * np.pi), V.ravel()], 1)] * 2).astype(np.float32); m.size = (2 * np.pi * r.max(), l[-1]); m.face = np.r_[np.ones(n * k), np.zeros(n * k)].astype(np.float32); m.r = np.tile(rr.ravel(), 2); coat(m, seed)
    if after: after(m)
    m.rgb *= np.where(m.face > 0, 1, .30)[:, None]
    if trim: roll(m, np.where(m.face > 0, (1 - m.uv[:, 1]) * l[-1], 9), trim, edge)
    return hold(m, bone)
def move(job, d=(0, 0, 0), k=1.0, about=(0, 1.70, 0), bone=None, rot=None):
    """A piece of another workshop, taken to its place."""
    def f():
        m = job(); v = (m.v - A(about)) * np.asarray(k, np.float32); v = v @ np.asarray(rot, np.float32).T if rot is not None else v; o = Mesh((v + A(about) + A(d)).astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w
        if hasattr(m, 'fine'): o.fine = m.fine
        if bone: o.w = {}; hold(o, bone)
        return o
    return f
def of_head(jobs, d=(0, .042, 0), k=1.0, bone='casco'):
    """Heads of tropa_kit.py, whose chin is lower."""
    return [move(j, d, k, (0, 1.69, 0), bone) for j in jobs]
def pressed(job, c, way, k, flat_=.5, bone='torso', src=(0, 1.665, .055), coat=None, seed=0):
    """A sculpted head made small and pressed on a plate, like the masks of gold of an old armour."""
    z = unit(way); x = unit(np.cross(A(0, 1, 0), z)); y = np.cross(z, x); M = np.stack([x, y, z]); size = np.broadcast_to(A(k), (3,)) * A(1, 1, flat_); k = float(np.mean(A(k)))
    def f():
        m = job(); o = Mesh((((m.v - A(src)) * size) @ M + A(c)).astype(np.float32), m.q)
        (coat or GOLD)(o, seed); b = o.bumps(5); o.paint(DEEP_, .8 * smooth(-b, .0002 * k / .3, .0009 * k / .3)); o.finish(glow=0); return hold(o, bone)
    return f
def beast(c, way, k, bone, seed=0, coat=GOLD, flames=7, ring=.105, tall=1.0, face_=True):
    """The mask of a demon in relief, with a mane of flames that leaves the chin and climbs by both sides like antlers."""
    out = [pressed(j, c, way, A(k * 1.22, k * .98, k), .60, bone, coat=coat, seed=seed) for j in tk.demon_face(lambda m, *_: m, brow=1.35, tusk=1.3)] if face_ else []; z = unit(way); x = unit(np.cross(A(0, 1, 0), z)); y = np.cross(z, x); c = A(c); g = rng(seed + 7)
    for s in both:
        for i in range(flames):
            t = i / (flames - 1); a = lerp(-1.32, 1.42, t); long_ = ring * k * (.55 + .75 * math.sin(math.pi * (.18 + .62 * t)) + .22 * (i % 2)); w = ring * k * (.17 + .07 * (i % 2)); p = A(math.cos(a) * .72, math.sin(a) * .86) * ring * k; b = a - .55 + .25 * t; q = []
            for j in range(6): q.append(tuple(map(float, c + x * s * p[0] + y * p[1] * tall + z * (.006 * k / .3 * math.sin(math.pi * j / 5) - .0015 - .0004 * j)))); b += .30 + .14 * j * (1 - .35 * t); p = p + A(math.cos(b), math.sin(b)) * long_ / 5
            out.append(lambda q=q, w=w, i=i: spike(bone, q, [w * .75, w, w * .78, w * .40, .0003], [.0040, .0050, .0036, .0020, .0003], tuple(z), coat, seed + i, n=26))
    return pinned(out, c[1])
def disc_(bone, c, way, rings, seed=0):
    """A round hub of machine: `rings` = (radius, height, paint), from the outside to the middle."""
    z = unit(way); x = unit(np.cross(A(0, 1, 0), z)) if abs(z[1]) < .95 else A(1, 0, 0); y = np.cross(z, x); c = A(c); out = []
    for i, (r, h, coat) in enumerate(rings):
        def f(r=r, h=h, coat=coat, i=i):
            n = 56; prof = [(0, h), (r * .80, h), (r * .94, h - r * .05), (r, h - r * .18), (r, -.004)]; a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = np.concatenate([c + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * max(q, .0004) + z * g for q, g in prof]); k = len(prof); j = np.arange(k * n).reshape(k, n); F = np.stack([q.ravel() for q in (j[:-1], np.roll(j, -1, 1)[:-1], np.roll(j, -1, 1)[1:], j[1:])], 1); m = Mesh(P.astype(np.float32), F)
            if (m.n @ z)[:n].mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
            coat(m, seed + i); m.paint(INK, .8 * (np.repeat(np.arange(k), n) >= 3)); return hold(m, bone)
        out.append(f)
    return pinned(out, c[1])
def knot_(c, way, size, coat, bone, loops=2, tails=2, seed=0, r=.010, drop=.16):
    """A bow of thick cord or of twisted cloth: loops, two ends and the knot."""
    z = unit(way); x = unit(np.cross(A(0, 1, 0), z)); y = np.cross(z, x); c = A(c); at_ = lambda a, b, d: tuple(map(float, c + x * a * size + y * b * size + z * d * size)); out = []
    for s in both:
        if loops: out.append(tk.rope([at_(0, 0, .2), at_(s * .45, .16, .42), at_(s * 1.0, .02, .30), at_(s * .82, -.32, .26), at_(s * .30, -.18, .40), at_(0, 0, .25)], r, coat, bone, 20, 70, seed=seed))
        if tails: out.append(tk.rope([at_(0, 0, .2), at_(s * .22, -.40, .36), at_(s * .34, -.40 - drop / size * .5, .30), at_(s * .30, -.40 - drop / size, .24)], [r, r, r * .95, r * .6], coat, bone, 20, 60, seed=seed + 1))
    out.append(tk.rope([at_(-.20, .12, .30), at_(0, .20, .55), at_(.20, .05, .46), at_(.05, -.18, .52), at_(-.18, -.06, .44), at_(-.20, .12, .30)], r * 1.15, coat, bone, 20, 60, seed=seed + 2)); return out
def scabbard(p0, p1, coat, fit=GOLD, wrap=None, w=.0150, bow=.05, bone='hips', hilt=True, seed=0, grip=('#15141a', '#8d8779'), long_=.25):
    """A katana in its scabbard, from the guard (p0) to the end (p1), with its curve upwards."""
    p0, p1 = A(p0), A(p1); d = p1 - p0; L = float(np.linalg.norm(d)); d = d / L; up_ = unit(A(0, 1, 0) - d * d[1]); side = np.cross(d, up_); at_ = lambda t: tuple(map(float, p0 + d * L * t + up_ * bow * L * (4 * .25 * (1 - (2 * t - 1) ** 2) * -1 if t >= 0 else -t * -.35))); out = []
    def oval(path, a, b, coat_, sd, n=60, after=None):
        def f():
            p = np.asarray(spline(np.asarray(path, float), n)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = np.arange(20) / 20 * 2 * np.pi; A_ = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(a))), np.atleast_1d(a)); B_ = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(b))), np.atleast_1d(b)); rows = []
            for q, g, i, j in zip(p, T, A_, B_): u = up_ - g * float(up_ @ g); u = u / np.linalg.norm(u); s_ = np.cross(g, u); rows.append(q + np.outer(np.cos(t) * i, u) + np.outer(np.sin(t) * j, s_))
            m = coat_(loft(rows, 1), sd); m.t = np.repeat(np.linspace(0, 1, n), 20); m.a = np.tile(t, n); after and after(m); return hold(m, bone)
        return f
    out.append(oval([at_(t) for t in (0, .25, .5, .75, .98)], [w, w, w, w * .95, w * .9], [w * .62] * 5, coat, seed)); band_ = lambda t0, t1, k, c, sd: oval([at_(t0), at_((t0 + t1) / 2), at_(t1)], [w * k * .96, w * k, w * k * .96], [w * k * .66] * 3, c, sd, 14)
    out += [band_(0, .035, 1.16, fit, seed + 1), band_(.93, 1.0, 1.10, fit, seed + 2)]
    if wrap: out += [band_(.13, .23, 1.14, wrap, seed + 3), band_(.30, .325, 1.14, fit, seed + 4)]
    if hilt:
        g = long_ / L; out += [disc_(bone, at_(-.006), tuple(-d), [(w * 2.3, .004, fit), (w * 1.5, .007, fit)], seed + 5)[i] for i in (0, 1)]
        def cross(m): t = m.t * 9; k = np.minimum(np.abs(((t + m.a / (2 * np.pi) * 2) % 1) - .5), np.abs(((t - m.a / (2 * np.pi) * 2) % 1) - .5)); on_ = smooth(k, .13, .19); m.paint(grip[1], 1 - on_); m.push(.0014 * on_); m.paint(INK, .8 * smooth(np.abs(k - .155), .03, .01))
        out += [oval([at_(-.012), at_(-g * .5), at_(-g)], [w * .92, w * .84, w * .92], [w * .66, w * .60, w * .66], tk.cloth(grip[0], .3), seed + 6, 70, cross), oval([at_(-g * .985), at_(-g * 1.02), at_(-g * 1.05)], [w * 1.0, w * 1.02, w * .7], [w * .72, w * .72, w * .5], fit, seed + 7, 12)]
    return out
def ribbon(path, W, coat, bone, seed=0, torn_=True, face=(0, 0, 1)): return tk.banner(bone, path, W, coat, seed, torn_, face)
def collar_v(coat, edge=None, w=.030, lift=.018, y=(1.605, 1.560, 1.47, 1.375, 1.270), a=(122, 52, 27, -2, -30), seed=0, over=1, bone=core_w, soft=True, th=.006):
    """The two bands of a kimono, crossed on the breast. `over` tells which side goes above."""
    out = []
    for k, s in enumerate((-over, over)):
        def f(s=s, k=k):
            n = int(150 / DRAFT_); t = np.linspace(0, 1, n); q = np.asarray(spline(np.column_stack([np.asarray(a, float), np.asarray(y, float), np.zeros(len(a))]), n)); aa, yy = rad(q[:, 0]), q[:, 1]; S_ = SIDE[s]; m_ = 15; U = np.linspace(-1, 1, m_); P = []; c = np.stack([S_.at(np.array(p), np.array(h), 0.) for p, h in zip(aa, yy)]); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
            for i in range(n): o = c[i] - A(0, yy[i], 0); o = o / np.linalg.norm(o); x = np.cross(T[i], o); x /= np.linalg.norm(x); r = lift + .007 * k + th * np.sqrt(np.clip(1 - np.abs(U) ** 6, 0, 1)); P.append(c[i] + x * (U * w)[:, None] + o * r[:, None])
            P = np.stack(P); O = P - np.stack([(lambda o: o / np.linalg.norm(o))(c[i] - A(0, yy[i], 0)) for i in range(n)])[:, None] * .010; i = np.arange(n * m_).reshape(n, m_); o = i + n * m_; g = lambda *z: np.stack([x.ravel() for x in z], 1)
            F = [g(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), g(o[:-1, :-1], o[:-1, 1:], o[1:, 1:], o[1:, :-1]), g(i[:-1, 0], o[:-1, 0], o[1:, 0], i[1:, 0]), g(i[:-1, -1], i[1:, -1], o[1:, -1], o[:-1, -1]), g(i[-1, :-1], o[-1, :-1], o[-1, 1:], i[-1, 1:])]; m = Mesh(np.concatenate([P.reshape(-1, 3), O.reshape(-1, 3)]).astype(np.float32), np.concatenate(F)); mid = np.repeat(c, m_, 0)
            if np.einsum('ij,ij->i', m.n[:n * m_], P.reshape(-1, 3) - A(0, 0, 0) * mid - np.column_stack([np.zeros(n * m_), P.reshape(-1, 3)[:, 1], np.zeros(n * m_)])).mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
            coat(m, seed + k); m.rgb *= np.r_[np.ones(n * m_), np.full(n * m_, .25)][:, None]; e = np.tile((1 - np.abs(U)) * w, n); e = np.r_[e, np.full(n * m_, 9.)]
            if edge: roll(m, e, .0050, edge)
            else: m.paint(INK, .8 * smooth(np.abs(e - .0036), .0012, .0004))
            return hold(m, bone)
        out.append(f)
    return out
def legging(s, n, coat, y0=.545, y1=.150, turns=10, tie=None, seed=60): return tk.wraps(B, s, n, coat, y0, y1, turns, .004, seed + s, tie)
def feet(coat, sole, strap=None, bare=False, claws=None, big=1.08): return arm_set(lambda s, n: tk.foot_(s, n, coat, sole, strap, bare, claws, big=big))

def trimmed(job, keep):
    """Only the part of a piece where `keep(points)` holds."""
    def f():
        m = job(); ok = keep(m.v); q = m.q[ok[m.q].all(1)]; ids, inv = np.unique(q, return_inverse=True); o = Mesh(m.v[ids], inv.reshape(-1, 4).astype(np.int64)); o._n = m.n[ids]; o.rgb, o.orm, o.w = m.rgb[ids], m.orm[ids], {k: w[ids] for k, w in m.w.items()}
        if hasattr(m, 'fine'): o.fine = m.fine
        return o
    return f
def seat(coat):
    """The cloth between both legs of the trousers."""
    S_ = Sec([(1.22, .140, .140, .110, .108), (1.12, .158, .158, .122, .134), (1.05, .150, .150, .112, .130), (1.00, .110, .110, .070, .096), (.965, .060, .060, .030, .056), (.955, .010, .010, .008, .010)], 0, 1, 2.2); return [plate('hips', S_, (-180, 180), 1.20, .957, drawn(.005, 77, 1, .4, None, .002), 77, coat, None, 0, step=.0028)]
def fists(coat): return arm_set(lambda s, n: [tk.hand_(s, n, coat, wide=.96)])
# ---------------------------------------------------------------- the drawing and the baking
POSE = {'view': [.10, .03], 'pose': {'hips': [0, 6, 0], 'waist': [2, 0, 0], 'torso': [2, -4, 0], 'head': [-2, -4, 0], 'casco': [-2, -4, 0], 'armL': [6, 0, 22], 'elbowL': [-20, 0, -8], 'handL': [0, 0, 0], 'armR': [4, 0, -22], 'elbowR': [-20, 0, 8], 'handR': [0, 0, 0], 'hipL': [-4, 16, 10], 'kneeL': [6, 0, 0], 'ankleL': [0, 0, -9], 'hipR': [-2, -18, -9], 'kneeR': [6, 0, 0], 'ankleR': [0, 0, 8]}, 'weapon': {}, 'light': {'soft': True, 'shade': [.44, .42, .52], 'lit': [1.46, 1.42, 1.36], 'rim': '#4a4a66', 'ink': '#0c0708'}}
def lay(m):
    m.w = {('head' if k == 'casco' else k): v for k, v in m.w.items()} if 'casco' in m.w else m.w; o = R.lay(m); return o
def measure_(parts):
    """The arms, against the table of docs/proporciones-humanas.md. A short arm stops the baking."""
    tall = 1.846; want = dict(elbow=.688, wrist=.532, fingers=.434); got = dict(elbow=STAND['elbowL'][1] / tall, wrist=STAND['handL'][1] / tall, fingers=(STAND['handL'][1] - .178) / tall); bad = [k for k in want if got[k] - want[k] > .014]
    print('ARMS', ', '.join(f'{k} {got[k] * 100:.1f} % (canon {want[k] * 100:.1f})' for k in want), 'SHORT ' + ' '.join(bad) if bad else 'ok', flush=True)
    if bad: raise SystemExit('The arms are short. See docs/proporciones-humanas.md')
def finish(name, groups, conf=None):
    """LOOK=<folder> draws the clay (one, body, near); without it, the body is saved."""
    out = sys.argv[sys.argv.index('--') + 1]; view = os.environ.get('LOOK'); clock = time.time(); conf = {**POSE, **(conf or {})}; pick = os.environ.get('PICK', '').split(); jobs = []; which = []
    for k, f in groups.items():
        if k[-1] == '*' and not view or pick and k.strip('*') not in pick: continue
        for j in f(): jobs.append(j if callable(j) else (lambda j=j: j)); which.append(k)
    parts = crew(*jobs)
    for m in parts:                                           # the shoulder guards of tropa_kit.py hang from `pad`
        for k in list(m.w):
            if k[:3] == 'pad': w = m.w.pop(k); m.w['torso'] = m.w.get('torso', 0) + w * .44; m.w['arm' + k[3:]] = m.w.get('arm' + k[3:], 0) + w * .56
            elif k == 'pelo': m.w['casco'] = m.w.get('casco', 0) + m.w.pop(k)
        if 'casco' in m.w and 'head' in m.w: m.w['casco'] = m.w['casco'] + m.w.pop('head')
    parts = [long_arms(m) for m in parts]; measure_(parts); fine = np.array([getattr(m, 'fine', 1.) for m in parts]); print('PANEL', name, len(parts), sum(len(m.v) for m in parts), round(time.time() - clock), flush=True)
    if view:
        ek.joints_of = lambda: dict(STAND); ek.HOLD.clear(); ek.HANG.clear(); shiden.gloss = light_of(conf); see = os.environ.get('ONLY', 'one near').split(); tag = f'{view}/{name}'
        if 'one' in see: sheet(tag + '-one.png', join(*posed(parts, conf)), (tuple(conf['view']),), (0, conf.get('mid', 1.0), 0), conf.get('span', 1.64), (1000, 1300))
        if 'body' in see: sheet(tag + '-body.png', join(*parts), ((0, .03), (.75, .04), (1.57, .04), (3.14, .06)), (0, 1.0, 0), 1.10, (2200, 1050))
        if 'near' in see: sheet(tag + '-near.png', join(*[m for m in parts if m.v[:, 1].max() > 1.30]), ((0, .02), (.70, .05), (3.14, .05)), (0, 1.58, .02), .80, (2100, 700))
    else:
        many = ['casco' in m.w for m in parts]; laid = [lay(m) for m in parts]
        for m, h in zip(laid, many):
            if h: m.w['casco'] = m.w.pop('head')
        cast(out, name, join(*laid), {k: at(*v) for k, v in REST.items()}, tris=int(os.environ.get('TRIS', 90000)), size=int(os.environ.get('PAGE', 2560)), reach=.008, dark=.12, apart=True, flat=1.38, shade=True, fine=fine, rough=True)
    print('TRIANGLES done', name, round(time.time() - clock), flush=True)
