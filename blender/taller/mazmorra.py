# The floors of the dungeons, carved as real relief: every flag is cut, chipped, tilted and cracked on its own, the
# joints are packed with earth, and thousands of stones lie where the slabs have failed. From that relief come the
# two pictures the game loads: the colour, and the slope with how smooth and wet each spot can be.
#   losas   flags laid in courses, 10.24 m that repeat      cueva   shelves of bedrock with gravel, 10.24 m that repeat
#   salon   the rings of the hall of the throne: one twelfth of the turn across, 30.72 m from the middle down
#   piedra  a worn face without joints, 2.56 m, for steps
# Run: sh tools/blender/build.sh mazmorra [losas cueva salon piedra]
import bpy, math, os, sys, time, numpy as np
OUT, *WHICH = sys.argv[sys.argv.index('--') + 1:]
F = np.float32
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Field:
    """A piece of ground, W x H spots. `mx`, `my`: metres to a spot (mx may change with the row)."""
    def __init__(self, w, h, size_x, size_y, seed, polar=False):
        self.w, self.h, self.polar, self.rng = w, h, polar, np.random.default_rng(seed)
        self.my = size_y / h; self.sy = size_y; self.sx = size_x
        self.y = ((np.arange(h) + .5) * self.my).astype(F)
        self.span = (self.y * (math.tau / 12) if polar else np.full(h, size_x, F)).astype(F)   # metres across each row
        self.mx = self.span / w
        self.top = np.full((h, w), -.2, F); self.tone = np.zeros((h, w), F); self.warm = np.zeros((h, w), F)
        self.stone = np.zeros((h, w), F); self.wear = np.zeros((h, w), F)

    def noise(self, lo, hi, seed, slope=1.7):
        """Seamless noise with features from `lo` to `hi` metres, between -1 and 1 or so."""
        g = np.random.default_rng(seed)
        fx, fy = np.fft.rfftfreq(self.w, (self.sx if not self.polar else 8.) / self.w), np.fft.fftfreq(self.h, self.my)
        f = np.hypot(*np.meshgrid(fx, fy)); band = (f > 1 / hi) * np.exp(-(f * lo) ** 2 * 1.2); f[0, 0] = 1
        z = np.fft.irfft2(np.fft.rfft2(g.standard_normal((self.h, self.w))) * band * f ** -slope, s=(self.h, self.w)).astype(F)
        return z / (z.std() * 2.2)

    def blur(self, z, r):
        fx, fy = np.fft.rfftfreq(self.w, (self.sx if not self.polar else 8.) / self.w), np.fft.fftfreq(self.h, self.my)
        k = np.exp(-2 * (math.pi * r) ** 2 * (fx[None] ** 2 + fy[:, None] ** 2))
        return np.fft.irfft2(np.fft.rfft2(z) * k, s=(self.h, self.w)).astype(F)

    def window(self, x0, x1, y0, y1):
        """Rows and columns (wrapped) of a box in metres, and the metres of each spot from its corner. x is a share of the turn if polar."""
        j = np.arange(math.floor(y0 / self.my), math.ceil(y1 / self.my) + 1)
        if self.polar: j = j[(j >= 0) & (j < self.h)]
        i = np.arange(math.floor(x0 / self.sx * self.w), math.ceil(x1 / self.sx * self.w) + 1)
        return j % self.h, i % self.w, ((j + .5) * self.my).astype(F), ((i + .5) / self.w * self.sx).astype(F)


def common(f):
    """Noises that every stone cuts from its own place."""
    f.rough = f.noise(.012, .5, 11, 1.5); f.fine = f.noise(.006, .08, 12, .9); f.big = f.noise(.08, 3, 13, 1.6); f.wob = f.noise(.03, .35, 14, 1.3)
    r = f.noise(.02, .6, 15, 1.35)
    f.flake = np.floor(r * 3.2 + .5 * f.big) / 3.2                       # the face comes off in thin sheets
    f.hair = 1 - smooth(np.abs(f.noise(.02, .9, 16, 1.5)), 0, .020)       # hairline cracks
    f.pit = smooth(f.noise(.008, .05, 17, .6), .62, 1.0)


