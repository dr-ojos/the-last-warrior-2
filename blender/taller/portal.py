# The ruins that hold the portals of the dungeons, one for each: carved as solids of clay, worn, chipped and thinned to a
# light mesh like the ruins of the wild (bosque_piezas.py). Metres, standing on y = 0 with the foot below it. The way
# through is the hole that src/portal-art.ts fills: 1.45 to each side, springing at 2.75 and closing in a point at 4.55.
#   fortaleza   battered piers of great blocks and four horns torn from some beast       catacumbas  a pointed arch between two hooded mourners
#   cavernas    a throat of living rock, with its teeth
# aKind: 0 living rock, 1 dressed stone, 2 plain dye (horn). Run: sh tools/blender/build.sh portal [names]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bosque_piezas import *
import bosque_piezas as shop
OUT, *WHICH = [a for a in ' '.join(sys.argv[sys.argv.index('--') + 1:]).split() if a]
HALF, SPRING, TOP = 1.45, 2.75, 4.55
VOX = .030

def edge(t, off=0.):
    """The outline of the way, from the right springing (0) over the point (.5) to the left one (1), `off` metres outside it."""
    s = 1 if t < .5 else -1; u = min(t, 1 - t) * 2; rise = TOP - SPRING; R = (HALF ** 2 + rise ** 2) / (2 * HALF); full = math.acos((R - HALF) / R); a = u * full
    return A(s * (HALF - R + (R + off) * math.cos(a)), SPRING + (R + off) * math.sin(a), 0), s * a
def voussoirs(c, n, deep, thick, seed, gone=(), soft=.045, tilt=.03):
    """The stones of the arch, each cut and settled on its own."""
    g = G(seed)
    for i in range(n):
        if i in gone: continue
        p, a = edge((i + .5) / n, thick / 2); q, _ = edge(i / n, thick / 2); r, _ = edge((i + 1) / n, thick / 2); w = float(np.linalg.norm(r - q))
        s = 1 if (i + .5) / n < .5 else -1; out = a if s > 0 else math.pi + a; k = g.uniform(.94, 1.10)
        c.add(slab(p + A(g.normal(0, .012), g.normal(0, .012), g.normal(0, .02)), (thick * k, w - .022, deep * g.uniform(.93, 1.04)), turn(g.normal(0, tilt), g.normal(0, tilt), out), soft), k=.008)
def courses(c, x, half, deep, y0, y1, seed, lean=0., soft=.05, tall=(.40, .56)):
    """A pier of fitted stones, one or two to a course."""
    g = G(seed); y = y0; i = 0
    while y < y1 - .1:
        h = min(g.uniform(*tall), y1 - y); t = (y - y0) / (y1 - y0); w, d = half * 2 * (1 - lean * t), deep * (1 - lean * t)
        cuts = [(-w / 2, w / 2)] if i % 2 else (lambda m: [(-w / 2, m), (m, w / 2)])(g.uniform(-.18, .18) * w)
        for a, b in cuts: c.add(slab((x + (a + b) / 2 + g.normal(0, .010), y + h / 2, g.normal(0, .018)), (b - a - .020, h - .018, d * g.uniform(.95, 1.05)), turn(*g.normal(0, .020, 3)), soft), k=.008)
        y += h; i += 1
def rubble(c, seed, spots, lo=.12, hi=.34):
    g = G(seed)
    for x, z in spots: r = g.uniform(lo, hi); c.add(boulder((x, r * .25, z), (r, r * g.uniform(.6, .9), r * g.uniform(.8, 1.)), turn(*g.uniform(0, 3, 3)), int(g.integers(999)), 10, .03), k=.01)
def steps(c, seed, wide=2.5, deep=1.55):
    """What is left of the threshold: flags that sank each its own way."""
    g = G(seed)
    for row, (h, d) in enumerate(((.03, deep), (.09, deep * .62))):
        x = -wide * (1 - .12 * row)
        while x < wide * (1 - .12 * row) - .2:
            w = min(g.uniform(.62, 1.05), wide * (1 - .12 * row) - x + .1)
            for s in (-1, 1):
                if g.random() > .10: c.add(slab((x + w / 2, h - .14 + g.normal(0, .014), s * d / 2), (w - .025, .30, d - .02), turn(g.normal(0, .018), g.normal(0, .03), g.normal(0, .022)), .035), k=.006)
            x += w
