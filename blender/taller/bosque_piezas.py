# What lies about in the wild: rocks, trunks, stumps and what is left of old walls, lamps and beasts. Each one is a
# solid of clay (clay.py), worn, chipped and buried a little, then thinned to a light mesh that keeps the soft normals,
# the hollows (ambient occlusion) and the dyes of the carving. All go to one file, piezas.bin. src/wild-stuff.ts reads it.
#   rocks have a radius of 1 and their middle at 0. The rest are in metres and stand on y = 0, with a part below it.
# aKind: 0 living rock, 1 dressed stone, 2 plain dye (bone, caps), 3 bark, 4 bare wood
from clay import *

G = np.random.default_rng
def tone(m, kind, rgb=(1, 1, 1)): m.kind = np.full(len(m.v), kind, np.float32); m.rgb[:] = rgb; return m
def worn(m, amp=.02, freq=3., seed=0, flakes=.5):
    """Weather: broad dents, sheets that came off and grit."""
    f = fbm(m.v, freq, 4, seed); s = np.floor(fbm(m.v, freq * .8, 3, seed + 5) * 5) / 5; return m.push(amp * (f + flakes * s))
def bedded(m, amp, tilt, count, seed):
    """Ledges: the strata of the rock come forward and back."""
    y = m.v @ A(tilt) * count + fbm(m.v, 1.1, 3, seed) * .9; k = np.floor(y); u = y - k; h = _pick(k, seed); return m.push(amp * (h - .5 + .7 * smooth(u, .75, 1.) * (_pick(k + 1, seed) - h) - .55 * np.exp(-((u - .02) / .09) ** 2)))
def _pick(k, s): return np.modf(np.abs(np.sin(k * 12.9898 + s * 78.233) * 43758.5453))[0].astype(np.float32)


# ------------------------------------------------------------ living rock
def rock(seed, r, planes, tilt, ledges, twin=None, crack=None):
    def make():
        c = Clay((-1.5, -1.3, -1.5), (1.5, 1.4, 1.5), .030); c.add(boulder((0, 0, 0), r, turn(*G(seed).uniform(-.3, .3, 3)), seed, planes, .05, .30))
        if twin: c.add(boulder(twin[0], twin[1], turn(0, seed, .2), seed + 9, 11, .05, .3), k=.02)
        for a, b in crack or []: c.cut(limb([a, (A(a) + A(b)) / 2 + A(.06, 0, .05), b], [.05, .035, .012]), k=.05)
        m = c.skin(); worn(m, .055, 1.6, seed, .7); bedded(m, .050, tilt, ledges, seed); worn(m, .016, 6, seed + 3, .6); m = tone(m, 0); m.clay = c; return m
    return make, (110, 420, 1300)
