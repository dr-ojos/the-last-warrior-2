"""Sculpts the common demons, one body for each kind: the fifteen oni of the roads and six yōkai more. The goblins, the
beetle and the castes of the hordes are in tropa_castas.py.

  sh tools/blender/build.sh tropa oni            one or several names. Without names, all of them
  LOOK=<folder> DRAFT=1.6 ...                    only draws the clay there. NEAR=1 draws the head and the chest

Every design starts from its silhouette, with the build of the warriors: a head of an eighth of the height, long legs and an
upright back. Big shapes, few ornaments, quiet areas between them, and light that grows from the feet to the head.
The game moves them with the skeleton of the soldiers (src/tropa-garb.ts). REST, in tropa_kit.py, must match it.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tropa_kit import *
import clay; clay_picture = clay.picture

KINDS = 'oni ashigaru arquero bruto escudero acechador hechicero guadanero piromante duelista tambor sombra coloso verdugo espectro gozu mezu hitotsume namahage kappa kijo'
SASH = [(62, 1.560), (30, 1.520), (0, 1.468), (-35, 1.415), (-75, 1.370), (-110, 1.375), (-145, 1.420), (180, 1.490), (145, 1.545), (110, 1.580), (84, 1.590)]
STRAW, BONE, BRASS = '#a98a4c', '#d9cda9', '#b58a3a'
def feet(coat, sole=None, strap=None, **k): return lambda B: [f for x in twice(lambda s, n: foot_(s, n, coat, sole or lacquer(STRAW, 0, .4), strap, **k)) for f in x]
def both_(f): return [y for x in twice(f) for y in (x if isinstance(x, list) else [x])]

def oni():
    """The red demon of the tales: a wild black mane, two horns, a tiger skin and a club of iron."""
    B = Build(1.04); S = hide('#8c2a20'); dark_ = cloth('#34303f'); mane = hair_('#17131a', '#7c1712'); rop = cloth('#c2a25c', .3)
    P = torso_(B, S) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S), trousers(B, s, n, dark_), wraps(B, s, n, cloth('#77685a', .4), tie='#8c2018')]) + feet(S, strap='#6d5a34', bare=True)(B)
    P += demon_face(S, '#ffc83c') + horns([([(.030, 1.768, .050), (.046, 1.806, .060), (.056, 1.850, .046), (.050, 1.900, .020)], True)], horn('#cbbd98'), .0165)
    P += cap(cloth('#121016', .2)) + mane_(mane, [(9, 62, 298, 1.770, (.9, .75, .7, .5), .20, .030), (9, 72, 288, 1.735, (1.0, .25, .8, .8), .25, .032), (8, 88, 272, 1.690, (.9, -.2, .8, 1.0), .28, .032), (5, -50, 50, 1.782, (.5, 1.0, .9, .3), .15, .026)])
    P += [skirt(B, (-62, 132), 1.170, torn(6, .960, .10, 3), hide('#b8812f'), .026, .022, 4, .010, 41, after=tiger), skirt(B, (150, 262), 1.165, torn(5, .930, .11, 5), hide('#a87428'), .026, .022, 3, .010, 42, after=tiger)]
    P += [hoop(B.T, 1.178, .021, rop, 'hips', .024, .012), rope([(.03, 1.165, .150), (.055, 1.10, .165), (.050, 1.02, .172)], [.016, .015, .020], rop, sway, n=30), rope([(-.01, 1.165, .150), (-.030, 1.09, .168), (-.050, .985, .175)], [.016, .015, .020], rop, sway, n=30)]
    P += sode(B, 1, 'L', lacquer('#2f2b36'), 4, edge=BRASS, lace='#8c2018', high=True) + [strap(B, SASH, .0085, cloth('#5b4230', .3), .020)]
    P += both_(lambda s, n: [bandage(B, s, n, cloth('#b9a98c', .4), 1.325, 1.175)])
    return P + kanabo()
def kanabo(L=.92, r=.050, colour='#4b4c57', cord='#8c2018', rows=6, coat=None):
    """An iron club with eight faces and studs."""
    c = coat or iron(colour)
    def body(): y = np.array([.13, .15, .20, L * .55, L * .93, L]); w = np.array([.026, .034, .034, .046, .056, .044]) * r / .050; return c(loft([[O(math.cos(a) * v, h, math.sin(a) * v) for a in (np.arange(8) + .5) * math.pi / 4] for h, v in zip(y, w)], 6), 175).bone('arma')
    out = [body, gripping(cord=cord, y0=-.11, y1=.125, r=.0175), ring(-.12, .027, .026, c), ring(.135, .034, .024, lacquer(BRASS, 1))]
    for i in range(rows):
        h = lerp(.27, L - .06, i / (rows - 1)); v = np.interp(h, [.20, L * .55, L * .93, L], [.034, .046, .056, .044]) * r / .050
        for j in range(4): a = (j + .5 * (i % 2)) * math.pi / 2; d = A(math.cos(a), 0, math.sin(a)); q = A(O(0, h)); out.append(lambda q=q, d=d, v=v, i=i, j=j: spike('arma', [tuple(q + d * v * .85), tuple(q + d * (v + .014)), tuple(q + d * (v + .030))], [.0125, .0095, .0006], [.0125, .0095, .0006], (0, 1, 0), iron('#8a8d9a'), 176 + i, n=6))
    return out

def spear(L=1.86, back=-.62, colour='#5a2a1e', head='yari', steel=None, cord='#8c2018', butt=True):
    """A long shaft with its blade."""
    st = steel or steel_(); w = lacquer(colour, .5, .5); out = [haft(back, L - .30, .0135, w), gripping(cord=cord, y0=-.10, y1=.10, r=.0155), gripping(cord=cord, y0=.34, y1=.54, r=.0155), ring(L - .30, .022, .050, lacquer(BRASS, 1)), ring(L - .40, .019, .016, lacquer(BRASS, 1))]
    if butt: out.append(ring(back + .02, .019, .050, iron()))
    if head == 'yari': out.append(crescent([(0, L - .30), (0, L - .20), (0, L - .08), (0, L)], [.010, .021, .017, .0006], .0085, st)); out += [crescent([(s * .010, L - .285), (s * .050, L - .275), (s * .085, L - .230)], [.008, .010, .0006], .006, st, n=26) for s in (1, -1)]
    if head == 'naginata': out.append(crescent([(0, L - .30), (.010, L - .18), (.004, L - .02), (-.050, L + .16)], [.014, .034, .040, .0006], .0075, st, W2=[.014, .016, .018, .0006]))
    if head == 'tridente': out.append(crescent([(0, L - .30), (0, L - .16), (0, L + .02)], [.012, .017, .0006], .0085, st)); out += [crescent([(s * .006, L - .270), (s * .070, L - .250), (s * .082, L - .150), (s * .070, L - .040)], [.012, .013, .012, .0006], .0075, st) for s in (1, -1)]
    return out
def sword_(L=.92, w=.020, curve=.050, steel=None, cord='#b9a98c', wrap='#1b1a22', guard=BRASS, h=.0052, grip=.13):
    """A katana: long, slim and barely curved."""
    g = lacquer(guard, 1); return [blade(L, w, curve, .155, steel, h=h), gripping(wrap, cord, -grip, .135, .0150), ring(.146, .040, .011, g), ring(.160, .019, .020, g), ring(-grip - .004, .0170, .020, g)]
def hat_(coat, r=.215, high=.115, y=1.752, edge=None, seed=145, emblem=None, slope=1.0, torn_=False):
    """A hat of lacquer or straw: a wide cone that shades the face."""
    C = Sec([(1.99, r * .02, r * .02, r * .02, r * .02), (y, r, r, r, r)], 0, 1, 2.0); top = y + high; prof = lambda v: r * (.03 + .97 * v ** slope)
    def f():
        a = np.linspace(0, 2 * np.pi, 121); vs = np.linspace(0, 1, 46); g = np.random.default_rng(seed); bite = np.interp(a, np.linspace(0, 2 * np.pi, 40), np.r_[g.uniform(0, .10, 39), 0]) if torn_ else 0 * a; U, V = np.meshgrid(a, vs, indexing='ij'); R = prof(V) * (1 - bite[:, None] * smooth(V, .7, 1)); Y = top - high * V ** 1.08; P = np.stack([np.sin(U) * R, Y, np.cos(U) * R - .008], -1); Q = P - A(0, .007, 0); n, k = U.shape; i = np.arange(n * k).reshape(n, k); o = i + n * k; q = lambda a, b, c, d: np.stack([x.ravel() for x in (a, b, c, d)], 1)
        m = Mesh(np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]).astype(np.float32), np.concatenate([q(i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), q(o[:-1, :-1], o[1:, :-1], o[1:, 1:], o[:-1, 1:]), q(i[:-1, -1], o[:-1, -1], o[1:, -1], i[1:, -1])]))
        if m.n[:n * k, 1].mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
        coat(m, seed); up = np.r_[np.ones(n * k), np.zeros(n * k)]; v = np.tile(V.ravel(), 2); u = np.tile(U.ravel(), 2); m.rgb *= lerp(.30, 1, up)[:, None]; e = (1 - v) * r; m.hat = (u, v, up)
        if emblem: emblem(m, u, v, up)
        rim_(m, np.where(up > 0, e, 9), .0075, edge); return m.bone('head')
    return [f]
def weave(m, u, v, up): t = np.abs(((v * 15) % 1) - .5); m.push(-.0012 * smooth(t, .42, .5) * up); m.paint(INK, .55 * smooth(t, .40, .48) * up); m.rgb *= (.86 + .22 * np.sin(u * 60 + v * 9))[:, None]
def crest(outline_, coat, y=1.752, z=.092, lean=.0, high=.007, edge=None, seed=146, trim=.004):
    """An emblem that stands on the front of a helmet."""
    c, d = math.cos(lean), math.sin(lean); return [lambda: join(*[badge('head', q, (lambda k: lambda u, v, h: np.stack(np.broadcast_arrays(k * u, y + v * c - k * h * d, z - v * d + k * h * c), -1))(k), high, .6, trim, coat, seed, vox=.0015, foot=.0006, edge=edge) for k, q in ((1, outline_), (-1, (outline_ * A(-1, 1))[::-1]))]).bone('head')]
def closed(P): return P

def ashigaru():
    """The spearman: a wide lacquered hat, a simple cuirass and quick legs."""
    B = Build(.98); L = lacquer('#2c4a78'); K = cloth('#28304a'); u = cloth('#8d93a6', .6); D = lacquer('#1f2230')
    def moon(m, a, v, up): x, z = np.sin(a) * v, np.cos(a) * v; d = np.hypot(x, z - .52); e = np.hypot(x - .05, z - .57); k = up * smooth(d, .200, .188) * smooth(e, .150, .162); m.paint(BRASS, k); m.finish(metal=1, mask=k)
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=0), hand_(s, n, hide('#5f6c86')), trousers(B, s, n, u), wraps(B, s, n, cloth('#3b4058', .4), tie='#a8322a')]) + feet(cloth('#e0d8c4', .3), strap='#8c2018')(B)
    P += skull_(cloth('#15161f', .2)) + cheeks(L, edge=BRASS) + gaze('#ffb52e') + hat_(L, .200, .105, 1.742, BRASS, emblem=moon) + cuirass_(B, L, None, '#c9b98c', 5) + tassets(B, L, None, '#c9b98c', rows=2, step=.066)
    P += both_(lambda s, n: sode(B, s, n, L, 3, step=.044, lace='#c9b98c') + bracer(B, s, n, D)) + [belt(B, cloth('#a8322a'), 1.182, .040, .024)] + scarf(cloth('#a8322a'), tails=0)
    return P + spear()

def arquero():
    """The archer: a straw hat, one shoulder bare, a long quiver and a bow taller than him."""
    B = Build(.96); S = hide('#8f7a3c'); K = cloth('#4a4a2c'); H = cloth('#5c4630'); T = cloth('#c4a24a')
    P = torso_(B, S) + [arm_(B, 1, 'L', S), hand_(1, 'L', S), arm_(B, -1, 'R', S), hand_(-1, 'R', S)] + both_(lambda s, n: [trousers(B, s, n, H), wraps(B, s, n, cloth('#85764f', .4), tie='#3a2f22')]) + feet(cloth('#3a3428', .3), strap=STRAW)(B)
    P += robe_top(B, K, bare=1, edge='#c4a24a', lift=.030) + sleeve(B, -1, 'R', K, .070, 1.20, seed=33) + [skirt(B, (-70, 100), 1.170, torn(5, .93, .10, 7), K, .014, .022, 4, .010, 41), skirt(B, (96, 292), 1.170, torn(6, .90, .13, 8), K, .014, .022, 5, .010, 42)] + [belt(B, T, 1.178, .060, .036)]
    P += demon_face(hide('#c9a83e'), '#ff5a2a', tusk=.6) + cap(cloth('#1d1812', .2)) + hat_(lacquer(STRAW, 0, .3), .250, .110, 1.745, None, emblem=weave, slope=.92, torn_=True)
    P += mane_(hair_('#211b16'), [(7, 110, 250, 1.655, (.5, -.5, .7, 1.0), .30, .026)]) + sode(B, 1, 'L', lacquer('#4b3420'), 4, lace='#c4a24a', high=True) + [strap(B, SASH, .008, cloth('#3a2a1c', .3)), bandage(B, 1, 'L', cloth('#c9bb98', .4), 1.330, 1.170), bandage(B, -1, 'R', cloth('#3a2a1c', .4), 1.310, 1.175)]
    Q = [(-.150, 1.700, -.175), (.060, 1.330, -.185), (.130, 1.200, -.170)]; P += [tube(Q, [.050, .046, .040], lacquer('#5a2a1e'), 'torso', 34, 40, 18), tube([Q[0], (-.128, 1.662, -.176)], [.056, .055], lacquer(BRASS, 1), 'torso', 35, 8, 18)]
    for i in range(5): a = i * 1.26; q = A(Q[0]) + A(math.cos(a) * .026, .0, math.sin(a) * .026); d = A(-.49, .86, 0) * (.13 + .02 * (i % 2)); P += [tube([tuple(q), tuple(q + d)], .0045, lacquer(BONE, 0), 'torso', 36, 8, 8)] + [(lambda q=q, d=d, j=j: spike('torso', [tuple(q + d * .45), tuple(q + d * .75), tuple(q + d * 1.05)], [.004, .017, .006], [.0012] * 3, (math.cos(j), 0, math.sin(j)), cloth('#d8d2c0', .3), 37, n=8)) for j in (0, 1.57)]
    return P + bow()
def bow():
    """A long bow, held under its middle. In the hand its string looks back."""
    w = lacquer('#3c1c18', .5, .5); lo, up = (0, -.62, -.170), (0, .94, -.195); out = [tube([Z_(*lo), Z_(0, -.60, -.120), Z_(0, -.46, -.045), Z_(0, -.22, .012), Z_(0, 0, .021)], [.006, .010, .0125, .0145, .0155], w, 'zurda', 190, 60), tube([Z_(0, 0, .021), Z_(0, .28, .048), Z_(0, .60, .010), Z_(0, .84, -.075), Z_(0, .93, -.150), Z_(*up)], [.0155, .0145, .0125, .010, .008, .005], w, 'zurda', 191, 70), tube([Z_(*lo), Z_(*up)], .0024, cloth('#e2dcc8', 0), 'zurda', 192, 20, 6)]
    for y, z in ((-.36, -.012), (-.20, .014), (.26, .047), (.46, .034), (.64, .000)): out.append(tube([Z_(0, y - .012, z), Z_(0, y + .012, z)], .0168, lacquer(BRASS, 1), 'zurda', 193, 8, 14))
    return out + [tube([Z_(0, -.075, .018), Z_(0, .085, .026)], .0195, cloth('#8c2018', .3), 'zurda', 194, 20, 16)]
def robe_top(B, coat, bare=0, edge=None, seed=25, open_=1.36, lift=.017):
    """The top of a kimono that crosses on the chest. `bare` leaves that shoulder out."""
    a1 = 178; out = []
    def aft(m): damask(m, (m.uv[:, 0] - .5) * m.size[0], m.v[:, 1], m.face * 1.0)
    for s in (1, -1):
        T = Sec(B.T.rows, 0, s, 2.25);
        if s == bare: out.append(lambda s=s, T=T: lame(core, T, (-30, 180), [(0, 1.345), (.3, 1.385), (.6, 1.40), (1, 1.46)], 1.165, lift + .002, trim=.010, edge=edge, sides='t', coat=coat, seed=seed + 1, after=aft, step=.0027, shade_=False)); continue
        out.append(lambda s=s, T=T: lame(core, T, (-16, 180), [(0, open_ - .10), (.10, open_), (.22, 1.500), (.34, 1.592), (.44, 1.612), (.7, 1.622), (1, 1.626)], 1.165, lift if s > 0 else lift + .005, trim=.012, edge=edge, sides='t', coat=coat, seed=seed + s, after=aft, step=.0027, shade_=False))
    return out
def sleeve(B, s, n, coat, wide=.085, y=1.18, seed=31, torn_=True, edge=None, drop=0.0):
    """A sleeve that opens towards the wrist. `drop` lets its back edge hang."""
    x = s * SX; k = B.limbs; R = [(1.626, .003, .003, .003, .003), (1.620, .026, .040, .028, .028), (1.606, .046 * k, .054, .050 * k, .050 * k), (1.56, .062 * k, .054, .066 * k, .066 * k), (1.45, .058 * k + wide * .15, .052, .062 * k + wide * .15, .064 * k + wide * .25), (1.33, .055 + wide * .30, .050, .060 + wide * .30, .066 + wide * .65 + drop * .4), (y - .02, .055 + wide * .5, .052, .060 + wide * .45, .070 + wide + drop)]; S = Sec(R, x, s)
    def aft(m):
        damask(m, (m.uv[:, 0] - .5) * m.size[0], m.v[:, 1], m.face * smooth(m.uv[:, 1], .10, .25))
        if edge: curls(m, [(t * m.size[0], m.size[1] * .17, .025, 1 if t > 0 else -1) for t in (-.36, -.12, .12, .36)], edge)
    return [lambda: lame(lambda m: blend(m, [(EL + .045, 'arm' + n), (EL - .060, 'elbow' + n)]), S, (-180, 180), 1.6255, torn(7, y, .045, seed + 5) if torn_ else y, lambda u, v: .005 + .006 * np.sin(u * 38 + 3 * v) * v, th=.004, trim=.010 if edge else 0, edge=edge, sides='b', coat=coat, seed=seed, after=aft, step=.0016, shade_=False)]

def bruto():
    """The brute: the widest of all, with one great horn, a cuirass tied with ropes and a tree of a club."""
    B = Build(1.30, 1.16, 1.34); S = hide('#4f7048'); K = cloth('#33312c'); R = cloth('#b8a06a', .3); L = lacquer('#4a3a2c')
    P = torso_(B, S, muscle=1.25) + both_(lambda s, n: [arm_(B, s, n, S, muscle=1.3), hand_(s, n, S, wide=1.28), trousers(B, s, n, K), wraps(B, s, n, cloth('#6d604a', .4), lift=.008)]) + feet(S, bare=True, strap='#6d5a34', big=1.22)(B)
    P += demon_face(S, '#ff9a2e', w=1.10, tusk=2.0, brow=1.25, chin=1.35) + cap(cloth('#b9b4a4', .2)) + horns([([(0, 1.752, .070), (0, 1.802, .108), (0, 1.862, .112), (0, 1.930, .070)], False), ([(.046, 1.755, .040), (.074, 1.784, .046), (.088, 1.824, .032)], True)], horn('#d2c4a0'), .0215)
    P += mane_(hair_('#b7b2a2'), [(9, 66, 294, 1.765, (1.0, .55, .6, .6), .17, .030), (9, 80, 280, 1.715, (1.0, .0, .7, .9), .21, .032), (6, 110, 250, 1.665, (.8, -.4, .6, 1.0), .22, .030)])
    P += beads([tuple(Sec([(1.62, .10, .10, .09, .10), (1.40, .17, .17, .15, .12)], 0, 1, 2).at(np.array(rad(a)), np.array(1.585 - .105 * (.5 + .5 * math.cos(rad(a)))), .035)) for a in range(0, 360, 20)], .031, lacquer('#6b2a20', .5, .5), 'torso', 17)
    P += [lambda: lame(core, B.T, (-74, 74), [(0, 1.36), (.5, 1.385), (1, 1.36)], [(0, 1.20), (.5, 1.16), (1, 1.20)], (.016, .028, .022), trim=.0070, edge='#8a8d9a', sides='tblr', coat=L, seed=21, keel=[(.5, .010, .4)], step=.0026)] + [strap(B, [(a, 1.325) for a in range(0, 360, 30)], .013, R, .032), strap(B, [(a, 1.245) for a in range(0, 360, 30)], .013, R, .032)]
    P += [skirt(B, (-150, 150), 1.165, torn(7, .93, .12, 3), hide('#5a4632'), .020, .030, 5, .012, 41), skirt(B, (146, 214), 1.165, torn(3, .86, .10, 5), hide('#4a3a2a'), .020, .030, 2, .012, 42), hoop(B.T, 1.172, .029, R, 'hips', .034, .012), rope([(.05, 1.15, .190), (.085, 1.06, .205), (.080, .95, .205)], [.021, .020, .028], R, sway, n=30), rope([(-.02, 1.15, .190), (-.045, 1.04, .210), (-.060, .91, .215)], [.021, .020, .028], R, sway, n=30)]
    P += both_(lambda s, n: bracer(B, s, n, iron('#55565f'), None, (1.325, 1.170), lift=.012) + ([] if s < 0 else sode(B, s, n, L, 3, step=.056, edge='#8a8d9a', high=True, lift=.022)))
    return P + kanabo(1.22, .086, '#4a3c30', '#b8a06a', 7, lacquer('#5a4836', .5, .8, 1.0))

def escudero():
    """The shield bearer: a closed helmet, a heavy cuirass and a tall shield with the face of a demon."""
    B = Build(1.10); L = lacquer('#8a6a34'); D = lacquer('#33313a'); K = cloth('#3a3338'); I = iron('#6d6f7a')
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=0), hand_(s, n, K), trousers(B, s, n, K), wraps(B, s, n, K)]) + feet(K, strap='#8a6a34')(B)
    P += skull_(K) + bowl(D, '#b58a3a', ribs=8) + neckguard(L, None, '#d9cda9', 4) + visor(D, '#b58a3a') + cheeks(D, edge='#b58a3a') + gaze('#ff7a2a') + crest(outline([(0, -.022), (.018, -.006), (.050, .050, -.10), (.026, .020, .06), (0, .034)], True), lacquer(BRASS, 1), 1.748, .090, .15)
    P += cuirass_(B, L, '#33313a', '#3a2320', 5) + tassets(B, L, None, '#3a2320') + both_(lambda s, n: sode(B, s, n, L, 4, lace='#3a2320', high=True, lift=.018) + bracer(B, s, n, D, '#b58a3a') + greave(B, s, n, D, '#b58a3a')) + [belt(B, cloth('#7c2a22'), 1.182, .046, .026)]
    return P + kanabo(.84, .046, '#4b4c57', '#7c2a22', 5) + shield()
def shield():
    """A tall shield of planks and iron. Its face looks along +Z and the arm goes behind."""
    out = outline([(0, .40, -.06), (.20, .34, .04), (.225, .0, .03), (.18, -.30, .06), (0, -.42)], True); place = lambda u, v, h: np.stack(np.broadcast_arrays(ZURDA[0] + u, ZURDA[1] + v, h - .9 * u * u), -1); W = lacquer('#6a4526', .3, 1.0, 1.0); I = iron('#7a7d88')
    def planks(m, e):
        x, y = m.flat[:, 0], m.flat[:, 1]; d = np.abs(((x / .075) % 1) - .5); m.paint(INK, .8 * smooth(d, .455, .485) * smooth(e, .022, .026)); m.push(-.0016 * smooth(d, .45, .49))
        for h in (.215, -.215): k = smooth(np.abs(y - h), .0215, .0195); m.push(.0035 * k); m.paint('#4a4c56', k); m.finish(metal=1, mask=k); m.paint(INK, .7 * smooth(np.abs(np.abs(y - h) - .0225), .002, .0008)); r = np.hypot(((x / .062 + .5) % 1 - .5) * .062, y - h); m.push(.004 * smooth(r, .0085, .004)); m.paint('#a9adb9', smooth(r, .0075, .0055))
    P = [lambda: badge('zurda', out, place, .020, .9, .020, W, 195, vox=.0030, foot=.016, edge='#5a5d68', after=planks)]
    # The face: brows, nose and fangs of brass over the planks.
    G = lacquer(BRASS, 1); f = lambda pts, high, seed: (lambda: badge('zurda', outline(pts), lambda u, v, h: place(u, v, h + .018), high, .55, 0, G, seed, vox=.0022, foot=.002))
    for s in (1, -1): P += [f([(s * .012, .040), (s * .060, .070, .06 * s), (s * .150, .130), (s * .110, .040, .06 * s), (s * .040, .012)][::s], .016, 196)]; P.append(lambda s=s: spike('zurda', [tuple(place(s * .070, -.150, .030)), tuple(place(s * .078, -.090, .055)), tuple(place(s * .062, -.030, .062))], [.016, .013, .0006], [.012, .010, .0006], (0, 0, 1), horn(BONE), 198, n=18)); P.append(lambda s=s: spike('zurda', [tuple(place(s * .075, .150, .025)), tuple(place(s * .125, .215, .060)), tuple(place(s * .120, .300, .075))], [.020, .016, .0006], [.017, .013, .0006], (0, 0, 1), horn(BONE), 199, n=22))
    def eyes_(): m = join(*[badge('zurda', outline([(s * .035, .004), (s * .110, .030), (s * .085, -.006)][::s]), lambda u, v, h: place(u, v, h + .020), .003, .6, 0, G, 197, vox=.0018, foot=.001) for s in (1, -1)]); m.paint('#ff7a2a'); return m.finish(glow=.9, metal=0).bone('zurda')
    return P + [f([(0, .030), (.030, -.040), (.020, -.062), (-.020, -.062), (-.030, -.040)], .030, 200), eyes_, f([(-.090, -.150), (-.060, -.112, -.05), (.060, -.112), (.090, -.150), (.050, -.185, -.06), (-.050, -.185)], .008, 201)]

def acechador():
    """The stalker: thin, all in black, with a mask of hannya and a scarf that runs behind."""
    B = Build(.93); K = cloth('#26222c'); G = cloth('#3c3542'); R = cloth('#9c2622'); I = iron('#4c4e59'); M = hide('#d3c2a8')
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=.6), hand_(s, n, K), trousers(B, s, n, K, pleats=9), wraps(B, s, n, G, y0=.60, tie='#9c2622')]) + feet(K, strap='#9c2622')(B)
    P += robe_top(B, G, open_=1.40) + [skirt(B, (-34, 34), 1.170, torn(3, .88, .10, 3), K, .012, .010, 2, .008, 41, edge='#9c2622', trim=.006), skirt(B, (40, 160), 1.170, torn(4, .98, .08, 4), G, .010, .016, 3, .008, 42), skirt(B, (200, 320), 1.170, torn(4, .98, .08, 5), G, .010, .016, 3, .008, 43), belt(B, R, 1.185, .060, .018), strap(B, [(-62 + 0, 1.560), (-30, 1.52), (0, 1.468), (35, 1.415), (75, 1.370), (110, 1.375), (145, 1.42), (180, 1.49), (215, 1.545), (250, 1.58), (276, 1.59)], .007, cloth('#4a3a30', .3), .018)]
    P += demon_face(M, '#ff3a22', w=.94, mouth='open', tusk=.9, lines='#4a1410') + horns([([(.032, 1.758, .056), (.052, 1.786, .070), (.064, 1.822, .064), (.066, 1.858, .044)], True)], horn('#4a2a22'), .0115) + hood(K, tail=1.56, gap=58) + scarf(R, tails=2, fat=.022)
    P += both_(lambda s, n: [bandage(B, s, n, G, 1.375, 1.30)] + bracer(B, s, n, I, None, (1.310, 1.170), lift=.010) + sode(B, s, n, I, 2, step=.040, a=(30, 150)))
    P += [tube([(.13, 1.60, -.150), (0, 1.42, -.165), (-.13, 1.24, -.150)], .0165, lacquer('#1d1a22', .5, .4), 'torso', 44, 30, 14)]
    return P + sword_(.76, .0185, .016, steel_('#6d7180'), '#9c2622', guard='#4c4e59')

def hechicero():
    """The sorcerer: a tall hat, a long violet robe with wide sleeves and slips of paper that hold his curses."""
    B = Build(.95); K = cloth('#4b3570'); I = cloth('#241d36'); G = '#b58a3a'; S = hide('#7a6a94')
    P = torso_(B, I, plain=True, after=dressed('#4b3570', '#241d36', '#e0d8d2')) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S), trousers(B, s, n, I, SLACK, 11)]) + feet(cloth('#d8d0de', .3), lacquer('#1d1a22'))(B)
    P += robe_top(B, K, edge=G) + sleeve(B, 1, 'L', K, .115, 1.15, 31, False, G, .05) + sleeve(B, -1, 'R', K, .115, 1.15, 32, False, G, .05) + [skirt(B, (12, 180), 1.170, torn(6, .30, .09, 3), K, .016, .030, 6, .014, 41, edge=G, trim=.010, sides='lb'), skirt(B, (180, 348), 1.170, torn(6, .30, .09, 4), K, .017, .030, 6, .014, 42, edge=G, trim=.010, sides='rb'), skirt(B, (-22, 22), 1.170, .52, I, .012, .016, 1, .006, 43, edge=G, trim=.010), belt(B, cloth('#1c1728'), 1.190, .080, .024), hoop(B.T, 1.190, .008, cloth('#b58a3a', .2), 'hips', .032)]
    P += demon_face(hide('#e0d8d2'), '#c06bff', w=.95, tusk=.7, lines='#3a1f55') + cap(cloth('#17131f', .2)) + horns([([(.034, 1.760, .054), (.050, 1.792, .066), (.056, 1.826, .056)], True)], horn('#8f7fae'), .0105)
    P += [lambda: lame('head', Sec([(1.965, .010, .010, -.020, .090), (1.950, .030, .030, .000, .096), (1.90, .042, .042, .028, .098), (1.84, .049, .049, .052, .090), (1.785, .050, .050, .066, .080)], 0, 1, 2), (-180, 180), 1.962, 1.788, lambda u, v: .005 + .003 * np.sin(v * 16), trim=.007, edge=G, sides='b', coat=lacquer('#1d1a28', .5, .4), seed=145, step=.0026, shade_=False)]
    P += mane_(hair_('#cfc8d8'), [(8, 78, 282, 1.700, (.55, -.55, .5, 1.0), .34, .026), (7, 100, 260, 1.660, (.4, -.7, .5, 1.0), .44, .028)]) + [lock(hair_('#cfc8d8'), [(s * .012, 1.600, .078), (s * .016, 1.560, .098), (s * .012, 1.500, .110), (s * .004, 1.420, .118)], .013, 150, bone='head') for s in (1, -1)]
    def seal(m): u, t = m.u, m.t; m.paint('#1a0f22', .9 * smooth(np.abs(u), .92, .98)); g = smooth(np.abs(np.sin(t * 17) * .5 + .3 * np.sin(u * 5 + t * 9)), .16, .08) * (np.abs(u) < .6) * (t > .12) * (t < .9); m.paint('#a01c2c', g)
    for a, y in ((52, 1.150), (-58, 1.155), (120, 1.155), (-128, 1.150)): q = B.S.at(np.array(rad(a)), np.array(y), .050); d = A(math.sin(rad(a)), 0, math.cos(rad(a))); P.append(lambda q=q, d=d, a=a: banner(sway, [tuple(q), tuple(q + d * .012 - A(0, .10, 0)), tuple(q + d * .030 - A(0, .24, 0))], [.030, .030, .030], cloth('#e6dcc0', .2), int(a) + 200, face=tuple(d), n=22, after=seal))
    return P + staff()
def staff(light='#c06bff', colour='#33213a'):
    """A staff with rings of brass round a stone of light."""
    G = lacquer(BRASS, 1); w = lacquer(colour, .5, .6); out = [haft(-.70, 1.00, .0145, w), gripping(y0=-.10, y1=.10, r=.0165, cord='#7b4bb0'), gripping(y0=.30, y1=.50, r=.0165, cord='#7b4bb0'), ring(.99, .024, .050, G), ring(-.69, .022, .050, G)]
    R = [O(math.sin(a) * .098, 1.130 - math.cos(a) * .118) for a in np.linspace(0, 2 * math.pi, 26)]; out += [tube(R, [.0125, .0085, .0125], G, 'arma', 174, 80, 12), crescent([(0, 1.235), (0, 1.290), (0, 1.345)], [.012, .016, .0006], .010, G, n=22)]
    for s in (1, -1):
        for h in (1.10, 1.17): out.append(tube([O(s * .098 + math.sin(a) * .030, h - .030 - math.cos(a) * .030, .004 * s) for a in np.linspace(0, 2 * math.pi, 14)], .0042, G, 'arma', 176, 30, 8))
    def stone(): k = A(O(0, 1.125)); m = hull([tuple(k + A(0, .075, 0)), tuple(k - A(0, .070, 0))] + [tuple(k + A(math.cos(a) * .036, .008, math.sin(a) * .036)) for a in np.arange(6) * math.pi / 3]); m = Clay(m.lo, m.hi, .0018).add(m, k=0).skin(); m.paint(light); m.paint('#ffffff', .75 * smooth(m.n @ A(-.5, .6, .6), .55, .75)); return m.finish(glow=.95, metal=0).bone('arma')
    return out + [stone]

def guadanero():
    """The reaper: a hood without a face, only two lights, a torn robe down to the feet and a scythe as tall as him."""
    B = Build(.98); K = cloth('#2f5a58'); I = cloth('#1a2a2e'); S = hide('#9fb5a8')
    P = torso_(B, I, plain=True, after=dressed('#2f5a58', '#1a2a2e', '#b9bcae')) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S), trousers(B, s, n, I, [(y, min(o, .100), i, min(f, .092), min(b, .100)) for y, o, i, f, b in BAGGY]), wraps(B, s, n, cloth('#5a6a62', .4))]) + feet(I, strap='#5a6a62')(B)
    P += robe_top(B, K, open_=1.45) + sleeve(B, 1, 'L', K, .075, 1.24, 31) + sleeve(B, -1, 'R', K, .075, 1.24, 32) + [skirt(B, (6, 180), 1.175, torn(6, .46, .22, 3), K, .014, .024, 5, .014, 41), skirt(B, (180, 354), 1.175, torn(6, .46, .22, 4), K, .015, .024, 5, .014, 42), belt(B, cloth('#8f9a7a'), 1.185, .034, .020), rope([(.02, 1.17, .135), (.045, 1.08, .160), (.040, .96, .170)], [.011, .010, .015], cloth('#8f9a7a', .3), sway, n=30)]
    P += demon_face(hide('#d9d6c4'), '#54f0d0', w=.95, tusk=.6, brow=.8, lines='#14282a') + hood(K, tail=1.50, gap=46, peak=.05, depth=.042) + hood_locks(hair_('#c9d6cc')) + both_(lambda s, n: [bandage(B, s, n, cloth('#8a9a8c', .4), 1.310, 1.175)] + (sode(B, s, n, lacquer('#23343a'), 3, step=.044, edge='#8f9a7a', high=True) if s > 0 else []))
    P += beads([tuple(B.T.at(np.array(rad(a)), np.array(1.560 - .120 * (.5 + .5 * math.cos(rad(a)))), .030)) for a in range(-100, 101, 20)], .0145, horn(BONE), 'torso', 11)
    return P + scythe()
def hood_locks(coat): return [lock(coat, [(s * .050, 1.735, .062), (s * .074, 1.680, .092), (s * .078, 1.600, .112), (s * (.062 + .02 * i), 1.480 - .05 * i, .126)], .017, 150 + i, bone='head') for s in (1, -1) for i in range(2)]
def scythe(steel=None, colour='#2a2024', cord='#5a6a62', big=1.0, back=True):
    st = steel or steel_('#7f97a0'); out = [haft(-.62, 1.32, .0145, lacquer(colour, .5, .6, .6)), gripping(cord=cord, y0=-.10, y1=.10, r=.0168), gripping(cord=cord, y0=.34, y1=.54, r=.0168), ring(1.305, .027, .085, iron('#5a5d68')), ring(-.61, .020, .055, iron('#5a5d68'))]
    out.append(crescent([(-.020, 1.315), (.16 * big, 1.375 * 1), (.40 * big, 1.330), (.60 * big, 1.200), (.72 * big, 1.000)], [.030 * big, .046 * big, .050 * big, .036 * big, .0006], .0085, st, n=90, W2=[.030 * big, .030 * big, .024 * big, .014 * big, .0006]))
    if back: out.append(crescent([(.010, 1.310), (-.075, 1.345), (-.150, 1.300)], [.020, .017, .0006], .009, iron('#5a5d68'), n=26))
    return out

def piromante():
    """The fire priest: skin of coal with cracks of ember, a mane that burns and a staff with a brazier."""
    B = Build(1.0); hot = '#ff7a1e'; S = hide('#4a2f2c'); K = cloth('#6e2618'); I = cloth('#2a1f20')
    def glowing(m): cracks(m, hot, 15, 4, smooth(m.v[:, 1], 1.10, 1.35))
    P = torso_(B, S, after=glowing) + both_(lambda s, n: [arm_(B, s, n, S, after=lambda m: cracks(m, hot, 17, 6)), hand_(s, n, S), trousers(B, s, n, I), wraps(B, s, n, cloth('#6a4a36', .4), tie=hot)]) + feet(S, strap='#6a4a36', bare=True)(B)
    def burnt(m): y = m.v[:, 1]; e = noise(m.v, 26, 9); k = smooth(m.uv[:, 1] + .10 * e, .80, .90); m.paint('#120a0a', .9 * k); l = smooth(np.abs(m.uv[:, 1] + .10 * e - .80), .022, .010) * m.face; m.paint(hot, l); m.finish(glow=.9, mask=l)
    P += robe_top(B, K, bare=1, edge='#c88a34', lift=.030) + sleeve(B, -1, 'R', K, .085, 1.22, 32) + [skirt(B, (8, 180), 1.170, torn(6, .60, .18, 3), K, .014, .026, 5, .012, 41, after=burnt), skirt(B, (180, 352), 1.170, torn(6, .60, .18, 4), K, .015, .026, 5, .012, 42, after=burnt), belt(B, cloth('#c88a34'), 1.182, .050, .036)]
    P += demon_face(S, '#ffd23c', tusk=1.1, after=lambda m: cracks(m, hot, 24, 8, smooth(m.v[:, 1], 1.70, 1.76) + smooth(m.v[:, 1], 1.65, 1.61))) + cap(cloth('#1a1012', .2)) + horns([([(.034, 1.764, .050), (.060, 1.790, .060), (.082, 1.830, .046), (.084, 1.880, .016)], True)], horn('#2a1c1c'), .015)
    P += mane_(hair_('#8c1f10', '#ffb22e', glow=True), [(8, 60, 300, 1.775, (.5, 1.2, .8, -.3), .24, .030), (9, 72, 288, 1.735, (.8, .9, .9, -.2), .25, .030), (7, 95, 265, 1.690, (.7, .4, 1.0, -.1), .25, .028), (4, -44, 44, 1.785, (.35, 1.4, .6, -.3), .17, .024)])
    P += beads([tuple(B.T.at(np.array(rad(a)), np.array(1.565 - .115 * (.5 + .5 * math.cos(rad(a)))), .022)) for a in range(-110, 111, 20)], .0165, lacquer('#2a1c1c', .5, .4), 'torso', 12) + both_(lambda s, n: bracer(B, s, n, lacquer('#c88a34', 1), None, (1.300, 1.190), back_=False, lift=.012))
    G = iron('#55423a'); P += [haft(-.70, 1.02, .0145, lacquer('#2a1c1c', .5, .7)), gripping(cord='#c88a34', y0=-.10, y1=.10, r=.0165), gripping(cord='#c88a34', y0=.30, y1=.50, r=.0165), ring(1.00, .026, .060, G)]
    for i in range(5): a = i * 2 * math.pi / 5 + .3; c, d = math.cos(a), math.sin(a); P.append(lambda c=c, d=d: spike('arma', [O(c * .018, 1.02, d * .018), O(c * .085, 1.07, d * .085), O(c * .092, 1.16, d * .092), O(c * .058, 1.25, d * .058)], [.012, .013, .011, .0006], [.007, .008, .007, .0005], (c, 0, d), iron('#55423a'), 175, n=26))
    flame = hair_('#e2431a', '#ffe08a', glow=True)
    for i in range(6): a = i * 1.05; c, d = math.cos(a) * .026, math.sin(a) * .026; P.append(lock(flame, [O(c, 1.06, d), O(c * 1.6, 1.13, d * 1.6), O(c * .9, 1.22, d * .9), O(c * 1.2 + .02, 1.32 + .05 * (i % 2), d * 1.2)], .030, 180 + i, .5, 'arma'))
    return P

def duelista():
    """The duellist: a white cuirass, a helmet with the moon and a sword longer than anyone's."""
    B = Build(1.0); L = lacquer('#c9ccd6', .5, .6); D = lacquer('#2a3350'); K = cloth('#33415f'); W_ = cloth('#c9cad2', .8); G = '#b58a3a'
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=0), hand_(s, n, D), trousers(B, s, n, K, WIDE, 11, after=lambda m: m.paint('#c9cad2', .8 * smooth(np.abs(m.v[:, 1] - .235), .012, .009)))]) + feet(cloth('#e2dfd6', .3), strap='#2a3350')(B)
    P += skull_(cloth('#15161f', .2)) + bowl(D, G, ribs=10) + neckguard(D, G, '#c9ccd6', 4) + visor(D, G) + cheeks(lacquer('#b9bcc8', .5, .5), edge=G) + gaze('#ff3a2e') + crest(outline([(0, -.012), (.050, .010, .10), (.112, .080, .10), (.134, .168), (.084, .098, -.10), (.040, .044, -.08), (0, .036)], True), lacquer('#d8ab4a', 1), 1.752, .090, .10, .006, trim=0)
    P += cuirass_(B, L, G, '#2a3350', 5) + tassets(B, L, G, '#2a3350', rows=3) + both_(lambda s, n: sode(B, s, n, L, 4, edge=G, lace='#2a3350', high=True) + bracer(B, s, n, D, G)) + [belt(B, cloth('#8c2432'), 1.186, .050, .026)]
    P += mane_(hair_('#d6d9e2'), [(5, 150, 210, 1.660, (.3, -.5, .8, 1.0), .46, .024)]) + [tube([(.150, 1.215, .080), (.185, 1.120, -.120), (.200, .985, -.400), (.190, .900, -.620)], [.0165, .0170, .0160, .0140], lacquer('#7c1f2c', .5, .4), 'hips', 44, 50, 14)]
    return P + sword_(1.10, .0205, .075, None, '#e0dccf', '#2a3350', G)

