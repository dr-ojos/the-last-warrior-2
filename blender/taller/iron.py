"""Sculpts Iron, el Baluarte del Abismo: a broad knight in an armour of black iron through which blue fire shows. A narrow helm with two bull
horns, a face that is only a tear of light, a horn on the left shoulder and tall spikes on the right one, a burst of fire in the belly, a
long tabard of embossed hide, a shield almost as tall as he is and a short axe with two bits.

The picture is 736 x 1097 and a pixel is 2.135 mm: 1.84 m from the dome of the helm to the floor. What was traced on it keeps its pixels
(`shield_at`), so any line can be checked against the picture. The helm, the face and the fire of the breast come from a second picture
that the user gave for them (`face_at`, `fire_at`): a smooth helm that ends in a point, and inside it a face of fire that roars.

  npm run enemigo -- boceto iron      draws the clay beside the picture
  npm run enemigo -- horno iron       bakes it and takes it to the game

The stance, the light and the weapon are in src/foes/iron.json. There are no loose flames here, as the user asked: in the game he wears
the aura of the shadow companions (src/shadow-mantle.ts).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemigo_kit import *
import enemigo_kit as ek
from shiden import loft, hold, lame, badge, outline, inside, on, spike
from guardia import weigh
from guardian_boots import SPLAY, ANKLE

LOOK = os.environ.get('LOOK'); rng = np.random.default_rng; AX = .182; SHIELD = (-.268, .955, .120)
twin = lambda pts: [*pts, *[(1 - u, y) for u, y in reversed(pts) if u < .5]]                 # the border of a plate that is the same on both sides
DEEP, BLUE, SKY, PALE = '#0a1fa8', '#1266f0', '#1fb2f6', '#9beeff'

# ---------------------------------------------------------------- paints: the noise lives on the body at rest
def steel(blue=.35, light=0.0, reach=7):
    """Black iron, hammered and burnt: soot in the hollows, pale edges, scratches, pits and a blue bloom."""
    def f(m, seed=0, tone=0.0):
        v = m.v; big = fbm(v, (12, 7, 12), 4, seed); ramp(m, .43 + light + tone + .20 * big + .20 * m.n[:, 1], ['#04060d', '#0c111e', '#1a2236', '#333e58', '#66748f']); bloom = smooth(fbm(v, (9, 6, 9), 3, seed + 9), -.10, .35); m.rgb = lerp(m.rgb, m.rgb * A(.40, .62, 1.75) + A(0, .0006, .0045), (blue * (.45 + .55 * bloom))[:, None]).astype(np.float32)
        b = m.bumps(reach); m.paint('#02030a', .85 * smooth(-b, .0004, .0022)); m.paint('#6a7894', .40 * smooth(b, .0008, .0030) * smooth(noise(v, 20, seed + 3), -.35, .35)); m.push(.0007 * noise(v, 44, seed + 6))
        q = v @ turn(.5, .3, .8).astype(np.float32); s = smooth(np.abs(noise(q, (120, 9, 120), seed + 4)), .030, .005) * smooth(noise(v, 15, seed + 5), .12, .34); m.push(-.0003 * s); m.paint('#4a5670', .12 * s)
        c = smooth(np.abs(noise(v, (46, 14, 46), seed + 14)), .040, .008) * smooth(noise(v, 10, seed + 15), .08, .30); m.push(-.0008 * c); m.paint('#010208', .75 * c); pit = smooth(noise(v, 210, seed + 7), .58, .74) * smooth(noise(v, 14, seed + 8), .05, .4); m.push(-.0004 * pit); m.paint('#02030a', .5 * pit)
        return m.finish(rough=np.clip(.40 + .28 * fbm(v, 42, 3, seed + 8) + .16 * pit - .12 * smooth(b, .0006, .003), .20, .9), metal=.72)
    return f
IRON, NAVY, WORN = steel(.30), steel(.75, -.04), steel(.10, .05)
def mail(m, seed=0, tone=0.0):
    """Small rings between the plates."""
    v = m.v; c = v[:, 1] / .0105; f = c - np.floor(c); a = np.arctan2(v[:, 2], v[:, 0] - np.sign(v[:, 0].mean()) * AX) * 7.2 + .5 * (np.floor(c) % 2); g = a - np.floor(a); r = np.hypot((f - .5) * 1.05, (g - .5)); k = smooth(np.abs(r - .36), .17, .05); m.push(.0016 * k); ramp(m, .22 + tone + .52 * k + .14 * noise(v, 30, seed) + .10 * m.n[:, 1], ['#030409', '#0d111c', '#252d40', '#5b6780']); return m.finish(rough=.5, metal=.7)
def hide(m, seed=0, tone=0.0):
    """Dark leather."""
    v = m.v; b = m.bumps(9); ramp(m, .40 + tone + 60 * np.clip(b, -.004, .004) + .14 * fbm(v, (26, 9, 26), 4, seed) + .10 * m.n[:, 1], ['#040407', '#0f1016', '#20222b', '#3b3e4a']); m.paint('#020207', .7 * smooth(-b, .0012, .0040)); return m.finish(rough=np.clip(.70 + .2 * fbm(v, 40, 3, seed + 3), .45, .95), metal=.12)
def far(q, lines):
    """Distance from each point (n, 2) to the nearest of some broken lines."""
    d = np.full(len(q), 9e3, np.float32)
    for l in lines:
        c = np.asarray(l, np.float32)
        for a, b in zip(c[:-1], c[1:]): e = b - a; h = np.clip(((q - a) @ e) / max(float(e @ e), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - h[:, None] * e, axis=1))
    return d
def curve(l, n=9): p = np.asarray(l, float); return [tuple(map(float, q)) for q in np.asarray(spline(np.column_stack([p, np.zeros(len(p))]), n * (len(p) - 1)))[:, :2]] if len(p) > 2 else l
def seam(m, d, w, on=1.0, halo=1.0):
    """A crack with fire behind: a groove, a deep blue halo on the iron, sky blue and a core that is almost white."""
    k = on * smooth(d, w * 1.5, w * .75); h = on * halo * np.exp(-(d / (w * 5.5)) ** 2); m.push(-.0010 * k); m.paint('#030823', .75 * on * smooth(np.abs(d - w * 2.0), w * .9, w * .2)); m.paint(DEEP, .55 * h); m.paint(BLUE, k); m.paint(SKY, on * smooth(d, w * .95, w * .45)); m.paint(PALE, on * smooth(d, w * .55, w * .15)); g = np.maximum(.95 * k, .22 * h); m.orm[:, 0] = np.maximum(m.orm[:, 0], g); return m
def blaze(m, d, w, q, seed=0):
    """Fire painted where `d` (the distance to its border, positive inside) is over 0: deep blue outside, sky blue and licks of white. `q` are the coordinates in which it rises (second axis)."""
    p = np.stack([q[:, 0], q[:, 1] * .34, np.full(len(q), seed * 3.1)], 1).astype(np.float32); p = p + .45 * np.stack([noise(p, 1.7, seed + 3), noise(p, 1.7, seed + 4), 0 * q[:, 0]], 1).astype(np.float32); f = fbm(p, 1.0, 4, seed); g = fbm(p, 2.9, 3, seed + 7); lick = 1 - np.abs(noise(p, 1.35, seed + 9)) * 2.6; e = d / w; x = np.minimum(e, .55 + .10 * e) + .62 * f + .24 * g; k = smooth(e + .5 * f + .2 * g, -.10, .12)
    m.paint(DEEP, .70 * smooth(e + .4 * f, -1.1, .0)); m.paint(BLUE, k); m.paint('#1590ea', k * smooth(x, .02, .20)); m.paint(SKY, k * smooth(x, .16, .42)); m.paint('#38d4fb', k * smooth(x, .38, .66)); m.paint('#b4f6ff', .9 * k * smooth(lick + .5 * g, .70, 1.0) * smooth(x, .15, .5)); m.push(.0014 * k + .0022 * k * np.clip(x, 0, 1))
    m.orm[:, 0] = np.maximum(m.orm[:, 0], np.maximum(.92 * k, .20 * smooth(e, -1.1, 0))); return m

# ---------------------------------------------------------------- tools
def done(job, bone=None):
    """A piece measured on the finished body: nothing moves it before the stance."""
    def f(): m = job() if callable(job) else job; m = (bone(m) if callable(bone) else m.bone(bone)) if bone else m; m.final = True; return m
    return f
def head_(job):
    """gente_kit.py makes the head grow at the end: here it is given back, so that the heights are those of the picture."""
    def f(): m = job(); n = m.n; c = A(gk.ROOT_OF_HEAD); m.v = (c + (m.v - c) / gk.BIG).astype(np.float32); m._n = n; m.w = {}; m.bone('head'); m.final = True; return m
    return f
def plate(bone, sec, a, top, bot, lift=.008, seed=0, seams=(), w=.0022, on_=1.0, **k):
    """A plate of iron: a worn border, a groove inside it and, if any, seams of light given on the plate (u, v)."""
    k = {**dict(trim=0, th=.0055, step=.0021, coat=IRON, sides='tb'), **k}; more = k.pop('after', None)
    def after(m):
        u, v = m.uv.T; low = (1 - v) * m.size[1]; X = u * m.size[0]
        if m.size[1] > .035: g = np.abs(low - .0105 - .0012 * np.sin(X * 60 + seed)); m.push((-.0015 * smooth(g, .0022, .0004) + .0012 * smooth(low, .0105, .006)) * m.face); m.paint('#02030a', .85 * smooth(g, .0017, .0006) * m.face); m.paint('#6f7d9a', .34 * smooth(np.abs(low - .0036), .0034, .0010) * m.face * smooth(noise(m.v, 17, seed + 2), -.45, .30))
        if seams: seam(m, np.where(m.face, far(m.uv * A(m.size), [np.asarray(l) * A(m.size) for l in seams]), 9), w, on_)
        if more: more(m)
    return done(lambda: lame(bone, sec, a, top, bot, lift, seed=seed, after=after, **k))
def thorn(bone, base, way, l, w, seed=0, bow=(0, 0, 0), coat=IRON, face=(0, .3, 1), flat_=.60, n=30):
    """A thorn that leaves `base` towards `way`, wide at its root as a leaf of iron."""
    p, d = A(base), unit(way); q = [p - d * l * .14, p + d * l * .30 + A(bow) * l * .5, p + d * l * .66 + A(bow) * l * .5, p + d * l]; return done(lambda: spike(bone, [tuple(map(float, x)) for x in q], [w, w * .86, w * .46, .0004], [w * flat_, w * flat_ * .8, w * flat_ * .42, .0004], face, coat, seed, n=n))
def horn_(bone, path, R, seed, rings=(.03, .30), tip=.80, n=130, K=20, oval=.92):
    """A bull's horn cut in facets: rings of light at its root and a tip that burns blue."""
    def f():
        p = np.asarray(spline(np.asarray(path, float), n)); t = np.linspace(0, 1, n); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); w = np.interp(t, np.linspace(0, 1, len(R)), R); a = np.arange(K) / K * 2 * np.pi; rows = []; g = rng(seed); step = 9; cut = np.interp(np.arange(n), np.arange(0, n + step, step), 1 + g.uniform(-.055, .055, len(np.arange(0, n + step, step))))
        for i, (q, d) in enumerate(zip(p, T)): x = unit(np.cross(d, A(0, 0, 1))); y = np.cross(x, d); fac = 1 / np.cos(((a + .35) % (np.pi / 3.5)) - np.pi / 7); r = w[i] * cut[i] * lerp(1, np.minimum(fac * .95, 1.07), .9); rows.append(q + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r * oval, y))
        m = loft(rows, 1); steel(.42)(m, seed); u = np.repeat(t, K); l = np.repeat(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]), K); around = np.tile(a, n)
        long_ = noise(np.stack([np.cos(around) * 2.2, np.sin(around) * 2.2, l * 9], 1).astype(np.float32), 1.6, seed); m.push(.0012 * long_ * smooth(u, .9, .5)); m.paint('#02030a', .55 * smooth(long_, .28, .5)); m.paint(DEEP, .55 * smooth(u, rings[1] + .10, rings[0]))
        k = l / .0165 + .22 * np.sin(around * 2 + seed) + .16 * noise(m.v, 60, seed + 2); d = np.abs(k - np.round(k)) * .0165; ok = smooth(u, rings[1] + .02, rings[1] - .06) * smooth(u, rings[0] - .01, rings[0] + .01) * smooth(noise(m.v, 32, seed + 5), -.62, -.30); seam(m, d, .0013, ok, .8)
        z = smooth(u, tip, 1.0); m.paint('#1238d8', .9 * smooth(u, tip - .10, tip + .05)); m.paint('#3a9dff', smooth(z, .15, .55)); m.paint('#b9efff', smooth(z, .62, .98)); m.orm[:, 0] = np.maximum(m.orm[:, 0], .75 * smooth(z, .0, .5)); return hold(m, bone)
    return done(f)

