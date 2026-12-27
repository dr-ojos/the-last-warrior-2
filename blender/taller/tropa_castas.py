"""Six more common bodies for tropa.py: the goblins of the lairs, the beetle and the three castes of the hordes.

They replace figures of their own that were bent, big headed or on six legs. Here they share the build and the skeleton of the
other demons. The four castes that borrow a body (src/horde-minions.ts) wear these too, dyed by the game.
"""
from tropa import *

def ear(coat, inner, s, path, w=.024, seed=104):
    """A long ear like a leaf, with its pale inside."""
    def f():
        m = spike('head', [(s * x, y, z) for x, y, z in path], [w * .62, w, w * .74, .0006], [.0075, .0085, .0055, .0005], (0, -.25, 1), coat, seed, n=46); q = m.v; k = 8 if len(m.v) % 46 else len(m.v) // 46; j = np.tile(np.arange(k), 46); t = np.repeat(np.linspace(0, 1, 46), k); near = np.minimum(np.abs(j - k / 4), np.abs(j - 3 * k / 4)) / k; front = smooth(m.n[:, 2], .25, .55) * smooth(near, .17, .12) * smooth(t, .04, .12) * smooth(t, .92, .72)
        m.paint(inner, .85 * front); m.paint(INK, .8 * smooth(np.abs(near - .165), .022, .006) * smooth(m.n[:, 2], .1, .4) * smooth(t, .95, .8)); return m
    return f
def nose(coat, length=.050, drop=.012, w=.0125): return lambda: (lambda m: m.bone('head'))(coat(Clay((-.03, 1.62, .06), (.03, 1.74, .13 + length), .0012).add(limb([(0, 1.708, .088), (0, 1.690, .108 + length * .45), (0, 1.668 - drop, .104 + length)], [.0085, w, .0035]), k=0).skin(), 103))
def barbs(bone, points, coat, w=.011, seed=67):
    """Thorns: each one from its root to its tip."""
    return [lambda a=a, b=b, i=i: spike(bone, [a, tuple(lerp(A(a), A(b), .55) + A(0, .006, 0)), b], [w, w * .7, .0005], [w * .8, w * .55, .0005], (0, 0, 1) if abs(a[2] - b[2]) < .02 else (1, 0, 0), coat, seed + i, n=14) for i, (a, b) in enumerate(points)]
def bramble(path, r, coat, thorn, bone, seed=5, each=5, n=70, length=.030, closed=False):
    """A branch full of thorns, laid along a line."""
    p = np.asarray(spline(np.asarray(list(path) + ([path[0]] if closed else []), float), n)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); mid = p.mean(0); out = [tube([tuple(q) for q in p[::3]], r, coat, bone, seed, n, 10)]
    for i in range(3, n - 2, each):
        out_ = p[i] - mid; out_ -= T[i] * (out_ @ T[i]); out_ /= max(np.linalg.norm(out_), 1e-6); d = out_ * .8 + T[i] * .5 + A(0, .15 if i % 2 else -.15, 0); d /= np.linalg.norm(d); a = p[i] + d * r * .4
        def f(a=a, d=d, i=i): m = spike(lambda q: q, [tuple(a), tuple(a + d * length * .5), tuple(a + d * length)], [.0085, .0056, .0004], [.0085, .0056, .0004], (0, .3, 1), thorn, seed + i, n=10); return hold(m, bone)
        out.append(f)
    return out

