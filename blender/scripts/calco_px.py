"""Modela sobre los píxeles de una lámina: cada pieza se traza donde se ve en el dibujo, se le da fondo en metros y se devuelve a la postura de reposo.

Con esto una pieza rígida (casco, hombrera, martillo) cae en su sitio al milímetro sin tantear. Se apoya en calco_lamina.Lamina, que ya sabe la cámara y la postura.
  huso   cuerpo entre dos bordes (izquierdo y derecho) con la sección que se pida: cuernos, brazales, yelmo, pinchos
  chapa  polígono apoyado sobre lo ya modelado, o a un fondo dado
  tela   igual que chapa, pero los pesos se reparten entre cadera y muslos
Fondo: «y» del mundo posado, en metros; más negativo, más cerca de la cámara.
"""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
A = np.asarray
uni = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def curva(pts, n, viva=False):
    """n puntos a lo largo de una línea; `viva` conserva las esquinas"""
    p = A(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; d /= max(d[-1], 1e-9); t = np.linspace(0, 1, n)
    if viva or len(p) < 3: return np.stack([np.interp(t, d, p[:, k]) for k in range(p.shape[1])], 1)
    m = np.zeros_like(p); h = np.diff(d); s = np.diff(p, axis=0) / np.maximum(h, 1e-9)[:, None]; m[1:-1] = (s[:-1] * h[1:, None] + s[1:] * h[:-1, None]) / (h[1:] + h[:-1])[:, None]; m[0], m[-1] = s[0], s[-1]
    i = np.clip(np.searchsorted(d, t, 'right') - 1, 0, len(p) - 2); u = ((t - d[i]) / np.maximum(h[i], 1e-9))[:, None]; H_ = h[i][:, None]
    return p[i] * (2 * u**3 - 3 * u**2 + 1) + m[i] * H_ * (u**3 - 2 * u**2 + u) + p[i + 1] * (3 * u**2 - 2 * u**3) + m[i + 1] * H_ * (u**3 - u**2)
def dentro(q, pol):
    q, pol = A(q, float), A(pol, float); r = np.zeros(len(q), bool)
    for (x0, y0), (x1, y1) in zip(pol, np.roll(pol, -1, 0)):
        if y0 != y1: r ^= ((q[:, 1] >= min(y0, y1)) & (q[:, 1] < max(y0, y1))) & (q[:, 0] < x0 + (q[:, 1] - y0) * (x1 - x0) / (y1 - y0))
    return r
def lejos(q, linea, cierra=True):
    """distancia de cada punto a una línea"""
    q, p = A(q, float), A(linea, float); a, b = (p, np.roll(p, -1, 0)) if cierra else (p[:-1], p[1:]); r = np.full(len(q), 1e9)
    for u, v in zip(a, b): e = v - u; t = np.clip(((q - u) @ e) / max(e @ e, 1e-9), 0, 1); r = np.minimum(r, np.linalg.norm(q - u - t[:, None] * e, axis=1))
    return r

class Px:
    def __init__(s, L, O): s.L, s.O, s.mundo = L, O, {}; s.metro = lambda y=0.: s.L.f / (s.L.D + y)      # píxeles por metro a ese fondo
    def punto(s, q, y):
        """píxel y fondo -> punto del mundo posado"""
        q = A(q, float); d = s.L.rayo(q); return s.L.ojo + d * ((A(y, float) - s.L.ojo[1]) / d[..., 1])[..., None]
    def reposo(s, P, hueso): return s.L.H[hueso] + (P - s.L.P[hueso]) @ s.L.R[hueso]
    def mezcla(s, P, W, nombres):
        """deshace la postura cuando mandan varios huesos"""
        M, t = np.zeros((len(P), 3, 3)), np.zeros((len(P), 3))
        for j, n in enumerate(nombres):
            k = W[:, j]
            if k.any(): M += k[:, None, None] * s.L.R[n]; t += k[:, None] * (s.L.P[n] - s.L.R[n] @ s.L.H[n])
        return np.linalg.solve(M, (P - t)[..., None])[..., 0]
    def pon(s, P, F, mat, hueso, grupo=None, nombre=None, atributos=None, clase=None):
        """`hueso`: uno, o los pesos de cada punto"""
        O, W = s.O, None
        if hueso == 'arma': return s.arma(P, F, mat, grupo, nombre)
        if isinstance(hueso, dict): W = np.zeros((len(P), len(O.cuerpo.nombres))); [W.__setitem__((slice(None), O.cuerpo.nombres.index(k)), v) for k, v in hueso.items()]
        elif not isinstance(hueso, str): W = hueso(P) if callable(hueso) else hueso
        R = s.reposo(P, hueso) if W is None else s.mezcla(P, W, O.cuerpo.nombres); p = O.pon(R, F, mat, hueso if W is None else W, grupo=grupo)
        if atributos: p['at'] = atributos
        s.cuenta = getattr(s, 'cuenta', 100) + 1; p.setdefault('at', {})['clase'] = np.full(len(P), float(clase or s.cuenta))      # quién es: la cara oculta de una pieza toma el color de su propia cara vista
        T = [t for f in F for t in ((f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1))]; s.mundo.setdefault(nombre or grupo or O.grupo, []).append((P, T)); return p
    def arma(s, P, F, mat, grupo=None, nombre=None):
        """lo que se empuña: `s.K` es su obra y `s.marco` = (ejes en filas, centro del puño) su sitio en la lámina"""
        M, o = s.marco; p = s.K.pon((P - o) @ M.T, F, mat, 'hand_r', grupo='katana'); s.mundo.setdefault(nombre or 'arma', []).append((P, [t for f in F for t in ((f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1))])); p['px'] = P; return p
    def arbol(s, *cuales):
        V, T, n = [], [], 0
        for c in cuales:
            for P, t in s.mundo[c]: V += P.tolist(); T += [(a + n, b + n, d + n) for a, b, d in t]; n += len(P)
        return BVHTree.FromPolygons(V, T)
    def sobre(s, arbol, q, y0=0., reves=False):
        """fondo de la superficie que se ve en cada píxel; donde no hay, el del punto visible más cercano"""
        q = A(q, float); d = s.L.rayo(q); o = Vector(s.L.ojo); r = np.full(len(q), np.nan)
        for i in range(len(q)):
            h = arbol.ray_cast(Vector(s.L.ojo + d[i] * (s.L.D + 3)), Vector(-d[i])) if reves else arbol.ray_cast(o, Vector(d[i]))
            if h[0] is not None: r[i] = h[0][1]
        si = np.isfinite(r)
        if not si.any(): return np.full(len(q), y0)
        for i in np.flatnonzero(~si): r[i] = r[si][np.argmin(((q[si] - q[i])**2).sum(1))]
        return r
    # --- piezas
    def huso(s, hueso, izq, der, y, delante, detras=None, mat=0, n=24, m=24, a=2., b=.5, a2=None, b2=None, cresta=0., cae=None, cae2=None, viva=False, tapas=True, grupo=None, nombre=None, anillos=None, hueco=0.):
        """Cuerpo de borde a borde. `y`, `delante`, `detras`: fondo del eje y cuánto abulta por cada lado (número o lista a lo largo).
        Sección: (1 - |c|^a)^b. a=2 b=.5, redonda; a=1.2 b=1, con arista; a=6 b=.5, cajón. `cresta`: dónde cae la arista, de -1 a 1. `cae(c)`: píxeles que baja el extremo final; `cae2`, el primero"""
        I, D = curva(izq, n, viva), curva(der, n, viva); t = np.linspace(0, 1, n); lar = lambda v: np.interp(t, np.linspace(0, 1, np.size(v)), np.atleast_1d(v)); y, f = lar(y), lar(delante); g = lar(detras) if detras is not None else f
        th = np.linspace(-math.pi, math.pi, 2 * m, endpoint=False); c = np.cos(th); atras = th > 0; c_ = -c      # de -1 a 1 por delante y vuelta por detrás
        u = np.where(c_ > cresta, (c_ - cresta) / (1 - cresta), (c_ - cresta) / (1 + cresta)); per = lambda u, a, b: (1 - np.minimum(np.abs(u), 1)**a)**b; pf, pg = per(u, a, b), per(c_, a2 or a, b2 or b)
        ct, md = (I + D) / 2, (D - I) / 2; lon = uni(np.gradient(ct, axis=0)); q = ct[:, None] + md[:, None] * c_[None, :, None]
        for fu, pe in ((cae, t), (cae2, 1 - t)):
            if fu is not None: k = np.where(atras, 0, 1.) if fu is cae and hueco else 1.; q = q + (lon[-1 if fu is cae else 0] * (fu(c_) * k)[:, None])[None] * (pe**3)[:, None, None]
        Y = np.where(atras[None], y[:, None] + g[:, None] * pg[None], y[:, None] - f[:, None] * pf[None])
        if anillos is not None: Y = Y - anillos(t)[:, None] * np.where(atras, -pg, pf)[None]
        P = s.punto(q.reshape(-1, 2), Y.ravel()); k = 2 * m; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
        if tapas: F += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]
        F = s.derecha(P, F); return s.pon(P, F, mat, hueso, grupo, nombre)
    def derecha(s, P, F):
        """las caras, hacia fuera"""
        v = sum(np.dot(P[f[0]], np.cross(P[f[k]], P[f[k + 1]])) for f in F for k in range(1, len(f) - 1)); return F if v > 0 else [f[::-1] for f in F]
    def bulto(s, hueso, borde, y, alto, detras, mat=0, celda=4., crestas=(), relieve=None, canto=.004, forma=.5, grupo=None, nombre=None, lineas=(), afina=None):
        """Volumen cerrado e hinchado que respeta un contorno de píxeles: `alto` hacia la cámara y `detras` hacia el fondo, en metros. `forma`: .5, redondo; 1, en tienda de campaña"""
        b = A(borde, float); b = np.concatenate([p + (q - p) * np.arange(k)[:, None] / k for p, q in zip(b, np.roll(b, -1, 0)) for k in [max(1, int(round(np.linalg.norm(q - p) / celda)))]]); q, T = s.malla_px(b, celda, (), [curva(l[0], max(2, int(np.linalg.norm(np.diff(A(l[0], float), axis=0), axis=1).sum() / celda)), True) for l in crestas] + list(lineas)); n = len(q); d = lejos(q, b); fijo = d < 1e-3; L = np.zeros((n, n))
        for t in T:
            for i in range(3): u, v = t[i], t[(i + 1) % 3]; w = 1 / max(np.sum((q[u] - q[v])**2), .2); L[u, v] = L[v, u] = w
        G = np.diag(L.sum(1)) - L; r = np.ones(n) * 1.; G[fijo] = 0; G[fijo, fijo] = 1; r[fijo] = 0; h = np.maximum(np.linalg.solve(G + np.eye(n) * 1e-9, r), 0); h = (h / h.max())**forma; y = np.broadcast_to(y(q) if callable(y) else y, n); f = y - alto * h
        for l, al, an in crestas: f = f - al * np.clip(1 - lejos(q, l, False) / an, 0, 1) * np.clip(d / 3, 0, 1)
        if relieve is not None: f = f - relieve(q, d)
        P = np.concatenate([s.punto(q, f - canto), s.punto(q, y + detras * h + canto)]); T = [tuple(int(i) for i in (t if (q[t[1]] - q[t[0]])[0] * (q[t[2]] - q[t[0]])[1] - (q[t[1]] - q[t[0]])[1] * (q[t[2]] - q[t[0]])[0] > 0 else t[::-1])) for t in T]; F = T + [tuple(i + n for i in t[::-1]) for t in T]; ari = {(t[i], t[(i + 1) % 3]) for t in T for i in range(3)}; F += [(b_, a_, a_ + n, b_ + n) for a_, b_ in ari if (b_, a_) not in ari]; nn = np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]])
        return s.pon(P, [f_[::-1] for f_ in F] if nn[1] > 0 else F, mat, hueso, grupo, nombre)
    def aro(s, hueso, arriba, abajo, grueso=.006, mat=0, n=72, m=9, grupo=None, nombre=None, abre=0., viva=False):
        """Banda cerrada entre dos bordes: puntos (x, y en píxeles, fondo), los mismos en ambos y en el mismo orden, por delante de izquierda a derecha y vuelta por detrás"""
        def borde(p): p = A(p, float); C = s.punto(p[:, :2], p[:, 2]); k = len(C); u = np.linspace(0, k, n, endpoint=False); i = u.astype(int); f = (u - i)[:, None]; p0, p1, p2, p3 = C[(i - 1) % k], C[i], C[(i + 1) % k], C[(i + 2) % k]; return p1 + (p2 - p1) * f if viva else .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f**2 + (3 * p1 - p0 - 3 * p2 + p3) * f**3)
        U, D = borde(arriba), borde(abajo); c = (U.mean(0) + D.mean(0)) / 2; e = uni(D.mean(0) - U.mean(0)); fuera = U + D - 2 * c; fuera = uni(fuera - (fuera @ e)[:, None] * e); t = np.linspace(0, 1, m); X = np.stack([U + (D - U) * k + fuera * abre * math.sin(math.pi * k) for k in t]); Y = X - fuera[None] * grueso; P = np.concatenate([X.reshape(-1, 3), Y.reshape(-1, 3)]); N = n * m; F = []
        for i in range(m - 1):
            for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [(a, b, b + n, a + n), (N + b, N + a, N + a + n, N + b + n)]
        for j in range(n): k = (j + 1) % n; z = (m - 1) * n; F += [(k, j, N + j, N + k), (z + j, z + k, N + z + k, N + z + j)]
        return s.pon(P, s.derecha(P - c, F), mat, hueso, grupo, nombre), X
    def pincho(s, hueso, base, punta, r, y0, y1, mat=0, lados=4, giro=.6, hunde=.012, grupo=None, nombre=None, curvo=.0, chato=1.):
        """cono de caras planas: centro de la base y punta en píxeles, radio en píxeles"""
        B, T = s.punto(base, y0), s.punto(punta, y1); e = uni(T - B); u = uni(np.cross(e, [0, 1., 0]) + 1e-6); v = np.cross(e, u); R = r / s.metro(y0); th = np.arange(lados) * 2 * math.pi / lados + giro; P = []; z = (0., .35, .75) if curvo else (0.,)
        for k in z: P.append(B + (T - B) * k - e * (hunde if k == 0 else 0) + (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v * chato) * R * (1 - k)**(1 + curvo))
        P = np.concatenate(P + [T[None]]); n = len(P) - 1; F = [(i * lados + j, i * lados + (j + 1) % lados, (i + 1) * lados + (j + 1) % lados, (i + 1) * lados + j) for i in range(len(z) - 1) for j in range(lados)] + [((len(z) - 1) * lados + j, (len(z) - 1) * lados + (j + 1) % lados, n) for j in range(lados)] + [tuple(range(lados))]
        P, F = s.suelta(P, F); return s.pon(P, s.derecha(P - P.mean(0), F), mat, hueso, grupo, nombre)
    @staticmethod
    def suelta(P, F):
        """cada cara con sus propios puntos: aristas vivas sin suavizar"""
        i = [k for f in F for k in f]; n, G = 0, []
        for f in F: G.append(tuple(range(n, n + len(f)))); n += len(f)
        return P[i], G
    def remache(s, hueso, q, r, y, mat=0, grupo=None, alto=.6, m=10):
        c = s.punto(q, y); R = r / s.metro(y); P, F = [], []
        for k, (ra, h) in enumerate(((1.15, .10), (1., -.12), (.72, -.75 * alto), (.30, -alto))): th = np.arange(m) * 2 * math.pi / m; P += (c + R * np.stack([ra * np.cos(th), np.full(m, h), ra * np.sin(th)], 1)).tolist()
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(3) for j in range(m)] + [tuple(3 * m + j for j in range(m)), tuple(range(m))[::-1]]; P = A(P); return s.pon(P, s.derecha(P - c, F), mat, hueso, grupo)
    def tubo(s, hueso, q, y, r, mat=0, m=8, cierra=False, grupo=None, n=None, viva=False):
        """cordón por una línea de píxeles; `r` en metros, número o lista"""
        q = A(q, float); n = n or max(3 * len(q), 12); y = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(y)), np.atleast_1d(y)); C = s.punto(curva(np.r_[q, q[:1]] if cierra else q, n, viva), y); return s.tubo3(hueso, C[:-1] if cierra else C, r, mat, m, cierra, grupo)
    def tubo3(s, hueso, C, r, mat=0, m=8, cierra=False, grupo=None, nombre=None):
        C = A(C, float); n = len(C); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)); T = uni(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if cierra else uni(np.gradient(C, axis=0)); u = uni(np.cross(T[0], [.31, .9, .22])); P = []
        for i in range(n): u = uni(u - T[i] * (u @ T[i])); v = np.cross(T[i], u); th = np.arange(m) * 2 * math.pi / m; P += (C[i] + r[i] * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v)).tolist()
        k = n if cierra else n - 1; F = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(k) for j in range(m)] + ([] if cierra else [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]); P = A(P); return s.pon(P, F, mat, hueso, grupo, nombre)
    def cadena(s, hueso, q, y, largo, r, mat=0, grupo=None):
        """eslabones por una línea de píxeles, uno de frente y otro de canto. `largo` y `r`, en metros"""
        C = s.punto(curva(q, 120), np.interp(np.linspace(0, 1, 120), np.linspace(0, 1, np.size(y)), np.atleast_1d(y))); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = max(2, round(d[-1] / (largo * .72))); x = (np.arange(n) + .5) / n * d[-1]
        for i, z in enumerate(x):
            c = A([np.interp(z, d, C[:, k]) for k in range(3)]); e = uni(A([np.interp(z + .01, d, C[:, k]) - np.interp(z - .01, d, C[:, k]) for k in range(3)])); w = uni(np.cross(e, [0, 1., 0])); w = w if i % 2 == 0 else uni(np.cross(e, w)); th = np.linspace(0, 2 * math.pi, 14, endpoint=False); s.tubo3(hueso, c + e * (np.cos(th) * largo / 2)[:, None] + w * (np.sin(th) * largo * .31)[:, None], r, mat, 6, True, grupo)
    def malla_px(s, borde, celda, agujeros=(), lineas=()):
        """triangula un polígono de píxeles con puntos por dentro. Devuelve puntos y triángulos"""
        b = A(borde, float); b = b[np.r_[True, np.linalg.norm(np.diff(b, axis=0), axis=1) > .05]]; v, e = b.tolist(), [(i, (i + 1) % len(b)) for i in range(len(b))]
        for h in agujeros: k = len(v); v += A(h, float).tolist(); e += [(k + i, k + (i + 1) % len(h)) for i in range(len(h))]
        for l in lineas: k = len(v); v += A(l, float).tolist(); e += [(k + i, k + i + 1) for i in range(len(l) - 1)]
        (x0, y0), (x1, y1) = b.min(0), b.max(0); X, Y = np.meshgrid(np.arange(x0, x1, celda), np.arange(y0, y1, celda * .87)); X = X + (np.arange(X.shape[0]) % 2)[:, None] * celda / 2; g = np.stack([X.ravel(), Y.ravel()], 1); g = g[dentro(g, b)]
        ok = lejos(g, b) > celda * .45
        for h in agujeros: ok &= ~dentro(g, h) & (lejos(g, h) > celda * .45)
        for l in lineas: ok &= lejos(g, l, False) > celda * .45
        v += g[ok].tolist(); V, _, T, *_ = delaunay_2d_cdt([Vector(p) for p in v], e, [], 0, 1e-5); V = A([p[:] for p in V]); T = A([t for t in T]); c = V[T].mean(1); si = dentro(c, b)
        for h in agujeros: si &= ~dentro(c, h)
        return V, T[si]
    def chapa(s, hueso, borde, fondo, h=.004, grueso=.006, bisel=.6, mat=0, celda=3., agujeros=(), crestas=(), relieve=None, grupo=None, nombre=None, viva=True, n=None, canto=None, lineas=(), reves=False, clase=None):
        """Plancha con canto. `fondo`: función de los píxeles, un árbol de lo ya modelado o un número. `h`: cuánto sale hacia la cámara. `crestas`: [(línea, alto, ancho en píxeles)]"""
        b = A(borde, float) if n is None else curva(np.r_[A(borde, float), A(borde, float)[:1]], n, viva)[:-1]
        if n is None: b = np.concatenate([p + (q - p) * np.arange(k)[:, None] / k for p, q in zip(b, np.roll(b, -1, 0)) for k in [max(1, int(round(np.linalg.norm(q - p) / celda)))]])
        q, T = s.malla_px(b, celda, agujeros, [curva(l[0], max(2, int(np.linalg.norm(np.diff(A(l[0], float), axis=0), axis=1).sum() / celda)), True)[:] for l in crestas] + list(lineas)); f = s.sobre(fondo, q, reves=reves) if isinstance(fondo, BVHTree) else np.broadcast_to(fondo(q) if callable(fondo) else fondo, len(q)).astype(float); d = lejos(q, b)
        for a in agujeros: d = np.minimum(d, lejos(q, a))
        y = f - h * (1 - bisel * np.clip(1 - d / 1.6, 0, 1))
        for l, alto, an in crestas: y = y - alto * np.clip(1 - lejos(q, l, False) / an, 0, 1)
        if relieve is not None: y = y - relieve(q, d)
        if reves: y = 2 * f - y      # por la espalda todo sale hacia el otro lado
        P = np.concatenate([s.punto(q, y), s.punto(q, np.minimum(y, f + h) - grueso if reves else np.maximum(y, f - h) + grueso)]); k = len(q); T = A([t if (q[t[1]] - q[t[0]])[0] * (q[t[2]] - q[t[0]])[1] - (q[t[1]] - q[t[0]])[1] * (q[t[2]] - q[t[0]])[0] > 0 else t[::-1] for t in T]); F = [tuple(t) for t in T] + [tuple(t[::-1] + k) for t in T]; ari = {}
        for t in T:
            for i in range(3): a_, b_ = int(t[i]), int(t[(i + 1) % 3]); ari[(a_, b_)] = 1
        F += [(b_, a_, a_ + k, b_ + k) for a_, b_ in ari if (b_, a_) not in ari]; nt = len(T); M = mat if canto is None else [mat] * (2 * nt) + [canto] * (len(F) - 2 * nt)
        n_ = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]).sum(0)      # la suma de todas: una sola cara de un pliegue puede mirar al revés
        if (n_[1] > 0) != reves: F = [f_[::-1] for f_ in F]
        return s.pon(P, F, M, hueso, grupo, nombre, clase=clase)