# ---------------------------------------------------------------- the helm and the face, traced on the second picture four times enlarged
face_at = lambda pts: [((x - 585) * .000222, 1.840 - (y - 60) * .000247) for x, y in pts]
ROWS = [(1.846, .0006, .0006, .0006, .0006), (1.836, .012, .012, .016, .020), (1.820, .027, .027, .038, .046), (1.800, .040, .040, .062, .068), (1.778, .0505, .0505, .080, .082), (1.752, .0580, .0580, .0905, .088), (1.722, .0625, .0625, .0950, .088), (1.692, .0620, .0620, .0945, .082), (1.664, .0560, .0560, .0900, .072), (1.646, .0460, .0460, .084, .064), (1.632, .030, .030, .074, .050), (1.622, .008, .008, .056, .030)]
HS = {s: Sec(ROWS, 0, s, 2.0) for s in (1, -1)}
OPEN = [(385, 486), (440, 505), (505, 550), (538, 590), (584, 624), (625, 590), (656, 555), (715, 510), (778, 488), (778, 560), (742, 620), (696, 662), (676, 732), (768, 705), (770, 790), (740, 860), (690, 920), (585, 960), (480, 920), (425, 860), (415, 790), (418, 705), (474, 720), (456, 646), (412, 590), (390, 530)]
EYES = [[(434, 536), (462, 546), (490, 556), (512, 590), (470, 599), (446, 572)], [(738, 542), (708, 552), (680, 561), (656, 595), (700, 602), (726, 577)]]
LIPS, THROAT = [(515, 748), (585, 756), (655, 740), (682, 795), (667, 830), (622, 852), (530, 842), (498, 800)], [(536, 776), (590, 778), (646, 765), (666, 814), (600, 826), (514, 806)]
def helm():
    poly = np.asarray(face_at(OPEN))
    def shell():
        """The helm: one piece, sharp at its top, with a guard that comes down between the eyes and two cheeks that close on the jaw."""
        c = Clay((-.10, 1.60, -.11), (.10, 1.86, .125), .00115).add(HS[1].shape(), k=0); c.add(limb([(0, 1.846, .002), (0, 1.822, .040), (0, 1.790, .072), (0, 1.752, .093), (0, 1.716, .104), (0, 1.700, .104)], [.002, .005, .006, .0065, .0065, .003]), k=.016)
        for s in (1, -1):
            c.add(limb([(s * .008, 1.712, .099), (s * .026, 1.728, .092), (s * .046, 1.742, .073), (s * .062, 1.750, .036)], [.0035, .0060, .0065, .0040]), k=.012)                          # the brow
            c.add(limb([(s * .022, 1.676, .088), (s * .036, 1.688, .080), (s * .054, 1.704, .050), (s * .062, 1.716, .010)], [.0025, .0055, .0060, .0040]), k=.012)                         # the edge of the cheek
        g = [(c.lo[k] + np.arange(c.n[k]) * c.vox).astype(np.float32) for k in range(3)]; X, Y = np.meshgrid(g[0], g[1], indexing='ij'); d = inside(poly, X, Y)[:, :, None]; hole = np.minimum(d, g[2][None, None] - .012); c.d = np.maximum(c.d, hole).astype(np.float32); c.cut(slab((0, 1.590, .06), (.3, .096, .17), None, .004), k=.003)
        m = steel(.38, .0, 6)(c.skin().relax(1), 5); x, y, z = m.v.T; e = -inside(poly, x, y); near_ = smooth(e, .0075, .0) * (z > .02); m.paint(DEEP, .50 * near_); m.paint('#02030a', .8 * smooth(np.abs(e - .0062), .0018, .0005) * (z > .02)); m.paint('#02030a', .85 * smooth(e, .0003, -.0006) * (z > .02)); m.orm[:, 0] = np.maximum(m.orm[:, 0], .16 * near_)
        crest = .0040 * np.maximum(np.sin(np.pi * np.clip((y - 1.752) / (1.842 - 1.752), 0, 1)), 0) ** .7; return seam(m, np.maximum(np.abs(x) - crest * .5, 0) + 9 * (z < 0) + .9 * np.maximum(1.754 - y, 0), .0017, 1.0, .8)
    def face():
        """What there is inside: a face of fire, with its brow, its nose and the mouth open."""
        c = Clay((-.07, 1.60, -.06), (.07, 1.80, .11), .00110).add(form([(y, o * .90, i * .90, f * .90, b * .5) for y, o, i, f, b in ROWS if y < 1.80], 0, 1, 2.0), k=0); c.add(limb([(0, 1.722, .080), (0, 1.700, .090), (0, 1.688, .092)], [.005, .0065, .0070]), k=.010)
        for s in (1, -1): c.cut(ball((s * .0265, 1.716, .088), (.017, .010, .012), tilt(s * .45)), k=.008); c.add(ball((s * .034, 1.690, .060), (.016, .012, .014)), k=.012); c.cut(limb([(s * .010, 1.688, .092), (s * .024, 1.676, .084), (s * .028, 1.660, .076)], [.0010, .0028, .0010]), k=.006)
        T_ = np.asarray(face_at(THROAT)); c.cut(limb([(-.010, 1.6575, .094), (.010, 1.6575, .094)], [.011, .011]), k=.004); m = c.skin().relax(1); steel(.6)(m, 7); q = m.v[:, :2]; x, y, z = m.v.T; front = z > .0; blaze(m, np.where(front, .5, .1), .55, q * A(30, 24), 9); b = m.bumps(6); m.paint('#1a8cf5', .75 * front * smooth(-b, .0004, .0026)); m.paint('#a8f2ff', .45 * front * smooth(b, .0006, .0028))
        lip = inside(np.asarray(face_at(LIPS)), q[:, 0], q[:, 1]); hole = inside(T_, q[:, 0], q[:, 1]); see = front * smooth(z, .045, .058); m.paint('#0b49c8', .9 * see * smooth(np.abs(lip), .0013, .0005)); m.paint('#a8f2ff', see * smooth(lip, .0004, .0012)); k = see * smooth(hole, -.0004, .0006); m.paint('#061034', k); m.orm[:, 0] = np.where(k > .5, .10, m.orm[:, 0])
        for E in EYES: d = inside(np.asarray(face_at(E)), q[:, 0], q[:, 1]); m.paint('#0a35b0', .95 * front * smooth(np.abs(d + .0004), .0015, .0006)); m.paint('#ffffff', front * smooth(d, .0002, .0010)); 
        m.paint(BLUE, .55 * front * smooth(inside(poly, q[:, 0], q[:, 1]), .0050, .0)); return m
    out = rich(2.4, shell, face)
    for s in (1, -1):
        # the two points that open at the cheeks
        out += rich(1.4, done(lambda s=s: spike('head', [(s * .052, 1.716, .030), (s * .066, 1.728, .022), (s * .082, 1.742, .010)], [.028, .018, .0005], [.010, .007, .0005], (0, -.2, 1), steel(.38), 41, n=36)), done(lambda s=s: spike('head', [(s * .052, 1.700, .024), (s * .064, 1.694, .012), (s * .074, 1.700, -.006)], [.020, .012, .0005], [.009, .006, .0005], (0, -.2, 1), steel(.38), 42, n=30)))
        HR = [(.050, 1.795, .004), (.085, 1.800, .006), (.123, 1.809, .008), (.159, 1.846, .008), (.169, 1.886, .006), (.154, 1.921, .006), (.129, 1.941, .010), (.117, 1.966, .014), (.124, 1.998, .016)]
        out += rich(1.7, horn_('head', [(s * x, y, z) for x, y, z in HR], [.0195, .0235, .0262, .0270, .0245, .0190, .0128, .0074, .0004], 30 + s, (.02, .27), .80), done(lambda s=s: spike('head', [(s * .100, 1.796, .010), (s * .088, 1.756, .016), (s * .093, 1.726, .018), (s * .120, 1.702, .018)], [.022, .0165, .0100, .0004], [.015, .0115, .0065, .0004], (0, 0, 1), steel(.5), 34, n=50)))
        out += [thorn('head', (s * .050, 1.814, .004), (s * .55, .85, -.05), .034, .0110, 36)]
    return [head_(j) for j in out]