def done(c, amp, seed, kind=1, freq=2.6):
    m = c.skin(); worn(m, amp, freq, seed, .8); worn(m, amp * .5, freq * 3.2, seed + 4, .5); f = np.floor(fbm(m.v, 1.7, 3, seed + 9) * 6) / 6; m.push(amp * .8 * f); m = tone(m, kind); m.clay = c; return m
def close_to(m, line, reach):
    p = np.asarray(line, np.float32); best = np.full(len(m.v), 9, np.float32)
    for a, b, r in zip(p[:-1], p[1:], reach): e = b - a; t = np.clip((m.v - a) @ e / max(float(e @ e), 1e-9), 0, 1); best = np.minimum(best, np.linalg.norm(m.v - a - t[:, None] * e, axis=1) - r)
    return best


def fortaleza():
    c = Clay((-3.5, -.45, -1.9), (3.5, 6.6, 1.9), VOX); steps(c, 3)
    for s in (-1, 1):
        x = s * (HALF + .56); c.add(slab((x, .30, 0), (1.55, .62, 1.75), turn(.01, .02 * s, .012 * s), .07), k=.01); courses(c, x, .56, 1.22, .58, SPRING + .02, 21 + s, .06)
        c.add(slab((x + .02 * s, SPRING + .13, 0), (1.42, .26, 1.48), turn(.012, -.02 * s, .015), .05), k=.01)
        # a buttress that leans on it, broken at the top
        for i, (h, w) in enumerate(((.55, .72), (1.10, .60), (1.62, .46))): c.add(slab((s * (HALF + 1.22 + w * .42), h - .28, .06 * s), (w, .54, .92 - .10 * i), turn(.02 * i, .03 * s, -.05 * s), .06), k=.01)
        # above the capital the wall goes on in ruins
        top = 4.75 if s > 0 else 3.95; courses(c, x + .06 * s, .50, 1.02, SPRING + .27, top, 41 + s, .10); c.cut(broken((x + .25 * s, top - .15, 0), (.55 * s, 1, .22 * s), 7 + s, .20), k=.02)
    voussoirs(c, 13, 1.16, .56, 5); voussoirs(c, 17, .90, .26, 6, soft=.03)
    # the ring that the masons cut on both faces, and the stone that locks it
    for z in (-1, 1): c.add(limb([edge(t, .34)[0] + A(0, 0, z * .60) for t in np.linspace(.02, .98, 26)], .055), k=.03)
    c.add(slab((0, TOP + .34, 0), (.62, 1.02, 1.42), turn(0, 0, 0), .06), k=.01)
    horns = []
    for s in (-1, 1):
        # two great horns that grow out of the haunches and close over the way, one of them snapped, and a small pair under them
        big = [(s * 2.05, 3.55, .10), (s * 2.95, 4.30, .22), (s * 3.02, 5.30, .26), (s * 2.30, 6.05, .16), (s * 1.35, 6.28, .02)]; r = [.40, .36, .27, .165, .03]
        if s < 0: big, r = big[:4], r[:3] + [.19]
        small = [(s * .62, TOP + .46, .30), (s * 1.02, TOP + .74, .62), (s * 1.10, TOP + 1.16, .84), (s * .92, TOP + 1.46, .90)]; q = [.20, .17, .105, .02]
        for line, rad in ((big, r), (small, q), ([(x, y, -z) for x, y, z in small], q)):
            c.add(limb(line, rad), k=.05); horns.append((spline(np.column_stack([line, rad]), 26)))
    c.cut(slab((-2.28, 6.14, .16), (1.1, .62, 1.1), turn(.22, 0, -.62), .02), k=.012)      # snapped
    rubble(c, 9, [(-2.9, .9), (-2.6, -1.1), (2.75, 1.05), (3.0, -.7), (-1.9, 1.35), (2.1, -1.4), (-3.1, .1), (1.75, 1.45)])
    m = done(c, .020, 31)
    on = np.min([close_to(m, h[:, :3], h[:, 3] * 1.12) for h in horns], 0) < .012
    # horn: rings of growth, dark at the root and pale where it was sharpened
    ring = np.sin(m.v @ A(9, 21, 6) + 3 * fbm(m.v, 2.2, 3, 2)); m.push(np.where(on, .011 * ring, 0).astype(np.float32)); m.kind[on] = 2
    pale = smooth(np.abs(m.v[:, 0]) * -.4 + m.v[:, 1], 3.6, 5.8); m.rgb[on] = (A(.13, .105, .085) * (1 - pale[:, None]) + A(.50, .43, .33) * pale[:, None])[on] * (1 + .22 * ring[on] + .25 * fbm(m.v[on], 6, 3, 8))[:, None]
    return m