def tambor():
    """The drummer: a demon of thunder with a shaved crown, a great drum on his belly and a stick with a brass head."""
    B = Build(1.16, 1.06, 1.20); S = hide('#a8842e'); K = cloth('#3a3052'); R = cloth('#d2c08a', .3); G = lacquer(BRASS, 1)
    P = torso_(B, S, muscle=1.15) + both_(lambda s, n: [arm_(B, s, n, S, muscle=1.15), hand_(s, n, S, wide=1.12), trousers(B, s, n, K), wraps(B, s, n, cloth('#8a7a52', .4), lift=.007, tie='#6a3aa0')]) + feet(S, bare=True, strap='#6d5a34', big=1.12)(B)
    P += demon_face(S, '#ffffff', w=1.06, tusk=1.2, brow=1.15) + cap(cloth('#1a1420', .2), front=1.79) + horns([([(.030, 1.772, .046), (.034, 1.806, .056), (.030, 1.842, .044)], True)], horn('#e0d2a8'), .0145)
    P += mane_(hair_('#231a2c', '#6a3aa0'), [(7, 74, 286, 1.750, (1.2, .9, .3, -.2), .22, .032), (8, 84, 276, 1.710, (1.3, .3, .5, .2), .23, .032), (6, 105, 255, 1.670, (.9, -.1, .9, .6), .24, .030)])
    P += [strap(B, SASH, .012, R, .026), strap(B, [(-a, y) for a, y in SASH], .012, R, .030), skirt(B, (-150, 150), 1.165, torn(7, .97, .09, 3), hide('#7a5a24'), .018, .026, 5, .012, 41, after=tiger), skirt(B, (146, 214), 1.165, torn(3, .93, .09, 5), hide('#6f521f'), .018, .026, 2, .012, 42, after=tiger), hoop(B.T, 1.172, .024, R, 'hips', .028, .008)] + both_(lambda s, n: bracer(B, s, n, G, None, (1.300, 1.185), back_=False, lift=.012) + [ring_(B, s, n)])
    return P + drum() + [haft(-.10, .50, [.0175, .0145, .0135], lacquer('#6d3a24', .5, .4)), gripping(cord='#6a3aa0', y0=-.10, y1=.09, r=.0185), pommel(.54, .046, G), ring(.488, .021, .022, G)]
