"""Clay for whole creatures: distance fields blended like muscle, skinned with OpenVDB, painted per
vertex and baked onto a light mesh that follows the joints of the game.

Everything uses the game's axes: Y up, Z forward, +X the creature's left. Units are metres.
"""
import bpy, json, math, os, struct, sys, time, numpy as np
import openvdb as vdb
from concurrent.futures import ThreadPoolExecutor
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import reset, spline, srgb

A = lambda *v: np.asarray(v[0] if len(v) == 1 else v, np.float32)
lerp = lambda a, b, t: a + (b - a) * t
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def turn(rx=0, ry=0, rz=0):
    """Rotation matrix, XYZ order as in Three.js."""
    a, b, c, d, e, f = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return A([[c * e, -c * f, d], [a * f + b * e * d, a * e - b * f * d, -b * c], [b * f - a * e * d, b * e + a * f * d, a * c]])
def aim(direction, up=(0, 1, 0)):
    """Rotation whose local Y runs along `direction` and whose Z stays near `up`."""
    y = A(direction); y = y / np.linalg.norm(y); z = A(up) - y * (A(up) @ y)
    if np.linalg.norm(z) < 1e-3: z = A(0, 0, 1) - y * y[2]
    z = z / np.linalg.norm(z); return np.stack([np.cross(y, z), y, z], 1).astype(np.float32)

# DRAFT=2 doubles the size of the voxels, to judge a shape in seconds.
DRAFT = float(os.environ.get('DRAFT', 1))
def crew(*jobs):
    """Sculpts several pieces at once. NumPy works outside Python's lock."""
    with ThreadPoolExecutor(6) as pool: return list(pool.map(lambda j: j(), jobs))

# ---------------------------------------------------------------- noise at scattered points
def _hash(i, j, k, s):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 15)) & 0xffffff).astype(np.float32) / 0xffffff
def noise(p, freq=1.0, seed=0):
    q = p * np.float32(freq) if np.isscalar(freq) else p * A(freq); c = np.floor(q); f = q - c; f = f * f * f * (f * (f * 6 - 15) + 10); c = c.astype(np.int64)
    out = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                w = (f[:, 0] if i else 1 - f[:, 0]) * (f[:, 1] if j else 1 - f[:, 1]) * (f[:, 2] if k else 1 - f[:, 2])
                out = out + w * _hash(c[:, 0] + i, c[:, 1] + j, c[:, 2] + k, seed)
    return out * 2 - 1
def fbm(p, freq=1.0, octaves=4, seed=0, gain=.5):
    out, amp, tot = 0, 1.0, 0
    for o in range(octaves): out = out + amp * noise(p, (A(freq) if not np.isscalar(freq) else freq) * 2.03 ** o, seed + o * 17); tot += amp; amp *= gain
    return out / tot
def cells(p, freq=1.0, seed=0):
    """Distance to the border between Voronoi cells, zero at the border, and a value per cell."""
    q = p * np.float32(freq) if np.isscalar(freq) else p * A(freq); c = np.floor(q).astype(np.int64); f = q - c
    a = np.full(len(p), 9, np.float32); b = a.copy(); who = np.zeros(len(p), np.float32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                x, y, z = c[:, 0] + i, c[:, 1] + j, c[:, 2] + k
                d = np.sqrt((i + _hash(x, y, z, seed) - f[:, 0]) ** 2 + (j + _hash(x, y, z, seed + 1) - f[:, 1]) ** 2 + (k + _hash(x, y, z, seed + 2) - f[:, 2]) ** 2)
                near = d < a; b = np.where(near, a, np.minimum(b, d)); who = np.where(near, _hash(x, y, z, seed + 3), who); a = np.where(near, d, a)
    return b - a, who

# ---------------------------------------------------------------- shapes
class Shape:
    """A distance function with the box where it matters."""
    def __init__(self, f, lo, hi): self.f, self.lo, self.hi = f, A(lo), A(hi)
def ball(c, r, rot=None):
    c, r = A(c), np.broadcast_to(A(r), (3,)).astype(np.float32); R = rot if rot is not None else np.eye(3, dtype=np.float32)
    def f(x, y, z):
        u, v, w = x - c[0], y - c[1], z - c[2]; q = [(R[0, i] * u + R[1, i] * v + R[2, i] * w) for i in range(3)]
        a = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); b = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3)))
        return a * (a - 1) / np.maximum(b, 1e-6)
    e = np.sqrt((R ** 2) @ (r ** 2)); return Shape(f, c - e, c + e)
def limb(points, radii, n=None, squash=None):
    """A tapering tube through the points. `radii` has one value per point. `squash` = (axis, factor) flattens it."""
    p = np.asarray(points, float); r = np.broadcast_to(np.asarray(radii, float), (len(p),))
    if len(p) > 2 or n: q = spline(np.column_stack([p, r]), n or (len(p) - 1) * 6); p, r = q[:, :3], np.maximum(q[:, 3], .0005)
    p, r = p.astype(np.float32), r.astype(np.float32); ax, fac = squash or ((0, 0, 1), 1.0); ax = A(ax); ax = ax / np.linalg.norm(ax)
    def f(x, y, z):
        out = None
        for a, b, ra, rb in zip(p[:-1], p[1:], r[:-1], r[1:]):
            e = b - a; l = max(float(e @ e), 1e-9); u, v, w = x - a[0], y - a[1], z - a[2]
            t = np.clip((u * e[0] + v * e[1] + w * e[2]) / l, 0, 1); u, v, w = u - t * e[0], v - t * e[1], w - t * e[2]
            if fac != 1.0:
                h = (u * ax[0] + v * ax[1] + w * ax[2]) * (1 / fac - 1); u, v, w = u + h * ax[0], v + h * ax[1], w + h * ax[2]
            d = np.sqrt(u * u + v * v + w * w) - (ra + (rb - ra) * t); d = d * min(1, fac) if fac != 1.0 else d
            out = d if out is None else np.minimum(out, d)
        return out
    m = r.max(); return Shape(f, p.min(0) - m, p.max(0) + m)