def spire(seed, lean):
    def make():
        c = Clay((-1.6, -3.4, -1.6), (1.6, 3.6, 1.6), .045)
        for i, y in enumerate((-2.2, -.6, 1.0, 2.35)): c.add(boulder((lean * y * .10 + .10 * (-1) ** i, y, .08 * (-1) ** (i // 2)), (1.02 - .16 * i, 1.35, .95 - .14 * i), turn(.06 * i, seed + i * 1.3, .05), seed + i, 12, .06, .26), k=.05)
        m = c.skin(); worn(m, .07, 1.1, seed, .7); bedded(m, .075, (.10, 1, .13), 2.6, seed); worn(m, .020, 5, seed + 3, .6); m = tone(m, 0); m.clay = c; return m
    return make, (160, 620, 1700)


# ------------------------------------------------------------ dressed stone
def blocks(c, plan, seed, soft=.035):
    g = G(seed)
    for x, y, z, w, h, d in plan: c.add(slab((x, y, z), (w, h, d), turn(*(g.normal(0, .035, 3))), soft), k=.008)
def finish(c, amp, seed, kind=1, rgb=(1, 1, 1), freq=3.): m = c.skin(); worn(m, amp, freq, seed); worn(m, amp * .4, freq * 3.6, seed + 4, .3); m = tone(m, kind, rgb); m.clay = c; return m

def muro(seed, length, tops):
    """A wall of fitted stones that lost its upper courses. `tops`: height left at even steps along it."""
    def make():
        g = G(seed); c = Clay((-length / 2 - .5, -.45, -1.0), (length / 2 + .5, max(tops) + .5, 1.3), .028); plan, y = [], -.35
        while y < max(tops):
            h = g.uniform(.26, .40); x = -length / 2 + g.uniform(-.2, .1)
            while x < length / 2:
                w = g.uniform(.38, .82); mid = x + w / 2
                if y + h * .6 < np.interp(mid / length + .5, np.linspace(0, 1, len(tops)), tops): plan.append((mid, y + h / 2, .10 * g.normal() - .10 * y, w - .02, h - .015, g.uniform(.62, .80)))
                x += w
            y += h
        blocks(c, plan, seed, .05)
        for _ in range(7): c.add(boulder((g.uniform(-length / 2, length / 2), .04, g.choice([-1, 1]) * g.uniform(.55, .85)), g.uniform(.12, .26), turn(*g.uniform(0, 3, 3)), int(g.integers(99)), 10, .03), k=.01)
        return finish(c, .018, seed)
    return make, (2300,)

def post(c, a, b, r, sides=8, foot=0.):
    """An octagonal shaft from a to b."""
    a, b = A(a), A(b); R = aim(b - a); L = float(np.linalg.norm(b - a)); mid = (a + b) / 2; N = [(math.cos(k * math.tau / sides), math.sin(k * math.tau / sides)) for k in range(sides)]
    def f(x, y, z):
        u, v, w = x - mid[0], y - mid[1], z - mid[2]; q = [R[0, i] * u + R[1, i] * v + R[2, i] * w for i in range(3)]; d = np.abs(q[1]) - L / 2
        for n in N: d = np.maximum(d, n[0] * q[0] + n[1] * q[2] - r * (1 + foot * (.5 - q[1] / L)))
        return d
    e = np.abs(R) @ A(r * 1.2, L / 2, r * 1.2); return Shape(f, mid - e, mid + e)
def broken(p, n, seed, amp=.10):
    """Everything on the far side of a rough break."""
    p, n = A(p), A(n) / np.linalg.norm(n)
    def f(x, y, z):
        s = np.broadcast_shapes(x.shape, y.shape, z.shape); q = np.stack([np.broadcast_to(v, s).ravel() for v in (x, y, z)], 1); return (-(q - p) @ n + amp * fbm(q, 3.5, 3, seed)).reshape(s).astype(np.float32)
    return Shape(f, p - 3, p + 3)

def columna():
    c = Clay((-.75, -.4, -.75), (.75, 2.9, .75), .022); c.add(slab((0, -.02, 0), (1.12, .42, 1.12), turn(.03, .1, .02), .04), k=0).add(ball((0, .24, 0), (.47, .16, .47)), k=.03); c.add(post(c, (0, .1, 0), (.10, 2.75, .05), .27, foot=.10), k=.02)
    for y in (.62, 1.52): c.cut(limb([(.42 * math.cos(a) + .035 * y, y, .42 * math.sin(a)) for a in np.linspace(0, 6.3, 14)], .135), k=.02)
    c.cut(broken((0, 2.25, 0), (.5, 1, .2), 3, .16), k=.02).cut(broken((.27, 1.3, .1), (1, .12, .3), 5, .10), k=.02); return finish(c, .013, 11)
def tambores():
    c = Clay((-1.7, -.35, -1.), (1.9, .85, 1.1), .024)
    c.add(post(c, (-1.45, .16, .25), (-.10, .20, -.12), .28), k=0).cut(broken((-.12, .2, -.1), (1, 0, -.2), 3, .12), k=.02).cut(broken((-1.42, .2, .2), (-1, .2, 0), 8, .08), k=.02)
    d = Clay((-1.7, -.35, -1.), (1.9, .85, 1.1), .024); d.add(post(d, (.35, .12, .10), (1.45, .17, .62), .27), k=0).cut(broken((.38, .1, .1), (-1, .3, -.2), 4, .14), k=.02); c.d = np.minimum(c.d, d.d)
    c.add(slab((.9, .02, -.55), (.80, .24, .62), turn(.16, .5, -.12), .04), k=0)
    for i, (x, z, r) in enumerate([(.1, .5, .15), (-.5, -.6, .19), (1.6, .1, .13), (.3, -.4, .10), (-1.2, .8, .12)]): c.add(boulder((x, .02, z), r, turn(i, i, i), i, 10, .03), k=0)
    return finish(c, .014, 12)
def farol():
    """A stone lantern knocked down: the foot still stands, the lamp and its roof lie beside it."""
    c = Clay((-1.05, -.35, -1.1), (1.75, 1.75, 1.2), .021); c.add(post(c, (0, -.2, 0), (0, .17, 0), .52, 6), k=0).add(ball((0, .20, 0), (.42, .13, .42)), k=.02).add(post(c, (0, .1, 0), (.03, 1.12, .02), .165, 12), k=.02)
    for y in (.38, .68, .98): c.add(limb([(.17 * math.cos(a), y, .17 * math.sin(a)) for a in np.linspace(0, 6.3, 12)], .032), k=.02)
    c.add(post(c, (.02, 1.10, .02), (.03, 1.30, .02), .36, 6, -.30), k=.02).cut(broken((-.12, 1.2, .1), (-1, .45, .5), 2, .09), k=.015)
    R = turn(.5, .4, 1.15); at = A(.98, .30, .42); box = post(c, at - R @ A(0, .21, 0), at + R @ A(0, .21, 0), .27, 6); c.add(box, k=0); c.cut(slab(at, (.26, .26, .9), R, .02), slab(at, (.9, .26, .22), R, .02), k=.015)
    R = turn(-.32, .2, .20); at = A(.55, .16, -.62)
    def roof(x, y, z):
        u, v, w = x - at[0], y - at[1], z - at[2]; q = [R[0, i] * u + R[1, i] * v + R[2, i] * w for i in range(3)]; a = np.arctan2(q[2], q[0]); r = np.hypot(q[0], q[2]) * np.cos(np.mod(a, math.pi / 3) - math.pi / 6); edge = np.abs(np.mod(a + math.pi / 6, math.pi / 3) - math.pi / 6)
        top = .30 - .50 * r + .33 * r * r * 1.5 + .10 * np.clip(.18 - edge, 0, 1) * r * 3; return np.maximum(np.maximum(r - .56, (q[1] - top) * .8), -q[1] - .02 + .10 * r * 0)
    c.add(Shape(roof, at - .75, at + .75), k=0).add(ball(at + R @ A(0, .34, 0), .10), k=.03); return finish(c, .010, 13, freq=4.)
def estela():
    c = Clay((-.85, -.35, -.6), (.85, 2.2, .75), .020); R = turn(-.09, .1, .10); c.add(slab((0, .0, 0), (1.25, .42, .85), turn(.02, .1, -.03), .06), k=0); c.add(slab((-.08, 1.08, 0), (.78, 2.0, .24), R, .05), k=.01); g = G(4)
    for row in range(5):                                                 # worn strokes of a name nobody reads any more
        for col in (-1, 1):
            if row == 4 and col == 1: continue
            o = A(col * .16, 1.72 - row * .32, 0)
            for _ in range(5): h = g.random() < .55; e = A(g.uniform(.05, .09), 0, 0) if h else A(g.uniform(-.03, .03), g.uniform(.05, .10), 0); q = A(*g.uniform(-.06, .06, 2), .135); c.cut(limb([A(-.08, 0, 0) + R @ (o + q - e), A(-.08, 0, 0) + R @ (o + q + e)], .015), k=.008)
    c.cut(broken((.32, 1.85, 0), (1, .9, 0), 7, .10), k=.015); return finish(c, .010, 15, freq=4.)
def peldanos():
    c = Clay((-1.5, -.4, -1.3), (1.5, 1.1, 1.3), .028); g = G(16); plan = []
    for i in range(4):
        x = -1.2
        while x < 1.15: w = min(g.uniform(.6, 1.1), 1.25 - x); plan.append((x + w / 2, i * .19 - .06, .85 - i * .46, w - .02, .36, .50)) if not (i == 3 and x > .4) else None; x += w
    blocks(c, plan, 16, .035); c.cut(broken((1.25, .4, .2), (1, .5, -.2), 3, .15), k=.02)
    for i, (x, z, r) in enumerate([(1.2, -.4, .22), (-1.3, 1.0, .16), (.9, 1.15, .13)]): c.add(boulder((x, .03, z), r, turn(i, i, i), i, 10, .03), k=0)
    return finish(c, .016, 16)
def losas():
    c = Clay((-1.9, -.3, -1.7), (1.9, .5, 1.7), .030); g = G(17)
    for i in range(4):
        for j in range(4):
            if g.random() < .22: continue
            k = g.uniform(.62, .80); c.add(slab((i * .86 - 1.29 + g.normal(0, .05), g.normal(-.04, .035), j * .80 - 1.2 + g.normal(0, .05)), (k, .24, k * g.uniform(.82, 1.)), turn(g.normal(0, .08), g.normal(0, .10), g.normal(0, .08)), .035), k=0)
    return finish(c, .014, 17)
def costillas():
    """The ribs of a great beast that the ground has almost closed over."""
    c = Clay((-1.7, -.4, -2.3), (1.7, 2.1, 2.3), .032)
    for i in range(9): z = -2.0 + i * .5; c.add(ball((.03 * math.sin(i * 2), .10 + .05 * math.sin(i), z), (.17, .15, .19), turn(.1 * math.sin(i), 0, 0)), limb([(0, .1, z), (.03, .42 - .03 * abs(i - 4), z - .16)], [.075, .03]), k=.05)
    for i in range(7):
        z = -1.7 + i * .52; big = 1 - .055 * abs(i - 2.6) ** 1.5; g = G(i)
        for s in (-1, 1):
            cut = 1. if g.random() < .62 else g.uniform(.42, .72); q = [A(s * w * big, h * big, z + dz) for w, h, dz in [(.10, .14, 0), (.62, .30, -.03), (1.08, .78, -.10), (1.10, 1.32, -.20), (.74, 1.76, -.30), (.36, 1.92, -.36)]]; n = max(3, round(len(q) * cut)); c.add(limb(q[:n], np.interp(np.arange(n), [0, 1, 4, 5], [.085, .095, .062, .025]), squash=((0, 0, 1), .62)), k=.03)
    m = c.skin(); worn(m, .010, 5, 18, .3); m = tone(m, 2, (.46, .41, .32)); m.rgb *= (1 + .25 * fbm(m.v, 3, 3, 3))[:, None]; m.clay = c; return m
def setas():
    c = Clay((-.45, -.1, -.45), (.45, .42, .45), .009); g = G(19); caps = []
    for i in range(11):
        r = .33 * math.sqrt((i + .3) / 11); a = i * 2.4; x, z = r * math.cos(a), r * math.sin(a); k = g.uniform(.05, .115) * (1.1 - r); h = g.uniform(.10, .30) * (1.15 - r); top = A(x * 1.12, h, z * 1.12); c.add(limb([(x, -.08, z), top], [k * .22, k * .16]), k=.01); caps.append((top, k))
        c.add(ball(top, (k, k * .58, k), turn(g.normal(0, .15), 0, g.normal(0, .15))), k=.006); c.cut(ball(top - A(0, k * .55, 0), (k * .86, k * .50, k * .86)), k=.006)
    m = c.skin(); m = tone(m, 2, (.42, .34, .24)); up = smooth(m.n[:, 1], -.1, .35); on = np.zeros(len(m.v), np.float32)
    for p, k in caps: d = np.linalg.norm((m.v - p) * A(1, 1.4, 1), axis=1) / k; on = np.maximum(on, smooth(d, 1.3, 1.0) * smooth(m.v[:, 1], p[1] - k * .2, p[1] + k * .1))
    m.paint((.30, .085, .035), on * up * .9); m.paint((.62, .50, .36), on * up * smooth(fbm(m.v, 45, 2, 3), .35, .5) * .8); m.clay = c; return m


# ------------------------------------------------------------ wood. The axis of the bark: `along` runs up the trunk, `around` closes on whole turns
def barked(m, line, r, bare, seed, ridge=.016):
    """Bark over a trunk that follows `line`, except where `bare` (0 to 1 per vertex) shows the wood."""
    p = np.asarray(line, np.float32); best = np.full(len(m.v), 9, np.float32); u = np.zeros(len(m.v), np.float32); w = u.copy(); start = 0.
    for a, b in zip(p[:-1], p[1:]):
        e = b - a; L = float(np.linalg.norm(e)); R = aim(e); t = np.clip((m.v - a) @ e / L ** 2, 0, 1); q = m.v - a - t[:, None] * e; d = np.linalg.norm(q, axis=1); near = d < best; best = np.where(near, d, best); w = np.where(near, start + t * L, w); u = np.where(near, np.arctan2(q @ R[:, 2], q @ R[:, 0]) / math.tau + .5, u); start += L
    m.uv = np.stack([u * max(1, round(math.tau * r)), w / 2], 1); m.push(ridge * (1 - bare) * fbm(np.stack([np.cos(u * math.tau) * r * 7, w * 1.3, np.sin(u * math.tau) * r * 7], 1), 1., 3, seed)); m.kind = np.where(bare > .5, 4, 3).astype(np.float32); m.rgb[:] = 1
    m.paint((1.55, 1.18, .80), bare); return m
def tronco(seed, length, r, hollow):
    def make():
        g = G(seed); line = [(-length / 2 + length * t, r * .62 + .06 * math.sin(t * 5 + seed), .16 * math.sin(t * 3.1 + seed)) for t in np.linspace(0, 1, 7)]; c = Clay((-length / 2 - .5, -.35, -1.3), (length / 2 + .5, 1.7, 1.3), .024 if length > 4 else .020)
        c.add(limb(line, np.linspace(r, r * .72, 7)), k=0); core = [A(*line[2])]
        for i in range(5):
            t = g.uniform(.15, .85); at = A(*(np.array(line[0]) + (np.array(line[-1]) - line[0]) * t)); a = g.uniform(-.2, 3.3); d = A(.45, math.sin(a), math.cos(a)); L = g.uniform(.35, .95); c.add(limb([at, at + d * L * .6, at + d * L + A(0, .05, 0)], [r * .42, r * .24, r * .15]), k=.10)
        end, back = A(*line[-1]), A(*line[0]); c.cut(broken(end - A(.25, 0, 0), (1, .25, .3), seed, .34), k=.015); c.cut(broken(back + A(.10, 0, 0), (-1, .1, 0), seed + 1, .06), k=.015)
        if hollow: c.cut(limb([back - A(.4, 0, 0), back + A(.6, 0, 0), back + A(1.5, .02, 0)], [r * .74, r * .66, r * .3]), k=.03); c.cut(ball(back + A(1.5, r * .9, .1), (.55, .18, .16)), k=.05)
        m = c.skin(); x = m.v[:, 0]; radial = np.hypot(m.v[:, 1] - r * .62, m.v[:, 2] - np.interp(x, [q[0] for q in line], [q[2] for q in line])); inner = smooth(radial, np.interp(x, [-length / 2, length / 2], [r, r * .72]) * .93, np.interp(x, [-length / 2, length / 2], [r, r * .72]) * .80) * smooth(np.abs(x), length / 2 - .75, length / 2 - .55); inside = smooth(radial, r * .80, r * .74) * (x < 0)
        m = barked(m, line, r, np.maximum(inner, inside), seed); m.paint((.62, .44, .30), inside * .8); m.clay = c; return m
    return make, (1500,)
def tocon(seed, r, h, burst):
    def make():
        g = G(seed); c = Clay((-r * 3.2, -.4, -r * 3.2), (r * 3.2, h + 1.1 * burst + .3, r * 3.2), .022); c.add(limb([(0, -.3, 0), (0, h * .4, 0), (.04, h + burst + .2, 0)], [r * 1.25, r * 1.02, r * .92]), k=0)
        for i in range(7): a = i * math.tau / 7 + g.uniform(-.25, .25); d = A(math.cos(a), 0, math.sin(a)); L = r * g.uniform(1.9, 2.8); c.add(limb([d * r * .5 + A(0, h * .42, 0), d * r * 1.25 + A(0, h * .10, 0), d * L + A(0, -.22, 0)], [r * .40, r * .30, r * .12]), k=.10)
        if burst:
            def teeth(x, y, z): s = np.broadcast_shapes(x.shape, y.shape, z.shape); X, Y, Z = (np.broadcast_to(q, s).ravel() for q in (x, y, z)); q = np.stack([X * 9, Y * .5, Z * 9], 1); return ((h + burst * (.55 + .75 * fbm(q, 1., 3, seed) + .55 * X / r)) - Y).reshape(s).astype(np.float32) * .5
            c.cut(Shape(teeth, (-3, h - .5, -3), (3, h + burst + 2, 3)), k=.01)
        else: c.cut(broken((0, h, 0), (.10, 1, .06), seed, .035), k=.015)
        m = c.skin(); rad = np.hypot(m.v[:, 0], m.v[:, 2]); bare = smooth(rad, r * .97, r * .84) * smooth(m.v[:, 1], h * .55, h * .75); m = barked(m, [(0, -.3, 0), (0, h + burst + .3, 0)], r, bare, seed)
        if not burst: m.push(.010 * bare * (np.sin(rad * 95 + 2 * fbm(m.v, 2, 2, 3)) * .5 - 6 * np.exp(-((np.mod(np.arctan2(m.v[:, 2], m.v[:, 0]) * 1.1, 1) - .5) / .03) ** 2) * rad)); m.rgb *= (1 - bare * .35 * (np.sin(rad * 95 + 2 * fbm(m.v, 2, 2, 3)) > 0))[:, None]
        m.paint((.55, .42, .32), bare * smooth(rad, r * .35, 0) * .8); m.clay = c; return m
    return make, (1300,)
def seco():
    """A dead tree, white where the bark has fallen."""
    g = G(23); line = [(0, -.3, 0), (.06, 1.1, .05), (-.10, 2.3, .10), (.12, 3.5, 0), (.05, 4.7, -.15), (.35, 5.7, -.2)]; c = Clay((-2.3, -.4, -2.3), (2.4, 6.1, 2.3), .040); c.add(limb(line, [.42, .29, .25, .18, .11, .04]), k=0)
    for i in range(6): a = i * 1.05; d = A(math.cos(a), 0, math.sin(a)); c.add(limb([d * .16 + A(0, .4, 0), d * .5 + A(0, .06, 0), d * 1.0 + A(0, -.25, 0)], [.17, .12, .05]), k=.10)
    for i in range(9):
        y = 1.7 + i * .42; a = i * 2.4; at = A(np.interp(y, [q[1] for q in line], [q[0] for q in line]), y, np.interp(y, [q[1] for q in line], [q[2] for q in line])); d = A(math.cos(a), .25, math.sin(a)); L = g.uniform(.9, 1.9) * (1.2 - i * .08); k1 = at + d * L * .45 + A(0, .1, 0); k2 = at + d * L + A(0, .55, 0); c.add(limb([at, k1, k2], [.095, .065, .024]), limb([k1, k1 + A(math.cos(a + 1), .3, math.sin(a + 1)) * L * .4], [.045, .020]), k=.05)
    c.cut(ball((.24, 1.75, .24), (.16, .30, .16)), k=.05); m = c.skin(); bare = smooth(fbm(m.v * A(1, .35, 1), 1.3, 3, 8) + m.v[:, 1] * .10, .15, .30); m = barked(m, line, .30, bare, 23, .012); m.rgb *= (1 - .25 * bare)[:, None]; m.clay = c; return m
def carro():
    """What is left of a cart: a wheel leaning on its bed and a few boards."""
    c = Clay((-1.5, -.2, -1.2), (1.5, 1.35, 1.2), .020); g = G(24); R = turn(.10, .35, .34); at = A(-.55, .52, .30)
    c.add(limb([at + R @ A(0, .62 * math.sin(a), .62 * math.cos(a)) for a in np.linspace(0, 5.35, 22)], .050, squash=((1, 0, 0), 1.)), k=0).add(limb([at - R @ A(.13, 0, 0), at + R @ A(.13, 0, 0)], .11), k=.02)
    for i in range(8):
        if i not in (2, 5): a = i * math.tau / 8; c.add(limb([at, at + R @ A(0, .60 * math.sin(a), .60 * math.cos(a))], [.034, .026]), k=.015)
    for i in range(5): c.add(slab((.35 + .05 * g.normal(), .20 + .05 * i * .6, -.55 + i * .25), (1.75 * g.uniform(.6, 1.), .045, .20), turn(.02, .06 * g.normal(), .20), .010), k=0)
    c.add(slab((.95, .10, .05), (.09, .12, 1.5), turn(0, .1, 0), .02), slab((-.15, .22, -.02), (.09, .12, 1.4), turn(.08, .1, 0), .02), limb([(-.9, .08, -.75), (.2, .12, -.95), (1.3, .05, -.9)], .045), k=0); m = c.skin(); worn(m, .005, 9, 24, .3); m = tone(m, 4, (.92, .78, .62)); m.uv = np.stack([m.v[:, 2] + m.v[:, 1], m.v[:, 0] / 2], 1); m.clay = c; return m


PIECES = dict(
    roca0=rock(1, (1.0, .86, .92), 13, (.10, 1, -.19), 5, crack=[((-.9, .9, .2), (.5, -.4, .9))]), roca1=rock(2, (1.05, .78, .86), 11, (-.22, 1, .10), 4, ((.52, -.22, .38), (.55, .52, .50))), roca2=rock(3, (.92, .98, .90), 14, (.30, 1, .22), 6, crack=[((.2, 1.1, -.6), (.9, -.5, .3)), ((-.7, .7, .7), (.1, -.2, 1.))]),
    roca3=rock(4, (1.08, .66, .84), 10, (.06, 1, .10), 5, ((-.60, -.10, -.22), (.50, .60, .52))), roca4=rock(5, (.88, .92, 1.0), 12, (-.35, 1, -.12), 5, ((.30, -.35, -.60), (.52, .48, .46))), roca5=rock(6, (.98, .74, .98), 16, (.02, 1, .30), 7),
    aguja0=spire(31, 1.), aguja1=spire(47, -.7),
    muro0=muro(5, 3.4, [.5, 1.5, 1.35, .75, .3]), muro1=muro(8, 4.4, [.2, .55, 1.0, 2.1, 1.9, 1.1]), columna=(columna, (1500,)), tambores=(tambores, (1700,)), farol=(farol, (2000,)), estela=(estela, (1700,)), peldanos=(peldanos, (1400,)), losas=(losas, (1500,)), costillas=(costillas, (2300,)), setas=(setas, (900,)),
    tronco0=tronco(3, 5.2, .40, True), tronco1=tronco(7, 3.2, .30, False), tocon0=tocon(11, .46, .52, 0), tocon1=tocon(12, .40, .70, 1.0), seco=(seco, (1900,)), carro=(carro, (1700,)))


def sky(m, v, n, floor):
    """How open a point is, measured on the clay itself at three reaches."""
    c = m.clay; out = np.ones(len(v), np.float32); size = float(np.ptp(m.v, 0).max())
    for r, k in ((.022, .55), (.06, .55), (.14, .5)):
        q = v + n * r * size; i = np.clip(np.rint((q - c.lo) / c.vox).astype(int), 0, np.array(c.d.shape) - 1); d = c.d[i[:, 0], i[:, 1], i[:, 2]]
        if floor: d = np.minimum(d, q[:, 1] + .01)
        out *= 1 - k * np.clip(1 - d / (r * size), 0, 1)
    return out
def thin(name, m, tris):
    reset(); o = to_blender(name, m.v, m.q); n = len(m.q) * 2
    if n > tris: d = o.modifiers.new('few', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', v); f = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get('vertices', f); return v.reshape(-1, 3), f.reshape(-1, 3)
def bake(name):
    make, lods = PIECES[name]; t = time.time(); m = make(); soft = m.spread(m.n, 3); soft /= np.linalg.norm(soft, axis=1, keepdims=True); tree = BVHTree.FromPolygons(m.v.tolist(), m.q.tolist()); out = []
    for tris in lods:
        v, f = thin(name, m, tris); src = np.array([min(m.q[tree.find_nearest(p)[2]], key=lambda i: float(((m.v[i] - p) ** 2).sum())) for p in v]); n = soft[src]; ao = sky(m, v, n, name[:4] not in ('roca', 'aguj')); rgb, kind = m.rgb[src], m.kind[src]; uv = m.uv[src] if hasattr(m, 'uv') else np.zeros((len(v), 2), np.float32)
        if hasattr(m, 'uv'):                                             # open the bark along one line, or a face would run once round the trunk
            turns = max(1, round(float(np.ptp(m.uv[:, 0])))); u = uv[f, 0]; far = (u.max(1) - u.min(1)) > turns * .5; bad = f[far]; low = uv[bad, 0] < turns * .5; again = np.unique(bad[low]); new = {int(i): len(v) + k for k, i in enumerate(again)}
            f[far] = np.where(low, np.vectorize(lambda i: new.get(int(i), int(i)))(bad), bad) if len(bad) else bad; v, n, ao, rgb, kind = (np.concatenate([x, x[again]]) for x in (v, n, ao, rgb, kind)); uv = np.concatenate([uv, uv[again] + A(turns, 0)])
        out.append((v, n, ao, rgb, kind, uv, f))
    print('BAKED', name, [len(x[-1]) for x in out], 'triangles', round(time.time() - t, 1), 's', flush=True); return out

def piezas(out):
    only = os.environ.get('PIEZAS', '').split(); body, head = b'', []
    for name in only or PIECES:
        for k, (v, n, ao, rgb, kind, uv, f) in enumerate(bake(name)):
            scale = float(np.abs(v).max()) / 32767; at = len(body)
            for a in (np.rint(v / scale).astype('<i2'), np.rint(n * 127).astype('i1'), np.column_stack([np.rint(np.sqrt(np.clip(rgb, 0, 2) / 2) * 255), np.rint(ao * 255), kind]).astype('u1'), uv.astype('<f4') if uv.any() else np.zeros(0, '<f4'), f.astype('<u2')): body += a.tobytes(); body += b'\0' * (-len(body) % 4)
            head.append(dict(name=name, lod=k, at=at, scale=scale, count=len(v), index=f.size, uv=bool(uv.any()), lo=[round(float(x), 3) for x in v.min(0)], hi=[round(float(x), 3) for x in v.max(0)]))
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); path = os.path.join(out, 'piezas.bin' if not only else 'prueba.bin')
    with open(path, 'wb') as o: o.write(struct.pack('<I', len(h)) + h + body)
    print('BAKED piezas', len(head), os.path.getsize(path) // 1024, 'KB')
TILES = dict(piezas=piezas)
