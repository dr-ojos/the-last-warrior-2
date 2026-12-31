"""Pinta la cara de un personaje con la de su lámina: proyecta la imagen, ampliada y repasada, sobre el rostro esculpido, con la postura y la cámara calcadas.
Lo que en la lámina tapa el pelo se toma del otro lado de la cara, y lo que no enseña ningún lado se rellena con la piel de alrededor.
pinta(L, V, F, cab, molde, cara, foto, origen, k, piel, sale) -> tono medio de la piel, lineal
  nariz: zona que no se copia al otro lado (la nariz ya está entera)
  foto: imagen ampliada `k` veces desde el píxel `origen`; piel: contorno de la piel a la vista, en píxeles de la lámina; cara: el encuadre de `O.cara`"""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import rostro
paso = rostro.paso
def lee(ruta): im = bpy.data.images.load(ruta); w, h = im.size; X = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); return X
def toma(X, u, v):
    h, w = X.shape[:2]; u, v = np.clip(u, 0, w - 1.01), np.clip(v, 0, h - 1.01); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; e = (lambda q: q[..., None]) if X.ndim == 3 else (lambda q: q); return (X[j, i] * e((1 - a) * (1 - b)) + X[j, i + 1] * e(a * (1 - b)) + X[j + 1, i] * e((1 - a) * b) + X[j + 1, i + 1] * e(a * b))
def dentro(pol, x, y):
    r = np.zeros(x.shape, bool)
    for (a, b), (c, d) in zip(pol, pol[1:] + pol[:1]): r ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / (d - b + 1e-12) + a)
    return r
def difumina(X, n):
    k = np.hanning(2 * n + 3)[1:-1]; k /= k.sum()
    for eje in (0, 1): X = np.apply_along_axis(lambda c: np.convolve(np.pad(c, n, 'edge'), k, 'valid'), eje, X)
    return X
def rellena(X, w):
    """pirámide: cada hueco toma el color medio de lo que tiene cerca"""
    if min(w.shape) < 4: m = (X * w[..., None]).sum((0, 1)) / max(w.sum(), 1e-6); return np.where(w[..., None] > 1e-4, X, m)
    h, a = w.shape[0] // 2 * 2, w.shape[1] // 2 * 2; q = lambda Y: Y[:h:2, :a:2] + Y[1:h:2, :a:2] + Y[:h:2, 1:a:2] + Y[1:h:2, 1:a:2]; w2 = q(w); X2 = q(X * w[..., None]) / np.maximum(w2, 1e-6)[..., None]; B = rellena(X2, np.clip(w2, 0, 1)); Y, Z = np.mgrid[:w.shape[0], :w.shape[1]]; return X * w[..., None] + toma(B, (Z - .5) / 2, (Y - .5) / 2) * (1 - w[..., None])
