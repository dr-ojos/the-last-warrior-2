# The blood of the curse (src/foes/ink-fx.ts): strokes, an eye and a puff of ink that a real flow of air tears apart, and thorns
# of blood sculpted like the rest of the figures.
#
# The flow is Jos Stam's Stable Fluids solved with Fourier transforms. What it carries is not the ink but where each point came
# from, so that the threads stay as thin as they were painted however long they are stretched. Each sheet keeps the ink in red, the
# fresh core in green and the light on its folds in blue.
#   sh tools/blender/build.sh sangre            the four, about a minute. It also takes their names: tajo sello niebla espinas
import json, math, os, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from clay import *

OUT, NAMES = sys.argv[sys.argv.index('--') + 1], ' '.join(sys.argv[sys.argv.index('--') + 2:]).split()
F = np.float32

def sample(a, x, y):
    """Bilinear reading at pixel positions, held at the border."""
    h, w = a.shape[:2]; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); i, j = x.astype(np.int32), y.astype(np.int32); fx, fy = (x - i).astype(F), (y - j).astype(F)
    if a.ndim == 3: fx, fy = fx[..., None], fy[..., None]
    return (a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy
def blur(a, s):
    h, w = a.shape; k = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * k, s=(h, w)).astype(F)
def wild(h, w, s, seed):
    """Smooth noise of size `s`, with spread one."""
    a = blur(np.random.default_rng(seed).normal(size=(h, w)).astype(F), s); return a / a.std()

class Air:
    """A box of air for a picture of h × w. Speeds are in pixels of the picture for each step; the air is solved at half its size."""
    def __init__(self, h, w):
        self.full = h, w; h, w = h // 2, w // 2; self.h, self.w = h, w; self.u = np.zeros((h, w), F); self.v = np.zeros((h, w), F); self.gy, self.gx = np.mgrid[0:h, 0:w].astype(F); self.mx, self.my = self.gx.copy(), self.gy.copy()
        self.ky, self.kx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; self.k2 = self.kx ** 2 + self.ky ** 2; self.k2[0, 0] = 1
    def swirl(self, force, size, seed):
        """Eddies of one size, thrown in without squeezing the air."""
        size, force = size / 2, force / 2; p = wild(self.h, self.w, size, seed) * size; dy, dx = np.gradient(p); k = force / (np.hypot(dx, dy).std() + 1e-6); self.u += dy * k; self.v -= dx * k
    def push(self, u, v): self.u += .5 * u[::2, ::2]; self.v += .5 * v[::2, ::2]
    def step(self, thick=.35, keep=.985, curl=.10):
        # what turns keeps turning: the small eddies that a coarse grid would lose
        w = np.gradient(self.v, axis=1) - np.gradient(self.u, axis=0); gy, gx = np.gradient(blur(np.abs(w), 1.5)); n = np.hypot(gx, gy) + 1e-5; self.u += curl * gy / n * w; self.v -= curl * gx / n * w
        x, y = self.gx - self.u, self.gy - self.v; mx, my = self.gx - .5 * (self.u + sample(self.u, x, y)), self.gy - .5 * (self.v + sample(self.v, x, y))
        self.u, self.v = sample(self.u, mx, my) * keep, sample(self.v, mx, my) * keep
        a, b = np.fft.rfft2(self.u), np.fft.rfft2(self.v); d = (a * self.kx + b * self.ky) / self.k2; soft = np.exp(-2 * (np.pi * thick) ** 2 * self.k2 * (self.k2 < 1)); a, b = (a - d * self.kx) * soft, (b - d * self.ky) * soft
        self.u, self.v = np.fft.irfft2(a, s=(self.h, self.w)).astype(F), np.fft.irfft2(b, s=(self.h, self.w)).astype(F)
        x, y = self.gx - self.u, self.gy - self.v; self.mx, self.my = sample(self.mx, x, y), sample(self.my, x, y)
    def map(self):
        """Where each point of the picture came from."""
        y, x = np.mgrid[0:self.full[0], 0:self.full[1]].astype(F); x, y = (x - .5) / 2, (y - .5) / 2; self.fx, self.fy = (sample(m, x, y) * 2 + .5 for m in (self.mx - self.gx, self.my - self.gy)); self.fx += 2 * x; self.fy += 2 * y
    def carry(self, a): return sample(a, self.fx, self.fy)

def light(d, size, side=(-.45, .70)):
    """The ink as a thick skin: its folds take light from above."""
    h = blur(d, size); gy, gx = np.gradient(h); k = 9 * size * .35; return np.clip(.5 + k * (-gx * side[0] - gy * side[1]), 0, 1)