# ---------------------------------------------------------------- the trunk
TS = Sec([(1.61, .070, .070, .064, .084), (1.575, .100, .100, .082, .104), (1.54, .142, .142, .104, .120), (1.49, .168, .168, .130, .128), (1.43, .170, .170, .140, .127), (1.37, .160, .160, .132, .118), (1.31, .147, .147, .117, .106), (1.25, .138, .138, .109, .099), (1.19, .137, .137, .108, .101), (1.13, .146, .146, .112, .112), (1.07, .158, .158, .118, .124), (1.00, .168, .168, .124, .130), (.92, .176, .176, .130, .136)], 0, 1, 2.3)
SIDE = {s: Sec(TS.rows, 0, s, 2.3) for s in (1, -1)}
core_w = lambda m: blend(m, [(1.34, 'torso'), (1.22, 'waist'), (1.10, 'hips')])
fire_at = lambda pts, k=1: [(k * (x - 568) * .000325, 1.350 - (y - 538) * .000325) for x, y in pts]
HALF = [(568, 538), (430, 460), (300, 334), (314, 292), (310, 240), (270, 186), (170, 138), (160, 190), (174, 240), (192, 272), (120, 232), (70, 170), (84, 250), (110, 310), (180, 380), (275, 432), (340, 568), (250, 500), (206, 456), (134, 437), (165, 510), (230, 575), (330, 632), (383, 768), (326, 716), (320, 700), (270, 660), (210, 634), (215, 700), (245, 750), (352, 822), (398, 962), (330, 905), (290, 860), (222, 782), (197, 850), (215, 910), (250, 965), (318, 1015), (365, 1020), (380, 1050), (420, 1090), (460, 1092), (500, 1050), (540, 975), (568, 952)]
FIRE = fire_at(HALF) + fire_at(HALF[1:-1], -1)[::-1]; ABS = [fire_at([(400, 598), (480, 640), (568, 708), (660, 640), (746, 602), (650, 668), (572, 744), (480, 668)]), fire_at([(452, 800), (566, 870), (718, 788), (640, 842), (566, 904), (500, 850)])]
def breast(B):
    out = []
    def swell(u, v): x, y = np.abs(u - .5) * 2, lerp(1.560, 1.130, v); return .012 + .021 * np.exp(-((x - .30) / .24) ** 2) * np.exp(-((y - 1.448) / .062) ** 2) - .006 * smooth(y, 1.32, 1.24)
    def cuirass():
        """The black breast and the ribs that close over the fire, in one piece: what burns is what is missing."""
        m = lame(core_w, TS, (-112, 112), 1.560, 1.130, swell, th=.009, trim=0, coat=steel(.28, .01), seed=60, step=.0015, shade_=False); q = m.v[:, :2]; on_ = m.face; d = np.where(on_, inside(np.asarray(FIRE), q[:, 0], q[:, 1]), -9)
        for c in ABS: d = np.minimum(d, -np.where(on_, inside(np.asarray(c), q[:, 0], q[:, 1]), -9))
        edge = smooth(-d, .0, .0045) * on_; m.push(.0085 * edge); m.paint('#6a7894', .45 * on_ * smooth(np.abs(d + .0062), .0024, .0008) * smooth(noise(m.v, 20, 3), -.5, .2)); m.paint('#02030a', .85 * on_ * smooth(np.abs(d + .0022), .0024, .0010)); blaze(m, d, .010, q * A(24, 20), 4); m.paint(BLUE, .70 * smooth(d, .0050, .0005) * smooth(d, -.0004, .0004)); return m
    out += rich(1.8, done(cuirass)); out.append(plate(core_w, TS, (-124, 124), 1.500, 1.130, -.002, 61, step=.0030, coat=steel(.6, -.05)))
    V = [curve([(s * .058, 1.540), (s * .038, 1.506), (s * .013, 1.468), (s * .009, 1.424)]) for s in (1, -1)]; W_ = [curve([(s * x, y) for x, y in l]) for s in (1, -1) for l in ([(.018, 1.540), (.022, 1.515), (.010, 1.490)], [(.040, 1.548), (.050, 1.528)])]
    def leaf(m): q = m.v[:, :2]; f = far(q, W_); m.push(-.0012 * smooth(f, .003, .0005) * m.face); m.paint('#02030a', .8 * smooth(f, .0022, .0006) * m.face); seam(m, np.where(m.face, far(q, V), 9), .0030, smooth(q[:, 1], 1.410, 1.440), 1.2)
    out += rich(1.5, plate('torso', TS, (-46, 46), twin([(0, 1.552), (.16, 1.566), (.30, 1.560), (.42, 1.548), (.5, 1.536)]), twin([(0, 1.520), (.18, 1.482), (.34, 1.436), (.46, 1.384), (.5, 1.366)]), lambda u, v: .026 + .018 * np.sin(np.pi * np.clip(v * .9, 0, 1)) + .016 * np.clip(1 - np.abs(u - .5) / .12, 0, 1), 66, th=.008, step=.0016, sides='tb', coat=WORN, keel=[(.5, .010, .10)], after=leaf))
    # The lightning of the collar and the gorget with its horns of iron.
    # A high collar with two lapels, that leaves a point under the chin.
    G = Sec([(1.715, .098, .098, .064, .104), (1.68, .094, .094, .078, .102), (1.64, .086, .086, .090, .097), (1.60, .086, .086, .094, .098), (1.57, .100, .100, .098, .106), (1.535, .130, .130, .110, .120)], 0, 1, 2.1); lap = twin([(0, 1.700), (.10, 1.694), (.16, 1.704), (.25, 1.700), (.32, 1.690), (.37, 1.672), (.43, 1.618), (.455, 1.612), (.5, 1.640)])
    out += rich(1.3, plate('torso', G, (-180, 180), lap, 1.535, (.004, .006, .014), 68, th=.007, step=.0017, coat=steel(.42, -.01), sides='tb', after=lambda m: (m.paint('#1d5a78', .8 * smooth(m.n[:, 2] * np.sign(m.v[:, 2]) + m.n[:, 0] * np.sign(m.v[:, 0]), .1, -.4) * smooth(m.v[:, 1], 1.60, 1.64)), seam(m, np.where(m.face, m.uv[:, 1] * m.size[1], 9), .0013, .8, 1.2))))
    for s in (1, -1): out += [thorn('torso', G.at(np.array(rad(s * a)), np.array(y), .010), (s * dx, dy, .05), l, w, 72 + i, (0, 0, 0), steel(.42)) for i, (a, y, dx, dy, l, w) in enumerate(((66, 1.672, .75, .62, .042, .0190), (74, 1.632, .80, -.55, .048, .0200), (58, 1.600, .55, -.80, .040, .0170), (104, 1.680, .6, .75, .040, .0180)))]
    out.append(plate('torso', TS, (-66, 66), twin([(0, 1.560), (.18, 1.580), (.28, 1.572), (.36, 1.584), (.43, 1.566), (.5, 1.556)]), twin([(0, 1.530), (.5, 1.520)]), (.018, .021), 69, coat=steel(.5), after=lambda m: seam(m, np.where(m.face, m.uv[:, 1] * m.size[1], 9), .0016, 1.0, 1.4)))
    # The back: plates down to the belt and the spine.
    for i, (y0, y1) in enumerate(((1.555, 1.430), (1.460, 1.345), (1.370, 1.262), (1.285, 1.180))):
        sp = [curve([(.5 + k * .10, .25), (.5 + k * .04, .55), (.5 + k * .02, .92)]) for k in (1, -1)]; out.append(plate(core_w, TS, (100, 260), y0, twin([(0, y1 + .024), (.24, y1 + .006), (.36, y1 + .022), (.5, y1 - .024)]), (.008, .014, .019), 74 + i, seams=sp, w=.0015, step=.0026, keel=[(.5, .012, .10)], coat=IRON)); p = TS.at(np.array(rad(180)), np.array(y1 + .030), .022); out.append(thorn(core_w, p, (0, .10, -1), .046, .0150, 78 + i, face=(1, 0, 0)))
    return out

