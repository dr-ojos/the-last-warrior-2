# Sprays of leaves. Each needle, leaf and petal is modelled, and the whole twig photographed from the front: its colour,
# which way every leaf faces and how much sky it sees. Four twigs to a picture, with the stem at the bottom of each.
#   *_color    colour, and the cut-out in its alpha        *_relieve  normal in red and green, ambient occlusion in blue
import bpy, math, os, tempfile, numpy as np
from bosque_suelo import picture
SIDE = 512
V = lambda *a: np.array(a, float)
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)


class Twig:
    def __init__(self, seed): self.g = np.random.default_rng(seed); self.v, self.f, self.c, self.n = [], [], [], 0
    def add(self, v, f, c): self.v.append(v); self.c.append(c); self.f += [[i + self.n for i in q] for q in f]; self.n += len(v)

    def stem(self, pts, r0, r1, col):
        pts = np.array(pts); n = len(pts); ring = []
        for i, p in enumerate(pts):
            d = unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]); a = unit(np.cross(d, V(.3, .1, 1))); b = np.cross(d, a); r = r0 + (r1 - r0) * i / (n - 1)
            ring += [p + r * (math.cos(k * math.pi / 3) * a + math.sin(k * math.pi / 3) * b) for k in range(6)]
        self.add(np.array(ring), [(i * 6 + k, i * 6 + (k + 1) % 6, i * 6 + 6 + (k + 1) % 6, i * 6 + 6 + k) for i in range(n - 1) for k in range(6)], np.tile(col, (len(ring), 1)))

    def needle(self, p, d, long, wide, col, tip, bend=0.):
        """Three-sided, so that it has a lit and a dark flank from any side."""
        d = unit(d); a = unit(np.cross(d, unit(self.g.normal(size=3)))); b = np.cross(d, a); mid = p + d * long * .5 + V(0, bend * long * .3, 0); end = p + d * long + V(0, bend * long, 0)
        v = np.array([p + wide * .6 * (math.cos(k * 2.094) * a + math.sin(k * 2.094) * b) for k in range(3)] + [mid + wide * (math.cos(k * 2.094) * a + math.sin(k * 2.094) * b) for k in range(3)] + [end])
        self.add(v, [(k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k) for k in range(3)] + [(3 + k, 3 + (k + 1) % 3, 6) for k in range(3)], np.vstack([np.tile(np.array(col) * .7, (3, 1)), np.tile(col, (3, 1)), [tip]]))

    def leaf(self, p, d, up, long, wide, col, shape, fold=.25, droop=.3, vein=1.5, wave=0.):
        """A blade of 9 x 7 points with its midrib, side veins and curl. `shape(t)`: half width along it."""
        d = unit(d); side = unit(np.cross(d, up)); up = np.cross(side, d); U, W = 9, 7; v, c = [], []; col = np.array(col); ph = self.g.random() * 6
        for i in range(U):
            t = i / (U - 1); w = wide * shape(t)
            for j in range(W):
                s = j / (W - 1) * 2 - 1; q = p + d * long * t + side * w * s + up * (abs(s) * w * fold - droop * long * t * t + wave * long * math.sin(t * 9 + ph + 2 * s) * abs(s))
                rib = math.exp(-(s / .22) ** 2); v.append(q); c.append(col * (.74 + .34 * t + .10 * math.sin((t * 6 + abs(s) * 1.3) * 6.28) * (1 - rib)) * (1 + (vein - 1) * rib))
        self.add(np.array(v), [(i * W + j, i * W + j + 1, i * W + W + j + 1, i * W + W + j) for i in range(U - 1) for j in range(W - 1)], np.array(c))


def curve(p, d, long, n, bend): return [p + d * long * t + np.array(bend) * long * t * t for t in np.linspace(0, 1, n)]
WOOD = (.085, .055, .036)