def goblin():
    """The goblin of the brambles: thin and quick, with long ears, a crest of red hair and three thorns in each fist."""
    B = Build(.87, .95, .90); S = hide('#5f7c40'); K = cloth('#3a2a26'); R = cloth('#9a2a22'); L = cloth('#5a3c28', .5); T = horn('#d8c48a'); V = hide('#4a3524')
    P = torso_(B, S, muscle=.9) + both_(lambda s, n: [arm_(B, s, n, S, muscle=.9), hand_(s, n, S, wide=.96), trousers(B, s, n, K, pleats=9), wraps(B, s, n, cloth('#8a7650', .4), tie='#9a2a22')]) + feet(S, strap='#5a3c28', bare=True, big=.96)(B)
    P += demon_face(S, '#ffb42a', w=.94, angry=1.2, tusk=.75, brow=.9, chin=.72, lines='#12200e') + [nose(S)] + [ear(S, '#a8b45a', s, [(.050, 1.700, .006), (.108, 1.730, -.016), (.172, 1.778, -.046), (.228, 1.836, -.074)]) for s in (1, -1)]
    P += [lambda s=s: tube([(s * (.128 + math.sin(a) * .012), 1.712 - math.cos(a) * .013, -.020) for a in np.linspace(0, 2 * math.pi, 14)], .0028, lacquer(BRASS, 1), 'head', 125, 30, 8)() for s in (1, -1)]
    P += cap(cloth('#2a1212', .2), front=1.780, side=44) + mane_(hair_('#7a1a18', '#e0502a'), [(6, -30, 30, 1.788, (.25, 1.25, .5, .1), .13, .024), (7, 90, 270, 1.780, (.35, 1.15, .8, .2), .17, .026), (6, 120, 240, 1.735, (.3, .5, 1.0, .5), .19, .026), (4, 145, 215, 1.690, (.2, -.1, 1.0, .9), .20, .024)])
    P += [lambda: lame(core, B.T, (-20, 176), [(0, 1.44), (.3, 1.50), (.62, 1.57), (1, 1.56)], torn(5, 1.225, .06, 9), (.018, .024, .018), trim=.007, edge='#b08a4a', sides='t', coat=L, seed=21, step=.0030, shade_=False)] + [strap(B, SASH, .0085, L, .022)]
    P += [skirt(B, (-30, 30), 1.170, torn(3, .80, .16, 3), R, .016, .012, 2, .010, 41, edge='#c79a3e', trim=.006), skirt(B, (34, 184), 1.170, torn(5, .96, .12, 4), L, .012, .020, 3, .010, 42), skirt(B, (178, 326), 1.170, torn(5, .96, .12, 5), L, .012, .020, 3, .010, 43), belt(B, R, 1.182, .046, .020), hoop(B.T, 1.182, .0085, cloth('#c2a25c', .3), 'hips', .032, .010)]
    # Brambles on one shoulder and round both forearms.
    C = Sec([(1.64, .085, .085, .070, .085), (1.50, .185 * B.w, .185 * B.w, .105, .120)], 0, 1, 2.1); ring__ = lambda y, l: [tuple(C.at(np.array(rad(a)), np.array(y + .012 * math.sin(a * .05)), l)) for a in range(0, 360, 30)]
    P += bramble(ring__(1.590, .016), .0095, V, T, 'torso', 210, 6, 90, .050, True) + bramble(ring__(1.562, .026), .0085, V, T, 'torso', 230, 7, 90, .046, True)
    P += both_(lambda s, n: [bandage(B, s, n, cloth('#6a4a30', .4), 1.335, 1.175)] + bramble([(s * SX + math.sin(a) * .050, 1.320 - a * .0125, math.cos(a) * .050) for a in np.linspace(0, 11.5, 22)], .0062, V, T, 'elbow' + n, 250, 8, 80, .026))
    for at_, bone in ((O, 'arma'), (Z_, 'zurda')):
        P += [gripping('#3a2a26', '#9a2a22', -.070, .070, .0145, bone, at_), ring(.074, .021, .022, V, bone, at_), ring(-.074, .019, .018, V, bone, at_)] + [crescent([(.006, .070, z), (.034, .150, z * 1.5), (.050, .250, z * 1.9), (.030, .345, z * 2.1)], [.013, .015, .0115, .0005], .0072, T, 185 + i, bone, at_, n=40) for i, z in enumerate((-.024, 0, .024))]
    return P

def chamanGoblin():
    """The shaman of the goblins: a deep violet hood with the ears out, bones on the chest and a root that bites a crystal."""
    B = Build(.86, .96, .90); S = hide('#4a7d70'); K = cloth('#5c2f63'); I = cloth('#241a2a'); G = '#b08a4a'; T = horn('#cfc096'); W = lacquer('#4a3022', .2, .5, 1.0); light = '#3dffe0'
    P = torso_(B, I, plain=True, after=dressed('#5c2f63', '#241a2a', '#3f8a70')) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S, wide=.94), trousers(B, s, n, I, pleats=9), wraps(B, s, n, cloth('#6a5a44', .4), tie=G)]) + feet(S, bare=True, strap='#5a3c28', big=.96)(B)
    P += robe_top(B, K, edge=G) + sleeve(B, 1, 'L', K, .095, 1.20, 31, True, None, .05) + sleeve(B, -1, 'R', K, .095, 1.20, 32, True, None, .05)
    P += [skirt(B, (10, 180), 1.170, torn(6, .36, .14, 3), K, .014, .028, 5, .012, 41, edge=G, trim=.007, sides='l'), skirt(B, (180, 350), 1.170, torn(6, .36, .14, 4), K, .015, .028, 5, .012, 42, edge=G, trim=.007, sides='r'), skirt(B, (-24, 24), 1.170, torn(3, .55, .08, 6), I, .010, .014, 1, .006, 43), belt(B, cloth('#6a4a30', .4), 1.185, .060, .022), hoop(B.T, 1.185, .0085, cloth(G, .2), 'hips', .032)]
    P += demon_face(S, light, w=.94, angry=1.0, tusk=.55, brow=1.1, chin=.72, lines='#0c211c') + [nose(S, .056, .020)] + [ear(S, '#8fbf9a', s, [(.064, 1.700, .020), (.122, 1.716, .000), (.182, 1.746, -.030), (.232, 1.790, -.058)], .023) for s in (1, -1)] + hood(K, tail=1.545, gap=54, depth=.034)
    beard = hair_('#b8b6a6'); P += [lock(beard, [(x, 1.604, .078), (x * 1.6, 1.565, .102), (x * 1.8, 1.500, .114), (x * .9, 1.42 - .4 * abs(x), .120)], .0135, 150 + i, bone='head') for i, x in enumerate((-.016, 0, .016))]
    # A string of teeth and one crystal on the chest.
    for i, a in enumerate(range(-66, 67, 12)):
        y = 1.500 - .085 * math.cos(rad(a * 1.3)); q = B.T.at(np.array(rad(a)), np.array(y), .030); P.append(lambda q=q, i=i, a=a: spike(core, [tuple(q), tuple(q + A(0, -.022, .006)), tuple(q + A(0, -.050 - .012 * (i % 2), .004))], [.0085, .0080, .0005], [.0065, .0060, .0005], (math.sin(rad(a)), 0, math.cos(rad(a))), T, 190 + i, n=12))
    P.append(rope([tuple(B.T.at(np.array(rad(a)), np.array(1.500 - .085 * math.cos(rad(a * 1.3))), .028)) for a in range(-72, 73, 12)], .0048, cloth('#6a4a30', .3), core, n=60))
    P += cloak(B, cloth('#3f2248'), 1.560, .74, (104, 256), 160, 4, .12, .16, 6) + both_(lambda s, n: [bandage(B, s, n, cloth('#6a5a44', .4), 1.255, 1.175)])
    def stone(y=1.150, w=.036, h=.085, x=0.0):
        def f(): k = A(O(x, y)); m = hull([tuple(k + A(0, h, 0)), tuple(k - A(0, h * .8, 0))] + [tuple(k + A(math.cos(a) * w, h * .15, math.sin(a) * w)) for a in np.arange(5) * math.pi * .4]); m = Clay(m.lo, m.hi, .0018).add(m, k=0).skin(); m.paint(light); m.paint('#ffffff', .75 * smooth(m.n @ A(-.5, .6, .6), .55, .75)); return m.finish(glow=.95, metal=0).bone('arma')
        return f
    P += [tube([O(.010, -.66), O(-.012, -.30), O(0, 0), O(.010, .34), O(-.012, .70), O(0, .98)], [.013, .017, .0155, .0165, .019, .026], W, 'arma', 170, 60, 12), gripping('#3a2a26', '#7b5bb8', -.10, .10, .0175), gripping('#3a2a26', '#7b5bb8', .31, .49, .0180), stone()]
    for i in range(4): a = i * math.pi / 2 + .5; c, d = math.cos(a), math.sin(a); P.append(tube([O(c * .010, .95, d * .010), O(c * .062, 1.03, d * .062), O(c * .074, 1.12, d * .074), O(c * (.050 if i % 2 else .064), 1.205 + .035 * (i % 2), d * (.050 if i % 2 else .064))], [.018, .014, .010, .0012], W, 'arma', 175 + i, 34, 10))
    P += [tube([O(-.006, .72), O(-.070, .78, .01), O(-.105, .86, .02)], [.011, .008, .001], W, 'arma', 181, 24, 9)] + [lambda s=s: banner('arma', [O(s * .020, .93, .02), O(s * .048, .84, .035), O(s * .040, .74, .030)], [.012, .013, .003], cloth('#9a2a5a', .3), 200 + s, n=18) for s in (1, -1)]
    return P

