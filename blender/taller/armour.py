"""War gear for creatures: black iron with chipped edges, long spikes, chains and torn cloth. Nothing here is round, clean or new."""
from clay import *
U, D = (0, 1, 0), (0, -1, 0)

def chips(x, y, z, s):
    """Bites that the edge of a plate has lost, from 0 to about .6."""
    return np.maximum(0, np.sin(x * 31 / s + 1.3 * np.sin(y * 17 / s) + z * 23 / s) * np.sin(y * 41 / s - z * 37 / s + .7 + x * 11 / s) - .38)
def forge(m, size, seed, near=None, tone=0.0):
    """Black iron: hammered, scratched by blades, bright only where it was worn. `near` is the distance to the edge."""
    p = m.v; q = p / size; far = near if near is not None else np.full(len(p), 9.0, np.float32); s = size
    gash = smooth(noise(q @ turn(.5, .6, .9), (3.2, 60, 14), seed + 6), .60, .80) * smooth(noise(q, 3.1, seed + 7), .0, .3); m.push(s * (.006 * fbm(q, 4.5, 3, seed + 1) - .010 * smooth(cells(q, 8, seed)[0], .22, .0) * .5 - .014 * gash))
    b = m.bumps(5) / s; m.ramp(.40 + tone + .42 * fbm(q, 3.0, 4, seed + 3) + .12 * fbm(q, (60, 10, 60), 2, seed + 2), ['#101216', '#1d2025', '#30343b', '#484d55']); rust = smooth(fbm(q, 4, 4, seed + 4) + .30 * smooth(far / s, .12, .0), .20, .52); m.paint('#2f140d', .72 * rust); m.paint('#5a2c17', .30 * rust * smooth(fbm(q, 24, 2, seed + 5), .1, .5))
    worn = np.maximum(smooth(b, .0010, .0050), smooth(far / s, .030, .006) * smooth(fbm(q, 10, 3, seed + 8), -.45, .10)); m.paint('#8b9097', .80 * worn * (1 - .6 * rust)); m.paint('#a3a8ad', .55 * smooth(gash, .35, .9)); m.paint('#050506', .80 * smooth(-b, .0008, .0055))
    return m.finish(rough=.44, metal=.55).finish(rough=.86, metal=.1, mask=rust).finish(rough=.28, metal=.75, mask=worn)

def keel(c, r, rot=None, p=1.4):
    """An ellipsoid squeezed into four ridges: front, back and both sides. p = 2 is round and p = 1 a diamond."""
    c, r = A(c), np.broadcast_to(A(r), (3,)).astype(np.float32); R = rot if rot is not None else np.eye(3, dtype=np.float32)
    def f(x, y, z):
        u, v, w = x - c[0], y - c[1], z - c[2]; q = [(R[0, i] * u + R[1, i] * v + R[2, i] * w) / r[i] for i in range(3)]; U, V, W = np.abs(q[0]) + 1e-4, q[1], np.abs(q[2]) + 1e-4
        s = U ** p + W ** p; a = s ** (1 / p); n = np.sqrt(a * a + V * V) + 1e-6; k = a / n * s ** (1 / p - 1); return (n - 1) / np.maximum(np.sqrt((k * U ** (p - 1) / r[0]) ** 2 + (V / n / r[1]) ** 2 + (k * W ** (p - 1) / r[2]) ** 2), 1e-4)
    e = np.sqrt((R ** 2) @ (r ** 2)); return Shape(f, c - e, c + e)
def flesh(*shapes, k=.03):
    """Muscles that melt into one body. A plate made from it follows the person inside."""
    def f(x, y, z):
        o = shapes[0].f(x, y, z)
        for s in shapes[1:]: d = s.f(x, y, z); t = np.clip(.5 + .5 * (o - d) / k, 0, 1); o = o + (d - o) * t - k * t * (1 - t)
        return o
    return Shape(f, np.min([s.lo for s in shapes], 0) - k / 4, np.max([s.hi for s in shapes], 0) + k / 4)