# ---------------------------------------------------------------- the shoulders
def shoulder(s, n):
    """The left one carries the bull's horn; the right one, the tall spikes. Each goes half with the breast and half with the arm."""
    both = lambda m: weigh(m, torso=np.full(len(m.v), .42), **{'arm' + n: np.full(len(m.v), .58)}); X = s * .206; Y = lambda y: 2.022 - y * .000643; px = lambda x: s * (.206 + (x - 828) * .000643)
    P = Sec([(1.684, .008, .008, .008, .008), (1.677, .036, .036, .044, .046), (1.656, .062, .058, .070, .072), (1.615, .080, .074, .088, .090), (1.555, .087, .080, .095, .098), (1.480, .084, .074, .090, .093), (1.390, .072, .062, .078, .080)], X, s, 2.2); out = []
    out.append(plate(both, P, (-180, 180), 1.672, 1.480, -.007, 100, step=.0028, coat=steel(1.0, .10), sides=''))                                                                 # the blue inside
    arcs = [curve([(.10, .10), (.16, .5), (.12, .95)])]; out.append(plate(both, P, (-72, 246), [(0, 1.600), (.14, 1.650), (.5, 1.682), (.86, 1.650), (1, 1.600)], [(0, 1.510), (.5, 1.490), (1, 1.510)], (.004, .009), 101, th=.009, step=.0022, seams=arcs, w=.0022, sides='tblr'))
    big = [curve([(.16, .10), (.20, .38), (.15, .62), (.18, .95)]), curve([(.20, .38), (.27, .46), (.33, .42)]), curve([(.60, .45), (.66, .70), (.62, .95)])]; long_ = [curve([(.24, .30), (.29, .60), (.26, .92)]), curve([(.70, .35), (.66, .92)])]
    for i, (a0, a1, t, low, l, sm) in enumerate(((-58, 232, [(0, 1.600), (.20, 1.646), (.5, 1.662), (.80, 1.646), (1, 1.600)], [(0, 1.545), (.09, 1.505), (.17, 1.520), (.30, 1.462), (.40, 1.490), (.52, 1.440), (.62, 1.486), (.78, 1.470), (.90, 1.512), (1, 1.545)], .014, big), (-44, 218, [(0, 1.520), (.5, 1.515), (1, 1.520)], [(0, 1.468), (.12, 1.420), (.24, 1.442), (.40, 1.392), (.50, 1.418), (.60, 1.380), (.74, 1.420), (.88, 1.418), (1, 1.468)], .007, long_))):
        out.append(plate(both, P, (a0, a1), t, low, lambda u, v, l=l: l + .012 * v + .008 * np.sin(np.pi * np.clip(u, 0, 1)), 102 + i, th=.009, step=.0018, seams=sm, w=.0023, on_=.9, coat=WORN if i < 1 else IRON, sides='tblr', keel=[(.52, .007, .10)]))
    if s > 0:
        H = [(905, 672), (945, 690), (992, 722), (1056, 734), (1118, 688), (1158, 612), (1152, 522), (1166, 435)]; out += rich(1.6, horn_(both, [(px(x), Y(y), z) for (x, y), z in zip(H, (.006, .010, .014, .018, .020, .018, .014, .012))], [.044, .043, .038, .0335, .0300, .0245, .0150, .0004], 110, (.06, .50), .80))
        out += [thorn(both, (px(1052), Y(770), .018), (.10 * s, -1, 0), .042, .0170, 111), thorn(both, (px(812), Y(530), .012), (s * -.12, 1, .10), .056, .0165, 112, (s * .22, 0, 0)), done(lambda: spike(both, [(px(846), Y(592), .010), (px(872), Y(534), .010), (px(912), Y(520), .012), (px(964), Y(545), .014)], [.022, .0165, .0100, .0004], [.012, .010, .006, .0004], (0, 0, 1), IRON, 113, n=44)), thorn(both, (px(770), Y(540), -.030), (s * -.3, .9, -.2), .048, .0150, 114)]
    else:
        out += rich(1.3, *[done(lambda q=q, w=w, i=i: spike(both, [(s * x, y, z) for x, y, z in q], [w, w * 1.05, w * .62, .0005], [w * .5, w * .46, w * .26, .0004], (0, .1, 1), steel(.25, .04), 115 + i, n=60)) for i, (q, w) in enumerate((([(.246, 1.585, .046), (.242, 1.655, .046), (.222, 1.740, .040), (.184, 1.832, .030)], .030), ([(.284, 1.555, .020), (.298, 1.625, .020), (.300, 1.690, .018), (.280, 1.752, .016)], .029), ([(.200, 1.630, .000), (.190, 1.680, -.006), (.172, 1.724, -.010), (.146, 1.758, -.014)], .022), ([(.262, 1.570, -.050), (.272, 1.632, -.060), (.264, 1.692, -.066), (.240, 1.744, -.072)], .024)))])
    for i, (x, y, z, dx, dy, dz, l, w) in enumerate(((.296, 1.505, .030, .92, -.20, .15, .060, .0200), (.288, 1.436, .030, .80, -.55, .15, .060, .0200), (.296, 1.560, -.036, .9, .15, -.3, .052, .0170), (.284, 1.450, -.046, .7, -.6, -.35, .050, .0170))): out.append(thorn(both, (s * x, y, z), (s * dx, dy, dz), l, w, 120 + i, (0, .12, 0)))
    return out

