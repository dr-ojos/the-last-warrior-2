# The ground, the rock and the bark of the wild, made of procedural noise and thousands of small things laid one by one:
# blades, clover, dead leaves, twigs and stones. Each tile repeats without a seam and comes as two pictures.
#   *_color    colour, and in its alpha how open each spot is to the sky (ambient occlusion)
#   *_relieve  slope in red and green (normal map), roughness in blue
#   cesped 2.56 m · hojarasca 2.56 m · roca 2.56 m · corteza 1 m round the trunk and 2 m up
import bpy, math, os, numpy as np
F = np.float32
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Tile:
    def __init__(self, w, h, sx, sy, seed):
        self.w, self.h, self.sx, self.sy, self.m = w, h, sx, sy, sx / w
        self.rng = np.random.default_rng(seed); self.z = np.zeros((h, w), F); self.c = np.zeros((h, w, 3), F); self.r = np.full((h, w), .9, F)

    def noise(self, lo, hi, seed, slope=1.7, stretch=1.):
        """Seamless noise with features from `lo` to `hi` metres, around -1 to 1. `stretch` lengthens it up the tile."""
        fx, fy = np.fft.rfftfreq(self.w, self.sx / self.w), np.fft.fftfreq(self.h, self.sy / self.h) * stretch
        f = np.hypot(*np.meshgrid(fx, fy)); band = (f > 1 / hi) * np.exp(-(f * lo) ** 2 * 1.2); f[0, 0] = 1
        z = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal((self.h, self.w))) * band * f ** -slope, s=(self.h, self.w))
        return (z / (z.std() * 2.2)).astype(F)

    def blur(self, z, r):
        fx, fy = np.fft.rfftfreq(self.w, self.sx / self.w), np.fft.fftfreq(self.h, self.sy / self.h)
        return np.fft.irfft2(np.fft.rfft2(z) * np.exp(-2 * (math.pi * r) ** 2 * (fx[None] ** 2 + fy[:, None] ** 2)), s=(self.h, self.w)).astype(F)

    def lay(self, x, y, a, long, wide, shape, colour, rough=.8, lift=0.):
        """Put one small thing down. `shape(u, v)` gives its height over the ground (nan outside) and its shade, u along and v across from -1 to 1."""
        n = int(max(long, wide) / self.m) + 2; i, j = int(x / self.m), int(y / self.m)
        g = np.arange(-n, n + 1) * self.m; c, s = math.cos(a), math.sin(a)
        u, v = (g[None] * c + g[:, None] * s) / long, (g[:, None] * c - g[None] * s) / wide
        h, k = shape(u, v); w = np.ix_((np.arange(-n, n + 1) + j) % self.h, (np.arange(-n, n + 1) + i) % self.w)
        base = float(self.z[j % self.h, i % self.w]); h = .55 * base + .45 * self.z[w] + lift + h
        on = np.isfinite(h) & (h > self.z[w])
        self.z[w] = np.where(on, h, self.z[w]); self.r[w] = np.where(on, rough, self.r[w])
        self.c[w] = np.where(on[..., None], np.asarray(colour, F) * k[..., None], self.c[w])

    def scatter(self, n, where, put):
        """`put(x, y)` for n places chosen by how likely each spot is."""
        cum = np.cumsum(where.ravel(), dtype=np.float64)
        for k in np.searchsorted(cum, self.rng.random(n) * cum[-1]):
            j, i = divmod(int(k), self.w); put(i * self.m, j * self.m)

    def save(self, out, name, bump=1., gain=1.):
        z, m = self.z, self.m
        gx, gy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * m), (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / (2 * m)
        ao = np.ones_like(z)
        for r, k in ((.006, 55.), (.018, 30.), (.05, 14.)): ao *= 1 - np.clip((self.blur(z, r) - z) * k * gain, 0, .55)
        k = 1 / np.sqrt(1 + (gx * bump) ** 2 + (gy * bump) ** 2)
        srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - .055)
        picture(out, name + '_color', np.dstack([srgb(np.clip(self.c, 0, 1)), np.clip(ao, .1, 1)]), 84)
        picture(out, name + '_relieve', np.dstack([.5 - .5 * gx * bump * k, .5 - .5 * gy * bump * k, np.clip(self.r, 0, 1), np.ones_like(z)]), 80)


