"""Piezas de armadura que nacen de la piel del personaje. Lo usa armadura.py.

Cada parte del cuerpo tiene un «campo»: su superficie real, medida con rayos y extendida como un patrón de sastre.
Las placas, los surcos de luz y los remaches se dibujan en ese patrón plano y el campo los lleva a su sitio. Por eso
las mismas piezas se ajustan solas a otro cuerpo que tenga el mismo esqueleto. Metros, Z arriba y el frente hacia -Y.
"""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree

MAT = ['placa', 'mecanismo', 'cuero', 'tela', 'mimbre', 'traje', 'neon', 'neon_hoja', 'acero', 'piel', 'cuerda', 'cinta', 'porcelana', 'pelo', 'carmin', 'pintura', 'rostro']
PLACA, MECA, CUERO, TELA, MIMBRE, TRAJE, NEON, HOJA, ACERO, PIEL, CUERDA, CINTA, PORCELANA, PELO, CARMIN, PINTURA, ROSTRO = range(17)
A = lambda x: np.asarray(x, float)
def uni(v): v = A(v); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def paso(x, a, b): t = np.clip((A(x) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curva(x, puntos):
    """valor suave que pasa por los puntos [(x, y)]"""
    X, Y = A(puntos).T; x = np.clip(A(x), X[0], X[-1]); i = np.clip(np.searchsorted(X, x, 'right') - 1, 0, len(X) - 2)
    d = np.gradient(Y, X) if len(X) > 2 else np.full(2, (Y[1] - Y[0]) / (X[1] - X[0])); h = X[i + 1] - X[i]; t = (x - X[i]) / h
    return (2 * t**3 - 3 * t**2 + 1) * Y[i] + (t**3 - 2 * t**2 + t) * h * d[i] + (-2 * t**3 + 3 * t**2) * Y[i + 1] + (t**3 - t**2) * h * d[i + 1]

# ------------------------------------------------------------------ líneas y contornos planos, en metros
def area(p): x, y = p.T; return .5 * np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))
def redondea(p, r, cerrado=True, n=3):
    """cambia cada esquina por un arco"""
    p = A(p); m = len(p); s = []
    for i in range(m):
        if not cerrado and i in (0, m - 1): s.append(p[i]); continue
        a, b, c = p[i - 1], p[i], p[(i + 1) % m]; la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); d = min(r, la * .45, lc * .45)
        if d < 2e-4: s.append(b); continue
        e, f = b + (a - b) / la * d, b + (c - b) / lc * d; s += [(1 - t)**2 * e + 2 * t * (1 - t) * b + t * t * f for t in np.linspace(0, 1, n + 1)]
    return A(s)
def reparte(p, largo, cerrado=True):
    """parte los tramos largos"""
    p = A(p); s = []; m = len(p)
    for i in range(m if cerrado else m - 1):
        a, b = p[i], p[(i + 1) % m]; k = max(1, math.ceil(np.linalg.norm(b - a) / largo - .01)); s += [a + (b - a) * j / k for j in range(k)]
    if not cerrado: s.append(p[-1])
    return A(s)
def paralela(p, d, cerrado=True):
    """la misma línea desplazada `d` a su izquierda, con las esquinas en inglete"""
    p = A(p); t = np.roll(p, -1, 0) - p; t = uni(t)
    if not cerrado: t[-1] = t[-2]
    ant = np.roll(t, 1, 0)
    if not cerrado: ant[0] = t[0]
    n1, n2 = np.stack([-ant[:, 1], ant[:, 0]], 1), np.stack([-t[:, 1], t[:, 0]], 1); b = uni(n1 + n2); k = np.maximum(np.sum(b * n2, 1), .45); return p + b * (d / k)[:, None]