def elytra(B, coat, edge, low=.80, seed=236):
    """The two hard wing cases of a beetle, closed over the back like a cape."""
    out = []
    for s in (1, -1):
        def f(s=s):
            C = Sec([(1.640, .040, .010, .02, .070), (1.600, .160 * B.w, .010, .02, .140 * B.w), (1.500, .225 * B.w, .010, .02, .192 * B.w), (1.320, .240 * B.w, .010, .02, .222 * B.w), (1.120, .232 * B.w, .010, .02, .236 * B.w), (.960, .196 * B.w, .010, .02, .236 * B.w), (low, .090, .010, .02, .214 * B.w)], 0, s, 2.2)
            def aft(m): u, v = m.uv.T; g = np.abs(((u * 4.2 + .10 * v) % 1) - .5); m.push(-.0036 * smooth(g, .44, .49) * m.face * smooth(v, .06, .18)); m.paint(INK, .8 * smooth(g, .452, .488) * m.face * smooth(v, .06, .18)); m.rgb *= lerp(1.18, .74, v)[:, None]
            return lame('torso', C, (90, 178.6), [(0, 1.585), (.5, 1.615), (1, 1.625)], [(0, low + .30), (.35, low + .14), (.72, low + .02), (1, low)], lambda u, v: .004 + .012 * np.sin(np.pi * np.clip(u, 0, 1)), th=.009, trim=.0080, edge=edge, sides='tblr', coat=coat, seed=seed, after=aft, step=.0030, shade_=False)
        out.append(f)
    return out
def beetle_horn(coat):
    """The horn of a rhinoceros beetle: it leaves the brow, climbs and opens in four points."""
    out = [tube([(0, 1.748, .070), (0, 1.758, .128), (0, 1.800, .186), (0, 1.868, .214), (0, 1.930, .212)], [.028, .0235, .0190, .0165, .0175], coat, 'head', 120, 60, 16)]
    for s in (1, -1): out += [spiky(coat, [(s * .004, 1.918, .212), (s * .042, 1.952, .222), (s * .092, 1.972, .216), (s * .118, 2.010, .204)], .0165, 121), spiky(coat, [(s * .040, 1.948, .222), (s * .056, 1.985, .230), (s * .050, 2.022, .228)], .0110, 122)]
    return out + [tube([(0, 1.792, .010), (0, 1.830, .004), (0, 1.862, .024)], [.022, .0145, .0100], coat, 'head', 123, 26, 14)] + [spiky(coat, [(0, 1.855, .020), (s * .022, 1.880, .034), (s * .040, 1.888, .052)], .0085, 124) for s in (1, -1)]
def jaws(coat, dark_, edge):
    """The face of the beetle: a smooth plate without a mouth and two pincers before it."""
    F = Sec(HEAD_ROWS, 0, 1, 1.9); out = [lambda: lame('head', F, (-80, 80), [(0, 1.690), (.34, 1.680), (.5, 1.696), (.66, 1.680), (1, 1.690)], [(0, 1.625), (.25, 1.600), (.5, 1.578), (.75, 1.600), (1, 1.625)], lambda u, v: .010 + .016 * np.clip(1 - np.abs(u - .5) / .5, 0, 1) * np.sin(np.pi * np.clip(.30 + .55 * v, 0, 1)), trim=.0040, sides='tb', edge=edge, keel=[(.5, .010, .20)], coat=dark_, seed=114, step=.0016)]
    return out + [spiky(coat, [(s * .050, 1.630, .060), (s * .062, 1.606, .100), (s * .044, 1.584, .136), (s * .014, 1.580, .150)], .0135, 126) for s in (1, -1)] + [spiky(coat, [(s * .058, 1.603, .108), (s * .040, 1.604, .122), (s * .030, 1.610, .128)], .0070, 128) for s in (1, -1)]
