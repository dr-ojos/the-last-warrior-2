"""The shadow guard of Ren: what the swordsman (soldado.py) and the lancer (batallon.py) share. Tall, with a deep chest and a
solid waist, in dark blue steel with silver edges. The game adds the cyan light, the fire and the cape.
The rest pose matches GUARD in src/guard-frame.ts."""
from armour import *

HIP, CH, SX, SY, EL, WR, HX, HY, KN, AN, HEAD = 1.166, 1.212, .218, 1.584, 1.312, 1.050, .093, 1.112, .630, .136, (0, 1.742, .010)
J = dict(hips=at(0, HIP, 0), torso=at(0, CH, 0), head=at(*HEAD), helmA=at(*HEAD), helmB=at(*HEAD), helmC=at(*HEAD), skirt=at(0, 1.110, -.105), tabard=at(0, 1.120, .105), blade=at(-SX, WR - .06, 0))
for s, n in ((1, 'L'), (-1, 'R')):
    J['arm' + n] = J['shoulder' + n] = at(s * SX, SY, 0); J['elbow' + n] = at(s * SX, EL, 0); J['wrist' + n] = at(s * SX, WR, 0); J['hip' + n] = at(s * HX, HY, 0); J['knee' + n] = at(s * HX, KN, 0); J['foot' + n] = at(s * HX, AN, 0)
H = lambda x, y, z: (HEAD[0] + x, HEAD[1] + y, HEAD[2] + z)
both = lambda f: [x for s in (1, -1) for x in f(s)]
Z = .34; NAVY = ['#070912', '#0c1020', '#141a30', '#1f2844']

def steel(m, size, seed, near=None, tone=0.0):
    """Dark blue steel, brushed and cut by blades. Silver only where an edge is worn, ink in the joints."""
    p = m.v; q = p / size; far = near if near is not None else np.full(len(p), 9.0, np.float32); s = size
    gash = smooth(noise(q @ turn(.5, .6, .9), (3.2, 60, 14), seed + 6), .66, .84) * smooth(noise(q, 3.1, seed + 7), .1, .4); m.push(s * (.0030 * fbm(q, 4.5, 3, seed + 1) - .010 * gash)); b = m.bumps(5) / s
    m.ramp(.48 + tone + .30 * fbm(q, 2.6, 4, seed + 3) + .10 * fbm(q, (70, 9, 70), 2, seed + 2), ['#1b1f33', '#2b3150', '#41496c', '#5d678c']); m.paint('#0a0c18', .55 * smooth(fbm(q, 3.4, 4, seed + 4), .16, .50))
    worn = np.maximum(smooth(b, .0010, .0046), smooth(far / s, .026, .008) * smooth(fbm(q, 9, 3, seed + 8), -.55, .0)); m.paint('#9aa5c4', .82 * worn); m.paint('#c3cce2', .5 * smooth(gash, .4, .9)); m.paint('#04050b', .85 * smooth(-b, .0007, .0046))
    return m.finish(rough=.46, metal=.55).finish(rough=.28, metal=.95, mask=worn)
dusk = lambda m, size, seed, near=None, tone=0.0: steel(m, size, seed, near, tone - .24)
def suit(m, seed=0):
    """Fine mail over leather, almost black."""
    p = m.v; ring = np.sin(p[:, 1] * 620) * np.sin((np.arctan2(p[:, 0] - np.sign(p[:, 0]) * .1, p[:, 2]) * .07 + p[:, 1] * .3) * 620); m.push(.0007 * ring); m.ramp(.42 + .30 * fbm(p, 8, 3, seed) + .22 * ring, ['#05060c', '#0a0d18', '#131829', '#222a42']); m.paint('#030409', .7 * smooth(-m.bumps(10), .0006, .004)); return m.finish(rough=.66, metal=.25)
def light(m, a=1.0): m.rgb[:] = A(srgb('#59f2ff')[:3]); return m.finish(rough=.4, glow=a)
def weigh(m, **w):
    for k, v in w.items(): m.w[k] = np.asarray(v, np.float32)
    return m