def lejos(q, seg):
    """distancia de cada punto al tramo más próximo de `seg` (k, 2, 2)"""
    q = A(q); r = np.full(len(q), 9.)
    for i in range(0, len(seg), 64):
        a, b = seg[i:i + 64, 0][None], seg[i:i + 64, 1][None]; ab = b - a; t = np.clip(np.sum((q[:, None] - a) * ab, -1) / np.maximum(np.sum(ab * ab, -1), 1e-14), 0, 1); r = np.minimum(r, np.linalg.norm(q[:, None] - a - ab * t[..., None], axis=-1).min(1))
    return r
def tramos(p, cerrado): q = np.stack([p, np.roll(p, -1, 0)], 1); return q if cerrado else q[:-1]
def dentro(q, p):
    x, y = q[:, 0:1], q[:, 1:2]; a, b = p, np.roll(p, -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y); dy = np.where(np.abs(b[:, 1] - a[:, 1]) < 1e-14, 1e-14, b[:, 1] - a[:, 1]); return (c & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / dy + a[:, 0])).sum(1) % 2 == 1
def circulo(c, r, n=14): t = np.arange(n) / n * math.tau; return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)

# ------------------------------------------------------------------ el cuerpo
class Cuerpo:
    """malla en reposo con sus pesos; `parte` recorta por huesos"""
    def __init__(s, V, F, W, nombres, huesos): s.V, s.F, s.W, s.nombres, s.huesos = A(V), F, W, nombres, huesos; s.manda = np.argmax(W, 1)
    def cuerpo_pesos(s, P):
        if not hasattr(s, '_todo'): s._todo = s.parte('')
        return s._todo.pesos(P)
    def parte(s, *prefijos, lado=None):
        vale = np.array([n.startswith(prefijos) and (lado is None or not n.endswith(('_l', '_r')) or n.endswith('_' + lado)) for n in s.nombres]); v = vale[s.manda]
        f = [x for x in s.F if all(v[i] for i in x)]; arbol = BVHTree.FromPolygons([Vector(p) for p in s.V], f); ids = np.flatnonzero(v); kd = KDTree(len(ids))
        for i in ids: kd.insert(Vector(s.V[i]), int(i))
        kd.balance(); return Parte(s, arbol, kd)
class Parte:
    def __init__(s, cuerpo, arbol, kd): s.cuerpo, s.arbol, s.kd = cuerpo, arbol, kd
    def pesos(s, P):
        r = np.zeros((len(P), len(s.cuerpo.nombres)))
        for i, p in enumerate(P):
            h = s.kd.find_n(Vector(p), 4); w = np.array([1 / (d + 1e-3) for _, _, d in h]); r[i] = (s.cuerpo.W[[k for _, k, _ in h]] * (w / w.sum())[:, None]).sum(0)
        return r

# ------------------------------------------------------------------ campos: patrón plano -> superficie del cuerpo
class Campo:
    """Guarda puntos y normales en una rejilla regular de (a, b)"""
    def _guarda(s, a, b, P, vuelta, fuera):
        s.a, s.b, s.P, s.vuelta = a, b, P, vuelta
        da = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if vuelta else np.gradient(P, axis=1); N = uni(np.cross(da, np.gradient(P, axis=0))); m = np.cross(da, np.gradient(P, axis=0)); s.mano = np.sign(np.sum(m * fuera, -1).mean()); s.N = N * np.sign(np.sum(N * fuera, -1, keepdims=True))
    def _toma(s, G, a, b):
        a, b = np.broadcast_arrays(A(a), A(b)); x = (a - s.a[0]) / (s.a[1] - s.a[0]); y = np.clip((b - s.b[0]) / (s.b[1] - s.b[0]), 0, len(s.b) - 1.001); n = len(s.a)
        if not s.vuelta: x = np.clip(x, 0, n - 1.001)
        i, j = np.floor(x).astype(int), np.floor(y).astype(int); r = 0
        def pes(t): return -.5 * t + t * t - .5 * t**3, 1 - 2.5 * t * t + 1.5 * t**3, .5 * t + 2 * t * t - 1.5 * t**3, -.5 * t * t + .5 * t**3
        wx, wy = pes(x - i), pes(y - j)
        for k in range(4):
            ii = (i + k - 1) % n if s.vuelta else np.clip(i + k - 1, 0, n - 1)
            for l in range(4): r = r + G[np.clip(j + l - 1, 0, len(s.b) - 1), ii] * (wx[k] * wy[l])[..., None]
        return r
    def punto(s, a, b, h=0.): return s._toma(s.P, a, b) + s.normal(a, b) * A(h)[..., None]
    def normal(s, a, b): return uni(s._toma(s.N, a, b))
    def escala(s, c):
        e, f = (s.a[1] - s.a[0]), (s.b[1] - s.b[0]); g = lambda x, y: s._toma(s.P, x, y)
        return A([np.linalg.norm(g(c[0] + e, c[1]) - g(c[0] - e, c[1])) / (2 * e), np.linalg.norm(g(c[0], c[1] + f) - g(c[0], c[1] - f)) / (2 * f)])