def spiky(coat, path, w, seed, bone='head'): return lambda: spike(bone, path, [w, w * .95, w * .6, .0006], [w * .9, w * .85, w * .55, .0006], (0, .2, 1), coat, seed, n=30)

def kabuto():
    """The onyx beetle on two legs: a warrior in his own shell, with the great horn of the rhinoceros beetle."""
    B = Build(1.17, 1.0, 1.10); L = lacquer('#2b3648', .62, .5); D = lacquer('#1e222c', .6, .5); K = cloth('#2a2c36'); G = '#a8793a'; hot = '#ff5a2a'
    def seam(m): ember(m, np.where(m.face, np.abs(m.uv[:, 0] - .5) * m.size[0] + .012 * smooth(np.abs(m.uv[:, 1] - .5), .30, .42), 9).astype(np.float32), .0050, hot, '#ffe0b0')
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=0), hand_(s, n, D, wide=1.16), trousers(B, s, n, K, [(y, min(o, .100), i, min(f, .094), min(b, .102)) for y, o, i, f, b in BAGGY], 9), wraps(B, s, n, K)]) + feet(D, D, big=1.14)(B)
    P += skull_(K, w=1.05) + bowl(L, G, ribs=3, lift=.014) + neckguard(D, G, None, 3, lift=.020, flare=.026) + jaws(L, D, G) + gaze(hot, h=.0088, w=.0200, z=.016, x=.0290) + beetle_horn(lacquer('#262f3e', .7, .4))
    P += cuirass_(B, L, G, None, 4, .016, after=seam, room=.012, back=False) + elytra(B, L, G) + tassets(B, D, G, None, ((0, 24), (48, 25), (94, 24), (266, 24), (312, 25)), rows=3, step=.062, flare=.022)
    P += both_(lambda s, n: sode(B, s, n, L, 3, step=.056, edge=G, high=True, lift=.022, flare=.008) + bracer(B, s, n, L, G, lift=.012) + greave(B, s, n, L, G, y=(.520, .150), lift=.013, knee=False))
    # The barbs that a beetle has on its legs.
    P += both_(lambda s, n: barbs('elbow' + n, [((s * (SX + .052), 1.325 - .048 * i, -.030), (s * (SX + .100), 1.345 - .048 * i, -.072)) for i in range(3)], D, .0145) + barbs('knee' + n, [((s * (HX + .062), .500 - .095 * i, -.030), (s * (HX + .112), .530 - .095 * i, -.062)) for i in range(3)], D, .0160, 75))
    return P + [hoop(B.T, 1.184, .022, cloth('#a8322a', .4), 'hips', .040, .010), rope([(.03, 1.165, .185), (.060, 1.07, .205), (.052, .95, .205)], [.016, .015, .022], cloth('#a8322a', .4), sway, n=30), rope([(-.01, 1.165, .185), (-.030, 1.05, .208), (-.050, .91, .210)], [.016, .015, .022], cloth('#a8322a', .4), sway, n=30)]

def flesh(colour='#8c2c28', pale='#d88a70'):
    """Skin torn away: the threads of the muscles run along the body."""
    base = hide(colour)
    def f(m, seed=0, tone=0.0): base(m, seed, tone); p = m.v; g = noise(p + .006 * fbm(p, 10, 2, seed)[:, None], (95, 11, 95), seed + 5); m.paint(pale, .42 * smooth(g, .20, .42)); m.paint('#3a0a0e', .50 * smooth(-g, .24, .46)); return m.finish(rough=.5, metal=.25)
    return f
def skull_face(bone_, eye, lines='#2a1410'):
    """A mask of bone grown on the head: deep eyes, no nose and bare teeth."""
    def f():
        c = Clay((-.08, 1.56, -.03), (.08, 1.81, .15), .00125).add(form(scaled(HEAD_ROWS, 1.05, 1.06), 0, 1, 1.9), k=0)
        c.add(*[x for s in (1, -1) for x in (limb([(s * .006, 1.716, .094), (s * .030, 1.726, .090), (s * .060, 1.748, .044)], [.0095, .0135, .005]), limb([(s * .058, 1.700, .030), (s * .050, 1.678, .068), (s * .022, 1.668, .096)], [.007, .0115, .009]))], limb([(0, 1.715, .090), (0, 1.660, .110), (0, 1.625, .108)], [.010, .020, .020]), ball((0, 1.603, .080), (.026, .015, .024)), k=.009)
        E = [(s * .0290, 1.6965, .086) for s in (1, -1)]; c.cut(*[ball(e, (.0205, .0135, .026), tilt((1 if e[0] > 0 else -1) * .36)) for e in E], ball((-.0055, 1.668, .126), (.0045, .0110, .014), tilt(.25)), ball((.0055, 1.668, .126), (.0045, .0110, .014), tilt(-.25)), *[ball((s * .043, 1.648, .064), (.010, .016, .018)) for s in (1, -1)], k=.003)
        m = bone_(c.skin().relax(1), 102); p = m.v; b = m.bumps(6); m.paint(lines, .85 * smooth(-b, .0006, .0018)); a = np.arctan2(p[:, 0], p[:, 2] - .040); mouth = smooth(np.abs(p[:, 1] - 1.634), .0145, .0125) * (p[:, 2] > .078) * smooth(np.abs(a), .62, .55)
        m.paint('#d8ccac', mouth); t = np.abs(((a * 9.5) % 1) - .5); m.paint('#160608', mouth * np.maximum(smooth(t, .40, .47), smooth(np.abs(p[:, 1] - 1.634 + .10 * np.abs(p[:, 0])), .0030, .0014))); m.push(-.0012 * mouth * smooth(t, .38, .47))
        for e in E: s = 1 if e[0] > 0 else -1; x, y = p[:, 0] - e[0], p[:, 1] - e[1]; u, v = x * math.cos(s * .36) + y * math.sin(s * .36), -x * math.sin(s * .36) + y * math.cos(s * .36); m.paint('#0a0204', smooth(np.hypot(u / .0205, v / .0130), 1.12, .95) * (p[:, 2] > .035)); k = smooth(np.hypot((u + s * .002) / .0125, (v + .001) / .0048), 1.05, .8) * (p[:, 2] > .035); m.paint(eye, k); m.paint('#fff2c8', .8 * smooth(np.hypot(u / .006, v / .0022), 1.05, .7) * (p[:, 2] > .035)); m.finish(glow=.95, metal=0, mask=k)
        brush(m, 'front', [[(.010, 1.775), (.016, 1.752), (.012, 1.735)], [(.040, 1.770), (.036, 1.755), (.042, 1.742)]], lines, .0016, 1); return m.bone('head')
    return [f]