def slab(c, size, rot=None, soft=.02, bow=0.0):
    """A rounded box. `bow` bends it around its local Y, like a plate on a chest."""
    c, h = A(c), A(size) / 2 - soft; R = rot if rot is not None else np.eye(3, dtype=np.float32)
    def f(x, y, z):
        u, v, w = x - c[0], y - c[1], z - c[2]; q = [(R[0, i] * u + R[1, i] * v + R[2, i] * w) for i in range(3)]
        if bow: q[2] = q[2] + bow * q[0] ** 2
        d = [np.abs(q[i]) - h[i] for i in range(3)]
        return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in d)) + np.minimum(np.maximum(d[0], np.maximum(d[1], d[2])), 0) - soft
    e = np.abs(R) @ (h + soft + abs(bow) * h[0] ** 2); return Shape(f, c - e, c + e)
def boulder(c, r, rot=None, seed=0, planes=15, k=.05, rough=.24):
    """A stone broken along random planes, with worn edges."""
    c, r = A(c), np.broadcast_to(A(r), (3,)).astype(np.float32); R = rot if rot is not None else np.eye(3, dtype=np.float32); g = np.random.default_rng(seed)
    i = np.arange(planes) + .5; ph = np.arccos(1 - 2 * i / planes); th = math.pi * (1 + 5 ** .5) * i + g.random() * 6
    N = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1) + g.normal(0, .20, (planes, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True)
    H = 1 - rough * g.random(planes)
    # Planes that touch an ellipsoid of these radii, as true distances.
    M = N / r; L = np.linalg.norm(M, axis=1); M = (M / L[:, None]).astype(np.float32); H = (H / L).astype(np.float32)
    def f(x, y, z):
        u, v, w = x - c[0], y - c[1], z - c[2]; q = [(R[0, i] * u + R[1, i] * v + R[2, i] * w) for i in range(3)]; out = None
        for m, h in zip(M, H):
            d = m[0] * q[0] + m[1] * q[1] + m[2] * q[2] - h
            if out is None: out = d
            else: t = np.clip(.5 + .5 * (d - out) / k, 0, 1); out = out + (d - out) * t + k * t * (1 - t)
        return out
    e = np.sqrt((R ** 2) @ (r ** 2)) * 1.25; return Shape(f, c - e, c + e)

class Clay:
    """A block of clay. Shapes join with a soft seam `k` or carve with `cut`."""
    def __init__(self, lo, hi, vox=.008):
        vox = vox * DRAFT; self.vox = vox; self.lo = A(lo) - 4 * vox; self.n = np.ceil((A(hi) + 4 * vox - self.lo) / vox).astype(int) + 1; self.d = np.full(self.n, 1.0, np.float32)
    def _at(self, s, pad):
        a = np.clip(np.floor((s.lo - pad - self.lo) / self.vox).astype(int), 0, self.n); b = np.clip(np.ceil((s.hi + pad - self.lo) / self.vox).astype(int) + 1, 0, self.n)
        if (b <= a).any(): return None, None
        g = [(self.lo[i] + np.arange(a[i], b[i]) * self.vox).astype(np.float32) for i in range(3)]
        return tuple(slice(*v) for v in zip(a, b)), (g[0][:, None, None], g[1][None, :, None], g[2][None, None, :])
    def add(self, *shapes, k=.03):
        for s in shapes:
            w, g = self._at(s, k + 3 * self.vox)
            if w is None: continue
            d = np.broadcast_to(s.f(*g), self.d[w].shape); o = self.d[w]
            if k: t = np.clip(.5 + .5 * (o - d) / k, 0, 1); self.d[w] = o + (d - o) * t - k * t * (1 - t)
            else: self.d[w] = np.minimum(o, d)
        return self
    def cut(self, *shapes, k=.015):
        for s in shapes:
            w, g = self._at(s, k + 2 * self.vox)
            if w is None: continue
            d = -np.broadcast_to(s.f(*g), self.d[w].shape); o = self.d[w]
            t = np.clip(.5 + .5 * (d - o) / k, 0, 1); self.d[w] = o + (d - o) * t + k * t * (1 - t)
        return self
    def skin(self):
        b = 3 * self.vox; g = vdb.FloatGrid(b); g.copyFromArray(np.clip(self.d, -b, b).astype(np.float32)); p, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        return Mesh(p.astype(np.float32) * self.vox + self.lo, q.astype(np.int64))

class Mesh:
    """A dense quad mesh with the paint of its vertices. orm: glow, roughness, metal. `bone` names a joint."""
    def __init__(self, v, q):
        self.v, self.q = v, q; n = len(v); self.rgb = np.full((n, 3), .5, np.float32); self.orm = np.tile(A(0, .9, 0), (n, 1)); self.w = {}
        self._n = None
    @property
    def n(self):
        if self._n is None:
            a, b, c, d = (self.v[self.q[:, i]] for i in range(4)); f = np.cross(c - a, d - b); m = np.zeros_like(self.v)
            for i in range(4):
                for x in range(3): m[:, x] += np.bincount(self.q[:, i], f[:, x], len(m)).astype(np.float32)
            self._n = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12)
        return self._n
    def spread(self, x, times=1):
        """Averages a value with its neighbours, as a brush would."""
        n = len(self.v); e = np.concatenate([self.q[:, [i, (i + 1) % 4]] for i in range(4)]); deg = np.maximum(np.bincount(e[:, 0], minlength=n), 1)
        cols = x if x.ndim > 1 else x[:, None]
        for _ in range(times): cols = np.stack([.5 * cols[:, i] + .5 * np.bincount(e[:, 0], cols[e[:, 1], i], n) / deg for i in range(cols.shape[1])], 1).astype(np.float32)
        return cols if x.ndim > 1 else cols[:, 0]
    def relax(self, times=2): self.v = self.spread(self.v, times); self._n = None; return self
    def push(self, h):
        self.v = self.v + self.n * np.asarray(h, np.float32)[:, None]; self._n = None; return self
    def bumps(self, reach=6):
        """Positive on ridges, negative in creases, in metres."""
        return np.einsum('ij,ij->i', self.v - self.spread(self.v, reach), self.n)
    def paint(self, colour, mask=1.0):
        c = A(srgb(colour)[:3]) if isinstance(colour, str) else np.asarray(colour, np.float32); m = np.broadcast_to(np.asarray(mask, np.float32), (len(self.v),))[:, None]
        self.rgb = self.rgb + (c - self.rgb) * m; return self
    def ramp(self, x, stops):
        """Colours along x from 0 to 1."""
        cs = np.stack([A(srgb(c)[:3]) for c in stops]); t = np.clip(x, 0, 1) * (len(cs) - 1); i = np.minimum(t.astype(int), len(cs) - 2); self.rgb = lerp(cs[i], cs[i + 1], (t - i)[:, None]).astype(np.float32); return self
    def finish(self, rough=None, metal=None, glow=None, mask=1.0):
        for i, v in ((0, glow), (1, rough), (2, metal)):
            if v is not None: self.orm[:, i] = lerp(self.orm[:, i], v, mask)
        return self
    def bone(self, name, w=1.0): self.w[name] = np.broadcast_to(np.asarray(w, np.float32), (len(self.v),)).copy(); return self
    def follow(self, bones, sharp=4.0):
        """Weights from the distance to each bone, given as name: (a, b, radius)."""
        d = {}
        for name, (a, b, r) in bones.items():
            a, b = A(a), A(b); e = b - a; t = np.clip(((self.v - a) @ e) / max(float(e @ e), 1e-9), 0, 1); d[name] = np.maximum(np.linalg.norm(self.v - a - t[:, None] * e, axis=1) / r, 1e-3)
        near = np.min(np.stack(list(d.values())), 0)
        for name, x in d.items(): self.w[name] = ((near / x) ** sharp).astype(np.float32)
        return self