def _rellena(R):
    """tapa los huecos donde el rayo no encontró cuerpo"""
    falta = np.isnan(R)
    if falta.any():
        R = np.where(falta, np.nanmean(R), R)
        for _ in range(400): m = (np.roll(R, 1, 1) + np.roll(R, -1, 1) + np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]])) / 4; R = np.where(falta, m, R)
    return R
def _difumina(R, sa, sb, vuelta):
    for eje, s in ((1, sa), (0, sb)):
        if s <= 0: continue
        r = int(3 * s + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / s)**2); k /= k.sum(); R = np.moveaxis(R, eje, 0); p = np.concatenate([R[-r:], R, R[:r]]) if eje == 1 and vuelta else np.pad(R, ((r, r), (0, 0)), 'edge')
        R = np.moveaxis(sum(k[i] * p[i:i + len(R)] for i in range(2 * r + 1)), 0, eje)
    return R
class Cilindro(Campo):
    """Alrededor de un eje. a: grados desde `cero` hacia `hacia`. b: avance por el eje, en la medida de `eje` = [(b, punto)]"""
    def __init__(s, parte, eje, cero, hacia, b0, b1, tope=.2, suaviza=(8., .012), planos=None, na=144, nb=90):
        s.parte = parte; B = A([e[0] for e in eje]); C = A([e[1] for e in eje]); b = np.linspace(b0, b1, nb); a = np.arange(na) * 360 / na - 180; s.a, s.b = a, b
        def en(x): i = np.clip(np.searchsorted(B, x) - 1, 0, len(B) - 2); t = (x - B[i]) / (B[i + 1] - B[i]); return C[i] + (C[i + 1] - C[i]) * t[:, None]
        c = en(b); T = uni(en(b + 1e-3) - en(b - 1e-3)) if planos is None else np.broadcast_to(uni(planos), c.shape); cero = A(cero); X = cero if cero.ndim == 2 else np.broadcast_to(cero, c.shape)
        X = uni(X - T * np.sum(X * T, 1, keepdims=True)); Y = np.cross(T, X); Y = Y * np.sign(np.sum(Y * A(hacia), 1, keepdims=True)); t = np.radians(a); D = X[:, None] * np.cos(t)[None, :, None] + Y[:, None] * np.sin(t)[None, :, None]; R = np.full((nb, na), np.nan)
        for j in range(nb):
            for i in range(na):
                q = parte.arbol.ray_cast(Vector(c[j] + D[j, i] * tope), Vector(-D[j, i]), tope)
                if q[0] is not None: R[j, i] = tope - q[3]
        largo = np.linalg.norm(c[-1] - c[0]) / (b1 - b0); R = _difumina(_rellena(R), suaviza[0] / (360 / na), suaviza[1] / largo / (b[1] - b[0]), True); s.R, s.c, s.D = R, c, D; s._guarda(a, b, c[:, None] + D * R[..., None], True, D)