def desollado():
    """The flayed one: a lean body without skin, a face of bone and two sickles of bone that grow from the forearms."""
    B = Build(.99, .86, .97); F = flesh(); W = horn('#d6c8a4'); K = cloth('#241a1e'); hot = '#ff7a26'; D = horn('#4a3430')
    back = lambda m: cracks(m, hot, 15, 6, smooth(m.n[:, 2], .0, -.35) * smooth(m.v[:, 1], 1.20, 1.32), .042)
    P = torso_(B, F, muscle=1.25, after=back) + both_(lambda s, n: [arm_(B, s, n, F, muscle=1.2, after=lambda m: cracks(m, hot, 17, 8, smooth(m.v[:, 1], 1.30, 1.18), .040)), hand_(s, n, D), leg_(B, s, n, F, muscle=1.2, after=lambda m: cracks(m, hot, 15, 9, smooth(m.v[:, 1], .56, .36), .040))]) + feet(D, bare=True, claws='#d6c8a4')(B)
    P += skull_face(W, '#ffb02a') + horns([([(.040, 1.762, .046), (.072, 1.796, .030), (.098, 1.838, -.012), (.104, 1.886, -.060)], True), ([(.054, 1.728, .012), (.082, 1.732, -.014), (.104, 1.750, -.050)], True)], horn('#6a5648'), .0170)
    P += cap(cloth('#160c0e', .2), front=1.776, side=62) + mane_(hair_('#1a1012', '#a83418'), [(7, 80, 280, 1.768, (.5, .30, 1.0, .6), .20, .026), (7, 90, 270, 1.722, (.5, -.1, 1.0, .9), .25, .028), (6, 110, 250, 1.680, (.4, -.4, .9, 1.0), .28, .028)])
    # Bone through the flesh: the spine, the collar and the plates of the shoulders and the shins.
    for i in range(6): y = 1.565 - i * .066; q = B.T.at(np.array(math.pi), np.array(y), -.002); P.append(lambda q=q, i=i: spike(core, [tuple(q), tuple(q + A(0, .010, -.026)), tuple(q + A(0, .034, -.050 + .004 * i))], [.017, .013, .0006], [.012, .009, .0005], (1, 0, 0), W, 190 + i, n=14))
    P += both_(lambda s, n: sode(B, s, n, W, 2, step=.044, top=1.600, a=(22, 158), lift=.012, flare=.010) + barbs('pad' + n, [((s * (SX + .058), 1.580, .010), (s * (SX + .108), 1.640, .000)), ((s * (SX + .062), 1.545, -.022), (s * (SX + .112), 1.590, -.050))], W, .0150) + greave(B, s, n, W, None, (.545, .190), lift=.006, knee=True))
    P += both_(lambda s, n: [lambda: spike('elbow' + n, [(s * (SX + .034), 1.205, .012), (s * (SX + .072), 1.260, -.030), (s * (SX + .078), 1.370, -.110), (s * (SX + .052), 1.480, -.205)], [.018, .029, .024, .0006], [.0085, .0095, .0070, .0005], (1, 0, 0), W, 67, n=44), bandage(B, s, n, cloth('#5a2a22', .5), 1.205, 1.170)])
    P += [skirt(B, (-26, 26), 1.165, torn(3, .70, .18, 3), K, .016, .012, 2, .010, 41, edge='#7a2a20', trim=.005), skirt(B, (150, 210), 1.165, torn(3, .74, .18, 4), K, .016, .016, 2, .010, 42, edge='#7a2a20', trim=.005), skirt(B, (30, 146), 1.165, torn(5, 1.02, .10, 5), K, .012, .020, 3, .010, 43), skirt(B, (214, 330), 1.165, torn(5, 1.02, .10, 6), K, .012, .020, 3, .010, 44), hoop(B.T, 1.172, .015, cloth('#8a6a48', .4), 'hips', .022, .010)]
    return P