def ring_(B, s, n): return lambda: lame('arm' + n, B.A[s], (-180, 180), 1.470, 1.445, (.016, .020, .016), trim=0, coat=lacquer(BRASS, 1), seed=69, step=.0022)
def drum(y=1.215, z=.330, R=.205, deep=.170):
    """The drum hangs before the belly, with its skin ahead and three commas painted on it."""
    out = []; body = lacquer('#8a2c22', .5, .7, .6); G = lacquer(BRASS, 1)
    def turned_(rows, coat, seed, after=None):
        def f(): a = np.arange(56) / 56 * 2 * np.pi; m = loft([np.stack([np.cos(a) * r, y + np.sin(a) * r, np.full(56, z + d)], 1) for d, r in rows], 1); coat(m, seed); after and after(m); return m.bone('waist')
        return f
    def studs_(m): p = m.v - A(0, y, 0); a = np.arctan2(p[:, 1], p[:, 0]); f = np.abs(((a / (2 * np.pi) * 18) % 1) - .5) / 18 * 2 * np.pi * R; d = np.hypot(f, np.abs(np.abs(p[:, 2] - z) - deep * .78)); m.push(.006 * smooth(d, .011, .004)); m.paint('#d8ab4a', smooth(d, .010, .008)); m.finish(metal=1, mask=smooth(d, .010, .008)); m.paint(INK, .8 * smooth(np.abs(d - .0115), .0022, .0008))
    out.append(turned_([(-deep, R * .90), (-deep * .92, R * .95), (-deep * .5, R * 1.06), (0, R * 1.10), (deep * .5, R * 1.06), (deep * .92, R * .95), (deep, R * .90)] if False else [(d, R * (1.10 - .17 * (d / deep) ** 2)) for d in np.linspace(-deep, deep, 40)], body, 190, studs_))
    def skin_(sign):
        def f():
            P_ = np.stack([np.cos(np.linspace(0, 2 * np.pi, 72, endpoint=False)), np.sin(np.linspace(0, 2 * np.pi, 72, endpoint=False))], 1) * R * .955; m = badge('waist', P_, lambda u, v, h: np.stack(np.broadcast_arrays(sign * u, y + v, z + sign * (deep + h - .004)), -1), .010, .5, .0, cloth('#d9cba6', .15), 191, vox=.0024, foot=.004); u, v = m.flat[:, 0], m.flat[:, 1]; r = np.hypot(u, v); k = np.zeros(len(u), np.float32)
            for j in range(3): a = j * 2 * math.pi / 3; c = A(math.cos(a), math.sin(a)) * .058; q = np.hypot(u - c[0], v - c[1]); k = np.maximum(k, smooth(q, .034, .031)); th = np.arctan2(v, u) - a; th = np.mod(th, 2 * np.pi); arc = .100 - .004 * th; k = np.maximum(k, smooth(np.abs(r - arc + .010), .026 * (1 - th / 1.9), .022 * (1 - th / 1.9)) * (th < 1.9))
            m.paint('#241a2c', k); m.paint('#8a2c22', smooth(np.abs(r - .150), .0065, .0045)); m.rgb *= (.80 + .3 * smooth(r, R, .05))[:, None]; return m
        return f
    out += [skin_(1), skin_(-1)] + [turned_([(sg * deep + d * sg, r) for d, r in ((-.022, R * .985), (-.018, R * 1.02), (.004, R * 1.02), (.008, R * .955))][::sg], G, 192) for sg in (1, -1)]
    return out + [rope([(s * .135, 1.330, .260), (s * .150, 1.300, .180), (s * .160, 1.255, .080), (s * .150, 1.215, .010)], .011, cloth('#d2c08a', .3), 'waist', n=30) for s in (1, -1)]