def P(bone, c, r, rot=None, keep=(), holes=(), seed=0, **k): return plate(bone, c, r, rot, keep, holes, seed=seed, **{**dict(t=.0042, vox=.0029, size=Z, jag=.0, bevel=.030, coat=steel, ridge=1.5, ease=1, hollow=True), **k})
def S(bone, shapes, seed=0, vox=.0026, k=.004, **o): return iron(bone, shapes, vox, Z, seed, k, **{**dict(coat=steel), **o})
def etch(m, lines, axis=2, side=1, w=.0034, depth=.0024):
    """Engraves lines on the face of a plate that looks along `axis`, with bright lips, like the armour that they wore before."""
    a, b = [(1, 2), (0, 2), (0, 1)][axis]; p = m.v[:, [a, b]]; d = np.full(len(p), 9.0, np.float32)
    for l in lines:
        q = np.asarray(spline(np.asarray(l, float), 40), np.float32)
        for u, v in zip(q[:-1], q[1:]): g = v - u; t_ = np.clip(((p - u) @ g) / max(float(g @ g), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(p - u - t_[:, None] * g, axis=1))
    face = smooth(m.n[:, axis] * side, .12, .4); cut = smooth(d, w, w * .35) * face; lip = smooth(np.abs(d - w * 1.7), w * .8, 0) * face
    m.push(depth * (.35 * lip - cut)); m.paint('#a3afcf', .70 * lip); m.finish(rough=.28, metal=.95, mask=lip); m.paint('#03040a', .92 * cut); return m
def fin(points, r, axis, thin=.22, n=None): return limb(points, r, n, squash=(axis, thin))

def eyes(bone, tilt=.012, wide=.070, y=.074, z=.104, r=.0070):
    """One line of light, bent down to the nose, that narrows towards the temples."""
    k = Clay(H(-.10, y - .04, .02), H(.10, y + .05, .15), .0012).add(limb([H(-wide, y + tilt * 1.5, z - .062), H(-wide * .55, y + tilt * .55, z - .020), H(0, y - tilt * .7, z), H(wide * .55, y + tilt * .55, z - .020), H(wide, y + tilt * 1.5, z - .062)], [r * .25, r, r * 1.15, r, r * .25], n=28, squash=((0, 1, 0), .80)), k=0).skin(); return light(k).bone(bone)

# The person inside. Every close plate is a skin over these muscles, so the armour reads as worn and not as empty shells.
def chest(w):
    return flesh(ball((0, 1.425, -.006), (.152 * w, .205, .118 * w)), *both(lambda s: [ball((s * .080 * w, 1.508, .030 * w), (.104 * w, .088, .064)), ball((s * .124 * w, 1.430, -.040), (.060 * w, .140, .066)), ball((s * .078, 1.525, -.070 * w), (.084, .090, .050))]), k=.045)
def belly(w):
    return flesh(ball((0, 1.270, .000), (.134 * w, .150, .100 * w)), ball((0, 1.145, .000), (.150 * w, .092, .110 * w)), *both(lambda s: [ball((s * .094 * w, 1.225, .000), (.052 * w, .075, .076 * w)), ball((s * .066, 1.085, -.060), (.080, .084, .070 * w))]), k=.045)
def nape(w):
    return flesh(limb([(0, 1.590, -.024), (0, 1.710, -.006), (0, 1.800, .006)], [.066, .057, .054]), *both(lambda s: [limb([(s * .022, 1.700, -.020), (s * .105, 1.632, -.030), (s * .200, 1.588, -.012)], [.038, .044, .036]), limb([(s * .030, 1.592, .040), (s * .185, 1.596, .010)], [.024, .028])]), k=.045)
def upper(s, w): x = s * SX; return flesh(limb([(x, SY, 0), (x, SY - .12, 0), (x, EL, -.002)], [.044 * w, .039 * w, .034 * w]), ball((x + s * .002, SY - .026, -.002), (.057 * w, .086, .064 * w)), ball((x, SY - .160, .018), (.036 * w, .078, .034 * w)), ball((x + s * .005, SY - .140, -.023), (.038 * w, .092, .035 * w)), k=.022)
def lower(s, w): x = s * SX; return flesh(limb([(x, EL, -.002), (x, EL - .11, .002), (x, WR + .01, 0)], [.033 * w, .033 * w, .024 * w], None, ((0, 0, 1), 1.12)), ball((x, EL, -.008), (.034 * w, .038, .037 * w)), ball((x + s * .010, EL - .064, .010), (.033 * w, .084, .036 * w)), ball((x - s * .008, EL - .070, -.010), (.031 * w, .080, .034 * w)), k=.022)
def thigh(s, w): x = s * HX; return flesh(limb([(x + s * .010, HY - .01, -.004), (x + s * .012, HY - .14, .010), (x + s * .004, KN + .14, .010), (x, KN + .02, .004)], [.086 * w, .080 * w, .060 * w, .047 * w]), ball((x + s * .034, KN + .235, .024), (.044 * w, .140, .052 * w)), ball((x - s * .020, KN + .095, .028), (.031 * w, .060, .033 * w)), ball((x, KN + .250, -.034), (.052 * w, .150, .048 * w)), k=.028)
def calf(s, w): x = s * HX; return flesh(limb([(x, KN, .004), (x, KN - .14, .006), (x, KN - .30, -.002), (x, AN, -.006)], [.045 * w, .041 * w, .034 * w, .031 * w]), ball((x, KN + .002, .012), (.043 * w, .052, .046 * w)), ball((x - s * .018, KN - .128, -.032), (.035 * w, .098, .040 * w)), ball((x + s * .021, KN - .112, -.028), (.033 * w, .088, .037 * w)), k=.025)

def trunk(heavy):
    w = 1.14 if heavy else 1.0; c = Clay((-.34, .97, -.24), (.34, 1.82, .24), .0036).add(belly(w), chest(w), nape(w), k=.035)
    m = suit(c.skin(), 3); y = m.v[:, 1]; low = smooth(y, 1.265, 1.180); up = smooth(y, 1.665, 1.735); weigh(m, hips=low, torso=(1 - low) * (1 - up), head=up); return only(m, ~((y > 1.33) & (y < 1.57) & (np.abs(m.v[:, 0]) < .105 * w)))  # The breastplate hides the rest.

def hand(s, n, closed):
    x = s * SX; o = lambda a, y, z: (x + a, WR + y, z); c = Clay(o(-.07, -.19, -.08), o(.07, .045, .09), .0022); c.add(ball(o(0, .000, 0), (.026, .030, .030)), ball(o(s * .012, -.036, .002), (.019, .034, .042)), k=.012)
    if closed:
        for i in range(4): z = .036 - i * .0235; k = A(o(s * .023, -.034, z)); c.add(limb([k, o(s * .031, -.060, z), o(s * .015, -.088, z), o(-s * .010, -.088, z), o(-s * .023, -.068, z), o(-s * .018, -.050, z)], [.0118, .0108, .0104, .0096, .0084, .0050], n=16), k=.003)
        c.add(limb([o(-s * .006, -.012, .020), o(-s * .029, -.034, .036), o(-s * .025, -.066, .050), o(-s * .004, -.084, .058)], [.0125, .0125, .0108, .0050]), k=.004)
    else:
        for i in range(4): z = .036 - i * .0235; l = (.90, 1.04, 1.0, .82)[i]; c.add(limb([o(s * .014, -.040, z), o(s * .021, -.040 - .044 * l, z * 1.14), o(s * .004, -.040 - .082 * l, z * 1.2), o(-s * .024, -.040 - .104 * l, z * 1.2)], [.0116, .0104, .0088, .0024]), k=.003)
        c.add(limb([o(-s * .002, -.012, .024), o(-s * .010, -.040, .056), o(-s * .022, -.076, .070), o(-s * .034, -.094, .068)], [.0125, .0118, .0094, .0024]), k=.004)
    m = dusk(c.skin().relax(1), Z * .6, 31 + closed); return m.bone('wrist' + n)

def arm(s, n, closed, heavy):
    """Mail, a slim plate on the upper arm, a pointed elbow and a gauntlet that flares."""
    x = s * SX; w = 1.17 if heavy else 1.0; c = Clay((x - .10, WR - .02, -.10), (x + .10, SY + .08, .10), .0032).add(upper(s, w), lower(s, w), k=.012); m = suit(c.skin(), 11 + s); y = m.v[:, 1]; a = smooth(y, EL - .012, EL + .022); out = [lambda: only(weigh(m, **{'arm' + n: a, 'elbow' + n: 1 - a}), ~((y > WR + .05) & (y < EL - .075)))]
    out.append(lambda: P('arm' + n, upper(s, w), .009, None, [((x, SY - .055, 0), (0, 1, 0)), ((x, EL + .054, 0), (-s * .5, -1, 0)), ((x - s * .024, 0, 0), (-s, 0, 0))], seed=61, coat=dusk, extra=[fin([(x + s * .050, SY - .07, 0), (x + s * .058, SY - .14, 0), (x + s * .050, EL + .07, 0)], [.002, .0075, .002], (0, 0, 1), .6)]))
    out.append(lambda: P('elbow' + n, (x, EL + .002, -.012), (.045 * w, .052, .048 * w), None, [((x, 0, .014), (0, 0, 1))], seed=63, extra=[fin([(x + s * .010, EL + .004, -.050), (x + s * .016, EL + .022, -.092), (x + s * .022, EL + .066, -.138)], [.020, .013, .001], (1, 0, 0), .35)]))
    out.append(lambda: P('elbow' + n, lower(s, w), .010, None, [((x, EL - .036, 0), (-s * .9, 1, 0)), ((x, WR + .022, 0), D)], seed=65, extra=[fin([(x + s * .040, WR + .035, 0), (x + s * .054, EL - .14, -.004), (x + s * .062, EL - .070, -.012), (x + s * .086, EL + .024, -.034)], [.003, .013, .018, .001], (0, 0, 1), .32)]))
    out.append(lambda: P('elbow' + n, (x, WR + .040, 0), (.040 * w, .05, .041 * w), None, [((x, WR + .058, 0), U), ((x, WR + .016, 0), D)], seed=67, tone=.10)); out.append(lambda: hand(s, n, closed)); return out

def leg(s, n, heavy):
    x = s * HX; w = 1.13 if heavy else 1.0; c = Clay((x - .14, .08, -.13), (x + .14, HY + .09, .13), .0036).add(thigh(s, w), calf(s, w), k=.012); m = suit(c.skin(), 17 + s); y = m.v[:, 1]; a = smooth(y, KN - .014, KN + .026); out = [lambda: only(weigh(m, **{'hip' + n: a, 'knee' + n: 1 - a}), ~((y > AN + .05) & (y < KN - .09)) & ~((y > KN + .12) & (y < HY - .18) & (s * (m.v[:, 0] - x) > -.02)))]
    out.append(lambda: etch(P('hip' + n, thigh(s, w), .010, None, [((x, HY - .130, 0), (s * .4, 1, .2)), ((x, KN + .072, 0), (s * .3, -1, .2)), ((x - s * .046, 0, 0), (-s, 0, -.3))], seed=71, extra=[fin([(x + s * .014, HY - .17, .100 * w), (x + s * .012, KN + .19, .086 * w), (x, KN + .09, .068 * w)], [.002, .010, .003], (1, 0, 0), .55)]), [[(x + d * .008, KN + .098), (x + d * .040, KN + .165), (x + d * .052, KN + .245), (x + d * .030, KN + .330)] for d in (1, -1)] + [[(x + d * .012, KN + .165), (x + d * .028, KN + .225), (x + d * .018, KN + .300)] for d in (1, -1)]))
    for i in range(2): out.append(lambda i=i: P('hip' + n, (x, KN + .060 - .022 * i, .004), (.057 * w - .003 * i, .060, .061 * w - .002 * i), None, [((x, KN + .078 - .022 * i, 0), U), ((x, KN + .040 - .022 * i, 0), D), ((0, 0, -.018), (0, 0, -1))], seed=73 + i, coat=dusk))
    out.append(lambda: P('knee' + n, (x, KN + .006, .010), (.052 * w, .056, .058 * w), None, [((0, 0, .004), (0, 0, -1))], seed=76, extra=[fin([(x, KN - .030, .062), (x, KN + .022, .078), (x + s * .004, KN + .092, .092)], [.006, .017, .001], (1, 0, 0), .5), fin([(x + s * .048, KN + .004, .008), (x + s * .070, KN + .012, -.012), (x + s * .082, KN + .030, -.044)], [.015, .012, .001], (1, 0, 0), .3)]))
    out.append(lambda: etch(P('knee' + n, calf(s, w), .009, None, [((x, KN - .050, 0), (0, 1, .55)), ((x, AN + .022, 0), D)], seed=78, extra=[fin([(x, KN - .06, .056 * w), (x, KN - .17, .058 * w), (x, KN - .34, .040 * w), (x, AN + .04, .034 * w)], [.003, .013, .009, .003], (1, 0, 0), .5)]), [[(x + d * .006, AN + .050), (x + d * .022, KN - .300), (x + d * .032, KN - .180), (x + d * .020, KN - .095)] for d in (1, -1)]))
    f = lambda a, y, z: (x + a, y, z); out.append(lambda: S('foot' + n, [ball(f(0, AN - .010, -.006), (.040, .046, .047)), limb([f(0, .046, -.052), f(0, .044, .010)], [.040, .040]), fin([f(0, .080, .010), f(s * .004, .056, .080), f(s * .005, .036, .150), f(s * .002, .024, .226)], [.050, .046, .034, .004], (0, 1, 0), .72), slab(f(0, .012, .020), (.078, .022, .170), None, .008)], 81, .0030, .016, coat=dusk))
    for i in range(3): out.append(lambda i=i: P('foot' + n, f(s * .003, .034 - .004 * i, .036 + .040 * i), (.058 - .006 * i, .060 - .010 * i, .052 - .003 * i), None, [(f(0, 0, .058 + .040 * i), (0, 0, 1)), (f(0, .030 - .004 * i, 0), D), (f(0, 0, .010 + .040 * i), (0, 0, -1))], seed=83 + i))
    return out

def hang(m, x, most=.8):
    """A tasset swings with the thigh below it, more towards its lower edge, so that the leg never comes through."""
    n = 'hipL' if x > 0 else 'hipR'; k = most * smooth(m.v[:, 1], 1.150, 1.030); return weigh(m, hips=1 - k, **{n: k})
def cuirass(w):
    """A breastplate over a belly guard, both beaten over the chest and the back of a person, then lames that let him bend."""
    T, B = chest(w), belly(w); whole = flesh(T, B, k=.05); hole = both(lambda s: [ball((s * .250 * (1 + (w - 1) * .4), 1.592, 0), (.072, .094, .120))]); out = []
    out.append(lambda: P('torso', whole, .007, None, [((0, 1.455, 0), (.35, 1, 0)), ((0, 1.455, 0), (-.35, 1, 0)), ((0, 1.262, 0), (.30, -1, 0)), ((0, 1.262, 0), (-.30, -1, 0))], seed=21, coat=dusk, extra=both(lambda s: [fin([(s * .012, 1.300, .108 * w), (s * .070, 1.345, .100 * w), (s * .132 * w, 1.392, .052 * w)], [.002, .0055, .002], (0, 0, 1), .8)])))
    F = both(lambda s: [[(s * .014, 1.408), (s * .075, 1.452), (s * .150 * w, 1.478), (s * .186 * w, 1.520)], [(s * .014, 1.446), (s * .060, 1.500), (s * .118 * w, 1.530), (s * .160 * w, 1.572)], [(s * .014, 1.492), (s * .040, 1.545), (s * .080, 1.578), (s * .124, 1.600)]])
    out.append(lambda: etch(etch(P('torso', T, .015, None, [((0, 1.628, 0), (0, 1, .14)), ((0, 1.372, 0), (.46, -1, 0)), ((0, 1.372, 0), (-.46, -1, 0))], hole, seed=22, bevel=.040, extra=[fin([(0, 1.600, .098 * w), (0, 1.500, .126 * w), (0, 1.374, .122 * w)], [.004, .017, .004], (1, 0, 0), .6), fin([(0, 1.600, -.108 * w), (0, 1.500, -.122 * w), (0, 1.374, -.112 * w)], [.003, .011, .002], (1, 0, 0), .55), *both(lambda s: [fin([(s * .016, 1.416, .128 * w), (s * .100 * w, 1.448, .110 * w), (s * .172 * w, 1.505, .030)], [.002, .0066, .002], (0, 0, 1), .8)])]), F), F, side=-1))
    for i in range(3): y = 1.302 - .040 * i; out.append(lambda i=i, y=y: P('torso' if i < 2 else 'hips', whole, .013 - .0015 * i, None, [((0, y, 0), U), ((0, y - .058, 0), (.16, -1, 0)), ((0, y - .058, 0), (-.16, -1, 0))], seed=24 + i, coat=dusk if i % 2 else steel))
    out.append(lambda: P('torso', flesh(nape(w), T, k=.04), .015, None, [((0, 1.655, 0), (0, 1, .1)), ((0, 1.572, 0), (.42, -1, 0)), ((0, 1.572, 0), (-.42, -1, 0)), ((.150, 0, 0), (1, 0, 0)), ((-.150, 0, 0), (-1, 0, 0))], seed=28)); out.append(lambda: P('torso', (0, 1.660, -.006), (.082, .100, .086), None, [((0, 1.700, 0), (0, 1, .25)), ((0, 1.630, 0), D)], seed=29, coat=dusk)); return out

def loft(rows, sub=5):
    """A forged blade from its cross sections, each one a ring of points."""
    R = np.asarray(rows, np.float32); k = R.shape[1]; F = np.stack([lerp(R[:, i], R[:, (i + 1) % k], j / sub) for i in range(k) for j in range(sub)], 1); n, m = F.shape[:2]
    b = Mesh(F.reshape(-1, 3), np.asarray([(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)], np.int64))
    if np.einsum('ij,ij->i', b.n, b.v - np.repeat(F.mean(1), m, 0)).mean() < 0: b.q = b.q[:, ::-1]; b._n = None
    return b
G = lambda x, y, z: (-SX + x, WR - .06 + y, z)
def edge(width, z0, z1, thick, seed, fuller=.62):
    """A double edged blade along Z with a groove. `width` gives (low, high) along the length from 0 to 1. The light runs only in the root of the groove."""
    n = 260; t = np.linspace(0, 1, n); rows = []
    for v in t:
        lo, hi = width(v); mid = (lo + hi) / 2; th = thick * (1 - .45 * v) * min(1, .12 + (hi - lo) / .03); z = lerp(z0, z1, v); g_ = .52 if v < fuller else .52 + .48 * min(1, (v - fuller) / .05); q = lambda u: lerp(mid, hi, u)
        r = lambda u: lerp(mid, lo, u); rows.append([G(0, lo, z), G(th * .55, r(.62), z), G(th, r(.24), z), G(th * g_, mid, z), G(th, q(.24), z), G(th * .55, q(.62), z), G(0, hi, z), G(-th * .55, q(.62), z), G(-th, q(.24), z), G(-th * g_, mid, z), G(-th, r(.24), z), G(-th * .55, r(.62), z)])
    b = loft(rows); V = np.repeat(t, b.v.shape[0] // n); y = b.v[:, 1] - (WR - .06); w = np.asarray([width(v) for v in t]); w = np.repeat(w, b.v.shape[0] // n, 0); u = np.abs(y - w.mean(1)) / np.maximum((w[:, 1] - w[:, 0]) / 2, 1e-5); steel(b, .42, seed, None, .22); b.paint('#dfe6f5', .8 * smooth(u + .05 * noise(b.v, 40, seed), .62, .95)); b.finish(rough=.24, metal=1, mask=smooth(u, .5, .8)); groove = smooth(u, .22, .10) * (V < fuller); b.paint('#0b0e1c', .85 * groove)
    hot = smooth(u, .13, .04) * smooth(V, .34, .16) * smooth(V, .012, .03); b.paint('#59f2ff', hot); b.finish(glow=.95, mask=hot); return b.bone('blade')
def grip(z0, z1, r, seed):
    k = Clay(G(-.03, -.03, z0 - .01), G(.03, .03, z1 + .01), .0020).add(limb([G(0, 0, z0), G(0, 0, (z0 + z1) / 2), G(0, 0, z1)], [r, r * .94, r]), k=0).skin(); p = k.v; a = np.arctan2(p[:, 0] + SX, p[:, 1] - WR + .06); t = p[:, 2] / .030; wrap = np.maximum(np.cos(math.pi * (t + a / math.pi)) ** 2, np.cos(math.pi * (t - a / math.pi)) ** 2); k.push(.0018 * wrap); k.ramp(.35 + .5 * wrap, ['#06070d', '#10131f', '#1d2338']); return k.finish(rough=.8).bone('blade')

def finish(out, name, parts, view, look_at=1.02):
    flat = []
    for p in crew(*parts): flat += p if isinstance(p, list) else [p]
    m = join(*flat); print('CLAY', name, len(m.v))
    if view:
        # The three helmets share their place: a look needs one of them.
        import re
        for i, helm in enumerate('ABC'):
            some = join(*[p for p in flat if not any(k.startswith('helm') and k != 'helm' + helm for k in p.w)]); face = join(*[p for p in flat if 'head' in p.w or 'helm' + helm in p.w or 'torso' in p.w or any(k.startswith('shoulder') for k in p.w)])
            if i == 0: look(view, some, views=((.45, .10), (1.57, .06), (3.5, .12)), centre=(0, look_at, .1), span=2.25, samples=10, size=(1800, 860))
            look(view.replace('.png', f'-{helm}.png'), face, views=((0, .05), (.65, .08), (1.57, .05), (3.6, .25)), centre=(0, 1.72, 0), span=.86, samples=10, size=(1800, 500))
    else: cast(out, name, m, J, tris=16000, size=1536, reach=.010, dark=.42, apart=True, flat=1.40)