def sheet(name, frames, cols, quality=2):
    """Frames from left to right and from top to bottom. The first row of a picture is the top one, so y grows downwards here."""
    rows = -(-len(frames) // cols); a = np.concatenate([np.concatenate(frames[r * cols:(r + 1) * cols], 1) for r in range(rows)], 0); raw = tempfile.NamedTemporaryFile(suffix='.rgb', delete=False); raw.write((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes()); raw.close()
    # without halving the colour, because each channel is a different thing
    subprocess.run([os.environ.get('FFMPEG', 'ffmpeg'), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{a.shape[1]}x{a.shape[0]}', '-i', raw.name, '-pix_fmt', 'yuvj444p', '-q:v', str(quality), f'{OUT}/{name}.jpg'], check=True); os.unlink(raw.name); print('PANEL', name, a.shape[1], a.shape[0])
def run(air, ink, core, times, shade, each=None, melt=5.0):
    """`melt`: how much the ink has spread, in pixels, by the last frame. It thins out as it spreads."""
    out = []
    for i in range(max(times) + 1):
        if i in times: air.map(); q = (i / max(times)) ** 1.3; d, c = blur(air.carry(ink), .4 + melt * q).clip(0, 1), blur(air.carry(core), .4 + melt * 1.3 * q).clip(0, 1); out.append(np.stack([d, c, light(d, shade)], -1))
        if each: each(i)
        air.step()
    return out

def halved(f): return f.reshape(f.shape[0] // 2, 2, f.shape[1] // 2, 2, 3).mean((1, 3))

def tajo():
    """The stroke of the blade, laid out straight: it runs to the right and its edge is up. 16 frames, two in each row."""
    h, w = 384, 1536; air = Air(h, w); y, x = np.mgrid[0:h, 0:w].astype(F); u, v = x / w, 1 - y / h
    taper = np.clip(smooth(u, .03, .55) ** .8 * smooth(u, .985, .80) ** .6, 0, 1); top = .74 + .012 * wild(1, w, 60, 1)[0][None] * taper; wide = .50 * taper + .004
    e = (top - v) / wide; body = smooth(e, -.012 , .03) * (1 - smooth(e, .15, 1.0))                       # 0 on the edge, 1 where the last hair ends
    hair = wild(h, w, 1.0, 2); hair = blur(np.repeat(np.random.default_rng(3).normal(size=(h, 1)), w, 1).astype(F), 1.3) * 1.0; hair = hair / hair.std() + .55 * sample(wild(h, w // 24, 1.4, 4), x / 24, y); hair = np.clip(.5 + .33 * hair, 0, 1)
    ink = np.clip(body * (1.25 - e) * (.35 + 1.0 * hair) , 0, 1); ink = np.where(e < .20, np.maximum(ink, body * .96), ink) * smooth(hair + .9 - 1.05 * e, .15, .55)
    core = smooth(e, -.01, .02) * (1 - smooth(e, .02, .20)) * smooth(taper, .12, .6) + .30 * ink * smooth(hair, .62, .85)
    # loose drops and hairs beyond the edge
    dots = np.zeros((h, w), F); g = np.random.default_rng(5)
    for _ in range(90): cu = g.uniform(.25, .97); r = g.uniform(1.2, 5.5) ** 1.0; cy = (1 - (.75 + .19 * g.uniform(0, 1) ** 2)) * h; ln = r * g.uniform(2, 7); q = ((x - cu * w) / ln) ** 2 + ((y - cy + (x - cu * w) * .12) / r) ** 2; dots = np.maximum(dots, smooth(q, 1.0, .5))
    ink = np.maximum(ink, dots * .95); core = np.maximum(core, dots * .35)
    drag = smooth(e, -.25, .05) * (1 - smooth(e, .0, .9)) * smooth(taper, .05, .5); air.push(3.4 * drag, -.75 * drag * smooth(u, .1, .9))          # it drags the air along and throws it outwards
    air.swirl(.85, 26, 6); air.swirl(.55, 11, 7); air.swirl(.28, 5, 8)
    times = [0, 2, 4, 7, 10, 14, 18, 23, 28, 34, 41, 48, 56, 65, 75, 86]
    def feed(i):
        if i % 9 == 0 and i < 60: air.swirl(.20, 14, 20 + i)
    out = run(air, ink, core, times, 2.2, feed); frame = np.minimum(np.minimum(x, w - 1 - x) / 14, np.minimum(y, h - 1 - y) / 14).clip(0, 1)[..., None]
    sheet('tajo', [np.concatenate([halved(f * np.concatenate([np.repeat(frame, 2, 2), np.ones((h, w, 1), F)], 2))], 0) for f in out], 2)

def sello():
    """The eye of the mask on the ground: rings of brush round a slit, with thorns outside. 16 frames in four rows."""
    n = 768; air = Air(n, n); y, x = (np.mgrid[0:n, 0:n].astype(F) - n / 2 + .5) / (n / 2) / .80; r, a = np.hypot(x, y), np.arctan2(y, x); g = np.random.default_rng(11)
    def round_(freq, s, seed): t = np.random.default_rng(seed).normal(size=720).astype(F); k = np.exp(-2 * (np.pi * s) ** 2 * np.fft.rfftfreq(720) ** 2); t = np.fft.irfft(np.fft.rfft(t) * k, 720); t = np.append(t / t.std(), t[0] / t.std()).astype(F); return np.interp((a / (2 * np.pi)) % 1 * 720, np.arange(721), t).astype(F)
    ink, core = np.zeros((n, n), F), np.zeros((n, n), F); fine = np.clip(.5 + .36 * sample(wild(240, n, 1.3, 12), (a / (2 * np.pi) % 1) * n * .999, np.clip(r, 0, 1.2) * 190), 0, 1)       # the hairs of the brush follow the rings
    for i, (at_, wide, wet) in enumerate(((.30, .040, 1.0), (.47, .055, .95), (.655, .038, .8), (.86, .075, 1.0))):
        c = at_ + .010 * round_(0, 26, 30 + i); w_ = wide * (1 + .38 * round_(0, 40, 40 + i)).clip(.25, 2); gap = smooth(round_(0, 22, 50 + i), -1.75, -1.0); q = np.abs(r - c) / w_; s = (1 - smooth(q, .55, 1.0)) * gap * wet; ink = np.maximum(ink, s * smooth(fine + .75 - .75 * q, .28, .62)); core = np.maximum(core, (1 - smooth(q, .10, .55)) * gap * (.9 if i < 2 else .45) * smooth(fine, .30, .7))
    for k in range(17):
        b = k / 17 * 2 * np.pi + g.uniform(-.12, .12); l = g.uniform(.12, .27); d = np.abs((a - b + np.pi) % (2 * np.pi) - np.pi) * r; t = (r - .86) / l; s = (1 - smooth(d - .036 * np.clip(1 - t, 0, 1) ** 1.3, -.004, .008)) * (t > -.2) * (t < 1); ink = np.maximum(ink, s * .96)
    slit = np.abs(x) * 3.6 + np.abs(y) * 1.0; iris = (1 - smooth(r, .150, .185)); ink = np.maximum(ink, iris); core = np.maximum(core, iris * smooth(slit, .15, .20)); ink *= 1 - .0 * r
    for _ in range(70): b, q0, s0 = g.uniform(0, 6.28), g.uniform(.2, 1.12), g.uniform(.004, .017); q = np.hypot(x - math.cos(b) * q0, y - math.sin(b) * q0) / s0; ink = np.maximum(ink, 1 - smooth(q, .6, 1))
    push = smooth(r, .05, .5) * (1 - smooth(r, .8, 1.15)); push = push / np.maximum(r, .1); air.push((x * 2.3 - y * 1.7) * push, (y * 2.3 + x * 1.7) * push); air.swirl(.95, 30, 13); air.swirl(.55, 12, 14); air.swirl(.25, 5, 15)
    times = [0, 1, 3, 5, 8, 11, 15, 19, 24, 30, 36, 43, 51, 60, 70, 82]; edge = (1 - smooth(np.maximum(np.abs(x), np.abs(y)) * .80, .90, .99))[..., None]
    out = run(air, ink, core, times, 2.0, lambda i: air.swirl(.22, 16, 60 + i) if i % 9 == 0 and i < 55 else None); from_ = lambda f: f * np.concatenate([edge, edge, np.ones_like(edge)], 2)
    big = [from_(f) for f in out]; q = 512; at_ = (np.arange(q) + .5) * n / q - .5; gx, gy = np.meshgrid(at_, at_); sheet('sello', [sample(f, gx, gy) for f in big], 4)

def niebla():
    """A puff that rises and rolls over itself. 16 frames in four rows."""
    n = 512; air = Air(n, n); y, x = (np.mgrid[0:n, 0:n].astype(F) - n / 2 + .5) / (n / 2); r = np.hypot(x, (y - .22) * 1.1); lump = wild(n, n, 26, 21) * .050 + wild(n, n, 9, 22) * .028; ink = (1 - smooth(r + lump, .16, .50)) * (.62 + .38 * np.clip(.5 + .4 * wild(n, n, 6, 23), 0, 1)); core = (1 - smooth(r + lump, .02, .30)) * .9
    for k in range(5): a = k * 1.257 + .4; air.push(1.3 * math.cos(a) * np.exp(-((x - .2 * math.cos(a)) ** 2 + (y - .22 - .2 * math.sin(a)) ** 2) / .012), 1.3 * math.sin(a) * np.exp(-((x - .2 * math.cos(a)) ** 2 + (y - .22 - .2 * math.sin(a)) ** 2) / .012))
    air.push(0 * r, -1.5 * (1 - smooth(r, .05, .50))); air.swirl(.42, 30, 24); air.swirl(.46, 14, 25); air.swirl(.34, 7, 26)
    times = [0, 3, 6, 10, 14, 19, 24, 30, 36, 43, 50, 58, 66, 75, 85, 96]; edge = (1 - smooth(np.maximum(np.abs(x), np.abs(y)), .84, .98))[..., None]
    out = run(air, ink, core, times, 6.0, lambda i: air.swirl(.13, 13, 80 + i) if i % 8 == 0 else None, melt=9.0); sheet('niebla', [halved(f * np.concatenate([edge, edge, np.ones_like(edge)], 2)) for f in out], 4)

def espinas():
    """Four thorns of blood, one metre tall, still wet: twisted, with drops that run down and smaller thorns on their side."""
    import bpy
    index, verts, normals, at_ = [], [], [], []
    for s in range(4):
        g = np.random.default_rng(70 + s); bend = g.uniform(.05, .16) * (1 if s % 2 else -1); c = Clay((-.34, -.10, -.34), (.34, 1.03, .34), .0075); t = np.linspace(0, 1, 9); line = lambda u, k=0.0: (bend * u ** 2 + .020 * math.sin(u * 9 + s), u * 1.0 - .05, .022 * math.sin(u * 7 + 2 * s) + k)
        c.add(limb([line(u) for u in t], [.115 * (1 - u) ** .85 * (1 + .16 * math.sin(u * 17 + s)) + .003 for u in t]), k=.0)
        for k in range(3): a0 = k * 2.1 + s; c.add(limb([(line(u)[0] + math.cos(a0 + u * 4.2) * .088 * (1 - u) ** .8, line(u)[1], line(u)[2] + math.sin(a0 + u * 4.2) * .088 * (1 - u) ** .8) for u in np.linspace(0, .90, 9)], [.044 * (1 - u) ** .8 + .002 for u in np.linspace(0, .90, 9)]), k=.022)
        for k in range(2 + s % 2): u = g.uniform(.16, .48); a0 = g.uniform(0, 6.28); p = A(line(u)); q = A(math.cos(a0), .0, math.sin(a0)); l = g.uniform(.13, .22); c.add(limb([tuple(p), tuple(p + q * l * .55 + A(0, l * .35, 0)), tuple(p + q * l * .85 + A(0, l * 1.15, 0))], [.040 * (1 - u * .6), .022, .002]), k=.020)
        for k in range(5): u = g.uniform(.05, .6); a0 = g.uniform(0, 6.28); p = A(line(u)); R = .105 * (1 - u) ** .85; c.add(ball((float(p[0] + math.cos(a0) * R), float(p[1]), float(p[2] + math.sin(a0) * R)), (.018, .034, .018)), k=.018)
        for k in range(9): a0 = k / 9 * 6.28 + g.uniform(-.2, .2); l = g.uniform(.14, .27); q = A(math.cos(a0), 0, math.sin(a0)); c.add(limb([(0, -.02, 0), tuple(q * l * .6 + A(0, -.02, 0)), tuple(q * l + A(0, g.uniform(.0, .10), 0))], [.050, .030, .004]), k=.030)       # the pool it comes out of
        m = c.skin().relax(1); me = bpy.data.meshes.new('t'); me.from_pydata(m.v.tolist(), [], m.q.tolist()); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
        o.modifiers.new('d', 'DECIMATE').ratio = 620 / (2 * len(m.q)); o.modifiers.new('t', 'TRIANGULATE'); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', v); nn = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('normal', nn); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f)
        at_.append([sum(map(len, index)), len(f)]); index.append(f + sum(map(len, verts)) // 3); verts.append(v); normals.append(nn)
    v, nn, f = np.concatenate(verts), np.concatenate(normals), np.concatenate(index); head = json.dumps({'count': len(v) // 3, 'index': len(f), 'each': at_}).encode(); head += b' ' * (-len(head) % 4)
    with open(f'{OUT}/espinas.bin', 'wb') as o: o.write(struct.pack('<I', len(head)) + head + v.astype('<f4').tobytes() + np.append((np.clip(nn, -1, 1).reshape(-1, 3) * 127).astype(np.int8), np.zeros((len(v) // 3, 1), np.int8), 1).tobytes() + f.astype('<u2').tobytes())
    print('PANEL', 'espinas', len(f) // 3)

if __name__ == '__main__':
    for name in NAMES or ['tajo', 'sello', 'niebla', 'espinas']: globals()[name]()