def sombra():
    """The shadow: a crow of the mountains, with a beak, a cape of feathers and a straight sword."""
    B = Build(.97); K = cloth('#29264a'); I = cloth('#17162a'); M = hide('#2c2a44'); G = '#7a6cc8'; F_ = feather_('#1d1b33', '#4c4590')
    P = torso_(B, I, plain=True) + both_(lambda s, n: [arm_(B, s, n, I, muscle=.6), hand_(s, n, M, claws=None), trousers(B, s, n, K), wraps(B, s, n, I, tie=G)]) + feet(I, lacquer('#4a3a30', .3))(B)
    P += skull_(I) + beak(lacquer('#3a3348', .5, .6)) + gaze('#c4a8ff', y=1.712, h=.0066, z=.004) + cap(cloth('#14121f', .2)) + both_(lambda s, n: [])
    P += feathers(F_, [(9, 58, 302, 1.785, (.35, .50, 1.1), .19, .025), (9, 70, 290, 1.745, (.55, .10, 1.1), .21, .027), (8, 92, 268, 1.690, (.6, -.35, .9), .22, .028)], 'head')
    P += robe_top(B, K, open_=1.42) + [skirt(B, (-30, 30), 1.170, torn(3, .82, .10, 3), K, .012, .012, 2, .008, 41), belt(B, cloth('#5a4fa0'), 1.182, .050, .020)] + collar(B, F_)
    P += plumage(B, F_) + both_(lambda s, n: bracer(B, s, n, lacquer('#23213a'), G, (1.310, 1.170), lift=.008))
    return P + sword_(.86, .0175, .010, steel_('#7d78b8'), G, '#14121f', '#5a4fa0')