def cedro(k):
    """Sugi: cords of short hooked needles on drooping shoots."""
    t = Twig(100 + k); g = t.g; spine = curve(V(0, -.98, 0), V(g.normal(0, .06), 1, .1), 1.75, 12, (g.normal(0, .10), 0, -.10)); t.stem(spine, .022, .008, WOOD)
    cords = [(np.array(spine), 1.)]
    for i in range(30):
        s = .03 + .92 * i / 30; at = np.array(spine)[int(s * 11)]; side = 1 if i % 2 else -1; a = g.uniform(.62, .95)
        long = (.92 * math.sin(math.pi * min(1, s * .60 + .32)) ** 1.1) * g.uniform(.80, 1.05)
        c = np.array(curve(at, V(side * math.sin(a), math.cos(a), g.uniform(-.15, .35)), long, 9, (0, .22, -.22))); t.stem(c, .010, .005, WOOD); cords.append((c, .9))
    for c, k_ in cords:
        n = int(150 * np.linalg.norm(c[-1] - c[0]) + 14)
        for j in range(n):
            s = (j + g.random()) / n; x = s * (len(c) - 1); i = min(int(x), len(c) - 2); p = c[i] + (c[i + 1] - c[i]) * (x - i); d = unit(c[i + 1] - c[i]); a = j * 2.4
            e = unit(np.cross(d, V(0, .1, 1))); r = math.cos(a) * e + math.sin(a) * np.cross(d, e); young = s ** 3
            col = (1 - young) * V(.034, .085, .034) + young * V(.105, .165, .048); col = col * g.uniform(.7, 1.35)
            t.needle(p, d * .95 + r * .62, g.uniform(.095, .150) * (1.08 - .35 * s) * k_, .0110, col, col * 1.5)
    return t


def pino(k):
    """Matsu: tufts of long needles at the ends of a forked, scaly twig."""
    t = Twig(200 + k); g = t.g; base = V(0, -.98, 0); ends = []
    trunk = np.array(curve(base, V(g.normal(0, .1), 1, 0), 1.05, 8, (g.normal(0, .15), 0, 0))); t.stem(trunk, .020, .012, WOOD); ends.append((trunk[-1], unit(trunk[-1] - trunk[-2])))
    for i in range(13):
        s = .10 + .84 * i / 13; at = trunk[int(s * 7)]; a = (1 if i % 2 else -1) * g.uniform(.65, 1.15); c = np.array(curve(at, V(math.sin(a), math.cos(a), g.uniform(-.3, .4)), g.uniform(.26, .74), 6, (0, .25, 0))); t.stem(c, .012, .008, WOOD); ends.append((c[-1], unit(c[-1] - c[-2])))
    for p, d in ends:
        for j in range(90):
            r = unit(g.normal(size=3)); q = unit(d * g.uniform(.25, 1.5) + r); young = g.random() < .22; col = (V(.095, .155, .050) if young else V(.036, .088, .044)) * g.uniform(.7, 1.35)
            t.needle(p - d * g.uniform(0, .10), q, g.uniform(.26, .40), .0072, col, col * 1.35, -.10)
    return t


def hoja(k):
    """Evergreen shrub: glossy oval leaves in turns round a red shoot, the young ones paler."""
    t = Twig(300 + k); g = t.g; base = V(0, -.98, 0); shoots = [np.array(curve(base, V(g.normal(0, .08), 1, 0), 1.55, 10, (g.normal(0, .15), 0, 0)))]
    for i in range(5):
        a = (1 if i % 2 else -1) * g.uniform(.55, 1.0); at = shoots[0][1 + i]; shoots.append(np.array(curve(at, V(math.sin(a), math.cos(a), g.uniform(-.2, .4)), g.uniform(.6, .9), 8, (0, .25, 0))))
    oval = lambda s: math.sin(math.pi * min(1, .03 + s * .97) ** .85) ** .75
    for n, c in enumerate(shoots):
        t.stem(c, .018, .008, (.10, .052, .030)); m = 15 if n == 0 else 10
        for j in range(m):
            s = .12 + .88 * j / (m - 1); x = s * (len(c) - 1); i = min(int(x), len(c) - 2); p = c[i] + (c[i + 1] - c[i]) * (x - i); d = unit(c[i + 1] - c[i]); a = j * 2.4 + n
            e = unit(np.cross(d, V(0, .1, 1))); r = math.cos(a) * e + math.sin(a) * np.cross(d, e); r[2] = abs(r[2]) * .8; young = max(0, s - .72) / .28
            col = ((1 - young) * V(.040, .105, .036) + young * V(.135, .205, .055)) * g.uniform(.75, 1.25); long = g.uniform(.24, .34) * (1 - .35 * young)
            t.leaf(p, r * .95 + d * .55, V(0, .25, 1) + .25 * g.normal(size=3), long, long * .27, col, oval, .30, .30, 1.45)
    return t