ZONAS = [(214, 480, 500, 580, 11), (212, 452, 552, 650, 9), (452, 562, 650, 868, 22), (414, 610, 868, 1016, 12)]      # rasgos en la imagen de la cara: ceja, ojo, nariz y boca
def pinta(L, V, F, cab, molde, cara, foto, origen, k, piel, sale, nariz=()):
    N, sob, (pv, pf) = rostro.moldea(V, F, cab, **molde); ar = BVHTree.FromPolygons([Vector(p) for p in np.vstack([N, pv])], [tuple(f) for f, s in zip(F, sob) if not s] + [tuple(i + len(N) for i in f) for f in pf]); W, H = cara['lado']; w, h = W // 4, H // 4
    x = ((np.arange(w) + .5) / w * 2 - 1) * cara['x']; z = cara['z1'] - (np.arange(h) + .5) / h * (cara['z1'] - cara['z0']); Y = np.full((h, w), np.nan); M = np.zeros((h, w, 3))
    for j in range(h):
        for i in range(w):
            q = ar.ray_cast(Vector((x[i], -.40, z[j])), Vector((0, 1, 0)), .45)
            if q[0] is not None and cab[0:1].size: Y[j, i] = q[0].y; M[j, i] = q[1] if q[1].y < 0 else -q[1]
    hay = ~np.isnan(Y); Y = np.where(hay, Y, 0.); X_, Z_ = np.meshgrid(x, z); P = np.stack([X_, Y, Z_], -1); R, C = L.R['head'], L.P['head']
    def vista(P, M): Q = C + (P - L.H['head']) @ R.T; n = M @ R.T; d = L.ojo - Q; d /= np.linalg.norm(d, axis=-1, keepdims=True); return L.proyecta(Q)[..., :2], np.clip(((n * d).sum(-1) - .06) / .20, 0, 1)
    X = lee(foto); gu, gv = np.meshgrid((np.arange(W) + .5) / 4 - .5, (np.arange(H) + .5) / 4 - .5); capas = []
    for s in (1, -1):
        px, ve = vista(P * [s, 1, 1], M * [s, 1, 1]); va = difumina((dentro(piel, px[..., 0], px[..., 1]) & hay).astype(float), 2); va = paso(va, .55, .98) * ve * (1 if s > 0 else ~dentro(nariz, px[..., 0], px[..., 1])); px = np.stack([toma(px[..., i], gu, gv) for i in (0, 1)], -1); capas.append((toma(X, (px[..., 0] - origen[0]) * k, (px[..., 1] - origen[1]) * k), toma(va, gu, gv)))
    (A_, a), (B_, b) = capas; clara = lambda X, w: w * paso(X.mean(-1), .50, .62) * paso(X.min(-1), .36, .48); dif = lambda X, w: rellena(X[::8, ::8], clara(X, w)[::8, ::8]); 
    # el lado contrario se lleva a la luz de este: solo aporta el detalle
    la, lb = difumina(dif(A_, a), 12), difumina(dif(B_, b), 12); e8 = lambda Y: toma(Y, (np.arange(W)[None] - 3.5) / 8 + np.zeros((H, 1)), (np.arange(H)[:, None] - 3.5) / 8 + np.zeros((1, W))); B2 = np.clip(B_ * e8(np.clip(la / np.maximum(lb, .05), .75, 1.35)), 0, 1); b = b * (1 - a); T = (A_ * a[..., None] + B2 * b[..., None]) / np.maximum(a + b, 1e-6)[..., None]; ay = np.clip(a + b, 0, 1); base = difumina(rellena(T[::8, ::8], clara(T, ay)[::8, ::8]), 6); T = T * ay[..., None] + e8(base) * (1 - ay[..., None])
    # la piel lisa sale de los tonos limpios de la foto, igual a los dos lados; encima, solo los rasgos: ojos, cejas, nariz y labios. Así no quedan pintadas sombras ni mechones
    base = .5 * (base + base[:, ::-1]); bh, bw = base.shape[:2]; me_ = lambda a0, a1: base[int(bh * .45):int(bh * .56), int(bw * a0):int(bw * a1)].reshape(-1, 3).mean(0); tono = .5 * (me_(.33, .43) + me_(.57, .67)); U, Vv = gu * 4 + 2, gv * 4 + 2; G_ = lambda x, c, s_: np.exp(-((x - c) / s_)**2)
    caja = lambda u0, u1, v0, v1, f: paso(U, u0 - f, u0 + f) * (1 - paso(U, u1 - f, u1 + f)) * paso(Vv, v0 - f, v0 + f) * (1 - paso(Vv, v1 - f, v1 + f)); rasgos = np.maximum.reduce([caja(*q) for q in ZONAS] + [caja(W - q[1], W - q[0], *q[2:]) for q in ZONAS])
    lisa = e8(base); lejos = np.maximum.reduce([paso(np.abs(U / W * 2 - 1), .34, .72), paso(Vv / H, .54, .62), 1 - paso(Vv / H, .22, .38)])[..., None]; lisa = lisa * (1 - lejos) + tono * lejos; rubor = (.24 * sum(G_(U, c, 92) * G_(Vv, 745, 52) for c in (300, W - 300)))[..., None]; lisa = lisa * (1 - rubor) + np.array([.90, .52, .53]) * rubor; T = T * rasgos[..., None] + lisa * (1 - rasgos[..., None])
    T = np.clip(T * 1.035, 0, 1); tono = tono * 1.035
    s = bpy.data.images.new('piel_calcada', W, H, alpha=False); s.pixels = np.dstack([T, np.ones(T.shape[:2])])[::-1].astype(np.float32).ravel(); s.filepath_raw = sale; s.file_format = 'PNG'; s.save(); bpy.data.images.remove(s); return tuple(float(v) for v in np.where(tono > .04045, ((tono + .055) / 1.055)**2.4, tono / 12.92))