# ---------------------------------------------------------------- arms and hands
def arms(B, s, n):
    S = B.A[s]; X = s * AX; ar, el, ha = 'arm' + n, 'elbow' + n, 'hand' + n; out = []
    U = Sec([(1.45, .060, .056, .064, .064), (1.36, .058, .053, .062, .062), (1.29, .054, .050, .058, .058), (1.245, .053, .049, .056, .058), (1.18, .054, .049, .056, .054), (1.10, .047, .043, .048, .047), (1.03, .039, .036, .041, .041), (.98, .036, .034, .040, .040)], X, s, 2.1); chev = [[(.36, .10), (.50, .02), (.64, .10)], [(.36, .10), (.30, .55)], [(.38, .62), (.52, .52), (.66, .62)], [(.38, .62), (.33, .95)]]
    out.append(plate(ar, U, (-150, 210), 1.440, [(0, 1.330), (.5, 1.322), (1, 1.330)], (.004, .008, .010), 140, step=.0022, seams=[[(.32 + .5 * (u - .32), v) for u, v in l] for l in chev], w=.0015, coat=steel(.35, -.04)))
    out.append(plate(ar, U, (-180, 180), 1.338, [(0, 1.296), (.5, 1.286), (1, 1.296)], (.010, .015), 142, step=.0022, coat=WORN))
    # The forearm: a shell that climbs to a point over the elbow, and a second one that ends half way.
    vein = [curve([(.36, .22), (.41, .36), (.37, .50), (.43, .64), (.40, .92)]), curve([(.41, .36), (.47, .40)]), curve([(.43, .64), (.49, .58), (.52, .44)])]
    out.append(plate(el, U, (-180, 180), [(0, 1.226), (.24, 1.214), (.40, 1.232), (.5, 1.290), (.60, 1.232), (.76, 1.226), (1, 1.226)], [(0, 1.000), (.25, .992), (.5, 1.004), (1, 1.000)], (.005, .010, .010, .008), 146, step=.0017, coat=steel(.40), seams=vein, w=.0023, keel=[(.5, .006, .10)]))
    out.append(plate(el, U, (28, 152), [(0, 1.200), (.3, 1.214), (.5, 1.262), (.7, 1.214), (1, 1.200)], [(0, 1.120), (.3, 1.080), (.5, 1.040), (.7, 1.080), (1, 1.120)], lambda u, v: .014 + .012 * np.sin(np.pi * np.clip(u, 0, 1)), 148, step=.0018, sides='tblr', coat=WORN, keel=[(.5, .010, .20)], seams=[curve([(.22, .30), (.36, .52), (.42, .80)])], w=.0022))
    for i, (y, l, w, z) in enumerate(((1.262, .092, .0210, .012), (1.236, .066, .0180, -.026), (1.176, .066, .0190, .006), (1.120, .058, .0170, .004), (1.064, .052, .0150, .002))): p = U.at(np.array(rad(90 - z * 500)), np.array(y), .018); out.append(thorn(el, p, (s * .52, .88, z * 3), l, w, 152 + i, (s * .18, 0, 0), face=(0, .2, 1)))
    out.append(plate(el, U, (-180, 180), 1.012, twin([(0, .968), (.25, .974), (.5, .960)]), (.010, .018), 158, step=.0019, coat=WORN)); out += rich(1.4, hand_(s, n, lambda m, seed=0: gauntlet(m)))
    out += [knuckles(s, n, i) for i in range(3)]; return out
def gauntlet(m):
    """A glove of small plates."""
    b = m.bumps(4); k = (m.v[:, 1] / .0125 + .4 * np.sin(m.v[:, 2] * 120)); f = np.abs(k - np.round(k)); m.push(-.0010 * smooth(f, .14, .03)); steel(.55, .02, 4)(m, 160); m.paint('#02030a', .8 * smooth(f, .12, .04)); m.paint('#02030a', .85 * smooth(-b, .0005, .0013)); return m
def knuckles(s, n, i):
    y, w, l = ((-.002, .033, .036), (-.030, .038, .034), (-.056, .040, .028))[i]
    def f(): m = badge('hand' + n, outline([(0, -l, .06), (w * .85, -l * .3, -.08), (w, l * .55, .05)], True), lambda u, v, h: np.stack([s * AX + s * (.0225 + .0012 * (2 - i) + h - 3.0 * u * u), tk.WRIST - .066 + y + v, -.004 + u], -1), .0048, .5, 0, steel(.45, .04), 162 + i, .04, vox=.0014); m.final = True; return m
    return f

# ---------------------------------------------------------------- the hips
def girdle(B):
    """The corset that ends in a point, and the crescents that go round to the hips."""
    out = []; both = [1, -1]
    P = [curve([(k * .048, 1.172), (k * .040, 1.110), (k * .012, 1.050), (0, 1.022)]) for k in both]; Q = [curve([(k * .070, 1.150), (k * .058, 1.100), (k * .026, 1.030), (0, .985)]) for k in both]
    def paint(m): q = m.v[:, :2]; f = far(q, P + Q); m.push(-.0018 * smooth(f, .0036, .0006) * m.face); m.paint('#02030a', .85 * smooth(f, .0026, .0008) * m.face); m.paint('#8a97b2', .35 * smooth(np.abs(f - .0052), .0024, .0006) * m.face); seam(m, np.where(m.face, far(q, [curve([(k * .092, 1.196), (k * .086, 1.160), (k * .094, 1.120)]) for k in both]), 9), .0016)
    out += rich(1.4, plate(core_w, TS, (-56, 56), twin([(0, 1.236), (.14, 1.206), (.24, 1.192), (.33, 1.164), (.40, 1.176), (.46, 1.206), (.5, 1.222)]), twin([(0, 1.090), (.20, 1.052), (.38, .985), (.47, .925), (.5, .905)]), lambda u, v: .020 + .014 * np.sin(np.pi * np.clip(v, 0, 1)) + .010 * np.clip(1 - np.abs(u - .5) / .2, 0, 1), 170, th=.008, step=.0018, sides='tb', coat=steel(.40, .04), keel=[(.5, .012, .10)], after=paint))
    for s in both:
        S = SIDE[s]
        for i, (t, b, l) in enumerate((((1.176, 1.196, 1.214), (1.110, 1.120, 1.140), .012), ((1.120, 1.140, 1.156), (1.052, 1.058, 1.082), .018), ((1.064, 1.080, 1.100), (1.000, .996, 1.022), .024))):
            out.append(plate(core_w, S, (34 - 4 * i, 180), [(0, t[0]), (.4, t[1]), (1, t[2])], [(0, b[0]), (.25, b[1] - .012), (.45, b[1] + .006), (.7, b[1] - .008), (1, b[2])], lambda u, v, l=l: l + .012 * np.sin(np.pi * np.clip(v, 0, 1)), 172 + i, th=.008, step=.0022, sides='tblr', coat=WORN if i < 2 else IRON, after=(lambda m: seam(m, np.where(m.face, (1 - m.uv[:, 1]) * m.size[1], 9), .0018, smooth(m.uv[:, 0], .62, .45), 1.6)) if i == 1 else None))
        for i, (a, y, l, w, up) in enumerate(((72, 1.176, .078, .0230, 1.0), (84, 1.104, .086, .0250, .75), (112, 1.150, .060, .0190, .9), (128, 1.080, .062, .0190, .6), (60, 1.030, .058, .0190, -.5))): p = S.at(np.array(rad(a)), np.array(y), .020); out.append(thorn(core_w, p, (s * math.sin(rad(a)), up, math.cos(rad(a)) * .7), l, w, 176 + i, (0, .20, 0)))
        # The curled ram's horn that closes the belt at each side.
        c = S.at(np.array(rad(44)), np.array(1.020), .034); out.append(done(lambda s=s, c=c: spike('hips', [tuple(c + A(s * .046 * (1 - t * .55) * math.sin(-.6 + t * 4.6), .046 * (1 - t * .55) * math.cos(-.6 + t * 4.6) - .012, -.022 * math.sin(-.6 + t * 4.6))) for t in np.linspace(0, 1, 9)], [.017, .0175, .015, .011, .0008], [.013, .0135, .011, .008, .0008], (s * .5, 0, 1), steel(.45, .03), 182, n=64)))
    return out