def lay(f, poly, box, base, chips=1., round_=.030, surface=1., tilt=.022, tone=None):
    """One stone: `poly` is a list of (nx, ny, d) half planes in metres around the middle of `box`."""
    g = f.rng; x0, x1, y0, y1 = box
    J, I, Y, X = f.window(x0, x1, y0, y1)
    if not len(J): return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    v = (Y - cy)[:, None]; u = (X - cx)[None] * ((Y * (math.tau / 12) / f.sx)[:, None] if f.polar else 1.)
    dj, di = g.integers(0, f.h), g.integers(0, f.w)                      # its own cut of the quarry
    take = lambda z: z[np.ix_((J + dj) % f.h, (I + di) % f.w)]
    wob, rough, fine, flake, hair, pit = map(take, (f.wob, f.rough, f.fine, f.flake, f.hair, f.pit))
    d = np.full(np.broadcast_shapes(u.shape, v.shape), 9., F)
    for nx, ny, e in poly: d = np.minimum(d, e - nx * u - ny * v)
    d = d - .012 * (wob + 1) - .020 * chips * smooth(wob + .5 * rough, .35, 1.2) - .004 * fine
    if d.max() <= 0: return
    t = np.clip(d / round_, 0, 1); shoulder = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    a, b = g.normal(0, tilt, 2)
    h = base + a * u + b * v + surface * (.0075 * rough + .0090 * flake + .0016 * fine - .006 * hair - .0055 * pit)
    h = h - .085 * (1 - shoulder)
    # edges bitten off
    bite = smooth(rough + .6 * wob, .7, 1.5) * smooth(d, .16, .02) * chips
    h = h - .028 * bite
    w = np.ix_(J, I); old = f.top[w]; on = (d > 0) & (h > old)
    f.top[w] = np.where(on, h, old)
    tone = g.normal(0, 1) if tone is None else tone; warm = g.normal(0, 1)
    f.tone[w] = np.where(on, tone, f.tone[w]); f.warm[w] = np.where(on, warm, f.warm[w])
    f.stone[w] = np.where(on, smooth(d, .004, .03) * (1 - .8 * bite) * (1 - .85 * hair) * (1 - .5 * pit), f.stone[w])
    f.wear[w] = np.where(on, smooth(d, .07, .015), f.wear[w])