def shell(c, r, rot=None, t=.018, keep=(), holes=(), jag=0.0, size=1.0, ridge=None):
    """The skin of an ellipsoid, cut by planes (point, outward normal), with broken edges. `ridge` gives it the edges of `keel`.
    With a body from `flesh` in place of the centre, the skin follows that body at the distance `r`."""
    b = Shape(lambda x, y, z: c.f(x, y, z) - r, c.lo - r, c.hi + r) if isinstance(c, Shape) else ball(c, r, rot) if ridge is None else keel(c, r, rot, ridge); P = [(A(p), A(n) / np.linalg.norm(n)) for p, n in keep]
    def rim(x, y, z):
        e = [(x - p[0]) * n[0] + (y - p[1]) * n[1] + (z - p[2]) * n[2] for p, n in P] + [-h.f(x, y, z) for h in holes]
        d = e[0]
        for v in e[1:]: d = np.maximum(d, v)
        return d + (jag * chips(x, y, z, size) if jag else 0)
    def f(x, y, z):
        d = np.abs(b.f(x, y, z)) - t; return np.maximum(d, rim(x, y, z)) if P or holes else d
    lo, hi = b.lo - t, b.hi + t
    for p, n in P:
        i = int(np.argmax(np.abs(n)))
        if abs(n[i]) > .999: (hi if n[i] > 0 else lo)[i] = (min if n[i] > 0 else max)((hi if n[i] > 0 else lo)[i], p[i])
    s = Shape(f, lo - t, hi + t); s.rim = rim; s.ball = b; return s

def plate(bone, c, r, rot=None, keep=(), holes=(), t=.022, vox=.010, seed=0, size=1.0, jag=.10, bevel=.030, trim=None, lace=None, extra=(), tone=0.0, coat=None, ridge=None, ease=2, hollow=False):
    """A plate with a bevelled lip. `coat` replaces the black iron with another paint. `extra` welds spikes or ribs to it. `lace` = (step, reach) leaves some old cord at its upper edge. `hollow` leaves out the inner face, for plates that lie close to a body: it would never be seen and it could show through a light mesh."""
    s = shell(c, r, rot, t, keep, holes, jag * size, size, ridge); lo, hi = np.min([s.lo] + [e.lo for e in extra], 0), np.max([s.hi] + [e.hi for e in extra], 0); k = Clay(lo, hi, vox); k.add(s, k=0)
    if extra: k.add(*extra, k=t * .9)
    m = k.skin().relax(ease); p = m.v; e = -s.rim(p[:, 0], p[:, 1], p[:, 2]); on = smooth(np.abs(s.ball.f(p[:, 0], p[:, 1], p[:, 2])), t * 2.2, t * 1.4); e = np.where(on > .5, e, 9.0).astype(np.float32); bv = bevel * size
    # A flat lip, then a groove: the plate reads as thick iron.
    m.push(on * t * (.30 * smooth(e, bv * 1.05, bv * .85) - .34 * smooth(np.abs(e - bv * 1.25), bv * .28, 0))); (coat or forge)(m, size, seed, e, tone)
    if trim: lip = smooth(e, bv * 1.0, bv * .86) * on * smooth(fbm(p / size, 6, 3, seed + 9), -.50, -.15); m.paint(trim, .80 * lip); m.paint('#94733f', .45 * lip * smooth(m.bumps(4) / size, .0006, .003)); m.finish(rough=.42, metal=.6, mask=lip)
    m.paint('#040405', .70 * smooth(np.abs(e - bv * 1.25), bv * .28, 0) * on)
    if lace:
        step, reach = lace; q = p - A(c); a = np.arctan2(q[:, 0], q[:, 2]) * float(np.mean(np.broadcast_to(r, (3,))[[0, 2]])); u = np.abs((a / step) % 1 - .5) * step; h = _hash(np.floor(a / step).astype(np.int64), np.zeros(len(p), np.int64), np.zeros(len(p), np.int64) + seed, 3); cord = smooth(u, step * .20, step * .13) * smooth(e, reach * (.5 + .6 * h), reach * (.4 + .6 * h)) * smooth(e, bv * .5, bv * .7) * (h > .22) * on
        m.push(cord * t * .5); m.paint('#2b080b', cord); m.paint('#571418', .6 * cord * (.5 + .5 * np.sin(e / step * 22))); m.finish(rough=.92, metal=0, mask=cord)
    if hollow:
        # The inner face looks against the slope of the distance.
        f = lambda q: s.ball.f(q[:, 0], q[:, 1], q[:, 2]); h = t * .25; g = np.stack([f(p + h * A(*v)) - f(p - h * A(*v)) for v in np.eye(3)], 1); within = np.einsum('ij,ij->i', g, m.n) < -.35 * np.linalg.norm(g, axis=1); m = only(m, ~(within & (on > .5) & (e > bv * .3)))
    return m.bone(bone)
