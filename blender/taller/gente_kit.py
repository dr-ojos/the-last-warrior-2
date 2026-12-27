"""The workshop of the townsfolk and the smiths (gente.py). It takes the bodies and the clothes of tropa_kit.py and adds what a
person needs: a painted face, combed hair, open hands and clothes of peace.

Everyone is modelled and saved standing with the arms down, so the game moves them with a light skeleton of its own
(src/gente-body.ts). JOINTS must match what that file expects.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tropa_kit as tk, anatomy, human
from tropa_kit import *
from tropa import robe_top, sleeve, hat_, weave, WIDE, SLACK, BAGGY, STRAW, BRASS, both_, feet, straws, straw_

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'salida', 'gente'))
# ---------------------------------------------------------------- the face
# The paintings look straight ahead. One hundredth of the painting measures PER on the head, with the chin at CHIN.
PER, CHIN = .0024, 1.600
BOX = (-.066, .066, 1.590, 1.812)                            # what the picture of a face covers on the head: x, x, y, y. As in src/gente-body.ts
HEAD = [(1.806, .006, .006, .006, .006), (1.800, .026, .026, .028, .034), (1.786, .042, .042, .046, .060), (1.765, .0535, .0535, .061, .077), (1.735, .0600, .0600, .0705, .085), (1.709, .0612, .0612, .0745, .083), (1.685, .0600, .0600, .0765, .076), (1.661, .0560, .0560, .0775, .064), (1.646, .0510, .0510, .0775, .056), (1.632, .0425, .0425, .0765, .049), (1.618, .0310, .0310, .0735, .042), (1.606, .0185, .0185, .0690, .036), (1.599, .007, .007, .064, .030)]
tk.HEAD_ROWS = HEAD
NAPE = [(1.661, .056, .056, .0775, .073), (1.646, .053, .053, .0775, .071), (1.632, .051, .051, .0765, .070), (1.618, .050, .050, .0735, .070), (1.600, .049, .049, .070, .070)]   # where the hair goes on down the neck
BIG, ROOT_OF_HEAD = 1.075, (0, 1.600, -.010)                 # the finished head grows a little from the neck
_faces = {}
def painting(name):
    if name not in _faces:
        im = bpy.data.images.load(f'{ROOT}/{name}-cara.webp'); im.colorspace_settings.name = 'sRGB'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); _faces[name] = a.reshape(h, w, 4)[..., :3].copy()
    return _faces[name]
def linear(c): c = np.clip(c, 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def face_(name, coat, w=1.0, jaw=1.0, nose=1.0):
    """The head: brow, cheeks, nose and lips under the painting. The game draws the painting itself on what is painted here as skin (.25)."""
    def f():
        c = Clay((-.075, 1.52, -.10), (.075, 1.815, .115), .00115).add(form([(y, o * w, i * w, a, b) for y, o, i, a, b in HEAD], 0, 1, 1.95), k=0)
        c.add(limb([(0, 1.612, -.036), (0, 1.660, -.018)], [.030, .040]), k=.012)   # the neck itself belongs to the trunk: see trunk()
        for s in (1, -1): c.cut(ball((s * .0310, 1.7000, .0890), (.021, .0085, .0130), tilt(s * .12)), k=.012); c.add(ball((s * .034, 1.672, .046), (.014, .016, .014), tilt(s * .5)), k=.018)
        c.add(limb([(0, 1.704, .0730), (0, 1.684, .0790), (0, 1.6650, .0870 * (.97 + .03 * nose)), (0, 1.6590, .0830)], [.0042, .0046, .0056 * nose, .0044]), k=.008); c.add(ball((0, 1.6350, .0745), (.016, .0052, .0085)), k=.006); c.add(ball((0, 1.609, .0670), (.0120, .009, .010)), k=.010)
        for s in (1, -1):   # ears
            c.add(ball((s * .0625 * w, 1.684, -.006), (.0065, .0235, .0145), tilt(s * -.16)), k=.004); c.cut(ball((s * .0700 * w, 1.687, -.003), (.0050, .0145, .0075), tilt(s * -.16)), k=.003)
        m = coat(c.skin().relax(1), 101); x, y, z = m.v.T; ear = np.abs(x) > .0585 * w; b = m.bumps(5); m.paint(INK, .75 * ear * smooth(-b, .0004, .0012))
        a = painting(name); h, k, _ = a.shape; on = smooth(m.n[:, 2], .12, .30) * smooth(z, .010, .022) * smooth(y, 1.592, 1.598) * (1 - ear)
        i = np.clip(((x - BOX[0]) / (BOX[1] - BOX[0]) * k).astype(int), 0, k - 1); j = np.clip(((y - BOX[2]) / (BOX[3] - BOX[2]) * h).astype(int), 0, h - 1); m.rgb = lerp(m.rgb, linear(a[j, i]), on[:, None]).astype(np.float32)
        m.rgb *= lerp(.62, 1, np.maximum(smooth(y, 1.592, 1.604), smooth(z, .058, .066)))[:, None]   # the neck, in the shade of the chin
        m.finish(rough=.7, metal=.25); return blend(m, [(1.600, 'head'), (1.560, 'torso')])
    return [f]

# ---------------------------------------------------------------- cloth
def skirt(*a, after=None, **k): return tk.skirt(*a, after=after or (lambda m: None), **k)     # without the curls that the demons wear on their hems
def across(m):
    """How far each point of a cut cloth is from its middle, along the cloth. The width changes from the shoulder to the hem, and a print must not stretch with it."""
    u, v = m.uv.T; p = m.v; bins = np.clip((v * 24).astype(int), 0, 23); ends = p[(u < .02) & (np.abs(v - .7) < .1)], p[(u > .98) & (np.abs(v - .7) < .1)]; loop = len(ends[0]) and len(ends[1]) and np.linalg.norm(ends[0].mean(0) - ends[1].mean(0)) < .03; g = np.full(24, np.nan)
    for i in range(24):
        q = p[bins == i]
        if len(q) > 8: g[i] = (np.ptp(q[:, 0]) + np.ptp(q[:, 2])) * (np.pi / 2 if loop else .85)
    ok = ~np.isnan(g); g = np.interp(np.arange(24), np.arange(24)[ok], g[ok]); return (u - .5) * np.interp(v * 24 - .5, np.arange(24), g)
def tuck(m):
    """The arm keeps under its sleeve."""
    m.push(-.022 * smooth(m.v[:, 1], EL + .02, EL + .07))
def cloak(B, coat, y=1.590, hem=.62, a=(96, 264), seed=160, pleats=5, flare=.16, depth=.14, points=7, trim=0, edge=None, after=None):
    """A cape over the back that swings on its own joint."""
    C = Sec([(1.62, .120, .120, .06, .070), (1.56, .185 * B.w, .185 * B.w, .10, .105 * B.w), (1.45, .200 * B.w, .200 * B.w, .12, .125 * B.w), (1.2, .215 * B.w, .215 * B.w, .13, .150 * B.w), (.5, .25 * B.w, .25 * B.w, .15, .20)], 0, 1, 2.2)
    def w(m): k = smooth(m.v[:, 1], y - .04, y - .30); return weigh(m, torso=1 - k, capa=k)
    return [skirt(B, a, y, torn(points, hem, depth, seed), coat, .012, flare, pleats, .016, seed, sec=C, bone=w, trim=trim, edge=edge, after=after)]
def sleeve(B, s, n, coat, wide=.030, y=1.33, seed=31, torn_=False, edge=None, drop=0.0, after=None):
    """A sleeve of a kimono, close at the shoulder. The folds start under the armpit and at the elbow."""
    x = s * SX; k = B.limbs; R = [(1.632, .001, .001, .001, .001), (1.629, .012, .046, .020, .020), (1.618, .030 * k, .062, .038 * k, .038 * k), (1.600, .046 * k, .064, .052 * k, .052 * k), (1.565, .056 * k, .060, .062 * k, .062 * k), (1.48, .056 * k + wide * .15, .050, .062 * k + wide * .15, .064 * k + wide * .25), (1.36, .050 * k + wide * .45, .046, .058 * k + wide * .30, .064 * k + wide * .75 + drop * .4), (y - .02, .046 * k + wide * .8, .046, .056 * k + wide * .45, .062 * k + wide * 1.2 + drop)]; S = Sec(R, x, s)
    def aft(m):
        u, v = m.uv.T; damask(m, across(m), m.v[:, 1], m.face * smooth(v, .16, .30), .6); g = np.sin(u * 32 + 5 * v + 1.5 * np.sin(v * 9 + seed)) * smooth(v, .25, .7) + .8 * np.sin(v * 26 + 2.2 * np.sin(u * 6.28 + seed)) * smooth(np.abs(v - .42), .26, .05); m.push(.0024 * g * m.face); m.rgb *= (1 + .24 * g)[:, None]; m.paint(INK, .55 * m.face * smooth(g, -.80, -1.05))
        if after: after(m)
    return [lambda: lame(lambda m: blend(m, [(EL + .045, 'arm' + n), (EL - .060, 'elbow' + n)]), S, (-180, 180), 1.6318, torn(7, y, .030, seed + 5) if torn_ else y, lambda u, v: (.004 + .005 * np.sin(u * 38 + 3 * v) * v) * np.clip(v * 16, -.6, 1), th=.004, trim=.010 if edge else 0, edge=edge, sides='b', coat=coat, seed=seed, after=aft, step=.0018, shade_=False)]
def band(B, pts, coat, w=.028, lift=.040, bone='torso', seed=64, thick=.0045):
    """A flat strap that lies on the trunk along some (angle, height) points."""
    p = np.asarray(spline(np.asarray([B.T.at(np.array(rad(a)), np.array(y), lift) for a, y in pts], float), 60)); c = A(0, 0, -.01); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = (p - c) * A(1, 0, 1); up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-6); h = smooth(p[:, 1], 1.53, 1.60)[:, None]; up = up * (1 - h) + A(0, 1, 0) * h; up -= T * (up * T).sum(1, keepdims=True); up /= np.linalg.norm(up, axis=1, keepdims=True); side = np.cross(T, up); k = 14; t = np.arange(k) / k * 2 * np.pi; f = lambda q, e: np.sign(q) * np.abs(q) ** e
    rows = [q + np.outer(f(np.cos(t), .35) * w / 2, x) + np.outer(f(np.sin(t), .6) * thick, y) for q, x, y in zip(p, side, up)]
    def job(): m = loft(rows, 1); coat(m, seed); e = np.abs(np.tile(f(np.cos(t), .35), len(rows))); m.paint(INK, .6 * smooth(np.abs(e - .82), .07, .02)); return hold(m, bone)
    return job
KNEE = .560                                                  # the thigh and the shin of anatomy.py. The demons have the knee higher
def leg_y(y): return np.where(y < 1.12, np.interp(y, [0, AN, .44, KN, .80, 1.12], [0, AN, .385, KNEE, .752, 1.12]), y)
def settle(m, B):
    """The last touch of the figure: the shoulders fall from the neck, the trunk takes its width and the knee its height. It bends body and clothes alike, so nothing comes apart."""
    if set(m.w) <= {'arma'} or getattr(m, 'final', False): return m
    trunk = 'hips' in m.w and 'torso' in m.w
    if 'head' in m.w and trunk: m.w['torso'] = m.w.get('torso', 0) + m.w.pop('head')   # the trapezius belongs to the back: with the head it would climb to the ears
    shape = B.shape; v = m.v.copy(); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); tot = np.maximum(sum(m.w.values()), 1e-6); arm = sum((w for k, w in m.w.items() if k[:-1] in OF_ARM), np.zeros(len(v))) / tot; hair_w = sum((w for k, w in m.w.items() if k in ('head', 'pelo')), np.zeros(len(v))) / tot; s = np.sign(x); u = np.abs(x) - SX
    v[:, 1] -= arm * (DROP + .55 * np.maximum(u, -.012) * smooth(y, 1.46, 1.58)); v[:, 0] += arm * s * (shape['ax'] - SX)
    t = (1 - arm) * (1 - hair_w); v[:, 1] -= t * np.interp(np.abs(x), [.03, .08, .13, .165, .20], [.062, .064, .070, .084, .098]) * shape['slope'] * smooth(y, 1.40, 1.58); v[:, 1] -= t * shape['collar'] * smooth(np.abs(x), .025, .045) * smooth(np.abs(x), .15, .09) * smooth(y, 1.50, 1.60); v[:, 1] += hair_w * NECK;
    if getattr(m, 'uv', None) is not None: k = 1 - .15 * arm * smooth(y, 1.38, 1.50); v[:, 0] = s * shape['ax'] * arm + (v[:, 0] - s * shape['ax'] * arm) * k; v[:, 2] *= k; v[:, 1] -= arm * .020 * smooth(y, 1.50, 1.61)      # a sleeve is not puffed at the shoulder
    v[:, 1] -= shape['fall'] * (arm * smooth(y, tk.ELBOW, 1.55) + t * smooth(np.abs(x), .05, .13) * smooth(y, 1.40, 1.56))
    lean = np.interp(y, POSE_AT, POSE_FRONT) * smooth(z, -.05, .03) + np.interp(y, POSE_AT, POSE_BACK) * smooth(z, .03, -.05); v[:, 2] += t * lerp(lean, -.010 * smooth(y, 1.40, 1.50), smooth(np.abs(x), .09, .17)) - arm * .010
    w_ = np.interp(y, LEVELS, shape['wide']); v[:, 0] *= 1 + t * (w_ - 1); v[:, 2] *= 1 + t * (np.interp(y, LEVELS, shape['deep']) - 1)
    if shape['bust']: v[:, 2] += t * shape['bust'] * np.exp(-((y - 1.445) / .058) ** 2) * np.exp(-((np.abs(x) - .058) / .062) ** 2) * smooth(z, .02, .07)
    # The thigh and the calf have a belly each, and the knee and the ankle are thin. Only what covers one leg: a skirt goes round both.
    one = [k for k in m.w if k[:-1] in ('hip', 'knee', 'ankle')]
    if one and len({k[-1] for k in one}) == 1:
        c = (1 if one[0][-1] == 'L' else -1) * HX; g = sum((m.w[k] for k in one), np.zeros(len(v))) / tot; f = np.interp(y, LEG_AT, shape['leg']); full = 1 + g * (f - 1); v[:, 0] = c + (v[:, 0] - c) * full; v[:, 2] = v[:, 2] * full + g * (-.016 * np.exp(-((y - .47) / .10) ** 2) + .010 * np.exp(-((y - .86) / .14) ** 2)); v[:, 0] += g * np.sign(c) * .008 * np.exp(-((y - .47) / .11) ** 2)
    v[:, 1] += t * (leg_y(y) - y)
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
def spread(m, B, a=.20):
    """The arms a little apart from the body, to judge a drawing of the clay."""
    f = sum((w for k, w in m.w.items() if k[:-1] in OF_ARM), np.zeros(len(m.v))) / np.maximum(sum(m.w.values()), 1e-6)
    if not np.any(f > 0): return m
    v = m.v.copy()
    for s, n in ((1, 'L'), (-1, 'R')):
        g = sum((w for k, w in m.w.items() if k[:-1] in OF_ARM and k[-1] == n), np.zeros(len(v))) / np.maximum(sum(m.w.values()), 1e-6); x, y = v[:, 0] - s * B.shape['ax'], v[:, 1] - (SY - DROP - B.shape['fall']); q = s * a * g; v[:, 0] += x * np.cos(q) - y * np.sin(q) - x; v[:, 1] += x * np.sin(q) + y * np.cos(q) - y
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
def check(parts, B, clothed=True):
    J = joints(); wrong = anatomy.measure(parts, B.sex, CROWN, CHIN_AT, .1224 * BIG, J, clothed, B.shape.get('wrapped', False))
    if wrong:
        print('ANATOMY wrong:', '; '.join(wrong), flush=True)
        if not os.environ.get('LOOK'): raise SystemExit('Fix the body before baking it. See docs/proporciones-humanas.md')

# ---------------------------------------------------------------- hair
def combed(colour, light=1.9, shine=.5):
    """Hair drawn on a cap: fine strokes that go back from the forehead and a broken band of light."""
    T = tones(colour, .30, light)
    def f(m, seed=0, tone=0.0): ramp(m, .46 + tone + .16 * m.n[:, 1], T); return m.finish(rough=.7, metal=.1)
    def after(m):
        u, v = m.uv.T; q = .5 * np.sin(u * 190 + 3 * np.sin(v * 5 + u * 9)) + .3 * np.sin(u * 431 + 2 * np.sin(v * 7)); m.rgb *= (1 + .34 * q)[:, None]; m.push(.0009 * q * m.face); m.paint(INK, .55 * m.face * smooth(q, -.42, -.62)); band = smooth(np.abs(v - .34 - .05 * q), .10, .05) * smooth(m.n[:, 1] + .4 * m.n[:, 2], .1, .5)
        m.rgb = lerp(m.rgb, np.clip(T[3] * 1.2 + .01, 0, 1), (shine * band)[:, None]).astype(np.float32)
    f.after = after; return f
def pate(coat, front=1.773, temple=1.700, ear=1.668, nape=1.625, lift=.0050, seed=129, w=1.0):
    """What covers the skull. `front` is the hairline on the forehead, and it falls by the temples to the ears and the nape."""
    F = Sec([(y, o * w, i * w, a, b) for y, o, i, a, b in HEAD if y > 1.67] + NAPE, 0, 1, 1.95); L = [(0, front), (.085, front - .002), (.130, front - .012), (.158, temple + .018), (.182, temple - .010), (.205, ear), (.235, ear + .030), (.275, ear + .028), (.300, nape + .012), (.36, nape), (.5, nape - .008)]; L = L + [(1 - u, y) for u, y in L[-2::-1]]
    return [lambda: lame('head', F, (0, 360), 1.8045, L, lambda u, v: lift * np.clip(.55 + 1.2 * v, 0, 1) * np.clip((1 - v) * 7 + .30, 0, 1) + .0035 * (np.abs(u - .5) < .3), trim=0, coat=coat, seed=seed, after=coat.after, step=.0018, shade_=False), lambda: coat(Clay((-.04, 1.79, -.05), (.04, 1.82, .05), .0016).add(ball((0, 1.7985, -.004), (.030, .0105, .034)), k=0).skin(), seed).bone('head')]
def tuft(coat, path, w, seed, bone='pelo', thick=.40, sway_=.9, n=34):
    """A lock along a drawn path, that swings more towards the point."""
    def f():
        m = spike(lambda q: q, path, [w * .50, w, w * .95, w * .60, .0006], [w * thick * .6, w * thick, w * thick * .8, w * thick * .45, .0005], face=(0, .25, 1) if path[0][2] > -.02 else (0, .25, -1), coat=coat, seed=seed, n=n); t = np.repeat(np.linspace(0, 1, n), len(m.v) // n); k = smooth(t, .10, .95) * sway_; return weigh(m, **{'head': 1 - k, bone: k})
    return f
def fringe(coat, tufts, w=.015, seed=140):
    """Locks on the forehead. Each one is (x at the root, x at the point, height of the point, width)."""
    out = []
    for i, (x0, x1, y1, k) in enumerate(tufts):
        z = lambda x, y, o: float(np.interp(y, [1.63, 1.66, 1.70, 1.74, 1.77, 1.80], [.078, .080, .079, .073, .060, .030])) * math.sqrt(max(.05, 1 - (x / .072) ** 2)) + o
        ys = [1.796, 1.782, 1.755, lerp(1.755, y1, .55), y1]; xs = [x0 * .7, x0, lerp(x0, x1, .35), lerp(x0, x1, .8), x1]; out.append(tuft(coat, [(x, y, z(x, y, o)) for x, y, o in zip(xs, ys, (.004, .010, .014, .013, .006))], w * k, seed + i, sway_=.35, thick=.34))
    return out
def knot(coat, at, r, seed=150, bone='head', turns=9):
    """A bun of twisted hair."""
    def f():
        m = Clay(A(at) - A(r) * 1.25, A(at) + A(r) * 1.25, .0014).add(ball(at, r), k=0).skin(); coat(m, seed); p = m.v - A(at); a = np.arctan2(p[:, 0], p[:, 1]); q = np.sin(a * 3 + np.linalg.norm(p / A(r), axis=1) * 2 + p[:, 2] / r[2] * turns); m.push(.0022 * q); m.rgb *= (1 + .35 * q)[:, None]; m.paint(INK, .8 * smooth(q, -.72, -.94)); return m.bone(bone)
    return f
def pin(a, b, coat, r=.0028, bead=None, seed=155):
    out = [tube([a, b], [r, r * .8], coat, 'head', seed, 14, 10)]
    if bead: out.append(lambda: bead(Clay(A(b) - .016, A(b) + .016, .0011).add(ball(b, (.0095, .0095, .0095)), k=0).skin(), seed).bone('head'))
    return out
def blossom(at, r, colour, core=BRASS, seed=157, facing=(0, .2, -1)):
    """A silk flower with five petals."""
    z = A(facing) / np.linalg.norm(A(facing)); x = np.cross(A(0, 1, .01), z); x /= np.linalg.norm(x); y = np.cross(z, x); out = [lambda: lacquer(core, 1)(Clay(A(at) - r * .5, A(at) + r * .5, r * .06).add(ball(tuple(A(at) + z * r * .16), (r * .22,) * 3), k=0).skin(), seed).bone('head')]
    for i in range(5): t = i * 1.2566 + .3; d = x * math.cos(t) + y * math.sin(t); out.append(lambda d=d, i=i: spike('head', [tuple(A(at) + d * r * .12), tuple(A(at) + d * r * .6 + z * r * .10), tuple(A(at) + d * r + z * r * .22)], [r * .20, r * .46, r * .22], [r * .06, r * .08, r * .05], tuple(z), cloth(colour, .3), seed + i, n=16))
    return out

# ---------------------------------------------------------------- bodies
DROP, HAND, NECK = .066, 1.10, .016                                    # how far the shoulder falls, the size of the hand against that of the demons and how much the head rises, so that the neck is seen
CHIN_AT = 1.600 + NECK
CROWN = CHIN_AT + .206 * 1.075
LIVE = None
LEG_AT = [.10, .18, .30, .47, .63, .74, .90, 1.05]              # ankle, shin, calf, knee and thigh, before the knee goes to its place
# The neck of the sheets leans ahead: seen from the side, the breast starts far back at the pit of the neck and the back is round. Metres that the front and the back move, by height before settling.
POSE_AT = [1.36, 1.42, 1.47, 1.51, 1.55, 1.58, 1.62, 1.66]
POSE_FRONT = [0, -.004, -.014, -.022, -.029, -.031, -.030, -.026]
POSE_BACK = [0, -.003, -.008, -.018, -.034, -.044, -.040, -.030]
LEVELS = [.70, 1.00, 1.08, 1.235, 1.34, 1.45, 1.58, 1.65]    # heights of the trunk whose width each figure sets
SHAPES = dict(hombre=dict(ax=.143, wide=[1, 1, .98, .94, .92, .90, .88, 1], deep=[1, 1, 1, .98, 1, 1, .98, 1], bust=0, collar=0, fall=0, slope=1.0, leg=[1, .90, .98, 1.16, 1.00, 1.04, 1.12, 1.06]),
              mujer=dict(ax=.112, wide=[1, 1.10, 1.06, .82, .82, .80, .74, 1], deep=[1, 1.04, 1.02, .88, .92, .94, .94, 1], bust=.016, collar=.010, fall=.022, slope=1.08, leg=[.92, .82, .92, 1.12, .92, 1.02, 1.14, 1.04]))
def folk(big=1.0, belly=1.0, limbs=None, sex='hombre', **shape):
    """The build of a civilian, with the proportions of anatomy.py."""
    global LIVE
    B = Build(big, belly, limbs); B.sex = sex; B.shape = {**SHAPES[sex], **shape}; h = anatomy.heights(CROWN); tk.ELBOW, tk.WRIST = h['elbow'] + DROP, h['wrist'] + DROP; LIVE = B; return B
def live(): return LIVE

# ---------------------------------------------------------------- the trunk with its neck, after the anatomy sheets of the user
# Heights count from the chin in heads (A), everything else in metres on the finished body. Column: (height, half width, front, back).
NECKS = dict(
    hombre=dict(column=[(.35, .040, .002, -.068), (.12, .049, .020, -.071), (0, .0500, .022, -.078), (-.16, .0505, .015, -.088), (-.27, .054, .008, -.100), (-.375, .062, .009, -.110), (-.48, .070, .014, -.116)],
        trapezius=[(.020, .20, -.052, .018), (.037, -.12, -.062, .020), (.070, -.24, -.062, .024), (.112, -.32, -.048, .026), (.145, -.39, -.030, .022)],
        mastoid=[(.042, .20, -.020, .0100), (.037, 0, .000, .0118), (.025, -.20, .0055, .0100), (.012, -.37, .006, .0064)],
        clavicle=[(.012, -.400, .005, .0060), (.045, -.385, .011, .0055), (.085, -.350, .000, .0060), (.128, -.320, -.026, .0065)], larynx=.0085),
    mujer=dict(column=[(.35, .034, 0, -.066), (.12, .038, .016, -.068), (0, .0385, .019, -.073), (-.16, .0380, .012, -.082), (-.27, .0395, .005, -.093), (-.375, .044, .005, -.103), (-.48, .052, .011, -.110)],
        trapezius=[(.014, .10, -.054, .012), (.022, -.18, -.064, .014), (.044, -.37, -.064, .017), (.076, -.475, -.050, .018), (.106, -.52, -.032, .018)],
        mastoid=[(.034, .20, -.020, .0072), (.029, 0, .001, .0086), (.019, -.20, .0042, .0074), (.009, -.38, .003, .0048)],
        clavicle=[(.010, -.415, .001, .0046), (.034, -.412, .006, .0042), (.066, -.428, -.003, .0046), (.098, -.462, -.026, .0050)], larynx=0))
# How the real body of human.py takes the proportions of the sheets: heights from its own to ours (heads under the chin), widths, depths and how far ahead each height goes.
REAL = dict(
    hombre=dict(y=[1.10, 1.30, 1.451, 1.510, 1.575, 1.72], to=[-2.24, -1.22, -.60, -.385, 0, .58], wide=[.68, .68, .70, .80, .85, .85], ahead=[.030, .030, .020, .003, 0, 0], face=.175, deep=.845),
    mujer=dict(y=[1.10, 1.28, 1.447, 1.522, 1.590, 1.72], to=[-2.24, -1.33, -.66, -.40, 0, .52], wide=[.70, .70, .69, .76, .82, .86], ahead=[.020, .020, .012, .003, 0, 0], face=.175, deep=.86))
def real(B, lo, hi, vox):
    """Neck, shoulders and upper back of a real person, as a distance over a block of clay."""
    v, q = human.body(B.sex); R = REAL[B.sex]; H = CROWN - CHIN_AT; f = lambda k: np.interp(v[:, 1], R['y'], R[k]); fat = B.shape['ax'] / SHAPES[B.sex]['ax']
    fat = 1 + (fat - 1) * smooth(v[:, 1], R['y'][3], R['y'][2]); p = np.stack([v[:, 0] * f('wide') * fat, CHIN_AT + f('to') * H, .094 + (v[:, 2] - R['face']) * R['deep'] + f('ahead')], 1).astype(np.float32); p[v[:, 1] < R['y'][0], 1] -= (R['y'][0] - v[v[:, 1] < R['y'][0], 1]).astype(np.float32); e = (CHIN_AT - p[:, 1]) / H; p[:, 2] -= (.013 * smooth(e, .05, .36) * smooth(e, 1.0, .5) * smooth(p[:, 2], -.03, -.07)).astype(np.float32)   # the nape leans a little more, as in the sheets
    n = np.ceil((hi - lo) / vox).astype(int) + 1; d = np.full(n, 1., np.float32); g = vdb.FloatGrid.createLevelSetFromPolygons((p - lo).astype(np.float32), quads=q.astype(np.uint32), transform=vdb.createLinearTransform(vox), halfWidth=14); g.copyToArray(d); return d
def column(rows):
    """The neck itself: a leaning tube of oval sections."""
    r = A(sorted(rows)); lo = (-.09, r[0, 0], -.14); hi = (.09, r[-1, 0], .05)
    def f(x, y, z):
        g = lambda i: np.interp(y, r[:, 0], r[:, i]).astype(np.float32); w, a, b = g(1), g(2), g(3); c, d = (a + b) / 2, (a - b) / 2; q = (np.abs(x / w) ** 2.2 + np.abs((z - c) / d) ** 2.2) ** (1 / 2.2); return np.maximum((q - 1) * np.minimum(w, d), np.maximum(y - r[-1, 0], r[0, 0] - y))
    return Shape(f, A(lo), A(hi))
def unsettle(v, B):
    """Where each point of the finished trunk was before settle(), to paint it with the drawings of the old frame."""
    q = v.copy()
    for _ in range(14): m = Mesh(q.astype(np.float32), None); m.w = {'torso': np.ones(len(v)), 'hips': np.zeros(len(v))}; q = q + (v - settle(m, B).v)
    return q.astype(np.float32)
def trunk(B, coat, skin=None, after=None, muscle=1.0, plain=False, seed=3, cover=0):
    """Trunk and neck in one piece of clay. The neck leans ahead over a round back, the trapezius falls to the shoulders, and the two mastoids go from behind the ears to the pit between the collarbones.
    `plain`: it goes under clothes, that must cover the shoulders. `cover`: the side (1 or -1) that a robe covers."""
    W = B.w; N = NECKS[B.sex]; H = CROWN - CHIN_AT; at_ = lambda q: [(x, CHIN_AT + y * H, z) for x, y, z, _ in q]; far = lambda q, s: [(s * x, y, z) for x, y, z in at_(q)]; rad_ = lambda q: [r for *_, r in q]
    def f():
        c = Clay((-.25 * W, .97, -.20 * W), (.25 * W, 1.62, .21 * W), .0024).add(form([r for r in B.T.rows if r[0] < 1.55], 0, 1, 2.25), k=0); u = lambda *v: (v[0] * W, v[1], v[2] * W)
        if not plain: c.add(*[x for s in (1, -1) for x in [ball(u(s * .070, 1.498, .054), (.082 * W, .056, .050 * W), tilt(s * .28)), ball(u(s * .112, 1.405, -.020), (.046 * W, .140, .060 * W), tilt(s * -.13)), ball(u(s * .080, 1.470, -.058), (.062 * W, .070, .034 * W), tilt(s * .35)), limb([u(s * .026, 1.12, -.062), u(s * .027, 1.26, -.050), u(s * .032, 1.42, -.074)], [.020, .022, .026]), ball(u(s * .034, 1.315, .058), (.034, .070, .024)), ball(u(s * .030, 1.180, .052), (.032, .080, .022), tilt(s * .16))]], k=.016)
        old = trunk_w(c.skin().relax(1)); m = settle(old, B); c = Clay((-.25 * W, .95, -.24 * W), (.25 * W, CHIN_AT + .36 * H, .21 * W), .0022); t = vdb.createLinearTransform(c.vox); g = vdb.FloatGrid.createLevelSetFromPolygons((m.v - c.lo).astype(np.float32), quads=m.q.astype(np.uint32), transform=t, halfWidth=12); g.copyToArray(c.d)
        # the real neck goes over that trunk, without its head, its arms and its belly
        d = real(B, c.lo, c.lo + (c.n - 1) * c.vox, c.vox); d = d[:c.n[0], :c.n[1], :c.n[2]]; g = [(c.lo[i] + np.arange(c.n[i]) * c.vox).astype(np.float32) for i in range(3)]; X, Y, Z = g[0][:, None, None], g[1][None, :, None], g[2][None, None, :]
        d = np.maximum(d, (Y - CHIN_AT + .05 * H) * .80 + (Z - .015) * .60); r = np.maximum(np.abs(X) - B.shape['ax'] + .034, 0); e = np.maximum(Y - CHIN_AT + (N['clavicle'][-1][1] * -1 + .26) * H, 0); d = d + .22 * r + 1.6 * r * e; d = np.maximum(d, np.abs(X) - B.shape['ax'] - .034);   # the shoulder falls round into the arm
        if plain: slim = np.interp((Y - CHIN_AT) / H, [-1.1, -.50, -.40, -.28, -.15, 0], [.13, .082, .070, .058, .0510, .0495] if B.sex == 'hombre' else [.10, .072, .060, .048, .0415, .0400]).astype(np.float32); d = np.maximum(d + .014 * smooth(Y, CHIN_AT - .28 * H, CHIN_AT - .42 * H) * smooth(Z, -.02, -.06), (np.abs(X) - slim) * .92)      # clothes go over it
        elif cover: d = d + .034 * smooth(X * cover, .050, .088) * smooth(Y, CHIN_AT - .10 * H, CHIN_AT - .30 * H)
        d = np.maximum(d, CHIN_AT - 1.05 * H - Y); o = c.d; k = .030; t = np.clip(.5 + .5 * (o - d) / k, 0, 1); c.d = (o + (d - o) * t - k * t * (1 - t)).astype(np.float32)
        c.add(column([(CHIN_AT + y * H, w * .94, a - .002, b + .006) for y, w, a, b in N['column'] if y > -.2]), k=.012); keep = 3 if plain else 9
        w = B.shape['ax']; e = N['clavicle'][-1][1]       # the breast under the collarbones and the shoulder where the arm is born
        for s in (1, -1) if not plain else ():
            if s != cover: c.add(limb([(s * w * .40, CHIN_AT + (e - .30) * H, .010), (s * w * .72, CHIN_AT + (e - .24) * H, -.004), (s * w * 1.0, CHIN_AT + (e - .20) * H, -.018)], [.034, .038, .037]), k=.034); c.add(limb([(s * w * .50, CHIN_AT + (e - .28) * H, -.058), (s * w * .95, CHIN_AT + (e - .22) * H, -.034)], [.034, .036]), k=.034)
        for s in (1, -1): x, y, z = far(N['clavicle'], s)[1]; c.cut(ball((x * 1.05, y + .012, z - .006), (.026, .011, .013), tilt(s * -.15)), k=.014)
        for s in (1, -1): c.add(limb([(x, y - .002, z - .004) for x, y, z in far(N['clavicle'][:3], s)], [.0060, .0052, .0008] if B.sex == 'hombre' else [.0046, .0040, .0006]), k=.012); c.add(limb(far(N['mastoid'], s), rad_(N['mastoid'])), k=.006)
        c.cut(ball((0, CHIN_AT - .385 * H, N['column'][5][2] + .012), (.0095, .012, .011)), k=.010)
        if N['larynx']: c.add(ball((0, CHIN_AT - .13 * H, .013), (.009, .013, N['larynx'])), k=.010)
        m = c.skin().relax(1)
        if plain or cover: x, y, z = m.v.T; e = (y - CHIN_AT) / H; m.push(-(.013 if plain else .024) * smooth(np.abs(x) if plain else x * cover, .058, .085) * smooth(e, -1.3, -.8) - (.008 * smooth(e, -.36, -.50) * smooth(e, -1.3, -.8) * smooth(z, -.02, -.06) if plain else 0))
        q = Mesh(unsettle(m.v, B), m.q); was = q.v.copy(); q._n = m.n; coat(q, seed)
        if not plain and muscle:
            pale = np.clip(q.rgb.mean(0) * 1.9 + .02, 0, 1); q._n = m.n
            for s in (1, -1): brush(q, 'front', fit(CHEST, W), INK, .0025 * muscle, s); brush(q, 'back', fit(BACK, W), INK, .0025 * muscle, s); brush(q, 'front', fit(CHEST_LIGHT, W), pale, .0040, s, sink=0); brush(q, 'back', fit(BACK_LIGHT, W), pale, .0042, s, sink=0); brush(q, 'out', [[(.040, 1.440), (.020, 1.360), (.004, 1.270), (.016, 1.190)], [(-.030, 1.400), (-.022, 1.310), (-.026, 1.220)]], INK, .0024 * muscle, s)
            brush(q, 'front', [[(0, 1.378), (0, 1.250), (0, 1.120)]], INK, .0022); brush(q, 'back', [[(0, 1.50), (0, 1.40), (0, 1.20)]], INK, .0028)
        if after: after(q)
        x, y, z = m.v.T; e = (y - CHIN_AT) / H; neck = np.maximum(smooth(e, -.50, -.40) * smooth(np.abs(x), .088, .078), smooth(e, -.42, -.36)) if plain else smooth(e, -.62, -.50)
        if skin and plain: k = Mesh(m.v, m.q); k._n = m.n; skin(k, 101); q.rgb = lerp(q.rgb, k.rgb, neck[:, None]).astype(np.float32); q.orm = lerp(q.orm, k.orm, neck[:, None]).astype(np.float32)
        lines = [[(N['mastoid'][0][0] - .010, .06), (N['mastoid'][1][0] - .013, -.12), (N['mastoid'][2][0] - .009, -.27), (.006, -.385)], [(N['clavicle'][1][0] * .62, -.345), (N['clavicle'][1][0] * .50, -.27), (N['mastoid'][2][0] + .011, -.16)]]; k = Mesh(m.v, m.q); k._n = m.n; k.rgb = q.rgb; bare = neck > .5
        for s in (1, -1): brush(k, 'front', [[(x_, CHIN_AT + y_ * H) for x_, y_ in l] for l in lines], INK, .0017, s, sink=0)
        q.rgb = np.where(bare[:, None], k.rgb, q.rgb).astype(np.float32); b = m.bumps(6); q.paint(INK, .60 * neck * smooth(-b, .0009, .0024)); q.rgb *= lerp(1, .70, neck * smooth(e, -.16, -.02) * smooth(z, -.045, -.015))[:, None]   # the shade of the chin
        m.v = m.v + (q.v - was); m._n = None; m.rgb, m.orm = q.rgb, q.orm; m = blend(m, [(1.575, 'torso'), (1.43, 'torso'), (1.32, 'waist'), (1.21, 'hips')], q.v[:, 1]); k = smooth(e, -.22, .06)
        m.w = {j: w * (1 - k) for j, w in m.w.items()}; m.w['head'] = k; m.final = True; return m
    return [f]

def palm_(s, n, coat, seed=78, wide=1.0, glove=None):
    """An open hand at rest, with the fingers a little bent."""
    def f():
        x = s * SX; o = lambda a, y, z: (x - s * a * wide, WR + y, z * wide); c = Clay((x - .060 * wide, WR - .200, -.066 * wide), (x + .050 * wide, WR + .035, .080 * wide), .0013)
        c.add(ball(o(0, .006, 0), (.0215 * wide, .030, .0250 * wide)), k=.0); c.add(ball(o(.002, -.030, .006), (.0170 * wide, .034, .0330 * wide)), ball(o(.003, -.056, .004), (.0145 * wide, .026, .0370 * wide)), k=.014)
        c.add(limb([o(.004, -.010, .026), o(.010, -.036, .046), o(.016, -.066, .054), o(.021, -.090, .053)], [.0130 * wide, .0125 * wide, .0098 * wide, .0068 * wide]), k=.007)
        for i, (z, l) in enumerate(((.0290, .92), (.0100, 1.0), (-.0090, .95), (-.0265, .78))): e = 1 + .25 * i; c.add(limb([o(.002, -.066, z), o(.005 + .002 * e, -.066 - .038 * l, z * 1.02 + .002), o(.014 + .004 * e, -.066 - .070 * l, z * .98 + .003), o(.028 + .004 * e, -.066 - .094 * l, z * .94 + .003)], [.0104 * wide, .0098 * wide, .0088 * wide, .0062 * wide], n=22), k=.0022)
        m = coat(c.skin().relax(1), seed); b = m.bumps(5); m.paint(INK, .75 * smooth(-b, .0005, .0013))
        if glove: k = smooth(m.v[:, 1], WR - .078, WR - .074); m.rgb = lerp(m.rgb, hexes(glove) * (.7 + .5 * np.clip(m.n[:, 1:2], 0, 1)), k[:, None]).astype(np.float32); m.finish(metal=.05, mask=k)
        y, z = m.v[:, 1], m.v[:, 2]; k = smooth(y, WR - .060, WR - .076) * smooth(z, .0440 * wide, .0385 * wide); t = smooth(y, WR - .098, WR - .110) * k; return weigh(m, **{'hand' + n: 1 - k, 'curl' + n: k - t, 'tip' + n: t})   # the fingers close in the game
    return f
OF_ARM = ('arm', 'elbow', 'hand', 'curl', 'tip')
def long_arms(m):
    """The arm, the forearm and the hand take the lengths of anatomy.py. They were modelled on the frame of the demons."""
    f = sum((w for k, w in m.w.items() if k[:-1] in OF_ARM), np.zeros(len(m.v))) / np.maximum(sum(m.w.values()), 1e-6)
    if not np.any(f > 0): return m
    v = m.v.copy(); y = v[:, 1]; to = np.where(y > SY, y, np.where(y > WR, np.interp(y, [WR, EL, SY], [tk.WRIST, tk.ELBOW, SY]), tk.WRIST + (y - WR) * HAND)); v[:, 1] = y + f * (to - y)
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; o.uv = getattr(m, 'uv', None); return o

# ---------------------------------------------------------------- clothes of peace
NARROW = [(1.27, .118, .118, .092, .084), (1.17, .138, .138, .100, .108), (1.08, .162, .162, .110, .130), (.95, .164, .164, .116, .134), (.75, .150, .150, .112, .120), (.50, .138, .138, .108, .112), (.25, .134, .134, .112, .114), (.08, .142, .142, .124, .126)]
def narrow(B, k=1.0): return Sec([(y, *(v * B.w * k for v in r)) for y, *r in NARROW], p=2.2)
def step_(m, most=.86):
    """A long kimono: it follows both legs, and more the nearer one, without opening between them."""
    x, y = m.v[:, 0], m.v[:, 1]; a = most * smooth(y, 1.15, .90); k = .80 * smooth(y, .78, .44); l = smooth(x, -.12, .12); return weigh(m, hips=1 - a, hipL=a * l * (1 - k), hipR=a * (1 - l) * (1 - k), kneeL=a * l * k, kneeR=a * (1 - l) * k)
def kimono_skirt(B, coat, hem=.075, edge=None, after=None, under=None, seed=41, k=1.0, open_=(-30, 24)):
    """The skirt of a long kimono: one cloth round the body whose end crosses in front."""
    S = narrow(B, k); out = [skirt(B, (open_[0], 360 + open_[0] + 6), 1.180, hem + .012, coat, .010, .004, 4, .0045, seed, sec=S, bone=step_, after=after), skirt(B, (open_[0], 150), 1.180, [(0, hem + .055), (.16, hem + .016), (.5, hem), (1, hem)], coat, .016, .006, 2, .004, seed + 1, edge=edge, trim=.012 if edge else 0, sides='l', sec=S, bone=step_, after=after)]
    if under: out.append(skirt(B, (open_[0] - 30, 60), 1.0, hem - .012, under, .006, .004, 2, .003, seed + 2, sec=S, bone=step_))
    return out
def flowers(colour, core=None, size=.105, low=.95, high=None, seed=5, leaf=None, k=.92):
    """Blossoms printed on a cloth, dense by the hem and rare further up."""
    def f(m):
        p = m.v; a = across(m) if getattr(m, 'uv', None) is not None else np.arctan2(p[:, 0], p[:, 2]) * .16; g = np.random.default_rng(seed); y0, y1 = p[:, 1].min(), p[:, 1].max(); n = int((y1 - y0) * 1.0 / size ** 2 * .9)
        for i in range(max(n, 3)):
            cx, cy, r = g.uniform(-.50, .50), y0 + (y1 - y0) * g.uniform(0, 1), size * g.uniform(.28, .48)
            if g.uniform() < smooth(np.array(cy), y0 + low * (y1 - y0), y0): pass
            elif g.uniform() > .22: continue
            dx, dy = a - cx, p[:, 1] - cy; d = np.hypot(dx, dy); near = d < r * 1.4
            if not near.any(): continue
            t = np.arctan2(dy, dx) * 2.5 + i; e = r * (.62 + .38 * np.abs(np.cos(t))); on = smooth(d, e, e - .0022) * m.face; m.paint(INK, .45 * m.face * smooth(np.abs(d - e - .0010), .0016, .0004)); m.paint(colour, k * on); m.paint(INK, .35 * on * smooth(np.abs(np.sin(t)), .10, .02) * smooth(d, r * .25, r * .4)); m.paint(core or BRASS, on * smooth(d, r * .20, r * .16))
    return f
def stripes_(colour, pitch=.030, wide=.22, k=.8):
    def f(m): x = (m.uv[:, 0] - .5) * m.size[0]; t = np.abs(((x / pitch) % 1) - .5); m.paint(colour, k * m.face * smooth(t, wide, wide - .06))
    return f
def obi(B, coat, y=1.225, h=.130, lift=.018, cord=None, after=None): return [belt(B, coat, y, h, lift, after=after)] + ([hoop(B.T, y, .0062, cloth(cord, .2), 'hips', lift + .010), lambda: lacquer(BRASS, 1)(Clay((-.02, y - .012, .10), (.02, y + .012, .20), .0014).add(ball(tuple(B.T.at(np.array(0.), np.array(y), lift + .016)), (.011, .009, .006)), k=0).skin(), 47).bone('hips')] if cord else [])
def taiko(B, coat, y=1.225, cord=None):
    """The square bow at the back of an obi."""
    z = -float(B.T.at(np.array(np.pi), np.array(y), 0)[2] * -1); z = float(B.T.at(np.array(np.pi), np.array(y), .020)[2])
    def pack(w, h, d, y0, seed): return lambda: (lambda m: (coat(m, seed), m.push(.0016 * np.sin(m.v[:, 0] * 150)), m.paint(INK, .5 * smooth(-m.bumps(6), .0006, .002)), m.bone('hips'))[-1])(Clay((-w * 1.2, y0 - h * 1.2, z - d * 2.2), (w * 1.2, y0 + h * 1.2, z + d), .0024).add(*[limb([(-w * .85, y0 + e, z - d * k), (0, y0 + e * 1.04, z - d * (k + .12)), (w * .85, y0 + e, z - d * k)], [h * .42, h * .46, h * .42]) for e, k in ((h * .34, .75), (-h * .34, .55))], k=.02).skin())
    return [pack(.105, .098, .050, y + .006, 48), pack(.070, .050, .036, y - .090, 49)] + ([rope([(-.10, y, z - .055), (0, y - .004, z - .078), (.10, y, z - .055)], .0058, cloth(cord, .2), 'hips', n=40)] if cord else [])
def apron(B, coat, a=(-62, 62), top=1.190, hem=.62, lift=.026, bib=None, emblem=None, edge=None, seed=60, sec=None, ties=None, bib_lift=None):
    """An apron, with a bib if `bib` gives its height."""
    out = [skirt(B, a, top, [(0, hem + .02), (.1, hem), (.9, hem), (1, hem + .02)], coat, lift, .012, 3, .006, seed, edge=edge, trim=.007 if edge else 0, sides='lrb', after=emblem, sec=sec)]
    if bib: out.append(lambda: lame(core, B.T, (-48, 48), [(0, bib - .05), (.2, bib - .004), (.5, bib), (.8, bib - .004), (1, bib - .05)], top - .02, bib_lift or (lift - .006, lift - .002, lift - .004), trim=.007 if edge else 0, edge=edge, sides='tlr', coat=coat, seed=seed + 1, step=.0026, shade_=False))
    if ties: out += [hoop(B.T, top - .006, .0095, ties, 'hips', lift + .004)]
    return out
def leather(colour, wear=1.0):
    T = tones(colour, .22, 1.7)
    def f(m, seed=0, tone=0.0):
        p = m.v; ramp(m, .50 + tone + .22 * fbm(p, (8, 6, 8), 3, seed) + .20 * m.n[:, 1], T); m.paint(INK, .30 * wear * smooth(np.abs(noise(p, (22, 14, 22), seed + 3)), .05, .01) * smooth(noise(p, 9, seed + 4), -.05, .3)); m.rgb = lerp(m.rgb, np.clip(T[3] * 1.2, 0, 1), (.35 * wear * smooth(noise(p, 30, seed + 7), .34, .55))[:, None]).astype(np.float32); return m.finish(rough=.55, metal=.40)
    return f
def tasuki(B, colour, r=.0085, lift=.030):
    """The cord that holds the sleeves: it crosses on the back."""
    c = cloth(colour, .3); return [rope([tuple(Sec(B.T.rows, 0, s, 2.25).at(np.array(rad(a)), np.array(y), lift)) for a, y in ((180, 1.440), (140, 1.520), (108, 1.590), (72, 1.596), (56, 1.540), (66, 1.460), (100, 1.400), (150, 1.400), (180, 1.440))], r, c, 'torso', n=70) for s in (1, -1)]
def furoshiki(colour, c=(0, 1.40, -.215), r=(.155, .150, .100), dots=None, seed=70, bone='torso'):
    """A bundle of cloth tied with two ears."""
    coat = cloth(colour); w = (lambda m: weigh(m, torso=smooth(m.v[:, 1], 1.26, 1.40), waist=smooth(m.v[:, 1], 1.40, 1.26))) if bone == 'torso' else bone
    def f():
        m = Clay(A(c) - A(r) * 1.15, A(c) + A(r) * 1.15, .0032).add(ball(c, r), k=0).skin(); p = (m.v - A(c)) / A(r); a = np.arctan2(p[:, 0], p[:, 2]); g = np.sin(a * 9 + 3 * noise(m.v, 9, seed)) * smooth(p[:, 1], .1, .9); coat(m, seed); m.push(.006 * g); m.rgb *= (1 + .3 * g)[:, None]; m.paint(INK, .7 * smooth(g, -.7, -.95))
        if dots: d = cells(m.v, 15, seed)[0]; e = smooth(d, .20, .24); m.paint(dots, .85 * e * smooth(noise(m.v, 6, seed + 1), -.3, -.1))
        return hold(m, w)
    top = (c[0], c[1] + r[1] * .94, c[2]); return [f, lambda: coat(Clay(A(top) - .045, A(top) + .045, .0024).add(ball(top, (.030, .024, .026)), k=0).skin(), seed + 1).bone('torso')] + [lambda s=s: spike('torso', [top, (top[0] + s * .060, top[1] + .034, top[2] + .004), (top[0] + s * .120, top[1] + .012, top[2] + .010)], [.014, .034, .004], [.010, .012, .002], (0, .2, 1), coat, seed + 3, n=26) for s in (1, -1)]
def headcloth(coat, y=1.748, h=.026, lift=.0085, knot_=True, tilt_=.010, seed=135, bow=False):
    """A band tied round the forehead."""
    F = Sec(HEAD, 0, 1, 1.95); L = lambda e: [(0, y + e - tilt_), (.25, y + e - tilt_ * .4), (.5, y + e), (.75, y + e - tilt_ * .4), (1, y + e - tilt_)]
    out = [lambda: lame('head', F, (-180, 180), L(h / 2), L(-h / 2), (lift, lift + .003, lift), trim=0, coat=coat, seed=seed, step=.0016, shade_=False)]
    if knot_: k = (0, y - tilt_, -.096); out += [lambda: coat(Clay(A(k) - .022, A(k) + .022, .0014).add(ball(k, (.013, .012, .010)), k=0).skin(), seed + 1).bone('head')] + [banner('pelo', [k, (s * .024, y - .040, -.114), (s * .036, y - .095, -.122), (s * .030, y - .150, -.128)], [.008, .013, .014, .012], coat, seed + 2 + s) for s in (1, -1)]
    return out
def cuff(B, s, n, coat, y0, y1, lift=.012, bone=None, seed=66, edge=None):
    """A close sleeve or a roll of cloth between two heights of the arm."""
    return lambda: lame(bone or (lambda m: blend(m, [(EL + .035, 'arm' + n), (EL - .030, 'elbow' + n)])), B.A[s], (-180, 180), y0, y1, lambda u, v: lift + .003 * np.sin(u * 31 + 7 * v + seed) * np.sin(np.pi * np.clip(v, 0, 1)), trim=.006 if edge else 0, edge=edge, sides='b', coat=coat, seed=seed, step=.0020, shade_=False)
def shirt_arm(B, s, n, coat, wide=.012, seed=33, y=1.175, edge=None):
    """The sleeve of a jacket: it starts over the shoulder and folds at the elbow."""
    x = s * SX; k = B.limbs; R = [(1.628, .003, .003, .003, .003), (1.620, .026, .042, .028, .028), (1.604, .047 * k, .054, .051 * k, .051 * k), (1.56, .064 * k, .054, .067 * k, .067 * k), (1.45, .060 * k + wide * .4, .052, .064 * k + wide * .4, .064 * k + wide * .5), (1.37, .054 * k + wide * .7, .050, .058 * k + wide * .5, .060 * k + wide), (1.28, .050 * k + wide, .046, .052 * k + wide, .054 * k + wide), (y - .01, .036 * k + wide * .8, .036 * k, .038 * k + wide * .8, .038 * k + wide)]; S = Sec(R, x, s)
    def aft(m): yy = m.v[:, 1]; g = np.sin((yy - EL) * 150 + 2 * np.sin(m.uv[:, 0] * 6.28)) * np.exp(-((yy - EL) / .075) ** 2); m.push(.0028 * g * m.face); m.rgb *= (1 + .30 * g)[:, None]; m.paint(INK, .55 * m.face * smooth(g, -.55, -.85))
    return [lambda: lame(lambda m: blend(m, [(EL + .035, 'arm' + n), (EL - .035, 'elbow' + n)]), S, (-180, 180), 1.6275, y, .005, th=.004, trim=.012 if edge else 0, edge=edge, sides='b', coat=coat, seed=seed, after=aft, step=.0018, shade_=False)]
def coat_top(B, coat, open_=.10, edge=None, lift=.024, seed=25, low=1.165, after=None):
    """The fronts and the back of an open coat, that do not cross. `open_` is how far each front stays from the middle, as an angle in radians."""
    out = []; a = math.degrees(open_)
    for s in (1, -1): T = Sec(B.T.rows, 0, s, 2.25); out.append(lambda s=s, T=T: lame(core, T, [(0, a), (1, 180.5)], [(0, 1.470), (.10, 1.560), (.24, 1.612), (.50, 1.622), (1, 1.632)], low, (lift, lift + .003, lift), trim=.016 if edge else 0, edge=edge, sides='lt', coat=coat, seed=seed + s, after=after, step=.0026, shade_=False))
    return out
def collar(B, coat, y0=1.585, h=.050, a=(28, 332), lift=.012, seed=28, edge=None):
    N = Sec([(1.68, .058, .058, .060, .066), (1.60, .070, .070, .068, .080), (1.55, .098, .098, .082, .100)], 0, 1, 2.0); return [lambda: lame('torso', N, a, [(0, y0 + h * .45), (.2, y0 + h), (.5, y0 + h * 1.1), (.8, y0 + h), (1, y0 + h * .45)], y0 - .030, (lift + .010, lift), trim=.007 if edge else 0, edge=edge, sides='tlr', coat=coat, seed=seed, step=.0020, shade_=False)]
def pleated(B, coat, hem=.66, n=22, seed=44, stripe=None):
    """A short skirt of even pleats."""
    S = Sec([(1.20, .128 * B.w, .128 * B.w, .098 * B.w, .104 * B.w), (1.10, .168 * B.w, .168 * B.w, .118 * B.w, .138 * B.w), (.90, .205 * B.w, .205 * B.w, .158 * B.w, .176 * B.w), (.55, .245 * B.w, .245 * B.w, .195 * B.w, .215 * B.w)], p=2.1)
    def aft(m):
        u, v = m.uv.T; t = (u * n) % 1; m.rgb *= (.66 + .55 * t)[:, None]; m.paint(INK, .8 * m.face * smooth(np.minimum(t, 1 - t), .06, .02) * smooth(v, .05, .2))
        if stripe: d = np.abs(v * m.size[1] - m.size[1] + .040); m.paint(stripe, m.face * smooth(d, .0070, .0055))
    return [lambda: lame(sway, S, (-180, 180), 1.185, hem, lambda u, v: .012 + .016 * v * (((u * n) % 1)), th=.004, trim=0, coat=coat, seed=seed, after=aft, step=.0022, shade_=False)]
def boot(B, s, n, coat, top=.52, sole='#1c1a20', strap=None, seed=90):
    """A tall boot over the shin, with the foot of a shoe."""
    S = B.L[s]; out = [lambda: lame('knee' + n, S, (-180, 180), [(0, top - .01), (.5, top + .015), (1, top - .01)], .115, (.010, .011, .012), trim=.007, edge=strap, sides='t', coat=coat, seed=seed, step=.0024, shade_=False)]
    return out + foot_(s, n, coat, lacquer(sole, .3), strap, big=1.06)
def hammer_(head='#6a7080', wood='#5a3a24', cord='#8c2a20'):
    """A forge hammer. It is held under the middle and its head looks ahead."""
    w = lacquer(wood, .3, .5, 1.0); i = iron(head); return [haft(-.17, .34, .0125, w), gripping('#2a211c', cord, -.12, .06, .0150), ring(.300, .019, .030, lacquer(BRASS, 1)), lambda: (lambda m: (i(m, 175), m.paint('#c9cfdb', .8 * smooth(np.abs(m.v[:, 0] - ARMA[0]), .060, .066)), m.paint(INK, .5 * smooth(-m.bumps(6), .0006, .002)), m.bone('arma'))[-1])(Clay(O(-.085, .300, -.040), O(.085, .385, .040), .0018).add(slab(O(0, .342, 0), (.066, .030, .028), soft=.008), slab(O(.052, .342, 0), (.016, .034, .032), soft=.006), slab(O(-.056, .342, 0), (.012, .031, .029), soft=.006), k=.003).skin())]

# ---------------------------------------------------------------- from the sculpture to the game
def rest(m):
    """The head grows a little. The rest is saved as it stands."""
    if m.w and set(m.w) <= {'head', 'pelo', 'torso'} and 'head' in m.w:
        k = m.w['head'] + m.w.get('pelo', 0); c = A(ROOT_OF_HEAD); v = m.v + (m.v - c) * ((BIG - 1) * k)[:, None]; o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
    return m
def joints():
    J = {'hips': (0, 1.12, 0), 'waist': (0, 1.25, 0), 'torso': (0, 1.38, 0), 'head': (0, 1.605 + NECK, -.012), 'pelo': (0, 1.70 + NECK, -.060), 'capa': (0, 1.50, -.05), 'arma': ARMA}; ax, w = LIVE.shape['ax'], tk.WRIST - DROP
    for s, n in ((1, 'L'), (-1, 'R')): J.update({'arm' + n: (s * ax, SY - DROP - LIVE.shape['fall'], -.010), 'elbow' + n: (s * ax, tk.ELBOW - DROP, -.010), 'hand' + n: (s * ax, w, -.010), 'curl' + n: (s * (ax - .003), w - .066 * HAND, -.010), 'tip' + n: (s * (ax - .010), w - .103 * HAND, -.010), 'hip' + n: (s * HX, HY, 0), 'knee' + n: (s * HX, KNEE, 0), 'ankle' + n: (s * HX, AN, 0), 'toe' + n: (s * (ANKLE[0] + .02), .02, .10)})
    return J