def join(*meshes):
    n = 0; q = []
    for m in meshes: q.append(m.q + n); n += len(m.v)
    out = Mesh(np.concatenate([m.v for m in meshes]), np.concatenate(q)); out.rgb = np.concatenate([m.rgb for m in meshes]); out.orm = np.concatenate([m.orm for m in meshes])
    out._n = np.concatenate([m.n for m in meshes]); out.part = np.concatenate([np.full(len(m.v), i, np.int32) for i, m in enumerate(meshes)])
    for name in {k for m in meshes for k in m.w}: out.w[name] = np.concatenate([m.w.get(name, np.zeros(len(m.v), np.float32)) for m in meshes])
    return out
def mirror(m, rename=lambda s: s):
    """The same piece on the other side."""
    f = A(-1, 1, 1); o = Mesh(m.v * f, m.q[:, ::-1]); o.rgb, o.orm = m.rgb.copy(), m.orm.copy(); o._n = m.n * f; o.w = {rename(k): v for k, v in m.w.items()}; return o

# ---------------------------------------------------------------- fur
def comb(m, way):
    """The direction of the hair: `way` is a vector per vertex, laid flat on the skin."""
    f = np.broadcast_to(np.asarray(way, np.float32), m.v.shape); f = f - m.n * np.einsum('ij,ij->i', f, m.n)[:, None]; f = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-6)
    f = m.spread(f, 10); f = f - m.n * np.einsum('ij,ij->i', f, m.n)[:, None]; return (f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-6)).astype(np.float32)
def strands(m, flow, x, times=14, sharp=7):
    """Smears a value along the hair, so that spots become strands."""
    n = len(m.v); e = np.concatenate([m.q[:, [i, (i + 1) % 4]] for i in range(4)] + [m.q[:, [i, (i + 2) % 4]] for i in range(4)]); d = m.v[e[:, 1]] - m.v[e[:, 0]]
    w = np.abs(np.einsum('ij,ij->i', d, flow[e[:, 0]])) / np.maximum(np.linalg.norm(d, axis=1), 1e-9); w = w ** sharp + 1e-4; tot = np.bincount(e[:, 0], w, n)
    for _ in range(times): x = np.bincount(e[:, 0], w * x[e[:, 1]], n) / tot
    x = x - x.mean(); return np.clip(x / (x.std() * 2 + 1e-9), -1.4, 1.4).astype(np.float32)