def quad(g, w, h, jit=.035):
    """Half planes of a stone of w x h that nobody cut quite square."""
    c = [np.array([sx * w / 2, sy * h / 2]) + g.uniform(-jit, jit, 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    out = []
    for p, q in zip(c, c[1:] + c[:1]):
        e = q - p; n = np.array([e[1], -e[0]]) / np.hypot(*e); out.append((n[0], n[1], float(n @ p)))
    return out


def flag(f, box, gap=.016, broken=.20, lost=.022):
    """A flag in its place: whole, with a corner gone, split in pieces, or sunk under the earth."""
    g = f.rng; x0, x1, y0, y1 = box; k = (y0 + y1) / 2 * (math.tau / 12) / f.sx if f.polar else 1.
    w, h = (x1 - x0) * k - gap, y1 - y0 - gap; poly = quad(g, w, h, .022); base = g.normal(0, .009); fate = g.random()
    pad = .05; big = (x0 - pad / k, x1 + pad / k, y0 - pad, y1 + pad)
    if fate < lost: base = -.062
    corner = lambda: (lambda a: (math.cos(a), math.sin(a)))(g.choice([-1, 1]) * math.atan2(h, w) * g.uniform(.8, 1.2) + (math.pi if g.random() < .5 else 0))
    if g.random() < .34:                                                 # a corner knocked off, left beside it or carried away
        n = corner(); e = abs(n[0]) * w / 2 + abs(n[1]) * h / 2 - g.uniform(.10, .32) * min(w, h)
        if g.random() < .55: lay(f, poly + [(-n[0], -n[1], -e - .014)], big, base - g.uniform(.01, .035), 1.3, .022, 1, .07)
        poly = poly + [(*n, e)]
    if lost <= fate < lost + broken:                                     # split from side to side, and each piece settled its own way
        a = g.uniform(0, math.pi) if w < h * 1.5 else g.uniform(-.6, .6); n = (math.cos(a), math.sin(a)); e = g.uniform(-.16, .16) * min(w, h)
        halves = [poly + [(*n, e - .006)], poly + [(-n[0], -n[1], -e - .006)]]
        if g.random() < .5:
            a2 = a + g.uniform(.8, 2.2); m = (math.cos(a2), math.sin(a2)); e2 = g.uniform(-.1, .1) * min(w, h); half = halves.pop()
            halves += [half + [(*m, e2 - .006)], half + [(-m[0], -m[1], -e2 - .006)]]
        t = g.normal(0, 1)
        for q in halves: lay(f, q, big, base + g.normal(0, .008), 1.2, .020, 1, .040, t + g.normal(0, .15))
    else: lay(f, poly, big, base, 1, .030, 1, .020)


def pebbles(f, n, where, lo, hi, sink=.45):
    """Loose stones, angular, resting on whatever is below. `where`: how likely each spot is to hold one."""
    g = f.rng; cum = np.cumsum((where * (f.mx / f.mx.max())[:, None]).ravel(), dtype=np.float64); at = np.searchsorted(cum, g.random(n) * cum[-1])
    for k in at:
        j, i = divmod(int(k), f.w); r = lo * (hi / lo) ** (g.random() ** 1.9)
        rx = min(int(r * 1.5 / max(f.mx[j], 1e-4)) + 2, f.w // 3); ry = int(r * 1.5 / f.my) + 2
        J = np.arange(j - ry, j + ry + 1)
        if f.polar: J = J[(J >= 0) & (J < f.h)]
        I = np.arange(i - rx, i + rx + 1) % f.w
        u = (np.arange(-rx, rx + 1) * f.mx[j])[None] / r; v = ((J - j) * f.my)[:, None] / r; J = J % f.h
        a = g.random() * 6.3; u, v = (u * math.cos(a) - v * math.sin(a)) * g.uniform(.8, 1.4), u * math.sin(a) + v * math.cos(a)
        # a lump of rock from above: the lowest of several tilted planes
        z = np.full(np.broadcast_shapes(u.shape, v.shape), g.uniform(.55, .9))
        for c in range(6):
            b = c * 1.047 + g.uniform(-.35, .35); s = g.uniform(.9, 2.2); z = np.minimum(z, s * (g.uniform(.72, 1.05) - u * math.cos(b) - v * math.sin(b)))
        w = np.ix_(J, I); old = f.top[w]; h = f.top[j, i] + r * (z - sink); on = (z > .05) & (h > old)
        f.top[w] = np.where(on, h, old); f.tone[w] = np.where(on, g.normal(-1.5, 1.0), f.tone[w]); f.warm[w] = np.where(on, g.normal(0, 1), f.warm[w])
        f.stone[w] = np.where(on, .30, f.stone[w]); f.wear[w] = np.where(on, .5 * (z > .5), f.wear[w])


def finish(f, name, level=-.040, gravel=(9000, .010, .045), litter=(500, .012, .05), heap=.0):
    """Earth in every hollow, stones over it, and the two pictures."""
    e = level + .011 * f.big + .006 * f.rough + .0022 * f.fine + heap * smooth(f.big + .3 * f.wob, .45, 1.1)
    soft = np.clip((e - f.top) / .012 + .5, 0, 1); f.top = np.maximum(f.top, e) + .003 * soft * (1 - soft)
    keep = 1 - soft; f.stone *= keep; f.wear *= keep; f.tone *= keep; f.warm *= keep; dirt = soft
    pebbles(f, gravel[0], dirt * smooth(f.big + .5 * f.wob, -.7, .6) + .02 * dirt, *gravel[1:])
    pebbles(f, litter[0], (1 - dirt) * smooth(f.big, .1, 1.) ** 2 + .01, *litter[1:], .3)
    z = f.top; gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * np.maximum(f.mx, 1e-4))[:, None]; gy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / (2 * f.my)
    # how buried each spot is, at the scale of a chip, a joint and a slab
    ao = 1.
    for r, k in ((.012, 26.), (.035, 15.), (.10, 9.)): ao = ao * (1 - np.clip((f.blur(z, r) - z) * k, 0, .55))
    edge = np.clip((z - f.blur(z, .018)) * 95, 0, 1)
    stain, soot = smooth(f.noise(.05, 2.5, 21, 1.5), -.6, .9), smooth(f.noise(.10, 4, 22, 1.7), .25, 1.1)
    g = .235 * np.clip(1 + .24 * f.tone, .35, 1.7) * (1 + .24 * f.rough + .17 * f.flake + .16 * f.fine) * (.74 + .36 * stain) * (1 - .40 * soot)
    g = np.clip(g * (1 + .85 * edge * (.4 + .6 * f.wear)), .012, .75)
    warm = np.clip(.020 + .026 * f.warm + .05 * (stain - .5), -.045, .10)
    rock = np.stack([g * (1 + warm), g * (1 + .10 * warm), g * (1 - 1.1 * warm)], -1)
    # earth: nearly black where it is damp, dusty on top, with moss in the sheltered joints
    damp = smooth(f.noise(.08, 1.6, 23, 1.4), -.4, .7); s = (.040 + .060 * (1 - damp)) * (1 + .35 * f.fine + .25 * f.rough)
    moss = smooth(f.noise(.05, 1.8, 24, 1.3), .45, 1.0) * smooth(ao, .95, .45)
    earth = np.stack([s * 1.18, s, s * .80], -1); bare = np.clip(f.stone / .3, 0, 1)[..., None]
    c = earth * (1 - bare) + rock * bare
    c = c * (1 - .75 * moss[..., None]) + np.array([.030, .040, .014]) * (1 + .5 * f.fine[..., None]) * .75 * moss[..., None]
    c = c * (ao ** 1.15)[..., None]
    slope = np.hypot(gx, gy)
    wet = np.where(f.stone > .32, f.stone, .12 * f.stone) * (1 - smooth(slope, .25, .9)) * (1 - .8 * moss) * np.clip(.62 + .30 * f.big - .35 * f.flake + .25 * (1 - f.fine), .15, 1) * smooth(ao, .35, .85)
    shade = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - .055)
    save(f'{name}_color', shade(np.clip(c, 0, 1)))
    k = 1 / np.sqrt(1 + (gx * .9) ** 2 + (gy * .9) ** 2)
    save(f'{name}_relieve', np.stack([.5 - .5 * gx * .9 * k, .5 - .5 * gy * .9 * k, np.clip(wet, 0, 1)], -1))


def save(name, rgb):
    h, w, _ = rgb.shape; img = bpy.data.images.new(name, w, h, alpha=False); img.colorspace_settings.name = 'Non-Color'
    px = np.ones((h, w, 4), F); px[..., :3] = rgb[::-1]                  # the first row is the top of the picture
    img.pixels.foreach_set(px.ravel())
    path = os.path.join(OUT, name + '.webp'); img.filepath_raw = path; img.file_format = 'WEBP'; img.save(quality=82 if name.endswith('color') else 66); print('BAKED', name, w, h, os.path.getsize(path) // 1024, 'KB')


def losas():
    f = Field(2048, 2048, 10.24, 10.24, 4); common(f); g = f.rng; y, rows = 0, []
    cut = np.cumsum([1.12, .86, 1.24, .98, .74, 1.18, 1.02, .88, 1.10, .94]); cut *= 10.24 / cut[-1]
    for y1 in cut:
        x, start = g.uniform(0, 2), None; end = x + 10.24
        while x < end - .01:
            w = g.uniform(.72, 1.95); w = end - x if end - x - w < .7 else w; row = (x, x + w, y, y1)
            if w > 1.0 and y1 - y > .95 and g.random() < .30:             # two low stones instead of one
                m = y + (y1 - y) * g.uniform(.42, .58); flag(f, (x, x + w, y, m)); flag(f, (x, x + w, m, y1))
            else: flag(f, row)
            x += w
        y = y1
    finish(f, 'losas', -.034, (10500, .009, .042), (650, .010, .055))


def salon():
    f = Field(1024, 4096, 1., 30.72, 6, True); common(f); g = f.rng; y = .02
    while y < 30.7:
        y1 = min(30.72, y + g.choice([1.02, 1.30, 1.52, 1.52, 1.75])); arc = (y + y1) / 2 * math.tau / 12; n = max(1, round(arc / 1.65)); x = g.random()
        cuts = np.sort((np.arange(n) + g.uniform(-.17, .17, n)) / n); cuts = np.append(cuts, cuts[0] + 1)
        for a, b in zip(cuts, cuts[1:]): flag(f, (x + a, x + b, y, y1), .018, broken=.24, lost=0)
        y = y1
    finish(f, 'salon', -.038, (26000, .009, .040), (1500, .010, .050))


def cueva():
    """Bedrock: strata that broke off in shelves, split by long faults, with slabs that came loose and gravel in every hollow."""
    f = Field(2048, 2048, 10.24, 10.24, 8); common(f); g = f.rng
    swell, bend, chip = f.noise(.25, 5, 31, 1.9), f.noise(.10, 1.6, 32, 1.4), f.noise(.03, .45, 33, 1.2)
    # shelves: the ground climbs by steps with ragged edges
    lift = (swell + .30 * bend + .075 * chip) * 3.4; level = np.floor(lift); part = lift - level
    shelf = level + smooth(part, .0, .10) - 1; edge = 1 - smooth(part, .0, .16)
    # faults: thin lines where two fields of noise cross zero
    fault = np.zeros_like(swell)
    for k, (lo, hi, w) in enumerate(((.10, 3.2, .030), (.06, 1.5, .034), (.04, .8, .030))):
        z = f.noise(lo, hi, 41 + k, 1.5) + .05 * chip; fault = np.maximum(fault, (1 - smooth(np.abs(z), 0, w)) * smooth(f.noise(.3, 3, 51 + k, 1.6), -.7 + .35 * k, .2 + .35 * k))
    f.top = .034 * shelf + .012 * bend + .0095 * f.rough + .0100 * f.flake + .0020 * f.fine - .050 * fault - .009 * f.hair - .007 * f.pit
    f.stone[:] = (1 - .9 * fault) * (1 - .85 * f.hair) * (1 - .5 * f.pit); f.wear = edge * .9
    pick = g.normal(0, 1, 64); f.tone = pick[level.astype(int) % 64].astype(F) * .75 + .8 * bend; f.warm = pick[(level.astype(int) + 17) % 64].astype(F) * .8
    # loose slabs lying on it, some alone and some in heaps
    for _ in range(46):
        x, y = g.uniform(0, 10.24, 2); r = .16 + .50 * g.random() ** 1.7; n = g.integers(5, 8); a = np.sort((np.arange(n) + g.uniform(-.3, .3, n)) / n * math.tau)
        base = f.top[int(y / f.my) % f.h, int(x / f.mx[0]) % f.w] + g.uniform(.012, .05)
        lay(f, [(math.cos(t), math.sin(t), r * g.uniform(.62, 1.05)) for t in a], (x - r * 1.5, x + r * 1.5, y - r * 1.5, y + r * 1.5), base, 1.9, .045, 2.2, .075)
    finish(f, 'cueva', float(np.quantile(f.top, .27)), (17000, .010, .070), (2600, .012, .085), .020)


def piedra():
    f = Field(1024, 1024, 2.56, 2.56, 9); common(f)
    f.top = .0055 * f.rough + .0065 * f.flake + .0018 * f.fine - .007 * f.hair - .006 * f.pit
    f.stone = (1 - .85 * f.hair) * (1 - .5 * f.pit); f.tone += .2 * f.big
    finish(f, 'piedra', -.2, (1, .01, .011), (60, .006, .014))


os.makedirs(OUT, exist_ok=True)
for name in WHICH or ['losas', 'cueva', 'salon', 'piedra']:
    t = time.time(); globals()[name](); print('PANEL', name, round(time.time() - t, 1), 's')