def only(m, keep):
    """The mesh without the faces that touch the other vertices."""
    n = m.n; q = m.q[keep[m.q].all(1)]; used = np.unique(q); at_ = np.zeros(len(m.v), np.int64); at_[used] = np.arange(len(used)); o = Mesh(m.v[used], at_[q]); o.rgb, o.orm, o._n, o.w = m.rgb[used], m.orm[used], n[used], {k: v[used] for k, v in m.w.items()}; return o
from clay import _hash

def spike(a, b, r, bend=(0, 0, 0), flat=None):
    """A forged point from a to b. `flat` = (axis, factor) turns it into a blade."""
    a, b = A(a), A(b); return limb([a, lerp(a, b, .45) + A(bend), b], [r, r * .62, r * .02], squash=flat)
def iron(bone, shapes, vox=.008, size=1.0, seed=0, k=.004, tone=0.0, coat=None): return (coat or forge)(Clay(np.min([s.lo for s in shapes], 0), np.max([s.hi for s in shapes], 0), vox).add(*shapes, k=k).skin().relax(1), size, seed, None, tone).bone(bone)
def horned(bone, shapes, vox=.008, size=1.0, seed=0, colours=('#0d0b0a', '#241d18', '#4b3e31', '#8d7a5e')):
    """Old horn: rings at the root, splits along it and a polished point."""
    k = Clay(np.min([s.lo for s in shapes], 0), np.max([s.hi for s in shapes], 0), vox).add(*shapes, k=0).skin().relax(1); q = k.v / size; ring = np.sin(np.linalg.norm(q - q.mean(0), axis=1) * 95 + 2.5 * fbm(q, 5, 2, seed)); k.push(size * (.0032 * ring + .004 * fbm(q, 14, 3, seed + 1))); b = k.bumps(5) / size
    k.ramp(.40 + .30 * fbm(q, 6, 3, seed + 2) + .12 * ring, list(colours)); k.paint('#050404', .8 * smooth(-b, .0006, .004)); k.paint(colours[-1], .5 * smooth(b, .001, .005)); return k.finish(rough=.46).bone(bone)

def chain(points, link, bone, vox=.006, size=1.0, seed=0):
    """Forged links, each one turned a quarter from the last."""
    p = spline(np.asarray(points, float), 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(L[-1] / (link * 1.55))); out = []
    for i in range(n):
        s = (i + .5) / n * L[-1]; c = A([np.interp(s, L, p[:, j]) for j in range(3)]); d = A([np.interp(s + link * .3, L, p[:, j]) - np.interp(s - link * .3, L, p[:, j]) for j in range(3)]); R = aim(d, (0, 0, 1) if i % 2 else (1, .2, .3))
        def f(x, y, z, c=c, R=R):
            u, v, w = x - c[0], y - c[1], z - c[2]; q = [R[0, j] * u + R[1, j] * v + R[2, j] * w for j in range(3)]; return np.sqrt((np.sqrt(q[0] ** 2 + np.maximum(np.abs(q[1]) - link * .42, 0) ** 2) - link * .46) ** 2 + q[2] ** 2) - link * .165
        out.append(Shape(f, c - link * 1.2, c + link * 1.2))
    return iron(bone, out, vox, size, seed, 0, .10)

