# The matter of the drawn cuts (src/crescent.ts): what a blade of each kind leaves in the air, laid out straight. Ice is sculpted
# crystal that grows and breaks. The others are brushwork in a real flow of air (Jos Stam's Stable Fluids, solved with Fourier
# transforms) that tears it apart: fire burns, rises and cools in it, and water is a sheet with relief, lit from above.
# Blender's own gas and liquid were tried first: the gas swells into balls and the liquid breaks into blots, with no edge or direction.
#
# Every sheet has the same layout, so that one shader draws them all: 16 frames from top to bottom, each one a stretch of 4 × 1 that
# meets itself at both ends. The blade runs to the right and its edge is at V0 of the height: above it is only what flies off, and below it
# the body, down to its last hair. Red is how much it covers, green how hot or bright it is, and blue its light, from ink to lit.
#   sh tools/blender/build.sh estelas            the seven, some two minutes. It also takes their names:
#                                                acero fuego agua hielo rayo magia sombra. It needs ffmpeg
import bpy, math, os, shutil, subprocess, sys, tempfile, time
import numpy as np

OUT, NAMES = sys.argv[sys.argv.index('--') + 1], ' '.join(sys.argv[sys.argv.index('--') + 2:]).split()
F = np.float32
W, H, FRAMES, V0 = 768, 192, 16, .78
BW, BH = W * 2, H * 2                                     # painted at twice the size
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ------------------------------------------------------------ a strip of air that closes on itself from end to end
def sample(a, x, y):
    h, w = a.shape; y = np.clip(y, 0, h - 1.001); i = np.floor(x).astype(np.int32); j = y.astype(np.int32); fx, fy = (x - i).astype(F), (y - j).astype(F); i %= w; k = (i + 1) % w
    return (a[j, i] * (1 - fx) + a[j, k] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, k] * fx) * fy