def acolitoVelo():
    """The acolyte of the veil: a wide hat with the veil of the travellers of old, a sheet of paper for a face and a moon in the hand."""
    B = Build(.89, .94, .90); K = cloth('#27305a'); I = cloth('#11152a'); V = cloth('#6f8fc4', .7); G = '#a9b9d8'; S = hide('#7f93b4'); moon = '#5cf4ee'
    def fade(m): v = m.uv[:, 1]; m.rgb = lerp(m.rgb, hexes('#0c1024'), (.7 * smooth(v, .45, 1))[:, None]).astype(np.float32); p = m.v; k = smooth(np.abs(((p[:, 1] * 9 + .12 * np.sin(m.uv[:, 0] * 50)) % 1) - .5), .485, .497) * smooth(v, .30, .55) * m.face; m.paint(moon, .75 * k); m.finish(glow=.6, mask=.75 * k)
    P = torso_(B, I, plain=True, after=dressed('#27305a', '#11152a', '#11152a')) + both_(lambda s, n: [arm_(B, s, n, S, muscle=.5), hand_(s, n, S, wide=.92), trousers(B, s, n, I, [(y, min(o, .100), i, min(f, .092), min(b, .100)) for y, o, i, f, b in BAGGY]), wraps(B, s, n, I)]) + feet(I)(B)
    P += robe_top(B, K, edge=G) + sleeve(B, 1, 'L', K, .120, 1.16, 31, False, G, .09) + sleeve(B, -1, 'R', K, .120, 1.16, 32, False, G, .09)
    P += [skirt(B, (8, 180), 1.180, torn(6, .26, .20, 3), K, .014, .024, 6, .012, 41, after=fade), skirt(B, (180, 352), 1.180, torn(6, .26, .20, 4), K, .015, .024, 6, .012, 42, after=fade), skirt(B, (-22, 22), 1.180, [(0, .46), (.5, .34), (1, .46)], cloth('#d8dfec', .5), .012, .012, 1, .006, 43, edge=G, trim=.008), belt(B, cloth('#d8dfec', .5), 1.215, .090, .018), hoop(B.T, 1.215, .0075, cloth('#4a78c8', .3), 'hips', .028)]
    P += skull_(I) + hat_(lacquer('#1a2140', .5, .4), .222, .135, 1.752, G, slope=1.35)
    def face_(m):
        x, y = (m.uv[:, 0] - .5) * m.size[0], m.v[:, 1]; d = np.hypot(x, y - 1.690); e = np.hypot(x, y - 1.706); k = m.face * smooth(d, .0315, .0295) * smooth(e, .0255, .0275); m.paint(moon, k); m.finish(glow=.95, metal=0, mask=k); m.paint(INK, .8 * m.face * smooth(np.abs(d - .0335), .0016, .0006) * smooth(e, .024, .029))
        for h, w in ((1.628, .017), (1.614, .011)): m.paint('#7a1c30', m.face * smooth(np.abs(y - h), .0024, .0012) * smooth(np.abs(x), w, w - .003))
    F = Sec([(1.80, .060, .060, .088, .08), (1.70, .066, .066, .098, .08), (1.55, .066, .066, .108, .08)], 0, 1, 2.3); P.append(lambda: lame('head', F, (-46, 46), 1.762, [(0, 1.578), (.5, 1.562), (1, 1.578)], (.004, .012), th=.003, trim=.0032, sides='tblr', coat=cloth('#ece6d6', .2), seed=140, after=face_, step=.0016, shade_=False))
    # The veil hangs from the brim in long strips and leaves the face open.
    H = Sec([(1.76, .188, .188, .180, .196), (1.55, .196, .196, .186, .206), (1.10, .216, .216, .200, .236)], 0, 1, 2.0)
    def veil_w(m): k = .92 * smooth(m.v[:, 1], 1.735, 1.35); return weigh(m, head=1 - k, pelo=k)
    def worn(m): v = m.uv[:, 1]; m.rgb = lerp(m.rgb, hexes('#2a3a72'), (.75 * smooth(v, .15, 1))[:, None]).astype(np.float32); k = m.face * smooth(np.abs(v - .045), .014, .008); m.paint(G, k)
    for i, (a0, a1, y) in enumerate(((50, 100, 1.40), (103, 146, 1.24), (149, 211, 1.12), (214, 257, 1.24), (260, 310, 1.40))): P.append(skirt(B, (a0, a1), 1.756, torn(3, y, .10, 60 + i), V, .002, .010, 2, .009, 60 + i, sec=H, bone=veil_w, after=worn))
    P += beads([tuple(B.T.at(np.array(rad(a)), np.array(1.535 - .085 * (.5 + .5 * math.cos(rad(a)))), .026)) for a in range(-96, 97, 16)], .0125, lacquer('#d8dfec', .3, .4), 'torso', 13)
    P += [lambda s=s: tube([(s * .205, 1.750, .070), (s * .207, 1.700, .074), (s * .206, 1.640, .074)], [.0045, .0045, .0045], cloth('#a8324a', .3), 'pelo', 152, 20, 8)() for s in (1, -1)]
    # A sceptre with the horns of the moon and its light between them.
    M = lacquer('#a9b9d8', 1, .4); P += [haft(-.16, .44, .0125, lacquer('#1a2140', .5, .4)), gripping('#11152a', '#a9b9d8', -.10, .10, .0150), ring(.43, .022, .045, M), ring(-.16, .018, .030, M)]
    arc = lambda r, a0, a1: [(math.sin(a) * r, .610 - math.cos(a) * r) for a in np.linspace(a0, a1, 11)]
    for s in (1, -1): P.append(crescent([(s * x, y) for x, y in arc(.150, 0.0, 2.45)], [.036, .034, .028, .018, .0006], .0075, steel_('#9fb4d8', moon), 185 + s, n=60, W2=[.020, .018, .014, .009, .0006]))
    def pearl(): m = Clay(A(O(-.05, .57)) - A(0, 0, .05), A(O(.05, .68)) + A(0, 0, .05), .0022).add(ball(O(0, .625), (.040, .040, .040)), k=0).skin(); m.paint(moon); m.paint('#ffffff', .8 * smooth(m.n @ A(-.5, .6, .6), .50, .70)); return m.finish(glow=.95, metal=0).bone('arma')
    return P + [pearl] + [lambda s=s: banner('arma', [O(s * .016, .42, .012), O(s * .046, .32, .030), O(s * .038, .20, .026)], [.011, .012, .003], cloth('#a8324a', .3), 200 + s, n=18) for s in (1, -1)]