def mourner(c, x, s, seed):
    """Someone in a hood who has been waiting so long that the rain has taken the face. It looks at whoever comes in."""
    for z in (1, -1):
        o = A(x, .0, z * .66); f = lambda *p: o + A(p[0] * s, p[1], p[2] * z)
        c.add(slab(f(0, .42, .02), (.98, .84, .86), turn(.01, .05 * s, .01), .05), k=.01)
        c.add(limb([f(0, .80, .02), f(0, 1.30, .00), f(0, 1.95, -.02), f(-.01, 2.30, .00)], [.40, .335, .27, .15], squash=((0, 0, 1), .82)), k=.03)
        for i, a in enumerate(np.linspace(-1.25, 1.25, 7)): c.add(limb([f(.44 * math.sin(a), .82, .36 * math.cos(a)), f(.33 * math.sin(a * .9), 1.35, .27 * math.cos(a) + .02), f(.20 * math.sin(a * .7), 1.92, .17 * math.cos(a) + .04)], [.075, .055, .03]), k=.05)
        # bowed head under the hood, and the hole where the face was
        c.add(ball(f(-.03, 2.46, .10), (.205, .265, .235), turn(.38 * z, 0, 0)), limb([f(-.03, 2.70, .00), f(-.03, 2.55, -.14), f(0, 2.15, -.16)], [.10, .15, .12]), k=.05); c.cut(ball(f(-.04, 2.40, .285), (.115, .165, .12), turn(.30 * z, 0, 0)), k=.02)
        # sleeves that meet over the hilt of a sword that stands on the plinth
        for w in (-1, 1): c.add(limb([f(w * .27, 2.06, .02), f(w * .33, 1.72, .16), f(w * .07, 1.60, .37)], [.115, .125, .085]), k=.03); c.add(limb([f(w * .27, 1.70, .22), f(w * .20, 1.36, .30)], [.10, .035]), k=.04)
        c.add(slab(f(0, 1.62, .42), (.40, .075, .08), turn(0, 0, .02), .02), slab(f(0, 1.20, .42), (.115, .84, .045), turn(0, 0, 0), .015), ball(f(0, 1.83, .42), .06), limb([f(0, 1.60, .42), f(0, 1.80, .42)], .034), k=.008)
