"""The floor that K + L breaks: a fracture grown crack by crack, not drawn with a formula.
Seven splits leave the blow, uneven in angle and length, each one a chain of straight stretches with sharp corners that
narrows down to a hair. Finer ones fork off them, start as wide as their parent allows and stop when they meet another,
and cross cracks tie them into slabs near the centre. The slabs tilt.
Two fractures, one per row of public/textures/combat/grieta.jpg. Left tile: distance to the crack, its half width there and how far
the break had run to get to that point. Right tile: which way the stone faces (x, z) and its grit.
ground-crack.ts gives it depth, light and time.   sh tools/blender/build.sh grieta"""
import os, subprocess, sys
from collections import deque
import numpy as np

N = 1024                      # pixels of a tile, which covers from -1 to 1
FAR, WIDE = .12, .04          # what a 255 means in the first two channels: they must match ground-crack.ts
OUT = sys.argv[-1]


def noise(rng, cells, octaves=1, n=N):
    total, gain, whole = np.zeros((n, n)), 1., 0.
    for o in range(octaves):
        c = cells * 2 ** o; g = rng.random((c + 1, c + 1)); t = np.linspace(0, c, n, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f)
        a = g[i][:, i] * (1 - f) + g[i][:, i + 1] * f; b = g[i + 1][:, i] * (1 - f) + g[i + 1][:, i + 1] * f
        total += gain * (a * (1 - f[:, None]) + b * f[:, None]); whole += gain; gain *= .5
    return total / whole


class Fracture:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed); self.lines = []; self.points = np.zeros((0, 2)); self.owner = np.zeros(0, int)
        rng = self.rng; n = 7; angle = rng.random() * 6.28; reach = np.array([.97, .60, .90, .50, .94, .66, .78]) * rng.uniform(.93, 1.02, n)
        for i in range(n):
            a = angle + (i + rng.uniform(-.24, .24)) * 2 * np.pi / n
            self.grow(np.array([np.cos(a), np.sin(a)]) * .012, a, reach[i] * 1.32, rng.uniform(.0165, .0225) * (.75 + .3 * reach[i]), 0., 0)
        for _ in range(7):    # short ones, from the crushed heart
            a = rng.random() * 6.28; self.grow(np.array([np.cos(a), np.sin(a)]) * .02, a, rng.uniform(.13, .30), rng.uniform(.006, .010), 0., 2)
        for _ in range(26): self.tie()

    def grow(self, at, way, length, width, begun, order, stop=True, spread=.62):
        """A crack from `at`. Its corners are sharp and it keeps going back to `way`."""
        rng = self.rng; me = len(self.lines); line = [at]; run = 0.; lean = 0.; side = rng.choice([-1, 1])
        while run < length:
            step = rng.uniform(.018, .070) * (.55 if order else 1.) * (1 - .45 * run / length)
            lean = side * abs(rng.normal(.0, spread)) * .75 + lean * .18; side = -side if rng.random() < .72 else side
            p = line[-1] + step * np.array([np.cos(way + lean), np.sin(way + lean)]); way += rng.normal(0, .07); run += step
            met = stop and run > .035 and len(self.points) and np.min(np.hypot(*(self.points[self.owner != me] - p).T), initial=9.) < .016
            line.append(p)
            if met or np.hypot(*p) > .975: break
        line = np.array(line); coarse = line
        for k in range(2):    # the edge of each stretch is chipped too
            mid = (line[1:] + line[:-1]) / 2; d = line[1:] - line[:-1]; mid = mid + np.stack([-d[:, 1], d[:, 0]], 1) * rng.normal(0, .085, (len(mid), 1))
            new = np.empty((len(line) + len(mid), 2)); new[::2] = line; new[1::2] = mid; line = new
        s = np.concatenate([[0], np.cumsum(np.hypot(*(line[1:] - line[:-1]).T))]); t = s / s[-1]
        w = width * (1 - t) ** 1.05 * (1 + .16 * np.interp(s, np.arange(0, s[-1] + .1, .03), rng.uniform(-1, 1, len(np.arange(0, s[-1] + .1, .03)))))
        self.lines.append((line, w, begun + s)); self.points = np.vstack([self.points, line]); self.owner = np.concatenate([self.owner, np.full(len(line), me)])
        if order > 2: return
        forks = {0: int(4 + 6 * length), 1: int(1 + 7 * length), 2: int(4 * length)}[order]
        for t0 in np.sort(rng.uniform(.10 if order else .13, .88, forks)):
            i = min(len(line) - 2, int(np.searchsorted(t, t0))); d = line[i + 1] - line[max(0, i - 3)]; turn = rng.choice([-1, 1]) * rng.uniform(.45, 1.05)
            left = s[-1] - s[i]; l = rng.uniform(.28, .85) * left + .02
            if order == 0 and rng.random() < .45: l *= .4
            self.grow(line[i], np.arctan2(d[1], d[0]) + turn, l, w[i] * rng.uniform(.38, .66), begun + s[i], order + 1)

    def tie(self):
        """Across, from one split to the next."""
        rng = self.rng; near = np.where((np.hypot(*self.points.T) > .07) & (np.hypot(*self.points.T) < .46))[0]; p = self.points[rng.choice(near)]
        r = np.hypot(*p); way = np.arctan2(p[1], p[0]) + rng.choice([-1, 1]) * (np.pi / 2 + rng.uniform(-.25, .35)); before = len(self.lines)
        self.grow(p, way, rng.uniform(.10, .55) * (r + .12) * 1.6, .0052 * (1.25 - 1.6 * r) * rng.uniform(.6, 1.2), r, 3, spread=.40)

    def field(self):
        c = (np.arange(N) + .5) / N * 2 - 1; best = np.full((N, N), 9.); D = np.full((N, N), 9.); W = np.zeros((N, N)); S = np.ones((N, N))
        for line, w, s in self.lines:
            for i in range(len(line) - 1):
                a, b = line[i], line[i + 1]; pad = FAR + .02
                x0, x1 = np.searchsorted(c, [min(a[0], b[0]) - pad, max(a[0], b[0]) + pad]); y0, y1 = np.searchsorted(c, [min(a[1], b[1]) - pad, max(a[1], b[1]) + pad])
                if x0 == x1 or y0 == y1: continue
                X, Y = np.meshgrid(c[x0:x1], c[y0:y1]); d = b - a; h = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-12), 0, 1)
                dist = np.hypot(X - a[0] - h * d[0], Y - a[1] - h * d[1]); wide = w[i] + (w[i + 1] - w[i]) * h; k = dist - wide; cut = np.s_[y0:y1, x0:x1]; win = k < best[cut]
                best[cut] = np.where(win, k, best[cut]); D[cut] = np.where(win, dist, D[cut]); W[cut] = np.where(win, wide, W[cut]); S[cut] = np.where(win, s[i] + (s[i + 1] - s[i]) * h, S[cut])
        return D, W, S, best

    def slabs(self, gap):
        """The pieces between cracks: a flood over a coarse picture, and a tilt for each."""
        rng = self.rng; q = 4; m = N // q; free = gap[::q, ::q] > .0035; label = np.zeros((m, m), int); count = 0
        for y in range(m):
            for x in range(m):
                if free[y, x] and not label[y, x]:
                    count += 1; label[y, x] = count; todo = deque([(y, x)])
                    while todo:
                        j, i = todo.popleft()
                        for v, u in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                            if 0 <= v < m and 0 <= u < m and free[v, u] and not label[v, u]: label[v, u] = count; todo.append((v, u))
        for _ in range(4):    # the lips belong to the slab beside them
            for ax in (0, 1):
                for go in (1, -1): label = np.where(label == 0, np.roll(label, go, ax), label)
        area = np.bincount(label.ravel(), minlength=count + 1) / m / m; big = 1 / (1 + area * 60)
        tilt = np.clip(rng.normal(0, .6, (count + 1, 2)), -.8, .8) * big[:, None]; whole = tilt[np.repeat(np.repeat(label, q, 0), q, 1)]
        for _ in range(3): whole = sum(np.roll(whole, k, 0) for k in range(-3, 4)) / 7; whole = sum(np.roll(whole, k, 1) for k in range(-3, 4)) / 7
        return whole