def basalt(colour='#54504e', hot='#ff6a1e'):
    """Rock in columns, with fire in some of its joints."""
    T = tones(colour, .22, 1.6)
    def f(m, seed=0, tone=0.0):
        p = m.v * A(1, .42, 1); d, who = cells(p, 15, seed + 2); ramp(m, .46 + tone + .22 * (who - .5) + .20 * m.n[:, 1] + .10 * noise(m.v, 40, seed), T); m.push(.0040 * smooth(d, .02, .16) - .002); m.paint(INK, .9 * smooth(d, .055, .025)); return m.finish(rough=.7, metal=.5)
    return f
def columns(bone, places, coat, seed=240, turn_=None):
    """Broken hexagonal columns: (root, direction, radius, length)."""
    out = []
    for i, (q, d, r, l) in enumerate(places):
        def f(q=A(q), d=A(d), r=r, l=l, i=i):
            d = d / np.linalg.norm(d); x = np.cross(d, A(.1, .2, 1)); x /= np.linalg.norm(x); y = np.cross(d, x); g = np.random.default_rng(seed + i); cut = g.uniform(-.25, .25, 2); rim_pts = [np.cos(a) * x * r + np.sin(a) * y * r for a in np.arange(6) * math.pi / 3 + .2]
            m = hull([tuple(q + e * 1.05) for e in rim_pts] + [tuple(q + e * .94 + d * (l + (e @ x) * cut[0] + (e @ y) * cut[1])) for e in rim_pts]); m = Clay(m.lo, m.hi, .0026).add(m, k=0).skin(); T = tones('#5e5a58', .24, 1.7); top_ = smooth(m.n @ d, .6, .85); ramp(m, .44 + .30 * top_ + .16 * m.n[:, 1] + .08 * noise(m.v, 50, seed + i), T); m.paint(INK, .35 * smooth(noise(m.v, (60, 60, 60), seed), .3, .5)); return hold(m.finish(rough=.7, metal=.5), bone)
        out.append(f)
    return out
def ram_head(coat, eye, hot):
    """The head of a ram: a short arched muzzle under a brow of rock."""
    def f():
        c = Clay((-.09, 1.55, -.11), (.09, 1.84, .24), .0016); c.add(ball((0, 1.728, -.004), (.060, .070, .084)), limb([(0, 1.748, .046), (0, 1.704, .098), (0, 1.650, .128)], [.046, .040, .031]), ball((0, 1.628, .128), (.034, .022, .026)), limb([(0, 1.650, .036), (0, 1.606, .074), (0, 1.590, .108)], [.042, .032, .024]), limb([(0, 1.62, -.030), (0, 1.71, -.020)], [.066, .060]), k=.020)
        c.add(*[x for s in (1, -1) for x in (limb([(s * .006, 1.738, .104), (s * .034, 1.746, .090), (s * .064, 1.768, .036)], [.0120, .0170, .007]), limb([(s * .046, 1.700, .050), (s * .032, 1.652, .100)], [.014, .010]), ball((s * .017, 1.632, .146), (.012, .010, .010)))], k=.008); c.cut(*[ball((s * .018, 1.630, .157), (.0072, .0055, .008)) for s in (1, -1)], limb([(-.040, 1.626, .080), (-.020, 1.611, .130), (0, 1.608, .146), (.020, 1.611, .130), (.040, 1.626, .080)], [.0035, .0060, .0065, .0060, .0035]), k=.003)
        m = coat(c.skin().relax(1), 102); p = m.v; m.paint(INK, .85 * smooth(-m.bumps(6), .0007, .0022)); b = m.bumps(6); m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.6 + .02, 0, 1), (.6 * smooth(b, .0012, .0030))[:, None]).astype(np.float32)
        x, y = p[:, 0], p[:, 1]; d = np.abs(x + .006 * np.sin(y * 120)); ember(m, np.where((p[:, 2] > .05) & (y > 1.69), d + .02 * smooth(y, 1.712, 1.690), 9).astype(np.float32), .0036, hot, '#ffe6b0')
        for s in (1, -1): q = np.linalg.norm((p - A(s * .0360, 1.729, .082)) @ turn(0, 0, s * .52) / A(.0200, .0074, .026), axis=1); m.paint('#060306', .98 * smooth(q, 1.55, 1.2)); k = smooth(q, 1.0, .88); m.paint(eye, k); m.paint('#fffbe8', .8 * smooth(q, .5, .3)); m.finish(glow=.95, metal=0, mask=k)
        return m.bone('head')
    return [f] + [lambda s=s: spike('head', [(s * .054, 1.724, -.010), (s * .094, 1.700, -.004), (s * .122, 1.660, .004)], [.012, .018, .013, .0006], [.006, .008, .005, .0006], (0, .1, 1), coat, 104, n=22) for s in (1, -1)]