def catacumbas():
    c = Clay((-3.3, -.45, -1.9), (3.3, 6.9, 1.9), VOX); steps(c, 13, 2.4, 1.5)
    for s in (-1, 1):
        x = s * (HALF + .40); c.add(slab((x, .28, 0), (1.10, .58, 1.42), turn(.01, 0, .01 * s), .05), k=.01)
        # a bundle of shafts under one capital
        courses(c, x + .02 * s, .30, .74, .55, SPRING, 51 + s, soft=.03, tall=(.55, .80))
        for dx, dz in ((-.33, .30), (-.33, -.30), (.02, .44), (.02, -.44), (.33, .26), (.33, -.26)):
            c.add(limb([(x + dx * s, .5, dz), (x + dx * s, SPRING + .02, dz)], .098), k=.015)
            for y in (.62, 1.62, SPRING - .10): c.add(ball((x + dx * s, y, dz), (.145, .05, .145)), k=.02)
        for y, w in ((SPRING + .07, 1.0), (SPRING + .20, 1.12)): c.add(slab((x, y, 0), (w, .12, w * 1.18), turn(.008, .01, .008 * s), .035), k=.01)
        # a pinnacle stands on it. The other fell
        px = s * (HALF + .62)
        if s > 0:
            c.add(slab((px, SPRING + .95, 0), (.50, 1.45, .56), turn(0, .02, -.01), .04), slab((px, SPRING + 1.70, 0), (.66, .13, .72), None, .03), k=.01); c.add(limb([(px, SPRING + 1.75, 0), (px + .02, SPRING + 2.55, 0), (px + .03, SPRING + 3.55, 0)], [.26, .14, .02]), k=.01)
            for y in (2.05, 2.45, 2.85):
                r = .26 * (1 - (y - 1.75) / 1.95)
                for a in range(4): b = a * math.pi / 2 + math.pi / 4; c.add(limb([(px + r * math.cos(b), SPRING + y - .05, r * math.sin(b)), (px + (r + .10) * math.cos(b), SPRING + y + .05, (r + .10) * math.sin(b)), (px + (r + .08) * math.cos(b), SPRING + y + .13, (r + .08) * math.sin(b))], [.05, .045, .025]), k=.02)
        else: c.add(slab((px, SPRING + .62, 0), (.50, .82, .56), turn(.03, .05, .06), .04), k=.01).cut(broken((px, SPRING + .85, 0), (-.6, 1, .3), 6, .16), k=.02)
        mourner(c, s * 2.55, s, 61)
    voussoirs(c, 15, .84, .40, 8, soft=.03, tilt=.015)
    # mouldings, one inside the other, and a gable over the point with its open rose
    for off, r in ((.03, .07), (.20, .05), (.38, .085)):
        for z in (-1, 1): c.add(limb([edge(t, off)[0] + A(0, 0, z * (.40 + .05 * (off < .1))) for t in np.linspace(.005, .995, 30)], r), k=.02)
    for z in (-1, 1):
        for i in range(9):
            t = .10 + .80 * i / 8
            if abs(t - .5) < .04: continue
            p, a = edge(t, .50); q, _ = edge(t, .68); c.add(limb([p + A(0, 0, z * .34), q + A(0, .05, z * .40), q + A(-.05 * np.sign(p[0]), .14, z * .36)], [.075, .065, .03]), k=.03)
    for s in (-1, 1): c.add(limb([(s * 1.30, 4.30, 0), (s * .62, 5.30, 0), (0, 6.25, 0)], [.13, .12, .10], squash=((0, 0, 1), 2.4)), k=.02)
    c.add(limb([(.30 * math.cos(a), 5.32 + .30 * math.sin(a), 0) for a in np.linspace(0, 6.3, 20)], .075, squash=((0, 0, 1), 2.)), k=.03)
    for a in np.linspace(0, math.tau, 5)[:4] + .78: c.add(limb([(.30 * math.cos(a), 5.32 + .30 * math.sin(a), 0), (.07 * math.cos(a), 5.32 + .07 * math.sin(a), 0)], [.06, .035], squash=((0, 0, 1), 1.8)), k=.03)
    c.add(limb([(0, 6.15, 0), (.0, 6.70, 0)], [.09, .03]), slab((0, 6.42, 0), (.40, .09, .10), None, .02), k=.02)
    c.cut(broken((-1.05, 4.95, 0), (-1, .9, .2), 4, .16), k=.02)
    rubble(c, 19, [(-2.1, 1.35), (2.0, 1.45), (-3.0, .1), (3.0, -.2), (-1.8, -1.4), (2.2, -1.35)], .10, .26)
    return done(c, .011, 33, freq=3.4)