CARDS = 4      # drawings side by side in the strip at the bottom of the pictures
class Locks:
    """Cards of hair or feathers. Each one wears a drawing of the strip (fur_strip, feather_strip) and has its own colour."""
    def __init__(self): self.root, self.v, self.n, self.tint, self.sway, self.f, self.uv, self.count, self.tags = [], [], [], [], [], [], [], 0, []
    def tag(self, bone, whole=False):
        """Ties the cards of the last call to a joint: whole, or more and more towards the tip."""
        n = len(self.v[-1]); self.tags.append((bone, self.count - n, self.count, whole)); return self
    def _cards(self, pts, nor, tin, t, which, root):
        """pts, nor, tin: a list of (count, 3) per point, left and right of every row."""
        count, k, rows = len(root), len(pts), len(t); idx = np.arange(count)[:, None] * k; f = [(a, a + 1, a + 3) for a in range(0, k - 2, 2)] + [(a, a + 3, a + 2) for a in range(0, k - 2, 2)]
        self.f.append((idx[:, None] + np.asarray(f)[None]).reshape(-1, 3) + self.count)
        for store, x in ((self.v, pts), (self.n, nor), (self.tint, tin)): store.append(np.stack(x, 1).reshape(-1, 3))
        u = np.tile(A(.03, .97), rows)[None] + which[:, None]; self.uv.append(np.stack([u / CARDS, np.broadcast_to(np.repeat(t, 2) * .97 + .015, u.shape)], 2).reshape(-1, 2))
        self.sway.append(np.tile(np.repeat(t, 2), count)); self.root.append(np.repeat(root, k, 0)); self.count += count * k; return self
    def grow(self, m, flow, count, density, length, width=.016, lift=.35, bend=.5, seed=0, rows=4, dark=.55, light=1.25, fall=(0, -1, 0), jitter=.25, cards=None, colour=None):
        """Locks of hair over a skin. `density`, `length`, `lift` and `bend` are values per vertex. `bend` turns the tip back towards the skin.
        `cards` picks the drawings, and `colour` (one per vertex) replaces the colour of the skin."""
        g = np.random.default_rng(seed); area = np.linalg.norm(np.cross(m.v[m.q[:, 1]] - m.v[m.q[:, 0]], m.v[m.q[:, 3]] - m.v[m.q[:, 0]]), axis=1); p = np.maximum(np.asarray(density, float)[m.q].mean(1), 0) * area
        i = m.q[g.choice(len(m.q), count, p=p / p.sum()), 0]; P, N, F = m.v[i], m.n[i], flow[i]; V = lambda x: (np.broadcast_to(x, (len(m.v),)))[i]; base = (m.rgb if colour is None else colour)[i]
        side = np.cross(N, F); F = F + side * g.normal(0, jitter, count)[:, None]; F /= np.linalg.norm(F, axis=1, keepdims=True); side = np.cross(N, F); side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
        L = V(length) * g.uniform(.65, 1.25, count); W = width * g.uniform(.75, 1.3, count) * np.clip(L / .10, .6, 1.7); up = V(lift) * g.uniform(.6, 1.4, count); bend = V(bend); curl = g.normal(0, .16, count); t = np.linspace(0, 1, rows)
        prof = np.interp(t, [0, .4, 1], [.80, 1, .62]); pts, nor, tin = [], [], []; tone = g.uniform(.80, 1.18, count)
        for k, u in enumerate(t):
            c = P - N * .004 + F * (L * u)[:, None] + N * (L * (up * u - bend * up * u * u))[:, None] + side * (L * curl * u * u)[:, None] + A(fall) * (L * .16 * u * u)[:, None]
            # The two edges tilt in opposite directions, which rounds the lock under the light.
            for s in (-1, 1): pts.append(c + side * (s * W * prof[k])[:, None]); nn = N + side * s * .42 + F * (.30 * u); nor.append(nn / np.linalg.norm(nn, axis=1, keepdims=True)); tin.append(base * (1.75 * tone * lerp(dark, light, u ** .8))[:, None])   # the drawing is darker than the skin
        return self._cards(pts, nor, tin, t, g.integers(0, CARDS, count) if cards is None else g.choice(cards, count), P)
    def feather(self, P, D, N, length, width, colour, which=0, curl=.10, droop=0.0, rows=5, dark=.72, light=1.1, seed=0, vane=.16):
        """Feathers with their quill at P, along D and facing N. `which` picks the drawing. `vane` bends both sides down."""
        P, D, N = (np.broadcast_to(A(x), (len(P), 3)).astype(float) for x in (P, D, N)); g = np.random.default_rng(seed); n = len(P); D = D / np.linalg.norm(D, axis=1, keepdims=True); N = N - D * np.einsum('ij,ij->i', N, D)[:, None]; N = N / np.linalg.norm(N, axis=1, keepdims=True); side = np.cross(D, N)
        L, W, which = (np.broadcast_to(x, (n,)) for x in (length, width, which)); C = np.broadcast_to(A(colour), (n, 3)) * g.uniform(.86, 1.12, n)[:, None]; t = np.linspace(0, 1, rows); pts, nor, tin = [], [], []
        for u in t:
            c = P + D * (L * u)[:, None] - N * (L * curl * u * u)[:, None] + A(0, -1, 0) * (L * droop * u * u)[:, None]
            for s in (-1, 1): pts.append(c + side * (s * W)[:, None] - N * (W * vane)[:, None]); nn = N + side * s * .35 + D * (2 * curl * u); nor.append(nn / np.linalg.norm(nn, axis=1, keepdims=True)); tin.append(C * lerp(dark, light, u))
        return self._cards(pts, nor, tin, t, which, P)
    def arrays(self): return [np.concatenate(x).astype(np.float32) for x in (self.v, self.n, self.root, self.tint, self.sway, self.uv)] + [np.concatenate(self.f)]
    def shown(self, m):
        """The cards as a mesh, for a quick look. Their drawing only shows in the game."""
        v, n, _, tint, _, _, f = self.arrays(); o = Mesh(v, np.column_stack([f, f[:, 2]])); o._n = n; o.rgb = np.clip(tint, 0, 1); o.orm = np.tile(A(0, .85, 0), (len(v), 1)); return join(m, o)