def feather_(colour, tip):
    T = tones(colour, .3, 1.8); E = hexes(tip)
    def f(m, seed=0, tone=0.0): n = len(m.v); k = 40; t = np.repeat(np.linspace(0, 1, n // k), k); j = np.tile(np.arange(k), n // k) / 5; side = np.abs(j - 4) - 2; ramp(m, .45 + tone + .22 * m.n[:, 1] + .10 * np.sin(t * 60 + np.abs(side) * 5), T); m.rgb = lerp(m.rgb, E, (.7 * smooth(t, .35, 1) * smooth(np.abs(side), .4, 1.6))[:, None]).astype(np.float32); m.paint(np.clip(T[3] * 1.3, 0, 1), .7 * smooth(np.abs(side), .30, .10)); return m.finish(rough=.6, metal=.2)
    return f
def feathers(coat, rows, bone, S=None, seed=160):
    out = []; g = np.random.default_rng(seed); H = S or Sec(HEAD_ROWS, 0, 1, 1.9)
    for r, (n, a0, a1, y, (o, u, b), length, width) in enumerate(rows):
        for i in range(n): a = rad(lerp(a0, a1, (i + .5) / n) + g.uniform(-3, 3)); p = H.at(np.array(a), np.array(y), .0); d = A(math.sin(a) * o, u, math.cos(a) * o - b * (1 if S is None else 0)); d /= np.linalg.norm(d); l = length * g.uniform(.88, 1.14); q = [tuple(p), tuple(p + d * l * .5), tuple(p + d * l + A(0, -.10 * l, 0))]; out.append(lambda q=q, a=a, i=i, r=r, w=width * g.uniform(.9, 1.12): spike(bone, q, [w * .35, w, w * .92, w * .6, .0006], [.004, .0050, .0045, .0035, .0005], (math.sin(a), .35, math.cos(a)), coat, seed + 31 * r + i, n=22))
    return out
def collar(B, coat): S = Sec([(1.64, .085, .085, .070, .085), (1.56, .150 * B.w, .150 * B.w, .085, .105)], 0, 1, 2.1); return feathers(coat, [(13, 52, 308, 1.600, (.75, .65, 0), .105, .025), (13, 56, 304, 1.585, (.95, .15, 0), .125, .027)], 'torso', S, 260)
def plumage(B, coat, rows=6):
    """A cape of feathers in rows, from the shoulders to the knees."""
    out = []; g = np.random.default_rng(9)
    def w(m): k = smooth(m.v[:, 1].max(), 1.54, 1.25); return weigh(m, torso=np.full(len(m.v), 1 - k), capa=np.full(len(m.v), k))
    for r in range(rows):
        y = 1.575 - r * .130; n = 9 - (r % 2); half = .185 * B.w + .020 * r
        for i in range(n):
            u = (i + .5) / n * 2 - 1; p = A(u * half, y - .035 * u * u, -.092 * B.w - .040 * (1 - u * u) - .030 * r + .0032 * r * r); l = .235 + .030 * r; d = A(u * .16, -1, -.16); d /= np.linalg.norm(d); q = [tuple(p), tuple(p + d * l * .5 + A(0, 0, -.012)), tuple(p + d * l)]
            out.append(lambda q=q, u=u, r=r, i=i, W=(.033 + .003 * r): spike(w, q, [W * .5, W, W * .95, W * .62, .0006], [.004, .0050, .0045, .0035, .0005], (u * .5, .12, -1), coat, 300 + 13 * r + i, n=20))
    return out
def beak(coat):
    """The mask of a crow: a long beak that falls to a point."""
    def f():
        c = Clay((-.07, 1.56, -.02), (.07, 1.80, .27), .0014).add(form(scaled(HEAD_ROWS, 1.05, 1.03), 0, 1, 1.9), k=0); c.add(limb([(0, 1.700, .070), (0, 1.692, .125), (0, 1.668, .180), (0, 1.628, .218)], [.030, .024, .016, .003]), *[limb([(s * .008, 1.716, .092), (s * .030, 1.726, .090), (s * .056, 1.748, .050)], [.008, .0105, .004]) for s in (1, -1)], k=.010); c.add(limb([(0, 1.655, .070), (0, 1.652, .120), (0, 1.640, .168)], [.021, .014, .003]), k=.004); m = coat(c.skin().relax(1), 102); p = m.v; m.paint(INK, .85 * smooth(-m.bumps(6), .0007, .0020)); m.paint('#5d5468', smooth(p[:, 2], .100, .125)); m.paint('#b9aecb', .8 * smooth(m.n[:, 1], .45, .8) * smooth(p[:, 2], .110, .140)); m.paint(INK, .9 * smooth(np.abs(p[:, 1] - np.interp(p[:, 2], [.05, .12, .20], [1.667, 1.669, 1.634])), .0030, .0014) * (p[:, 2] > .062)); m.finish(metal=1, mask=smooth(p[:, 2], .100, .125)); return m.bone('head')
    return [f]

def coloso():
    """The colossus: a full armour of black iron with light of ice in its seams and horns as wide as his shoulders."""
    B = Build(1.26, 1.05, 1.20); L = lacquer('#2c3a54'); D = iron('#4a5468'); K = cloth('#1b1f2c'); G = '#8fb6d8'; ice = '#7fe4ff'
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=0), hand_(s, n, D, wide=1.28), trousers(B, s, n, K), wraps(B, s, n, K)]) + feet(D, D, big=1.22)(B)
    P += skull_(K, w=1.08) + bowl(D, G, ribs=6, lift=.016) + neckguard(L, G, '#5d7594', 4, lift=.022, flare=.036) + visor(D, G, out_=.034) + cheeks(D, edge=G) + gaze(ice, h=.0060, z=.004) + horns([([(.052, 1.745, .050), (.112, 1.752, .066), (.168, 1.800, .060), (.190, 1.880, .034), (.178, 1.950, .010)], True)], horn('#aeb8c4'), .0230)
    def vein(m):
        x, y = np.abs(m.uv[:, 0] - .5) * m.size[0], m.v[:, 1]; q = np.stack([x, y], 1); d = np.full(len(q), 9., np.float32)
        for l in ([(0, 1.500), (.030, 1.470), (.026, 1.440), (.070, 1.415)], [(.030, 1.470), (.085, 1.490), (.120, 1.470)]):
            for a, b in zip(l[:-1], l[1:]): a, b = A(a), A(b); e = b - a; h = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - h[:, None] * e, axis=1))
        ember(m, np.where(m.face, d, 9).astype(np.float32), .0052, ice, '#ffffff')
    P += cuirass_(B, L, G, '#5d7594', 5, .014, after=vein, room=.014) + tassets(B, L, G, '#5d7594', rows=3, step=.070, flare=.026) + both_(lambda s, n: sode(B, s, n, L, 4, step=.054, edge=G, lace='#5d7594', high=True, lift=.026, flare=.008) + bracer(B, s, n, D, G, lift=.012) + greave(B, s, n, D, G, lift=.014)) + [hoop(B.T, 1.184, .026, cloth('#8fa0b4', .3), 'hips', .044, .010)]
    return P + kanabo(1.24, .080, '#39435a', '#5d7594', 7)