class Forma(Campo):
    """Cualquier superficie cerrada dada por fun(a, b) -> puntos, para poner placas encima. a en grados"""
    def __init__(s, parte, fun, b0, b1, dentro, na=120, nb=80): s.parte = parte; a, b = np.arange(na) * 360 / na - 180, np.linspace(b0, b1, nb); X, Y = np.meshgrid(a, b); P = fun(X, Y); s._guarda(a, b, P, True, P - dentro(Y))
class Esfera(Campo):
    """Cúpula alrededor de un centro. a y b en metros sobre la cúpula, desde el polo: a hacia `ex`, b hacia `ey`"""
    def __init__(s, parte, centro, polo, ex, medida, lado, tope=.25, suaviza=.012, n=90, minimo=0.):
        s.parte = parte; polo = uni(polo); ex = uni(A(ex) - polo * np.dot(ex, polo)); ey = np.cross(polo, ex); a = np.linspace(-lado, lado, n); X, Y = np.meshgrid(a, a); g = np.hypot(X, Y) / medida; k = np.where(g < 1e-6, 1 / medida, np.sin(g) / np.maximum(np.hypot(X, Y), 1e-9)); D = polo * np.cos(g)[..., None] + (ex * X[..., None] + ey * Y[..., None]) * k[..., None]; R = np.full((n, n), np.nan); s.ey = ey
        for j in range(n):
            for i in range(n):
                q = parte.arbol.ray_cast(Vector(A(centro) + D[j, i] * tope), Vector(-D[j, i]), tope)
                if q[0] is not None: R[j, i] = tope - q[3]
        R = np.maximum(_rellena(R), minimo); R = _difumina(R, suaviza / (a[1] - a[0]), suaviza / (a[1] - a[0]), False); s._guarda(a, a, A(centro) + D * R[..., None], False, D)

class Globo(Campo):
    """La cabeza entera vista desde su centro. a: grados desde el frente hacia la derecha del personaje. b: grados desde la coronilla"""
    def __init__(s, parte, centro, b0=3., b1=120., tope=.25, suaviza=(8., 7.), na=120, nb=80):
        s.parte = parte; a, b = np.arange(na) * 360 / na - 180, np.linspace(b0, b1, nb); X, Y = np.radians(np.meshgrid(a, b)); D = np.stack([-np.sin(X) * np.sin(Y), -np.cos(X) * np.sin(Y), np.cos(Y)], -1); R = np.full((nb, na), np.nan)
        for j in range(nb):
            for i in range(na):
                q = parte.arbol.ray_cast(Vector(A(centro) + D[j, i] * tope), Vector(-D[j, i]), tope)
                if q[0] is not None: R[j, i] = tope - q[3]
        R = _difumina(_rellena(R), suaviza[0] / (360 / na), suaviza[1] / (b[1] - b[0]), True); s._guarda(a, b, A(centro) + D * R[..., None], True, D)