def _strip(h, w, draw):
    """Colour with alpha, normal and orm of a strip. draw(card, x, y) gives shade, alpha and the slope across. y grows from the root."""
    x, y = np.meshgrid((np.arange(w // CARDS) + .5) / (w // CARDS) * 2 - 1, (np.arange(h) + .5) / h); parts = [draw(i, x, y) for i in range(CARDS)]; shade, a, nx = (np.concatenate([p[k] for p in parts], 1) for k in range(3))
    shade = np.clip(shade, .02, 1) ** (1 / 2.2); nx = np.clip(nx, -.8, .8); nz = np.sqrt(1 - nx * nx); one = np.ones_like(nx)
    # WebP forgets the colour of the pixels that are fully transparent.
    return np.stack([shade, shade, shade, np.clip(a, .02, 1)], 2), np.stack([nx * .5 + .5, one * .5, nz * .5 + .5], 2), np.stack([one * 0, one * .78, one * 0], 2)
def fur_strip(h, w):
    def draw(card, x, y):
        g = np.random.default_rng(card + 5); shade = np.full(x.shape, .55); alpha = np.zeros(x.shape); slope = np.zeros(x.shape); n = 46
        for i in range(n):
            x0 = g.uniform(-.92, .92); end = g.uniform(.55, 1.0) * (1 - .25 * abs(x0)); lean = -x0 * g.uniform(.15, .75) + g.normal(0, .10); wave = g.normal(0, .035); ph = g.uniform(0, 6); u = np.clip(y / end, 0, 1); c = x0 + lean * u ** 1.8 + wave * np.sin(5 * u + ph)
            r = g.uniform(.045, .105) * (1 - u ** 2.6) + .002; d = (x - c) / r; cover = np.clip((1 - np.abs(d)) * r * x.shape[1] * .5 + .5, 0, 1) * (y < end); tone = g.uniform(.42, 1.0) * (.62 + .38 * u) * (1 - .45 * d * d)
            shade = lerp(shade, tone, cover); slope = lerp(slope, d * .55, cover); alpha = np.maximum(alpha, cover)
        return shade, alpha, slope
    return _strip(h, w, draw)
def tuft_strip(h, w):
    """Locks drawn with a brush: 0 and 1 wide flames that end in a few points, 2 a short tuft, 3 loose hair. A dark line parts them."""
    def draw(card, x, y):
        g = np.random.default_rng(card + 71); n, wide, low = [(8, (.20, .36), .62), (7, (.22, .40), .58), (13, (.13, .24), .50), (30, (.05, .12), .50)][card]; shade = np.full(x.shape, .5); alpha = np.zeros(x.shape); slope = np.zeros(x.shape); order = np.argsort(-np.abs(np.linspace(-1, 1, n)) + g.normal(0, .25, n))
        for i in order:
            s = np.linspace(-1, 1, n)[i]; end = (1 - (1 - low) * abs(s) ** 1.2) * g.uniform(.86, 1.0); r0 = g.uniform(*wide); c0 = s * (.86 - r0 * .8); lean = -c0 * g.uniform(.35, .75) + g.normal(0, .12); u = np.clip(y / end, 0, 1); c = c0 + lean * u ** 1.7 + .05 * np.sin(4 * u + i)
            r = r0 * np.interp(u, [0, .25, .55, .85, 1], [.80, 1, .74, .27, 0]) + .002; d = (x - c) / r; cover = np.clip((1 - np.abs(d)) * r * x.shape[1] * .5 + .5, 0, 1) * (y < end); streak = np.sin(d * 7 + i * 2 + 3 * u) * .07 + (.10 if g.random() > .5 else 0) * (d > .1)
            tone = (g.uniform(.58, .95) + streak) * (.60 + .40 * smooth(u, .0, .55)) * (1 - .62 * smooth(np.abs(d), .70, .95)) * np.where(d < -.25, .82, 1.0); shade = lerp(shade, tone, cover); slope = lerp(slope, d * .50, cover); alpha = np.maximum(alpha, cover)
        return shade, alpha, slope
    return _strip(h, w, draw)
def feather_strip(h, w):
    """0 flight feather, 1 covert, 2 tail feather with bars, 3 long hackle. All end in a point."""
    def draw(card, x, y):
        g = np.random.default_rng(card + 31); wide = [(.58, .66, .40), (.80, .84, .44), (.62, .86, .60), (.66, .52, .26)][card]; r = np.interp(y, [.0, .22, .62, .88, 1.0], [.10, *wide, .0])
        r = r * np.where(x < 0, .70 if card == 0 else .95, 1); m = np.abs(x); barb = y * 30 - m * 7; f = barb - np.floor(barb); k = np.floor(barb).astype(int); v = g.uniform(.72, 1, 400)[(k + 50 + (x < 0) * 190) % 400]
        notch = g.uniform(0, 1, 400)[(k + 90 + (x < 0) * 170) % 400]; r = r * (1 - np.where(notch > .88, .14, .03 * notch)); alpha = np.clip((r - m) * x.shape[1] * .5 + .5, 0, 1); q = .055 * (1 - .75 * y); stem = np.clip((q - m) * x.shape[1] * .5 + .5, 0, 1); alpha = np.maximum(alpha, stem * (y < .97))
        shade = v * (.74 + .26 * np.sin(np.pi * f)) * (.92 - .20 * m) * np.where(x < 0, .88, 1.0); edge = np.clip(1 - (r - m) / .10, 0, 1)
        if card in (0, 2): shade = shade * (1 - .42 * np.clip(np.sin(y * 34 + m * 2 + .8 * np.sin(m * 6)) * 2, 0, 1) * (y < .62)) * (1 - .38 * np.clip((y - .60) / .18, 0, 1))
        if card in (1, 3): shade = shade * (.70 + .40 * edge * (y > .3) + .30 * y)
        return lerp(shade, (.95 if card in (0, 2) else .62) - .3 * y, stem), alpha, np.where(m < q, x / q * .5, np.sign(x) * .16 + .26 * np.cos(np.pi * 2 * f))
    return _strip(h, w, draw)

# ---------------------------------------------------------------- baking and saving
def to_blender(name, v, faces, colours=None):
    m = bpy.data.meshes.new(name); k = faces.shape[1]; m.vertices.add(len(v)); m.vertices.foreach_set('co', v.astype(np.float32).ravel()); m.loops.add(faces.size); m.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    m.polygons.add(len(faces)); m.polygons.foreach_set('loop_start', np.arange(0, faces.size, k, dtype=np.int32)); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    for key, c in (colours or {}).items():
        a = m.attributes.new(key, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.column_stack([c, np.ones(len(c), np.float32)]).astype(np.float32).ravel())
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def _emit(mat, key):
    t = mat.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = key; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs['Color'], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])

def owners(mesh, data):
    """For each vertex of the light mesh, the piece of clay that it comes from: a loose part belongs to the piece that most of it lies on."""
    co = np.empty(len(data.vertices) * 3, np.float32); data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); tree = BVHTree.FromPolygons(mesh.v.tolist(), mesh.q.tolist())
    near = np.array([mesh.part[mesh.q[tree.find_nearest(p.tolist())[2]][0]] for p in co]); piece = np.arange(len(co)); ed = np.empty(len(data.edges) * 2, np.int32); data.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    while True:
        low = np.minimum(piece[ed[:, 0]], piece[ed[:, 1]]); old = piece.copy(); np.minimum.at(piece, ed[:, 0], low); np.minimum.at(piece, ed[:, 1], low); piece = piece[piece]
        if (piece == old).all(): break
    of = np.zeros(len(co), np.int64)
    for k in np.unique(piece): own = piece == k; of[own] = np.bincount(near[own]).argmax()
    return of