def verdugo():
    """The executioner: antlers, a third eye, black plates with violet light and a torn cape."""
    B = Build(1.14, 1.0, 1.16); L = lacquer('#23202c'); D = iron('#4a4356'); K = cloth('#191622'); neon = '#a45cff'; G = '#7a5cb0'
    P = torso_(B, K, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=.8), hand_(s, n, D, wide=1.12), trousers(B, s, n, K), wraps(B, s, n, K)]) + feet(L, D, big=1.1)(B)
    M = hide('#cfc4b4'); third = lambda m: ember(m, (np.hypot(m.v[:, 0] / .55, m.v[:, 1] - 1.757) + 9 * (m.v[:, 2] < .04)).astype(np.float32), .0125, neon, '#ffffff')
    P += demon_face(M, neon, tusk=1.0, lines='#2a1540', after=third) + cap(cloth('#14101c', .2)) + horns([([(.036, 1.772, .036), (.070, 1.830, .036), (.090, 1.900, .020), (.082, 1.980, .010)], True), ([(.084, 1.875, .026), (.126, 1.915, .040), (.148, 1.968, .040)], True), ([(.064, 1.822, .036), (.092, 1.838, .072), (.104, 1.872, .096)], True), ([(.089, 1.925, .016), (.116, 1.972, .008), (.124, 2.020, -.008)], True)], horn('#8d8294'), .0130, rings=False)
    P += mane_(hair_('#1c1826', '#5a3a90'), [(8, 74, 286, 1.735, (.7, -.2, .7, 1.0), .30, .028), (7, 95, 265, 1.690, (.6, -.5, .7, 1.0), .38, .030)])
    def seam(m): q = m.uv * A(m.size); c = m.size[0] / 2; d = np.minimum(np.abs(np.abs(q[:, 0] - c) - .030 - .5 * np.abs(q[:, 1] - .10)), 9); ember(m, np.where(m.face & (m.uv[:, 1] > .25), d, 9).astype(np.float32), .0036, neon, '#ffffff')
    P += cuirass_(B, L, G, None, 5, .014, after=seam) + tassets(B, L, G, None, panels=((58, 34), (128, 34), (180, 20), (232, 34), (302, 34)), rows=3, step=.072) + [skirt(B, (-26, 26), 1.172, torn(3, .62, .16, 3), K, .014, .020, 2, .010, 41, edge=G, trim=.007), belt(B, D, 1.186, .046, .028)]
    P += both_(lambda s, n: sode(B, s, n, L, 3, step=.056, edge=G, high=True, lift=.022) + bracer(B, s, n, D, G, lift=.010) + greave(B, s, n, D, G, lift=.012) + [(lambda s=s, n=n, i=i: spike('pad' + n, [(s * (SX + .060), 1.590 - .040 * i, -.01), (s * (SX + .105), 1.622 - .030 * i, -.02), (s * (SX + .135), 1.672 - .025 * i, -.035)], [.019, .014, .0006], [.012, .009, .0006], (0, 0, 1), D, 66 + i, n=18)) for i in range(2)]) + cloak(B, K, hem=.56, seed=163)
    return P + scythe(steel_('#4d4660', neon), '#1c1826', '#7a5cb0', 1.06)

def espectro():
    """The spectre: a dead lady of the court, pale, with a mane of white hair and a robe that fades like smoke."""
    B = Build(.92); K = cloth('#8fa8c8'); I = cloth('#3a4a6a'); S = hide('#9fb6cc'); cold = '#a8ecff'
    def fade(m): v = m.uv[:, 1]; m.rgb = lerp(m.rgb, hexes('#2a4468'), (.75 * smooth(v, .35, 1))[:, None]).astype(np.float32); d = np.abs(v + .05 * noise(m.v, 18, 3) - .90); k = smooth(d, .020, .010) * m.face; m.paint(cold, k); m.finish(glow=.7, mask=k)
    P = torso_(B, cloth('#8fa8c8'), plain=True, after=dressed('#8fa8c8', '#dfe9f2', '#cfdde6')) + both_(lambda s, n: [arm_(B, s, n, S, muscle=.7), hand_(s, n, S), trousers(B, s, n, I, [(y, min(o, .100), i, min(f, .092), min(b, .100)) for y, o, i, f, b in BAGGY]), wraps(B, s, n, I)]) + feet(I)(B)
    P += robe_top(B, K, edge='#dfe9f2') + sleeve(B, 1, 'L', K, .105, 1.17, 31, True, None, .06) + sleeve(B, -1, 'R', K, .105, 1.17, 32, True, None, .06) + [skirt(B, (4, 180), 1.175, torn(7, .22, .26, 3), K, .014, .026, 6, .014, 41, after=fade), skirt(B, (180, 356), 1.175, torn(7, .22, .26, 4), K, .015, .026, 6, .014, 42, after=fade), belt(B, I, 1.200, .100, .020), hoop(B.T, 1.200, .007, cloth('#dfe9f2', .2), 'hips', .030)]
    P += demon_face(hide('#e6edf2'), cold, w=.92, tusk=.8, brow=.75, lines='#2a3f5c') + cap(cloth('#b8c6d6', .2)) + horns([([(.030, 1.765, .052), (.044, 1.800, .066), (.048, 1.840, .058), (.044, 1.880, .036)], True)], horn('#7f9ab8'), .0105)
    P += mane_(hair_('#c6d4e2', '#6f9cc8'), [(8, 62, 298, 1.770, (.6, .1, .6, .9), .30, .028), (9, 72, 288, 1.725, (.55, -.4, .5, 1.0), .46, .030), (7, 100, 260, 1.680, (.4, -.6, .5, 1.0), .60, .032)]) + [lock(hair_('#c6d4e2'), [(s * .050, 1.755, .052), (s * .066, 1.690, .078), (s * .070, 1.600, .098), (s * .060, 1.440, .118)], .018, 150, bone='head') for s in (1, -1)]
    return P + sword_(.94, .0185, .060, steel_('#6f9cc8', cold), '#dfe9f2', '#2a4468', '#7f9ab8')

# ---------------------------------------------------------------- the six new ones
def gozu():
    """Gozu, the guardian of hell with the head of an ox: wide horns, a neck like a wall and a great axe."""
    B = Build(1.24, 1.04, 1.28); S = hide('#5a3a30'); K = cloth('#2c2630'); L = lacquer('#6a2420'); R = cloth('#c2a25c', .3); G = lacquer(BRASS, 1)
    P = torso_(B, S, muscle=1.25) + both_(lambda s, n: [arm_(B, s, n, S, muscle=1.25), hand_(s, n, S, wide=1.24), trousers(B, s, n, K), wraps(B, s, n, cloth('#5f5040', .4), lift=.008)]) + feet(S, bare=True, big=1.2, strap='#6d5a34', claws='#2a2220')(B)
    P += beast_head(S, 'buey', '#ffb02e') + horns([([(.044, 1.770, .010), (.104, 1.780, .014), (.168, 1.806, .040), (.204, 1.862, .070), (.196, 1.925, .088)], True)], horn('#c9b88c'), .0245) + [tube([(math.sin(a) * .019, 1.590 - .020 - math.cos(a) * .019 + .012, .196) for a in np.linspace(0, 2 * math.pi, 16)], .0042, G, 'head', 121, 40, 10)]
    P += mane_(hair_('#1b1518', '#6a2420'), [(5, -40, 40, 1.788, (.4, .8, -.5, .5), .11, .024), (8, 60, 300, 1.770, (.6, .5, .8, .8), .18, .030), (8, 90, 270, 1.710, (.7, .0, .9, 1.0), .24, .032), (6, 120, 240, 1.660, (.6, -.3, .8, 1.0), .28, .032)])
    P += [skirt(B, (-150, 150), 1.165, torn(7, .92, .10, 3), L if False else cloth('#6a2420'), .020, .028, 6, .012, 41, edge=BRASS, trim=.008), skirt(B, (146, 214), 1.165, torn(3, .88, .10, 5), cloth('#6a2420'), .020, .028, 2, .012, 42), hoop(B.T, 1.172, .030, R, 'hips', .034, .012), rope([(.03, 1.15, .190), (.060, 1.05, .205), (.055, .93, .205)], [.021, .020, .028], R, sway, n=30), strap(B, SASH, .012, cloth('#4a3626', .3), .030)]
    P += both_(lambda s, n: bracer(B, s, n, L, BRASS, (1.325, 1.170), lift=.012)) + sode(B, -1, 'R', L, 4, step=.054, edge=BRASS, lace='#c2a25c', high=True, lift=.024)
    return P + axe()
def axe():
    st = steel_('#80838f'); I = iron('#4b4c57'); face = outline([(-.030, .120, .0), (.050, .105, -.10), (.150, .215, .0), (.245, .060, .10), (.235, -.120, .08), (.120, -.215, .0), (.050, -.105, -.10), (-.030, -.120)])
    def head():
        half = []
        for k, q in ((1, face), (-1, (face * A(-1, 1))[::-1])):
            def tint(m, e, k=k): x = k * m.flat[:, 0]; edge = smooth(np.hypot(x + .02, m.flat[:, 1] * 1.04), .185, .205); m.rgb = lerp(m.rgb, hexes('#c9cedb'), edge[:, None]).astype(np.float32); m.paint(INK, .75 * smooth(np.abs(np.hypot(x + .02, m.flat[:, 1] * 1.04) - .183), .0035, .0012)); r = np.hypot(x - .070, m.flat[:, 1]); m.push(-.004 * smooth(r, .034, .030)); m.paint(INK, .85 * smooth(np.abs(r - .032), .004, .0015)); m.paint('#8c2018', smooth(r, .028, .025))
            half.append(badge('arma', q, (lambda k: lambda u, v, h: A(O(0, 1.02)) + np.stack(np.broadcast_arrays(k * u, v, k * h), -1))(k), .016, .32, 0, I, 177, vox=.0024, foot=.001, after=tint))
        return join(*half)
    return [haft(-.62, 1.20, .0185, lacquer('#4a2a20', .5, .7, .6)), gripping(cord='#c2a25c', y0=-.12, y1=.12, r=.0205), gripping(cord='#c2a25c', y0=.32, y1=.54, r=.0205), head, ring(.86, .030, .050, I), ring(1.17, .030, .050, I), crescent([(0, 1.18), (0, 1.25), (0, 1.33)], [.018, .020, .0006], .014, I, n=22), crescent([(-.020, 1.02), (-.090, 1.035), (-.155, 1.00)], [.034, .026, .0006], .014, I, n=24), ring(-.61, .026, .060, I)]
def beast_head(coat, kind, eye):
    """The head of an ox or a horse, cut in planes like a wooden mask, no wider than the face of the others."""
    ox = kind == 'buey'; out = []
    def f():
        c = Clay((-.09, 1.54, -.11), (.09, 1.84, .27), .0016)
        if ox:
            c.add(ball((0, 1.722, .000), (.066, .070, .088)), limb([(0, 1.725, .040), (0, 1.672, .105), (0, 1.612, .158)], [.054, .046, .040]), ball((0, 1.592, .166), (.046, .028, .030)), limb([(0, 1.640, .040), (0, 1.590, .095), (0, 1.566, .140)], [.040, .032, .025]), limb([(0, 1.62, -.030), (0, 1.70, -.020)], [.070, .062]), k=.022)
            c.add(*[x for s in (1, -1) for x in (limb([(s * .012, 1.742, .078), (s * .040, 1.742, .070), (s * .064, 1.756, .030)], [.010, .014, .006]), ball((s * .020, 1.600, .188), (.015, .012, .012)), limb([(s * .040, 1.700, .060), (s * .034, 1.640, .120)], [.014, .010]))], k=.008); c.cut(*[ball((s * .021, 1.600, .202), (.0085, .0070, .010)) for s in (1, -1)], k=.003); E = [(s * .0435, 1.716, .068) for s in (1, -1)]
        else:
            c.add(ball((0, 1.735, -.005), (.050, .064, .078)), limb([(0, 1.745, .040), (0, 1.680, .115), (0, 1.600, .178)], [.042, .034, .029]), ball((0, 1.580, .188), (.031, .027, .026)), limb([(0, 1.665, .030), (0, 1.610, .100), (0, 1.565, .158)], [.040, .026, .019]), limb([(0, 1.61, -.036), (0, 1.71, -.030)], [.058, .054]), k=.022)
            c.add(*[x for s in (1, -1) for x in (limb([(s * .012, 1.752, .072), (s * .034, 1.752, .062), (s * .050, 1.764, .024)], [.008, .0115, .005]), ball((s * .015, 1.592, .204), (.011, .010, .010)), limb([(s * .034, 1.712, .060), (s * .024, 1.640, .140)], [.010, .008]))], k=.008); c.cut(*[ball((s * .016, 1.592, .214), (.0060, .0060, .008)) for s in (1, -1)], k=.003); E = [(s * .0360, 1.728, .062) for s in (1, -1)]
        c.cut(limb([(-.040 if ox else -.028, 1.612 if ox else 1.606, .120), (0, 1.577 if ox else 1.566, .196 if ox else .206), (.040 if ox else .028, 1.612 if ox else 1.606, .120)], [.004, .0075, .004]), k=.003)
        m = coat(c.skin().relax(1), 102); p = m.v; b = m.bumps(6); m.paint(INK, .85 * smooth(-b, .0007, .0022)); m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.6 + .02, 0, 1), (.7 * smooth(b, .0012, .0030))[:, None]).astype(np.float32); m.paint('#1a1012', .75 * smooth(p[:, 2], .150, .185))
        if not ox: k = smooth(np.abs(p[:, 0]) - .008 - .35 * np.maximum(p[:, 1] - 1.66, 0) * 0, .0035, .0) * smooth(m.n[:, 2] + m.n[:, 1], .5, .8) * (p[:, 2] > .05); m.paint('#d9cda9', k)
        for e in E:
            s = 1 if e[0] > 0 else -1; q = np.linalg.norm((p - A(e)) @ turn(0, 0, s * .45) / A(.022, .0088, .022), axis=1); m.paint('#060306', .98 * smooth(q, 1.55, 1.2)); k = smooth(q, 1.0, .88); m.paint(eye, k); m.paint('#fffbe8', .8 * smooth(q, .5, .3)); m.finish(glow=.95, metal=0, mask=k)
        return weigh(m, head=smooth(p[:, 1], 1.585, 1.65) * 1 + smooth(p[:, 2], .05, .08), torso=smooth(p[:, 1], 1.65, 1.585) * smooth(p[:, 2], .08, .05)) if False else m.bone('head')
    out.append(f)
    for s in (1, -1): q = [(s * .050, 1.752, -.012), (s * .092, 1.742, -.020), (s * .134, 1.722, -.018)] if ox else [(s * .028, 1.785, .000), (s * .040, 1.836, .006), (s * .040, 1.884, .012)]; out.append(lambda q=q, s=s: spike('head', q, [.013, .021, .016, .0006], [.007, .009, .006, .0006], (0, .1, 1), coat, 104, n=22))
    if ox: out += [lambda s=s: spike('head', [(s * .024, 1.588, .166), (s * .028, 1.612, .180), (s * .028, 1.634, .178)], [.006, .005, .0004], [.005, .004, .0004], (0, 0, 1), horn(BONE), 110, n=12) for s in (1, -1)]
    return out