SK = Sec([(1.12, .148, .148, .118, .122), (1.00, .176, .176, .136, .142), (.85, .200, .200, .150, .164), (.70, .218, .218, .160, .182), (.50, .232, .232, .168, .196), (.30, .240, .240, .172, .204)], 0, 1, 2.15); SKS = {s: Sec(SK.rows, 0, s, 2.15) for s in (1, -1)}
def tabard(B):
    """The long apron of embossed hide, with its spine and its feathers, over the skirts."""
    T = Sec([(1.10, .150, .150, .134, .1), (.95, .156, .156, .150, .1), (.75, .160, .160, .168, .1), (.50, .164, .164, .180, .1), (.30, .168, .168, .186, .1)], 0, 1, 2.2); w = lambda m: sway(m, .22); out = []
    def emboss(m):
        q = (m.uv - A(.5, 0)) * A(m.size); x, y = np.abs(q[:, 0]), q[:, 1]; L = m.size[1]; F = m.face
        for (y0, y1, wide, pitch) in ((.03 * L, .34 * L, .078, .0175), (.62 * L, .93 * L, .046, .0150)):                                                                                  # feathers in V
            k = (y + 1.05 * x) / pitch; f = k - np.floor(k); on_ = smooth(y, y0 - .01, y0 + .01) * smooth(y, y1, y1 - .03) * smooth(x, wide, wide - .006) * F; m.push(.0026 * on_ * (f - .4)); m.paint('#020206', .85 * on_ * smooth(np.minimum(f, 1 - f), .14, .03)); m.paint('#59606f', .40 * on_ * smooth(np.abs(f - .80), .14, .02))
        a = (q[:, 0] + q[:, 1]) / .0062; b = (q[:, 0] - q[:, 1]) / .0062; g = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))); leaf = smooth(x, .075, .070) * smooth(y, .28 * L, .34 * L) * F; m.push(-.0009 * leaf * smooth(g, .20, .05)); m.paint('#020206', .6 * leaf * smooth(g, .18, .06))
        ln = [curve([(x_ * k, y_ * L) for x_, y_ in l]) for k in (1, -1) for l in ([(.070, .30), (.060, .36), (.030, .46), (.012, .56)], [(.072, .46), (.052, .47), (.040, .56), (.016, .68)], [(.080, .58), (.060, .57), (.052, .68), (.040, .82), (.004, .95)], [(.026, .30), (.020, .38), (.006, .44)], [(.030, .60), (.024, .70), (.008, .76)])]
        d = np.where(F, far(np.stack([q[:, 0], q[:, 1]], 1), ln), 9); m.push(.0036 * smooth(d, .0042, .0008)); m.paint('#020206', .85 * smooth(np.abs(d - .0052), .0022, .0006)); m.paint('#8d96aa', .55 * smooth(d, .0026, .0008)); spine = smooth(x, .0070, .0030) * smooth(y, .24 * L, .32 * L) * smooth(y, .92 * L, .80 * L) * F; m.push(spine * (.0050 + .0025 * np.sin(y * 210))); m.paint('#6c7486', .4 * spine * smooth(np.sin(y * 210), .2, .9))
        hem = smooth(x, .080, .084) * F; m.push(-.0012 * smooth(np.abs(x - .081), .0024, .0006) * F); m.paint('#020206', .8 * smooth(np.abs(x - .081), .0022, .0008) * F)
    out += rich(1.7, done(lambda: lame(w, T, (-33, 33), 1.040, [(0, .455), (.07, .440), (.15, .385), (.20, .430), (.28, .425), (.40, .405), (.52, .395), (.62, .345), (.70, .395), (.84, .440), (1, .470)], lambda u, v: .006 + .010 * v + .004 * np.sin(u * 9 + v * 2) * v, th=.006, trim=0, coat=hide, seed=200, step=.0014, shade_=False, after=emboss)))
    for i, y in enumerate((.735, .655, .575, .515)): p = T.at(np.array(0.), np.array(y), .018); out.append(done(lambda p=p, i=i: spike(w, [tuple(p + A(0, .020, -.006)), tuple(p + A(0, 0, .006)), tuple(p + A(0, -.034, .010))], [.0075, .0065, .0004], [.0075, .0060, .0004], (0, 0, 1), steel(.2, .06), 205 + i, n=24)))
    return out
def skirts(B, s, n):
    """Leaves of dark iron and torn cloth, longer behind."""
    S = SKS[s]; w = lambda m: sway(m, .88); out = []
    cloth_ = lambda m, seed=0, tone=0.0: (hide(m, seed, tone - .06), m.rgb.__imul__(A(.80, .86, 1.12)))[0]
    def folds(k): return lambda u, v: .004 + (.004 + .012 * v) * np.sin(u * k + 1.3 * np.sin(v * 3)) + .012 * v
    out.append(done(lambda: lame(w, S, (14 if s < 0 else 44, 180), 1.070, [(0, .470), (.05, .420), (.09, .455), (.13, .390), (.17, .520), (.25, .545), (.33, .500), (.42, .560), (.52, .520), (.62, .575), (.72, .505), (.84, .555), (.93, .480), (1, .540)], folds(24), th=.0045, trim=0, coat=cloth_, seed=210 + s, step=.0034, shade_=False)))
    for i, (a0, a1, tip, y, l, sd) in enumerate(((24 if s < 0 else 46, 66 if s < 0 else 78, .62, .555 if s < 0 else .640, .014, 1), (54, 100, .72, .640, .020, 2), (88, 138, .60, .610, .016, 3), (126, 176, .50, .600, .012, 4))):
        out.append(plate(w, S, (a0, a1), 1.050, [(0, y + .20), (tip * .55, y + .085), (tip, y), (tip + (1 - tip) * .45, y + .12), (1, y + .22)], lambda u, v, l=l: l + .010 * v + .010 * np.sin(np.pi * np.clip(u, 0, 1)), 214 + i, th=.0058, step=.0026, sides='tblr', keel=[(tip, .010, .30)], coat=steel(.10, -.06), seams=[curve([(tip * .5, .30), (tip * .62, .55), (tip * .9, .80)])] if i == 0 else (), w=.0012))
    p = S.at(np.array(rad(74)), np.array(.965), .034); out.append(thorn(w, p, (s * .55, -.85, .18), .130, .0240, 220, (s * -.08, 0, 0), steel(.25))); return out

# ---------------------------------------------------------------- legs
def legs_(B, s, n):
    X = s * HX; hp, kn, an = 'hip' + n, 'knee' + n, 'ankle' + n; out = []; mid = lambda m: weigh(m, **{hp: np.full(len(m.v), .25), kn: np.full(len(m.v), .75)})
    S = Sec([(1.04, .102, .078, .104, .108), (.92, .106, .078, .110, .102), (.80, .098, .073, .103, .093), (.70, .084, .066, .090, .080), (.60, .070, .061, .080, .068), (.54, .068, .059, .076, .072), (.46, .073, .059, .066, .090), (.38, .068, .055, .060, .085), (.28, .053, .047, .051, .063), (.18, .041, .039, .044, .046), (.10, .044, .042, .054, .052)], X, s, 2.1)
    # The thigh: dark blue muscle of iron with ribs of light on its outside.
    ribs = [curve([(u0, v0), (u0 + .10, v0 - .030), (u0 + .19, v0 - .110)]) for u0, v0 in ((.44, .34), (.43, .46), (.42, .57), (.42, .68), (.43, .79), (.45, .89))]; ribs2 = [curve([(.28, v0), (.23, v0 - .02), (.18, v0 - .09)]) for v0 in (.40, .56, .72, .86)]
    out.append(plate(hp, S, (-180, 180), 1.030, [(0, .590), (.5, .575), (1, .590)], lambda u, v: .004 + .004 * np.abs(np.sin(v * 13 + u * 3)), 230, step=.0026, seams=[[(.5 + (u - .5) * 1.0, v) for u, v in l] for l in ribs + ribs2], w=.0026, coat=NAVY, sides='b'))
    for i, (t, b, l) in enumerate(((.850, .690, .010), (.760, .610, .013))): out.append(plate(hp, S, (-74, 96), twin([(0, t - .03), (.5, t)]), twin([(0, b + .05), (.25, b + .030), (.5, b - .012)]), (l - .004, l, l + .004), 232 + i, step=.0024, keel=[(.5, .010, .16)], coat=steel(.7, .01), sides='tblr'))
    # The knee: a leaf that ends in a point, over a V.
    out.append(plate(mid, S, (-84, 96), twin([(0, .585), (.25, .632), (.5, .668)]), twin([(0, .540), (.25, .510), (.5, .452)]), lambda u, v: .012 + .022 * np.sin(np.pi * np.clip(v, 0, 1)) * np.sin(np.pi * np.clip(u, 0, 1)), 236, step=.0019, keel=[(.5, .014, .16)], coat=steel(.55, .04), sides='tblr', seams=[curve([(.30, .20), (.36, .50), (.5, .80)]), curve([(.70, .20), (.64, .50), (.5, .80)])], w=.0020))
    for k in (1, -1): out.append(thorn(mid, S.at(np.array(rad(80 * k)), np.array(.590), .014), (s * k * .75, .70, -.10), .046, .0170, 238))
    # The greave, with the Y of light on the shin, and the pointed cuff over the foot.
    Y_ = [curve([(.36, .06), (.40, .20), (.47, .33), (.5, .42)]), curve([(.64, .06), (.60, .20), (.53, .33), (.5, .42)]), [(.5, .42), (.495, .60), (.5, .80)], curve([(.40, .20), (.36, .34), (.37, .50)]), curve([(.60, .20), (.64, .34), (.63, .50)])]
    out.append(plate(kn, S, (-180, 180), twin([(0, .520), (.25, .545), (.36, .560), (.5, .520)]), .120, (.005, .008, .008, .007, .006), 240, step=.0022, keel=[(.5, .014, .09)], coat=steel(.72, .02), seams=Y_, w=.0024))
    out.append(plate(kn, S, (-100, 116), twin([(0, .420), (.5, .385)]), twin([(0, .330), (.25, .300), (.5, .235)]), (.010, .013, .014), 242, step=.0022, keel=[(.5, .014, .14)], coat=steel(.60, .03), sides='tblr'))
    out.append(plate(kn, S, (-180, 180), twin([(0, .200), (.25, .196), (.5, .236)]), twin([(0, .118), (.22, .108), (.36, .120), (.5, .168)]), (.008, .014, .026), 244, step=.0020, coat=steel(.60, .05))); return out + rich(1.2, *sabaton(s, n))