def arieteBasalto():
    """The ram of basalt: a tall body of rock with fire in its joints, the curled horns of a ram and a pillar for a hammer."""
    B = Build(1.27, 1.02, 1.26); S = basalt(); hot = '#ff6a1e'; K = cloth('#2c2624'); R = cloth('#b89a62', .3); I = iron('#56545a'); L = lacquer('#3a3836', .5, .8)
    def heart(m): cracks(m, hot, 9, 5, smooth(m.n[:, 2], -.1, .3) * smooth(np.hypot(m.v[:, 0] * 1.1, m.v[:, 1] - 1.40), .19, .08), .050)
    P = torso_(B, S, muscle=1.3, after=heart) + both_(lambda s, n: [arm_(B, s, n, S, muscle=1.2, after=lambda m: cracks(m, hot, 10, 7, smooth(m.v[:, 1], 1.34, 1.20), .046)), hand_(s, n, S, wide=1.26), trousers(B, s, n, K), wraps(B, s, n, cloth('#5a4e48', .4), lift=.008)]) + feet(S, bare=True, big=1.22, strap='#5a4630', claws='#1c1e28')(B)
    P += ram_head(lacquer('#625c58', .4, .8), '#ffb42a', hot) + horns([([(.040, 1.778, .000), (.084, 1.822, -.030), (.136, 1.806, -.074), (.160, 1.742, -.084), (.158, 1.684, -.040), (.160, 1.672, .022), (.182, 1.702, .060), (.214, 1.728, .056)], True)], horn('#8f8672'), .0310)
    P += mane_(hair_('#1c1a24', '#7a3018'), [(7, 80, 280, 1.780, (.5, .5, .9, .7), .16, .030), (7, 95, 265, 1.715, (.5, .0, 1.0, .9), .22, .032), (6, 115, 245, 1.665, (.5, -.3, .9, 1.0), .27, .032)])
    # Columns of rock on the shoulders and the back, in steps.
    P += both_(lambda s, n: sode(B, s, n, L, 3, step=.058, edge='#8a8d9a', high=True, lift=.022) + columns('pad' + n, [((s * (SX + .030), 1.590, .034), (s * .55, 1, .10), .030, .070), ((s * (SX + .034), 1.585, -.026), (s * .60, 1, -.15), .032, .105), ((s * (SX - .026), 1.605, -.006), (s * .25, 1, -.05), .027, .085), ((s * (SX + .074), 1.555, .004), (s * .95, .8, 0), .026, .062)], S, 240) + bracer(B, s, n, I, '#8a8d9a', (1.325, 1.170), lift=.013) + greave(B, s, n, L, '#8a8d9a', lift=.018))
    P += columns('torso', [((s * x, y, -.115), (s * .25, .65, -1), .030, l) for s in (1, -1) for x, y, l in ((.045, 1.545, .085), (.100, 1.500, .070), (.050, 1.455, .060))], S, 260)
    P += [skirt(B, (-22, 22), 1.165, torn(3, .54, .12, 3), cloth('#5a2620'), .022, .016, 2, .012, 41, edge='#8a8d9a', trim=.008), skirt(B, (150, 210), 1.165, torn(3, .54, .12, 4), cloth('#5a2620'), .022, .020, 2, .012, 42, edge='#8a8d9a', trim=.008)] + tassets(B, L, '#8a8d9a', None, ((52, 27), (106, 26), (254, 26), (308, 27)), rows=3, step=.068, flare=.026) + [hoop(B.T, 1.174, .031, R, 'hips', .040, .012), rope([(.05, 1.15, .195), (.080, 1.05, .212), (.075, .93, .212)], [.021, .020, .028], R, sway, n=30), rope([(-.05, 1.15, .195), (-.080, 1.05, .212), (-.075, .93, .212)], [.021, .020, .028], R, sway, n=30)]
    return P + maul(hot)
def maul(hot):
    """A pillar of basalt across a long shaft, like the ram that breaks a gate."""
    I = iron('#56545a'); y0 = 1.02; T = tones('#5e5a58', .24, 1.7)
    def head():
        a = np.arange(6) * math.pi / 3; pts = [O(x, y0 + math.sin(t) * r, math.cos(t) * r) for x, r in ((-.200, .078), (-.180, .092), (.180, .092), (.200, .078)) for t in a]; m = hull(pts); m = Clay(m.lo, m.hi, .0030).add(m, k=0).skin(); ramp(m, .46 + .18 * m.n[:, 1] + .20 * np.abs(m.n[:, 0]) + .10 * noise(m.v, 30, 4), T); m.paint(INK, .4 * smooth(noise(m.v, (14, 70, 70), 8), .28, .45)); m.finish(rough=.7, metal=.5); return cracks(m, hot, 11, 12, 1.0, .040).bone('arma')
    def band(x): return tube([O(x, y0 + math.sin(t) * .0985, math.cos(t) * .0985) for t in np.linspace(0, 2 * math.pi, 7)], .0125, I, 'arma', 176, 60, 10)
    return [haft(-.60, 1.16, .0190, lacquer('#3a2a24', .5, .7, .6)), gripping(cord='#b89a62', y0=-.12, y1=.12, r=.0205), gripping(cord='#b89a62', y0=.32, y1=.54, r=.0205), head, band(-.115), band(.115), ring(.885, .032, .050, I), ring(1.145, .032, .050, I), ring(-.595, .026, .060, I)]

CASTAS = 'goblin chamanGoblin kabuto desollado acolitoVelo arieteBasalto'