def tine(o, L, nombres, d):
    """Como calco_lamina.tine, para lo modelado con Px. Cada punto toma el color del píxel que le toca si se ve; si es la cara de atrás de una pieza que se ve, el de su cara de delante;
    si no, el de su gemela del otro lado (`refleja`: huesos). El atributo «px» (x, y, 1) manda sobre todo: sirve para dar a un paño inventado la pintura de otro"""
    import bpy
    import calco_lamina as cl
    me = o.data; n = len(me.vertices); V, N = np.zeros(n * 3), np.zeros(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); W = np.zeros((n, len(nombres)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); esp = [nombres.index(x[:-2] + {'_l': '_r', '_r': '_l'}[x[-2:]]) if x.endswith(('_l', '_r')) else i for i, x in enumerate(nombres)]; me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); w, h = d['escala']; es = 2; cl_ = np.zeros(n); 'clase' in me.attributes and me.attributes['clase'].data.foreach_get('value', cl_)
    q = L.proyecta(L.posa(V, W, nombres)); _i, Z, _ = cl.rasteriza(q * [es, es, 1], T, w * es, h * es); quien = np.where(_i >= 0, cl_[T[np.maximum(_i, 0), 0]], -1)
    def capa(V, N, W):
        P = L.posa(V, W, nombres); m = L.posa(V + N * 1e-3, W, nombres) - P; m = uni(m); q = L.proyecta(P); v = uni(L.ojo - P); mira = (m * v).sum(1); x, y = np.clip((q[:, 0] * es).astype(int), 2, w * es - 3), np.clip((q[:, 1] * es).astype(int), 2, h * es - 3); z = np.min([Z[y + a, x + b] for a in (-2, 0, 2) for b in (-2, 0, 2)], 0); ve = q[:, 2] < z + .012; mia = np.max([quien[y + a, x + b] == cl_ for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
        return q[:, :2] / [w, h], np.where(ve, np.clip((mira - .20) / .28, 0, 1), np.clip((np.abs(mira) - .30) / .30, 0, 1) * mia * d.get('paso', .9))
    a = capa(V, N, W); b = capa(V * [-1, 1, 1], N * [-1, 1, 1], W[:, esp]); b[1][W[:, [i for i, x in enumerate(nombres) if x.startswith(d['refleja'])]].sum(1) < .6] = 0
    # el costado de una pieza rígida, que la lámina no enseña, lleva su propia pintura proyectada de lado
    P = L.posa(V, W, nombres); pq = L.proyecta(P); esc = float(np.median(np.linalg.norm(L.proyecta(P + [.1, 0, 0])[:, :2] - pq[:, :2], axis=1))) / .1; m = uni(L.posa(V + N * 1e-3, W, nombres) - P); de_lado = np.clip((np.abs(m[:, 0]) - .25) / .4, 0, 1)
    for c in np.unique(cl_):
        i = np.flatnonzero(cl_ == c); x0, y0 = pq[i, :2].min(0); x1, y1 = pq[i, :2].max(0)
        if d.get('sin_costado') or c == 0 or b[1][i].any() or y1 - y0 > 260 or min(x1 - x0, y1 - y0) < 24: continue
        an = (x1 - x0) * .56; u = (P[i, 1] - P[i, 1].mean()) * esc; u = np.abs((u + an / 2) % (2 * an) - an); b[0][i] = np.stack([(x0 + (x1 - x0) * .22 + u) / w, np.clip(pq[i, 1], y0 + 4, y1 - 4) / h], 1); b[1][i] = de_lado[i] * .9
    if 'px' in me.attributes: X = np.zeros(n * 3); me.attributes['px'].data.foreach_get('vector', X); X = X.reshape(-1, 3); k = X[:, 2] > .5; a[0][k] = X[k, :2] / [w, h]; a[1][k] = X[k, 2]; b[1][k] = 0
    if 'seco' in me.attributes: X = np.zeros(n); me.attributes['seco'].data.foreach_get('value', X); a[1][X > .5] = 0; b[1][X > .5] = 0      # lo que la lámina no debe pintar
    li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    for x, (uv, f) in (('lamina', a), ('lamina2', b)): u = me.uv_layers.new(name=x, do_init=False); u.data.foreach_set('uv', np.stack([uv[li, 0], 1 - uv[li, 1]], 1).astype(np.float32).ravel())
    fa, fb = a[1], b[1] * (1 - a[1])
    for x, v in (('vale', np.clip(fa + fb, 0, 1)), ('espejo', fb / np.maximum(fa + fb, 1e-6))): t = me.attributes.new(x, 'FLOAT', 'POINT'); t.data.foreach_set('value', v.astype(np.float32))
    im = bpy.data.images.load(d['imagen']); im.alpha_mode = 'CHANNEL_PACKED'; return im
# --- contornos sacados del propio dibujo
def contorno(M, zona, minimo=30, afina=.45):
    """bordes de una máscara dentro de un polígono: [(contorno, agujeros)], en píxeles. `M`: matriz alto x ancho de sí o no"""
    h, w = M.shape; Y, X = np.mgrid[:h, :w]; z = A(zona, float); x0, y0 = np.maximum(np.floor(z.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(z.max(0)).astype(int) + 2, [w, h]); S = np.zeros((y1 - y0 + 2, x1 - x0 + 2), bool); q = np.stack([X[y0:y1, x0:x1].ravel() + .5, Y[y0:y1, x0:x1].ravel() + .5], 1); S[1:-1, 1:-1] = dentro(q, z).reshape(y1 - y0, x1 - x0) & M[y0:y1, x0:x1]
    sig = {}
    for j, i in zip(*np.nonzero(S)):
        if not S[j - 1, i]: sig.setdefault((i, j), []).append((i + 1, j))
        if not S[j, i + 1]: sig.setdefault((i + 1, j), []).append((i + 1, j + 1))
        if not S[j + 1, i]: sig.setdefault((i + 1, j + 1), []).append((i, j + 1))
        if not S[j, i - 1]: sig.setdefault((i, j + 1), []).append((i, j))
    bordes = []
    while sig:
        a = next(iter(sig)); l = [a]; p = None
        while True:
            c = sig[l[-1]]; k = 0
            if len(c) > 1 and p is not None: k = int(np.argmax([(p[0] * (d[1] - l[-1][1]) - p[1] * (d[0] - l[-1][0])) for d in c]))
            d = c.pop(k)
            if not c: del sig[l[-1]]
            p = (d[0] - l[-1][0], d[1] - l[-1][1])
            if d == a: break
            l.append(d)
        b = A(l, float) + [x0 - 1, y0 - 1]
        for _ in range(3): b = (np.roll(b, 1, 0) + 2 * b + np.roll(b, -1, 0)) / 4      # sin escalera de píxeles
        area = .5 * np.sum(b[:, 0] * np.roll(b[:, 1], -1) - np.roll(b[:, 0], -1) * b[:, 1])
        if abs(area) >= (minimo if area > 0 else 6): bordes.append((area, simplifica(b, afina)))
    fuera = [b for a, b in bordes if a > 0]; huecos = [b for a, b in bordes if a < 0]; return [(b, [x for x in huecos if dentro(x[:1], b)[0]]) for b in fuera]
def inunda(libre, semillas=()):
    """lo que se alcanza desde el marco, o desde esas semillas, sin salir de `libre`"""
    m = np.zeros_like(libre); m[[0, -1]] = True; m[:, [0, -1]] = True; m &= libre
    for x, y in semillas: m[y - 2:y + 3, x - 2:x + 3] |= libre[y - 2:y + 3, x - 2:x + 3]
    while True:
        n = m.copy()
        for eje in (0, 1):                                      # de lado a lado de una vez, para no ir píxel a píxel
            for paso in (1, -1):
                r = np.flip(n, eje) if paso < 0 else n; l = np.flip(libre, eje) if paso < 0 else libre; i = np.arange(r.shape[eje]); i = i[:, None] if eje == 0 else i[None]; visto = np.maximum.accumulate(np.where(r, i, -1), eje); muro = np.maximum.accumulate(np.where(~l, i, -1), eje); r = l & (visto > muro) | r; n = np.flip(r, eje) if paso < 0 else r
        if n.sum() == m.sum(): return m
        m = n
def pinta(IM, figura, salida, k=2, margen=26):
    """guarda el dibujo sin fondo, ampliado y perfilado; el borde de la figura se estira hacia fuera para que no manche"""
    import bpy
    h, w = figura.shape; dentro_ = figura.copy()
    for e in (0, 1): dentro_ &= np.roll(figura, 1, e) & np.roll(figura, -1, e)
    Y, v = np.where(dentro_[..., None], IM / 255., 0), dentro_.astype(float)
    for _ in range(margen):
        s_, c = np.zeros_like(Y), np.zeros((h, w))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)): z = np.roll(v, (a, b), (0, 1)); s_ += np.roll(Y, (a, b), (0, 1)) * z[..., None]; c += z
        nuevo = (v == 0) & (c > 0); Y[nuevo] = s_[nuevo] / c[nuevo][:, None]; v[nuevo] = 1
    guarda(np.dstack([Y, v]), salida, k)
def guarda(X, salida, k=2, nitido=.7):
    import bpy
    h, w = X.shape[:2]; X = X if X.shape[2] == 4 else np.dstack([X, np.ones((h, w))]); i = bpy.data.images.new('p', w, h, alpha=True); i.pixels = X[::-1].astype(np.float32).ravel(); i.scale(w * k, h * k); Z = np.array(i.pixels[:]).reshape(h * k, w * k, 4); bpy.data.images.remove(i); B = Z[..., :3].copy()
    for e in (0, 1): B = (np.roll(B, 2, e) + 4 * np.roll(B, 1, e) + 6 * B + 4 * np.roll(B, -1, e) + np.roll(B, -2, e)) / 16
    Z[..., :3] = np.clip(Z[..., :3] * (1 + nitido) - B * nitido, 0, 1); i = bpy.data.images.new('p', w * k, h * k, alpha=True); i.pixels = Z.astype(np.float32).ravel(); i.filepath_raw = salida; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
def simplifica(b, e):
    """quita los puntos que no se apartan más de `e` píxeles"""
    n = len(b)
    if n < 8: return b
    guarda = np.zeros(n + 1, bool); c = np.r_[b, b[:1]]; j = int(np.argmax(((b - b[0])**2).sum(1))); guarda[[0, j, n]] = True; pila = [(0, j), (j, n)]
    while pila:
        i, k = pila.pop()
        if k - i < 2: continue
        d = c[k] - c[i]; l = max(np.hypot(*d), 1e-9); v = c[i + 1:k] - c[i]; r = np.abs(v[:, 0] * d[1] - v[:, 1] * d[0]) / l; m = int(np.argmax(r))
        if r[m] > e: guarda[i + 1 + m] = True; pila += [(i, i + 1 + m), (i + 1 + m, k)]
    return c[:-1][guarda[:-1]]