def cast(out, name, mesh, joints, tris=14000, size=1024, reach=.03, dark=.75, locks=None, strip=fur_strip, scale=(1, 1, 1), apart=False, flat=1.15, shade=False, focus=None, fine=None, gap=.0035, rough=False, away=None):
    """Bakes a dense mesh onto a light one and saves `name`.bin and its three pictures.

    joints maps each name to its 4×4 rest matrix. `scale` is the scale of the group that will hold the
    mesh in the game: shapes are modelled at their final size and saved divided by it.
    `apart` spreads the pieces while their paint is copied, so that a thin plate never takes the colour of what lies below it.
    `shade` keeps the hollows in the green channel of the third picture, for a flat light that cuts its shadows with them.
    `focus` = (low corner, high corner, times) gives more of the picture to what is inside a box, such as a face.
    `fine` does it for each piece of the mesh, with one number for each, and `gap` is the room left between the cut-outs: with
    thousands of tufts the usual one would take most of the picture.
    `rough` saves a fourth picture with the roughness, that `shade` takes out of the third one.
    `away` moves each piece, one row of x, y, z for each, while the hollows are measured: arms that hang by the hips would keep that shadow for ever."""
    # Metal takes many minutes to compile its baking kernels. The processor finishes in one.
    clock = time.time(); scene = reset(); scene.cycles.device = 'CPU'; s = np.asarray(scale, np.float32); hi = to_blender('hi', mesh.v, mesh.q, dict(rgb=mesh.rgb, orm=mesh.orm))
    hi.data.normals_split_custom_set_from_vertices(mesh.n.tolist())
    mat = bpy.data.materials.new('hi'); mat.use_nodes = True; mat.cycles.emission_sampling = 'NONE'; hi.data.materials.append(mat)
    lo = hi.copy(); lo.data = hi.data.copy(); lo.name = 'lo'; bpy.context.collection.objects.link(lo); lo.data.materials.clear()
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
    d = lo.modifiers.new('d', 'DECIMATE'); d.ratio = tris / (len(mesh.q) * 2); d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    lo.data.normals_split_custom_set_from_vertices([(0, 0, 0)] * len(lo.data.vertices)); lo.data.uv_layers.new(name='uv')
    if focus: still = np.empty(len(lo.data.vertices) * 3, np.float32); lo.data.vertices.foreach_get('co', still); big = still.reshape(-1, 3).copy(); near = ((big > A(focus[0])) & (big < A(focus[1]))).all(1); mid = (A(focus[0]) + A(focus[1])) / 2; big[near] = mid + (big[near] - mid) * focus[2]; lo.data.vertices.foreach_set('co', big.ravel()); lo.data.update()
    if fine is not None:
        focus = True; still = np.empty(len(lo.data.vertices) * 3, np.float32); lo.data.vertices.foreach_get('co', still); big = still.reshape(-1, 3).copy(); whose = owners(mesh, lo.data)
        for k in np.unique(whose): on_ = whose == k; mid = big[on_].mean(0); big[on_] = mid + (big[on_] - mid) * fine[k]
        lo.data.vertices.foreach_set('co', big.ravel()); lo.data.update()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=flat, island_margin=gap, area_weight=.3, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=gap, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    if focus: lo.data.vertices.foreach_set('co', still); lo.data.update()
    band = .25 if locks else 0
    if band: q = lo.data.uv_layers[0].data; uv = np.empty(len(q) * 2, np.float32); q.foreach_get('uv', uv); uv[1::2] = band + .004 + uv[1::2] * (1 - band - .004); q.foreach_set('uv', uv)
    lm = bpy.data.materials.new('lo'); lm.use_nodes = True; lo.data.materials.append(lm); img = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = img
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    b = scene.render.bake; b.use_selected_to_active = True; b.cage_extrusion = reach; b.max_ray_distance = reach * 2.5; b.margin = 40 if shade else 6; b.margin_type = 'EXTEND'
    pics = {}; shift = lambda o, v, i: (o.data.vertices.foreach_set('co', (v + np.column_stack([i % 8 * 4., i // 8 * 4., i * 0.])).astype(np.float32).ravel()), o.data.update())
    if apart: at_lo = np.empty(len(lo.data.vertices) * 3, np.float32); lo.data.vertices.foreach_get('co', at_lo); at_lo = at_lo.reshape(-1, 3); of = whose if fine is not None else owners(mesh, lo.data); shift(hi, mesh.v, mesh.part); shift(lo, at_lo, of)
    for key, kind, attr, spp in (('rgb', 'EMIT', 'rgb', 4), ('orm', 'EMIT', 'orm', 4), ('normal', 'NORMAL', 'rgb', 4), ('ao', 'AO', 'rgb', 64 if shade else 24)):
        if apart and key == 'ao': shift(hi, mesh.v + (0 if away is None else A(away)[mesh.part]), mesh.part * 0); shift(lo, at_lo + (0 if away is None else A(away)[of]), of * 0)
        _emit(mat, attr); im = bpy.data.images.new(key, size, size, float_buffer=True, is_data=True); im.colorspace_settings.name = 'Non-Color'; img.image = im; scene.cycles.samples = spp
        scene.world = scene.world or bpy.data.worlds.new('w'); scene.world.light_settings.distance = .45
        bpy.ops.object.bake(type=kind); print('BAKED', kind, round(time.time() - clock)); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); pics[key] = a.reshape(size, size, 4)[..., :3]
    if away is not None: shift(lo, at_lo, of * 0)
    ao = np.clip(pics['ao'][..., :1], 0, 1); colour = np.clip(pics['rgb'], 0, 1) * (1 - dark + dark * ao ** 1.25); colour = np.where(colour <= .0031308, colour * 12.92, 1.055 * np.maximum(colour, 1e-8) ** (1 / 2.4) - .055)
    if rough: picture(f'{out}/{name}-rough.webp', np.repeat(np.clip(pics['orm'][..., 1:2], 0, 1), 3, 2), 82)
    if shade: pics['orm'][..., 1:2] = ao
    if locks:
        # The first rows of a Blender picture are at the bottom.
        h = int(size * band); drawn = strip(h, size); colour = np.concatenate([colour, np.ones((size, size, 1), np.float32)], 2); colour[:h], pics['normal'][:h], pics['orm'][:h] = drawn
    for key, a, q in (('color', colour, 86), ('normal', pics['normal'], 88), ('orm', pics['orm'], 80)): picture(f'{out}/{name}-{key}.webp', a, q)
    # Light mesh, split where its texture is cut.
    m = lo.data; m.calc_loop_triangles(); nt = len(m.loop_triangles); li = np.empty(nt * 3, np.int32); m.loop_triangles.foreach_get('loops', li); vi = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi)
    uv = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vn = np.empty(len(m.vertices) * 3, np.float32); m.vertex_normals.foreach_get('vector', vn); vn = vn.reshape(-1, 3)
    key = np.column_stack([vi[li], np.round(uv[li] * 65535).astype(np.int64)]); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); pick = li[first]; vert = vi[pick]
    tree = BVHTree.FromPolygons(mesh.v.tolist(), mesh.q.tolist()); names = list(joints); W = np.zeros((len(co), len(names)), np.float32); dense = np.stack([mesh.w.get(k, np.zeros(len(mesh.v), np.float32)) for k in names], 1)
    # A hand beside a skirt must not take the weights of the skirt: every loose piece reads only from the piece it comes from.
    part = getattr(mesh, 'part', np.zeros(len(mesh.v), np.int32)); near_ = np.array([part[mesh.q[tree.find_nearest(p.tolist())[2]][0]] for p in co]); piece = np.arange(len(co)); ed = np.empty(len(m.edges) * 2, np.int32); m.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    while True:
        low = np.minimum(piece[ed[:, 0]], piece[ed[:, 1]]); old = piece.copy(); np.minimum.at(piece, ed[:, 0], low); np.minimum.at(piece, ed[:, 1], low); piece = piece[piece]
        if (piece == old).all(): break
    trees = {}
    for k in np.unique(piece):
        own = np.flatnonzero(piece == k); of = int(np.bincount(near_[own]).argmax())
        if of not in trees: f = np.flatnonzero(part[mesh.q[:, 0]] == of); used, short = np.unique(mesh.q[f], return_inverse=True); trees[of] = (f, BVHTree.FromPolygons(mesh.v[used].tolist(), short.reshape(-1, mesh.q.shape[1]).tolist()))
        f, t = trees[of]
        for i in own: W[i] = dense[mesh.q[f[t.find_nearest(co[i].tolist())[2]]]].mean(0)
    parts = dict(v=co[vert], n=vn[vert], uv=np.column_stack([uv[pick, 0], 1 - uv[pick, 1]]), w=W[vert], c=np.ones((len(vert), 3), np.float32), s=np.zeros(len(vert), np.float32)); idx = inv.reshape(-1, 3)
    solid = int(idx.size)
    if locks:
        v, n, root, tint, sway, uv, f = locks.arrays(); light = BVHTree.FromPolygons(parts['v'].tolist(), idx.tolist()); step = np.flatnonzero(np.r_[True, np.any(np.diff(root, axis=0) != 0, axis=1)]); size_ = np.diff(np.r_[step, len(root)]); w2 = []
        for p in root[step].tolist():
            hit = light.find_nearest(p); tri = idx[hit[2]]; a, b_, c = parts['v'][tri]; T = np.stack([b_ - a, c - a], 1); q = np.linalg.lstsq(T, np.asarray(hit[0], np.float32) - a, rcond=None)[0]; q = np.clip([1 - q.sum(), *q], 0, 1); q = q / q.sum(); w2.append(q @ parts['w'][tri])
        w2 = np.repeat(w2, size_, 0)
        for bone, a, b_, whole in locks.tags: u = np.ones((b_ - a, 1)) if whole else (.35 + .65 * sway[a:b_, None]); w2[a:b_] *= 1 - u; w2[a:b_, names.index(bone)] += u[:, 0]
        idx = np.concatenate([idx, f + len(vert)])
        for k, a in dict(v=v, n=n, uv=np.column_stack([uv[:, 0], 1 - uv[:, 1] * band]), w=w2, c=tint, s=sway).items(): parts[k] = np.concatenate([parts[k], a]).astype(np.float32)
    save(f'{out}/{name}.bin', parts, idx, joints, names, s, solid); print('TRIANGLES', name, nt, len(idx), 'verts', len(parts['v']))

def look(path, mesh, size=(1500, 900), views=((.5, .12), (1.57, .05), (3.5, .2)), centre=None, span=None, samples=24):
    """A quick picture of the clay from several sides, to judge the shape before baking it."""
    scene = reset(); scene.cycles.device = 'CPU'; o = to_blender('hi', mesh.v, mesh.q, dict(rgb=mesh.rgb, orm=mesh.orm)); mat = bpy.data.materials.new('m'); mat.use_nodes = True; t = mat.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rgb'; t.links.new(a.outputs['Color'], b.inputs['Base Color']); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'orm'; sp = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(a.outputs['Color'], sp.inputs[0])
    t.links.new(sp.outputs[1], b.inputs['Roughness']); t.links.new(sp.outputs[2], b.inputs['Metallic']); t.links.new(sp.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (.35, .8, 1, 1); o.data.materials.append(mat)
    lo, hi = mesh.v.min(0), mesh.v.max(0); c = A(centre) if centre is not None else (lo + hi) / 2; span = span or float((hi - lo).max()) * 1.08; n = len(views); o.location = (0, 0, 0)
    for i, (yaw, pitch) in enumerate(views):
        # Turns the model instead of the camera, so that every view shares the light.
        R = turn(pitch) @ turn(0, -yaw); d = o if i == 0 else o.copy(); m = np.eye(4); m[:3, :3] = R; m[:3, 3] = A((i - (n - 1) / 2) * span, 0, 0) - R @ c
        if i: bpy.context.collection.objects.link(d)
        from mathutils import Matrix; d.matrix_world = Matrix(m.tolist())
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(n * span, span * size[0] / size[1]); cam.location = (0, 0, 20); scene.camera = cam
    for loc, e, col in (((-6, 9, 9), 3.4, (1, .95, .88)), ((8, 3, 4), 1.0, (.7, .82, 1)), ((3, 7, -9), 3.0, (.8, .88, 1))):
        l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.color = col; l.angle = .1; q = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(q)
        from mathutils import Vector; q.rotation_euler = Vector(loc).to_track_quat('Z', 'Y').to_euler()
    scene.world = bpy.data.worlds.new('w'); scene.world.use_nodes = True; scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.10, .115, .14, 1)
    r = scene.render; r.resolution_x, r.resolution_y = size; r.image_settings.file_format = 'PNG'; scene.cycles.samples = samples; scene.cycles.use_denoising = True; scene.view_settings.view_transform = 'Standard'; r.filepath = path; bpy.ops.render.render(write_still=True)

def picture(path, a, quality):
    h, w = a.shape[:2]; im = bpy.data.images.new('out', w, h, alpha=a.shape[2] == 4, float_buffer=False); im.colorspace_settings.name = 'sRGB'; px = np.ones((h, w, 4), np.float32); px[..., :a.shape[2]] = np.clip(a, 0, 1); im.pixels.foreach_set(px.ravel())
    r = bpy.context.scene.render.image_settings; r.file_format = 'WEBP'; r.color_mode = 'RGBA' if a.shape[2] == 4 else 'RGB'; r.quality = quality; vs = bpy.context.scene.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; im.save_render(path); bpy.data.images.remove(im)

def save(path, p, idx, joints, names, scale, solid):
    """Header length, JSON header, then position f32×3, normal i8×4, uv u16×2, joint u8×4, weight u8×4, tint u8×4 (square root of half the colour; alpha: sway), index."""
    w = p['w']; top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1)
    if tw.shape[1] < 4: top = np.pad(top, ((0, 0), (0, 4 - top.shape[1]))); tw = np.pad(tw, ((0, 0), (0, 4 - tw.shape[1])))
    tw = np.where(tw < .02 * tw[:, :1], 0, tw); tw = tw / np.maximum(tw.sum(1, keepdims=True), 1e-9); b = np.round(tw * 255).astype(int); b[:, 0] += 255 - b.sum(1)
    n = p['n'] * scale; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); count = len(p['v'])
    srgb8 = np.round(np.clip(np.column_stack([np.sqrt(p['c'] / 2), p['s']]), 0, 1) * 255).astype(np.uint8)
    blobs = [(p['v'] / scale).astype('<f4'), np.round(np.column_stack([n, np.zeros(count)]) * 127).astype('i1'), np.round(np.clip(p['uv'], 0, 1) * 65535).astype('<u2'), top.astype('u1'), b.astype('u1'), srgb8, idx.astype('<u2' if count < 65536 else '<u4').ravel()]
    head = dict(count=count, index=int(idx.size), solid=solid, wide=count >= 65536, joints=names, rest=[[round(float(x), 6) for x in np.asarray(joints[k]).T.ravel()] for k in names]); j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<I', len(j)) + j + b''.join(x.tobytes() for x in blobs))
def at(x=0, y=0, z=0, rot=None, scale=1.0):
    m = np.eye(4); m[:3, :3] = (np.eye(3) if rot is None else np.asarray(rot, float)) * np.asarray(scale, float); m[:3, 3] = (x, y, z); return m
