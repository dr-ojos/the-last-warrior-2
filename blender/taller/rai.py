"""Sculpts the whole harness of Rai after the user's picture: ivory steel with gold rims and engraved gold, a visored helmet with a sharp keel,
two great shoulders with scrolls, mail between the plates and a tall kite shield folded along its middle.

  sh tools/blender/build.sh rai                      bakes it, about four minutes
  LOOK=<folder> DRAFT=1.6 ...                        only draws the clay there: one.png in the stance of the picture, body.png and near.png
  PICK="casco escudo" with LOOK                      only those groups

It stands with the arms down on the joints of the warriors (REST, the same as in guardian.py), so nothing is stretched in the game, and
src/rai-garb.ts turns the arms to their rest pose. The plume, the cloth and the fingers are made by the game. In the picture a helmet is 105 pixels tall
and here .247 m: 425 pixels are a metre. The harness is of one metal and the same at both sides: what looks grey or larger in the picture is shade and perspective. In the third page red tells what an armour of the shop may dye: .5 on the plates and 1 on the red cloth.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enemigo_kit as ek, shiden
from enemigo_kit import *
from shiden import badge, outline, inside, on, spike, hold
from guardia import weigh
from guardian_boots import SPLAY, ANKLE, TOE
from iron import far, curve, twin

LOOK = os.environ.get('LOOK'); rng = np.random.default_rng
SX, SY, EL, WR, HX, HY, KN, AN = .1862, 1.5765, 1.3697, 1.1547, .0875, 1.1208, .6298, .128
SHIELD, SWORD = (1.6, 1.0, 0), (-1.6, 1.0, 0)
STAND = dict(hips=(0, 1.172, 0), waist=(0, 1.371, 0), torso=(0, 1.493, 0), head=(0, 1.663, 0), escudo=SHIELD, espada=SWORD, plume=(0, 1.86, -.02), cape=(0, 1.55, -.10))
for s_, n_ in ((1, 'L'), (-1, 'R')): STAND.update({'arm' + n_: (s_ * SX, SY, 0), 'elbow' + n_: (s_ * SX, EL, 0), 'hand' + n_: (s_ * SX, WR, 0), 'hip' + n_: (s_ * HX, HY, 0), 'knee' + n_: (s_ * HX, KN, 0), 'ankle' + n_: (s_ * HX, AN, 0), 'toe' + n_: (s_ * TOE[0], TOE[1], TOE[2])})
GOLD_, DEEP_, INK = '#cda25a', '#3a2210', '#0c0807'

# ---------------------------------------------------------------- the engraving: scrolls that repeat, drawn once
def _tile(n=360):
    """Distance to a net of scrolls, positive inside their stroke, in shares of the tile. It repeats in both directions."""
    g = (np.arange(n) + .5) / n; X, Y = np.meshgrid(g, g, indexing='ij'); P = np.stack([X.ravel(), Y.ravel()], 1); best = np.full(len(P), -9., np.float32); lines = []
    for cx, cy, h, a0 in ((.25, .25, 1, 0), (.75, .25, -1, np.pi), (.25, .75, -1, 0), (.75, .75, 1, np.pi)):
        t = np.linspace(0, 1, 30); a = a0 + h * t * 7.6; r = .200 * (1 - t) ** .80 + .026; lines.append((np.stack([cx + np.cos(a) * r, cy + np.sin(a) * r], 1), .040, .022)); lines.append((np.array([[cx, cy], [cx + .001, cy]]), .050, .050))
        for k, l in ((.10, .170), (.27, .160), (.44, .120)):                                      # leaves that leave the scroll outwards
            b = a0 + h * k * 7.6; q = .200 * (1 - k) ** .80 + .026; u = np.linspace(0, 1, 9); c = b + h * u * .80; w = q + l * u ** .7 * .9; lines.append((np.stack([cx + np.cos(c) * w, cy + np.sin(c) * w], 1), .050, .003))
        lines.append((np.array([[cx + .223 * math.cos(a0), cy], [cx + .30 * math.cos(a0), cy]]), .030, .030))
    for l, w0, w1 in lines:
        w = np.linspace(w0, w1, len(l))
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                q = l + A(ox, oy)
                if q[:, 0].max() < -.1 or q[:, 0].min() > 1.1 or q[:, 1].max() < -.1 or q[:, 1].min() > 1.1: continue
                for i in range(len(q) - 1): e = q[i + 1] - q[i]; d = P - q[i]; k = np.clip((d @ e) / max(float(e @ e), 1e-12), 0, 1); best = np.maximum(best, lerp(w[i], w[i + 1], k) - np.linalg.norm(d - k[:, None] * e, axis=1))
    return best.reshape(n, n).astype(np.float32)
TILE = _tile()
def scroll(x, y, size):
    n = len(TILE); u, v = (np.asarray(x) / size % 1) * n - .5, (np.asarray(y) / size % 1) * n - .5; i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = u - i, v - j; T = lambda a, b: TILE[a % n, b % n]
    return (T(i, j) * (1 - f) * (1 - g) + T(i + 1, j) * f * (1 - g) + T(i, j + 1) * (1 - f) * g + T(i + 1, j + 1) * f * g) * size

# ---------------------------------------------------------------- paints
KEY = unit(A(-.50, .64, .58))
def metal_(stops, tone0=.52, rough=.36, metal=.55, hatch=.40, stain='#5a3d24', wear=1.0):
    """Steel of an engraving: broad tones, pen strokes that follow the shade, scratches, pits and grime in the hollows."""
    def f(m, seed=0, tone=0.0):
        v = m.v; big = fbm(v, (11, 6, 11), 4, seed); key = m.n @ KEY; ramp(m, tone0 + tone + .15 * big + .14 * key, stops); b = m.bumps(7)
        line = noise(v, (175, 7, 175), seed + 1); shade = smooth(key, .45, -.35) * .8 + .2; m.paint(stain, hatch * shade * smooth(np.abs(line), .10, .02)); m.push(-.00022 * smooth(np.abs(line), .10, .02) * shade)
        m.paint(stain, .42 * wear * smooth(fbm(v, (30, 9, 30), 4, seed + 5), .12, .60) * (.35 + .65 * smooth(key, .5, -.3))); fine_ = noise(v, (420, 15, 420), seed + 11); m.paint(stain, hatch * .75 * smooth(key, .55, -.25) * smooth(np.abs(fine_), .16, .03)); m.paint(INK, .75 * smooth(-b, .0005, .0026)); m.rgb *= (1 + .35 * smooth(b, .0006, .0028))[:, None]; m.push(.0005 * noise(v, 38, seed + 6))
        q = v @ turn(.5, .3, .8).astype(np.float32); s = smooth(np.abs(noise(q, (120, 9, 120), seed + 4)), .030, .005) * smooth(noise(v, 15, seed + 5), .10, .30); m.push(-.0003 * s); m.paint(stain, .35 * wear * s); pit = smooth(noise(v, 200, seed + 7), .58, .74) * smooth(noise(v, 14, seed + 8), .05, .4); m.push(-.0004 * pit); m.paint(INK, .5 * pit)
        return m.finish(rough=np.clip(rough + .22 * fbm(v, 42, 3, seed + 8) + .2 * pit, .16, .9), metal=metal)
    return f
IVORY = metal_(['#2f2623', '#66584c', '#a19079', '#cfc0a6', '#efe5d0'], .60, hatch=.62); PALE = metal_(['#3b302b', '#776858', '#b3a28a', '#ddd0b8', '#f6eedc'], .64, hatch=.55, wear=.8)
GOLD = metal_(['#1e1009', '#4a2f1a', '#86612f', '#bf9552', '#ecd49a'], .55, .32, 1.0, .40, '#2a170c'); BRONZE = metal_(['#0f0907', '#281a15', '#4f3827', '#80603c', '#c09d66'], .46, .36, .95, .35, '#1c100a')
def mail(m, seed=0, tone=0.0):
    """Small rings between the plates."""
    v = m.v; c = v[:, 1] / .0098; f = c - np.floor(c); x0 = np.sign(v[:, 0].mean()) * (HX if v[:, 1].max() < 1.13 else SX) if abs(v[:, 0].mean()) > .05 else 0; a = np.arctan2(v[:, 2], v[:, 0] - x0) * (7.6 if x0 else 15) + .5 * (np.floor(c) % 2); g = a - np.floor(a); r = np.hypot((f - .5) * 1.05, g - .5); k = smooth(np.abs(r - .36), .17, .05); m.push(.0015 * k); ramp(m, .22 + tone + .50 * k + .14 * noise(v, 30, seed) + .10 * m.n[:, 1], ['#080709', '#19171a', '#3b373a', '#7b7371']); return m.finish(rough=.5, metal=.7)
def quilt(m, seed=0, tone=0.0):
    """Dark padding with its stitches and its folds."""
    v = m.v; b = m.bumps(9); ramp(m, .40 + tone + 60 * np.clip(b, -.004, .004) + .16 * fbm(v, (26, 9, 26), 4, seed) + .10 * m.n[:, 1], ['#070608', '#151317', '#29252b', '#4a434a']); m.paint('#030203', .7 * smooth(-b, .0010, .0036)); return m.finish(rough=np.clip(.74 + .2 * fbm(v, 40, 3, seed + 3), .5, .95), metal=.05)
def leather(m, seed=0, tone=0.0):
    v = m.v; b = m.bumps(7); ramp(m, .45 + tone + .2 * fbm(v, (22, 10, 22), 4, seed) + .12 * m.n[:, 1], ['#160c08', '#33201a', '#5a3a2a', '#8a6144']); m.paint(INK, .7 * smooth(-b, .0006, .0026)); return m.finish(rough=np.clip(.62 + .2 * fbm(v, 40, 3, seed + 3), .4, .95), metal=.05)
def red_(m, seed=0, tone=0.0):
    v = m.v; line = noise(v, (150, 6, 150), seed + 1); ramp(m, .52 + tone + .22 * fbm(v, (14, 5, 14), 4, seed) + .16 * (m.n @ KEY), ['#2c060c', '#6d0f18', '#ad1c22', '#d33a30']); m.paint('#2a0509', .45 * smooth(np.abs(line), .11, .02)); return m.finish(rough=.82, metal=0)
def gild(m, on_=1.0):
    """The same place in worn gold."""
    k = Mesh(m.v, m.q); k._n = m.n; GOLD(k, 77); on_ = np.broadcast_to(np.asarray(on_, np.float32), (len(m.v),)); m.rgb = lerp(m.rgb, k.rgb, on_[:, None]).astype(np.float32); return m.finish(rough=.32, metal=1, mask=on_)
def roll(m, e, w, edge=None):
    """The border of a plate: a rolled rim of gold with a line of ink inside, or only a pale worn edge."""
    if not w: return m
    if not edge: m.rgb = lerp(m.rgb, np.clip(m.rgb * 1.8 + .03, 0, 1), (.7 * smooth(np.abs(e - .0014), .0017, .0005))[:, None]).astype(np.float32); return m.paint(INK, .6 * smooth(np.abs(e - min(w, .0050)), .0013, .0004))
    k = np.clip(e / w, 0, 1); on_ = smooth(e, w + .0005, w - .0005); m.push(.0030 * np.maximum(np.sin(np.pi * k), 0) ** .7 * on_); gild(m, on_); m.rgb *= (1 + .30 * on_ * (np.sin(np.pi * k) - .45))[:, None]; m.paint('#6a4520', .5 * on_ * smooth(noise(m.v, 60, 3), .2, .5)); return m.paint(INK, .9 * smooth(np.abs(e - w - .0010), .0017, .0005))
shiden.rim = roll
def engrave(m, x, y, on_, size=.052, ground=.86, high=.0015):
    """Scrolls of gold in relief over a dark ground, where `on_` is 1."""
    d = scroll(x, y, size); on_ = np.asarray(on_, np.float32); k = smooth(d, -.0004, .0007) * on_; m.push(-.0008 * on_ + high * k + .0007 * np.clip(d / .0015, 0, 1) * on_); gild(m, on_); m.paint('#5b3a19', ground * on_ * (1 - k)); m.paint(INK, .62 * on_ * smooth(np.abs(d + .0006), .0009, .0003)); m.rgb *= (1 + .38 * k)[:, None]; return m
def band(m, y, y0, y1, on_=1.0):
    """A field between two lines, with a bead of gold on each. Returns where the engraving goes."""
    on_ = np.asarray(on_, np.float32)
    for q in (y0, y1): d = np.abs(y - q); m.push(.0020 * smooth(d, .0032, .0010) * on_); gild(m, smooth(d, .0034, .0026) * on_); m.paint(INK, .85 * on_ * smooth(np.abs(d - .0042), .0012, .0004))
    return smooth(y, y0 + .0040, y0 + .0052) * smooth(y, y1 - .0040, y1 - .0052) * on_

# ---------------------------------------------------------------- tools
def plate(bone, sec, a, top, bot, lift=.008, seed=0, coat=IVORY, edge=GOLD_, trim=.0065, scr=None, seams=(), **k):
    """A plate with a rolled rim. `scr` = (from, to, size) engraves a band, in metres from its lower border, or 'all'; `seams` are ink lines given on the plate."""
    k = {**dict(th=.0055, step=.0021, sides='tb', shade_=False), **k}; more = k.pop('after', None)
    def after(m):
        u, v = m.uv.T; X, Y = (u - .5) * m.size[0], (1 - v) * m.size[1]; round_ = abs(a[1] - a[0]) > 300
        low = m.bumps(26) / .0040; veil = lerp(.42, 1, smooth(v * m.size[1], .0, min(.040, m.size[1] * .5))) * (1 if round_ else lerp(1, .55, smooth(np.abs(u - .5) * 2, .55, 1.0))) * lerp(1, .74, smooth(v, .60, 1.0) if m.size[1] > .10 else 0) * (1 - .45 * smooth(-low, .1, 1.0)); m.rgb *= np.where(m.face, veil, .5)[:, None]
        if scr == 'all': engrave(m, np.abs(X), Y, m.face, .070)
        elif scr: engrave(m, np.abs(X), Y, band(m, Y, scr[0], scr[1], m.face), scr[2])
        if len(seams): f = np.where(m.face, far(m.uv * A(m.size), [np.asarray(l) * A(m.size) for l in seams]), 9); m.push(-.0011 * smooth(f, .0022, .0004)); m.paint('#4a3222', .85 * smooth(f, .0018, .0006)); m.rgb *= (1 + .25 * smooth(np.abs(f - .0030), .0016, .0004))[:, None]
        if more: more(m)
    return lambda: ek.shiden.lame(bone, sec, a, top, bot, lift, trim=trim, edge=edge, coat=coat, seed=seed, after=after, **k)
def thorn(bone, base, way, l, w, seed=0, bow=(0, 0, 0), coat=BRONZE, face=(0, .3, 1), flat_=.55, n=30):
    p, d = A(base), unit(way); q = [p - d * l * .14, p + d * l * .30 + A(bow) * l * .5, p + d * l * .66 + A(bow) * l * .5, p + d * l]; return lambda: spike(bone, [tuple(map(float, x)) for x in q], [w, w * .86, w * .46, .0004], [w * flat_, w * flat_ * .8, w * flat_ * .42, .0004], face, coat, seed, n=n)
def boss(bone, c, way, r, seed=0, coat=GOLD, vox=.0011, knob=.30):
    """A round boss: rings, a scroll that turns round and a knob."""
    R = aim(unit(way)) if False else None; z = unit(way); x = unit(np.cross(A(0, 1, 0), z)); y = np.cross(z, x); c = A(c)
    def f():
        P = outline([(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(0, 2 * np.pi, 40, endpoint=False)]); hold_ = {}
        def paint(m, e):
            q = m.flat[:, :2]; d = np.hypot(q[:, 0], q[:, 1]) / r; a = np.arctan2(q[:, 1], q[:, 0]); up = smooth(m.flat[:, 2], -.001, .001); ring_ = np.maximum(smooth(np.abs(d - .90), .10, .03), smooth(np.abs(d - knob - .10), .07, .02)) * up; m.push(.0034 * ring_ + .006 * np.sqrt(np.clip(1 - (d / knob) ** 2, 0, 1)) * up)
            turn_ = np.abs(((a / (2 * np.pi) * 6 + d * 1.5) % 1) - .5) * 2; leaf = smooth(turn_, .55, .30) * smooth(d, knob + .16, knob + .24) * smooth(d, .82, .74) * up; m.push(.0022 * leaf); m.paint(DEEP_, .8 * up * smooth(d, .84, .78) * smooth(d, knob + .1, knob + .18) * (1 - leaf)); m.paint(INK, .7 * up * smooth(np.abs(d - .80), .035, .01))
        return badge(bone, P, lambda u, v, h: c + u[..., None] * x + v[..., None] * y + h[..., None] * z, r * .30, .9, 0, coat, seed, 0, vox=vox, foot=.004, lip=.001, after=paint)
    return f
def rivets(bone, spots, r=.0042, coat=GOLD, seed=0):
    def f(): return join(*[coat(Clay(A(p) - r * 1.6, A(p) + r * 1.6, r * .22).add(ball(tuple(p), (r, r, r)), k=0).skin(), seed + i) for i, p in enumerate(spots)])
    def g(): m = f(); m.w = {}; return hold(m, bone)
    return g
def strap_(bone, pts, w, coat=leather, th=.0032, seed=0, face=(0, 0, 1)): return lambda: spike(bone, [tuple(map(float, p)) for p in pts], [w] * 4, [th] * 4, face, coat, seed, n=60)
both = [1, -1]
import clay; DRAFT_ = clay.DRAFT

# ---------------------------------------------------------------- the helmet
def helm():
    HR = [(1.874, .0008, .0008, .0008, .0008), (1.868, .021, .021, .024, .026), (1.853, .043, .043, .050, .054), (1.830, .0600, .0600, .072, .077), (1.800, .0705, .0705, .086, .090), (1.770, .0745, .0745, .092, .092), (1.740, .0745, .0745, .094, .088), (1.710, .0710, .0710, .094, .078), (1.680, .0630, .0630, .092, .066), (1.655, .0500, .0500, .086, .056), (1.636, .034, .034, .076, .046)]; H = Sec(HR, 0, 1, 2.15); HS = {s: Sec(HR, 0, s, 2.15) for s in both}; keel = lambda k, w=.50: (lambda u, v: k * np.clip(1 - np.abs(u - .5) / w, 0, 1) ** 1.25); out = []
    def bowl():
        """The skull, with a crest that runs back from the brow and gold scrolls in its two halves."""
        m = ek.shiden.lame('head', H, (-180, 180), 1.8735, twin([(0, 1.700), (.20, 1.716), (.32, 1.768), (.40, 1.785), (.5, 1.800)]), lambda u, v: .001 + .004 * np.exp(-(np.minimum(np.abs(u - .5), .5 - np.abs(u - .5)) * .42 / .012) ** 2) * smooth(v, .04, .2), th=.005, trim=0, coat=IVORY, seed=1, step=.0014, shade_=False, keel=[(float(q), 0, 1) for q in np.linspace(0, 1, int(330 / DRAFT_))]); x, y, z = m.v.T; a = np.arctan2(x, z); X = np.abs(a) * .075; f = m.face
        edge = np.where(z > -.03, far(np.stack([np.abs(x), y], 1), [curve([(.004, 1.868), (.020, 1.846), (.050, 1.812), (.0745, 1.788)]), curve([(.003, 1.862), (.004, 1.830), (.006, 1.806)])]), 9); field = f * smooth(X, .0075, .0095) * smooth(z, -.045, -.030) * smooth(y, 1.872, 1.862); engrave(m, np.abs(a) * .068, m.uv[:, 1] * m.size[1], field, .078, .80); m.push(.0016 * smooth(edge, .0036, .0010) * f * (X > .009)); m.paint(INK, .75 * f * smooth(np.abs(z + .038), .0018, .0005)); ridge = smooth(X, .0070, .0050) * f; gild(m, ridge); m.paint(INK, .85 * f * smooth(np.abs(X - .0080), .0012, .0004)); back = f * smooth(z, -.036, -.044); r = np.abs(((y - 1.70) / .030) % 1 - .5) * .030; m.push(.0012 * back * smooth(r, .004, .001)); return hold(m, 'head')
    out.append(bowl)
    # The brow: two slabs that meet in a sharp gable and come down to the sides, over the slit of the eyes.
    out.append(plate('head', H, (-78, 78), twin([(0, 1.775), (.22, 1.797), (.36, 1.812), (.5, 1.836)]), twin([(0, 1.750), (.16, 1.758), (.32, 1.757), (.43, 1.745), (.5, 1.735)]), lambda u, v: .0065 + (.011 + .010 * v) * np.clip(1 - np.abs(u - .5) / .42, 0, 1), 5, PALE, trim=.0032, step=.0013, th=.006, keel=[(.5, .008, .10)], sides='tb', seams=[[(.5, .02), (.33, .52), (.10, .30)], [(.5, .02), (.67, .52), (.90, .30)]]))
    # The slit: darkness, with the lower lip that follows it.
    dark = lambda m, seed=0, tone=0.0: (m.paint('#020203'), m.finish(rough=.95, metal=0))[1]
    out.append(plate('head', H, (-84, 84), 1.780, 1.700, -.004, 6, dark, None, 0, step=.003))
    def visor():
        """The visor, folded along a keel that ends in the chin, with its breaths cut at both sides."""
        m = ek.shiden.lame('head', H, (-86, 86), twin([(0, 1.752), (.16, 1.748), (.32, 1.744), (.43, 1.732), (.5, 1.7195)]), twin([(0, 1.690), (.12, 1.672), (.26, 1.660), (.40, 1.634), (.5, 1.612)]), lambda u, v: .004 + (.013 + .012 * np.sin(np.pi * np.clip(v * .95, 0, 1))) * np.clip(1 - np.abs(u - .5) / .46, 0, 1), th=.006, trim=.0036, edge=GOLD_, sides='tb', coat=PALE, seed=7, step=.00105, keel=[(.5, .0095, .16)], shade_=False); u, v = m.uv.T; X, V = (u - .5) * m.size[0], v; f = m.face; ax = np.abs(X); hole = np.zeros(len(u), np.float32)
        for i in range(6): c = .0165 + .0098 * i; t0, t1 = .235 + .010 * i, .690 - .038 * i; w = np.maximum(np.abs(ax - c - .004 * (V - .4)) - .0023, np.maximum(t0 - V, V - t1) * m.size[1]); hole = np.maximum(hole, smooth(w, .0010, -.0006)); m.push(.0012 * f * smooth(np.abs(w - .0014), .0012, .0003))
        m.push(-.0050 * hole * f); m.paint('#020203', hole * f); m.finish(rough=.95, metal=0, mask=hole * f); k = smooth(ax, .0062, .0050) * f; gild(m, .55 * k); d = np.abs(ax - .0815) + 9 * (1 - f); m.push(.0016 * smooth(d, .003, .001)); m.paint(INK, .8 * smooth(np.abs(d - .0038), .0012, .0004)); field = f * smooth(ax, .084, .087); engrave(m, ax, V * m.size[1], field, .034); return hold(m, 'head')
    out.append(visor)
    # The guard of the throat behind the visor, the neck in lames and the pivots.
    N = Sec([(1.70, .060, .060, .064, .074), (1.66, .058, .058, .062, .078), (1.62, .060, .060, .066, .084), (1.58, .070, .070, .074, .094), (1.54, .085, .085, .085, .10)], 0, 1, 2.0)
    for i in range(3): y = 1.716 - .026 * i; out.append(plate('head' if i < 2 else (lambda m: weigh(m, head=np.full(len(m.v), .5), torso=np.full(len(m.v), .5))), H, (92, 268), y, y - .040, (.003 + .003 * i, .009 + .005 * i), 10 + i, IVORY, trim=.0040, step=.0021))
    out.append(plate(lambda m: blend(m, [(1.68, 'head'), (1.59, 'torso')]), N, (-180, 180), 1.690, 1.530, .0, 14, mail, None, 0, step=.0026))
    for s in both: out.append(boss('head', HS[s].at(np.array(rad(88)), np.array(1.742), .003), (s, 0, .05), .0165, 15, GOLD, .0008)); out.append(rivets('head', [HS[s].at(np.array(rad(a)), np.array(y), .009) for a, y in ((74, 1.700), (104, 1.782), (104, 1.722))], .0036, GOLD, 16))
    out.append(lambda: spike('head', [(0, 1.862, -.012), (0, 1.880, -.016), (0, 1.900, -.022)], [.0125, .0090, .0105], [.0125, .0090, .0105], (0, 0, 1), GOLD, 18, n=26))    # the socket of the plume
    return rich(1.7, *out)

# ---------------------------------------------------------------- the trunk
TR = [(1.62, .086, .086, .078, .092), (1.585, .110, .110, .090, .108), (1.55, .146, .146, .108, .118), (1.50, .166, .166, .130, .126), (1.45, .170, .170, .142, .126), (1.40, .163, .163, .140, .118), (1.35, .148, .148, .128, .108), (1.30, .133, .133, .112, .099), (1.25, .124, .124, .101, .094), (1.20, .128, .128, .102, .100), (1.15, .143, .143, .110, .114), (1.10, .156, .156, .118, .126), (1.04, .164, .164, .124, .132), (.96, .168, .168, .126, .134)]
BULK = [(1.62, 1.16, 1.10), (1.55, 1.19, 1.17), (1.45, 1.17, 1.24), (1.38, 1.15, 1.20), (1.30, 1.12, 1.14), (1.22, 1.10, 1.11), (1.12, 1.09, 1.09), (.96, 1.08, 1.08)]
_k = lambda y, i: float(np.interp(y, [b[0] for b in BULK][::-1], [b[i] for b in BULK][::-1])); TR = [(y, o * _k(y, 1), i * _k(y, 1), f * _k(y, 2), b * _k(y, 2)) for y, o, i, f, b in TR]
TS = Sec(TR, 0, 1, 2.25); SIDE = {s: Sec(TR, 0, s, 2.25) for s in both}; core_w = lambda m: blend(m, [(1.440, 'torso'), (1.330, 'waist'), (1.215, 'hips')])
def breast():
    out = [plate(core_w, TS, (-180, 180), 1.560, 1.10, -.006, 20, mail, None, 0, step=.0034)]
    def lift(u, v):
        """The breastplate follows the muscles: two broad pectorals that end in an edge, the ribs under them and the rows of the belly."""
        x, y = np.abs(u - .5) * 2, lerp(1.558, 1.195, v); low = 1.392 + .030 * np.clip((x - .28) / .40, 0, 1) ** 1.5; pec = smooth(y, low - .010, low + .034) * smooth(y, 1.548, 1.470) * smooth(x, .80, .46) * smooth(x, .010, .10); rows_ = np.maximum(np.sin((y - 1.232) / .047 * np.pi), 0) ** .7 * smooth(y, 1.235, 1.250) * smooth(y, 1.372, 1.358) * smooth(x, .30, .20) * smooth(x, .02, .07)
        ribs = np.exp(-((x - .50) / .16) ** 2) * np.exp(-((y - 1.315) / .050) ** 2); return .011 + .015 * pec + .0070 * rows_ + .009 * ribs
    fan = [curve([(.5 + k * a0, .30), (.5 + k * a1, .62), (.5 + k * a2, .97)]) for k in both for a0, a1, a2 in ((.055, .050, .018), (.135, .120, .050), (.225, .205, .095), (.320, .290, .150))]
    def front(m):
        """Gold comes down from the collar and narrows along the middle; at both sides, ivory with seams that open like a fan."""
        x, y = np.abs(m.v[:, 0]), m.v[:, 1]; f = m.face; w = np.interp(y, [1.20, 1.30, 1.38, 1.440, 1.475, 1.500, 1.56], [.010, .013, .021, .046, .100, .20, .20]); d = w - x; on_ = f * smooth(d, .0040, .0055); engrave(m, x, y, on_, .074, .80); e = np.abs(d); m.push(.0022 * f * smooth(e, .0034, .0010)); gild(m, f * smooth(e, .0040, .0030)); m.paint(INK, .85 * f * smooth(np.abs(e - .0052), .0014, .0004))
        for q in (1.532, 1.503): g = np.abs(y + .10 * x - q); m.push(.0020 * f * smooth(g, .0030, .0010)); gild(m, f * smooth(g, .0036, .0026)); m.paint(INK, .8 * f * smooth(np.abs(g - .0048), .0012, .0004))
    out += rich(1.5, plate(core_w, TS, (-98, 98), twin([(0, 1.500), (.14, 1.520), (.30, 1.552), (.5, 1.560)]), twin([(0, 1.262), (.22, 1.236), (.40, 1.205), (.5, 1.176)]), lift, 21, IVORY, seams=fan, step=.0016, th=.007, trim=.0060, sides='tb', after=front))
    # The back: two shoulder blades, a spine and three lames down to the belt.
    sp = [curve([(.5 + k * a, .06), (.5 + k * b, .45), (.5 + k * c, .95)]) for k in both for a, b, c in ((.30, .17, .06), (.17, .09, .035))]
    out.append(plate(core_w, TS, (96, 264), [(0, 1.505), (.25, 1.548), (.5, 1.556), (.75, 1.548), (1, 1.505)], twin([(0, 1.320), (.25, 1.290), (.5, 1.250)]), lambda u, v: .009 + .010 * np.sin(np.pi * np.clip(v, 0, 1)) * np.exp(-((np.abs(u - .5) - .22) / .14) ** 2), 26, IVORY, seams=sp, keel=[(.5, .009, .07)], step=.0022, scr=None))
    for i, (y0, y1) in enumerate(((1.322, 1.262), (1.280, 1.222), (1.240, 1.182))): out.append(plate(core_w, TS, (92, 268), y0, twin([(0, y1 + .012), (.30, y1 + .004), (.5, y1 - .016)]), (.004 + .003 * i, .011 + .003 * i), 27 + i, IVORY, trim=.0045, step=.0024, keel=[(.5, .008, .06)]))
    # The collar: tall, open in front, dark inside and gold outside.
    G = Sec([(1.690, .108, .108, .104, .112), (1.655, .105, .105, .108, .112), (1.62, .107, .107, .112, .116), (1.585, .118, .118, .120, .126), (1.55, .146, .146, .138, .138), (1.52, .166, .166, .156, .148)], 0, 1, 2.15)
    def gorge(m): x, y = np.abs(m.v[:, 0]), m.v[:, 1]; a = np.arctan2(x, m.v[:, 2]) * .105; k = m.face * smooth(np.abs(y - 1.5860), .0040, .0010); front_ = band(m, y, 1.592, 1.634, m.face * smooth(m.v[:, 2], -.02, .0)); engrave(m, a, y, front_, .040); m.paint(INK, .7 * k)
    out += rich(1.3, plate('torso', G, (-180, 180), twin([(0, 1.690), (.18, 1.684), (.32, 1.662), (.42, 1.650), (.5, 1.640)]), 1.530, (.006, .002, .004, .008), 30, IVORY, step=.0018, th=.007, trim=.0060, after=gorge))
    # The brooch where the great shoulder is tied, with its red cords.
    b = A(TS.at(np.array(rad(40)), np.array(1.522), .040)); out.append(boss('torso', b, (.45, .1, 1), .0185, 34, GOLD, .0009))
    out.append(lambda: red_(Clay(b - .02 + A(.004, 0, .010), b + .02 + A(.004, 0, .014), .0012).add(ball(tuple(b + A(.004, 0, .010)), (.0085, .0105, .0085)), k=0).skin(), 35).finish(rough=.2).bone('torso'))
    for i, (dx, l, w) in enumerate(((-.004, .105, .0046), (.008, .150, .0052), (.018, .088, .0042), (.002, .062, .0040))): p = b + A(dx, -.012, .002); out.append(lambda p=p, l=l, w=w, i=i: spike('torso', [tuple(p), tuple(p + A(.006, -l * .4, .010)), tuple(p + A(.000, -l * .75, .008)), tuple(p + A(.008, -l, .006))], [w, w * .8, w * 1.3, .0008], [w * .7, w * .6, w * .8, .0005], (0, 0, 1), red_, 36 + i, n=40))
    return out

# ---------------------------------------------------------------- the shoulders
def shoulder(s, n):
    """A tower of ivory and gold, with a wall that guards the neck and scrolls over the armpit. Both are the same."""
    mix = lambda m: weigh(m, torso=np.full(len(m.v), .46), **{'arm' + n: np.full(len(m.v), .54)}); out = []
    X = s * .222; P = Sec([(1.742, .004, .004, .004, .004), (1.736, .040, .040, .050, .052), (1.715, .074, .070, .086, .088), (1.680, .104, .096, .112, .112), (1.630, .126, .106, .127, .124), (1.570, .138, .100, .130, .126), (1.500, .142, .086, .124, .120), (1.430, .142, .074, .114, .110), (1.380, .138, .066, .104, .100)], X, s, 2.2)
    dome = [curve([(.18, .2), (.21, .55), (.19, .95)]), curve([(.38, .2), (.40, .55), (.39, .95)]), curve([(.62, .2), (.61, .55), (.62, .95)]), curve([(.82, .2), (.80, .55), (.82, .95)])]
    out += rich(1.25, plate(mix, P, (-90, 268), [(0, 1.655), (.14, 1.708), (.32, 1.7415), (.68, 1.7415), (.86, 1.708), (1, 1.655)], [(0, 1.590), (.25, 1.578), (.5, 1.566), (.75, 1.578), (1, 1.590)], (.002, .008, .010), 40, PALE, step=.0020, th=.008, sides='tblr', scr=(.026, .092, .070), trim=.0085, seams=dome))
    for i, (y0, y1, l0, l1, c) in enumerate(((1.600, 1.512, .006, .016, PALE), (1.545, 1.455, .008, .024, IVORY), (1.488, 1.400, .008, .030, IVORY))):
        out.append(plate(mix, P, (-46 + 4 * i, 222 - 4 * i), [(0, y0 - .02), (.5, y0), (1, y0 - .02)], [(0, y1 + .030), (.22, y1 + .010), (.42, y1 - .002), (.55, y1 - .022), (.68, y1), (.85, y1 + .012), (1, y1 + .030)], lambda u, v, l0=l0, l1=l1: lerp(l0, l1, v) + .007 * np.sin(np.pi * np.clip(v, 0, 1)), 41 + i, c, step=.0021, th=.007, sides='blr', trim=.0080, keel=[(.55, .008, .12)], seams=[curve([(q, .12), (q + .01, .9)]) for q in (.24, .40, .72, .86)] if i != 1 else (), scr=(.012, .046, .034) if i == 1 else None))
    # The wall of the neck: a tall shell that leaves the shoulder and rolls outwards.
    W = Sec([(1.82, .110, .104, .140, .124), (1.76, .100, .092, .134, .122), (1.70, .096, .084, .130, .120), (1.64, .094, .082, .126, .118), (1.56, .092, .080, .120, .114)], s * .204, s, 2.2)
    out += rich(1.25, plate(mix, W, (-196, 14), [(0, 1.636), (.14, 1.706), (.32, 1.768), (.50, 1.796), (.68, 1.782), (.86, 1.716), (1, 1.640)], [(0, 1.585), (.5, 1.610), (1, 1.580)], lambda u, v: .002 + .014 * smooth(v, .30, 0) + .008 * np.sin(np.pi * np.clip(v, 0, 1)), 46, IVORY, step=.0019, th=.009, trim=.0125, sides='tlr', scr=(.030, .078, .060)))
    # The scrolls that hang over the armpit: a great boss, a second one and a scalloped plate under them.
    c = A(P.at(np.array(rad(-22)), np.array(1.560), .022)); out += rich(1.3, boss(mix, c, (s * -.30, .05, 1), .0480, 47, GOLD, .0011), boss(mix, A(P.at(np.array(rad(14)), np.array(1.516), .034)), (s * .25, -.1, 1), .0330, 48, BRONZE, .0010))
    out.append(plate(mix, P, (-62, 40), [(0, 1.560), (.5, 1.545), (1, 1.560)], [(0, 1.500), (.12, 1.470), (.22, 1.486), (.36, 1.452), (.48, 1.474), (.62, 1.446), (.74, 1.474), (.88, 1.462), (1, 1.500)], (.004, .012), 49, BRONZE, step=.0019, scr=(.010, .070, .040), sides='tblr'))
    def volute(a, y, r, turns, a0, h, w, sd, coat):
        c_ = A(P.at(np.array(rad(a)), np.array(y), .024)); z = unit(c_ - A(X, y, 0)); x = unit(np.cross(A(0, 1, 0), z)); t = np.linspace(0, 1, 15); g = a0 + h * t * turns * 2 * np.pi; q = r * (1 - t) ** .75 + .0045
        return lambda: spike(mix, [tuple(c_ + x * math.cos(j) * k + A(0, 1, 0) * math.sin(j) * k + z * (.006 * u_)) for j, k, u_ in zip(g, q, t)], [w * .35, w, w * .9, w * .7, w * .5], [w * .3, w * .5, w * .5, w * .45, w * .4], tuple(z), coat, sd, n=90)
    out += rich(1.2, volute(12, 1.592, .040, 1.5, 3.6, -1, .0085, 50, GOLD), volute(30, 1.556, .034, 1.5, 2.4, -1, .0075, 51, BRONZE), volute(-6, 1.486, .034, 1.4, 1.0, 1, .0080, 52, GOLD), volute(-40, 1.500, .030, 1.4, 2.2, 1, .0070, 53, BRONZE), volute(24, 1.500, .028, 1.4, .6, -1, .0070, 54, GOLD), volute(-34, 1.622, .028, 1.4, .2, 1, .0070, 55, BRONZE))
    out.append(rivets(mix, [P.at(np.array(rad(a)), np.array(1.612 - .010 * math.sin(rad(max(0, min(180, a))))), .020) for a in range(50, 226, 25)], .0050, GOLD, 56))
    def smaller(j):
        """The near shoulder of the picture grows with the perspective. Both are drawn smaller, in proportion to a broad chest."""
        def f(): m = j(); c = A(s * .176, 1.560, 0); m.v = (c + (m.v - c) * A(.75, .77, .80)).astype(np.float32); m.fine = getattr(m, 'fine', 1.); return m
        return f
    return [smaller(j) for j in out]

# ---------------------------------------------------------------- arms and hands
def arms(s, n):
    X = s * SX; ar, el, ha = 'arm' + n, 'elbow' + n, 'hand' + n; out = []
    U = Sec([(1.62, .064, .056, .070, .070), (1.55, .073, .060, .078, .076), (1.48, .072, .058, .080, .076), (1.42, .062, .053, .068, .066), (1.37, .054, .050, .056, .060), (1.32, .063, .052, .064, .061), (1.26, .058, .048, .058, .055), (1.20, .043, .040, .044, .043), (1.155, .033, .031, .036, .035), (1.10, .034, .032, .038, .036)], X, s, 2.05); bend_ = lambda m: (lambda k: weigh(m, **{ar: k, el: 1 - k}))(smooth(m.v[:, 1], EL - .035, EL + .035))
    folds = lambda u, v: .001 + .0030 * np.abs(np.sin(v * 40 + .5 * np.sin(u * 6.3 + v * 9))) ** .6
    out.append(plate(bend_, U, (-180, 180), 1.585, 1.150, folds, 80, quilt, None, 0, step=.0026))
    lace = [[(.40 + .05 * (i % 2 * 2 - 1), .1 + .1 * i), (.40 - .05 * (i % 2 * 2 - 1), .2 + .1 * i)] for i in range(8)]
    out.append(plate(ar, U, (20, 170), [(0, 1.500), (.5, 1.512), (1, 1.500)], [(0, 1.425), (.5, 1.408), (1, 1.425)], (.007, .010), 81, IVORY, trim=.0045, edge=GOLD_, step=.0020, sides='tblr')); out.append(plate(ar, U, (-180, 180), 1.455, 1.438, .007, 82, leather, None, .004, step=.002))
    # The elbow: a shell with a wing that opens to the outside and thorns that curl.
    mid = lambda m: weigh(m, **{ar: np.full(len(m.v), .4), el: np.full(len(m.v), .6)})
    out += rich(1.2, plate(mid, U, (35, 235), [(0, 1.392), (.25, 1.414), (.5, 1.424), (.75, 1.414), (1, 1.392)], [(0, 1.352), (.25, 1.330), (.5, 1.318), (.75, 1.330), (1, 1.352)], lambda u, v: .008 + .020 * np.sin(np.pi * np.clip(v, 0, 1)) * np.sin(np.pi * np.clip(u, 0, 1)), 84, BRONZE, step=.0017, scr='all', sides='tblr'))
    for i, (a, y, d, l, w) in enumerate(((78, 1.400, (s * .75, .85, .15), .064, .0165), (112, 1.408, (s * .55, .95, -.55), .070, .0170), (150, 1.392, (s * .2, .75, -1), .054, .0145), (92, 1.340, (s * .9, -.5, .0), .046, .0130), (138, 1.334, (s * .5, -.6, -.7), .044, .0130), (55, 1.384, (s * .5, .8, .7), .042, .0120))): out.append(thorn(mid, U.at(np.array(rad(a)), np.array(y), .020), d, l, w, 85 + i, (0, .22, 0)))
    # The forearm: a flared cuff, an engraved plate along it and lames that end over the hand.
    vein = [curve([(.5 + k * .03, .10), (.5 + k * .10, .40), (.5 + k * .03, .80)]) for k in both]
    out += rich(1.25, plate(el, U, (-180, 180), twin([(0, 1.330), (.25, 1.338), (.40, 1.350), (.5, 1.352)]) if False else [(0, 1.318), (.25, 1.330), (.5, 1.326), (.70, 1.352), (.84, 1.340), (1, 1.318)], 1.192, lambda u, v: .006 + .013 * smooth(v, .30, 0) + .004 * smooth(v, .8, 1), 92, IVORY, step=.0017, scr=None, seams=[[(u, v) for u, v in l] for l in vein], sides='tb', th=.006))
    out += rich(1.2, plate(el, U, (28, 152), [(0, 1.300), (.3, 1.316), (.5, 1.336), (.7, 1.316), (1, 1.300)], [(0, 1.250), (.25, 1.228), (.5, 1.196), (.75, 1.228), (1, 1.250)], lambda u, v: .014 + .006 * np.sin(np.pi * np.clip(u, 0, 1)), 93, BRONZE, step=.0016, scr='all', sides='tblr', keel=[(.5, .006, .10)]))
    for i, (a, y, l) in enumerate(((60, 1.318, .040), (100, 1.330, .048), (140, 1.316, .040))): out.append(thorn(el, U.at(np.array(rad(a)), np.array(y), .020), (s * math.sin(rad(a)) * .55, 1, math.cos(rad(a)) * .55), l, .0120, 94 + i))
    # The cuff of the gauntlet: four faces that open like a pyramid, and the plate over the back of the hand.
    out += rich(1.2, plate(el, U, (-180, 180), twin([(0, 1.216), (.25, 1.222), (.5, 1.216)]), twin([(0, 1.158), (.25, 1.150), (.5, 1.158)]), lambda u, v: .008 + .010 * smooth(v, .6, 0) + .003 * np.cos(u * 8 * np.pi), 98, GOLD, step=.0016, scr=(.010, .048, .036), trim=.0050))
    out += rich(1.2, plate(ha, U, (38, 142), [(0, 1.158), (.5, 1.166), (1, 1.158)], [(0, 1.104), (.25, 1.092), (.5, 1.078), (.75, 1.092), (1, 1.104)], (.004, .008, .010), 99, GOLD, step=.0014, trim=.0040, sides='tblr', keel=[(.5, .004, .2)], seams=[[(.28, .35), (.34, .95)], [(.5, .35), (.5, .95)], [(.72, .35), (.66, .95)]]))
    out.append(plate(ha, U, (-180, 180), 1.165, 1.088, (.002, .004), 101, quilt, None, 0, step=.0022))
    out.append(thorn(el, U.at(np.array(rad(118)), np.array(1.212), .016), (s * .5, 1, -.55), .050, .0120, 100)); return out

# ---------------------------------------------------------------- the hips
def girdle():
    """The plaque that ends in a point, the belts, and the leaves of bronze that fall over the thighs, heavier on the side of the shield."""
    out = [plate(core_w, TS, (-180, 180), 1.240, 1.200, (.010, .013), 110, leather, None, .004, step=.0026)]
    def paint(m): x, y = np.abs(m.v[:, 0]), m.v[:, 1]; d = far(np.stack([x, y], 1), [curve([(.050, 1.200), (.040, 1.130), (.0, 1.060)])]); k = (x < np.interp(y, [1.060, 1.130, 1.20], [0, .040, .050])) * m.face; engrave(m, x, y, k * smooth(d, .004, .005), .042); m.push(.0024 * m.face * smooth(d, .0036, .0010)); gild(m, m.face * smooth(d, .0040, .0030)); m.paint(INK, .8 * m.face * smooth(np.abs(d - .0050), .0012, .0004))
    out += rich(1.4, plate('hips', TS, (-42, 42), twin([(0, 1.226), (.16, 1.214), (.30, 1.226), (.42, 1.212), (.5, 1.196)]), twin([(0, 1.150), (.18, 1.128), (.36, 1.066), (.5, 1.012)]), lambda u, v: .016 + .012 * np.sin(np.pi * np.clip(v, 0, 1)), 111, BRONZE, step=.0017, th=.007, keel=[(.5, .012, .16)], sides='tblr', after=paint))
    out.append(plate('hips', TS, (-180, 180), 1.190, 1.010, (.003, .010), 112, mail, None, 0, step=.0030))
    sw = lambda s: (lambda m: weigh(m, hips=1 - .62 * smooth(m.v[:, 1], 1.13, .98), **{'hip' + 'LR'[s < 0]: .62 * smooth(m.v[:, 1], 1.13, .98)}))
    for s in both:
        W = [(1.23, .143, .143, .116, .114), (1.17, .160, .160, .128, .130), (1.10, .184, .170, .146, .148), (1.02, .203, .176, .163, .163), (.92, .214, .178, .172, .170), (.84, .218, .178, .176, .172)]; H = Sec(W, 0, s, 2.2); bw = sw(s)
        coats = (GOLD, BRONZE, IVORY, GOLD)
        for i, (a0, a1, t, b, l0, l1, sc) in enumerate(((20, 178, 1.214, 1.146, .012, .024, (.012, .050, .036)), (24, 172, 1.166, 1.092, .012, .028, (.010, .052, .040)), (18, 118, 1.112, 1.012, .012, .026, None), (22, 108, 1.040, .930, .008, .022, (.012, .056, .044)))):
            out += rich(1.1, plate(bw, H, (a0, a1), [(0, t - .010), (.35, t + .006), (1, t)], [(0, b + .026), (.14, b + .006), (.26, b + .020), (.42, b - .024), (.58, b + .014), (.74, b - .004), (.88, b + .016), (1, b + .010)], lambda u, v, l0=l0, l1=l1: lerp(l0, l1, v) + .009 * np.sin(np.pi * np.clip(v, 0, 1)), 114 + i, coats[i], step=.0020, th=.007, sides='blr', trim=.0075, scr=sc, keel=[(.42, .008, .12)], seams=[curve([(.2, .15), (.24, .5), (.21, .85)]), curve([(.6, .15), (.62, .5), (.60, .85)])] if i == 2 else ()))
        # Leaves of iron that stand up along the hip, as if they burnt.
        g = rng(41)
        for i in range(12): a = 34 + 134 * i / 11; y = 1.196 - .040 * (i % 3) + g.uniform(-.006, .006); p = H.at(np.array(rad(a)), np.array(y), .022); k = .92; out.append(thorn(bw, p, (s * math.sin(rad(a)) * 1.0, g.uniform(.75, 1.25), math.cos(rad(a))), g.uniform(.046, .078) * k, g.uniform(.0125, .0175) * k, 126 + i, (s * -.10, .22, 0), BRONZE if i % 2 else GOLD))
        out += rich(1.2, boss(bw, H.at(np.array(rad(56)), np.array(1.118), .034), (s * .8, .1, .6), .0330, 140, GOLD, .0010), boss(bw, H.at(np.array(rad(84)), np.array(1.146), .036), (s, .1, .1), .0270, 141, BRONZE, .0010))
        out.append(strap_('hips', [H.at(np.array(rad(a)), np.array(y), .030) for a, y in ((12, 1.176), (40, 1.150), (74, 1.120), (100, 1.090))], .0085, leather, .0030, 142, (s * .6, .2, 1)))
    # The cord that crosses in front, twisted.
    p = [(-.150, 1.040, .150), (-.080, 1.030, .172), (.000, 1.058, .182), (.050, 1.082, .176)]
    def cord(m, *_): u = np.repeat(np.linspace(0, 1, 90), 12); leather(m, 144, -.1); a = np.tile(np.arange(12) / 12, 90); f = (u * 26 + a) % 1; m.push(.0018 * np.sin(np.pi * f)); m.paint(INK, .8 * smooth(np.minimum(f, 1 - f), .16, .05)); return m
    out.append(tube(p, .0052, cord, 'hips', 144, 90, 12)); return out

# ---------------------------------------------------------------- legs
def legs_(s, n):
    X = s * HX; hp, kn, an = 'hip' + n, 'knee' + n, 'ankle' + n; out = []; mid = lambda m: weigh(m, **{hp: np.full(len(m.v), .38), kn: np.full(len(m.v), .62)})
    S = Sec([(1.10, .100, .076, .106, .114), (1.00, .110, .078, .118, .114), (.90, .109, .076, .118, .105), (.80, .099, .073, .110, .092), (.72, .084, .067, .092, .079), (.65, .070, .061, .076, .070), (.60, .067, .059, .072, .071), (.54, .072, .060, .068, .085), (.46, .077, .061, .065, .098), (.38, .069, .055, .061, .089), (.28, .052, .046, .052, .064), (.20, .042, .039, .046, .048), (.12, .042, .040, .050, .048)], X, s, 2.1); IV = IVORY; bend_ = lambda m: (lambda k: weigh(m, **{hp: k, kn: 1 - k}))(smooth(m.v[:, 1], KN - .045, KN + .045))
    out.append(plate(bend_, S, (-180, 180), 1.10, .150, .0, 150, mail, None, 0, step=.0030))
    out.append(plate(hp, S, (-180, 180), [(0, .972), (.5, .950), (1, .972)], [(0, .950), (.5, .926), (1, .950)], .005, 151, leather, None, .004, step=.0024)); out.append(rivets(hp, [S.at(np.array(rad(a)), np.array(.940), .009) for a in (-50, -20, 20, 60)], .0045, GOLD, 152))
    # The thigh: a long plate with a red ribbon, and mail above it and behind.
    out += rich(1.1, plate(hp, S, (-80, 128), [(0, .905), (.3, .928), (.42, .940), (.8, .915), (1, .895)], twin([(0, .745), (.25, .725), (.5, .705)]), lambda u, v: .008 + .006 * np.sin(np.pi * np.clip(v, 0, 1)), 154, PALE, step=.0021, sides='tblr', keel=[(.42, .012, .14)], seams=[curve([(.42, .04), (.42, .5), (.42, .97)]), curve([(.20, .06), (.24, .5), (.30, .95)]), curve([(.70, .06), (.66, .5), (.58, .95)])]))
    out.append(plate(hp, S, (-88, 136), [(0, .862), (.5, .842), (1, .870)], [(0, .838), (.5, .818), (1, .846)], .0205, 155, red_, None, 0, step=.0022, keel=[(.42, .012, .14)])); 
    for y0 in (.875, .836): out.append(plate(hp, S, (-88, 136), [(0, y0), (.5, y0 - .020), (1, y0 + .008)], [(0, y0 - .010), (.5, y0 - .030), (1, y0 - .002)], .0220, 156, GOLD, None, .002, step=.0020, keel=[(.42, .012, .14)]))
    out.append(boss(hp, S.at(np.array(rad(98)), np.array(.850), .026), (s, 0, -.1), .0260, 157, BRONZE, .0010))
    # The knee: a cop with a sharp keel inside a frame of gold, its round wing and the lames under it.
    KW = [(0, .640), (.10, .690), (.22, .722), (.34, .716), (.44, .738), (.5, .764)]; out += rich(1.35, plate(mid, S, (-88, 100), twin(KW), twin([(0, .616), (.14, .580), (.30, .566), (.42, .552), (.5, .532)]), lambda u, v: .014 + .026 * np.maximum(np.sin(np.pi * np.clip(v * .96, 0, 1)), 0) ** .8 * np.maximum(np.sin(np.pi * np.clip(u, 0, 1)), 0) ** .7, 160, PALE, step=.0016, th=.007, trim=.0095, keel=[(.5, .020, .24)], sides='tblr', scr=(.070, .150, .070)))
    out += rich(1.2, boss(mid, S.at(np.array(rad(94)), np.array(KN + .004), .030), (s, 0, .12), .0400, 161, BRONZE, .0011), boss(mid, S.at(np.array(rad(116)), np.array(KN - .058), .022), (s, 0, -.3), .0250, 162, BRONZE, .0010))
    for i, (a, y, d, l, w) in enumerate(((58, .722, (s * .5, .9, .55), .058, .0150), (-44, .720, (s * -.4, .9, .5), .052, .0140), (100, .690, (s * .9, .55, -.4), .050, .0140), (-70, .590, (s * -.6, -.6, .3), .044, .0125))): out.append(thorn(mid, S.at(np.array(rad(a)), np.array(y), .022), d, l, w, 163 + i, (0, .15, 0), GOLD if i < 2 else BRONZE))
    for i, (y0, y1) in enumerate(((.572, .512), (.532, .470))): out.append(plate(kn, S, (-100 + 6 * i, 124 - 6 * i), [(0, y0), (.5, y0 - .006), (1, y0)], twin([(0, y1 + .022), (.26, y1 + .004), (.5, y1 - .020)]), (.010 - .002 * i, .018 - .003 * i), 168 + i, GOLD, step=.0019, sides='blr', scr=(.010, .046, .036), keel=[(.5, .010, .14)]))
    # The greave: long and smooth, with a keel, closed behind, and the engraved cuff over the ankle.
    out += rich(1.1, plate(kn, S, (-180, 180), twin([(0, .520), (.25, .520), (.5, .520)]), .150, (.006, .009, .008, .006, .006), 170, IV, step=.0021, trim=.0050, sides='b', keel=[(.5, .014, .10)], seams=[curve([(.5 + k * .035, .06), (.5 + k * .080, .45), (.5 + k * .040, .96)]) for k in both] + [curve([(.5 + k * .14, .10), (.5 + k * .175, .5), (.5 + k * .13, .96)]) for k in both]))
    out += rich(1.2, plate(kn, S, (-180, 180), twin([(0, .226), (.25, .234), (.38, .244), (.5, .290)]), twin([(0, .140), (.25, .132), (.40, .128), (.5, .152)]), lambda u, v: .010 + .014 * smooth(v, .35, 1) + .010 * np.clip(1 - np.abs(u - .5) / .14, 0, 1), 171, GOLD, step=.0018, scr=(.012, .066, .044), edge=GOLD_))
    for i, (a, l) in enumerate(((150, .064), (100, .046), (-140, .050))): out.append(thorn(kn, S.at(np.array(rad(a)), np.array(.206), .016), (s * math.sin(rad(a)) * .8, .9, math.cos(rad(a)) * .9), l * .8, .0140, 172 + i, (0, .1, 0), BRONZE))
    return out + rich(1.2, sabaton(s, n, IVORY))
def sabaton(s, n, coat):
    """A pointed shoe of lames with a sharp ridge and a toecap of gold."""
    import clay; an, to = 'ankle' + n, 'toe' + n; c_, d_ = math.cos(SPLAY), math.sin(SPLAY); W = lambda a, y, z: np.stack(np.broadcast_arrays(s * (ANKLE[0] + a * c_ + z * d_), y, z * c_ - a * d_), -1)
    def boot():
        Z = [-.094, -.080, -.048, 0, .040, .080, .120, .160, .200, .232]; z = np.linspace(-.094, .232, int(300 / clay.DRAFT)); w, t, b = (np.interp(z, Z, v) for v in ([.014, .033, .042, .046, .050, .054, .053, .043, .025, .0014], [.080, .112, .142, .160, .136, .108, .086, .066, .042, .0100], [0, 0, 0, 0, 0, 0, 0, 0, .001, .003])); ker = np.hanning(15) / np.hanning(15).sum(); w, t = (np.convolve(np.pad(q, 7, mode='edge'), ker, 'valid') for q in (w, t)); k = int(150 / clay.DRAFT); f = np.linspace(0, 2 * np.pi, k, endpoint=False); X = np.sin(f)[None] * w[:, None]; up = np.cos(f)[None]
        Y = np.where(up > 0, b[:, None] + .010 + (t - b - .010)[:, None] * np.maximum(up, 0) ** .92, b[:, None] + .010 * (1 + np.minimum(up, 0))); Y += .012 * np.clip(1 - np.abs(X) / .022, 0, 1) * (up > 0) * smooth(z, .0, .05)[:, None]; i = np.arange(len(z) * k).reshape(len(z), k); q = np.stack([v.ravel() for v in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])], 1); m = Mesh(W(X, Y, z[:, None]).reshape(-1, 3).astype(np.float32), q)
        if (m.n[:, 1] * (Y.ravel() - .04)).mean() < 0: m = Mesh(m.v, m.q[:, ::-1])
        zz, xx, yy = np.repeat(z, k), X.ravel(), Y.ravel(); h = zz + .55 * (t.repeat(k) - yy) - .30 * np.abs(xx); high = smooth(yy, .010, .018); lines = (.012, .056, .100, .144)
        for z0 in lines: d = h - z0; m.push(.0068 * smooth(d, .001, -.001) * smooth(d, -.044, -.004) * high)
        coat(m, 180); cap_ = smooth(h, .146, .148) * high; engrave(m, np.abs(xx), h, cap_ * smooth(np.abs(xx), .0060, .0075), .040)
        for z0 in lines: d = h - z0; gild(m, .9 * high * smooth(np.abs(d + .0032), .0036, .0026)); m.paint(INK, .92 * high * smooth(np.abs(d - .0014), .0019, .0006))
        m.paint(INK, .85 * smooth(yy, .012, .008)); a = smooth(zz, .100, .150); return weigh(m, **{an: 1 - a, to: a})
    return boot

# ---------------------------------------------------------------- the shield. Each ribbon is (distance to the ridge, height) and its width
_up, _down = curve([(.590, .0), (.500, .040), (.418, .096), (.354, .168), (.322, .252), (.308, .342)], 8), curve([(.308, .342), (.11, .318), (-.11, .257), (-.34, .168), (-.545, .066), (-.680, .0)], 8); WIDE = _up + _down[1:]
half_ = lambda v: np.interp(v, [-.680, -.545, -.34, -.11, .11, .308, .354, .418, .500, .590], [0, .066, .168, .257, .318, .342, .168, .096, .040, 0])
def filigree():
    """Flame-like scrolls that climb one wall: a stem in S, spirals to both sides, and tongues that leave each of them. (points, width)"""
    out = []
    def flick(p, a, long, hand, w):
        l = [p]; n = 9
        for i in range(n): a += hand * (.10 + .30 * i / n); p = (p[0] + np.cos(a) * long / n, p[1] + np.sin(a) * long / n); l.append(p)
        out.append((np.array(l), w))
    def curl(p, a, R, hand, w, turns=1.5, tongues=4):
        l = [p]; n = 46
        for i in range(n):
            t = i / n; r = R * (1 - .84 * t ** .85); a += hand * turns * 2 * np.pi / n * (.72 + .5 * t); step = r * turns * 2 * np.pi / n * (.72 + .5 * t); p = (p[0] + np.cos(a) * step, p[1] + np.sin(a) * step); l.append(p)
            if tongues and i in (5, 12, 20, 29)[:tongues]: flick(p, a - hand * .35, r * (1.15 - .2 * t), -hand * .8, w * .72)
            if tongues and i in (9, 17): flick(p, a + hand * .75, r * .55, hand * .5, w * .5)
        out.append((np.array(l), w))
    stem = np.asarray(curve([(.030, -.470), (.060, -.360), (.045, -.250), (.095, -.150), (.075, -.040), (.120, .060), (.095, .170), (.130, .285)], 8)); out.append((stem, .85)); way = np.diff(stem, axis=0); k = len(stem) - 1
    for f, R, hand, w, turn in ((.14, .026, 1, .60, .5), (.24, .034, -1, .65, .5), (.36, .036, 1, .72, .55), (.44, .050, -1, .85, .6), (.57, .044, 1, .80, .6), (.63, .060, -1, 1.0, .7), (.80, .042, 1, .80, .6), (.84, .058, -1, 1.0, .75)):
        i = int(f * k); a = float(np.arctan2(way[i][1], way[i][0])); curl(tuple(stem[i]), a - hand * turn * .4, R * 1.42, hand, w * 1.15)
    curl(tuple(stem[-1]), float(np.arctan2(way[-1][1], way[-1][0])), .030, 1, .7)
    for f in np.linspace(.06, .97, 13): i = int(f * k); a = float(np.arctan2(way[i][1], way[i][0])); h = 1 if int(f * 40) % 2 else -1; flick(tuple(stem[i]), a + h * .5, .055, -h * .5, .55)
    return out
RIBBONS = filigree()
# The red island: its edge breaks in tongues, and the ivory runs round it.
FIELD_ = curve([(.012, .262), (.060, .300), (.130, .282), (.200, .296), (.246, .262), (.232, .200), (.248, .120), (.222, .050), (.228, -.030), (.190, -.095), (.186, -.170), (.142, -.225), (.128, -.300), (.080, -.345), (.052, -.420), (.012, -.455)], 6)
def shield():
    """Two walls that meet in a ridge. Its upper corners are cut in two curves that climb to a point."""
    H = np.asarray(WIDE); P = np.concatenate([np.column_stack([-H[:, 1], H[:, 0]]), np.column_stack([H[1:-1, 1], H[1:-1, 0]])[::-1]]); C = A(SHIELD); place = lambda u, v, h: np.stack([C[0] + u, C[1] + v, C[2] + h + .062 - .36 * np.abs(u) * (1 + .4 * np.abs(u)) - .10 * (v + .03) ** 2], -1)
    vines = [(np.asarray(l) * A(-1, 1), w) for l, w in RIBBONS]; field = np.asarray(FIELD_, np.float32) * A(-1, 1)
    def front(m, e):
        q = m.flat[:, :2].copy(); q[:, 0] = -np.abs(q[:, 0]); up = smooth(m.flat[:, 2], -.003, .003); x, y = np.abs(m.flat[:, 0]), q[:, 1]; IVORY(m, 200, .04); e = e * up + 9 * (1 - up)
        k = up * smooth(inside(field, q[:, 0], q[:, 1]) + .003 * noise(m.v, 30, 4), -.0015, .0015) * smooth(e, .030, .034); r = Mesh(m.v, m.q); r._n = m.n; red_(r, 201, .02); m.rgb = lerp(m.rgb, r.rgb, k[:, None]).astype(np.float32); m.finish(rough=.55, metal=.1, mask=k); m.push(-.0030 * k)
        d = np.full(len(q), 9., np.float32)
        for l, w in vines:
            n_ = len(l) - 1; t_ = np.linspace(0, 1, n_ + 1); r_ = w * (.0056 * smooth(t_, -.10, .30) * lerp(1, .40, smooth(t_, .45, 1.0)) + .0034 * np.exp(-((t_ - 1) / .035) ** 2) * (n_ == 46) + .0003) * (1 if n_ >= 46 else np.clip((1 - t_) / .6, .04, 1))
            by = np.where((q[:, 0] > l[:, 0].min() - .02) & (q[:, 0] < l[:, 0].max() + .02) & (q[:, 1] > l[:, 1].min() - .02) & (q[:, 1] < l[:, 1].max() + .02))[0]; Q = q[by]; D = d[by]
            for i in range(n_): g_ = l[i + 1] - l[i]; h_ = np.clip(((Q - l[i]) @ g_) / max(float(g_ @ g_), 1e-12), 0, 1); D = np.minimum(D, np.linalg.norm(Q - l[i] - h_[:, None] * g_, axis=1) - lerp(r_[i], r_[i + 1], h_))
            d[by] = D
        d = d.astype(np.float32)
        on_ = up * smooth(d, .0008, -.0010) * smooth(e, .026, .030); v_ = Mesh(m.v, m.q); v_._n = m.n; PALE(v_, 202, -.04); m.push(.0070 * on_ * np.sqrt(np.clip(-d / .008, 0, 1)) + .0014 * on_); m.rgb = lerp(m.rgb, v_.rgb * A(1.0, .93, .80), on_[:, None]).astype(np.float32); m.finish(rough=.36, metal=.6, mask=on_); m.paint(INK, .85 * up * smooth(np.abs(d - .0010), .0017, .0005) * smooth(e, .026, .030)); m.paint('#5a4030', .6 * on_ * smooth(np.abs(d + .0030), .0010, .0003)); m.paint('#5a4030', .5 * on_ * smooth(np.abs(d + .0060), .0010, .0003))
        # long strokes of the graver on the ivory, that follow the edge, and the crest under the point
        flow = np.abs(noise(np.stack([e * 34 + .7 * noise(m.v, 9, 5), y * 3.0, 0 * y], 1).astype(np.float32), 5, 6)); free = up * (1 - k) * (1 - on_) * smooth(e, .028, .032); m.push(-.0009 * free * smooth(flow, .10, .02)); m.paint('#5a4030', .60 * free * smooth(flow, .11, .02)); crest = up * smooth(x, .105 - .30 * np.abs(y - .390), .099 - .30 * np.abs(y - .390)) * smooth(x, .010, .012) * smooth(np.abs(y - .390), .070, .065) * smooth(e, .028, .032); engrave(m, x, y, crest, .058, .8, .0026)
        # the frame: a broad band of gold with letters, two beads and the ridge
        for q_ in (.0045, .0275): t = np.abs(e - q_); m.push(.0036 * up * smooth(t, .0046, .0010)); gild(m, up * smooth(t, .0052, .0040)); m.paint(INK, .85 * up * smooth(np.abs(t - .0062), .0014, .0004))
        fr = up * smooth(e, .0100, .0112) * smooth(e, .0215, .0203); gild(m, .85 * fr); s_ = (y * 1.0 + x * .4) / .0165; g = s_ - np.floor(s_); rune = np.abs(noise(np.stack([np.floor(s_) * 3.7 + g * 2.2, e * 190, 0 * e], 1).astype(np.float32), 1.3, 8)); m.paint(DEEP_, .85 * fr * smooth(np.abs(g - .5), .36, .30) * smooth(rune, .13, .05)); m.push(-.0010 * fr * smooth(np.abs(g - .5), .36, .30) * smooth(rune, .13, .05))
        rd = up * smooth(x, .0085, .0070) * smooth(e, .004, .010); m.push(.0050 * up * np.clip(1 - x / .0085, 0, 1)); gild(m, rd); m.paint(INK, .85 * up * smooth(np.abs(x - .0098), .0016, .0005))
        m.paint(INK, .75 * (1 - up)); chip = smooth(noise(m.v, 30, 17), .34, .55) * smooth(e, .012, .002) * up; m.push(-.0020 * chip)
    out = rich(1.25, lambda: badge('escudo', P, place, .010, .8, 0, lambda m, seed=0, tone=0: m, 200, 0, vox=.0022, foot=.008, lip=.003, after=front))
    # The straps are made in the game, where the arm is (rai-garb.ts).
    return out

# ---------------------------------------------------------------- only for the drawing: the cloth, the plume and the sword that the game makes
def extras():
    grey = lambda m, seed=0, tone=0.0: (quilt(m, seed, .1), ramp(m, .5 + .3 * fbm(m.v, (20, 6, 20), 3, seed) + .1 * m.n[:, 1], ['#4a4245', '#80767a', '#b8aea6', '#ddd2c2']))[0].finish(rough=.85, metal=0); wine = lambda m, seed=0, tone=0.0: (red_(m, seed, -.1), m.rgb.__imul__(A(.55, .5, 1.1)))[0]; out = []
    out.append(tk.banner('hips', [(0, 1.09, .150), (-.02, .85, .20), (-.06, .62, .24), (-.22, .42, .26), (-.42, .34, .24)], [.060, .064, .075, .07, .02], red_, 1, True)); out.append(tk.banner('hips', [(.06, 1.05, -.10), (.08, .8, -.14), (.06, .55, -.18), (-.06, .34, -.20)], [.10, .13, .13, .03], wine, 2, True)); out.append(tk.banner('hips', [(.20, 1.05, -.05), (.30, .80, -.12), (.40, .55, -.18), (.42, .36, -.2)], [.08, .10, .08, .02], grey, 3, True))
    out.append(tk.banner('torso', [(-.10, 1.54, -.12), (-.30, 1.50, -.20), (-.52, 1.56, -.24), (-.78, 1.50, -.24)], [.09, .11, .10, .03], red_, 4, True, (0, 1, .4))); out.append(tk.banner('torso', [(-.10, 1.40, -.14), (-.34, 1.24, -.22), (-.56, 1.28, -.24), (-.78, 1.20, -.24)], [.08, .12, .11, .03], red_, 5, True, (0, 1, .4)))
    for i, (h, w) in enumerate(((0, .020), (-.03, .016), (.03, .012))): out.append(tk.banner('head', [(0, 1.895, -.02), (.10, 1.95 + h, -.06), (.24, 1.93 + h * 1.6, -.10), (.36, 1.84 + h * 2, -.12), (.34, 1.74 + h, -.13)], [.010, w * 1.4, w, w, .004], red_, 6 + i, False, (0, .4, 1)))
    return out
CONF = {'view': [-.02, .03], 'pose': {'hips': [6, 4, 0], 'waist': [8, -3, -2], 'torso': [10, -4, -2], 'head': [-2, -10, 3], 'armL': [-20, 10, 34], 'elbowL': [-34, 0, 14], 'handL': [0, 0, 0], 'armR': [10, 0, -30], 'elbowR': [-30, 0, -22], 'handR': [0, 0, 0], 'hipL': [-12, 22, 24], 'kneeL': [10, 0, 0], 'ankleL': [2, 0, -18], 'hipR': [-34, -34, -22], 'kneeR': [36, 0, 0], 'ankleR': [-2, 0, 18], 'escudo': [0, -30, 12]},
        'weapon': {}, 'light': {'soft': True, 'shade': [.50, .46, .52], 'lit': [1.42, 1.38, 1.32], 'rim': '#4a4a66', 'ink': '#0c0708'}}

GROUPS = dict(casco=helm, pecho=breast, hombros=lambda: both_(shoulder), brazos=lambda: both_(arms), cinto=girdle, piernas=lambda: both_(legs_), escudo=shield, telas=extras)
def lay(m):
    """From standing straight to the spine of the warriors, that leans back, and to the size at which the game draws their heads."""
    v, y = m.v.copy(), m.v[:, 1]; k = ''.join(m.w)
    if 'escudo' in m.w: return m
    spine = np.interp(y, [1.12, 1.172, 1.264, 1.371, 1.493, 1.631], [.005, .010, -.002, -.017, -.033, -.052]); leg = np.interp(y, [AN, KN, HY], [-.029, .015, 0]); w = {k: x / np.maximum(sum(m.w.values()), 1e-6) for k, x in m.w.items()}; z = 0
    for b, x in w.items(): z = z + x * (np.full(len(v), -.051) if b[:-1] in ('arm', 'elbow', 'hand') else np.full(len(v), -.052) if b == 'head' else leg if b[:-1] in ('hip', 'knee', 'ankle', 'toe') else spine)
    v[:, 2] += z; o = Mesh(v.astype(np.float32), m.q); o.rgb, o.orm, o.w = m.rgb, m.orm, m.w; return o
REST = {k: (x, y, float(z + (-.051 if k[:-1] in ('arm', 'elbow', 'hand') else np.interp(y, [AN, KN, HY], [-.029, .015, 0]) if k[:-1] in ('hip', 'knee', 'ankle', 'toe') else 0 if k in ('escudo',) else np.interp(y, [1.12, 1.172, 1.264, 1.371, 1.493, 1.631], [.005, .010, -.002, -.017, -.033, -.052])))) for k, (x, y, z) in STAND.items() if k not in ('espada', 'plume', 'cape')}
def dyeable(m):
    """Red of the third page: .5 on pale and dark steel, 1 on red cloth and enamel, 0 on gold, leather and mail."""
    c = np.clip(m.rgb, 1e-4, None); hi, lo = c.max(1), c.min(1); sat = 1 - lo / hi; blood = smooth(c[:, 0] / (c[:, 1] + 1e-4), 3.2, 5.0) * smooth(c[:, 0], .02, .05); steel = (1 - smooth(sat, .40, .60)) * smooth(m.orm[:, 2], .3, .5); m.orm[:, 0] = np.maximum(.5 * steel * (1 - blood), blood); return m

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; clock = time.time(); pick = os.environ.get('PICK', '').split(); jobs = [j if callable(j) else (lambda j=j: j) for k, f in GROUPS.items() if (k in pick if pick else k != 'telas' or LOOK) for j in f()]
    parts = crew(*jobs); fine = np.array([getattr(m, 'fine', 1.) for m in parts]); print('PANEL rai', len(parts), sum(len(m.v) for m in parts), round(time.time() - clock), flush=True)
    if LOOK:
        ek.joints_of = lambda: dict(STAND); ek.HANG.update(escudo=('elbowL', (SX + .02, 1.25, .070), True)); UP.update(escudo='elbowL'); ek.HOLD.clear(); shiden.gloss = light_of(CONF)
        which = os.environ.get('ONLY', 'one body near').split()
        def moved(parts, conf):
            H = ek.HANG['escudo'][1]
            for m in parts:
                if 'escudo' in m.w: m.v = (m.v - A(SHIELD) + A(H)).astype(np.float32)
            some = posed(parts, conf)
            for m in parts:
                if 'escudo' in m.w: m.v = (m.v + A(SHIELD) - A(H)).astype(np.float32)
            return some
        if 'one' in which: sheet(f'{LOOK}/one.png', join(*moved(parts, CONF)), (tuple(CONF['view']),), (0, .86, 0), 2.10, (1300, 1300))
        body = [m for m in parts if 'escudo' not in m.w and not (set(m.w) == {'torso'} and m.v[:, 0].min() < -.5)]
        if 'body' in which: sheet(f'{LOOK}/body.png', join(*[m for m in body]), ((0, .03), (.70, .04), (1.57, .04), (-.80, .04), (3.14, .06)), (0, .97, 0), 1.05, (2600, 1040))
        if 'near' in which: sheet(f'{LOOK}/near.png', join(*[m for m in body if m.v[:, 1].max() > 1.36]), ((0, .02), (.60, .05), (-.7, .05)), (0, 1.60, .02), .72, (1950, 660))
        if 'shield' in which: sheet(f'{LOOK}/shield.png', join(*[m for m in parts if 'escudo' in m.w]), ((0, 0), (.6, 0), (3.14, 0)), SHIELD, 1.15, (1950, 700))
    else: cast(out, 'rai', join(*[dyeable(lay(m)) for m in parts]), {k: at(*v) for k, v in REST.items()}, tris=int(os.environ.get('TRIS', 105000)), size=int(os.environ.get('PAGE', 3072)), reach=.008, dark=.12, apart=True, flat=1.38, shade=True, fine=fine, rough=True)
    print('TRIANGLES done', round(time.time() - clock), flush=True)