def sabaton(s, n):
    """A pointed shoe of four plates with a sharp ridge."""
    an, to = 'ankle' + n, 'toe' + n; c_, d_ = math.cos(SPLAY), math.sin(SPLAY); W = lambda a, y, z: np.stack(np.broadcast_arrays(s * (ANKLE[0] + a * c_ + z * d_), y, z * c_ - a * d_), -1)
    def boot():
        Z = [-.098, -.084, -.050, 0, .040, .080, .120, .160, .205, .248]; z = np.linspace(-.098, .248, int(300 / clay_draft())); w, t, b = (np.interp(z, Z, v) for v in ([.014, .033, .042, .046, .050, .054, .052, .041, .022, .0012], [.080, .112, .142, .162, .138, .108, .084, .062, .038, .0080], [0, 0, 0, 0, 0, 0, 0, 0, .001, .003])); ker = np.hanning(15) / np.hanning(15).sum(); w, t = (np.convolve(np.pad(q, 7, mode='edge'), ker, 'valid') for q in (w, t)); k = int(150 / clay_draft()); f = np.linspace(0, 2 * np.pi, k, endpoint=False); X = np.sin(f)[None] * w[:, None]; up = np.cos(f)[None]
        Y = np.where(up > 0, b[:, None] + .010 + (t - b - .010)[:, None] * np.maximum(up, 0) ** .92, b[:, None] + .010 * (1 + np.minimum(up, 0))); Y += .014 * np.clip(1 - np.abs(X) / .022, 0, 1) * (up > 0) * smooth(z, .0, .05)[:, None]; i = np.arange(len(z) * k).reshape(len(z), k); q = np.stack([v.ravel() for v in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])], 1); m = Mesh(W(X, Y, z[:, None]).reshape(-1, 3).astype(np.float32), q)
        if (m.n[:, 1] * (Y.ravel() - .04)).mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
        zz, xx, yy = np.repeat(z, k), X.ravel(), Y.ravel(); h = zz + .55 * (t.repeat(k) - yy) - .30 * np.abs(xx); high = smooth(yy, .010, .018); lines = (.020, .072, .122, .172)
        for z0 in lines: d = h - z0; m.push(.0068 * smooth(d, .001, -.001) * smooth(d, -.048, -.004) * high)
        steel(.75, .05)(m, 262)
        for z0 in lines: d = h - z0; m.paint('#5f6f92', .40 * high * smooth(np.abs(d + .0020), .0022, .0008)); m.paint('#02030a', .92 * high * smooth(np.abs(d - .0014), .0019, .0006))
        m.paint('#02030a', .85 * smooth(yy, .012, .008)); a = smooth(zz, .105, .150); return weigh(m, **{an: 1 - a, to: a})
    return [done(boot)]
def clay_draft(): import clay; return clay.DRAFT

# ---------------------------------------------------------------- the shield: traced on the picture, 2.5 times enlarged
sx, sy = (lambda x: (x / 2.5 + 28 - 220) * .002135), (lambda y: (540 - y / 2.5 - 254) * .002135)
shield_at = lambda pts: [(sx(x), sy(y)) for x, y in pts]
RIM = [(62, 1530), (72, 1330), (96, 1120), (140, 940), (178, 760), (196, 560), (214, 400), (250, 260), (300, 110), (372, -90), (388, 20), (400, 120), (424, 170), (452, 96), (470, 150), (500, 172), (548, 120), (566, 60), (596, 110), (640, 40), (664, -30), (690, 40), (745, -20), (750, 60), (770, 130), (748, 190), (742, 300), (766, 420), (792, 520), (830, 640), (838, 700), (872, 768), (862, 850), (800, 920), (690, 985), (640, 1010), (560, 1150), (500, 1270), (424, 1330), (404, 1390), (330, 1450), (200, 1510)]
S_FIRE = [(410, -90), (345, 60), (348, 200), (358, 340), (292, 410), (256, 520), (258, 650), (244, 780), (226, 900), (196, 1030), (240, 930), (262, 800), (290, 735), (330, 705), (362, 692), (346, 610), (400, 570), (386, 480), (392, 420), (440, 400), (500, 380), (560, 330), (602, 250), (628, 200), (660, 205), (672, 280), (702, 370), (732, 450), (752, 560), (796, 690), (836, 706), (826, 590), (792, 520), (762, 420), (738, 310), (750, 140), (745, 20), (640, 90), (560, 170), (470, 190), (420, 120)]
S_TIP = [(56, 1520), (70, 1400), (92, 1330), (131, 1236), (136, 1320), (122, 1400), (112, 1530)]
S_BARB = [(872, 768), (862, 850), (800, 920), (648, 996), (700, 920), (762, 850), (752, 820), (802, 824), (842, 792)]
S_EYES = [[(628, 510), (654, 474), (714, 467), (674, 511)], [(660, 613), (690, 588), (750, 585), (716, 616)]]
S_LINES = [([(588, 498), (540, 503), (512, 545), (514, 585), (536, 625), (562, 622), (584, 570), (576, 532), (600, 590), (626, 670), (640, 770), (676, 862), (588, 922), (540, 990), (468, 1105), (440, 1190), (398, 1252)], 1.25), ([(492, 860), (446, 828), (376, 840), (326, 888), (322, 928), (296, 958), (270, 1040), (236, 1130), (218, 1250), (216, 1330), (168, 1392), (150, 1450)], .9), ([(352, 1090), (416, 1064), (404, 1130), (380, 1190), (332, 1250), (306, 1312)], .9), ([(310, 1164), (330, 1146), (362, 1140)], .7), ([(276, 1272), (300, 1240)], .7), ([(180, 1420), (206, 1388), (240, 1384)], .7), ([(170, 1060), (136, 1120), (104, 1186)], .7), ([(218, 560), (222, 606)], .9), ([(536, 625), (516, 690), (508, 750)], .6), ([(440, 440), (462, 540), (470, 610)], .6), ([(400, 190), (430, 215), (470, 190), (520, 200)], .7), ([(430, 215), (420, 265), (450, 285), (500, 270), (524, 290)], .7), ([(470, 190), (480, 235), (500, 270)], .6)]
def shield():
    """An iron leaf as tall as a man. Its outer side is a thick rim like burnt wood, and in the middle there is a hooded thing with two eyes. `place` bends it round the arm."""
    P = outline(shield_at(RIM)); C = A(SHIELD); bone = 'escudo'; place = lambda u, v, h: np.stack([C[0] + u, C[1] + v, C[2] + h - .95 * (u - .06) ** 2 - .05 * v * v], -1)
    def front(m, e):
        q = m.flat[:, :2]; p = np.stack([((q[:, 0] / .002135) + 192) * 2.5, (286 - q[:, 1] / .002135) * 2.5], 1).astype(np.float32); up = smooth(m.flat[:, 2], -.004, .004); K = 1000.
        left = far(p, [RIM[:10]]); rim_ = smooth(left, 74, 58) * up; grain = noise(np.stack([left * .11, p[:, 1] * .010, np.zeros(len(p))], 1).astype(np.float32), 1, 7); m.push(rim_ * (.0100 * np.maximum(np.sin(np.pi * np.clip(left / 74, 0, 1)), 0) ** .6 + .0030 * grain)); steel(.05, .10)(m, 300); w_ = Mesh(m.v, m.q); w_._n = m.n; w_.rgb, w_.orm = m.rgb.copy(), m.orm.copy(); steel(.65, -.13)(m, 301); m.rgb = lerp(m.rgb, w_.rgb, rim_[:, None]).astype(np.float32); m.paint('#02030a', .8 * rim_ * smooth(grain, .18, .42)); m.paint('#02030a', .9 * up * smooth(np.abs(left - 72), 7, 2))
        # the glow of the hall behind the hooded thing, and its shape
        I = lambda poly: 1000 * inside(np.asarray(poly, np.float32) / 1000, p[:, 0] / 1000, p[:, 1] / 1000); f = I(S_FIRE); air = up * (1 - rim_ * .7) * smooth(f, -105, -4) * smooth(p[:, 1], 860, 700); air = air * (1 - rim_); m.paint('#071a8c', .85 * air); m.paint('#1446e6', .60 * smooth(f, -34, -2) * up * (1 - rim_)); m.orm[:, 0] = np.maximum(m.orm[:, 0], .30 * air); cloud = smooth(fbm(np.concatenate([p * .012, np.zeros((len(p), 1))], 1).astype(np.float32), 1, 4, 11), .0, .4) * smooth(p[:, 1], 420, 560) * smooth(p[:, 1], 900, 760) * smooth(p[:, 0], 420, 520) * up; m.paint('#0f5fae', .55 * cloud); m.orm[:, 0] = np.maximum(m.orm[:, 0], .22 * cloud)
        rock = I([(600, 340), (640, 420), (636, 560), (600, 600), (640, 740), (500, 740), (380, 740), (470, 640), (480, 520), (440, 420), (520, 390)]); k = smooth(rock + 12 * noise(m.v, 26, 13), -8, 10) * up; m.push(.0042 * k); m.paint('#06070f', .88 * k); m.orm[:, 0] *= 1 - .92 * k; m.paint('#3a4056', .30 * k * smooth(noise(m.v, (40, 13, 40), 15), .1, .4))
        blaze(m, np.where(up > .5, f, -900), 26, np.stack([p[:, 0], -p[:, 1]], 1) * .017, 21)
        for poly, sd in ((S_TIP, 23), (S_BARB, 25)): blaze(m, np.where(up > .5, I(poly), -900), 16, np.stack([p[:, 0], -p[:, 1]], 1) * .020, sd)
        for poly in S_EYES: d = I(poly); k = up * smooth(d, -2, 3); m.paint(BLUE, up * smooth(d, -16, 0)); m.paint('#eaffff', k); m.orm[:, 0] = np.maximum(m.orm[:, 0], .97 * k)
        for l, w in S_LINES: seam(m, np.where(up > .5, far(p, [curve(l)]) * .00086, 9), .0026 * w, 1.0, 1.0)
        chip = smooth(noise(m.v, 30, 17), .30, .55) * smooth(e, .016, .003) * up; m.push(-.0022 * chip)
    out = [lambda: badge(bone, P, place, .016, .60, 0, lambda m, seed=0, tone=0: m, 300, 0, vox=.0027, foot=.006, lip=.004, after=front)]
    for i, (y, x0, x1) in enumerate(((.30, -.17, .22), (.02, -.21, .25), (-.27, -.24, .11))): out.append(tube([tuple(place(np.array(lerp(x0, x1, t)), np.array(y), np.array(-.014))) for t in np.linspace(0, 1, 7)], .012, steel(.3, -.24), bone, 306 + i, 40, 10))
    for x in (-.06, .10): out.append(tube([tuple(place(np.array(x), np.array(y), np.array(-.014))) for y in np.linspace(.30, -.27, 7)], .010, steel(.3, -.24), bone, 309, 40, 10))
    for i, y in enumerate((.270, .140)): out.append(tube([(C[0] + dx, C[1] + y, C[2] + dz) for dx, dz in ((.012, -.022), (.018, -.090), (.080, -.175), (.142, -.090), (.148, -.022))], .0095, hide, bone, 311 + i, 40, 10))
    for i, (x, y, dx, dy, l, w) in enumerate(((196, 500, -.35, .95, .120, .020), (120, 1040, -.45, .9, .070, .015), (420, 1380, .95, -.10, .050, .016), (300, 120, -.5, .85, .085, .018))): u, v = shield_at([(x, y)])[0]; out.append(thorn(bone, place(np.array(u), np.array(v), np.array(.004)), (dx, dy, 0), l, w, 315 + i, coat=steel(.35, .03), face=(0, 0, 1)))
    return [done(j) for j in rich(1.15, out[0]) + out[1:]]

