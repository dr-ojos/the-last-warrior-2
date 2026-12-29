"""Orfebrería para las armaduras: planchas con ribete, cenefas de roleos, volutas, rosetas, púas y remaches.

Cada adorno se traza a medida de su plancha, en metros, y hereda su altura y sus pesos: nada queda cortado por el borde
ni se separa al moverse. Lo usa armadura_rai.py.
"""
from armadura_patrones import *

simetrica = lambda m: m + [(-x, y) for x, y in m[::-1] if abs(x) > 1e-9]
es = lambda l, q: [(l * x, y) for x, y in q]
class Pano(Campo):
    """cualquier superficie abierta f(a, b) -> puntos, para poner planchas encima. `fuera`: hacia dónde mira"""
    def __init__(s, parte, f, fuera, ra=(0, 1), rb=(0, 1), na=70, nb=50): s.parte = parte; a, b = np.linspace(*ra, na), np.linspace(*rb, nb); X, Y = np.meshgrid(a, b); P = f(X, Y); s._guarda(a, b, P, False, np.broadcast_to(A(fuera(P) if callable(fuera) else fuera), P.shape))
def capa(c, f):
    """el mismo patrón con más cuerpo: f(a, b) son metros hacia fuera"""
    n = object.__new__(Campo); n.parte = c.parte; X, Y = np.meshgrid(c.a, c.b); n._guarda(c.a, c.b, c.P + c.N * np.broadcast_to(f(X, Y), X.shape)[..., None], c.vuelta, c.N); return n
def marco_en(P, N, arriba=ARRIBA): N = uni(N); y = uni(A(arriba) - N * np.dot(arriba, N)); M = np.eye(4); M[:3, 0] = np.cross(y, N); M[:3, 1] = y; M[:3, 2] = N; M[:3, 3] = P; return M
def funda(campo, b0, b1, h, ns, nt, mat, pesos='cuerpo', parte=None): O.lienzo(lambda s, t: campo.punto(180 - 360 * s, b0 + (b1 - b0) * t, h(s, t) if callable(h) else h), ns, nt, .003, mat, pesos, parte, cerrado=True)
def repesa(desde, pesos):
    """vuelve a pesar piezas ya puestas según la altura de cada punto"""
    for q in O.piezas[desde:]: q['W'] = pesos(q['V'])