def flor(k):
    """Cherry: bunches of notched petals, pink at the heart, with buds and a few bronze leaves."""
    t = Twig(400 + k); g = t.g; base = V(0, -.98, 0); shoots = [np.array(curve(base, V(g.normal(0, .1), 1, 0), 1.5, 10, (g.normal(0, .2), 0, 0)))]
    for i in range(4):
        a = (1 if i % 2 else -1) * g.uniform(.5, 1.0); shoots.append(np.array(curve(shoots[0][2 + 2 * (i // 2)], V(math.sin(a), math.cos(a), .1), g.uniform(.5, .8), 7, (0, .2, 0))))
    petal = lambda s: (math.sin(math.pi * min(1, s * .80 + .02)) ** .8) * (1 - .35 * max(0, s - .88) / .12)
    for c in shoots:
        t.stem(c, .020, .010, WOOD)
        for j in range(30):
            p = c[int(g.uniform(.25, 1) * (len(c) - 1))] + V(*g.normal(0, .165, 2), g.uniform(-.1, .24)); f = unit(V(*g.normal(0, .55, 2), 1.)); e = unit(np.cross(f, V(.2, 1, .1))); h = np.cross(f, e); r = g.uniform(.085, .115)
            if g.random() < .05: t.leaf(p, V(*g.normal(0, 1, 2), .2), V(0, 0, 1), .20, .046, V(.17, .075, .035), lambda s: math.sin(math.pi * min(1, s * .97 + .02)) ** .8); continue
            tone = g.uniform(0, 1); pale = V(.80, .60, .66) * (1 - tone) + V(.86, .76, .77) * tone; open_ = g.uniform(.15, .7)
            for q in range(5):
                a = q * 1.2566 + tone * 6; d = math.cos(a) * e + math.sin(a) * h; n0 = t.n; t.leaf(p, d + f * open_, f - d * open_ * .6, r, r * .52, pale, petal, .22, .16, 1.02)
                m = np.repeat(np.linspace(0, 1, 9), 7)[:, None]; t.c[-1] = t.c[-1] * (m > .0) * np.where(m < .4, 1, 1) * (1 - np.exp(-(m / .20) ** 2) * V(.12, .62, .45))
            for q in range(7): a = q * .9; t.needle(p + f * .004, f + .5 * (math.cos(a) * e + math.sin(a) * h), .040, .0030, (.70, .30, .34), (.85, .62, .20))
    return t


def helecho(k):
    """Fern frond: paired leaflets that shorten to the tip, each cut into lobes."""
    t = Twig(500 + k); g = t.g; c = np.array(curve(V(0, -.98, 0), V(g.normal(0, .05), 1, .12), 1.92, 37, (g.normal(0, .12), 0, -.16))); t.stem(c, .015, .004, (.10, .095, .035))
    for i in range(3, 36, 2):
        s = (i - 3) / 33; long = .62 * min(1, .55 + 2.2 * s) * (1 - s) ** .8 + .03; d = unit(c[min(i + 1, 36)] - c[i - 1])
        for side in (-1, 1):
            q = np.array(curve(c[i], unit(V(side, .34 + .3 * s, .06)), long, 9, (0, .10, -.18))); n = max(4, int(long * 26)); hue = g.uniform(.8, 1.2)
            for j in range(n):
                u = (j + .5) / n; p = q[min(8, int(u * 8))] + (q[min(8, int(u * 8) + 1)] - q[min(8, int(u * 8))]) * (u * 8 % 1)
                for w in (-1, 1): t.leaf(p, V(side * .55, w * 1., .08), V(0, 0, 1), .060 * (1 - .66 * u) * (.55 + long * .8), .021 * (1 - .4 * u), V(.060, .135, .036) * hue * (.8 + .5 * u), lambda x: math.sin(math.pi * min(1, .10 + x * .88)) ** .6, .15, .10, 1.2)
    return t


def along(c, s): x = s * (len(c) - 1); i = min(int(x), len(c) - 2); return c[i] + (c[i + 1] - c[i]) * (x - i), unit(c[i + 1] - c[i])
def twigs(t, n, lo, hi, long, bend=(0, .2, 0), main=1.42, r=.016):
    """A shoot with side shoots at both hands, all of them nearly in the plane of the picture."""
    g = t.g; out = [np.array(curve(V(0, -.98, 0), V(g.normal(0, .07), 1, 0), main, 12, (g.normal(0, .14), 0, 0)))]
    for i in range(n):
        s = lo + (hi - lo) * i / max(1, n - 1); at, _ = along(out[0], s); a = (1 if i % 2 else -1) * g.uniform(.65, 1.05)
        out.append(np.array(curve(at, V(math.sin(a), math.cos(a), g.uniform(-.12, .2)), long * .84 * (1 - .45 * s) * g.uniform(.85, 1.1), 8, bend)))
    for i, c in enumerate(out): t.stem(c, r if i == 0 else r * .6, r * .35, WOOD)
    return out


def arce(k):
    """Momiji: hands of seven thin fingers, in pairs along a flat shoot."""
    t = Twig(600 + k); g = t.g; finger = lambda s: (math.sin(math.pi * min(1, .10 + s * .89) ** .72) ** 1.1) * (1 + .10 * math.sin(s * 44))
    for c in twigs(t, 7, .12, .86, .95):
        n = max(4, int(np.linalg.norm(c[-1] - c[0]) * 8))
        for j in range(n):
            p, d = along(c, .20 + .80 * j / (n - 1))
            for side in (-1, 1):
                e = V(-d[1], d[0], 0) * side; way = unit(e * g.uniform(.6, 1.) + d * g.uniform(.2, .8) + V(0, -.12, g.uniform(-.1, .35))); q = p + way * g.uniform(.05, .10); t.needle(p, q - p, np.linalg.norm(q - p), .004, (.25, .05, .03), (.25, .05, .03))
                face = unit(V(*g.normal(0, .30, 2), 1)); way = unit(way - face * np.dot(way, face)); across = np.cross(face, way); size = g.uniform(.17, .25); hue = V(.46, .085, .030) * g.uniform(.65, 1.3) + V(.12, .07, 0) * g.random()
                for m in range(-3, 4):
                    a = m * .60; t.leaf(q, way * math.cos(a) + across * math.sin(a), face, size * (1 - .035 * m * m - .16 * (abs(m) == 3)), size * .135, hue, finger, .25, .30, 1.35)
    return t


def ginkgo(k):
    """Icho: notched fans on short spurs, thick along the shoot."""
    t = Twig(700 + k); g = t.g; fan = lambda s: s ** .92 * (1 - .10 * max(0, s - .85) / .15)
    for c in twigs(t, 6, .10, .84, .85):
        n = max(3, int(np.linalg.norm(c[-1] - c[0]) * 9))
        for j in range(n):
            p, d = along(c, .15 + .85 * j / (n - 1))
            for _ in range(4):
                way = unit(V(*g.normal(0, 1, 2), 0) + d * .5 + V(0, -.15, g.uniform(-.1, .5))); q = p + way * g.uniform(.05, .11); hue = V(.62, .40, .035) * g.uniform(.72, 1.22); t.needle(p, way, np.linalg.norm(q - p), .004, hue * .7, hue * .7)
                face = unit(V(*g.normal(0, .38, 2), 1)); way = unit(way - face * np.dot(way, face)); across = np.cross(face, way); size = g.uniform(.125, .185)
                for m in (-1, 1): t.leaf(q, way + across * m * .47, face, size, size * .50, hue, fan, .10, .22, 1.02, .05)
    return t


def haya(k):
    """Keyaki, birch and any small broad leaf: pointed ovals in two flat rows, paler at the tip of the shoot."""
    t = Twig(800 + k); g = t.g; oval = lambda s: (math.sin(math.pi * min(1, .04 + s * .955) ** .74) ** .9) * (1 + .07 * math.sin(s * 60))
    for c in twigs(t, 10, .08, .90, .98):
        n = max(5, int(np.linalg.norm(c[-1] - c[0]) * 13))
        for j in range(n):
            s = .10 + .90 * j / (n - 1); p, d = along(c, s)
            for side in (-1, 1):
                e = V(-d[1], d[0], 0) * side; way = unit(e * .85 + d * .65 + V(0, -.08, g.uniform(-.15, .30))); long = g.uniform(.155, .225) * (1 - .25 * s); young = max(0, s - .7) / .3
                t.leaf(p + way * .02, way, V(*g.normal(0, .32, 2), 1), long, long * .27, ((1 - young) * V(.052, .118, .030) + young * V(.120, .190, .050)) * g.uniform(.72, 1.28), oval, .22, .30, 1.35)
    return t


def sauce(k):
    """Willow: long strands with narrow leaves that all point down them. The picture hangs from its stem."""
    t = Twig(900 + k); g = t.g; lance = lambda s: math.sin(math.pi * min(1, .05 + s * .94) ** .7) ** .8
    for i in range(6):
        x = (i - 2.5) * .27 + g.normal(0, .04); c = np.array(curve(V(x * .35, -.99, 0), unit(V(x * .55, 1, g.normal(0, .06))), 1.95 * (g.uniform(.72, 1.)), 16, (g.normal(0, .06) - x * .12, 0, 0))); t.stem(c, .009, .003, (.16, .14, .05)); n = int(np.linalg.norm(c[-1] - c[0]) * 25)
        for j in range(n):
            s = .04 + .95 * j / (n - 1); p, d = along(c, s); side = 1 if j % 2 else -1; way = unit(V(side * g.uniform(.25, .60), 0, g.uniform(-.2, .3)) + d); long = g.uniform(.18, .28) * (1 - .35 * s)
            t.leaf(p, way, V(*g.normal(0, .5, 2), 1), long, long * .085, (V(.085, .150, .042) * (1 - s) + V(.150, .215, .060) * s) * g.uniform(.72, 1.25), lance, .20, -.12, 1.3)
    return t


def glicina(k):
    """Wisteria: hanging racemes, open flowers near the stem and tight buds at the tip."""
    t = Twig(1000 + k); g = t.g; petal = lambda s: math.sin(math.pi * min(1, .12 + s * .84)) ** .6
    for i in range(4):
        x = (i - 1.5) * .44 + g.normal(0, .05); c = np.array(curve(V(x * .5, -.99, g.normal(0, .1)), unit(V(x * .5, 1, 0)), 1.9 * g.uniform(.68, 1.), 14, (g.normal(0, .05) - x * .1, 0, 0))); t.stem(c, .008, .003, (.15, .16, .07)); n = int(np.linalg.norm(c[-1] - c[0]) * 74)
        for j in range(n):
            s = .05 + .94 * (j + g.random()) / n; p, d = along(c, s); a = j * 2.4; open_ = 1 - s; out = V(math.cos(a), 0, math.sin(a)); r = (.155 * open_ ** .6 + .015); q = p + out * r * g.uniform(.55, 1.) + d * .03; t.needle(p, q - p, np.linalg.norm(q - p), .0025, (.20, .16, .22), (.20, .16, .22))
            tone = g.random(); hue = V(.36, .20, .66) * (1 - tone) + V(.56, .40, .80) * tone; size = (.075 * open_ ** .5 + .022) * g.uniform(.85, 1.15); face = unit(out + V(0, .1, .9)); e = unit(np.cross(face, V(0, 1, .1)))
            t.leaf(q, V(0, -1, .1), face, size * 1.1, size * .62, hue * 1.18, petal, -.18, -.35, 1.02)                      # the standard, then keel and wings
            for m in (-1, 1): t.leaf(q, V(0, 1, .25) + e * m * .5, face, size, size * .33, hue * V(.62, .45, .82), petal, .3, .25, 1.0)
    return t


def abeto(k):
    """Momi fir: a flat fan of ribbed twigs with blunt needles combed to both sides."""
    t = Twig(1100 + k); g = t.g; spine = np.array(curve(V(0, -.98, 0), V(g.normal(0, .04), 1, 0), 1.88, 16, (g.normal(0, .06), 0, -.06))); t.stem(spine, .020, .007, WOOD); cords = [spine]
    for i in range(22):
        s = .05 + .88 * i / 22; at, _ = along(spine, s); a = (1 if i % 2 else -1) * g.uniform(.80, .98); long = (.94 * (1 - s) ** .72 * min(1, .45 + s * 3.4) + .06) * g.uniform(.86, 1.06); c = np.array(curve(at, V(math.sin(a), math.cos(a), g.uniform(-.08, .12)), long, 9, (0, .16, -.08))); t.stem(c, .009, .004, WOOD); cords.append(c)
    for c in cords:
        n = int(np.linalg.norm(c[-1] - c[0]) * 92) + 6
        for j in range(n):
            s = (j + g.random()) / n; p, d = along(c, min(.999, s)); e = V(-d[1], d[0], 0); young = s ** 4
            for side in (-1, 1):
                col = ((1 - young) * V(.026, .074, .040) + young * V(.090, .155, .060)) * g.uniform(.7, 1.35); t.needle(p, e * side + d * g.uniform(.35, .75) + V(0, 0, g.uniform(-.1, .75)), g.uniform(.075, .105) * (1.05 - .3 * s), .0088, col, col * 1.45)
    return t


def shoot(twig, mode, path):
    """Photograph a twig from the front: 0 colour, 1 normal, 2 sky."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('t'); v = np.vstack(twig.v); me.from_pydata(v.tolist(), [], twig.f)
    a = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.hstack([np.vstack(twig.c), np.ones((len(v), 1))]).astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob)
    mat = bpy.data.materials.new('m'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); add = nt.nodes.new; link = nt.links.new
    out, em = add('ShaderNodeOutputMaterial'), add('ShaderNodeEmission'); link(em.outputs[0], out.inputs[0])
    if mode == 0: n = add('ShaderNodeAttribute'); n.attribute_name = 'tint'; link(n.outputs['Color'], em.inputs[0])
    elif mode == 1:                                                      # the camera looks down -Z, so world axes are the picture's; Cycles already turns the normal to the viewer
        n = add('ShaderNodeNewGeometry'); m = add('ShaderNodeVectorMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = m.inputs[2].default_value = (.5, .5, .5); link(n.outputs['Normal'], m.inputs[0]); link(m.outputs[0], em.inputs[0])
    else: n = add('ShaderNodeAmbientOcclusion'); n.inputs['Distance'].default_value = .22; n.samples = 5; link(n.outputs['Color'], em.inputs[0])
    me.materials.append(mat); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2; co = bpy.data.objects.new('c', cam); co.location = (0, 0, 5); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = False; sc.cycles.filter_width = 1.; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = SIDE; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); px = np.empty(SIDE * SIDE * 4, np.float32); im.pixels.foreach_get(px); return px.reshape(SIDE, SIDE, 4)[::-1]


def fill(rgb, a):
    """Spread the colour of the leaves behind the cut-out, so that no dark line shows round them from afar."""
    c, w = rgb * a[..., None], a.copy(); levels = [(c, w)]
    while c.shape[0] > 1: c = (c[::2, ::2] + c[1::2, ::2] + c[::2, 1::2] + c[1::2, 1::2]) / 4; w = (w[::2, ::2] + w[1::2, ::2] + w[::2, 1::2] + w[1::2, 1::2]) / 4; levels.append((c, w))
    out = levels[-1][0] / max(levels[-1][1].max(), 1e-6)
    for c, w in levels[-2::-1]:
        up = out.repeat(2, 0).repeat(2, 1); k = np.clip(w * 4, 0, 1)[..., None]; out = up * (1 - k) + c / np.maximum(w, 1e-6)[..., None] * k
    return out


def sheet(make, name):
    def run(out):
        colour, relief = np.zeros((SIDE * 2, SIDE * 2, 4)), np.zeros((SIDE * 2, SIDE * 2, 4)); tmp = tempfile.mkdtemp()
        for k in range(4):
            t = make(k); a, b, c = (shoot(t, m, os.path.join(tmp, f'{k}{m}.exr')) for m in range(3)); al = a[..., 3]
            un = lambda p: fill(p[..., :3] / np.maximum(p[..., 3:], 1e-4) * (p[..., 3:] > .02), p[..., 3] * (p[..., 3] > .02))
            rgb = un(a); s = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * np.maximum(rgb, 1e-6) ** (1 / 2.4) - .055); n = un(b); ao = un(c)[..., :1]
            w = (slice((k >> 1) * SIDE, (k >> 1) * SIDE + SIDE), slice((k & 1) * SIDE, (k & 1) * SIDE + SIDE)); colour[w] = np.dstack([np.clip(s, 0, 1), al]); relief[w] = np.dstack([n[..., :2], ao, np.ones_like(al)])
        picture(out, name + '_color', colour, 82); picture(out, name + '_relieve', np.clip(relief, 0, 1), 74)
    return run


TILES = {f.__name__: sheet(f, f.__name__) for f in (cedro, pino, hoja, flor, helecho, arce, ginkgo, haya, sauce, glicina, abeto)}