def cavernas():
    c = Clay((-3.7, -.6, -2.1), (3.7, 6.5, 2.1), VOX * 1.1); g = G(71)
    # two shoulders of rock that grew towards each other and never quite met
    for s in (-1, 1):
        for i, (x, y, r, h) in enumerate(((2.35, .35, 1.05, .95), (2.22, 1.45, .92, 1.0), (2.30, 2.55, .90, .95), (2.05, 3.60, .88, .85), (1.45, 4.55, .82, .72))):
            c.add(boulder((s * (x + .04 * math.sin(i * 3 + s)), y, .10 * math.sin(i * 2.2 + s)), (r, h, 1.10 - .06 * i), turn(.25 * math.sin(i + s), i * 1.3 + s, .2 * s), 80 + i * 2 + (s > 0), 13, .06, .28), k=.06)
    c.add(boulder((.15, 5.25, 0), (1.35, .72, .95), turn(.1, .4, .12), 95, 14, .06, .26), k=.06)
    # the throat
    def way(x, y, z):
        s = np.broadcast_shapes(x.shape, y.shape, z.shape); X, Y, Z = (np.broadcast_to(v, s).ravel() for v in (x, y, z)); q = np.stack([X, Y, Z], 1); lip = .10 * np.abs(Z)
        over = np.maximum(Y - SPRING, 0); rise = TOP - SPRING; r = np.hypot(X / (HALF + .02), over / rise); d = (r - 1) * 1.45 - lip + .13 * fbm(q, 1.5, 3, 5) + .05 * fbm(q, 5, 2, 6)
        return np.maximum(d, -.05 - Y).reshape(s).astype(np.float32)
    c.cut(Shape(way, (-2.4, -.1, -2.2), (2.4, 5.2, 2.2)), k=.05)
    # teeth: stalactites over it and a few below, all pointing in
    for z in (-1, 1):
        for i, t in enumerate(np.linspace(.13, .87, 11)):
            p, a = edge(t, .16); L = g.uniform(.45, 1.0) * (1.15 - .9 * abs(t - .5)); r = g.uniform(.10, .17); d = A(-.30 * np.sign(p[0]) * abs(t - .5) * 2, -1, -.05 * z); b = p + A(0, .10, z * g.uniform(.40, .72)); c.add(limb([b, b + d * L * .5, b + d * L], [r, r * .62, .015]), k=.10)
        for x in (-1.72, -1.42, 1.46, 1.74): L = g.uniform(.50, .95); b = A(x, .0, z * g.uniform(.45, .85)); c.add(limb([b, b + A(-.05 * np.sign(x), L * .55, 0), b + A(-.12 * np.sign(x), L, 0)], [.17, .11, .015]), k=.10)
    # crags behind
    for x, y, r, h, k in ((2.72, 4.30, .44, 1.30, 1), (-2.58, 4.55, .48, 1.50, 2), (3.15, 2.3, .38, 1.0, 4), (-1.75, 5.25, .36, .80, 6)):
        c.add(boulder((x, y, .15 * math.sin(k * 3)), (r, h, r * .9), turn(.12 * math.sin(k), k, -.16 * np.sign(x)), 100 + k, 11, .04, .24), k=.05)
    rubble(c, 29, [(-3.0, 1.2), (3.05, 1.15), (-2.5, -1.5), (2.6, -1.45), (-1.8, 1.55), (1.95, 1.5), (3.4, .1), (-3.4, -.1)], .16, .42)
    m = c.skin(); worn(m, .060, 1.5, 7, .7); bedded(m, .050, (.12, 1, -.16), 4.2, 7); worn(m, .018, 6, 10, .6); m = tone(m, 0); m.clay = c; return m


def resto(seed):
    """A piece of it that does not come down."""
    def make():
        c = Clay((-.6, -.6, -.6), (.6, .6, .6), .016); g = G(seed); c.add(slab((0, 0, 0), (g.uniform(.55, .8), g.uniform(.36, .5), g.uniform(.4, .6)), turn(*g.uniform(-.2, .2, 3)), .05), k=0); c.cut(broken((.18, .10, 0), g.normal(0, 1, 3), seed, .12), k=.015); return done(c, .012, seed, freq=5)
    return make, (260,)

shop.PIECES.clear(); shop.PIECES.update(fortaleza=(fortaleza, (15000,)), catacumbas=(catacumbas, (19000,)), cavernas=(cavernas, (12000,)), resto0=resto(1), resto1=resto(2), resto2=resto(5))
def sketch(name, path):
    """BOCETO=1: the clay alone, photographed from the front and from the camera of the game."""
    m = PIECES[name][0](); reset(); o = to_blender(name, m.v, m.q)
    for f in o.data.polygons: f.use_smooth = True
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sc.render.resolution_x = sc.render.resolution_y = 900
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
    up = [i for i in range(3) if abs((o.matrix_world @ __import__('mathutils').Vector((0, 1, 0)))[i]) > .5][0]
    from mathutils import Vector
    turned = lambda v: Vector(v) if up == 1 else Vector((v[0], -v[2], v[1]))
    for i, (at, to) in enumerate((((3.5, 3.2, 13.5), (0, 3.0, 0)), ((-6, 13, 11), (0, 2.4, 0)))):
        cam.location = turned(at); d = turned(to) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y' if up == 1 else 'Y').to_euler()
        if up == 1: import mathutils; z = -d.normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); cam.rotation_euler = mathutils.Matrix((x, y, z)).transposed().to_euler()
        sc.render.filepath = f'{path}/{name}{i}.png'; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    if os.environ.get('BOCETO'):
        for n in WHICH: sketch(n, OUT)
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    if WHICH: os.environ['PIEZAS'] = ' '.join(WHICH)
    piezas(OUT)
    done_ = os.path.join(OUT, 'piezas.bin' if not WHICH else 'prueba.bin'); os.replace(done_, os.path.join(OUT, 'arcos.bin' if not WHICH else 'prueba.bin'))
