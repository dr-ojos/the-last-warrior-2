"""Sculpts the two armours of Wetzermon as one body of plates, after the user's picture of the guardian: thunder in white steel and eclipse in black.

  sh tools/blender/build.sh guardian trueno       the other one is eclipse
  LOOK=<folder> DRAFT=1.6 ...                     only draws the clay there, to judge the shape before baking

Flat facets, black gaps between the plates, red bandages on the shoulder slabs, hip plates on a hinge and shins of blue steel with a wire around.
Each body brings two pairs of legs, by the user's wish: boots for the warriors (bootL, ankleL, toeL and their pairs) and, for Wetzermon himself, those
shins that end in a point and his hands (stumpL, fistL). The game draws only one of the two sets. The shins are baked aside, so that the boots do not darken them.
It is modelled standing with the arms down and then laid on the rest pose of the warriors: REST has the joints of src/guardian-garb.ts and both must match.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from itertools import combinations
import guardia, guardian_boots
from guardia import *

SX, SY, EL, WR, HX, HY, KN, AN = .1862, 1.5765, 1.3697, 1.1547, .0875, 1.1208, .6298, .128
for k_ in 'SX SY EL WR HX HY KN AN'.split(): setattr(guardia, k_, globals()[k_])
SKULL = (0, 1.663, -.049); SHRINK = .82                      # the game draws every head at this scale (stature.ts)
GROW = 1.13                                                 # the helmet of the picture is a little larger than a head
ASIDE = .60                                                 # how far from the body the bare shins are baked
REST = dict(hips=(0, 1.172, .010), waist=(0, 1.371, -.017), torso=(0, 1.493, -.033), head=SKULL, flap=(0, 1.085, .140))
for s, n in ((1, 'L'), (-1, 'R')):
    REST.update({'arm' + n: (s * SX, SY, -.051), 'elbow' + n: (s * (SX + SY - EL), SY, -.051), 'wrist' + n: (s * (SX + SY - WR), SY, -.051), 'hip' + n: (s * HX, HY, 0), 'knee' + n: (s * HX, KN, .015), 'skirt' + n: (s * .168, 1.158, .022), 'boot' + n: (s * HX, KN, .015), 'stump' + n: (s * (HX + ASIDE), KN, .015), 'fist' + n: (s * (SX + SY - WR), SY, -.051), **guardian_boots.joints(s, n)})
tau_ = math.tau

# ---------------------------------------------------------------- shapes with facets
def hull(points, r=.003, k=.004):
    """The convex solid of a few points. Its edges stay sharp, so that the flat light of the game breaks on them."""
    r, k = min(r, .0016), min(k, .0010)
    p = np.unique(np.round(np.asarray(points, float), 5), axis=0); planes = {}
    for a, b, c in combinations(range(len(p)), 3):
        n = np.cross(p[b] - p[a], p[c] - p[a]); l = np.linalg.norm(n)
        if l < 1e-9: continue
        n = n / l; d = p @ n; h = n @ p[a]
        if (d <= h + 1e-6).all(): pass
        elif (d >= h - 1e-6).all(): n, h = -n, -h
        else: continue
        planes[tuple(np.round(n, 3) + 0.0)] = (n.astype(np.float32), float(h) - r)
    planes = list(planes.values())
    def f(x, y, z):
        o = None
        for n, h in planes:
            d = n[0] * x + n[1] * y + n[2] * z - h
            if o is None: o = d
            else: t = np.clip(.5 + .5 * (d - o) / k, 0, 1); o = o + (d - o) * t + k * t * (1 - t)
        return o - r
    return Shape(f, p.min(0) - .002, p.max(0) + .002)
pair = lambda pts: [(d * x, y, z) for x, y, z in pts for d in (1, -1)]
side = lambda s, pts: [(s * x, y, z) for x, y, z in pts]
def octagon(cx, cz, rx, rz, y, c=.45): return [(cx + a * rx, y, cz + b * rz) for a, b in ((1, c), (c, 1), (-c, 1), (-1, c), (-1, -c), (-c, -1), (c, -1), (1, -c))]
def turned(rows, **k):
    """A turned piece with eight sides. Each row is (y, x, z, half width, half depth)."""
    R = [octagon(x, z, a, b, y) for y, x, z, a, b in rows]; return [hull(p + q, **k) for p, q in zip(R[:-1], R[1:])]

# ---------------------------------------------------------------- paint
INK = '#08080b'; CYAN = '#7df4ff'
PAINT = dict(trueno=dict(white=['#a9a9ad', '#cfcfd2', '#e6e6e8', '#f6f6f7'], soot='#6f6e72', bright='#ffffff', line='#0c0c10', grey=['#5c5c60', '#77777b', '#8d8d92', '#a4a4a8'], steel=['#6d7488', '#8e96ab', '#a9b1c5', '#ccd3e2'], navy=['#0a1020', '#121b33', '#1c2947', '#2f4066'], hood=['#161416', '#242124', '#332f32', '#4a4548'], rib=['#1d1716', '#2d2422', '#3b302d', '#51433e']),
             eclipse=dict(white=['#1a1b22', '#262831', '#343743', '#4a4e5e'], soot='#0c0c11', bright='#9aa3bb', line='#030306', grey=['#0d0e13', '#15161d', '#20222b', '#343846'], steel=['#20232d', '#2f3441', '#414858', '#667087'], navy=['#07080e', '#0d111c', '#151b2b', '#24304a'], hood=['#08080a', '#101014', '#19191f', '#292a33'], rib=['#0c0a0b', '#141113', '#1c181b', '#2b252a']))
RED = ['#5c1210', '#8f2620', '#b43a2e', '#cf5644']; C = PAINT['trueno']
def coat(kind, rough=.45, metal=0.0, wear=1.0):
    """Flat clean paint. The dirt is soft and the light of the game divides it in planes."""
    def on(m, size, seed, near=None, tone=0.0):
        p = m.v; q = p / size; b = m.bumps(4) / size; m.ramp(.70 + tone + .10 * fbm(q, 2.2, 3, seed + 3) + .05 * fbm(q, (30, 5, 30), 2, seed + 2), C[kind]); m.paint(C['soot'], wear * .42 * smooth(fbm(q, 4.0, 4, seed + 4), .10, .50)); m.paint(C['soot'], wear * .16 * smooth(-p[:, 1] + p[:, 1].min() + .10 * np.ptp(p[:, 1]), -.05 * np.ptp(p[:, 1]), .10 * np.ptp(p[:, 1])))
        m.paint(C['bright'], .55 * wear * smooth(b, .0014, .0050)); m.paint(INK, .85 * smooth(-b, .0010, .0042))
        return m.finish(rough=rough, metal=metal)
    return on
grey = coat('grey')
white, steel_, navy, hood, black = coat('white'), coat('steel', .25, 1.0), coat('navy', .35, .3, 0), coat('hood', .6, 0, .3), lambda m, *a, **k: (m.paint(INK), m.finish(rough=.9))[1]
def red(m, size, seed, near=None, tone=0.0):
    """Bandage: broad strips that cross each other, each one closed by a clean line of ink."""
    p = m.v; q = p / size; g = np.random.default_rng(seed); a = np.arctan2(p[:, 0] - p[:, 0].mean(), p[:, 2] - p[:, 2].mean()); y = p[:, 1] - p[:, 1].mean(); d = np.full(len(p), 9.0, np.float32); m.ramp(.66 + .10 * fbm(q, (4, 18, 4), 2, seed), RED)
    for i in range(4): d = np.minimum(d, np.abs(y - (i - 1.5) * .0165 - .0075 * np.sin(a + g.uniform(0, 6)) * (-1) ** i))
    m.paint(INK, .95 * smooth(d, .0021, .0014)); m.paint(INK, .8 * smooth(-m.bumps(4) / size, .0014, .0050)); return m.finish(rough=.95)
def ribbed(m, x):
    """The dark suit of the thighs, in broad hoops."""
    p = m.v; h = p[:, 1] + .010 * np.cos(np.arctan2(p[:, 0] - x, p[:, 2]) + .6); u = np.abs(((h / .046) % 1) - .5) * 2; m.push(.0030 * np.sqrt(np.clip(1 - u ** 4, 0, 1))); m.ramp(.52 + .20 * fbm(p, 12, 3, 5) + .10 * fbm(p, (90, 9, 90), 2, 6), C['rib']); m.paint(INK, .95 * smooth(u, .86, .94)); return m.finish(rough=.85)
def carve(m, lines, axis=2, side=1, w=.0021, depth=.0014, light_=False, closed=False):
    """Panel lines on the face that looks along `axis`, or slots of light."""
    a, b = [(1, 2), (0, 2), (0, 1)][axis]; p = m.v[:, [a, b]]; d = np.full(len(p), 9.0, np.float32)
    for l in lines:
        q = np.asarray([*l, l[0]] if closed else l, np.float32)
        for u, v in zip(q[:-1], q[1:]): g = v - u; t_ = np.clip(((p - u) @ g) / max(float(g @ g), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(p - u - t_[:, None] * g, axis=1))
    face = smooth(m.n[:, axis] * side, .10, .35); cut = smooth(d, w, w * .5) * face; m.push(-depth * cut); m.paint(C['line'], .95 * (smooth(d, w * 1.7, w * 1.2) * face if light_ else cut))
    if light_: m.paint(CYAN, cut); m.finish(rough=.4, metal=0, glow=1, mask=cut)
    return m
def band(rows, **k):
    """A strip with flat faces through sections of the same number of points."""
    return [hull(list(a) + list(b), **k) for a, b in zip(rows[:-1], rows[1:])]
def M(bone, shapes, seed=0, coat=white, vox=.0024, k=0.0, relax=0, holes=()):
    c = Clay(np.min([s.lo for s in shapes], 0), np.max([s.hi for s in shapes], 0), vox); c.add(*shapes, k=k)
    if holes: c.cut(*holes, k=.0008)
    return coat(c.skin().relax(relax), Z, seed).bone(bone)
def PL(bone, c, r, rot=None, keep=(), holes=(), seed=0, **k): return P(bone, c, r, rot, keep, holes, seed, **{**dict(coat=white, ridge=None, vox=.0028, t=.0046, bevel=.012), **k})
def bolt(bone, c, out, r, seed=0):
    """A steel ring over a dark hole."""
    R = aim(out, (0, 0, 1) if abs(out[1]) > .5 else (0, 1, 0)); c = A(c); a = np.linspace(0, tau_, 21); at_ = lambda q, h: c + R @ A(q * math.cos(0), h, 0)
    ring = limb(np.stack([c + R @ A(r * math.cos(t), .002, r * math.sin(t)) for t in a]), np.full(21, r * .26), n=40); return [lambda: M(bone, [ring], seed, steel_, .0013), lambda: M(bone, [hull([c + R @ A(r * math.cos(t), h_, r * math.sin(t)) for t in a[:-1:2] for h_ in (-.003, .0016)])], seed + 1, black, .0014)]
def glow(bone, points, radii, flat=((0, 1, 0), .7)): s_ = limb(points, radii, n=24, squash=flat); return light(Clay(s_.lo, s_.hi, .0011).add(s_, k=0).skin()).bone(bone)

# ---------------------------------------------------------------- helmet
def helmet():
    y0 = 1.752; h = lambda x, y, z: (x, y0 + y, z); out = [lambda: M('head', [ball(h(0, .020, -.010), (.054, .070, .070)), ball(h(0, -.052, .008), (.040, .056, .054))], 1, black, .0024, .02)]
    # A dark bowl with a soft point, and a skirt that opens behind the neck.
    out.append(lambda: PL('head', flesh(ball(h(0, .022, -.024), (.068, .076, .082)), ball(h(0, .066, -.026), (.024, .042, .040)), ball(h(0, -.044, -.072), (.090, .058, .056)), k=.042), .002, None, [(h(0, -.004, .040), (0, -.75, 1)), (h(0, -.090, -.06), (0, -1, .28))], seed=2, coat=hood, vox=.0024, t=.0040))
    for s in (1, -1):
        # Brow: a tall wing that starts over the nose and turns into the broad root of the horn.
        out.append(lambda s=s: M('head', [hull(side(s, [h(.003, -.006, .100), h(.006, .024, .094), h(.012, -.010, .098), h(.052, .012, .086), h(.050, .044, .076), h(.076, .022, .054), h(.070, .056, .052), h(.030, .030, .094), h(.034, .000, .098), h(.006, .000, .074), h(.056, .026, .044), h(.072, .024, .034)])),
            *band([side(s, [h(.040, .026, .088), h(.084, .024, .040), h(.074, .010, .070), h(.056, .030, .046)]), side(s, [h(.070, .070, .062), h(.098, .072, .028), h(.093, .066, .052), h(.076, .072, .032)]), side(s, [h(.093, .130, .034), h(.107, .132, .016), h(.105, .128, .030), h(.096, .132, .018)]), side(s, [h(.1155, .222, .002), h(.1165, .222, .000), h(.1165, .220, .002), h(.1155, .222, .000)])], r=.0008)], 4, white, .0017))
        # A small tab with a forked head stands on each wing.
        out.append(lambda s=s: M('head', [*band([side(s, [h(.010, .018, .098), h(.034, .020, .092), h(.011, .018, .088), h(.032, .020, .084)]), side(s, [h(.016, .040, .092), h(.026, .040, .089), h(.016, .040, .083), h(.025, .040, .081)]), side(s, [h(.016, .058, .086), h(.025, .060, .083), h(.016, .058, .077), h(.024, .060, .075)]), side(s, [h(.010, .070, .081), h(.031, .074, .077), h(.011, .070, .074), h(.030, .074, .070)])], r=.0006), hull(side(s, [h(.020, .068, .080), h(.031, .070, .077), h(.029, .094, .064), h(.020, .070, .073), h(.030, .071, .070)]), r=.0005)], 5, white, .0013))
        out.append(lambda s=s: M('head', [*band([side(s, [h(.070, .034, .014), h(.082, .024, .008), h(.076, .030, -.004)]), side(s, [h(.094, .062, -.008), h(.103, .054, -.014), h(.097, .058, -.020)]), side(s, [h(.140, .070, -.044), h(.141, .069, -.045), h(.140, .069, -.046)])], r=.0005), *band([side(s, [h(.092, .058, -.008), h(.100, .058, -.014), h(.094, .056, -.018)]), side(s, [h(.110, .086, -.032), h(.111, .085, -.033), h(.110, .085, -.034)])], r=.0005)], 6, white, .0014))
        # Eye: a bright wedge under the wing, with a thin tail along the nose.
        out.append(lambda s=s: glow('head', [h(s * .015, -.022, .0945), h(s * .036, -.008, .0905), h(s * .060, .008, .070)], [.0018, .0072, .0014]))
        # Mask: a wing of the muzzle that ends in a fang, and the tall cheek behind it.
        out.append(lambda s=s: M('head', [hull(side(s, [h(.012, -.016, .099), h(.026, -.026, .099), h(.046, -.026, .084), h(.047, -.044, .078), h(.032, -.054, .092), h(.019, -.046, .104), h(.020, -.030, .070), h(.040, -.040, .060)]), .0010), hull(side(s, [h(.0215, -.042, .1025), h(.037, -.048, .090), h(.034, -.080, .084), h(.028, -.114, .076), h(.0255, -.108, .082), h(.0215, -.066, .098), h(.030, -.050, .072), h(.030, -.100, .064)]), .0008)], 7, white, .0014))
        out.append(lambda s=s: M('head', [hull(side(s, [h(.047, -.018, .080), h(.064, -.004, .056), h(.070, -.050, .040), h(.058, -.092, .036), h(.040, -.100, .054), h(.040, -.062, .078), h(.049, -.046, .076), h(.056, -.014, .024), h(.050, -.090, .012)]), .0012)], 8, white, .0016))
        # Three thick lames over the ear, each one behind and outside the one above.
        for i in range(3):
            y = .016 - .034 * i; f = .008 * i; b = .010 * i; out.append(lambda s=s, i=i, y=y, f=f, b=b: M('head', [hull(side(s, [h(.066 + f, y + .014, .050 - b), h(.080 + f, y + .018, .040 - b), h(.106 + f, y - .012, .036 - b), h(.102 + f, y - .032, .040 - b), h(.070 + f, y - .018, .056 - b), h(.090 + f, y - .034, .054 - b), h(.066 + f, y + .016, -.034 - b), h(.078 + f, y + .020, -.036 - b), h(.112 + f, y - .006, -.046 - b), h(.106 + f, y - .028, -.046 - b), h(.070 + f, y - .014, -.040 - b)]), .0012)], 9 + i, white, .0017))
    out.append(lambda: carve(M('head', [hull(pair([h(.008, -.002, .096), h(.015, -.018, .103), h(.019, -.040, .108), h(.012, -.050, .112), h(.007, -.018, .106), h(.018, -.044, .080), h(.010, -.006, .076)]), .0010)], 12, white, .0014), [[(-.008, y0 - .018), (-.011, y0 - .050)], [(.008, y0 - .018), (.011, y0 - .050)]], w=.0011))
    out.append(lambda: M('head', [hull(pair([h(.012, -.052, .112), h(.017, -.066, .108), h(.012, -.088, .099), h(.007, -.054, .119), h(.010, -.068, .119), h(.006, -.088, .106), h(.014, -.054, .090), h(.011, -.088, .082)]), .0009)], 13, grey, .0013)); return out

# ---------------------------------------------------------------- body
def trunk_():
    c = Clay((-.31, .98, -.22), (.31, 1.80, .22), .0036).add(ball((0, 1.450, -.008), (.118, .156, .076)), ball((0, 1.250, .000), (.080, .130, .068)), ball((0, 1.110, -.004), (.112, .095, .088)), limb([(0, 1.560, -.010), (0, 1.700, -.004), (0, 1.770, .000)], [.040, .037, .034]), *both(lambda s: [limb([(0, 1.560, -.010), (s * .175, 1.572, 0)], [.036, .034])]), k=.03); m = black(c.skin()); y = m.v[:, 1]; low, up, mid = smooth(y, 1.27, 1.19), smooth(y, 1.66, 1.72), smooth(y, 1.44, 1.36)
    return weigh(m, hips=low, waist=(1 - low) * mid, torso=(1 - low) * (1 - mid) * (1 - up), head=up)
def torso():
    out = [trunk_]
    # Breastplate: a bib with a round neckline that opens under the arms into one broad, calm plate.
    out.append(lambda: M('torso', [hull(pair([(.062, 1.586, .062), (.068, 1.548, .088), (.086, 1.494, .106), (.052, 1.570, .088), (.064, 1.520, .118), (.074, 1.470, .130), (.060, 1.580, .034), (.080, 1.500, .060), (.040, 1.460, .132)])), hull(pair([(.090, 1.488, .108), (.162, 1.458, .050), (.160, 1.424, .036), (.136, 1.366, .048), (.110, 1.344, .078), (.074, 1.352, .118), (.094, 1.452, .124), (.074, 1.488, .130), (.080, 1.400, .130), (.154, 1.458, -.010), (.130, 1.366, .000), (.090, 1.470, .020)]))], 21, white, .0024, holes=[ball((0, 1.606, .100), (.060, .056, .080))]))
    # Two belly plates, each one with cut corners over the plate above it. The lower one ends in two teeth.
    out.append(lambda: M('waist', [hull(pair([(.050, 1.446, .132), (.078, 1.416, .122), (.081, 1.384, .118), (.068, 1.312, .108), (.044, 1.440, .148), (.054, 1.412, .150), (.055, 1.376, .149), (.050, 1.312, .134), (.050, 1.320, .070), (.066, 1.400, .080)])), hull(pair([(.068, 1.424, .124), (.084, 1.404, .114), (.083, 1.386, .112), (.060, 1.390, .100), (.060, 1.410, .136)]))], 22, white, .0020))
    out.append(lambda: M('waist', [hull(pair([(.050, 1.328, .128), (.070, 1.304, .116), (.070, 1.262, .112), (.060, 1.206, .106), (.044, 1.322, .144), (.052, 1.298, .144), (.049, 1.250, .141), (.044, 1.208, .132), (.046, 1.212, .070), (.056, 1.300, .070)])), *[hull(side(s, [(.034, 1.214, .131), (.060, 1.216, .110), (.044, 1.186, .124), (.055, 1.186, .112), (.044, 1.212, .092), (.048, 1.190, .100)])) for s in (1, -1)]], 23, white, .0020))
    for s in (1, -1):
        for i, (y1, y0_, a, b) in enumerate(((1.372, 1.286, .126, .108), (1.280, 1.216, .106, .108))):
            out.append(lambda s=s, i=i, y1=y1, y0_=y0_, a=a, b=b: M('waist', [hull(side(s, [(.066, y1 - .004, .102), (a - .012, y1 + .004, .066), (a, y1 + .012, .010), (a - .020, y1 + .012, -.070), (.040, y1, -.094), (.060, y0_ - .010, .094), (b - .014, y0_ - .002, .060), (b, y0_ + .010, .006), (b - .020, y0_ + .010, -.072), (.040, y0_, -.096)]))], 24 + i, white, .0024))
        # Harness: a strap that runs round the armhole, the leaf that it encloses and the block with a hole beside the neck.
        q = lambda x, y, z, w, s=s: side(s, [(x - w, y - w * .5, z + .004), (x + w * .2, y + w * .3, z + .008), (x + w, y + w * .6, z - .004), (x + w * .8, y + w * .5, z - .018), (x - w, y - w * .4, z - .014)])
        out.append(lambda s=s, q=q: M('torso', band([q(.078, 1.592, .062, .011), q(.108, 1.566, .076, .012), q(.132, 1.526, .082, .012), q(.152, 1.482, .072, .013), q(.168, 1.446, .046, .014), q(.166, 1.408, .018, .013), q(.150, 1.394, -.010, .010)]), 26, white, .0018))
        out.append(lambda s=s: M('torso', [hull(side(s, [(.084, 1.560, .090), (.102, 1.542, .098), (.121, 1.508, .100), (.134, 1.474, .086), (.104, 1.500, .114), (.090, 1.530, .106), (.096, 1.540, .066), (.120, 1.490, .062)]))], 28, white, .0016))
        out.append(lambda s=s: M('torso', [hull(side(s, [(.064, 1.602, .058), (.092, 1.626, .044), (.130, 1.610, .040), (.146, 1.578, .052), (.128, 1.560, .072), (.092, 1.572, .082), (.070, 1.590, .074), (.070, 1.620, -.050), (.128, 1.612, -.056), (.142, 1.566, -.060), (.070, 1.566, -.080)]))], 27, white, .0022)); out.append(lambda s=s: M('torso', [limb([(s * .104, 1.594, .058), (s * .108, 1.603, .070)], [.0100, .0100])], 29, black, .0014))
    # Collar: a crescent that hangs in front, wide at the throat. Over it, the plate of the throat and two blocks at each side of the neck.
    def crescent():
        rows = []
        for a in np.linspace(-math.pi, math.pi, 25):
            f = .5 + .5 * math.cos(a); y = 1.612 - .030 * f - .010 * f * f; R = .060 + .006 * f; w = .010 + .010 * f; c, d = math.sin(a), math.cos(a); rows.append([(c * (R - .008), y + w, d * (R + .004) + .004), (c * (R + .004), y + w * .8, d * (R + .016) + .006), (c * (R + .014), y - w * .8, d * (R + .034) + .008), (c * (R + .002), y - w, d * (R + .020) + .004)])
        return M('torso', band(rows), 30, white, .0020)
    out.append(crescent)
    out.append(lambda: M('head', [hull(pair([(.018, 1.660, .030), (.027, 1.638, .034), (.022, 1.612, .044), (.008, 1.600, .052), (.012, 1.658, .040), (.016, 1.630, .048), (.022, 1.650, .006)]))], 31, white, .0016))
    for s in (1, -1):
        for i in range(2): y = 1.668 - .026 * i; out.append(lambda s=s, i=i, y=y: M('head' if i == 0 else 'torso', [hull(side(s, [(.034, y - .004, .046), (.036, y - .020, .048), (.052 + .004 * i, y + .008, .014), (.056 + .006 * i, y - .010, .014), (.046, y + .010, -.036), (.050, y - .008, -.038), (.030, y, .020), (.026, y, -.030)]))], 32 + i, white, .0017))
    # The back: broad ribs that fall from a channel of light.
    out.append(lambda: M('torso', [hull(pair([(.100, 1.592, -.066), (.142, 1.540, -.060), (.152, 1.440, -.040), (.110, 1.340, -.050), (.050, 1.330, -.104), (.050, 1.590, -.094), (.070, 1.480, -.128), (.050, 1.380, -.122), (.140, 1.460, .000), (.100, 1.350, .000), (.090, 1.580, .000)]), .003, .006)], 40, white, .0028)); out.append(lambda: M('torso', [limb([(0, 1.600, -.100), (0, 1.500, -.132), (0, 1.400, -.128), (0, 1.310, -.104), (0, 1.200, -.098)], [.014, .017, .017, .016, .012], n=30)], 41, black, .0026)); out.append(lambda: glow('torso', [(0, 1.590, -.116), (0, 1.500, -.150), (0, 1.400, -.146), (0, 1.310, -.121), (0, 1.215, -.111)], [.003, .0055, .0055, .0045, .002], ((0, 0, 1), 1.0)))
    for s in (1, -1):
        for i in range(5):
            y = 1.578 - .073 * i; z = float(np.interp(y, [1.20, 1.31, 1.40, 1.50, 1.60], [-.104, -.112, -.138, -.142, -.108])); w = [.086, .104, .100, .088, .078][i]
            out.append(lambda s=s, i=i, y=y, z=z, w=w: M('torso' if i < 3 else 'waist' if i < 4 else 'hips', [hull(side(s, [(.010, y, z), (.010, y - .050, z), (.014, y - .004, z - .014), (.014, y - .046, z - .014), (w, y + .022, z + .030 + .10 * w), (w + .006, y - .012, z + .034 + .10 * w), (w * .6, y + .012, z - .006), (w * .6, y - .032, z - .006), (w, y + .010, z + .060), (.010, y - .02, z + .020)]), .0025, .004)], 42 + i, white, .0024))
    return out
def pelvis():
    out = []
    out.append(lambda: M('hips', [hull(pair([(.112, 1.196, .050), (.132, 1.150, .020), (.126, 1.100, .000), (.080, 1.190, .090), (.100, 1.196, -.070), (.130, 1.120, -.070), (.080, 1.060, -.100), (.060, 1.190, -.100)]))], 50, white, .0028))
    # A girdle at the waist, behind the belly plates, and the round joint of each hip.
    out.append(lambda: M('hips', turned([(1.236, 0, -.002, .098, .086), (1.222, 0, -.002, .116, .098), (1.200, 0, -.002, .120, .102), (1.188, 0, -.002, .104, .092)], r=.0012), 49, white, .0026))
    for s, n in ((1, 'L'), (-1, 'R')): out.append(lambda s=s, n=n: M('hip' + n, [ball((s * (HX + .012), 1.092, .012), (.082, .072, .084))], 48, white, .0028))
    def front():
        m = M('hips', [hull(pair([(.066, 1.204, .112), (.128, 1.150, .092), (.130, 1.128, .090), (.108, 1.056, .098), (.074, .956, .112), (.052, 1.200, .130), (.084, 1.130, .150), (.082, 1.070, .148), (.054, .962, .136), (.062, 1.190, .060), (.116, 1.110, .050), (.064, .970, .080)]))], 51, white, .0020); return carve(m, [[(d * .074, 1.172), (d * .049, 1.114)] for d in (1, -1)], w=.0032, depth=.0030, light_=True)
    out.append(front); out.append(lambda: M('flap', [hull(pair([(.042, 1.104, .158), (.050, 1.078, .154), (.069, .940, .144), (.066, .900, .140), (.044, .824, .134), (.036, 1.100, .176), (.050, .944, .176), (.046, .890, .170), (.032, .828, .156), (.040, 1.090, .140), (.044, .840, .122)]))], 52, white, .0022))
    # Hip plates: thick slabs that hang from a peg and open outwards.
    for s, n in ((1, 'L'), (-1, 'R')):
        R = turn(0, -s * .30, s * .30); o = lambda x, y, z, R=R, s=s: tuple(A(s * .172, 1.166, .022) + R @ A(s * x, y, z)); sk = 'skirt' + n
        out.append(lambda s=s: M('hips', [hull(side(s, [(.098, 1.186, .062), (.140, 1.182, .058), (.146, 1.138, .058), (.100, 1.122, .066), (.104, 1.180, .090), (.136, 1.176, .086), (.138, 1.142, .086), (.106, 1.132, .092), (.100, 1.150, .030)]))], 53, white, .0018))
        out.append(lambda s=s: M('hips', [limb([(s * .122, 1.152, .090), (s * .126, 1.156, .104), (s * .166, 1.186, .092)], [.0185, .0195, .0185], n=20)], 54, white, .0016))
        for a, b in (((.114, 1.150, .1195), (.121, 1.162, .1215)), ((.157, 1.188, .1105), (.169, 1.192, .1080))): out.append(lambda s=s, a=a, b=b: glow('hips', [(s * a[0], *a[1:]), (s * b[0], *b[1:])], [.0030, .0030], ((0, 0, 1), 1.0)))
        out.append(lambda o=o, s=s: carve(M(sk_(s), [hull([o(x, y, z) for x, y, z in ((-.006, .036, .056), (-.006, .036, -.060), (.036, .028, .052), (.036, .028, -.056), (-.002, -.262, .068), (-.002, -.262, -.072), (.042, -.244, .062), (.042, -.244, -.066))])], 55, white, .0018), [[o(.042, y, z)[1:] for y, z in ((.014, .040), (.014, -.044), (-.196, -.052), (-.212, -.040), (-.212, .036), (-.196, .048))]], axis=0, side=s, closed=True))
        out.extend(bolt(sk, o(.0425, -.166, .002), tuple(R @ A(s, .10, 0)), .0180, 56))
    return out
sk_ = lambda s: 'skirtL' if s > 0 else 'skirtR'

def arm_(s, n):
    x = s * SX; arm, elb, wri = 'arm' + n, 'elbow' + n, 'wrist' + n; o = lambda a, y, z: (s * (SX + a), y, z); out = []
    def core(): m = black(Clay((x - .07, WR - .02, -.07), (x + .07, SY + .06, .07), .0032).add(limb([(x, SY, 0), (x, EL, 0), (x, WR, 0)], [.036, .029, .024], n=24), k=0).skin()); a = smooth(m.v[:, 1], EL - .018, EL + .018); return weigh(m, **{arm: a, elb: 1 - a})
    out.append(core); out.append(lambda: M(arm, [ball(o(-.004, SY - .004, .002), (.060, .062, .062))], 61, white, .0024))
    out.append(lambda: M(arm, turned([(SY - .046, x, 0, .042, .044), (SY - .090, x, 0, .049, .051), (SY - .140, x, 0, .045, .047), (EL + .026, x, 0, .037, .040)], r=.002, k=.004), 62, white, .0024, .003))
    # The slab of the shoulder: it bends over the ball and hangs outside the arm. Bandages tie it to the arm.
    lean = turn(0, 0, s * .13); q = lambda a, y, z: tuple(A(s * (SX + .046), SY - .020, 0) + lean @ A(s * a, y, z)); face = [(.004, .052, .052), (.004, .052, -.052), (.026, .044, .060), (.026, .044, -.060), (.046, .012, .064), (.046, .012, -.064), (.048, -.184, .072), (.048, -.184, -.072), (-.002, -.196, .068), (-.002, -.196, -.068), (-.006, .0, .060), (-.006, .0, -.060)]
    out.append(lambda: carve(M(arm, [hull([q(*v) for v in face], .003, .006), hull([q(*v) for v in ((-.040, .064, .040), (-.040, .064, -.040), (.006, .056, .054), (.006, .056, -.054), (-.036, .052, .040), (-.036, .052, -.040), (.012, .036, .056), (.012, .036, -.056))], .003, .005)], 63, white, .0017), [[q(.047, y, z)[1:] for y, z in ((.002, .042), (.002, -.042), (-.146, -.052), (-.160, -.042), (-.160, .042), (-.146, .052))]], axis=0, side=s, closed=True))
    out += bolt(arm, q(.0482, -.134, 0), tuple(lean @ A(s, 0, 0)), .0180, 64)
    out.append(lambda: M(arm, [hull([q(a, y, z) for a in (-.009, .0510) for y in (-.022, -.098) for z in (-.074, .074)])], 66, red, .0015)); out.append(lambda: M(arm, turned([(SY - .090, x, 0, .0520, .0540), (SY - .125, x, 0, .0515, .0535), (SY - .160, x, 0, .0470, .0490)]), 67, red, .0015))
    out.append(lambda: M(elb, [ball(o(0, EL, 0), (.034, .036, .036)), hull([o(*v) for v in ((-.028, EL + .030, .024), (.024, EL + .030, .024), (-.026, EL - .034, .030), (.022, EL - .040, .030), (-.018, EL + .022, .040), (.014, EL + .022, .040), (-.016, EL - .028, .042), (.012, EL - .034, .042), (-.024, EL, .0), (.024, EL, .0))], .002, .004)], 68, navy, .0022))
    # Forearm: long and full below the elbow, with a corner that rises outside, and a flared cuff.
    out.append(lambda: carve(M(elb, [*turned([(EL - .016, x, -.002, .042, .042), (EL - .058, x + s * .004, 0, .055, .057), (EL - .112, x + s * .004, 0, .052, .055), (WR + .034, x, 0, .038, .041)]), hull([o(*v) for v in ((.020, EL - .060, .030), (.060, EL - .060, .018), (.062, EL - .070, -.026), (.024, EL - .070, -.046), (.034, EL + .030, .012), (.046, EL + .036, -.006), (.042, EL + .030, -.030), (.020, EL - .010, -.044))], .002, .004)], 69, white, .0022), [[(x + s * .018, WR + .036), (x + s * .024, EL - .100), (x + s * .020, EL - .040)]]))
    out.append(lambda: M(elb, turned([(WR + .046, x, 0, .041, .044), (WR + .030, x, 0, .053, .056), (WR + .012, x, 0, .057, .060), (WR - .002, x, 0, .050, .053)], r=.002, k=.004), 71, white, .0020))
    out.append(lambda: M(wri, [hull([o(*v) for v in ((.018, WR - .010, .030), (.018, WR - .010, -.030), (.032, WR - .020, .024), (.032, WR - .020, -.024), (.030, WR - .076, .034), (.030, WR - .076, -.036), (.018, WR - .088, .036), (.018, WR - .088, -.038))], .002, .004)], 72, white, .0020)); return out

def leg_(s, n):
    x = s * HX; hp, kn = 'hip' + n, 'knee' + n; o = lambda a, y, z: (s * (HX + a), y, z); T_ = thigh(s, 1.12); out = []
    def suit_(): m = ribbed(Clay((x - .13, KN - .06, -.13), (x + .13, HY + .06, .13), .0030).add(T_, k=0).skin(), x); a = smooth(m.v[:, 1], KN - .010, KN + .040); return weigh(m, **{hp: a, kn: 1 - a})
    out.append(suit_)
    # Thigh: a white hip, then one long plate that starts in a point and closes round the knee.
    out.append(lambda: PL(hp, T_, .010, None, [(o(0, 1.092, 0), (s * .2, 1, 0)), (o(0, 1.022, 0), (s * -.35, -1, 0)), (o(0, 1.022, 0), (s * .10, -1, 0))], seed=80, t=.005))
    P_ = lambda *v: hull([o(*w) for w in v])
    out.append(lambda: M(hp, [P_((.016, 1.052, .104), (-.026, 1.018, .104), (.054, 1.012, .092), (.056, .958, .088), (-.026, .950, .104), (.040, .916, .100), (-.012, .896, .104), (.014, 1.030, .122), (.036, .960, .118), (-.004, .950, .122), (.012, .900, .116), (.030, 1.000, .060), (-.010, 1.000, .070)),
        P_((-.014, .930, .100), (.042, .936, .094), (.008, .930, .118), (.030, .930, .112), (-.012, .800, .094), (.052, .800, .080), (.004, .800, .110), (.034, .800, .102), (.010, .860, .050)),
        P_((-.012, .850, .094), (.046, .850, .080), (.012, .850, .110), (-.050, .738, .066), (.070, .764, .050), (.004, .742, .104), (.036, .742, .098), (-.056, .690, .054), (.070, .690, .046), (-.006, .672, .090), (.044, .672, .084), (.000, .74, .010)), *turned([(.752, x, .004, .052, .054), (.728, x, .004, .068, .068), (.690, x, .004, .070, .070), (.664, x, .004, .056, .058)])], 81, white, .0024))
    out.append(lambda: M(kn, [ball(o(0, KN, .000), (.050, .052, .050)), hull([o(*v) for v in ((-.052, KN + .030, .010), (.052, KN + .030, .010), (-.054, KN - .040, .010), (.054, KN - .040, .010), (-.040, KN + .020, .046), (.040, KN + .020, .046), (-.040, KN - .040, .050), (.040, KN - .040, .050))], .002, .005)], 83, navy, .0026))
    # The kneecap leans to the outside: a tall shield, straight above and pointed below.
    out.append(lambda: M(kn, [P_((-.010, .752, .090), (.046, .752, .080), (.070, .640, .066), (.062, .566, .068), (.040, .520, .086), (-.012, .516, .096), (-.030, .580, .092), (-.022, .660, .092), (.002, .744, .108), (.034, .744, .102), (.044, .628, .116), (.034, .540, .110), (.000, .536, .114), (-.006, .628, .122), (.050, .620, .040), (-.018, .620, .050))], 84, white, .0020))
    # The great cuff under the knee in three steps, and the shin: a cone of blue steel with a wire wound round it that reaches the ground.
    cx = x + s * .009
    out.append(lambda: carve(M(kn, turned([(.594, cx, -.004, .058, .060), (.560, cx, -.004, .078, .080), (.544, cx, -.005, .087, .090), (.466, cx, -.006, .087, .090), (.450, cx, -.006, .076, .079)]) + turned([(.456, cx, -.006, .074, .077), (.420, cx, -.006, .070, .073), (.366, cx, -.006, .058, .061)]), 85, white, .0024), [[(cx - .09, .556), (cx - s * .040, .556), (cx - s * .020, .520), (cx + s * .030, .520), (cx + s * .050, .556), (cx + .09, .556)]] if s > 0 else [[(cx - .09, .556), (cx - .050, .556), (cx - .030, .520), (cx + .020, .520), (cx + .040, .556), (cx + .09, .556)]]))
    out.append(lambda: M('boot' + n, [limb([o(.006, .372, -.004), o(.003, .200, -.002)], [.0520, .0450], n=20)], 87, black, .0024))   # dark cloth between the two cuffs
    out.append(lambda: M('stump' + n, [limb([o(.006, .372, -.004), o(.003, .200, -.002), o(0, .038, 0)], [.0520, .0450, .0365], n=20)], 87, steel_, .0024))
    t = np.linspace(0, 1, 121); y = .352 - .310 * t; r = np.interp(y, [.038, .200, .372], [.0365, .0450, .0520]) + .0012; a = s * t * tau_ * 5.0; out.append(lambda: M('stump' + n, [limb(np.column_stack([x + s * .006 * y / .37 + r * np.sin(a), y, r * np.cos(a) - .003]), np.full(121, .0048), n=240)], 88, steel_, .0017)); return out

def fist(s, n):
    """The hands of the enemy: the right one closes round the hilt. Dark gloves with a plate over the knuckles."""
    x, shut, bone = s * SX, s < 0, 'fist' + n; o = lambda a, y, z: (x + s * a, WR + y, z)
    def glove(): m = guardia.hand(s, n, shut); return navy(m, Z, 73).bone(bone)
    rows = ((.030, -.040), (.043, -.046), (.043, -.072), (.030, -.092)) if shut else ((.022, -.036), (.033, -.044), (.036, -.076), (.024, -.092))
    return [glove, *[lambda i=i: M(bone, [hull([o(a, y, z + d) for a, y in rows for z in [.0365 - i * .0240] for d in (-.0100, .0100)], .001, .001)], 74 + i, white, .0015) for i in range(4)]]

def lay(m):
    """From standing with the arms down to the rest pose of the warriors."""
    v = m.v.copy(); k = ''.join(m.w)
    if 'head' in m.w and len(m.w) == 1: v = (v + A(0, 0, SKULL[2] + .016) - A(SKULL)) * GROW / SHRINK + A(SKULL)
    elif any(b in k for b in ('arm', 'elbow', 'wrist', 'fist')):
        s = 1 if 'L' in k else -1; a, b = v[:, 0] - s * SX, v[:, 1] - SY; v = np.stack([s * SX - s * b, SY + s * a, v[:, 2] - .051], 1)
    elif any(b in k for b in ('knee', 'hipL', 'hipR', 'ankle', 'toe', 'boot', 'stump')):
        v[:, 2] += np.interp(v[:, 1], [AN, KN, HY], [-.029, .015, 0])
        if 'stump' in k: v[:, 0] += ASIDE if 'L' in k else -ASIDE
    else: v[:, 2] += np.interp(v[:, 1], [1.12, 1.172, 1.264, 1.371, 1.493, 1.631], [.005, .010, -.002, -.017, -.033, -.052])
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o

if __name__ == '__main__':
    out, *rest = sys.argv[sys.argv.index('--') + 1:]; view = os.environ.get('LOOK'); clock = time.time()
    for name in ' '.join(rest).split() or list(PAINT):
        C = PAINT[name]; flat = []; parts = helmet() + torso() + pelvis() + arm_(1, 'L') + arm_(-1, 'R') + leg_(1, 'L') + leg_(-1, 'R')
        for s_, n_ in ((1, 'L'), (-1, 'R')): parts += guardian_boots.boots(sys.modules[__name__], s_, n_) + fist(s_, n_)
        for p in crew(*parts): flat += p if isinstance(p, list) else [p]
        print('PANEL', name, len(flat), round(time.time() - clock), flush=True)
        if view:
            if os.environ.get('NEAR'): look(f'{view}/{name}-top.png', join(*[p for p in flat if set(p.w) & {'head', 'torso', 'waist', 'armL', 'armR'}]), views=((0, .05), (.65, .20), (3.6, .30)), centre=(0, 1.66, 0), span=.70, samples=8, size=(1800, 850))
            else: look(f'{view}/{name}.png', join(*flat), views=((-.25, .06), (.6, .10), (1.57, .06), (3.14, .10)), centre=(0, .97, 0), span=1.0, samples=8, size=(1800, 930))
        else: cast(out, name, join(*[lay(m) for m in flat]), {k: at(*v) for k, v in REST.items()}, tris=52000, size=2048, reach=.006, dark=.16, apart=True, flat=1.38, shade=True)
        print('TRIANGLES done', name, round(time.time() - clock), flush=True)