def picture(out, name, px, quality):
    h, w, _ = px.shape; img = bpy.data.images.new(name, w, h, alpha=True); img.colorspace_settings.name = 'Non-Color'; img.alpha_mode = 'STRAIGHT'
    img.pixels.foreach_set(px[::-1].astype(F).ravel())
    path = os.path.join(out, name + '.webp'); img.filepath_raw = path; img.file_format = 'WEBP'; img.save(quality=quality)
    print('BAKED', name, w, h, os.path.getsize(path) // 1024, 'KB')


def blade(bend, height):
    def f(u, v):
        t = (u + 1) / 2; e = v - bend * (t * t - .3); w = np.sqrt(np.clip(1 - t, 0, 1)) * np.clip(t * 9, 0, 1)
        fold = np.abs(e) / np.maximum(w, 1e-3)
        return np.where((fold < 1) & (t > 0) & (t < 1), height * (.35 + .65 * np.sin(np.clip(t, 0, 1) * 2.6)) + .0016 * (1 - fold), np.nan), (.52 + .62 * t) * (.82 + .30 * (e > 0))
    return f


def leaf(kind, curl):
    """A fallen leaf: oval, or a maple with five points. The edges curl up as it dries."""
    def f(u, v):
        r, a = np.hypot(u, v), np.arctan2(v, u)
        edge = np.where(np.abs(v) < .92 * np.sqrt(np.clip(1 - u * u, 0, 1)) * (.86 + .14 * u), 1., -1.) if kind == 0 else (.40 + .60 * np.abs(np.cos(a * 2.5)) ** .55 * (.74 + .26 * np.cos(a))) - r
        vein = np.exp(-(v / .045) ** 2) if kind == 0 else np.exp(-((np.abs(np.sin(a * 2.5)) * r) / .055) ** 2)
        side = np.exp(-((np.mod(u * 5 + np.abs(v) * 2.2, 1) - .5) / .11) ** 2) if kind == 0 else 0
        h = .004 + curl * (v * v * .010 + u * u * .006) + .0016 * vein + .0006 * side
        return np.where(edge > 0, h, np.nan), .80 + .16 * u * curl + .36 * vein + .10 * side
    return f


def twig(u, v): return np.where((np.abs(v - .5 * np.sin(u * 3.1)) < .6) & (np.abs(u) < 1), .002 + .010 * np.sqrt(np.clip(1 - ((v - .5 * np.sin(u * 3.1)) / .6) ** 2, 0, 1)), np.nan), .8 + .3 * np.sin(u * 40) ** 8
def clover(u, v):
    r, a = np.hypot(u, v), np.arctan2(v, u); lobe = np.abs(np.sin(a * 1.5)) ** .45
    mark = np.exp(-((r - .52) / .10) ** 2)
    return np.where(r < .97 * lobe - .10 * (np.abs(np.cos(a * 1.5)) < .10), .016 + .006 * r, np.nan), .72 + .32 * r + .30 * mark


def stone(g):
    cuts = [(k * 1.047 + g.uniform(-.35, .35), g.uniform(.9, 2.2), g.uniform(.72, 1.0)) for k in range(6)]
    def f(u, v):
        z = np.full(np.broadcast_shapes(u.shape, v.shape), g.uniform(.5, .85))
        for b, s, d in cuts: z = np.minimum(z, s * (d - u * math.cos(b) - v * math.sin(b)))
        return z, .75 + .5 * z
    return f


def pebbles(t, n, where, lo, hi):
    g = t.rng
    def put(x, y):
        r = lo * (hi / lo) ** (g.random() ** 1.9); s = stone(g); grey = g.uniform(.07, .17); warm = g.uniform(.86, 1.08)
        t.lay(x, y, g.random() * 6.3, r * 1.2, r, lambda u, v: (lambda z, k: (np.where(z > .03, r * (z - .35), np.nan), k))(*s(u, v)), (grey * 1.06, grey, grey * warm), g.uniform(.62, .88))
    t.scatter(n, where, put)


def earth(t, tone=1.):
    big, mid, fine = t.noise(.10, 2.4, 1, 1.6), t.noise(.02, .30, 2, 1.4), t.noise(.005, .05, 3, .8)
    t.z = .020 * big + .008 * mid + .0028 * fine
    damp = smooth(t.noise(.10, 1.6, 4, 1.5), -.6, .7); s = (.046 + .050 * (1 - damp)) * (1 + .30 * mid + .32 * fine) * tone
    t.c = np.dstack([s * 1.20, s * .96, s * .70]).astype(F); t.r = (.96 - .22 * damp).astype(F)
    return big, damp


def cesped(out):
    t = Tile(1024, 1024, 2.56, 2.56, 5); g = t.rng; big, damp = earth(t)
    moss = smooth(t.noise(.03, .8, 7, 1.4), .1, .8); up = t.noise(.004, .02, 8, .4)
    t.z += .006 * moss * (1 + .5 * up); t.c = (t.c * (1 - .8 * moss[..., None]) + np.array([.050, .072, .020]) * ((1 + .45 * up) * .8 * moss)[..., None]).astype(F)
    pebbles(t, 260, smooth(big, .4, -.8) + .02, .006, .022)
    for _ in range(150):
        k = g.uniform(.8, 1.2); t.lay(*g.uniform(0, 2.56, 2), g.random() * 6.3, g.uniform(.018, .034), g.uniform(.009, .017), leaf(0, g.uniform(.2, 1)), np.array([.15, .092, .038]) * k)
    lush = smooth(t.noise(.05, 1.0, 9, 1.5), -.8, .5)
    def tuft(x, y):
        a = g.random() * 6.3; dry = g.random() < .13; hue = g.uniform(-.12, .16)
        for _ in range(5):
            long = g.uniform(.022, .058); b = a + g.normal(0, .9); col = np.array([.17, .135, .058]) if dry else np.array([.062 + .10 * max(0, hue), .112, .030 - .05 * min(0, hue)])
            t.lay(x + g.normal(0, .008), y + g.normal(0, .008), b, long, g.uniform(.0030, .0052), blade(g.uniform(-1.6, 1.6), g.uniform(.008, .022)), col * g.uniform(.7, 1.35), .62)
    t.scatter(5200, lush + .03, tuft)
    patch = smooth(t.noise(.10, 1.2, 10, 1.6), .55, 1.1)
    t.scatter(620, patch + 1e-4, lambda x, y: t.lay(x, y, g.random() * 6.3, *(2 * [g.uniform(.010, .018)]), clover, np.array([.052, .120, .040]) * g.uniform(.75, 1.25), .55))
    t.save(out, 'cesped', .85)


def hojarasca(out):
    t = Tile(1024, 1024, 2.56, 2.56, 6); g = t.rng; big, damp = earth(t, .85)
    pebbles(t, 700, smooth(big, .6, -.6) + .05, .006, .040)
    dye = [(.17, .095, .034), (.105, .058, .026), (.20, .135, .060), (.125, .044, .022), (.090, .078, .034), (.070, .044, .028)]
    lie = smooth(t.noise(.10, 1.3, 11, 1.5), -.9, .6)
    def put(x, y):
        maple = g.random() < .34; long = g.uniform(.026, .055); c = np.array(dye[g.integers(0, 6)]) * g.uniform(.65, 1.3)
        t.lay(x, y, g.random() * 6.3, long, long * (.95 if maple else g.uniform(.36, .55)), leaf(int(maple), g.uniform(.2, 1.7)), c, g.uniform(.55, .85))
    t.scatter(1500, lie + .05, put)
    for _ in range(150):
        long = g.uniform(.05, .22); t.lay(*g.uniform(0, 2.56, 2), g.random() * 6.3, long, g.uniform(.004, .010), twig, np.array([.085, .062, .044]) * g.uniform(.6, 1.4), .8)
    t.scatter(1300, lie + .05, put)
    moss = smooth(t.noise(.02, .5, 12, 1.2), .75, 1.2); up = t.noise(.004, .02, 8, .4)
    t.z += .010 * moss * (1 + .4 * up); t.c = (t.c * (1 - moss[..., None]) + np.array([.056, .080, .020]) * ((1 + .5 * up) * moss)[..., None]).astype(F)
    t.save(out, 'hojarasca', .9)


def roca(out):
    t = Tile(1024, 1024, 2.56, 2.56, 7); g = t.rng
    big, mid, fine = t.noise(.25, 2.5, 21, 1.9), t.noise(.03, .5, 22, 1.7), t.noise(.005, .05, 23, .8)

    def chips(n, reach, bowl, tip, seed):
        """Where the hammer of the frost has struck: shallow bowls that meet in sharp ridges."""
        r = np.random.default_rng(seed); z = np.full((t.h, t.w), 9., F); k = int(reach / t.m); y, x = np.mgrid[-k:k + 1, -k:k + 1].astype(F) * t.m
        for _ in range(n):
            i, j = r.integers(0, t.w), r.integers(0, t.h); w = np.ix_((np.arange(-k, k + 1) + j) % t.h, (np.arange(-k, k + 1) + i) % t.w); a = r.uniform(0, math.tau); s = r.uniform(.4, 1.) * tip
            # longer along the bed than across it
            z[w] = np.minimum(z[w], r.uniform(0, 1) * reach * tip * .8 + (x * x * .55 + y * y * 1.5) / (2 * bowl * r.uniform(.6, 1.6)) + s * (x * math.cos(a) + y * math.sin(a)) + .004 * mid[w])
        return np.minimum(z, reach * tip * 2)
    def split(n, seed, bend, width, squash=1.7):
        """Straight cracks that meet at corners: the borders between the nearest of n points. Beds make them run lengthwise."""
        r = np.random.default_rng(seed); one = np.full((t.h, t.w), 9., F); two = one.copy()
        x, y = np.arange(t.w)[None] * t.m + bend * t.noise(.04, .8, seed + 1, 1.7), np.arange(t.h)[:, None] * t.m + bend * t.noise(.04, .8, seed + 2, 1.7)
        for px, py in r.uniform(0, t.sx, (n, 2)):
            d = np.hypot((x - px + t.sx / 2) % t.sx - t.sx / 2, ((y - py + t.sy / 2) % t.sy - t.sy / 2) * squash); two = np.minimum(two, np.maximum(one, d)); one = np.minimum(one, d)
        return 1 - smooth(two - one, 0, width)
    broad, small = chips(260, .80, .34, .16, 51), chips(2600, .26, .085, .20, 52)
    crack = np.maximum(split(16, 61, .07, .016) * smooth(t.noise(.2, 2, 65, 1.6), -.5, .2), split(70, 71, .05, .008) * smooth(t.noise(.2, 1.4, 75, 1.6), .15, .5))
    rugged = smooth(t.noise(.15, 1.6, 55, 1.7), -.5, .5)
    t.z = (.040 * big + .95 * broad + .60 * small * rugged + .0045 * mid + .0011 * fine - .014 * crack).astype(F)
    pit = smooth(t.noise(.007, .04, 28, .6), .95, 1.25); t.z -= .003 * pit
    edge = np.clip((t.z - t.blur(t.z, .016)) * 75, -1, 1); stain = smooth(t.noise(.12, 2.5, 29, 1.8), -.8, .9); iron = smooth(t.noise(.10, 1.6, 30, 1.8), .45, 1.2)
    v = .165 * (1 + .07 * mid + .16 * fine + .10 * big) * (.72 + .42 * stain) * (1 + .48 * np.maximum(edge, 0)) * (1 - .34 * np.maximum(-edge, 0)) * (1 - .72 * crack) * (1 - .35 * pit)
    c = np.dstack([v * 1.02, v, v * .955]); c = c * (1 - .45 * iron[..., None]) + c * np.array([1.45, .98, .62]) * (.45 * iron)[..., None]
    rough = .82 + .06 * fine - .10 * stain
    # lichens: round crusts that grew into each other, pale, sage and a few orange
    for k in range(150):
        r = g.uniform(.008, .05) if k < 120 else g.uniform(.05, .12); tint = [(.30, .31, .24), (.17, .20, .12), (.26, .27, .25), (.30, .17, .045)][g.choice(4, p=[.36, .34, .22, .08])]; n = int(r * 1.5 / t.m) + 2
        i, j = g.integers(0, t.w), g.integers(0, t.h); w = np.ix_((np.arange(-n, n + 1) + j) % t.h, (np.arange(-n, n + 1) + i) % t.w)
        q = np.hypot(*np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1))) * t.m / r + .34 * mid[w] + .30 * fine[w]
        a = smooth(q, 1., .82) * (.42 + .58 * smooth(q, .30, .85)) * smooth(fine[w], -1.1, -.2) * (1 - crack[w]) * .72
        c[w] = c[w] * (1 - a[..., None]) + np.array(tint) * (.62 * (1 + .30 * fine[w]) * a)[..., None]; t.z[w] += .0022 * a; rough[w] = rough[w] * (1 - a) + .95 * a
    t.c, t.r = np.clip(c, .004, .8).astype(F), rough.astype(F)
    t.save(out, 'roca', .9, .8)