# ---------------------------------------------------------------- the axe, looking up from the grip. The great bit looks to +X
def axe():
    w = 'zurda'; coat = steel(.20, -.02); out = [haft(-.215, .430, .0165, coat, 330, w, Z_, 16)]
    def cord(m, *_): p = m.v - A(Z_(0, 0)); hide(m, 332); a = np.arctan2(p[:, 0], p[:, 2]); f = (p[:, 1] / .017 + a / (2 * np.pi)) % 1; m.push(.0024 * np.sin(np.pi * f) ** .7); return m.paint('#02030a', .9 * smooth(np.minimum(f, 1 - f), .14, .04))
    out += [tube([Z_(0, -.17), Z_(0, 0), Z_(0, .135)], .0185, cord, w, 334, 130, 18), ring(-.185, .024, .026, coat, w, Z_, 335), ring(.145, .025, .022, coat, w, Z_, 336)]
    BIT = [(.018, .205, .05), (.070, .150, -.10), (.150, .165, -.08), (.236, .245, -.05), (.262, .335, -.06), (.240, .440, .10), (.185, .438, .08), (.120, .505, .10), (.070, .470, .05), (.018, .430)]; TOP = [(-.018, .215, .05), (-.060, .215, .10), (-.096, .140, .12), (-.180, .128, -.04), (-.262, .180, -.06), (-.318, .300, .14), (-.240, .306, .06), (-.190, .345, .05), (-.110, .400, .05), (-.060, .395, .04), (-.018, .420)]
    def bit(pts, seed, edge0, edge1, lines):
        def paint(m, e):
            x, y = m.flat[:, 0], m.flat[:, 1]; up = smooth(m.flat[:, 2], -.002, .002); a = np.abs(x); d = (a - edge0) + .030 * noise(m.v, 24, seed) + .35 * smooth(e, .030, .0) * (edge1 - edge0); hot = smooth(d, 0, edge1 - edge0); blaze(m, (d - .55 * (edge1 - edge0)), .05, np.stack([y * 26, a * 22], 1), seed); seam(m, np.where(up > .5, far(m.flat[:, :2], [curve(l) for l in lines]), 9), .0024)
        def f():
            P = outline(pts); front = badge(w, P, lambda u, v, h: np.stack([ZURDA[0] + u, ZURDA[1] + v, ZURDA[2] + h], -1), .024, .42, 0, steel(.35, -.07), seed, 0, vox=.0017, foot=.0, lip=.0010, after=paint); return front
        def g():
            P = outline(pts); return badge(w, P, lambda u, v, h: np.stack([ZURDA[0] + u, ZURDA[1] + v, ZURDA[2] - h], -1), .024, .42, 0, steel(.35, -.07), seed, 0, vox=.0017, foot=.0, lip=.0010, after=paint)
        return [f, g]
    out += rich(1.5, *bit(BIT, 340, .196, .262, [[(.050, .230), (.090, .262), (.110, .238), (.150, .262), (.176, .250)], [(.070, .300), (.112, .322), (.140, .296), (.190, .318)], [(.120, .420), (.160, .398), (.200, .404)], [(.110, .450), (.150, .430), (.196, .436)]]), *bit(TOP, 344, .196, .262, [[(-.070, .300), (-.110, .280), (-.150, .286)], [(-.060, .340), (-.090, .330)]]))
    # The socket: three collars, and the thorns.
    for i, (y, r) in enumerate(((.215, .036), (.300, .043), (.385, .038))): out.append(tube([Z_(0, y - .036), Z_(0, y - .015), Z_(0, y + .015), Z_(0, y + .036)], [r * .60, r * .70, r * .69, r * .58], steel(.25, -.24), w, 348 + i, 24, 6))
    for i, (x, y, dx, dy, l, w_) in enumerate(((0, .440, 0, 1, .085, .022), (-.080, .390, -.5, .85, .060, .017), (-.130, .362, -.7, .7, .048, .015), (.034, .205, .8, -.6, .058, .016), (-.040, .205, -.75, -.6, .052, .015), (0, -.205, 0, -1, .060, .020))): out.append(thorn(w, Z_(x, y), (dx, dy, 0), l, w_, 352 + i, coat=coat, face=(0, 0, 1)))
    return [done(j) for j in out]

def under(m, seed=0, tone=0.0): return steel(.9, -.08)(m, seed, tone)
def design():
    B = folk(1.10, sex='hombre', ax=AX); B.excuse = ('neck', 'head', 'crown', 'fingers', 'shoulder', 'waist', 'hips')
    groups = dict(cuerpo=lambda: trunk(B, under, muscle=0) + both_(lambda s, n: [arm_(B, s, n, mail, muscle=0), leg_(B, s, n, under, muscle=0)]), casco=helm, pecho=lambda: breast(B), hombros=lambda: both_(shoulder), brazos=lambda: both_(lambda s, n: arms(B, s, n)), cinto=lambda: girdle(B), delantal=lambda: tabard(B), faldas=lambda: both_(lambda s, n: skirts(B, s, n)), piernas=lambda: both_(lambda s, n: legs_(B, s, n)), escudo=shield, hacha=axe)
    pick = os.environ.get('PICK', '').split() if LOOK else []; return [j for k, f in groups.items() if not pick or k in pick or k == 'cuerpo' for j in f()]        # PICK="casco hacha" draws only those over the body

if __name__ == '__main__': bake('iron', design, tris=110000, size=3072, rough=True, free=True, hang={'escudo': ('elbowR', SHIELD, True)})