def mezu():
    """Mezu, the companion of Gozu, with the head of a horse: slim, armoured in black and with a long glaive."""
    B = Build(1.04, 1.0, 1.04); S = hide('#6d7078'); L = lacquer('#26363a'); K = cloth('#2a3236'); G = '#b58a3a'; R = cloth('#7c2a30')
    P = torso_(B, S, plain=True) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S, wide=1.05), trousers(B, s, n, K), wraps(B, s, n, cloth('#4c5552', .4), tie='#7c2a30')]) + feet(S, bare=True, strap='#7c2a30', claws='#1d1c20')(B)
    P += beast_head(S, 'caballo', '#ff4a36') + mane_(hair_('#17171c', '#7c2a30'), [(3, -26, 26, 1.795, (.3, .9, -.7, .6), .13, .020), (7, 100, 260, 1.785, (.35, .9, .9, .3), .20, .026), (7, 110, 250, 1.735, (.5, .3, 1.0, .7), .26, .028), (7, 120, 240, 1.680, (.5, -.1, 1.0, 1.0), .32, .030)])
    P += cuirass_(B, L, G, '#7c2a30', 5) + tassets(B, L, G, '#7c2a30', rows=3) + both_(lambda s, n: sode(B, s, n, L, 4, edge=G, lace='#7c2a30', high=True) + bracer(B, s, n, L, G, lift=.008) + greave(B, s, n, L, G)) + [belt(B, R, 1.186, .050, .026), skirt(B, (-14, 14), 1.170, torn(2, .74, .12, 3), R, .030, .022, 1, .008, 43)]
    return P + spear(1.72, -.62, '#26262c', 'naginata', None, '#7c2a30')

def hitotsume():
    """Hitotsume, the demon with one eye: blue, bald, with a single horn and a necklace of skulls that never look like fingers."""
    B = Build(1.12, 1.10, 1.14); S = hide('#46586e'); K = cloth('#4a3a2c'); R = cloth('#c9b27a', .3)
    P = torso_(B, S, muscle=1.15) + both_(lambda s, n: [arm_(B, s, n, S, muscle=1.15), hand_(s, n, S, wide=1.12), trousers(B, s, n, K), wraps(B, s, n, cloth('#8a7a5c', .4), lift=.007)]) + feet(S, bare=True, big=1.1, strap='#6d5a34')(B)
    P += demon_face(S, '#ffd84a', w=1.08, one=True, tusk=1.7, chin=1.25, brow=1.5) + horns([([(0, 1.782, .056), (0, 1.832, .074), (0, 1.888, .062), (0, 1.940, .026)], False)], horn('#d9cba4'), .0185) + scalp(S) + mane_(hair_('#d8d2c4'), [(8, 86, 274, 1.700, (1.0, .1, .6, .7), .15, .026), (7, 100, 260, 1.665, (.9, -.3, .6, .9), .18, .026)])
    P += beads([tuple(Sec([(1.62, .10, .10, .09, .10), (1.40, .17, .17, .15, .12)], 0, 1, 2).at(np.array(rad(a)), np.array(1.585 - .095 * (.5 + .5 * math.cos(rad(a)))), .022)) for a in range(0, 360, 20)], .0245, horn('#cbb98c'), 'torso', 19)
    P += [skirt(B, (-150, 150), 1.165, torn(7, .94, .11, 3), hide('#8f8a80'), .018, .026, 5, .012, 41, after=spots), skirt(B, (146, 214), 1.165, torn(3, .90, .10, 5), hide('#86817a'), .018, .026, 2, .012, 42, after=spots), hoop(B.T, 1.172, .025, R, 'hips', .030, .012), rope([(.02, 1.155, .165), (.050, 1.07, .180), (.045, .97, .185)], [.018, .017, .024], R, sway, n=30)] + both_(lambda s, n: [bandage(B, s, n, cloth('#c9bb98', .4), 1.330, 1.170, lift=.011)]) + [ring_(B, 1, 'L'), ring_(B, -1, 'R')]
    return P + kanabo(1.02, .062, '#5a4a3a', '#c9b27a', 6, lacquer('#6a4e36', .5, .8, 1.0))
def spots(m): d = cells(m.v, 17, 5)[0]; k = smooth(d, .22, .30) * smooth(noise(m.v, 20, 8), -.25, .0); m.paint('#2a2622', .85 * k)
def scalp(coat): F = Sec(HEAD_ROWS, 0, 1, 1.9); return [lambda: coat(Clay((-.08, 1.62, -.11), (.08, 1.83, .10), .0018).add(form(scaled(HEAD_ROWS, 1.10, 1.06), 0, 1, 1.9), k=0).skin(), 129).bone('head')]

def namahage():
    """Namahage, who comes down from the snow: a cape of straw, a red mask with gold and a cleaver."""
    B = Build(1.06); K = cloth('#33384a'); M = lacquer('#9c2a1e', .5, .6); I = cloth('#22242e'); T = straw_()
    P = torso_(B, I, plain=True) + both_(lambda s, n: [arm_(B, s, n, K, muscle=0), hand_(s, n, I), trousers(B, s, n, K), wraps(B, s, n, cloth(STRAW, .4), y0=.60, tie='#6a5226')]) + feet(I, strap='#6a5226')(B)
    P += demon_face(M, '#ffd23c', w=1.06, tusk=1.5, brow=1.2) + cap(cloth('#14131a', .2)) + horns([([(.036, 1.766, .050), (.058, 1.800, .058), (.066, 1.846, .042), (.056, 1.892, .014)], True)], lacquer('#c79a3e', 1), .0165, rings=False)
    P += mane_(hair_('#17161d'), [(9, 58, 302, 1.775, (.9, .5, .7, .7), .20, .032), (9, 72, 288, 1.730, (.9, -.1, .7, 1.0), .28, .034), (7, 95, 265, 1.680, (.8, -.4, .7, 1.0), .34, .034)])
    # The straw hangs in three tiers: shoulders, arms and hips.
    S1 = Sec([(1.62, .110, .110, .080, .100), (1.56, .200, .200, .110, .125), (1.45, .225, .225, .140, .150), (1.2, .250, .250, .170, .185)], 0, 1, 2.1)
    P += straws(T, S1, 1.600, .250, 46, 'torso', (4, 356), .020) + straws(T, S1, 1.550, .330, 44, 'torso', (6, 354), .006) + straws(T, B.S, 1.180, .300, 44, sway, (0, 360), .026) + straws(T, B.S, 1.165, .400, 40, sway, (40, 320), .014) + [hoop(B.T, 1.185, .021, cloth('#c2a25c', .3), 'hips', .040), hoop(Sec([(1.70, .1, .1, .09, .10), (1.50, .13, .13, .10, .11)], 0, 1, 2), 1.605, .017, cloth('#c2a25c', .3), 'torso', .004, .02)]
    P += both_(lambda s, n: straws(T, B.P[s], 1.540, .200, 13, 'arm' + n, (10, 170), .010) + [bandage(B, s, n, cloth(STRAW, .4), 1.310, 1.175)])
    st = steel_('#8f98ab'); return P + [gripping('#3a2a1c', '#c2a25c', -.12, .13, .0165), ring(.145, .024, .030, iron('#4b4c57')), crescent([(.012, .155), (.020, .30), (.018, .48), (-.010, .66)], [.022, .058, .068, .0006], .0070, st, n=60, W2=[.018, .022, .026, .0006])]