def corteza(out):
    t = Tile(512, 1024, 1., 2., 8)
    warp = t.noise(.10, 1., 31, 1.8); a = t.noise(.016, .13, 32, 1.1, 5.5); b = t.noise(.010, .07, 33, 1., 4.); fine = t.noise(.004, .03, 34, .7, 2.2)
    furrow = 1 - smooth(np.abs(a + .22 * warp), .0, .40); split = 1 - smooth(np.abs(t.noise(.02, .22, 35, 1.4, .45)), 0, .10)
    plate = np.floor((b + .5 * a) * 3) / 3
    t.z = (.008 * a - .017 * furrow + .008 * plate + .0036 * b - .009 * split * (1 - furrow) + .0016 * fine).astype(F)
    edge = np.clip((t.z - t.blur(t.z, .010)) * 80, -1, 1); grey = smooth(t.noise(.06, 1.1, 36, 1.5), -.5, .8)
    v = .115 * (1 + .28 * plate + .24 * fine + .30 * np.maximum(edge, 0)) * (1 - .74 * furrow) * (1 - .4 * split)
    c = np.dstack([v * (1.32 - .22 * grey), v * (1. + .04 * grey), v * (.74 + .24 * grey)])
    crust = smooth(t.noise(.012, .12, 37, 1.), .75, 1.15) * (1 - furrow)
    t.c = np.clip(c * (1 - .7 * crust[..., None]) + np.array([.20, .215, .165]) * (.7 * crust * (1 + .3 * fine))[..., None], .003, .7).astype(F)
    t.r = (.90 - .10 * edge + .05 * fine).astype(F)
    t.save(out, 'corteza', 1., 1.1)


TILES = dict(cesped=cesped, hojarasca=hojarasca, roca=roca, corteza=corteza)