# ------------------------------------------------------------------ montaje
class Obra:
    """Lista de piezas. `grupo` es el objeto final; `pesos`: un hueso, {hueso: peso}, 'rigido' (media de la piel que cubre) o 'cuerpo' (como la piel)"""
    def __init__(s, cuerpo): s.cuerpo = cuerpo; s.piezas = []; s.grupo = 'peto'; s.peso = 'rigido'; s.parte = None; s.canto = .85      # caída del bisel: más de 1 da un filo vivo
    def pon(s, V, F, mat, pesos=None, parte=None, grupo=None):
        V = A(V); pesos = s.peso if pesos is None else pesos; parte = parte or s.parte; n = s.cuerpo.nombres; W = np.zeros((len(V), len(n)))
        if callable(pesos): pesos = pesos(V)
        if isinstance(pesos, str) and pesos in ('rigido', 'cuerpo'):
            m = V if pesos == 'cuerpo' else V[::max(1, len(V) // 60)]; W0 = parte.pesos(m); W[:] = W0 if pesos == 'cuerpo' else W0.mean(0)
        elif isinstance(pesos, str): W[:, n.index(pesos)] = 1
        elif isinstance(pesos, dict):
            for k, w in pesos.items(): W[:, n.index(k)] = w
        else: W = A(pesos)
        orden = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, orden, 0, 1); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
        s.piezas.append(dict(V=V, F=[tuple(int(i) for i in f) for f in F], M=[mat] * len(F) if np.isscalar(mat) else list(mat), W=W, G=grupo or s.grupo)); return s.piezas[-1]
    def espejo(s, desde, hasta=None):
        """copia al lado izquierdo las piezas puestas desde ese número"""
        n = s.cuerpo.nombres; cambia = [n.index(x[:-2] + {'_l': '_r', '_r': '_l'}[x[-2:]]) if x.endswith(('_l', '_r')) else i for i, x in enumerate(n)]
        for p in s.piezas[desde:hasta]: g = p['G']; s.piezas.append(dict(V=p['V'] * [-1, 1, 1], F=[f[::-1] for f in p['F']], M=list(p['M']), W=p['W'][:, cambia], G=g[:-2] + '_l' if g.endswith('_r') else g, **({'at': {'brillo': p['at']['brillo']}} if 'brillo' in p.get('at', ()) else {})))

    # --- placa maciza con bisel, surcos de luz, aros y puntos
    def placa(s, c, pts, base=.004, alto=.005, bisel=.0022, redondo=.005, celda=.015, mat=PLACA, luz=(), aros=(), puntos=(), surcos=(), cajas=(), guias=(), ancho=.0034, pesos=None, dorso=False, abomba=0., relieve=None, color=NEON, onda=None):
        pts = A(pts); ctr = pts.mean(0); e = c.escala(ctr); m = lambda q: (A(q) - ctr) * e; nat = lambda q: q / e + ctr
        P = m(pts); P = P if area(P) > 0 else P[::-1]; borde = reparte(redondea(P, redondo), celda); alma = paralela(borde, bisel); lazos = [borde, alma]; canales = []
        for L in list(luz): canales.append((redondea(m(L), .006, False, 2), ancho, .0011, True, False))
        for L in list(surcos): canales.append((redondea(m(L), .004, False, 2), .0012, .0016, False, False))
        for L in list(cajas): canales.append((redondea(m(L), .006, True, 2), ancho, .0011, True, True))
        for x, y, r in aros: canales.append((circulo(m((x, y)), r, 14 if r < .012 else 22), min(ancho, r * .5), .0011, True, True))
        seg = [tramos(q, True) for q in lazos]; cual = []; hondos = []
        for q, w, d, brilla, cierra in canales:
            q = reparte(q, celda, cierra); tr = tramos(q, cierra); cual.append((tr, w, d))
            for k in (w / 2, w / 2 + .0011):
                ls = [paralela(q, k, True), paralela(q, -k, True)] if cierra else [np.concatenate([paralela(q, k, False), paralela(q, -k, False)[::-1]])]
                hondos += ls
        seg += [tramos(h, True) for h in hondos] + [tramos(reparte(m(L), celda, False), False) for L in guias]; T = np.concatenate(seg)
        lo, hi = borde.min(0), borde.max(0); gx, gy = np.meshgrid(np.arange(lo[0], hi[0], celda), np.arange(lo[1], hi[1], celda * .866)); gx = gx + (np.arange(gx.shape[0]) % 2)[:, None] * celda / 2; g = np.stack([gx.ravel(), gy.ravel()], 1)
        g = g[dentro(g, alma)]; g = g[lejos(g, T) > celda * .45] if len(g) else g
        Q, E = [], []
        for h in lazos + hondos: b = sum(map(len, Q)); Q.append(h); E += [(b + i, b + (i + 1) % len(h)) for i in range(len(h))]
        for L in guias: h = reparte(m(L), celda, False); b = sum(map(len, Q)); Q.append(h); E += [(b + i, b + i + 1) for i in range(len(h) - 1)]
        Q.append(g); Q = np.concatenate(Q); q2, _, tri, *_ = delaunay_2d_cdt([Vector(q) for q in Q], E, [], 0, 1e-6); q2 = A([v[:] for v in q2]); tri = A([t for t in tri]).astype(int); cen = q2[tri].mean(1); tri = tri[dentro(cen, borde)]
        x = q2[tri]; ar = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); tri = tri[np.abs(ar) > 1e-10]; ar = ar[np.abs(ar) > 1e-10]; tri = np.where((ar < 0)[:, None], tri[:, ::-1], tri)
        def cima(q):
            d = lejos(q, seg[0]); h = base + alto - bisel * s.canto * (1 - np.clip(d / bisel, 0, 1)) + abomba * (1 - np.exp(-d / .018))
            if relieve: h = h + relieve(nat(q)) * paso(d, 0, .01)
            return h + (onda(nat(q)) if onda else 0)
        h = cima(q2)
        for tr, w, d in cual: h -= d * (1 - np.clip((lejos(q2, tr) - w / 2) / .0011, 0, 1)) * paso(lejos(q2, seg[0]), 0, .003)
        n = nat(q2); V = [c.punto(n[:, 0], n[:, 1], h)]; F = [tuple(t) for t in tri]; k = len(q2)
        cola = onda(nat(borde)) if onda else 0; anillos = [(borde, base + alto - bisel * s.canto + cola), (borde, base + cola)] + ([] if dorso else [(paralela(borde, .005), base + .0008 + cola)])
        for r, hh in anillos: z = nat(r); V.append(c.punto(z[:, 0], z[:, 1], np.broadcast_to(A(hh), len(r))))
        nb = len(borde)
        for j in range(len(anillos) - 1): F += [(k + (j + 1) * nb + i, k + (j + 1) * nb + (i + 1) % nb, k + j * nb + (i + 1) % nb, k + j * nb + i) for i in range(nb)]
        if dorso: b = k + len(anillos) * nb; V.append(c.punto(n[:, 0], n[:, 1], base + (onda(n) if onda else 0))); F += [(b + t[2], b + t[1], b + t[0]) for t in tri]
        p = s.pon(np.concatenate(V), _gira(F, c.mano), mat, pesos, c.parte); W = p['W'][:1]
        pw = np.broadcast_to(W, (1, W.shape[1])) if pesos != 'cuerpo' else None
        for q, w, d, brilla, cierra in canales:
            if brilla: s._tira(c, nat, reparte(q, celda, cierra), w, cima, -d, cierra, color, pw)
        for x, y, r in puntos: s._boton(c, nat, m((x, y)), r, cima, color, pw)
        return p
    def _pw(s, V, pw, parte): return np.repeat(pw, len(V), 0) if pw is not None else parte.pesos(V)
    def _tira(s, c, nat, q, w, cima, d, cierra, mat, pw):
        r = []
        for k, h in ((w / 2, d), (w * .30, d + .0013), (-w * .30, d + .0013), (-w / 2, d)): z = paralela(q, k, cierra); n = nat(z); r.append(c.punto(n[:, 0], n[:, 1], cima(z) + h))
        n = len(q); V = np.concatenate(r); m = n if cierra else n - 1; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(3) for i in range(m)]
        if not cierra: F += [(0, n, 2 * n, 3 * n), (4 * n - 1, 3 * n - 1, 2 * n - 1, n - 1)]
        s.pon(V, _gira(F, c.mano), mat, s._pw(V, pw, c.parte), c.parte)
    def _boton(s, c, nat, p, r, cima, mat, pw):
        aro = [(r * 1.55, .0), (r * 1.45, .0018), (r * 1.05, .0018), (r * 1.0, .0008)]; h0 = float(cima(p[None])[0]); n = 10
        def anillo(k, h): z = nat(circulo(p, k, n)); return c.punto(z[:, 0], z[:, 1], np.full(n, h0 + h))
        V = np.concatenate([anillo(*a) for a in aro]); F = _gira([(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)], c.mano); s.pon(V, F, MECA, s._pw(V, pw, c.parte), c.parte)
        z = nat(p); V = np.concatenate([anillo(r, .0008), anillo(r * .7, .0020), c.punto(z[:1], z[1:], np.full(1, h0 + .0024))]); F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]; s.pon(V, _gira(F, c.mano), mat, s._pw(V, pw, c.parte), c.parte)
    def luz(s, c, pts, h, ancho=.0034, cerrado=False, pesos=None, mat=NEON, celda=.012, redondo=.006):
        """línea de luz suelta, sin surco"""
        pts = A(pts); ctr = pts.mean(0); e = c.escala(ctr); m = (pts - ctr) * e; nat = lambda q: q / e + ctr; q = reparte(redondea(m, redondo, cerrado, 2), celda, cerrado)
        pw = None if pesos == 'cuerpo' else s._peso_fijo(c.punto(pts[:, 0], pts[:, 1]), pesos, c.parte); s._tira(c, nat, q, ancho, lambda z: np.full(len(z), h), 0, cerrado, mat, pw)
    def _peso_fijo(s, P, pesos, parte):
        n = s.cuerpo.nombres; W = np.zeros((1, len(n))); pesos = pesos or s.peso
        if pesos in ('rigido', 'cuerpo'): return parte.pesos(P).mean(0, keepdims=True)
        for k, w in ({pesos: 1.} if isinstance(pesos, str) else pesos).items(): W[0, n.index(k)] = w
        return W

    # --- formas libres
    def tubo(s, pts, r, n=8, mat=MECA, pesos=None, parte=None, tapas=True, ry=None, arriba=(0, 0, 1), suave=0):
        """tubo por una línea en el espacio; `r` puede cambiar a lo largo"""
        p = A(pts)
        if suave: t = np.linspace(0, len(p) - 1, suave); p = np.stack([curva(t, list(enumerate(p[:, i]))) for i in range(3)], 1)
        t = uni(np.gradient(p, axis=0)); u = A(arriba); r = np.broadcast_to(A(r) if np.ndim(r) == 0 else np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r), len(p)); ry = r if ry is None else np.broadcast_to(A(ry) if np.ndim(ry) == 0 else np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(ry)), ry), len(p)); V = []
        for i in range(len(p)):
            x = np.cross(t[i], u); x = np.cross(t[i], (1, .1, 0)) if np.linalg.norm(x) < 1e-3 else x; x = uni(x); u = uni(np.cross(x, t[i])); g = np.arange(n) / n * math.tau; V.append(p[i] + x * (r[i] * np.cos(g))[:, None] + u * (ry[i] * np.sin(g))[:, None])
        V = np.concatenate(V); m = len(p); F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m - 1) for i in range(n)]
        if tapas: F += [tuple(range(n)), tuple((m - 1) * n + i for i in range(n))[::-1]]
        return s.pon(V, F, mat, pesos, parte)
    def torno(s, perfil, n, marco, mat, pesos=None, parte=None):
        """perfil [(radio, altura)] girado alrededor del eje Z de `marco` (4x4)"""
        t = np.arange(n) / n * math.tau; M = A(marco); V = np.concatenate([np.stack([r * np.cos(t), r * np.sin(t), np.full(n, z)], 1) for r, z in perfil]) @ M[:3, :3].T + M[:3, 3]; m = len(perfil); return s.pon(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)], mat, pesos, parte)
    def lienzo(s, fun, ns, nt, grueso, mat=TELA, pesos=None, parte=None, cerrado=False):
        """tela con dos caras. fun(s, t) -> puntos; s a lo ancho y t hacia abajo, de 0 a 1"""
        a, b = np.linspace(0, 1, ns), np.linspace(0, 1, nt); S, T = np.meshgrid(a, b); P = fun(S, T); dx = np.gradient(P, axis=1)
        if cerrado: dx[:, 0] = dx[:, -1] = P[:, 1] - P[:, -2]
        N = uni(np.cross(dx, np.gradient(P, axis=0))); V = np.concatenate([(P + N * grueso / 2).reshape(-1, 3), (P - N * grueso / 2).reshape(-1, 3)]); k = ns * nt; F = []
        for j in range(nt - 1):
            for i in range(ns - 1): q = (j * ns + i, j * ns + i + 1, (j + 1) * ns + i + 1, (j + 1) * ns + i); F += [q, tuple(k + x for x in q)[::-1]]
        lado = [list(range(ns)), [(nt - 1) * ns + i for i in range(ns)][::-1]] + ([] if cerrado else [[j * ns + ns - 1 for j in range(nt)], [j * ns for j in range(nt)][::-1]])
        for L in lado: F += [(k + L[i], k + L[i + 1], L[i + 1], L[i]) for i in range(len(L) - 1)]
        return s.pon(V, F, mat, pesos, parte)
    def laminas(s, sup, filas, cols, alto, ancho=None, mat=CUERO, pesos=None, parte=None, cordon=TELA, grueso=.0042, solape=.22, azar=None, punta=0.):
        """Kozane: filas de láminas atadas que se montan una sobre otra. sup(s, t, h) -> puntos sobre la superficie, con s y t de 0 a 1"""
        z = A([.5]); o = sup(z, z, 0.)[0]; mano = np.sign(np.dot(np.cross(sup(z + .02, z, 0.)[0] - o, sup(z, z + .02, 0.)[0] - o), sup(z, z, .01)[0] - o))
        for f in range(filas):
            for k in range(cols):
                t0, t1 = f / filas - (.0 if f == 0 else solape / filas), (f + 1) / filas; s0, s1 = (k + .035) / cols, (k + .965) / cols; ex = 0 if azar is None else azar.uniform(-.25, .5) * punta / filas; t1 += ex
                x = A([.0, .16, .84, 1., 1., .86, .5, .14, .0]); y = A([.06, 0, 0, .06, .92, 1., 1. + punta * .35, 1., .92]); S, T = s0 + (s1 - s0) * x, t0 + (t1 - t0) * y; cs, ct = S.mean(), T.mean(); n = len(x); sube = lambda T: .0035 + .0050 * np.clip((T - t0) / (t1 - t0), 0, 1.2) + .0006 * f
                r = [sup(S, T, sube(T) - grueso * .5), sup(S, T, sube(T) + grueso * .2), sup(cs + (S - cs) * .86, ct + (T - ct) * .91, sube(T) + grueso * .5)]; V = np.concatenate(r + [sup(A([cs]), A([ct]), sube(A([ct])) + grueso * .72)]); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; s.pon(V, _gira(F, mano), mat, pesos, parte)
                if cordon is not None:
                    for q in (.30, .70):
                        S = A([-1, 1, 1, -1]) * .055 * (s1 - s0) + s0 + (s1 - s0) * q; V = np.concatenate([sup(S, np.full(4, t0 + (t1 - t0) * y0), sube(A([t0 + (t1 - t0) * y0] * 4)) + grueso * A([.5, .5, 1.1, 1.1]) * m) for y0, m in ((.34, .6), (.42, 1.05), (.58, 1.05), (.66, .6))]); F = [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i) for j in range(3) for i in range(4)]; s.pon(V, _gira(F, -mano), cordon, pesos, parte)
def _gira(F, mano): return F if mano > 0 else [f[::-1] for f in F]