def straw_():
    T = tones(STRAW, .24, 1.55)
    def f(m, seed=0, tone=0.0): n = len(m.v); k = 40; t = np.repeat(np.linspace(0, 1, n // k), k); g = np.random.default_rng(seed); j = np.tile(np.arange(k), n // k); ramp(m, .52 + g.uniform(-.16, .14) + .18 * m.n[:, 1] + .10 * np.sin(j * 2.4 + seed), T); m.rgb *= lerp(1.05, .66, t)[:, None]; m.paint(INK, .5 * smooth(np.sin(j * 1.57 + seed), .7, .95)); return m.finish(rough=.95, metal=0)
    return f
def straws(coat, S, y, length, n, bone, a, lift=.012, seed=210):
    out = []; g = np.random.default_rng(seed + int(y * 1000))
    for i in range(n): b = rad(lerp(a[0], a[1], (i + .5) / n)); p = S.at(np.array(b), np.array(y), lift); l = length * g.uniform(.80, 1.12); q = S.at(np.array(b + g.uniform(-.05, .05)), np.array(y - l * .5), lift + .020); e = S.at(np.array(b + g.uniform(-.10, .10)), np.array(y - l), lift + .034 + g.uniform(0, .016)); w = g.uniform(.0125, .0190) * (1.25 if n < 20 else 1); out.append(lambda p=p, q=q, e=e, b=b, w=w, i=i: spike(bone, [tuple(p), tuple(q), tuple(e)], [w * .8, w, w * .9, w * .5, .0008], [.0045, .0050, .0045, .003, .0006], (math.sin(b), .1, math.cos(b)), coat, seed + i, n=14))
    return out

def kappa():
    """Kappa, the demon of the rivers: a shell on his back, a dish of water on the head, a beak and a trident."""
    B = Build(.98, 1.04, 1.0); S = hide('#4c7a5a'); Y = '#c2b070'; K = cloth('#33443c'); H = shell_('#5a4a30'); water = '#7fe8ff'
    def belly(m): x, y, z = m.v.T; k = smooth(np.abs(x), .100, .088) * smooth(m.n[:, 2], .15, .35) * smooth(y, 1.12, 1.16) * smooth(y, 1.53, 1.49); m.paint(Y, .92 * k); d = np.abs(((y - .22 * np.abs(x)) / .062 % 1) - .5); m.paint(INK, .8 * k * smooth(d, .45, .49)); m.push(-.0015 * k * smooth(d, .44, .49)); m.paint(INK, .8 * smooth(np.abs(np.abs(x) - .096), .004, .0015) * smooth(m.n[:, 2], .15, .35) * smooth(y, 1.12, 1.16) * smooth(y, 1.53, 1.49))
    P = torso_(B, S, after=belly) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S), leg_(B, s, n, S, muscle=1, top=1.17)]) + feet(S, bare=True, claws='#d8ccb0')(B)[0:]
    P += kappa_face(S, Y) + cap(cloth('#1a2620', .2), front=1.775) + mane_(hair_('#22302a'), [(12, 52, 308, 1.762, (1.0, -.1, .25, .9), .135, .026), (12, 62, 298, 1.735, (1.0, -.5, .3, .9), .150, .026), (4, -40, 40, 1.782, (.8, -.05, -.7, .8), .070, .022)])
    def dish(): c = Clay((-.07, 1.78, -.08), (.07, 1.83, .07), .0014).add(ball((0, 1.798, -.004), (.058, .013, .062)), k=0).cut(ball((0, 1.813, -.004), (.047, .010, .051)), k=.002); m = horn('#d9cda9')(c.skin(), 122); r = np.hypot(m.v[:, 0] / .047, (m.v[:, 2] + .004) / .051); k = smooth(r, .97, .90) * (m.v[:, 1] > 1.800); m.paint('#1f5f7a', k); m.paint(water, k * smooth(np.sin(r * 16), .35, .7)); m.finish(glow=.6, metal=0, mask=k); return m.bone('head')
    P += [dish] + carapace(B, H) + [skirt(B, (-46, 46), 1.170, torn(4, .86, .10, 3), K, .014, .016, 3, .010, 41), skirt(B, (60, 150), 1.170, torn(3, .95, .08, 4), K, .012, .018, 2, .010, 42), skirt(B, (210, 300), 1.170, torn(3, .95, .08, 5), K, .012, .018, 2, .010, 43), hoop(B.T, 1.175, .020, cloth('#c2a25c', .3), 'hips', .024, .010)] + both_(lambda s, n: [strap_shoulder(B, s), bandage(B, s, n, cloth('#8a8058', .4), 1.310, 1.180), wraps(B, s, n, cloth('#8a8058', .4), y0=.46, y1=.17, turns=7, lift=.006)] + [(lambda s=s, n=n, i=i: spike('elbow' + n, [(s * (SX + .030), 1.330 - .040 * i, -.022), (s * (SX + .050), 1.345 - .040 * i, -.055), (s * (SX + .052), 1.372 - .040 * i, -.085)], [.014, .011, .0006], [.004, .003, .0005], (1, 0, 0), hide('#8f9a5a'), 67, n=14)) for i in range(2)])
    return P + spear(1.62, -.60, '#3a4a40', 'tridente', steel_('#7f97a0'), '#c2a25c')
def strap_shoulder(B, s): return rope([tuple(Sec(B.T.rows, 0, s, 2.25).at(np.array(rad(a)), np.array(y), .030)) for a, y in ((150, 1.540), (120, 1.585), (70, 1.590), (46, 1.540), (62, 1.460), (100, 1.400), (150, 1.380))], .0085, cloth('#6a5226', .3), 'torso', n=50)
def shell_(colour): return lacquer(colour, .3, .6)
def carapace(B, coat):
    """A shell in stones, like a turtle's."""
    def f():
        c = Clay((-.23, 1.10, -.34), (.23, 1.63, -.01), .0030).add(ball((0, 1.365, -.095), (.205, .250, .150)), k=0).cut(ball((0, 1.365, .010), (.260, .330, .105)), k=.010); m = coat(c.skin().relax(1), 230); p = m.v; q = p * A(1, .95, .55); d = cells(q, 9.5, 11)[0]; back = smooth(m.n[:, 2], .2, -.2); m.push((.0130 * smooth(d, .02, .30) - .004) * back); m.paint(INK, .9 * smooth(d, .075, .035) * back); m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.8 + .02, 0, 1), (.55 * smooth(d, .30, .50) * back)[:, None]).astype(np.float32); m.paint('#c2b070', .75 * smooth(p[:, 2], -.120, -.090)); return weigh(m, torso=smooth(p[:, 1], 1.20, 1.42), waist=smooth(p[:, 1], 1.42, 1.20))
    return [f]
def kappa_face(coat, beak_):
    def f():
        c = Clay((-.08, 1.56, -.03), (.08, 1.81, .19), .0014).add(form(scaled(HEAD_ROWS, 1.10, 1.06), 0, 1, 1.9), k=0); c.add(limb([(0, 1.690, .070), (0, 1.668, .118), (0, 1.636, .146)], [.030, .024, .008]), limb([(-.036, 1.660, .068), (0, 1.652, .112), (.036, 1.660, .068)], [.013, .019, .013]), limb([(-.030, 1.632, .066), (0, 1.624, .108), (.030, 1.632, .066)], [.011, .014, .011]), *[limb([(s * .008, 1.716, .092), (s * .030, 1.726, .092), (s * .062, 1.752, .050)], [.009, .0130, .005]) for s in (1, -1)], k=.009); c.cut(limb([(-.046, 1.652, .068), (-.020, 1.640, .112), (0, 1.636, .124), (.020, 1.640, .112), (.046, 1.652, .068)], [.0025, .0045, .0045, .0045, .0025]), k=.002)
        E = [(s * .030, 1.7010, .086) for s in (1, -1)]; [c.cut(ball(e, (.0175, .0090, .016), tilt((1 if e[0] > 0 else -1) * .34)), k=.003) for e in E]; [c.add(ball((e[0], e[1], e[2] - .012), (.018, .012, .016)), k=.001) for e in E]
        m = coat(c.skin().relax(1), 102); p = m.v; k = smooth(p[:, 2], .070, .085) * smooth(p[:, 1], 1.690, 1.678) * smooth(np.abs(p[:, 0]), .052, .044); m.paint(beak_, k); m.paint(INK, .85 * smooth(-m.bumps(6), .0007, .0020))
        for e in E: t = (1 if e[0] > 0 else -1) * .34; dx, dy = p[:, 0] - e[0], p[:, 1] - e[1]; u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t); q = np.hypot(u / .0175, v / .0082); near = p[:, 2] > .045; m.paint('#050306', .98 * near * smooth(q, 1.5, 1.18)); k = near * smooth(q, .98, .88); m.paint('#ffe04a', k); m.paint('#101408', near * smooth(np.abs(u), .0032, .0022) * k); m.finish(glow=.9, metal=0, mask=k * (np.abs(u) > .0028))
        return m.bone('head')
    return [f]

def kijo():
    """Kijo, the demoness of the maples: slim, with black hair down to the knees, a red kimono and a curved sickle."""
    B = Build(.90, .94, .90); S = hide('#c4a898'); K = cloth('#8c2430'); I = cloth('#2a1c28'); G = '#c79a3e'
    def leaves(m): p = m.v; d, who = cells(p * A(1, .8, 1), 11, 4); k = smooth(d, .20, .27) * (who > .55) * smooth(m.uv[:, 1], .15, .5); m.paint(G, .9 * k)
    P = torso_(B, K, plain=True, after=dressed('#8c2430', '#e6dfd4', '#eadfd6')) + both_(lambda s, n: [arm_(B, s, n, S, muscle=.4), hand_(s, n, S, wide=.90), leg_(B, s, n, S, muscle=.6), wraps(B, s, n, I, y0=.60, y1=.150, tie=G)]) + feet(cloth('#e6dfd4', .3), lacquer('#2a1c20', .5), '#8c2430', big=.92)(B)
    P += robe_top(B, K, edge='#e6dfd4', open_=1.40) + sleeve(B, 1, 'L', K, .100, 1.20, 31, False, G, .10) + sleeve(B, -1, 'R', K, .100, 1.20, 32, False, G, .10) + [skirt(B, (26, 180), 1.175, [(0, .86), (.30, .62), (.7, .40), (1, .36)], K, .012, .018, 5, .010, 41, edge=G, trim=.009, sides='lb', after=leaves), skirt(B, (180, 350), 1.175, [(0, .36), (.3, .40), (.72, .50), (1, .60)], K, .013, .018, 5, .010, 42, edge=G, trim=.009, sides='rb', after=leaves), skirt(B, (-24, 40), 1.172, [(0, .62), (1, .86)], I, .006, .010, 2, .006, 43), belt(B, I, 1.225, .120, .016), hoop(B.T, 1.225, .0075, cloth(G, .2), 'hips', .026)]
    P += [lambda s=s: badge('hips', outline([(0, .02), (s * .075, .060, .08 * s), (s * .120, .0), (s * .070, -.050, .08 * s), (0, -.02)][::s]), lambda u, v, h: np.stack(np.broadcast_arrays(u, 1.235 + v, -.128 - h - .3 * np.abs(u)), -1), .020, .7, 0, I, 45) for s in (1, -1)]
    P += demon_face(hide('#eadfd6'), '#ff4a36', w=.90, tusk=.45, brow=.62, chin=.78, lines='#6a1a24') + cap(cloth('#14101a', .2)) + horns([([(.028, 1.768, .054), (.038, 1.806, .070), (.042, 1.850, .062), (.036, 1.894, .040)], True)], horn('#8c2430'), .0105)
    black = hair_('#17131c'); P += mane_(black, [(9, 60, 300, 1.772, (.45, -.1, .5, 1.0), .34, .030), (9, 72, 288, 1.730, (.40, -.6, .4, 1.0), .56, .032), (8, 95, 265, 1.690, (.30, -.8, .4, 1.0), .76, .034)]) + [lock(black, [(s * .046, 1.764, .056), (s * .060, 1.700, .080), (s * .062, 1.610, .096), (s * .052, 1.440, .112)], .016, 150, bone='head') for s in (1, -1)]
    st = steel_('#a9a4b4'); return P + [haft(-.14, .46, .0125, lacquer('#2a1c20', .5, .4)), gripping('#2a1c28', G, -.13, .13, .0150), ring(.45, .019, .050, lacquer(G, 1)), crescent([(-.010, .455), (.10, .500), (.23, .470), (.33, .375), (.37, .240)], [.020, .030, .032, .022, .0006], .0065, st, n=70, W2=[.020, .018, .014, .009, .0006])]

DESIGNS = {k: globals()[k] for k in KINDS.split() if k in globals()}

if __name__ == '__main__':
    import tropa_castas; DESIGNS.update({k: getattr(tropa_castas, k) for k in tropa_castas.CASTAS.split()})
    args = sys.argv[sys.argv.index('--') + 1:]; out = args[0]; names = [w for a in args[1:] for w in a.split()] or list(DESIGNS); view = os.environ.get('LOOK')
    for name in names:
        clock = time.time(); flat_ = value([long_arms(m) for m in crew(*DESIGNS[name]())]); print('PANEL', name, len(flat_), sum(len(m.v) for m in flat_), round(time.time() - clock), flush=True)
        if view:
            some = pose(flat_); near = os.environ.get('NEAR')
            if near: sheet(f'{view}/{name}-near.png', join(*[m for m in some if m.v[:, 1].max() > 1.35 and not set(m.w) & {'arma', 'zurda'}]), ((.0, .02), (.55, .06), (1.57, .05), (3.0, .12)), (0, 1.62, 0), .62, (2000, 560))
            else: sheet(f'{view}/{name}.png', join(*some), ((.42, .04), (-.10, .02), (1.57, .04), (3.4, .10)), (0, .97, .0), 1.10, (1800, 900))
        else:
            # Only the colour needs the whole size. The relief and the marks are read from half of it.
            clay.picture = lambda path, a, q, full=clay_picture: full(path, a if 'color' in path else (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4, q)
            cast(out, name, join(*[lay(m) for m in flat_]), {k: at(*v) for k, v in REST.items()}, tris=int(os.environ.get('TRIS', 20000)), size=int(os.environ.get('PAGE', 1536)), reach=.008, dark=.16, apart=True, flat=1.38, shade=True, focus=((-.13, 1.56, -.14), (.13, 1.92, .14), 1.7))
        print('TRIANGLES done', name, round(time.time() - clock), flush=True)