def cloth(bone, wide, top, length, place, seed, colours, folds=9, trim=None, thick=.0042, vox=.0036, flare=.30, size=1.0, slits=4, ragged=.5):
    """A sheet of old cloth that ends in strips. `place` turns (across, down) into its depth."""
    x0, x1 = wide; w = x1 - x0; y1, y0 = top, top - length; mid = (x0 + x1) / 2; g = np.random.default_rng(seed); zs = [float(place(A([a]), A([b]))[0]) for a in np.linspace(x0, x1, 9) for b in np.linspace(0, 1, 7)]
    c = Clay((x0 - w * flare * .6 - .02, y0 - .02 * size, min(zs) - .06 * size), (x1 + w * flare * .6 + .02, y1 + .02 * size, max(zs) + .06 * size), vox); cuts = [(x0 + w * (i + .5 + g.uniform(-.3, .3)) / slits, g.uniform(.25, .7), g.uniform(.02, .07) * w) for i in range(slits)]; ends = [x0 - w] + sorted(v[0] for v in cuts) + [x1 + w]; drop = g.uniform(0, ragged, slits + 1); drop[g.integers(0, slits + 1)] = 0
    def f(x, y, z):
        d = np.clip((y1 - y) / length, 0, 1); a = mid + (x - mid) / (1 + flare * d); depth = place(a, d) + size * (.005 + .026 * d) * np.sin((a - mid) / w * folds * 3 + seed + 1.4 * np.sin(d * 3 + seed)); body = (np.abs(z - depth) - thick) * .74; edge = np.maximum(a - x1, x0 - a) + w * .035 * np.sin(d * 23 + seed) * d
        gap = None
        for i, (sx, d0, sw) in enumerate(cuts): q = sw * np.clip((d - d0) / (1 - d0), 0, 1) ** .7 - np.abs(a - sx - .03 * w * np.sin(d * 9 + i)) - (d < d0) * 9; gap = q if gap is None else np.maximum(gap, q)
        end = 0
        for i in range(slits + 1):
            m0, m1 = ends[i], ends[i + 1]; l, r_ = max(m0, x0), min(m1, x1); u = np.clip((a - l) / max(r_ - l, 1e-4), 0, 1); tip = drop[i] + .16 * np.abs(u - (.3 + .4 * drop[i] / max(ragged, .01))) ** .8 * 1.6 + .025 * np.sin(u * 40 + i); end = end + ((a >= m0) & (a < m1)) * tip
        low = (d - (1 - end)) * length * .5; return np.maximum(np.maximum(body, edge), np.maximum(np.maximum(y - y1, low), gap))
    c.add(Shape(f, c.lo, c.lo + c.n * c.vox), k=0); m = c.skin().relax(2); p = m.v; q = p / size; d = np.clip((y1 - p[:, 1]) / length, 0, 1); b = m.bumps(6) / size; m.push(size * .0012 * fbm(q, (46, 9, 46), 3, seed))
    m.ramp(.46 + .36 * fbm(q, (12, 3.5, 12), 3, seed + 2) + 22 * b, colours); m.paint('#070505', .78 * smooth(d + .25 * fbm(q, 9, 3, seed + 3), .45, 1.0)); m.paint('#2b1c12', .45 * smooth(fbm(q, 13, 3, seed + 4), .12, .45) * smooth(d, .2, .7)); a = mid + (p[:, 0] - mid) / (1 + flare * d)
    if trim: e = np.minimum(x1 - a, a - x0) / size; m.paint(trim, .7 * smooth(e, .014, .011) * smooth(e, .003, .005) * smooth(fbm(q, 16, 2, seed + 5), -.2, .1) * smooth(d, .8, .5))
    return m.finish(rough=.94).bone(bone)