def blur(a, sx, sy=None):
    sy = sx if sy is None else sy; h, w = a.shape; k = np.exp(-2 * np.pi ** 2 * ((sy * np.fft.fftfreq(h)[:, None]) ** 2 + (sx * np.fft.rfftfreq(w)[None]) ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * k, s=(h, w)).astype(F)
def wild(h, w, sx, sy, seed):
    """Smooth noise with spread one."""
    a = blur(np.random.default_rng(seed).normal(size=(h, w)).astype(F), sx, sy); return a / a.std()
class Air:
    """Solved at half the size of the picture. It carries where each point came from, so threads stay thin however long they stretch."""
    def __init__(self):
        h, w = self.h, self.w = BH // 2, BW // 2; self.u = np.zeros((h, w), F); self.v = np.zeros((h, w), F); self.gy, self.gx = np.mgrid[0:h, 0:w].astype(F); self.dx, self.dy = np.zeros((h, w), F), np.zeros((h, w), F)
        self.ky, self.kx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; self.k2 = self.kx ** 2 + self.ky ** 2; self.k2[0, 0] = 1
    def swirl(self, force, size, seed, where=1., long=1.):
        """Eddies of one size, `long` times as wide as they are high."""
        p = wild(self.h, self.w, size * long / 2, size / 2, seed) * size / 2; dy, dx = np.gradient(p); k = force / 2 / (np.hypot(dx, dy).std() + 1e-6); self.u += dy * k * where; self.v -= dx * k * where
    def push(self, u, v): self.u += .5 * u[::2, ::2]; self.v += .5 * v[::2, ::2]
    def step(self, thick=.35, keep=.985, curl=.10):
        w = np.gradient(self.v, axis=1) - np.gradient(self.u, axis=0); gy, gx = np.gradient(blur(np.abs(w), 1.5)); n = np.hypot(gx, gy) + 1e-5; self.u += curl * gy / n * w; self.v -= curl * gx / n * w
        x, y = self.gx - self.u, self.gy - self.v; mx, my = self.gx - .5 * (self.u + sample(self.u, x, y)), self.gy - .5 * (self.v + sample(self.v, x, y)); self.u, self.v = sample(self.u, mx, my) * keep, sample(self.v, mx, my) * keep
        a, b = np.fft.rfft2(self.u), np.fft.rfft2(self.v); d = (a * self.kx + b * self.ky) / self.k2; soft = np.exp(-2 * (np.pi * thick) ** 2 * self.k2 * (self.k2 < 1)); a, b = (a - d * self.kx) * soft, (b - d * self.ky) * soft
        self.u, self.v = np.fft.irfft2(a, s=(self.h, self.w)).astype(F), np.fft.irfft2(b, s=(self.h, self.w)).astype(F); x, y = self.gx - self.u, self.gy - self.v; self.dx, self.dy = sample(self.dx, x, y) - self.u, sample(self.dy, x, y) - self.v
    def carry(self, *all_):
        y, x = np.mgrid[0:BH, 0:BW].astype(F); u, v = (x - .5) / 2, (y - .5) / 2; fx, fy = x + 2 * sample(self.dx, u, v), y + 2 * sample(self.dy, u, v); return [sample(a, fx, fy) for a in all_]

y_, x_ = np.mgrid[0:BH, 0:BW].astype(F)
D = (V0 - (1 - (y_ + .5) / BH)) / V0                       # 0 on the edge, 1 at the last hair of the body, below 0 what flies off
TIMES = [0, 1, 3, 5, 8, 11, 15, 19, 24, 30, 36, 43, 51, 60, 70, 82]
halved = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
def sheet(name, frames):
    """`frames`: triples of pictures, of the size of a tile or twice that."""
    rim = np.minimum(np.arange(H), np.arange(H)[::-1]) / 9.; rim = np.clip(rim, 0, 1)[:, None]; tiles = []
    for r, g, b in frames:
        if r.shape[0] == BH: r, g, b = halved(r), halved(g), halved(b)
        tiles.append(np.stack([r * rim, g * rim, b], -1))
    a = np.concatenate(tiles, 0); raw = tempfile.NamedTemporaryFile(suffix='.rgb', delete=False); raw.write((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes()); raw.close()
    subprocess.run([os.environ.get('FFMPEG', 'ffmpeg'), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{a.shape[1]}x{a.shape[0]}', '-i', raw.name, '-pix_fmt', 'yuvj444p', '-q:v', '3', f'{OUT}/estela-{name}.jpg'], check=True); os.unlink(raw.name); print('PANEL', name, a.shape[1], a.shape[0])

# ------------------------------------------------------------ the brush
def slivers(g, n, d, long, thick, lean=0., power=1.):
    """Blades of paint, sharp at both ends and thickest near the front. `d`, `long`, `thick`: ranges, in shares of the body and of the stretch."""
    out = np.zeros((BH, BW), F)
    for _ in range(n):
        l = g.uniform(*long) * BW; t = d[0] + (d[1] - d[0]) * g.uniform() ** power; h = g.uniform(*thick) * BH * V0; x0 = g.uniform(0, BW); k = g.normal(0, 1) * lean + lean * .5; bow = g.normal(0, .025) * BH
        q = ((x_ - x0) % BW) / l; on = q < 1; r = np.where(on, q, 0); body = np.where(on, (r ** .9 * (1 - r) ** .42) * 2.1, 0) * h; c = (1 - V0 + t * V0) * BH + (r - .5) * l * k + bow * 4 * r * (1 - r)
        out = np.maximum(out, np.clip((body - np.abs(y_ - c)) / 1.6 + .5, 0, 1) * (body > .3))
    return out
def hairs(seed, fine=1.2, run=150):
    a = wild(BH, BW, run, fine, seed) + .55 * wild(BH, BW, run * .4, fine * 2.6, seed + 1); return np.clip(.5 + .30 * a, 0, 1)
def tear(paint, air, each=None, melt=5., cool=1., bite=None):
    """Lets the air work on a painted (cover, heat, light) and keeps the 16 frames. `bite`: what is eaten first, so that it ends in threads."""
    out = []
    for i in range(TIMES[-1] + 1):
        if i in TIMES: q = (i / TIMES[-1]) ** 1.3; s = .35 + melt * q; r, g, b = air.carry(*paint); r = r if bite is None else r * smooth(air.carry(bite)[0] + 1.02 - 1.55 * (i / TIMES[-1]) ** .85, 0, .34); r, g = blur(r, s).clip(0, 1), blur(g, s).clip(0, 1) * (1 - q * cool); out.append((r, g, blur(b, .5 + melt * .6 * q).clip(0, 1)))
        if each: each(i)
        air.step()
    return out

def acero():
    """Steel: a white edge, light combed into long blades and black ink between them. It ends in threads."""
    g = np.random.default_rng(4); hair = hairs(11); inner = 1 - .55 * smooth(D, .35, 1.) - .25 * smooth(wild(BH, BW, 120, 6, 13), -.4, 1.2)
    body = smooth(D, -.012, .012) * (1 - smooth(D, .50, 1.0)) * smooth(hair + inner - .95 * D, .20, .62)
    light = slivers(g, 46, (.02, .62), (.16, .55), (.008, .034), .010, 1.5); hot = slivers(g, 26, (.01, .34), (.10, .38), (.008, .026), .012, 1.4); ink = slivers(g, 44, (.13, .98), (.14, .60), (.010, .062), .012, .85)
    loose = slivers(g, 26, (-.24, -.02), (.03, .13), (.006, .017), .05); dark = slivers(g, 9, (-.16, .02), (.12, .34), (.005, .013), .02); torn = slivers(g, 22, (.55, 1.05), (.08, .34), (.006, .022), .03)
    cover = np.maximum.reduce([body * .92, ink * .97, light * .96, hot, loose * .95, dark * .9, torn * .85]); heat = np.maximum.reduce([(1 - smooth(D, .025, .11 + .05 * hair)) * smooth(D, -.012, .008), hot * .92, light * .60, loose * .62, body * (.30 - .28 * smooth(D, .1, .7)) + 0 * D]); heat *= 1 - np.maximum(ink * (1 - hot), dark)
    lit = np.clip(.62 + .5 * (hair - .5) - .42 * smooth(D, .35, .95), 0, 1); lit = lit * (1 - np.maximum(ink, dark)) ; lit = np.maximum(lit, np.maximum(light, np.maximum(hot, loose)))
    air = Air(); drag = smooth(D, -.25, .05) * (1 - smooth(D, .1, 1.)); lane = wild(BH, BW, 260, 7, 17); air.push(4.2 * drag * (1 + .75 * lane), -.60 * drag); air.swirl(.95, 30, 6, long=5); air.swirl(.55, 13, 7, long=4.5); air.swirl(.16, 6, 8, long=2)
    bite = np.clip(.5 + .24 * wild(BH, BW, 95, 3.2, 21) + .16 * wild(BH, BW, 40, 9, 22), 0, 1) * (1 - .45 * smooth(D, .2, .9)) + .35 * np.maximum(hot, light * .6)
    sheet('acero', tear((cover, heat, lit), air, lambda i: air.swirl(.17, 16, 20 + i, long=4) if i % 9 == 0 and i < 60 else None, 3.0, .75, bite))

def sombra():
    """Shadow: a mass of ink with a lit rim that comes undone in curls."""
    g = np.random.default_rng(31); hair = hairs(33, 2.2, 90); lump = wild(BH, BW, 46, 16, 35); edge = D - .035 * lump * smooth(D, -.2, .2)
    body = smooth(edge, -.02, .02) * (1 - smooth(D + .10 * lump, .62, .98)); ink = slivers(g, 40, (.05, 1.0), (.12, .5), (.016, .07), .02, .8); vein = slivers(g, 34, (.04, .8), (.10, .45), (.004, .011), .03, 1.1); fly = slivers(g, 24, (-.25, -.01), (.05, .20), (.006, .024), .08)
    rim = np.exp(-(edge / .034) ** 2) * smooth(hair, .12, .5); cover = np.maximum.reduce([body * (.80 + .2 * hair), ink, fly * .95, vein]); heat = np.maximum(rim, vein * .85) + .16 * smooth(hair, .62, .9) * body; lit = np.maximum(np.maximum(rim, vein), .30 * smooth(hair, .45, .95) * body * (1 - .7 * ink))
    air = Air(); drag = smooth(D, -.25, .1) * (1 - smooth(D, .1, 1.)); air.push(2.3 * drag, -1.15 * drag * smooth(lump, -1, 1.5)); air.swirl(1.15, 44, 36, long=2.2); air.swirl(.75, 19, 37, long=2.2); air.swirl(.24, 8, 38, long=1.5); bite = np.clip(.52 + .22 * wild(BH, BW, 60, 8, 41) + .14 * wild(BH, BW, 26, 14, 42), 0, 1) + .22 * vein
    sheet('sombra', tear((cover, heat, lit), air, lambda i: air.swirl(.26, 24, 40 + i, long=2) if i % 8 == 0 and i < 66 else None, 5., .7, bite))

def magia():
    """Arcana: veils of silk that turn over themselves, with stars and splinters between them."""
    g = np.random.default_rng(51); cover, heat, lit = (np.zeros((BH, BW), F) for _ in range(3)); t = x_ / BW * 2 * np.pi
    wave = lambda n, a: sum(a / (k + 1) * np.sin((k + 1) * n0 * t + g.uniform(0, 6.28)) for k, n0 in enumerate(n))
    for k in range(8):
        # each veil turns from its face to its side as it runs: there it narrows, folds and shines
        mid = [.70, .50, .30, .58, .16, .40, .80, .06][k]; c = mid + wave((1, 2), .085 + .05 * mid); phase = wave((1, 1), 1.5) + (1 + k % 2) * t; face = .56 + .44 * np.sin(phase); wide = (.020 + .150 * face) * (1.15 - .30 * mid); q = (D - c) / wide; on = 1 - smooth(np.abs(q), .93, 1.)
        roll = q * np.cos(phase * .5 + k); silk = .5 + .5 * np.sin(q * 21 + 1.8 * np.sin(t * 3 + k) + 2.5 * np.sin(q * 3 + k)); fold = smooth(np.abs(q), .80, .97) * on; sheen = np.exp(-((q - .55 * np.sin(phase * .5 + k)) / .20) ** 2)
        shade = np.clip(.40 - .42 * roll + .22 * sheen - .20 * (1 - silk), 0, 1) * on; shine = on * (.85 * fold * (.35 + .65 * smooth(np.sin(phase + 2), -.6, .6)) + .50 * sheen * (.4 + .6 * silk) + .5 * (1 - smooth(face, .12, .34)))
        lit = lit * (1 - on) + shade; heat = heat * (1 - .9 * on) + shine; cover = np.maximum(cover * (1 - .5 * on), on * (.62 + .38 * np.maximum(fold, silk * .7)))
    edge = np.exp(-((D - .02 - .030 * np.sin(t * 2 + 1) - .016 * np.sin(t * 5)) / .016) ** 2) * (.45 + .55 * np.sin(t * 2 + 2) ** 2); star = np.zeros((BH, BW), F)
    for _ in range(38):
        cx, cd, r = g.uniform(0, BW), g.uniform(-.24, .9), g.uniform(3, 11) * g.uniform(.5, 1.2); dx, dy = (x_ - cx + BW / 2) % BW - BW / 2, y_ - (1 - V0 + cd * V0) * BH; star = np.maximum(star, np.clip(1.25 - np.sqrt(np.abs(dx) / r) - np.sqrt(np.abs(dy) / r / .8), 0, 1) ** .7 * 1.2)
    chips = slivers(g, 26, (-.24, .5), (.02, .07), (.008, .022), .25); cover = np.maximum.reduce([cover, edge, star, chips * .9]); heat = np.maximum.reduce([heat, edge, star, chips * .55]); lit = np.maximum.reduce([lit, edge, star, chips])
    air = Air(); drag = smooth(D, -.25, .1) * (1 - smooth(D, .2, 1.)); air.push(2.2 * drag, -.50 * drag); air.swirl(.95, 60, 56, long=2.5); air.swirl(.42, 24, 57, long=3); bite = np.clip(.55 + .22 * wild(BH, BW, 70, 12, 61) + .10 * wild(BH, BW, 30, 6, 62), 0, 1) + .3 * np.maximum(star, heat * .5)
    sheet('magia', tear((cover.clip(0, 1), heat.clip(0, 1), lit.clip(0, 1)), air, lambda i: air.swirl(.13, 34, 60 + i, long=2.5) if i % 9 == 0 and i < 60 else None, 3.4, .6, bite))

def fuego():
    """Fire: hot at the edge, drawn out in tongues that climb, cool from yellow to dark red and break into burning lumps over their soot."""
    g = np.random.default_rng(5); hair = hairs(12, 2., 110); lump = np.clip(.5 + .30 * wild(BH, BW, 24, 10, 13) + .16 * wild(BH, BW, 10, 6, 14), 0, 1); long = wild(BH, BW, 120, 12, 15)
    edge = smooth(D, -.02, .02); hot = slivers(g, 34, (.01, .42), (.12, .42), (.012, .050), .02, 1.4); gap = slivers(g, 34, (.18, 1.0), (.12, .50), (.014, .060), .025, .8); lick = slivers(g, 22, (-.20, .02), (.05, .20), (.012, .038), -.22); fly = slivers(g, 26, (-.25, .1), (.02, .07), (.006, .016), .2)
    heat = edge * (1.02 - .80 * D + .26 * (hair - .5) + .10 * long); heat = np.maximum(heat, hot * (1.04 - .5 * D)) * (1 - .92 * gap * smooth(D, .08, .3)) * (1 - smooth(D + .12 * long, .66, 1.)); heat = np.maximum.reduce([heat, lick * .80, fly * .95]).clip(0, 1.1); soot = np.maximum(smooth(heat, .05, .4), gap * edge * .9)
    clump = smooth(lump, .56, .74) * smooth(D, -.10, .02) * (1 - smooth(D, .22, .46)); air = Air(); drag = smooth(D, -.25, .05) * (1 - smooth(D, .1, 1.)); air.push(3.6 * drag * (1 + .4 * long), -1.0 * drag * smooth(lump, .3, .8)); air.swirl(1.0, 40, 16, long=2.6); air.swirl(.85, 18, 17, long=2.); air.swirl(.34, 8, 18, long=1.4); out = []
    for i in range(TIMES[-1] + 1):
        h, k, c, m = air.carry(heat, soot, clump, lump); q = i / TIMES[-1]; now = np.clip(h * (1 - .55 * c * min(1, q * 3)) + c * .95 * smooth(q, .02, .22) * (h > .05) - q ** .75 * (.35 + 1.25 * (1 - m)) * (1 - .62 * c) - .55 * q * q, 0, 1)
        if i in TIMES:
            n = blur(now, .4 + 1.4 * q); dy, dx = np.gradient(blur(now, 2.2)); smoke = blur(k, 1 + 9 * q) * np.clip(1.05 - 1.15 * q, 0, 1) * smooth(q, -.02, .10) * np.clip(.35 + m, 0, 1)
            out.append((np.maximum(smooth(n, .03, .20), smoke * .62).clip(0, 1), n.clip(0, 1), np.clip(.5 - 6 * (dy * .8 + dx * .3), 0, 1) * smooth(n, .02, .16)))
        if i % 7 == 0 and i < 66: air.swirl(.24, 22, 40 + i, long=2)
        air.v -= .030 * now[::2, ::2]; air.u -= .012 * now[::2, ::2]; air.step()
    sheet('fuego', out)

def agua():
    """Water: a sheet with folds and lace of foam, whose edge breaks into claws, threads and drops."""
    g = np.random.default_rng(9); t = x_ / BW * 2 * np.pi; ribs = hairs(61, 3.4, 120); long = wild(BH, BW, 130, 12, 62); edge = D - .020 * wild(BH, BW, 34, 60, 63)
    claw = slivers(g, 30, (-.17, .03), (.05, .16), (.018, .052), -.30); fold = slivers(g, 30, (.04, .85), (.18, .60), (.018, .060), .02); tail = slivers(g, 34, (.45, 1.05), (.12, .45), (.010, .034), .025); drop = np.maximum(slivers(g, 40, (-.26, .02), (.007, .020), (.012, .030), .0), slivers(g, 26, (-.25, 1.0), (.012, .04), (.007, .016), .1))
    body = smooth(edge, -.012, .016) * (1 - smooth(D + .14 * long, .48, .80)); cover = np.maximum.reduce([body, claw, tail * .95, drop]); high = blur(body, 5) * (.55 + .55 * ribs) + .75 * blur(fold, 3.2) + .8 * blur(claw, 3) + .7 * blur(tail, 2) + 1.1 * blur(drop, 2)
    net = lambda sx, sy, seed, w: 1 - smooth(np.abs(wild(BH, BW, sx, sy, seed)), .02, w); lace = np.maximum(net(22, 9, 64, .22), net(10, 5, 65, .24) * .8) * (1 - smooth(D, .10, .62)) * body; foam = np.maximum.reduce([lace, (1 - smooth(edge, .02, .085 + .06 * ribs)) * body, claw * smooth(ribs, .3, .6) * .8])
    bite = np.clip(.53 + .22 * wild(BH, BW, 70, 7, 66) + .13 * wild(BH, BW, 24, 10, 67), 0, 1) + .35 * np.maximum(drop, claw * .4) + .12 * fold
    air = Air(); drag = smooth(D, -.25, .05) * (1 - smooth(D, .1, 1.)); air.push(3.4 * drag * (1 + .5 * long), -.95 * drag * smooth(long, -1.2, 1.2)); air.swirl(.95, 46, 68, long=2.6); air.swirl(.55, 20, 69, long=2.4); air.swirl(.18, 9, 70, long=1.6); out = []
    for i in range(TIMES[-1] + 1):
        if i in TIMES:
            q = i / TIMES[-1]; c, h, f, b = air.carry(cover, high, foam, bite); eat = b + 1.02 - 1.5 * q ** .85; keep = smooth(eat, .02, .16); c = blur(c * keep, .5 + 1.0 * q); lip = np.exp(-((eat - .12) / .10) ** 2) * (q > .03) * c            # where it tears the sheet has a lip
            h = blur(h, 1.1 + q) * keep + .30 * lip; dy, dx = np.gradient(h); k = 7.5; n = 1 / np.sqrt(1 + (k * dx) ** 2 + (k * dy) ** 2); nx, ny = -k * dx * n, k * dy * n
            spec = np.clip(-.34 * nx + .60 * ny + .72 * n, 0, 1); shine = smooth(spec, .955, .995); rim = np.clip(1 - n, 0, 1) ** 1.3; f = np.clip(f * (1 - .4 * q) + .75 * lip, 0, 1) * c
            out.append(((c * np.clip(.66 + .5 * rim + .45 * f, 0, 1)).clip(0, 1), (c * np.maximum(.95 * shine, .78 * f) + .12 * rim * c).clip(0, 1), np.clip(.40 - .42 * nx + .62 * ny + .10 * f, 0, 1) * c))
        if i % 9 == 0 and i < 60: air.swirl(.15, 26, 80 + i, long=2.4)
        air.step()
    sheet('agua', out)

def rayo():
    """Storm: bolts that strike again in another place every two frames, over burnt air."""
    g = np.random.default_rng(71); pad = BW // 4
    def path(n, rough):
        """A broken line that closes on itself."""
        a = np.zeros(2); s = 1.
        for _ in range(n): m = (a + np.roll(a, -1)) / 2 + g.normal(0, s, len(a)); a = np.stack([a, m], 1).ravel(); s *= rough
        return a / a.std()
    def draw(acc, p, w):
        for (x0, y0), (x1, y1), k in zip(p[:-1], p[1:], np.broadcast_to(w, len(p) - 1)):
            if k <= .05: continue
            r = 26; i0, i1, j0, j1 = int(max(0, min(x0, x1) - r)), int(min(BW + 2 * pad, max(x0, x1) + r)), int(max(0, min(y0, y1) - r)), int(min(BH, max(y0, y1) + r))
            if i1 <= i0 or j1 <= j0: continue
            yy, xx = np.mgrid[j0:j1, i0:i1].astype(F); vx, vy = x1 - x0, y1 - y0; t = np.clip(((xx - x0) * vx + (yy - y0) * vy) / (vx * vx + vy * vy + 1e-6), 0, 1); d = np.hypot(xx - x0 - t * vx, yy - y0 - t * vy)
            core = np.clip(k - d + .7, 0, 1); glow = np.exp(-d / (2.2 + 3.2 * k)) * min(1, k * .55); a = acc[:, j0:j1, i0:i1]; np.maximum(a[0], core, out=a[0]); np.maximum(a[1], glow, out=a[1])
    def strike(q):
        acc = np.zeros((2, BH, BW + 2 * pad), F); at = lambda d: (1 - V0 + d * V0) * BH
        for d, a, w in ((.05 + .06 * q, .050 + .05 * q, 4.0), (.24, .095, 2.2), (.50, .13, 1.6)):
            n = 7; y = at(d + a * path(n, .66)); x = np.arange(len(y)) / len(y) * BW + g.normal(0, 3, len(y)); live = np.interp(np.arange(len(y)), np.arange(17) * 8, np.append(e := g.uniform(size=16), e[0])); w_ = w * (1 - .55 * q) * (.5 + .9 * live) * smooth(live, q * .80 - .10, q * .80 + .16); full = lambda a, s: np.concatenate([a + s * k for k in (-1, 0, 1, 2)]); X = full(x, BW) + pad; keep = (X > -40) & (X < BW + 2 * pad + 40)
            draw(acc, np.stack([X, full(y, 0)], 1)[keep], np.concatenate([w_] * 4)[keep][:-1])
            for _ in range(int((13 if w > 4 else 5) * (1 - .6 * q))):
                i = g.integers(len(x)); p = [(x[i], y[i])]; a0 = g.choice([-1, 1, 1, 1]) * g.uniform(.35, 1.15); l = g.uniform(14, 34)
                for _ in range(g.integers(5, 13)): b = a0 + g.normal(0, .55); p.append((p[-1][0] + l * math.cos(b), p[-1][1] + l * math.sin(b) * .8))
                for s in (-BW, 0, BW): draw(acc, np.array(p) + (pad + s, 0), w * .52 * np.linspace(1, .22, len(p) - 1) * (1 - .5 * q))
        return acc[:, :, pad:-pad]
    cloud = np.clip(.30 + .34 * wild(BH, BW, 40, 20, 73) + .2 * wild(BH, BW, 14, 9, 74), 0, 1) * smooth(D, -.10, .10) * (1 - smooth(D, .35, .98)); ink = slivers(g, 26, (.08, .9), (.10, .42), (.012, .05), .03, .8); streak = slivers(g, 24, (.02, .5), (.08, .3), (.005, .014), .03)
    air = Air(); air.push(2.2 * cloud, -.4 * cloud); air.swirl(.95, 30, 76); air.swirl(.5, 12, 77); frames = tear((np.maximum(cloud * .75, np.maximum(ink * .9, streak * .9)), np.maximum(streak * .5, .12 * cloud), np.maximum(cloud * (1 - ink), streak) * .8), air, None, 5.); out = []
    for k, (r, h, b) in enumerate(frames):
        if k % 2 == 0: core, glow = strike(max(0, (k - 3) / 12.5))
        fade = 1 if k % 2 == 0 else .62; c, l = core * fade, glow * fade; out.append((np.maximum(r * (1 - .3 * k / 15), np.maximum(c, l * .85)), np.maximum(h, np.maximum(c, l * .62)), np.maximum(b, np.maximum(c, l))))
    sheet('rayo', out)

# ------------------------------------------------------------ what is sculpted and rendered. The stretch is a fifth longer, to melt one end into the other
LONG, TALL, EXTRA = 4.8, 1.2, 1.2
def closed(a):
    n = a.shape[1] - W * a.shape[0] // H; w = a.shape[1] - n; t = smooth(np.arange(n), 0, n - 1)[None].astype(F); out = a[:, :w].copy(); out[:, :n] = a[:, w:] * (1 - t) + a[:, :n] * t; return out
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; s.frame_start = 1; return s
edge_at = lambda d: (V0 - d * V0) * TALL                    # height of a share of the body

def seen_from(front, frames, move=None):
    """Renders what is in the scene as normals. Returns (cover, normals) for each frame, at twice the size of a tile."""
    s = bpy.context.scene; m = bpy.data.materials.new('n'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out, e, g, v, k = (t.nodes.new(n) for n in ('ShaderNodeOutputMaterial', 'ShaderNodeEmission', 'ShaderNodeNewGeometry', 'ShaderNodeVectorTransform', 'ShaderNodeVectorMath')); v.vector_type = 'NORMAL'; v.convert_from = 'WORLD'; v.convert_to = 'CAMERA'; k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = k.inputs[2].default_value = (.5, .5, .5)
    t.links.new(g.outputs['Normal'], v.inputs[0]); t.links.new(v.outputs[0], k.inputs[0]); t.links.new(k.outputs[0], e.inputs['Color']); t.links.new(e.outputs[0], out.inputs[0])
    for o in front: o.data.materials.clear(); o.data.materials.append(m)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = LONG * EXTRA; cam = bpy.data.objects.new('c', c); s.collection.objects.link(cam); cam.location = (LONG * EXTRA / 2, -6, TALL / 2); cam.rotation_euler = (math.pi / 2, 0, 0); s.camera = cam
    s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.render.film_transparent = True; s.view_settings.view_transform = 'Raw'; w, h = BW * 6 // 5, BH; s.render.resolution_x, s.render.resolution_y = w, h; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; tmp = tempfile.mkdtemp()
    for i, f in enumerate(frames):
        if move: move(i)
        else: s.frame_set(int(f))
        s.render.filepath = os.path.join(tmp, 'f.exr'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(s.render.filepath, check_existing=False); a = np.array(im.pixels[:], F).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); al = a[..., 3]; yield i, al, np.where(al[..., None] > .01, a[..., :3] / np.maximum(al, 1e-4)[..., None], (.5, .5, 1.)) * 2 - 1
    shutil.rmtree(tmp, ignore_errors=True)

def hielo():
    """Ice: crystals that spring out of the edge, hold and break. Each one is already cut in pieces that part when it bursts."""
    clean(); g = np.random.default_rng(14); parts = []
    def crystal(x, d, long, r, lean, deep):
        side = [(math.cos(a) * r * g.uniform(.8, 1.15), math.sin(a) * r * .8) for a in np.arange(6) / 6 * 2 * math.pi + g.uniform(0, 1)]; hs = [0, g.uniform(.25, .42), g.uniform(.55, .72), g.uniform(.80, .88), 1]; tilt = [(0, 0)] + [(g.normal(0, .5), g.normal(0, .5)) for _ in range(2)] + [(g.normal(0, .3), 0), (0, 0)]; wide = [.62, 1, .96, .80, .0]
        rings = [[(px * w, py * w, h * long + (px * tx + py * ty) * w) for px, py in side] for h, w, (tx, ty) in zip(hs, wide, tilt)]; ax = np.array([math.cos(lean), deep, math.sin(lean)]); ax /= np.linalg.norm(ax); u = np.cross(ax, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(ax, u); o = np.array([x, g.normal(0, .06), edge_at(d)]); put = lambda p: o + u * p[0] + v * p[1] + ax * p[2]
        shake = [g.normal(0, 1, 7) for _ in range(3)]
        for s in (0, LONG) if x < LONG * (EXTRA - 1) + .3 else (0, -LONG) if x > LONG - .3 else (0,):
            for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 4))):
                vs = [put(p) for i in range(a, b + 1) for p in rings[i]]; c = np.mean(vs, 0); n = b - a; fs = [(6 * i + j, 6 * i + (j + 1) % 6, 6 * i + 6 + (j + 1) % 6, 6 * i + 6 + j) for i in range(n) for j in range(6)] + [tuple(range(5, -1, -1)), tuple(range(6 * n, 6 * n + 6))]; me = bpy.data.meshes.new('c'); me.from_pydata([tuple(p - c) for p in vs], [], fs); me.validate(); ob = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(ob)
                parts.append((ob, c + (s, 0, 0), o + (s, 0, 0), ax, shake[k], k, d))
    for k in range(38): x = (k + g.uniform()) / 38 * LONG; big = 1.35 if k % 5 == 0 else 1; crystal(x, g.uniform(.20, .46), g.uniform(.34, .58) * big, g.uniform(.055, .110) * big, g.uniform(.10, 1.0) ** 1.2, g.normal(0, .25))
    for k in range(62): x = (k + g.uniform()) / 62 * LONG; d = g.uniform() ** 1.25 * .80 + .16; crystal(x, d, g.uniform(.40, 1.0), g.uniform(.050, .115) * (1.25 - .7 * d), g.normal(.08, .22), g.normal(0, .2))
    grow = [.45, .86, 1.06, 1, 1, 1, 1]
    def move(i):
        q = max(0, i - 6) / 9
        for ob, c, o, ax, r, k, d in parts:
            s = grow[min(i, 6)] if i < 7 else 1; p = o + (c - o) * s + np.array([.42 + .20 * r[0], .1 * r[1], (.16 + .13 * r[2]) * (1 - d) + .05 * k]) * (1.7 * q - .7 * q * q) - np.array([0, 0, .16 * q * q]); z = s * max(.001, 1 - q ** (1.3 + .5 * abs(r[6])) * 1.02); ob.location = p; ob.rotation_euler = tuple(r[3:6] * q * 1.1); ob.scale = (z, z, z)
    mist = np.clip(.30 + .30 * wild(BH, BW, 60, 18, 15) + .15 * wild(BH, BW, 20, 9, 16), 0, 1) * smooth(D, -.12, .15) * (1 - smooth(D, .45, 1.)); air = Air(); air.push(1.5 * mist, -.35 * mist); air.swirl(.55, 40, 17); air.swirl(.35, 16, 18); fog = tear((mist, mist * 0, mist), air, None, 7.); out = []
    for i, al, n in seen_from([p[0] for p in parts], range(FRAMES), move):
        turn = sum(np.hypot(np.roll(n[..., c], 1, 1) - np.roll(n[..., c], -1, 1), np.roll(n[..., c], 1, 0) - np.roll(n[..., c], -1, 0)) for c in range(3)); ridge = np.clip(blur(turn.astype(F), .7) * .75, 0, 1) * al; spec = smooth(n @ np.array([-.42, .60, .68], F), .90, .985); lit = np.clip(.40 + .62 * (n @ np.array([-.50, .74, .20], F)), 0, 1)
        r, h, b = (closed(a.astype(F)) for a in (al * np.clip(.66 + .5 * ridge + .3 * spec, 0, 1), al * np.clip(.80 * ridge + .85 * spec, 0, 1), lit * al)); f = fog[i][0] * .55; out.append((np.maximum(r, f), h, np.where(r > f, b, .78)))
    sheet('hielo', out)

if __name__ == '__main__':
    for n in NAMES or ['acero', 'fuego', 'agua', 'hielo', 'rayo', 'magia', 'sombra']: t = time.time(); globals()[n](); print('TOTAL', n, round(time.time() - t))
