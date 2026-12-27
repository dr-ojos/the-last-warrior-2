"""Sculpts Kaen, the fighter of fire: a slim black body of drawn muscles, plates of dark red with flat facets, a faceless mask,
a golden V that turns into two red blades and a core that breaks through his chest. After the user's picture.

  sh tools/blender/build.sh kaen
  LOOK=<folder> DRAFT=1.6 ...       only draws the clay there, to judge the shape. NEAR=1 draws the head and the chest

The game adds the fire (src/kaen-fire.ts) and the light in flat planes (src/kaen-garb.ts). He is modelled standing with the arms down
and then laid on the rest pose of the warriors: REST has the joints of src/kaen-garb.ts and both must match. Each hand comes twice,
as an open claw and as a fist, and the game shows one of them. The fists are baked aside, so that they do not darken the claws.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardia
from guardia import *
from guardian import hull, REST as BODY, SX, SY, EL, WR, HX, HY, KN, AN, SKULL, SHRINK
from guardian_boots import SPLAY, ANKLE

ASIDE = .30                                                 # how far above the claws the fists are baked, on the rest pose
ELBOW, WRIST = 1.347, 1.100                                 # his arms are longer than those of the warriors: the claws reach the middle of the thigh
REST = {k: v for k, v in BODY.items() if k in 'hips waist torso head'.split() or k[:-1] in 'arm elbow hip knee ankle toe'.split()}
for s, n in ((1, 'L'), (-1, 'R')):
    # `pad` holds the shoulder plates. The game turns it half as much as the arm.
    REST.update({'elbow' + n: (s * (SX + SY - ELBOW), SY, -.051), 'claw' + n: (s * (SX + SY - WRIST), SY, -.051), 'fist' + n: (s * (SX + SY - WRIST), SY + ASIDE, -.051), 'pad' + n: BODY['arm' + n]})
INK = '#050407'; EMBER = ['#5a0609', '#a3130d', '#e23a10', '#ff7a1e', '#ffc27a', '#fff0d2']
both = lambda f: [f(s) for s in (1, -1)]
def tilt(a): return turn(0, 0, a)

# ---------------------------------------------------------------- paint
def ember(m, heat, on):
    """Fire inside the body. `heat` goes from the dark border, 0, to the white core, 1. Bands with clear edges, as if inked."""
    h = np.clip(heat, 0, .999) * len(EMBER); i = h.astype(int); f = smooth(h - i, .72, 1.0); cs = np.stack([A(srgb(c)[:3]) for c in EMBER]); c = lerp(cs[i], cs[np.minimum(i + 1, len(EMBER) - 1)], f[:, None])
    m.rgb = lerp(m.rgb, c.astype(np.float32), on[:, None]); return m.finish(glow=np.clip(.45 + .6 * heat, 0, 1), rough=.8, mask=on)
def skin(m, seed=0, ink=.0):
    """The black body before it is drawn. `ink` is the share of the surface, in its creases, that turns into ink."""
    p = m.v; m.ramp(.40 + .20 * fbm(p, (9, 3.5, 9), 3, seed) + .12 * m.n[:, 1], ['#0e0d13', '#17161d', '#211f29', '#2e2c37'])
    if ink: b = m.spread(m.bumps(6), 1); q = np.quantile(b, [ink * .5, ink]); m.paint(INK, .96 * smooth(b, q[1], q[0]))
    return m.finish(rough=.42)
VIEW = dict(front=(0, 1, 2, 1), back=(0, 1, 2, -1), out=(2, 1, 0, 1), into=(2, 1, 0, -1))
def draw(m, view, lines, w=.0021, light=False, s=1, x=0.0):
    """Lines of a brush on the body as it is seen from one side: thin at both ends. The first coordinate goes outwards from `x`, on side `s`, or ahead.
    Ink sinks into the surface. A light is a flat sliver of grey violet with a paler heart."""
    a, b, c, sign = VIEW[view]; u = m.v[:, a] if a == 2 else s * m.v[:, a] - x; v = m.v[:, b]; look_ = m.n[:, c] * sign * (s if c == 0 else 1); ok = np.flatnonzero(look_ > .12); d = np.full(len(m.v), 9.0, np.float32)
    for l in lines:
        q = np.asarray(spline(np.asarray(l, float), 48), np.float32); t_ = np.linspace(0, 1, 48); wide = w * np.sin(np.pi * np.clip(t_ * .94 + .03, 0, 1)) ** .7
        near = ok[(u[ok] > q[:, 0].min() - .02) & (u[ok] < q[:, 0].max() + .02) & (v[ok] > q[:, 1].min() - .02) & (v[ok] < q[:, 1].max() + .02)]
        for i in range(47):
            g = q[i + 1] - q[i]; e = np.stack([u[near], v[near]], 1) - q[i]; h = np.clip((e @ g) / max(float(g @ g), 1e-12), 0, 1); d[near] = np.minimum(d[near], np.linalg.norm(e - h[:, None] * g, axis=1) - lerp(wide[i], wide[i + 1], h))
    on = smooth(d, .0004, -.0004) * smooth(look_, .12, .22)
    if light: m.paint('#4a4654', on); m.paint('#7d7889', on * smooth(d, -w * .42, -w * .60))
    else: m.push(-.0026 * smooth(d, .0045, -.0005) * smooth(look_, .12, .3)); m.paint(INK, on)
    return m
RED = ['#24070a', '#420d11', '#65181a', '#8a2a28']
def red(m, seed=0, tone=0.0, edges=True):
    """Lacquer in flat facets. The tone comes from where each facet looks, with a pale edge and an ink line."""
    q = np.sign(m.v[:, 0] + 1e-6); t = m.n @ A(0, .62, .36) + m.n[:, 0] * q * .30; b = m.bumps(4); m.ramp(.46 + tone + .52 * t + .07 * fbm(m.v, (14, 5, 14), 3, seed), RED)
    if not edges: return m.finish(rough=.34, metal=.15)
    m.paint('#dd6a55', .75 * smooth(b, .00055, .0011)); m.paint(INK, .9 * smooth(-b, .0006, .0014)); return m.finish(rough=.34, metal=.15)
def petal(bone, L, C, R, seed, core, thick=.005, scoop=0.0, tone=0.0, n=80):
    """A blade of armour that flows between three curves: one edge, the ridge and the other edge. Where the three meet it ends in a point.
    `core` is a point inside the body, so that the plate knows its outer face. `scoop` hollows both faces."""
    l, c, r = (np.asarray(spline(np.asarray(q, float), n)) for q in (L, C, R)); core = np.asarray(core, float); across = [0, .10, .35, .65, .93, 1]; rows = []; side_ = []
    for i in range(n):
        a, b = max(i - 1, 0), min(i + 1, n - 1); along = c[b] - c[a]; faces = []
        for e, sg in ((l, 1), (r, -1)):
            f = np.cross(c[i] - e[i], along); f = f / max(np.linalg.norm(f), 1e-9); f = f if f @ (c[i] - core) > 0 else -f; faces.append(f)
        top = [lerp(l[i], c[i], u) - faces[0] * scoop * np.linalg.norm(c[i] - l[i]) * 4 * u * (1 - u) for u in across] + [lerp(c[i], r[i], u) - faces[1] * scoop * np.linalg.norm(c[i] - r[i]) * 4 * u * (1 - u) for u in across[1:]] if False else None
        A_ = [0, .06, .30, .62, .95]; top = [lerp(l[i], c[i], u) - faces[0] * scoop * np.linalg.norm(c[i] - l[i]) * 4 * u * (1 - u) for u in A_] + [c[i]] + [lerp(r[i], c[i], u) - faces[1] * scoop * np.linalg.norm(c[i] - r[i]) * 4 * u * (1 - u) for u in A_[::-1]]
        mean = (faces[0] + faces[1]) / 2; wide = np.linalg.norm(l[i] - r[i]); h = min(thick, wide * .30); under = [q - mean * h * k for q, k in zip(top[1:-1], (.55, 1, 1, 1, 1, 1, 1, 1, .55))][::-1]; rows.append(top + under)
    first, last = np.asarray(rows[0]), np.asarray(rows[-1]); rows = [np.repeat(first.mean(0)[None], len(first), 0) * .999 + first * .001] + rows + [np.repeat(last.mean(0)[None], len(last), 0) * .999 + last * .001]
    b = loft(rows, 5); k = b.v.shape[0] // len(rows); j = np.tile(np.arange(k), len(rows)) / 5; v = np.repeat(np.linspace(0, 1, len(rows)), k); outer = j <= 10; edge = np.minimum(j, 10 - j); m = red(b, seed, tone, False)
    # Two flat tones that meet on the ridge, a pale edge, and slivers of light along the blade as in the picture.
    m.paint('#c9685a', outer * smooth(edge, .75, .45) * smooth(v, .02, .06)); m.paint(INK, outer * smooth(np.abs(j - 5), .30, .12) * .55)
    g = np.random.default_rng(seed); at_ = 2.2 + g.uniform(0, .7); m.paint('#ad4238', outer * smooth(np.abs(j - at_ - .5 * v), .42 * np.sin(np.pi * np.clip(v * 1.15, 0, 1)) + 1e-3, .30 * np.sin(np.pi * np.clip(v * 1.15, 0, 1))) * (np.sin(np.pi * np.clip(v * 1.15, 0, 1)) > .15)); m.paint('#3a070c', (~outer) * .8)
    return m.bone(bone)
def form(rows, x=0.0, s=1, p=2.0):
    """A limb or a trunk drawn by its sections, from the top down: (height, outwards, inwards, ahead, back). It gives the exact outline of the picture."""
    R = np.asarray(rows, float); y0 = R[::-1, 0]; ys = np.linspace(y0[0], y0[-1], 160); q = [np.interp(ys, y0, R[::-1, i]) for i in range(1, 5)]
    for i in range(4): e = np.pad(q[i], 9, mode='edge'); q[i] = np.convolve(e, np.hanning(21)[1:-1] / np.hanning(21).sum(), 'valid')[:160]
    def f(X, Y, Z):
        o, i, a, b = (np.interp(Y, ys, v).astype(np.float32) for v in q); u = s * (X - x); rx, rz = np.where(u > 0, o, i), np.where(Z > 0, a, b); U, W = np.abs(u) / rx + 1e-5, np.abs(Z) / rz + 1e-5; k = (U ** p + W ** p) ** (1 / p); r = np.sqrt(u * u + Z * Z) / k
        return np.maximum((k - 1) * np.minimum(r, np.minimum(rx, rz) * 1.4), np.maximum(ys[0] - Y, Y - ys[-1])) * .9
    w = max(q[0].max(), q[1].max()); return Shape(f, (x - w, ys[0], -q[3].max()), (x + w, ys[-1], q[2].max()))
def ribs(m, h, on, gap='#7b1519'):
    """Black hoops with red between them. `h` counts the hoops."""
    u = np.abs((h % 1) - .5) * 2; m.push(.0042 * np.sqrt(np.clip(1 - u ** 3, 0, 1)) * on); m.paint('#121117', on); m.paint('#4a4652', .8 * on * smooth(u, .30, .16) * smooth(np.sin(m.v[:, 0] * 90 + h * 2.2), -.5, .1)); m.paint(gap, on * smooth(u, .74, .84)); m.paint(INK, on * smooth(np.abs(u - .74), .10, .04)); return m
def cracks(m, on, freq, seed, w=.05):
    """The fire that shows through a broken surface."""
    d = cells(m.v + .004 * fbm(m.v, 60, 2, seed)[:, None], freq, seed)[0]; e = on * smooth(d, w * 1.5, w * 1.1); m.push(-.0016 * on * smooth(d, w * 1.6, w * .6)); m.paint(INK, on * smooth(d, w * 2.8, w * 1.8)); return ember(m, .22 + .42 * smooth(d, w * 1.2, w * .1), e)

def opening(m, s):
    """The breach of the hood where the fire of the shoulder comes out."""
    a, y, z = s * m.v[:, 0] - SX, m.v[:, 1], m.v[:, 2]; d = np.hypot((a - .062) / 1.35, y - 1.548) + .007 * noise(m.v, 70, 4); on = smooth(d, .021, .019) * (z > .02); m.push(-.004 * on); m.paint(INK, smooth(d, .027, .023) * (z > .02)); return ember(m, .85 - d / .034, on)

# ---------------------------------------------------------------- body
TRUNK = [(1.665, .043, .043, .038, .046), (1.62, .045, .045, .039, .052), (1.595, .062, .062, .040, .060), (1.572, .112, .112, .052, .072), (1.545, .148, .148, .070, .084), (1.50, .157, .157, .090, .094), (1.45, .152, .152, .097, .096), (1.40, .139, .139, .092, .092),
    (1.34, .119, .119, .082, .080), (1.28, .102, .102, .074, .066), (1.235, .096, .096, .070, .060), (1.18, .104, .104, .071, .068), (1.12, .121, .121, .073, .088), (1.06, .124, .124, .066, .098), (1.01, .095, .095, .045, .080), (.985, .055, .055, .025, .045)]
THIGH = [(1.17, .030, .040, .030, .050), (1.12, .056, .066, .056, .080), (1.04, .064, .068, .064, .080), (.95, .073, .058, .070, .070), (.85, .071, .047, .069, .062), (.75, .058, .041, .059, .052), (.68, .045, .038, .049, .042), (.63, .040, .039, .048, .036),
    (.57, .042, .039, .040, .045), (.50, .048, .043, .035, .062), (.43, .045, .037, .033, .060), (.34, .034, .029, .030, .044), (.24, .026, .024, .027, .032), (.15, .024, .024, .029, .030), (.09, .025, .025, .030, .034)]
ARM = [(1.605, .022, .022, .022, .022), (1.575, .042, .038, .044, .044), (1.54, .049, .040, .048, .048), (1.50, .044, .038, .045, .046), (1.45, .034, .036, .045, .041), (1.40, .029, .032, .036, .035), (1.37, .028, .030, .031, .034), (1.335, .036, .031, .037, .032), (1.30, .038, .032, .038, .030), (1.25, .031, .028, .031, .026), (1.20, .024, .023, .024, .022), (1.155, .020, .020, .023, .021), (1.125, .020, .020, .022, .020)]
def pelvis_(): return form(TRUNK, p=2.25)
def trunk():
    c = Clay((-.24, .97, -.17), (.24, 1.68, .16), .0019).add(pelvis_(), k=0)
    M = both(lambda s: [ball((s * .070, 1.498, .052), (.082, .056, .046), tilt(s * .28)), ball((s * .112, 1.405, -.020), (.044, .140, .058), tilt(s * -.13)), limb([(s * .018, 1.640, -.034), (s * .080, 1.602, -.036), (s * .165, 1.585, -.014)], [.026, .032, .026]),
        ball((s * .080, 1.500, -.066), (.066, .078, .034), tilt(s * .35)), limb([(s * .026, 1.12, -.062), (s * .027, 1.26, -.050), (s * .032, 1.42, -.074)], [.020, .022, .026]), ball((s * .060, 1.072, -.050), (.058, .070, .054)),
        ball((s * .034, 1.315, .055), (.034, .070, .026)), ball((s * .030, 1.180, .050), (.032, .090, .024), tilt(s * .16))])
    c.add(*[x for m in M for x in m], k=.016)
    m = skin(c.skin().relax(1), 3)
    for s in (1, -1):
        draw(m, 'front', [[(.152, 1.468), (.105, 1.432), (.050, 1.424), (.002, 1.380)], [(.004, 1.384), (.050, 1.366), (.092, 1.318), (.100, 1.262)], [(.056, 1.360), (.068, 1.300), (.058, 1.215), (.034, 1.120), (.004, 1.040)], [(.002, 1.318), (.030, 1.322), (.060, 1.342)], [(.002, 1.250), (.030, 1.250), (.060, 1.272)], [(.128, 1.190), (.092, 1.150), (.055, 1.085), (.030, 1.045)],
            [(.118, 1.372), (.094, 1.330), (.086, 1.270), (.098, 1.205)], [(.128, 1.420), (.108, 1.402), (.092, 1.372)], [(.120, 1.385), (.102, 1.366), (.090, 1.340)], [(.150, 1.560), (.095, 1.552), (.030, 1.568)]], .0024, s=s)
        draw(m, 'front', [[(.040, 1.544), (.090, 1.536), (.138, 1.512)], [(.016, 1.350), (.034, 1.354), (.046, 1.336)], [(.014, 1.292), (.034, 1.296), (.050, 1.284)], [(.018, 1.226), (.024, 1.170), (.012, 1.090)], [(.076, 1.345), (.080, 1.290), (.074, 1.235)], [(.108, 1.300), (.092, 1.245), (.104, 1.190)], [(.042, 1.200), (.040, 1.150), (.026, 1.096)]], .0042, True, s=s)
        draw(m, 'back', [[(.030, 1.545), (.078, 1.520), (.122, 1.462), (.096, 1.408), (.044, 1.424)], [(.140, 1.430), (.108, 1.320), (.050, 1.215), (.016, 1.150)], [(.046, 1.410), (.040, 1.290), (.026, 1.170)], [(.014, 1.120), (.064, 1.142), (.118, 1.115)], [(.004, 1.060), (.050, 1.012), (.100, 1.020)]], .0024, s=s)
        draw(m, 'back', [[(.052, 1.500), (.088, 1.470), (.094, 1.440)], [(.116, 1.400), (.092, 1.320), (.062, 1.258)], [(.022, 1.380), (.022, 1.290), (.014, 1.210)], [(.090, 1.110), (.108, 1.080), (.104, 1.040)], [(.050, 1.602), (.100, 1.580), (.140, 1.562)]], .0044, True, s=s)
        draw(m, 'out', [[(.040, 1.440), (.020, 1.360), (.004, 1.270), (.016, 1.190)], [(-.030, 1.400), (-.022, 1.310), (-.026, 1.220)]], .0024, s=s); draw(m, 'out', [[(.004, 1.420), (-.004, 1.340), (-.010, 1.260)]], .0044, True, s=s)
    draw(m, 'front', [[(0, 1.378), (0, 1.250), (0, 1.120), (0, 1.030)]], .0022); draw(m, 'back', [[(0, 1.60), (0, 1.40), (0, 1.20), (0, 1.03)]], .0026)
    p = m.v; x, y, z = p.T; front = smooth(m.n[:, 2], .05, .30)
    # The core: a star of torn rays that breaks the chest, with cords of fire that climb the neck.
    jag = noise(p, 48, 9); u, v = x, y - 1.492; r = np.hypot(u, v) + 1e-6; th = np.arctan2(u, v); far = np.zeros(len(p), np.float32)
    for a, l, w in ((.05, .118, .20), (.62, .080, .17), (1.12, .132, .16), (1.75, .092, .18), (2.32, .074, .17), (3.02, .104, .17), (-.55, .086, .18), (-1.18, .126, .16), (-1.70, .084, .18), (-2.42, .080, .16)):
        d = np.abs(np.angle(np.exp(1j * (th - a - .07 * np.sin(r * 70 + a * 5) - .11 * jag)))); far = np.maximum(far, l * np.clip(1 - d / w / 1.5, 0, 1) ** .62 * (1 + .10 * jag))
    far = np.maximum(far, .030); s_ = r / np.maximum(far, 1e-3); on = smooth(s_, 1.04, .97) * front * (y > 1.36); m.push(-.0050 * smooth(s_, 1.15, .75) * front); m.paint('#4d0a10', .75 * smooth(r, .105, .050) * front * (1 - on)); m.paint(INK, .95 * front * smooth(s_, 1.30, 1.12) * smooth(r, .150, .120)); ember(m, 1.02 - .80 * np.clip(r / .118, 0, 1) - .22 * np.clip(s_, 0, 1), on)
    a = np.arctan2(x, z + .02); cord = smooth(np.abs(((a * 2.1 + .5) % 1) - .5), .20, .13) * smooth(y, 1.575, 1.600) * smooth(np.abs(a), 1.25, 1.0); m.push(.0024 * cord); m.paint('#8e1717', cord); m.finish(glow=.22, mask=cord)
    low = smooth(y, 1.30, 1.19); up = smooth(y, 1.40, 1.49); nk = smooth(y, 1.585, 1.645); return weigh(m, hips=low, waist=(1 - low) * (1 - up), torso=up * (1 - nk), head=up * nk)
def spine():
    """A row of red blades down the back, that the picture does not show: the camera of the game sees it all the time."""
    out = []
    for i, (y, z, w, h) in enumerate(((1.572, -.098, .040, .092), (1.498, -.114, .048, .098), (1.418, -.112, .040, .088), (1.346, -.099, .031, .074), (1.286, -.082, .023, .060))):
        f = lambda s: [(s * w, y + .020, z + .010), (s * w * .50, y - h * .30, z - .002), (s * w * .22, y - h * .66, z - .010), (0, y - h, z - .016)]
        out.append(lambda i=i, y=y, z=z, h=h, f=f: petal('torso' if i < 3 else 'waist', f(1), [(0, y - .004, z - .012), (0, y - h * .30, z - .018), (0, y - h * .66, z - .020), (0, y - h, z - .016)], f(-1), 31 + i, (0, y, 0), .006))
    return out
def arm_(s, n):
    x = s * SX; ar, el, pd = 'arm' + n, 'elbow' + n, 'pad' + n; at_ = lambda *v: [(x + s * a, y, z) for a, y, z in v]
    def flesh_():
        c = Clay((x - .09, WR - .04, -.09), (x + .09, SY + .08, .09), .0018).add(form(ARM, x, s), k=0); o = lambda a, y, z: (x + s * a, y, z)
        c.add(ball(o(-.002, 1.452, .022), (.027, .062, .026)), ball(o(.004, 1.462, -.024), (.029, .072, .026)), ball(o(.016, 1.318, .012), (.024, .070, .026), tilt(s * .10)), limb([o(0, EL + .012, -.026), o(.002, EL + .004, -.038), o(.004, EL + .026, -.056)], [.017, .013, .002]), k=.012)
        m = skin(c.skin().relax(1), 11 + s); y = m.v[:, 1]
        for v in ('front', 'back'): draw(m, v, [[(.010, 1.372), (-.002, 1.310), (.006, 1.200)], [(.030, 1.360), (.016, 1.290), (.012, 1.220)], [(-.024, 1.345), (-.014, 1.280), (-.010, 1.215)]], .0021, s=s, x=SX); draw(m, v, [[(.022, 1.340), (.024, 1.300), (.010, 1.226)], [(-.012, 1.345), (-.010, 1.300), (-.004, 1.238)]], .0036, True, s=s, x=SX)
        draw(m, 'out', [[(.012, 1.366), (.018, 1.300), (.006, 1.200)], [(-.012, 1.360), (-.014, 1.290), (-.004, 1.205)]], .0021, s=s); draw(m, 'out', [[(.001, 1.350), (.002, 1.290), (.000, 1.225)], [(.026, 1.340), (.028, 1.300), (.016, 1.235)], [(-.020, 1.335), (-.020, 1.290), (-.012, 1.235)]], .0034, True, s=s); draw(m, 'into', [[(.004, 1.360), (.010, 1.290), (.002, 1.200)]], .0021, s=s)
        band = smooth(y, 1.388, 1.395) * smooth(y, 1.482, 1.474); ribs(m, y / .0172 + .28 * np.cos(np.arctan2(m.v[:, 0] - x, m.v[:, 2])), band); a = smooth(y, EL - .022, EL + .026); return weigh(m, **{'arm' + n: a, 'elbow' + n: 1 - a})
    out = [flesh_]; heart = (x, 1.545, 0); P = lambda *a, **k: out.append(lambda: petal(*a, **k))
    # Pauldron: a hood that sweeps from the neck to a raised point, a long blade that falls over the arm and two shields that end in a hook, before and behind.
    P(pd, at_((-.100, 1.630, -.050), (-.030, 1.600, -.092), (.045, 1.545, -.104), (.098, 1.490, -.074), (.128, 1.432, -.030)), at_((-.096, 1.640, -.014), (-.020, 1.668, -.012), (.058, 1.656, -.010), (.118, 1.628, -.010), (.176, 1.606, -.014)), at_((-.096, 1.612, .028), (-.024, 1.584, .076), (.050, 1.530, .092), (.102, 1.478, .064), (.130, 1.424, .016)), 41, heart, .006, scoop=.03, tone=.02)
    P(pd, at_((.060, 1.560, -.060), (.090, 1.500, -.060), (.104, 1.450, -.044), (.100, 1.408, -.024), (.082, 1.352, -.004)), at_((.100, 1.560, .000), (.124, 1.500, .000), (.128, 1.450, -.002), (.114, 1.406, -.002), (.082, 1.352, -.004)), at_((.060, 1.560, .056), (.090, 1.500, .054), (.104, 1.450, .038), (.098, 1.404, .018), (.082, 1.352, -.004)), 42, heart, .005, scoop=.05, tone=-.08)
    for z_, k_, t_ in ((1, 43, .10), (-1, 44, .02)):
        q = lambda *v, z_=z_: at_(*[(a, y, z if z_ > 0 else -z * .98 - .006) for a, y, z in v])
        P(pd, q((-.092, 1.584, .056), (-.098, 1.540, .082), (-.098, 1.490, .096), (-.094, 1.440, .102), (-.092, 1.388, .100)), q((-.028, 1.610, .070), (-.034, 1.545, .108), (-.048, 1.486, .116), (-.068, 1.436, .112), (-.092, 1.388, .100)), q((.066, 1.588, .078), (.046, 1.524, .100), (.004, 1.470, .104), (-.046, 1.428, .104), (-.092, 1.388, .100)), k_, (x, 1.50, 0), .005, scoop=.04, tone=t_)
    # The blade of the biceps: it rises to a point that looks outwards.
    P(ar, at_((.030, 1.318, .002), (.026, 1.360, .030), (.022, 1.402, .040), (.030, 1.436, .032)), at_((.030, 1.318, .002), (.044, 1.362, .010), (.052, 1.402, .010), (.062, 1.424, .006)), at_((.030, 1.318, .002), (.034, 1.362, -.026), (.050, 1.410, -.030), (.100, 1.470, -.016)), 45, (x, 1.40, 0), .004, scoop=.03, tone=.06)
    # Cuff: three blades that open from the forearm. The outer one is long and covers the back of the hand.
    P(el, at_((.022, 1.262, .016), (.034, 1.205, .040), (.054, 1.140, .040), (.070, 1.080, .022), (.078, 1.020, -.004)), at_((.034, 1.262, .000), (.050, 1.205, .002), (.070, 1.140, .002), (.082, 1.080, .000), (.078, 1.020, -.004)), at_((.022, 1.262, -.018), (.034, 1.205, -.040), (.054, 1.140, -.042), (.070, 1.080, -.026), (.078, 1.020, -.004)), 46, (x, 1.20, 0), .004, scoop=.04, tone=.08)
    P(el, at_((-.028, 1.236, .012), (-.036, 1.190, .022), (-.036, 1.150, .040), (-.014, 1.104, .062)), at_((-.006, 1.246, .030), (-.006, 1.195, .042), (-.008, 1.150, .056), (-.014, 1.104, .062)), at_((.022, 1.244, .026), (.030, 1.190, .036), (.020, 1.145, .054), (-.014, 1.104, .062)), 47, (x, 1.20, 0), .004, scoop=.04)
    P(el, at_((-.028, 1.236, -.012), (-.036, 1.190, -.022), (-.036, 1.150, -.038), (-.014, 1.110, -.058)), at_((-.006, 1.246, -.028), (-.006, 1.195, -.040), (-.008, 1.150, -.052), (-.014, 1.110, -.058)), at_((.022, 1.244, -.026), (.030, 1.190, -.036), (.020, 1.145, -.050), (-.014, 1.110, -.058)), 48, (x, 1.20, 0), .004, scoop=.04)
    return out
def hand_(s, n, shut):
    """Claws of black stone with the fire in their cracks."""
    x = s * SX; o = lambda a, y, z: (x + s * a, WR + y, z); c = Clay(o(-.075 * s, -.20, -.085), o(.075 * s, .04, .095), .0017) if s > 0 else Clay((x - .075, WR - .20, -.085), (x + .075, WR + .04, .095), .0017)
    c.add(ball(o(0, .004, 0), (.023, .028, .025)), ball(o(.007, -.036, .002), (.0165, .036, .038)), ball(o(.012, -.052, .000), (.014, .020, .040)), k=.012)
    for i in range(4):
        z = .033 - i * .0215; l = (.92, 1.04, 1.0, .84)[i]
        if shut: J_ = [o(.018, -.040, z), o(.027, -.064, z), o(.016, -.092, z), o(-.010, -.094, z), o(-.024, -.074, z), o(-.018, -.052, z)]; R = [.0112, .0112, .0104, .0098, .0086, .0050]
        else: w = z * 1.28 + .004; J_ = [o(.014, -.050, z), o(.026, -.050 - .036 * l, w), o(.016, -.050 - .074 * l, w * 1.08), o(-.006, -.050 - .104 * l, w * 1.10), o(-.026, -.050 - .124 * l, w * 1.06)]; R = [.0104, .0106, .0090, .0068, .0008]
        c.add(limb(J_, R, n=22), k=.0025); c.add(ball(J_[1], (.0118, .0118, .0112)), k=.003)
    T = [o(-.004, -.012, .020), o(-.026, -.036, .034), o(-.027, -.068, .048), o(-.006, -.086, .054)] if shut else [o(-.002, -.012, .022), o(-.010, -.040, .052), o(-.020, -.074, .066), o(-.036, -.104, .064)]
    c.add(limb(T, [.0120, .0120, .0102, .0050] if shut else [.0120, .0114, .0090, .0008]), k=.004)
    m = skin(c.skin().relax(1), 61 + shut, .10); y = m.v[:, 1] - WR; return cracks(m, smooth(y, -.006, -.022) * smooth(y, -.132, -.112), 30, 5 + shut, .062).bone(('fist' if shut else 'claw') + n)
def thigh_(s): return form(THIGH, s * HX, s)
def leg_(s, n):
    x = s * HX; o = lambda a, y, z: (x + s * a, y, z); at_ = lambda *v: [(x + s * a, y, z) for a, y, z in v]
    def flesh_():
        c = Clay((x - .11, .08, -.11), (x + .11, 1.19, .11), .0019).add(thigh_(s), k=0)
        c.add(ball(o(.010, .885, .026), (.032, .170, .040), tilt(s * .05)), ball(o(-.016, .742, .022), (.024, .070, .028), tilt(s * -.16)), ball(o(.024, .740, .020), (.020, .070, .026), tilt(s * .14)), ball(o(-.014, .497, -.028), (.026, .085, .034)), ball(o(.018, .508, -.026), (.025, .080, .032)), limb([o(.006, .590, .030), o(.008, .44, .026), o(.002, .26, .020)], [.008, .010, .007]), k=.012)
        m = skin(c.skin().relax(1), 17 + s); y = m.v[:, 1]
        draw(m, 'front', [[(.016, 1.03), (.020, .88), (.004, .755), (-.012, .680)], [(.054, 1.00), (.050, .86), (.036, .745), (.030, .690)], [(-.050, .930), (-.034, .820), (-.018, .720)], [(-.008, .590), (-.016, .470), (-.010, .310), (.000, .170)], [(.028, .575), (.034, .470), (.018, .320), (.010, .210)]], .0024, s=s, x=HX)
        draw(m, 'front', [[(.036, .990), (.036, .860), (.022, .740)], [(-.010, .900), (-.012, .820), (-.010, .760)], [(.012, .575), (.012, .450), (.006, .290)], [(-.028, .540), (-.032, .470), (-.022, .370)]], .0046, True, s=s, x=HX)
        draw(m, 'out', [[(.030, 1.04), (.016, .870), (.002, .690)], [(-.040, 1.00), (-.034, .850), (-.020, .690)], [(.010, .590), (-.008, .470), (-.006, .330), (-.004, .220)], [(-.040, .560), (-.026, .420), (-.020, .300)]], .0024, s=s); draw(m, 'out', [[(.044, .980), (.040, .850), (.026, .730)], [(-.008, 1.00), (-.010, .870), (-.012, .740)], [(-.028, .550), (-.034, .480), (-.018, .360)], [(.016, .540), (.012, .440), (.008, .330)]], .0046, True, s=s)
        draw(m, 'back', [[(.012, .990), (.006, .840), (.000, .700)], [(.044, .960), (.036, .830), (.026, .700)], [(.000, .585), (.002, .470), (.004, .390)], [(-.030, .430), (-.012, .360), (-.002, .260)], [(.034, .440), (.014, .370), (.004, .280)]], .0024, s=s, x=HX); draw(m, 'back', [[(.028, .960), (.026, .830), (.016, .710)], [(-.020, .930), (-.018, .820), (-.014, .710)], [(.018, .555), (.022, .490), (.014, .410)], [(-.016, .560), (-.020, .500), (-.014, .430)]], .0046, True, s=s, x=HX)
        draw(m, 'into', [[(.010, .940), (.012, .820), (.004, .700)], [(.004, .590), (-.012, .460), (-.006, .300)]], .0024, s=s); draw(m, 'into', [[(-.014, .900), (-.012, .800), (-.010, .720)], [(-.030, .540), (-.032, .470), (-.018, .380)]], .0044, True, s=s)
        a = smooth(y, KN - .030, KN + .036); return weigh(m, **{'hip' + n: a, 'knee' + n: 1 - a})
    kn, an = 'knee' + n, 'ankle' + n; out = [flesh_]
    # The leaf over the groin: black ribs inside a red border. It follows the thigh and stays on the hip above.
    def leaf():
        body = flesh(pelvis_(), thigh_(s), ball(o(.010, .885, .026), (.034, .172, .042)), k=.016); K = [((s * .090, 1.108, 0), (-s * .62, .78, 0)), ((s * .137, 1.010, 0), (s * .92, -.39, 0)), ((s * .043, .948, 0), (-s * .88, -.47, 0)), ((0, 0, .010), (0, 0, -1)), ((s * .0, 1.158, 0), (0, 1, 0)), ((s * .003, 0, 0), (-s, 0, 0))]
        def on(m, size, seed, e, tone):
            q = m.v; skin(m, 7); edge = smooth(e, .0125, .0110); h = (q[:, 1] + .55 * (s * q[:, 0] - .08) ** 2 * 6 - .30 * (s * q[:, 0] - .08)) / .0205; ribs(m, h, 1 - edge, '#4d0a10'); m.paint('#741719', edge); m.paint('#b8483c', edge * smooth(e, .0045, .0025)); m.paint(INK, smooth(np.abs(e - .0135), .0026, .0012)); return m
        m = plate('hips', body, .0085, None, K, (), t=.0040, vox=.0021, size=.34, jag=0, bevel=.030, coat=on, ease=1, hollow=True); y = m.v[:, 1]; a = .92 * smooth(y, 1.140, 1.040); return weigh(m, hips=1 - a, **{'hip' + n: a})
    out.append(leaf)
    Q = lambda *a, **k: out.append(lambda: petal(*a, **k)); shin = (x, .62, -.01)
    # Knee: a shield that ends in a point below, with a hook that rises on the outside. Ankle: a blade upwards and its two lappets.
    Q(kn, at_((.000, .496, .046), (-.030, .560, .050), (-.046, .628, .040), (-.052, .700, .026)), at_((.000, .496, .046), (.000, .560, .064), (.000, .625, .076), (.002, .664, .074)), at_((.000, .496, .046), (.034, .566, .046), (.056, .640, .030), (.086, .738, -.004)), 71, shin, .005, scoop=.05, tone=.06)
    Q(kn, at_((.066, .372, -.018), (.040, .300, .020), (.026, .236, .038), (.000, .180, .054), (-.020, .150, .050)), at_((.066, .372, -.018), (.052, .300, .004), (.046, .236, .012), (.040, .185, .020), (.030, .146, .034)), at_((.066, .372, -.018), (.044, .300, -.026), (.036, .236, -.036), (.036, .185, -.040), (.044, .140, -.026)), 72, (x, .22, 0), .004, scoop=.05, tone=.05)
    Q(kn, at_((-.036, .262, .000), (-.034, .220, .024), (-.026, .180, .042), (-.004, .140, .056)), at_((-.036, .262, .000), (-.040, .220, .006), (-.042, .185, .014), (-.036, .152, .026)), at_((-.036, .262, .000), (-.032, .220, -.018), (-.034, .185, -.028), (-.040, .146, -.024)), 73, (x, .20, 0), .004, scoop=.04, tone=-.06)
    # Boots: narrow, black and with a long point.
    c_, d_ = math.cos(SPLAY), math.sin(SPLAY); f = lambda a, y, z: (s * (ANKLE[0] + a * c_ + z * d_), y, z * c_ - a * d_); F = lambda *v: hull([f(*w) for w in v]); two = lambda *v: [(k * a, y, z) for a, y, z in v for k in (1, -1)]
    def boot():
        lo, hi = np.min([f(a, 0, z) for a in (-.07, .07) for z in (-.10, .25)], 0), np.max([f(a, .17, z) for a in (-.07, .07) for z in (-.10, .25)], 0); c = Clay(lo, hi, .0019)
        c.add(limb([f(0, .150, -.006), f(0, .095, -.006)], [.026, .029]), F(*two((.018, .100, -.036), (.024, .055, -.058), (.012, .040, -.070), (.022, .004, -.060), (.026, .092, .014), (.032, .040, .030), (.032, .004, .040)), (0, .112, .030)), F(*two((.024, .090, .010), (.036, .044, .076), (.039, .004, .100), (.030, .004, .010)), (0, .110, .026), (0, .068, .092)), F(*two((.034, .044, .076), (.038, .004, .096), (.026, .024, .156), (.027, .002, .162)), (0, .068, .090), (0, .042, .156), (0, .016, .226), (0, .003, .225)), k=.007)
        c.add(limb([f(0, .112, .024), f(0, .070, .092), f(0, .042, .156), f(0, .014, .220)], [.009, .008, .006, .002]), k=.006)
        m = skin(c.skin().relax(1), 23, .05); q = m.v; z = (q[:, 0] * s - ANKLE[0]) * d_ + q[:, 2] * c_; m.paint(INK, .8 * smooth(q[:, 1], .012, .006)); a = smooth(z, .110, .150); return weigh(m, **{an: 1 - a, 'toe' + n: a})
    out.append(boot); return out

# ---------------------------------------------------------------- head
def head_():
    P = lambda *v: hull(v); two = lambda *v: [(k * a, y, z) for a, y, z in v for k in (1, -1)]; out = []
    def skull():
        c = Clay((-.10, 1.58, -.13), (.10, 1.84, .12), .0017).add(ball((0, 1.738, -.018), (.069, .078, .086)), ball((0, 1.690, .012), (.056, .070, .068)), k=.02); c.add(*both(lambda s: limb([(s * .060, 1.690, -.020), (s * .062, 1.735, -.050), (s * .040, 1.800, -.070)], [.012, .013, .006])), *both(lambda s: limb([(s * .052, 1.640, -.030), (s * .054, 1.690, -.060), (s * .040, 1.735, -.090)], [.010, .012, .006])), k=.006); return skin(c.skin().relax(1), 5, .06).bone('head')
    out.append(skull)
    dark = lambda sol, i: lambda: rim(skin(Clay(np.min([v.lo for v in sol], 0), np.max([v.hi for v in sol], 0), .0011).add(*sol, k=0).skin().relax(1), 50 + i, .10)).bone('head')
    # Muzzle in three plates, cheeks and jaw. No eyes: the V covers where they would be.
    out.append(dark([P(*two((.013, 1.700, .086), (.019, 1.664, .092), (.012, 1.640, .092)), (0, 1.700, .098), (0, 1.660, .106), (0, 1.636, .099), (0, 1.67, .05))], 0))
    out.append(dark([P(*two((.012, 1.634, .091), (.020, 1.630, .080), (.015, 1.598, .068), (.008, 1.592, .074)), (0, 1.634, .097), (0, 1.594, .078), (0, 1.62, .04))], 1))
    for s in (1, -1):
        S_ = lambda *v, s=s: P(*[(s * a, y, z) for a, y, z in v])
        out.append(dark([S_((.022, 1.690, .086), (.024, 1.654, .086), (.052, 1.662, .054), (.060, 1.704, .046), (.040, 1.720, .076), (.048, 1.690, .070), (.030, 1.69, .030))], 2)); out.append(dark([S_((.022, 1.648, .083), (.022, 1.606, .068), (.050, 1.630, .026), (.060, 1.664, .000), (.053, 1.656, .046), (.044, 1.630, .056), (.030, 1.64, .010))], 3))
        out.append(dark([S_((.062, 1.708, .040), (.058, 1.668, .004), (.054, 1.640, -.018), (.066, 1.700, -.024), (.070, 1.730, -.008), (.072, 1.712, .010), (.040, 1.69, .0))], 4))
    return out + crest()
def rim(m):
    b = m.bumps(3); q = np.quantile(b, [.80, .90]); return m.paint('#6b6677', .9 * smooth(b, *q) * smooth(m.n[:, 1] + .5 * m.n[:, 2], .1, .4))
def crest():
    """The V: gold on the brow, then orange, red and almost black at the points."""
    def blade_(s):
        path = spline([(s * .004, 1.660, .114), (s * .043, 1.728, .098), (s * .080, 1.806, .064), (s * .140, 1.945, .012), (s * .258, 2.145, -.052)], 90); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = np.linspace(0, 1, 90); W = np.interp(t, [0, .10, .24, .36, .40, .70, .92, 1], [.014, .027, .031, .028, .0235, .0185, .0110, .0004]); H_ = np.interp(t, [0, .3, 1], [.0100, .0085, .0006]); rows = []
        for p, d, w, h in zip(path, T, W, H_): a = np.cross(A(0, .10, 1), d); a /= np.linalg.norm(a); b_ = np.cross(d, a); rows.append([p + a * w, p + a * w * .40 + b_ * h, p - a * w * .15 + b_ * h * 1.15, p - a * w, p - a * w * .2 - b_ * h, p + a * w * .4 - b_ * h])
        return loft(rows, 6), t
    out = []
    for s in (1, -1):
        def one(s=s):
            m, t = blade_(s); k = np.repeat(t, len(m.v) // len(t)); wob = k + .030 * noise(m.v, 26, 3) + .012 * noise(m.v, 90, 4); m.ramp(.38 + .55 * (m.n @ A(s * -.55, .35, .45)), ['#4a3010', '#7d5a1c', '#b08a34', '#dcbc62']); b = m.bumps(3)
            fire = smooth(wob, .455, .470); ember(m, .60 - .82 * (wob - .46), fire); m.finish(glow=.62, mask=fire); m.paint('#3a0508', smooth(wob, .90, .95)); m.finish(glow=.08, mask=smooth(wob, .90, .95)); m.paint(INK, .9 * smooth(np.abs(wob - .388), .010, .005)); m.paint('#fff2bd', .7 * smooth(b, .0003, .0008) * (1 - fire)); return m.finish(rough=.28, metal=.35, mask=1 - fire).bone('head')
        out.append(one)
        # The two steps of the gold beside the temple.
        out.append(lambda s=s: gold([hull([(s * a, y, z) for a, y, z in ((.058, 1.722, .092), (.088, 1.800, .060), (.104, 1.838, .036), (.082, 1.772, .058), (.068, 1.735, .066), (.074, 1.768, .088), (.066, 1.77, .066))])]))
    out.append(lambda: gold([hull([(0, 1.628, .117), (0, 1.690, .121), (0, 1.660, .127), (.021, 1.694, .108), (-.021, 1.694, .108), (.012, 1.660, .110), (-.012, 1.660, .110), (0, 1.67, .098)])])); return out
def gold(solids):
    m = Clay(np.min([v.lo for v in solids], 0), np.max([v.hi for v in solids], 0), .0009).add(*solids, k=0).skin().relax(1); q = np.sign(m.v[:, 0] + 1e-6); m.ramp(.48 + .5 * (m.n @ A(0, .55, .45)) - .2 * m.n[:, 0] * q, ['#4a3010', '#7d5a1c', '#b08a34', '#dcbc62']); m.paint('#fff2bd', .7 * smooth(m.bumps(3), .0002, .0006)); return m.finish(rough=.28, metal=.35).bone('head')

def build(m):
    """The girth of the picture. Everything grows round its own bone, plates and drawn lines included, so the height and the head stay the same.
    On the picture the thigh measures 14 cm, the calf 12, the arm 11 and the forearm 10."""
    k = ''.join(m.w); y = m.v[:, 1].copy(); s = 1 if 'L' in k else -1
    if 'head' in k and len(m.w) == 1: return m
    if any(b in k for b in ('arm', 'elbow', 'claw', 'fist')): axis = s * SX; g = np.interp(y, [WR - .16, WR - .05, WR, WR + .05, EL - .05, EL, EL + .06, SY - .08, SY], [1.10, 1.12, 1.18, 1.27, 1.36, 1.26, 1.32, 1.28, 1.16]); gx = gz = g
    elif 'pad' in k: axis = s * SX; gx = gz = 1.10
    elif any(b in k for b in ('hipL', 'hipR', 'knee', 'ankle', 'toe')): axis = s * HX; g = np.interp(y, [0, .10, .22, .48, KN, .72, .90, 1.05, 1.17], [1.05, 1.10, 1.18, 1.27, 1.18, 1.20, 1.21, 1.15, 1.10]); gx = gz = g
    else: axis = 0; gx = np.interp(y, [1.0, 1.10, 1.235, 1.34, 1.46, 1.56, 1.62, 1.67], [1.09, 1.10, 1.19, 1.21, 1.19, 1.16, 1.14, 1.04]); gz = np.interp(y, [1.0, 1.10, 1.235, 1.34, 1.46, 1.58, 1.67], [1.09, 1.11, 1.19, 1.20, 1.18, 1.10, 1.02])
    m.v[:, 0] = axis + (m.v[:, 0] - axis) * gx; m.v[:, 2] = m.v[:, 2] * gz; m._n = None; return m
def stretch(m):
    m = build(m)
    if any(b in k for k in m.w for b in ('arm', 'elbow', 'claw', 'fist')): m.v[:, 1] = np.where(m.v[:, 1] < WR, WRIST + (m.v[:, 1] - WR) * 1.10, np.interp(m.v[:, 1], [WR, EL, SY, 9], [WRIST, ELBOW, SY, 9])); m._n = None
    if any('pad' in k for k in m.w): c = A(np.sign(m.v[:, 0].mean()) * SX, SY - .01, 0); m.v = c + (m.v - c) * A(.86, .92, .94)
    return m
def lay(m):
    """From standing with the arms down to the rest pose of the warriors."""
    v = m.v.copy(); k = ''.join(m.w); s = 1 if 'L' in k else -1
    if set(m.w) == {'head'}: v = (v + A(0, 0, SKULL[2] + .016) - A(SKULL)) / SHRINK + A(SKULL)
    elif any(b in k for b in ('arm', 'elbow', 'claw', 'fist')): a, b = v[:, 0] - s * SX, v[:, 1] - SY; v = np.stack([s * SX - s * b, SY + s * a + (ASIDE if 'fist' in k else 0), v[:, 2] - .051], 1)
    elif 'pad' in k: v[:, 2] -= .051
    elif any(b in k for b in ('knee', 'ankle', 'toe')): v[:, 2] += np.interp(v[:, 1], [AN, KN, HY], [-.029, .015, 0])
    else: v[:, 2] += np.interp(v[:, 1], [1.12, 1.172, 1.264, 1.371, 1.493, 1.631], [.005, .010, -.002, -.017, -.033, -.052])
    o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o

def pose(flat):
    """The stance of the picture, to compare both."""
    J_ = {'hips': (0, 1.12, 0), 'waist': (0, 1.25, 0), 'torso': (0, 1.38, 0), 'head': (0, 1.62, -.016)}; up = {'waist': 'hips', 'torso': 'waist', 'head': 'torso'}; R = {'hips': turn(0, .10, -.05), 'waist': turn(.02, .04, .04), 'torso': turn(-.02, .04, .05), 'head': turn(.10, -.05, -.05)}
    for s, n in ((1, 'L'), (-1, 'R')):
        J_.update({'pad' + n: (s * SX, SY, 0), 'arm' + n: (s * SX, SY, 0), 'elbow' + n: (s * SX, ELBOW, 0), 'claw' + n: (s * SX, WRIST, 0), 'fist' + n: (s * SX, WRIST, 0), 'hip' + n: (s * HX, HY, 0), 'knee' + n: (s * HX, KN, 0), 'ankle' + n: (s * HX, AN, 0), 'toe' + n: (s * HX, .02, .12)}); up.update({'pad' + n: 'torso', 'arm' + n: 'torso', 'elbow' + n: 'arm' + n, 'claw' + n: 'elbow' + n, 'fist' + n: 'elbow' + n, 'hip' + n: 'hips', 'knee' + n: 'hip' + n, 'ankle' + n: 'knee' + n, 'toe' + n: 'ankle' + n})
        R.update({'pad' + n: turn(0, 0, s * .16), 'arm' + n: turn(.10, 0, s * .40), 'elbow' + n: turn(-.35, 0, s * -.16), 'claw' + n: turn(0, 0, 0), 'hip' + n: turn(-.06, s * .22, s * (.16 if s > 0 else .06)), 'knee' + n: turn(.12, 0, 0), 'ankle' + n: turn(-.05, 0, s * -.06)})
    W = {}
    def world(k):
        if k not in W: r = R.get(k, np.eye(3)); j = A(J_[k]); W[k] = (r, j - r @ j) if k not in up else (world(up[k])[0] @ r, world(up[k])[0] @ (j - r @ j) + world(up[k])[1])
        return W[k]
    for m in flat:
        tot = np.maximum(sum(m.w.values()), 1e-6); v, nn = np.zeros_like(m.v), np.zeros_like(m.v); n0 = m.n
        for k, w in m.w.items(): r, d = world(k); w = (w / tot)[:, None]; v += w * (m.v @ r.T.astype(np.float32) + d.astype(np.float32)); nn += w * (n0 @ r.T.astype(np.float32))
        m.v, m._n = v.astype(np.float32), (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-6)).astype(np.float32)
    return flat
def sheet(path, m, views, centre, span, size):
    """Drawn with the flat light and the line of ink that he has in the game."""
    from mathutils import Matrix
    scene = reset(); scene.cycles.device = 'CPU'; n = len(views); c = A(centre); ink = m.v + m.n * .0034
    def emit(name, key):
        a = bpy.data.materials.new(name); a.use_nodes = True; a.cycles.emission_sampling = 'NONE'; t = a.node_tree; t.nodes.clear(); at__ = t.nodes.new('ShaderNodeAttribute'); at__.attribute_name = key; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(at__.outputs['Color'], e.inputs[0])
        if name == 'ink': g = t.nodes.new('ShaderNodeNewGeometry'); x = t.nodes.new('ShaderNodeMixShader'); q = t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(q.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
        else: t.links.new(e.outputs[0], o.inputs[0])
        return a
    cel_, line = emit('cel', 'rgb'), emit('ink', 'rgb')
    for i, (yaw, pitch) in enumerate(views):
        R = turn(pitch) @ turn(0, -yaw); N = m.n @ R.T; key = N @ A(-.55, .62, .56); lit = smooth(key, .30, .33); deep = smooth(key, -.30, -.34); gleam = smooth(key, .86, .88); g = m.orm[:, :1]; col = m.rgb * (.42 + .80 * lit - .16 * deep)[:, None] + (gleam * .035)[:, None] * (m.rgb * 6 + .4); col = lerp(col, m.rgb * 1.15, np.clip(g * 1.6, 0, 1))
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = A((i - (n - 1) / 2) * span, 0, 0) - R @ c
        for v, cc, mat in ((m.v, col, cel_), (ink, np.full_like(m.v, .004), line)): o = to_blender('o', v, m.q, dict(rgb=np.clip(cc, 0, 1))); o.data.materials.append(mat); o.matrix_world = Matrix(M.tolist())
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(n * span, span * size[0] / size[1]); cam.location = (0, 0, 20); scene.camera = cam
    scene.world = bpy.data.worlds.new('w'); scene.world.use_nodes = True; scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.8, .8, .8, 1)
    r = scene.render; r.resolution_x, r.resolution_y = size; r.image_settings.file_format = 'PNG'; scene.cycles.samples = 12; scene.cycles.use_denoising = False; scene.cycles.transparent_max_bounces = 24; scene.view_settings.view_transform = 'Standard'; r.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; view = os.environ.get('LOOK'); clock = time.time(); parts = [trunk, *spine(), *head_()]
    for s_, n_ in ((1, 'L'), (-1, 'R')): parts += arm_(s_, n_) + leg_(s_, n_) + [lambda s=s_, n=n_: hand_(s, n, False), lambda s=s_, n=n_: hand_(s, n, True)]
    flat = [stretch(m) for m in crew(*parts)]; print('PANEL kaen', len(flat), sum(len(m.v) for m in flat), round(time.time() - clock), flush=True)
    if view:
        some = [m for m in flat if not any(k.startswith('fist') for k in m.w)]
        some = pose(some)
        if os.environ.get('NEAR'): sheet(f'{view}/near.png', join(*[m for m in some if m.v[:, 1].max() > 1.42]), ((-.12, .02), (.60, .08), (1.57, .05), (3.14, .10)), (0, 1.70, 0), .92, (2000, 600))
        else: sheet(f'{view}/body.png', join(*some), ((-.12, .02), (.65, .06), (1.57, .04), (3.14, .06)), (0, 1.07, 0), 1.02, (1900, 1050))
    else: cast(out, 'kaen', join(*[lay(m) for m in flat]), {k: at(*v) for k, v in REST.items()}, tris=46000, size=int(os.environ.get('PAGE', 2048)), reach=.006, dark=.12, apart=True, flat=1.38, shade=True)
    print('TRIANGLES done', round(time.time() - clock), flush=True)