def suave(q, n=8, cerrado=False):
    """línea o contorno curvo que pasa por los puntos; un tercer valor marca las esquinas vivas"""
    P = A([p[:2] for p in q]); viva = [len(p) > 2 for p in q]; m = len(P); r = []
    for i in range(m if cerrado else m - 1):
        a, b, j = P[i], P[(i + 1) % m], (i + 1) % m; L = np.linalg.norm(b - a)
        def T(k):
            if viva[k] or (not cerrado and k in (0, m - 1)): return b - a
            return uni(P[(k + 1) % m] - P[k - 1]) * L
        ta, tb = T(i), T(j); t = np.linspace(0, 1, n, endpoint=False)[:, None]; r.append((2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * ta + (-2 * t**3 + 3 * t**2) * b + (t**3 - t**2) * tb)
    return np.concatenate(r + ([] if cerrado else [P[-1:]]))
class Chapa:
    """una plancha ya puesta: dónde está su cara de arriba y a qué huesos sigue"""
    def __init__(s, c, H, p): s.c, s.H, s.p = c, H, p; s.pesos = lambda V: np.repeat(p['W'][:1], len(V), 0)
    def tubo(s, q, r, mat=PORCELANA, d=.0, n=6, ry=None):
        q = A(q); return O.tubo(s.c.punto(q[:, 0], q[:, 1], s.H(q) + d), r, n, mat, s.pesos, s.c.parte, ry=ry)
def chapa(c, pts, base=.004, alto=.005, ribete=.0024, oro=PORCELANA, relieve=None, onda=None, abomba=0., pesos=None, **k):
    """plancha maciza con ribete redondo de metal en todo el borde"""
    k = {**dict(mat=PLACA, bisel=.0018, redondo=.004, celda=.012, dorso=False), **k}; k['celda'] *= 1.25; p = O.placa(c, pts, base, alto, abomba=abomba, relieve=relieve, onda=onda, pesos=pesos, **k)
    H = lambda q: base + alto + abomba + (relieve(A(q)) if relieve else 0) + (onda(A(q)) if onda else 0); r = Chapa(c, H, p)
    if (pesos or O.peso) == 'cuerpo': r.pesos = 'cuerpo'
    if ribete:
        q = A(pts); ctr = q.mean(0); e = c.escala(ctr); m = (q - ctr) * e; m = m if area(m) > 0 else m[::-1]; b = paralela(reparte(redondea(m, k['redondo']), k['celda'] * .9), ribete * .45); b = np.vstack([b, b[:2]]) / e + ctr
        O.tubo(c.punto(b[:, 0], b[:, 1], base + alto * .62 + (onda(b) if onda else 0)), ribete, 6, oro, r.pesos, c.parte, tapas=False)
    return r
def voluta(ch, c, R, g0, vira, vueltas=1.6, r=.0016, d=.0010, mat=PORCELANA, n=22, hojas=0, plano=None):
    """roleo que nace en el ángulo g0 (grados) a distancia R de c y se enrosca hacia dentro; `hojas`: brotes que salen de él"""
    e = ch.c.escala(c) if plano is None else plano; t = np.linspace(0, 1, n); a = np.radians(g0) + vira * vueltas * math.tau * t; q = R * ((1 - t)**.80 * .88 + .12); P = A(c) + np.stack([q * np.cos(a), q * np.sin(a)], 1) / e
    ch.tubo(P, [r * .75, r * 1.05, r, r * .8], mat, d, 5); cuentas(ch, P[-1:], r * 1.55, mat, d * .5, 7)
    for k in range(hojas):
        i = int(n * (.10 + .20 * k)); a0 = a[i]; u = np.linspace(0, 1, 6); f = a0 + vira * u * .85; w = q[i] * (1 + .55 * u**.8); ch.tubo(A(c) + np.stack([w * np.cos(f), w * np.sin(f)], 1) / e, [r * .5, r * 1.05, r * .15], mat, d, 4)
def zarcillo(ch, p, a0, R, mano_, r, vueltas=1.5, hojas=3, d=.0010, mat=PORCELANA, plano=None, n=24, m=5):
    """rama que sale de un tallo con su misma dirección (a0, radianes) y se va cerrando en roleo; echa hojas por fuera. `p` y el patrón, en sus unidades"""
    e = A(ch.c.escala(p) if plano is None else plano); x, y = A(p) * e; a = a0; P, D, W_ = [(x, y)], [a], []
    for i in range(n): t = i / n; ra = R * (1 - .86 * t**.85); g = vueltas * math.tau / n * (.72 + .5 * t); a += mano_ * g; x += math.cos(a) * ra * g; y += math.sin(a) * ra * g; P.append((x, y)); D.append(a); W_.append(ra)
    P = A(P); ch.tubo(P / e, [r * .95, r * 1.05, r * .95, r * .75, r * .60], mat, d, m, [k * .72 for k in (r * .95, r * 1.05, r * .95, r * .75, r * .60)]); cuentas(ch, P[-1:] / e, max(r * 1.5, R * .13), mat, d * .6, 8)
    def hoja(q, b, largo, gira, w): u = np.linspace(0, 1, 5); f = b + gira * u * 1.1; z = q + np.r_[[[0, 0]], np.cumsum(np.stack([np.cos(f), np.sin(f)], 1)[1:] * largo / 4, 0)]; ch.tubo(z / e, [w * .75, w * 1.1, w * .7, w * .1], mat, d * .8, 4)
    for i, k in list(zip((2, 6, 10, 14), (1., .9, .75, .6)))[:hojas]: hoja(P[i], D[i] - mano_ * .55, W_[i] * .95 * k, -mano_ * .9, r * .85)
    if hojas > 1: hoja(P[5], D[5] + mano_ * .8, W_[5] * .5, mano_ * .6, r * .65)
def ramaje(ch, tallo, ramas, r, espejo=1, d=.0010, mat=PORCELANA, plano=None, puntas=0):
    """tallo con sus ramas: (parte del tallo, radio, mano, grosor, vueltas, hojas)"""
    e = A(ch.c.escala(tallo[len(tallo) // 2]) if plano is None else plano); m = A(tallo) * e; ch.tubo(tallo, [r * .8, r * 1.15, r * 1.1, r * .9], mat, d, 6, [r * .6, r * .85, r * .8, r * .65]); T = np.gradient(m, axis=0)
    for f, R, mano_, w, v, h in ramas: i = min(int(f * (len(m) - 1)), len(m) - 1); a = math.atan2(T[i][1], T[i][0]); zarcillo(ch, A(tallo)[i], a - mano_ * espejo * .35, R, mano_ * espejo, r * w, v, h, d, mat, e)
def cuentas(ch, q, r, mat=PORCELANA, d=0., n=6):
    """medias bolas: remaches y perlas"""
    q = A(q); P, N = ch.c.punto(q[:, 0], q[:, 1], ch.H(q) + d), ch.c.normal(q[:, 0], q[:, 1]); return bolas(P, N, r, mat, ch.pesos, ch.c.parte, n)
def bolas(P, N, r, mat, pesos=None, parte=None, n=8):
    P, N = A(P), uni(N); X = uni(np.cross(N, uni(A([.31, .17, .93])))); Y = np.cross(N, X); g = np.arange(n) / n * math.tau; V, F = [], []
    for i in range(len(P)):
        k = i * (2 * n + 1); c = X[i] * np.cos(g)[:, None] + Y[i] * np.sin(g)[:, None]; V.append(np.concatenate([P[i] + c * r, P[i] + c * r * .72 + N[i] * r * .62, [P[i] + N[i] * r * .92]])); F += [(k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j) for j in range(n)] + [(k + n + j, k + n + (j + 1) % n, k + 2 * n) for j in range(n)]
    return O.pon(np.concatenate(V), F, mat, pesos, parte)
def en_linea(c, q, largo):
    """puntos a la misma distancia, en metros, a lo largo de una línea del patrón; y su medida"""
    q = A(q); t = np.linspace(0, len(q) - 1, len(q) * 16); f = np.stack([np.interp(t, np.arange(len(q)), q[:, i]) for i in (0, 1)], 1); p = c.punto(f[:, 0], f[:, 1]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; m = max(2, int(round(d[-1] / largo)) + 1); x = np.linspace(0, d[-1], m); return np.stack([np.interp(x, d, f[:, i]) for i in (0, 1)], 1), d[-1]
def cenefa(ch, linea, w, r=.0014, fondo=True, perlas=False, borde=.0017, oro=PORCELANA):
    """banda labrada a lo largo de `linea`: fondo oscuro, dos cordones y un tallo con un roleo en cada seno. Siempre cabe un número entero"""
    c = ch.c; q, L = en_linea(c, linea, .008); q = A(q); e = c.escala(q[len(q) // 2]); m = q * e; T = uni(np.gradient(m, axis=0)); N = np.stack([-T[:, 1], T[:, 0]], 1); lado = lambda k: (m + N * k) / e
    if fondo: O.placa(c, np.vstack([lado(w), lado(-w)[::-1]]), 0., .0012, bisel=.0005, redondo=.0002, celda=.010, dorso=False, mat=PINTURA, onda=lambda x: ch.H(x), pesos=ch.pesos)
    for k in (1, -1): ch.tubo(lado(k * w), borde, oro, .0010, 5)
    x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]; L = x[-1]; u = w - borde - .0006; k = max(1, int(round(L / (1.72 * u)))); p = L / k
    en = lambda X, Y: (np.stack([np.interp(X, x, m[:, i]) for i in (0, 1)], -1) + np.stack([np.interp(X, x, N[:, i]) for i in (0, 1)], -1) * A(Y)[..., None]) / e
    X = np.linspace(0, L, k * 5 + 1); ch.tubo(en(X, .80 * u * np.sin(X / p * np.pi)), r * .9, oro, .0014, 4)
    for i in range(k):
        s = 1 if i % 2 == 0 else -1; X0 = (i + .5) * p; R = min(.66 * u, .46 * p); t = np.linspace(0, 1, 11); a = np.pi + s * 1.45 * math.tau * t * 1.; ra = R * ((1 - t)**.85 * .86 + .14); ch.tubo(en(X0 + ra * np.cos(a) * 1.05, -.16 * s * u + ra * np.sin(a)), [r * .7, r, r * .85, r * .7], oro, .0014, 4); cuentas(ch, en(A([X0]), A([-.16 * s * u])), r * 1.35, oro, .0008, 5)
        v = np.linspace(0, 1, 4); ch.tubo(en(X0 + p * (.36 + .16 * v), s * u * (-.10 - .72 * v)), [r * .3, r * 1.15, r * .2], oro, .0012, 4)
    if perlas: z, _ = en_linea(c, linea, w * 1.1); cuentas(ch, z, r * 1.2, oro, .001)
def roseta(M, R, h, n, mat, pesos, parte=None, na=40, nr=5):
    """flor de pétalos redondeados"""
    a_, t = np.meshgrid(np.arange(na) / na * math.tau, np.linspace(1, 0, nr)); p = np.abs(np.cos(a_ * n / 2)); r = R * t * (.84 + .16 * p**.6); z = h * (1 - t**2.4) * (.62 + .38 * p**.7 * paso(t, 0, .3)) + h * .25 * (1 - t); V = np.stack([r * np.cos(a_), r * np.sin(a_), z], -1).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    return O.pon(V, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr - 1) for i in range(na)], mat, pesos, parte)
def broche(M, R, pesos, parte=None, claro=PORCELANA, oscuro=MECA, n=8):
    """medallón: base torneada, corona de perlas, flor y botón"""
    O.torno([(R, -.006), (R, .0030), (R * .95, .0052), (R * .86, .0052), (R * .82, .0030), (R * .2, .0030)], 28, M, claro, pesos, parte); T = M.copy(); T[:3, 3] = M[:3, 3] + M[:3, 2] * .0028; roseta(T, R * .78, R * .22, n, oscuro, pesos, parte)
    g = np.arange(16) / 16 * math.tau; P = M[:3, 3] + (np.cos(g)[:, None] * M[:3, 0] + np.sin(g)[:, None] * M[:3, 1]) * R * .905 + M[:3, 2] * .0048; bolas(P, np.repeat(M[None, :3, 2], 16, 0), R * .070, claro, pesos, parte, 5); bolas([M[:3, 3] + M[:3, 2] * (R * .22 + .0010)], [M[:3, 2]], R * .24, claro, pesos, parte, 10)
def pua(P, dir_, l, w, pesos, parte=None, mat=PORCELANA, curva_=(0, 0, 0), plano=.6, cara=(0, -1, 0)):
    """púa curva de sección ovalada, con su casquillo"""
    P, d = A(P), uni(dir_); t = np.linspace(0, 1, 7)[:, None]; q = P + d * (t * l - .006) + A(curva_) * l * t**2; O.tubo(q, [w, w * .96, w * .78, w * .48, .0004], 8, mat, pesos, parte, ry=[w * plano, w * plano * .95, w * plano * .75, w * plano * .45, .0004], arriba=cara); O.tubo([P - d * .006, P + d * .005], [w * 1.30, w * 1.16], 10, MECA if mat == PORCELANA else PORCELANA, pesos, parte, ry=[w * 1.30 * plano, w * 1.16 * plano], arriba=cara)
