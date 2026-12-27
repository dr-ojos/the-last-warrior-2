"""What every new enemy who stands like a person repeats: the real body, its measures, the stance of the picture, the light of the
game, the drawings to judge the clay and the baking. A design (tools/enemigo/plantilla.py) only says what he wears and what he holds.

The stance, the light and the weapon are written once, in src/foes/<name>.json. The game reads the same file (src/foes/person.ts),
so what is approved in the drawing is what stands in the game. Turns are in degrees, each joint from the one before it.
Everybody is modelled standing with the arms down, on the body of gente_kit.py, whose proportions come from anatomy.py.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, gente_kit as gk, tropa_kit as tk, shiden, anatomy
from gente_kit import *
from tropa_kit import torso_, demon_face, skull_, trousers, BAGGY

SRC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'disenos'))
UP = {'waist': 'hips', 'torso': 'waist', 'head': 'torso', 'pelo': 'head', 'capa': 'torso', **{a + n: (b if b in ('torso', 'hips') else b + n) for n in 'LR' for a, b in (('pad', 'torso'), ('arm', 'torso'), ('elbow', 'arm'), ('hand', 'elbow'), ('curl', 'hand'), ('tip', 'curl'), ('hip', 'hips'), ('knee', 'hip'), ('ankle', 'knee'), ('toe', 'ankle'))}}
HOLD = {'arma': ('R', ARMA), 'zurda': ('L', ZURDA)}          # the weapon of each hand and where it is sculpted: the grip there, the point up and the edge towards +X
PALM = .084                                                  # from the wrist to the middle of the fist
HANG = {}                                                    # what swings on its own: joint -> (what it hangs from, where, whether it always falls straight down)
unit = lambda v: A(v) / np.linalg.norm(A(v))
def sheet_of(name): return json.load(open(os.path.join(SRC, name + '.json')))
def joints_of():
    J = gk.joints(); return {**J, 'zurda': ZURDA, **{'pad' + n: J['arm' + n] for n in 'LR'}, **{k: at_ for k, (_, at_, _) in HANG.items()}}
def held(tip, edge):
    """Axes of a weapon whose point goes to `tip` and whose edge looks to `edge`."""
    y = unit(tip); x = A(edge) - y * (y @ A(edge)); x = unit(x); return np.stack([x, y, np.cross(x, y)], 1)
def other_hand(J, W, world, n, grip, haft_, far):
    """The free hand takes the haft `far` metres up from the grip, or as near as his arm reaches. The same sums as secondHand() in src/foes/person.ts."""
    a, e, h = 'arm' + n, 'elbow' + n, 'hand' + n; ra, da = world(a); re, _ = world(e); rh, _ = world(h); S = ra @ A(J[a]) + da; l1, l2 = np.linalg.norm(A(J[e]) - A(J[a])), np.linalg.norm(A(J[h]) - A(J[e])); most = (l1 + l2) * .985
    v = rh @ A(0, 0, 1); K = np.cross(v, haft_); c = float(v @ haft_); K = A([[0, -K[2], K[1]], [K[2], 0, -K[0]], [-K[1], K[0], 0]]); rh = (np.eye(3) + K + K @ K / max(1 + c, 1e-3)) @ rh; back = rh @ A(0, PALM, 0); o = grip + back - S
    b = float(o @ haft_); room = b * b - float(o @ o) + most * most; t = float(np.clip(far, -b - math.sqrt(room), -b + math.sqrt(room))) if room > 0 else -b; goal = S + o + haft_ * t; d = goal - S; L = np.clip(np.linalg.norm(d), abs(l1 - l2) + .02, most); d = d / np.linalg.norm(d); goal = S + d * L
    E0 = ra @ (A(J[e]) - A(J[a])); pole = E0 - d * (E0 @ d); pole = pole / np.linalg.norm(pole); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); E = S + d * x + pole * math.sqrt(max(0, l1 * l1 - x * x))
    def from_to(p, q): p, q = unit(p), unit(q); k = np.cross(p, q); M = A([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + M + M @ M / max(1 + float(p @ q), 1e-3)
    ra2 = from_to(E0, E - S) @ ra; re2 = from_to(re @ (A(J[h]) - A(J[e])), goal - E) @ re; return {a: (ra2, S - ra2 @ A(J[a])), e: (re2, E - re2 @ A(J[e])), h: (rh, goal - rh @ A(J[h]))}
def stance(conf):
    """Where each joint goes in the picture: (turn, shift). The same sums as posed() in src/foes/person.ts."""
    J = joints_of(); R = {k: turn(*[math.radians(a) for a in v]) for k, v in conf['pose'].items()}; W = {}
    def world(k):
        if k not in W: r = R.get(k, np.eye(3)); j = A(J[k]); u = (np.eye(3), A(0, 0, 0)) if k not in UP else world(UP[k]); W[k] = (u[0] @ r, u[0] @ (j - r @ j) + u[1])
        return W[k]
    for k, (n, at_) in HOLD.items():
        w = conf.get('weapon', {}).get(n)
        if not w: continue
        q = held(w['tip'], w['edge']); r, d = world('hand' + n); wrist = r @ A(J['hand' + n]) + d; p = r @ A(0, 0, 1); z = q[:, 1]
        # the fist turns with the grip that it holds
        v = np.cross(p, z); c = float(p @ z); K = A([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); r = (np.eye(3) + K + K @ K / max(1 + c, 1e-3)) @ r; W['hand' + n] = (r, wrist - r @ A(J['hand' + n]))
        W[k] = (q, wrist + r @ A(0, -PALM, 0) - q @ A(at_)); far = w.get('other')
        if far: W.update(other_hand(J, W, world, 'LR'[n == 'L'], wrist + r @ A(0, -PALM, 0), z, far))
    for k, (u, at_, free) in HANG.items():
        if u in HOLD and u not in W: continue
        r, d = W[u] if u in W else world(u); r_ = (np.eye(3) if free else r) @ R.get(k, np.eye(3)); W[k] = (r_, r @ A(at_) + d - r_ @ A(at_))
    low = min((world('ankle' + n)[0] @ A(J['ankle' + n]) + world('ankle' + n)[1])[1] for n in 'LR') - J['ankleL'][1]
    for k in J:                                              # all of them before any goes down, or a child would go down twice
        if k not in {**HOLD, **HANG}: world(k)
    for k in list(J):
        if k in W or k not in {**HOLD, **HANG}: r, d = world(k); W[k] = (r, d - A(0, low, 0))
    return W
def posed(some, conf):
    W = stance(conf); out = []
    for m in some:
        tot = np.maximum(sum(m.w.values()), 1e-6); v, nn, n0 = np.zeros_like(m.v), np.zeros_like(m.v), m.n
        for k, w in m.w.items(): r, d = W[k]; w = (w / tot)[:, None]; v += w * (m.v @ np.asarray(r, np.float32).T + np.asarray(d, np.float32)); nn += w * (n0 @ np.asarray(r, np.float32).T)
        o = Mesh(v.astype(np.float32), m.q); o._n = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-6)).astype(np.float32); o.rgb, o.orm, o.w = m.rgb.copy(), m.orm, m.w; out.append(o)
    return out
def light_of(conf):
    """The light of src/foes/body.ts with the colours of the sheet. The game lights a scene brighter than this paper: SHOWN levels both."""
    L = conf['light']; SHOWN = .90; c3 = lambda k: A(L[k]); rim = A(srgb(L['rim'])[:3])
    def soft(rgb, orm, N):
        # the painted light: soft shadows, and a gloss that each surface spreads as much as it is rough. Without the hollows, that the baking measures
        l = unit(A(-.50, .64, .58)); key = N @ l; lit = .72 * smooth(key, -.30, .92) + .28 * smooth(key, .16, .34); rough = np.clip(orm[:, 1], .04, 1); metal = orm[:, 2]; half = np.clip(N @ unit(l + A(0, 0, 1)), 0, 1)
        c = rgb * lerp(c3('shade'), c3('lit') * SHOWN, lit[:, None]) * (1 - .30 * smooth(key, .02, -.45))[:, None]; wide = rough ** 2; gloss = half ** (2 / np.maximum(wide ** 2, 1e-3)).clip(2, 400) * (1 - rough) ** 1.4 * smooth(key, -.05, .25); c = c + gloss[:, None] * lerp(A(.34, .33, .32), rgb * 2.2 + .25, metal[:, None])
        c = c + (.55 * smooth(N @ A(.90, .16, -.18), .52, .86))[:, None] * rim * (.35 + rgb); return lerp(c, rgb * 1.25, np.clip(orm[:, :1] * 1.5, 0, 1))
    def f(rgb, orm, N):
        key = N @ unit(A(-.55, .62, .56)); lit, deep = smooth(key, .27, .35), smooth(key, -.05, -.13); metal = orm[:, 2]; hard = smooth(metal, .2, .4); edge = smooth(metal, .7, .9)
        c = rgb * lerp(c3('shade'), c3('lit') * SHOWN, lit[:, None]) * (1 - .36 * deep)[:, None]; c = c + (hard * smooth(key, .85, .88))[:, None] * (rgb * .8 + .02)
        c = c + (.8 * smooth(N @ A(.88, .14, -.05), .70, .74))[:, None] * rim; band = N[:, 0] + .22 * N[:, 1]; c = c + (edge * smooth(band, -.52, -.47) * smooth(band, -.24, -.29))[:, None] * A(.32, .36, .44)
        return lerp(c, rgb * 1.25, np.clip(orm[:, :1] * 1.5, 0, 1))
    return soft if L.get('soft') else f
def apart_of(conf=None):
    """The joints that are not the body: the weapons and what hangs from them. With the sheet, only those that nobody holds."""
    away = {k for k, (n, _) in HOLD.items() if conf is None or conf.get('weapon', {}).get(n) is None}; return away | {k for k, (u, _, _) in HANG.items() if u in away}
def check_body(parts, build):
    """The measures of docs/proporciones-humanas.md. Fists have no fingers to measure, and a helmet hides the neck: say so in `excuse`."""
    parts = [m for m in parts if not set(m.w) & apart_of()]; excuse = getattr(build, 'excuse', ()); fists = not any(k[:3] == 'tip' for m in parts for k in m.w)
    wrong = [w for w in anatomy.measure(parts, build.sex, gk.CROWN, gk.CHIN_AT, .1224 * gk.BIG, gk.joints(), True, False) if not (fists and w.startswith('fingers')) and not any(w.startswith(e) for e in excuse)]
    if wrong:
        print('ANATOMY wrong:', '; '.join(wrong), flush=True)
        if not os.environ.get('LOOK'): raise SystemExit('Fix the body before baking it. See docs/proporciones-humanas.md')
def rich(times, *jobs):
    """These pieces take `times` more of the picture, and then nobody counts on `focus`. Small drawings need 2, and hair does with .5."""
    def more(j):
        def f(): m = j() if callable(j) else j; m.fine = times; return m
        return f
    return [more(j) for j in jobs]
def hollow(m, k=1.0, reach=10):
    """The drawing of the volume on pale skin: every hollow goes brown and then to ink, every ridge takes light."""
    b = m.bumps(reach) / (reach * .00012); m.paint('#63463f', .80 * k * smooth(-b, .10, .95)); m.paint('#24171a', .85 * k * smooth(-b, .85, 2.0)); m.rgb *= (1 + .16 * k * smooth(b, .10, .8))[:, None]; return m
def mould(m):
    """The big shades: under the breast, between the arm and the trunk and on the flanks."""
    b = m.bumps(34) / .0105; m.paint('#7b5f55', .80 * smooth(-b, .05, .65)); m.paint('#3a272a', .60 * smooth(-b, .60, 1.4)); m.rgb *= (1 + .14 * smooth(b, .10, .8))[:, None]; low = smooth(m.n[:, 1], -.05, -.65); m.paint('#6d5450', .45 * low); return m
class Field:
    """A value known at some points, read anywhere near them: averaged in small boxes that fill their empty neighbours."""
    def __init__(self, v, x, lo, hi, box=.007):
        self.lo, self.box = A(lo), box; n = np.ceil((A(hi) - self.lo) / box).astype(int) + 2; i = np.clip(((v - self.lo) / box + .5).astype(int), 0, n - 1); i = np.ravel_multi_index(i.T, n); w = np.bincount(i, minlength=n.prod()).reshape(n).astype(np.float32); d = np.stack([np.bincount(i, x[:, k], n.prod()).reshape(n) for k in range(x.shape[1])], -1).astype(np.float32)
        for _ in range(9):
            a, b = d.copy(), w.copy()
            for ax in range(3):
                for s in (1, -1): a += .25 * np.roll(d, s, ax); b += .25 * np.roll(w, s, ax)
            k = b.max(); d, w = a / k, b / k
        self.d = d / np.maximum(w, 1e-12)[..., None]
    def at(self, v):
        q = np.clip((v - self.lo) / self.box, 0, np.array(self.d.shape[:3]) - 1.001); c = q.astype(int); f = (q - c).astype(np.float32); out = 0
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1): out = out + self.d[c[:, 0] + i, c[:, 1] + j, c[:, 2] + k] * ((f[:, 0] if i else 1 - f[:, 0]) * (f[:, 1] if j else 1 - f[:, 1]) * (f[:, 2] if k else 1 - f[:, 2]))[:, None]
        return out
def bust(B, skin, on_trunk=None, on_arm=None, sculpt=None, room=(.41, .20), out=.50, slim=None):
    """A bare trunk: neck, trunk and arms in one skin, so that the arm is born from the breast and the back. With the trunk and the arms of a dressed body one beside the other, the shoulder is that of a doll. `skin` paints it whole; `on_trunk` and `on_arm(side, name)` draw on it, measured on the body with its arms down. The clay is made with the arms away from the body, and they come down at the end. The muscles are clay too: breast, deltoid in three, lats, four rows of belly and the stones of the flanks. For another build, `sculpt(c, reach, arm)` makes them all: `reach(a, y)` is the skin at an angle of the trunk and `arm(s)` gives the way to a point of the arm, whole and by the shoulder. `room` is half the width and the depth of the clay, and `out` how far the arms are from the body while it is made, in radians: the less, the better the shoulder keeps its shape when they come down. `slim` is the most that the bare arm measures from its axis at each height, (y, radius): a thick limb of the kit brings a shoulder like a bell, that no muscle over it can hide."""
    def f():
        build = gk.live(); kits = {}; bare = lambda m, *_: m
        T = trunk(B, bare, after=lambda q: kits.__setitem__('t', q.v.copy()), muscle=0)[0](); arms = {}
        for s, n in ((1, 'L'), (-1, 'R')): a = arm_(B, s, n, bare, muscle=0)(); q = gk.settle(gk.long_arms(a), build); arms[s] = (q, a.v.copy())
        J = gk.joints(); ax, ay, az = J['armL']; ey = J['elbowL'][1]; lo, hi = A(-room[0], .955, -room[1]), A(room[0], 1.70, room[1]); OUT = out
        def away(v, s, back=1.0): R = turn(0, 0, s * OUT * back); c_ = A(s * ax, ay, az); return (c_ + (A(v) - c_) @ R.T).astype(np.float32)
        for s in (1, -1):
            q, kit = arms[s]
            if slim: a_ = q.v - A(s * ax, 0, az); r = np.hypot(a_[:, 0], a_[:, 2]); most = np.interp(q.v[:, 1], *zip(*slim)); f = np.where(r > most * .8, (most * .8 + .2 * most * np.tanh((r - most * .8) / (.2 * most))) / np.maximum(r, 1e-6), 1); q.v = np.stack([s * ax + a_[:, 0] * f, q.v[:, 1], az + a_[:, 2] * f], 1).astype(np.float32)
            q.v = away(q.v, s); q._n = None
        def level(m):
            c = Clay(lo, hi, .0021); g = vdb.FloatGrid.createLevelSetFromPolygons((m.v - c.lo).astype(np.float32), quads=m.q.astype(np.uint32), transform=vdb.createLinearTransform(c.vox), halfWidth=20); g.copyToArray(c.d); return c
        c = level(T); trunk_d = c.d.copy(); arm_d = np.minimum(level(arms[1][0]).d, level(arms[-1][0]).d); melt = lambda a, b, k: (lambda h: a + (b - a) * h - k * h * (1 - h))(np.clip(.5 + .5 * (a - b) / k, 0, 1)); c.d = melt(c.d, arm_d, .026).astype(np.float32)
        def reach(a, y, cz=-.012):
            """The skin in a direction from the axis of the trunk."""
            d = np.arange(.03, room[1], .001); q = np.stack([math.sin(a) * d, np.full(len(d), y), cz + math.cos(a) * d], 1); i = np.clip(((q - c.lo) / c.vox + .5).astype(int), 0, c.n - 1); k = np.flatnonzero(trunk_d[i[:, 0], i[:, 1], i[:, 2]] > 0); h = d[k[0]] if len(k) else d[-1]; return A(math.sin(a) * h, y, cz + math.cos(a) * h)
        edges = []
        if sculpt: sculpt(c, reach, lambda s: (lambda *v: away(v, s), lambda *v: away(v, s, .6)))
        for s in (1, -1) if not sculpt else ():
            X = s * ax; D = turn(0, 0, s * OUT); D_ = turn(0, 0, s * OUT * .6); on = lambda *v, s=s: away(v, s); on_ = lambda *v, s=s: away(v, s, .6)
            c.add(ball((s * .070, 1.462, reach(s * .55, 1.462)[2] - .019), (.076, .052, .036), turn(0, s * .32, s * .16)), k=.026)                                                     # the breast
            c.add(limb([(s * .050, 1.478, reach(s * .5, 1.478)[2] - .024), (s * .104, 1.482, .044), on_(X + s * .004, ay - .050, .020)], [.028, .031, .018]), k=.018)                  # and its way to the arm
            edge = [reach(s * a_, y_) for a_, y_ in ((.06, 1.420), (.30, 1.411), (.62, 1.413), (.95, 1.428), (1.18, 1.450))]; edges.append(limb(edge, [.0025, .0050, .0055, .0050, .0020]))
            c.add(ball(on_(X + s * .006, ay - .012, -.008), (.042, .055, .046), D_), k=.020); c.add(ball(on_(X + s * .012, ay - .026, .024), (.024, .060, .022), D_ @ turn(.20, 0, s * .16)), ball(on_(X + s * .030, ay - .026, -.008), (.022, .066, .025), D_ @ turn(0, 0, s * .10)), ball(on_(X + s * .012, ay - .028, -.040), (.024, .056, .022), D_ @ turn(-.22, 0, s * .14)), k=.012)   # deltoid
            c.add(limb([(X - s * .010, 1.440, -.040), (s * .124, 1.370, -.034), (s * .104, 1.290, -.024), (s * .086, 1.225, -.018)], [.024, .032, .024, .010]), k=.022)               # lat
            m_ = (ay + ey) / 2; c.add(ball(on(X - s * .003, m_ - .014, az + .026), (.0215, .068, .021), D), k=.008); c.add(ball(on(X + s * .013, m_ + .004, az - .028), (.0185, .072, .021), D), ball(on(X - s * .015, m_ - .012, az - .024), (.016, .064, .018), D), k=.007)   # biceps and triceps
            c.add(ball(on(X + s * .017, ey - .038, az + .012), (.0175, .062, .021), D), ball(on(X - s * .012, ey - .042, az + .006), (.0170, .058, .021), D), k=.009)                               # forearm
            c.cut(limb([on(X + s * .030, m_ + .030, az + .006), on(X + s * .026, m_ - .050, az + .004)], [.002, .003]), k=.012)
        g = np.random.default_rng(5); c.cut(*edges, k=.012)
        for i in range(4 if not sculpt else 0):                                                                       # the belly, row by row
            y = 1.382 - .0400 * i
            for s in (1, -1): y_ = y + g.uniform(-.004, .004); a = s * g.uniform(.27, .31); q = reach(a, y_); w = (.027, .030, .029, .026)[i]; c.add(ball((s * (w + .0025), y_, q[2] - .0085), (w, .0205 + g.uniform(0, .0025), .0150), turn(0, s * .22, s * g.uniform(-.14, .06))), k=.0042)
        for col, (a, n, r_) in enumerate(((.66, 5, 1.0), (.98, 5, .96), (1.28, 5, .90), (1.58, 4, .80)) if not sculpt else ()):      # the flanks, stones that fall towards the belly
            for i in range(n):
                for s in (1, -1): y = 1.372 + .012 * col - .0335 * i + (.016 if col % 2 else 0) + g.uniform(-.004, .004); b = s * (a + g.uniform(-.05, .05)); q = reach(b, y); o = q - A(0, y, -.012); o = o / np.linalg.norm(o); c.add(ball(q - o * .0062, (.0205 * r_ * g.uniform(.88, 1.12), .0155 * r_ * g.uniform(.9, 1.15), .0115 * r_), turn(0, b, 0) @ turn(0, 0, s * g.uniform(.45, .75))), k=.0042)
        m = c.skin().relax(1); m.v = m.v[:]; far = Field(np.concatenate([arms[1][0].v, arms[-1][0].v]), np.concatenate([arms[1][1] - arms[1][0].v, arms[-1][1] - arms[-1][0].v]), lo - .02, hi + .02); near = Field(T.v, np.concatenate([kits['t'] - T.v, np.stack([T.w[k] for k in ('head', 'torso', 'waist', 'hips')], 1)], 1), lo - .02, hi + .02)
        i = np.clip(((m.v - c.lo) / c.vox + .5).astype(int), 0, c.n - 1); gap = trunk_d[i[:, 0], i[:, 1], i[:, 2]] - arm_d[i[:, 0], i[:, 1], i[:, 2]]; arm = smooth(gap, -.020, .030)
        if sculpt: arm = arm * smooth((np.abs(m.v[:, 0]) - ax) * .80 + (ay - m.v[:, 1]) * .60, -.060, .050)      # the cap of the shoulder goes with the arm, and the trapezius stays on the back
        arm = m.spread(arm.astype(np.float32), 26 if sculpt else 14); own = smooth(gap, -.004, .006); side = m.v[:, 0] > 0; body = near.at(m.v)
        skin(m)
        def drawn(kit, paint, mask):
            """Draws in the old frame of a piece, where its drawings were measured."""
            k = Mesh(kit.astype(np.float32), m.q); k._n = m.n; k.rgb, k.orm = m.rgb.copy(), m.orm.copy(); was = k.v; paint(k); h = np.einsum('ij,ij->i', k.v - was, m.n); m.rgb = lerp(m.rgb, k.rgb, mask[:, None]).astype(np.float32); m.orm = lerp(m.orm, k.orm, mask[:, None]).astype(np.float32); return h * mask
        h = drawn(m.v + body[:, :3], on_trunk or (lambda m: None), 1 - own); kit = m.v + far.at(m.v)
        for s, n in ((1, 'L'), (-1, 'R')): h = h + drawn(kit, on_arm(s, n) if on_arm else (lambda m: None), own * (side if s > 0 else ~side))
        m.push(np.clip(h, -.003, .003) * (0 if slim else 1)); y = kit[:, 1]; down = np.where(side[:, None], away(m.v, 1, -1), away(m.v, -1, -1)); m.v = lerp(m.v, down, arm[:, None]).astype(np.float32); m._n = None; low = smooth(y, EL + .035, EL - .030); m.w = {}
        for j, k in enumerate(('head', 'torso', 'waist', 'hips')): m.w[k] = np.clip(body[:, 3 + j], 0, 1) * (1 - arm)
        for n, on in (('L', side), ('R', ~side)): m.w['arm' + n] = arm * (1 - low) * on; m.w['elbow' + n] = arm * low * on
        for k in m.w: m.w[k] = m.w[k].astype(np.float32)
        m.final = True; return m
    return f
def sleeves(m, cut, over=.005):
    """The skin of a bust in two: the forearms apart from the rest. With the arms down they touch the hips, and what is as near to one as to the other would be sewn to both when the light mesh reads its weights: a ribbon that crosses the body as soon as the arm goes up.
    `cut` is a height of the finished body, under the elbow and better under a bandage. Both pieces keep their normals and overlap by `over` on each side."""
    y = m.v[:, 1]; own = m.w['elbowL'] + m.w['elbowR'] > .5; face = own[m.q].all(1); low = y[m.q].max(1) < cut
    if (own[m.q].any(1) & ~face & low).any(): raise SystemExit('The clay of the arm is already one with the body under the cut')
    out = []
    for on in (~(face & (y[m.q].max(1) < cut - over)), face & (y[m.q].min(1) < cut + over)):
        used, short = np.unique(m.q[on], return_inverse=True); o = Mesh(m.v[used], short.reshape(-1, 4)); o._n, o.rgb, o.orm = m.n[used], m.rgb[used], m.orm[used]; o.w = {k: w[used] for k, w in m.w.items()}; o.final = True; out.append(o)
    return out
def arc(bend, hook=0.0, from_=.70, to=1.29, home=ARMA, straight=()):
    """A curved weapon, sculpted straight and bent at the end, haft included, as one arc: a sword that only bends in its blade looks broken. `bend` are radians for each metre and `hook` those that the last third adds.
    Returns `bow(s, x)`, where a point goes, and `arched(job)`, that bends a piece. What hangs (`straight`: joint -> height of its ring) only moves with its ring."""
    S = np.linspace(-.40, 1.40, 721); a_ = bend * S + hook * np.clip((S - from_) / (to - from_), 0, 1.2) ** 1.5; P_ = np.cumsum(np.stack([-np.sin(a_), np.cos(a_)], 1), 0) * (S[1] - S[0]); P_ -= P_[160]   # 160 is where the hand is
    def bow(s, x=0.0): a = np.interp(s, S, a_); return np.interp(s, S, P_[:, 0]) + x * np.cos(a), np.interp(s, S, P_[:, 1]) + x * np.sin(a)
    def arched(job):
        def f():
            m = job() if callable(job) else job; v = m.v.copy(); ring_ = next((y for k, y in dict(straight).items() if k in m.w), None)
            if ring_ is not None: a, b = bow(ring_); v[:, 0] += a; v[:, 1] += b - ring_
            else: a, b = bow(v[:, 1] - home[1], v[:, 0] - home[0]); v[:, 0], v[:, 1] = home[0] + a, home[1] + b
            m.v = v.astype(np.float32); m._n = None; return m
        return f
    return bow, arched
def bake(name, design, tris=70000, size=2560, hang=None, rough=False, focus=((-.13, 1.56, -.16), (.13, 1.92, .14), 1.8), free=False, gap=.0035):
    """`free` measures the hollows with the forearms away from the hips: without it, pale arms that hang by the body come out dark in the game.
    `gap` is the room between the cut-outs of the picture: with hundreds of loose tufts use .0012 and give them `rich(.35, ...)`, or they take nearly all of it.
    LOOK=<folder> draws the clay there: one.png from the angle of the picture, body.png from four sides and near.png, the head. Without it, the body is saved."""
    out = sys.argv[sys.argv.index('--') + 1]; view = os.environ.get('LOOK'); conf = sheet_of(name); clock = time.time()
    HANG.update(hang or {}); jobs = design(); build = gk.live(); raw = crew(*[j if callable(j) else (lambda j=j: j) for j in jobs]); fine = np.array([getattr(m, 'fine', 1.) for m in raw]); parts = [m if set(m.w) & apart_of() else gk.rest(settle(m if getattr(m, 'final', False) else long_arms(m), build)) for m in raw]
    for m in parts: m.w = {('arm' + k[3:] if k[:3] == 'pad' else k): w for k, w in m.w.items()}
    print('PANEL', name, len(parts), sum(len(m.v) for m in parts), round(time.time() - clock), flush=True); check_body(parts, build); shiden.gloss = light_of(conf)
    if view:
        some = posed([m for m in parts if not set(m.w) & apart_of(conf)], conf); a = conf.get('view', [.4, .03]); which = os.environ.get('ONLY', 'one body near').split()
        body = [m for m in some if not set(m.w) & apart_of()]
        extra = conf.get('headroom', 0)
        if 'one' in which: sheet(f'{view}/one.png', join(*some), (tuple(a),), (-.12, .96 + extra / 2, 0), 2.10 + extra, (1300, 1300))
        if 'body' in which: sheet(f'{view}/body.png', join(*some), ((0, .03), (.70, .04), (1.57, .04), (3.14, .06)), (0, .95 + extra / 2, 0), 1.25 + extra * .625, (2400, 960))
        if 'near' in which: sheet(f'{view}/near.png', join(*[m for m in body if m.v[:, 1].max() > 1.30]), ((0, .02), (.60, .05), (1.57, .05)), (0, 1.62, .02), .56, (1500, 520))
    else:
        used = {k for m in parts for k in m.w}; J = joints_of(); need = {k for k in used} | {'hips', 'waist', 'torso', 'head', *(a + n for n in 'LR' for a in ('arm', 'elbow', 'hand', 'hip', 'knee', 'ankle', 'toe'))}
        of = [max(m.w, key=lambda k: float(np.mean(m.w[k]))) for m in parts]; away = [((.6 if k[-1] == 'L' else -.6) if free and k[:-1] in ('elbow', 'hand', 'curl', 'tip', 'thumb') else 0, 0, 0) for k in of]
        cast(out, name, join(*parts), {k: at(*v) for k, v in J.items() if k in need}, tris=tris, size=int(os.environ.get('PAGE', size)), reach=.008, dark=.12, apart=True, flat=1.38, shade=True, focus=None if np.ptp(fine) else focus, fine=fine if np.ptp(fine) else None, rough=rough, away=away if free else None, gap=gap)
    print('TRIANGLES done', round(time.time() - clock), flush=True)