def tile(seed):
    f = Fracture(seed); D, W, S, gap = f.field(); rng = f.rng; tilt = f.slabs(gap)
    c = (np.arange(N) + .5) / N * 2 - 1; X, Y = np.meshgrid(c, c); R = np.hypot(X, Y)
    out = np.maximum(gap, 0); near = np.exp(-out / (W * 1.3 + .004)); grain = noise(rng, 24, 5); flakes = noise(rng, 70, 3)
    # the edges are pushed up by the blow, chip away, and the stone keeps its grain
    height = near * (.35 + 1.1 * noise(rng, 16, 3)) * W * 1.1 + (grain - .5) * .010 + np.abs(flakes - .5) * .004
    gy, gx = np.gradient(height, 2 / N); fade = np.clip(1.25 - R * 1.35, 0, 1)
    nx, ny = -gx * 1.0 + tilt[..., 0] * fade, -gy * 1.0 + tilt[..., 1] * fade
    l = np.sqrt(nx ** 2 + ny ** 2 + 1); show = np.clip(near * 1.2 + fade * .9, 0, 1)
    print('BAKED', len(f.lines), 'cracks, widest', round(W.max(), 4), 'S', round(S[D < .01].max(), 2))
    left = np.stack([D / FAR, W / WIDE, S / 1.6], -1); right = np.stack([.5 + .5 * nx / l * show, .5 + .5 * ny / l * show, grain], -1)
    return np.concatenate([left, right], 1)


def even(seed):
    """the widest empty wedge, so that no side of the floor stays whole"""
    p = Fracture(seed).points; a = np.sort(np.arctan2(p[:, 1], p[:, 0])[np.hypot(*p.T) > .55]); return np.max(np.diff(np.concatenate([a, a[:1] + 2 * np.pi])))


best = sorted(range(1, 41), key=even)[:2]; print('BAKED seeds', best, [round(np.degrees(even(s))) for s in best])
picture = np.concatenate([tile(s) for s in best], 0); picture = (np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)
os.makedirs(OUT, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2 * N}x{2 * N}', '-i', '-', '-q:v', '2', '-pix_fmt', 'yuvj444p', os.path.join(OUT, 'grieta.jpg')], input=picture.tobytes(), check=True)
