"""Diseño del jefe: espadachín de máscara de zorro, kimono carbón y hakama larga, según la lámina del usuario. Sin neón: es del jugador.

La lámina lo enseña a tres cuartos por su derecha. La espalda, el brazo izquierdo y los pies son propuesta. Las dos katanas van
envainadas a la cintura, como en la lámina; la que empuña la pone el combate.
"""
from armadura_patrones import *
K = None
simetrica = lambda m: m + [(-x, y) for x, y in m[::-1] if x > 0]
vuelta = lambda s: 180 - 360 * A(s)
def filas(*r):
    """tela que pasa por varias filas; cada una lleva de s a puntos"""
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); P = np.stack([np.broadcast_to(q(s), s.shape + (3,)) for q in r]); n = len(r); x = np.clip(t * (n - 1), 0, n - 1.0001); i = np.floor(x).astype(int); u = (x - i)[..., None]
        def fila(k): return np.take_along_axis(P, np.clip(k, 0, n - 1)[None, ..., None], 0)[0]
        a, b, c, d = fila(i - 1), fila(i), fila(i + 1), fila(i + 2); return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
    return f
def mezcla_pesos(*tr):
    """pesos que cambian con la altura: [(z, {hueso: peso})] de abajo arriba"""
    Z = A([q[0] for q in tr]); M = np.zeros((len(tr), len(nombres)))
    for i, (_, d) in enumerate(tr):
        for k, w in d.items(): M[i, nombres.index(k)] = w
    return lambda V: np.stack([np.interp(zi(V[:, 2]), Z, M[:, j]) for j in range(len(nombres))], 1)
def suave(p, t):
    """curva que pasa por los puntos, sean del plano o del espacio; t de 0 a 1"""
    p = A(p); t = np.clip(A(t), 0, 1) * (len(p) - 1); return np.stack([curva(t, list(enumerate(p[:, i]))) for i in range(p.shape[1])], -1)
def trazo(c, pts, anchos, h=.0010, mat=PINTURA, pesos=None, n=26, marco=None):
    """pincelada de ancho variable (en metros) pintada sobre el campo `c`"""
    pts = A(pts); e = A([1., 1.]) if marco else c.escala(pts.mean(0)); t = np.linspace(0, 1, n); q = suave(pts * e, t); d = np.gradient(q, axis=0)
    d = uni(d); lado = np.stack([-d[:, 1], d[:, 0]], 1); w = np.interp(t, np.linspace(0, 1, len(anchos)), anchos) if np.ndim(anchos) else np.full(n, anchos)
    def f(s, t): i = np.rint(t * (n - 1)).astype(int); r = (q[i] + lado[i] * (w[i] * (s - .5))[..., None]) / e; r = marco(r).reshape(r.shape) if marco else r; return c.punto(r[..., 0], r[..., 1], h)
    return O.lienzo(f, 4, n, .0005, mat, pesos, c.parte)
def plano(c, a, b):
    """metros sobre el plano tangente en (a, b) -> coordenadas del campo: un círculo sigue redondo aunque la tela se curve"""
    o = c.punto(a, b); d = lambda q, i: (c.punto(q[:, 0] + (i == 0) * 1.5, q[:, 1] + (i == 1) * .01) - c.punto(q[:, 0] - (i == 0) * 1.5, q[:, 1] - (i == 1) * .01)) / A([3., .02])[i]
    q0 = A([[a, b]]); ex = uni(d(q0, 0)[0]); ey = d(q0, 1)[0]; ey = uni(ey - ex * (ey @ ex))
    def f(xy):
        xy = A(xy).reshape(-1, 2); q = np.repeat(q0, len(xy), 0)
        for _ in range(9):
            v = c.punto(q[:, 0], q[:, 1]) - o; e = np.stack([v @ ex, v @ ey], 1) - xy; J = np.stack([np.stack([d(q, k) @ ex, d(q, k) @ ey], 1) for k in (0, 1)], 2); q = q - np.linalg.solve(J, e[..., None])[..., 0] * .9
        return q
    return f
def emblema(c, a, b, r, h, cual, pesos=None, liso=None):
    """los dos blasones de la lámina: aro grueso y, dentro, hojas o cruz"""
    m = plano(liso or c, a, b); g = np.linspace(0, math.tau, 49); ani = np.stack([np.stack([k * np.cos(g), k * np.sin(g)], 1) for k in (r * .925, r, r * 1.075)], 1); q = m(ani.reshape(-1, 2)).reshape(49, 3, 2)
    O.lienzo(lambda s, t: (lambda i, j: c.punto(q[i, j, 0], q[i, j, 1], h))(np.rint(t * 48).astype(int), np.rint(s * 2).astype(int)), 3, 49, .0005, PINTURA, pesos, c.parte)
    def tr(p, w, n=14): trazo(c, A(p) * r, [r * x for x in w], h, pesos=pesos, n=n, marco=m)
    if cual == 'hojas':
        for g in (90, 210, 330):
            u, v = A([math.cos(math.radians(g)), math.sin(math.radians(g))]), A([-math.sin(math.radians(g)), math.cos(math.radians(g))])
            for l in (1, -1): tr([u * .10 + v * l * .02, u * .30 + v * l * .20, u * .55 + v * l * .24, u * .72 + v * l * .08], (.06, .22, .26, .05))
    else:
        tr([(0, .74), (0, .25), (0, -.25), (0, -.74)], (.10, .15, .15, .10)); tr([(-.70, .06), (-.25, .10), (.25, .10), (.70, .06)], (.08, .15, .15, .08))
        for l in (1, -1): tr([(l * .16, .30), (l * .42, .30), (l * .54, .48), (l * .34, .62), (l * .16, .50)], (.06, .15, .17, .15, .05), 16); tr([(l * .10, -.12), (l * .30, -.24), (l * .46, -.46), (l * .40, -.62)], (.06, .16, .18, .05))
def bola(c, r, mat, pesos=None): O.tubo([A(c) + [0, 0, r * k] for k in (1., .80, .35, -.25, -.75, -1.)], [r * k for k in (.25, .72, 1., 1.02, .70, .25)], 9, mat, pesos)
def flor(c, a, b, h, r, pesos=None, gordo=.0022, giro=45):
    """nudo de cordón con cuatro lazadas"""
    e = c.escala((a, b))
    for k in range(4):
        g = math.radians(giro + 90 * k); t = np.linspace(0, math.tau, 13); x = r * (.62 + .46 * np.cos(t)); y = r * .36 * np.sin(t); O.tubo(c.punto(a + (x * math.cos(g) - y * math.sin(g)) / e[0], b + (x * math.sin(g) + y * math.cos(g)) / e[1], h), gordo, 6, CARMIN, pesos, c.parte, tapas=False)
    bola(c.punto(a, b, h + gordo * .6), gordo * 1.9, CARMIN, pesos)

# ------------------------------------------------------------------ MÁSCARA de zorro: porcelana, media sonrisa y pinceladas rojas
O.grupo = 'mascara'; O.parte = cabeza_p; O.peso = 'head'
G = lambda x, m, s: np.exp(-((A(x) - m) / s)**2)
def relieve_mascara(g, z):
    """lo que sobresale de la cara, en metros. g en grados y z en metros"""
    x = np.abs(g); ceja = 1.7230 + .00030 * (x - 8); h = .0085 + 0 * z
    h = h + .0092 * G(z, ceja + .005, .0080) * G(x, 25, 20)                                       # arco de las cejas, en V
    h = h - .0095 * G(z, 1.7070 + .00045 * (x - 24), .0095) * G(x, 25, 14)                       # cuencas
    nariz = np.interp(z, [1.655, 1.664, 1.670, 1.690, 1.715, 1.730], [0, .0105, .0205, .0155, .0100, .0045]); h = h + nariz * np.exp(-(x / np.interp(z, [1.662, 1.690, 1.72], [6.6, 4.3, 6.0]))**2)
    h = h + .0088 * G(z, 1.6860, .011) * G(x, 47, 16) - .0058 * G(z, 1.660 - .0006 * (x - 25), .009) * G(x, 30, 12)      # pómulo y surco
    boca = 1.6405 + .0000085 * x**2; h = h - .0030 * G(z, 1.6420, .015) * G(x, 0, 34) + .0032 * G(z, boca + .0062, .0050) * G(x, 0, 11) + .0026 * G(z, boca - .0080, .0060) * G(x, 0, 11) - .0026 * G(z, boca, .0022) * G(x, 0, 30)      # labios
    return h + .0115 * G(z, 1.6020, .0110) * G(x, 0, 11) + .0030 * G(x, 0, 60) * paso(z, 1.735, 1.775)      # mentón en cuña y frente
BAJO = lambda g: 1.5850 + .0700 * (np.abs(g) / 80)**1.35
masc = Forma(cabeza_p, lambda g, z: cara.punto(g, z, relieve_mascara(np.clip(g, -95, 95), z)), 1.583, 1.7995, lambda z: np.stack([0 * z, -.035 + 0 * z, zc(z)], -1), na=240, nb=130)
craneo = Globo(cabeza_p, (0, -.030, zc(1.715))); medio_c = A([0, -.030, zc(1.715)])
def frente(g, u, h=0.):
    """la máscara sigue por encima de la frente hasta el nacimiento del pelo: u de 0 (cara) a 1 (borde)"""
    g, u = np.broadcast_arrays(A(g), A(u)); v = masc.punto(g, 1.784 + 0 * g) - medio_c; r = np.linalg.norm(v, axis=-1); b0 = np.degrees(np.arccos(v[..., 2] / r)); a = np.degrees(np.arctan2(-v[..., 0], -v[..., 1])); arriba = curva(np.abs(g), [(0, 41), (20, 39), (45, 41), (62, 50), (80, 64)]); b = b0 + (np.minimum(arriba, b0) - b0) * u
    hueso = lambda q: np.linalg.norm(craneo.punto(a, q) - medio_c, axis=-1); R = hueso(b) + (r - hueso(b0)) * (1 - u) + (.0060 + .0110 * paso(b0 - np.minimum(arriba, b0), 2, 16)) * u**1.4 + h; b, a = np.radians(b), np.radians(a); return medio_c + np.stack([-np.sin(a) * np.sin(b), -np.cos(a) * np.sin(b), np.cos(b)], -1) * R[..., None]
def cara_zorro(s, t):
    g = -76 + 152 * A(s); u = 1 - A(t) / .14; z = 1.784 - (1.784 - BAJO(g)) * np.clip(-u * .14 / .86, 0, 1); return np.where((u > 0)[..., None], frente(g, np.clip(u, 0, 1)), masc.punto(g, z, -.0050 * paso(np.abs(g), 67, 76)))
O.lienzo(cara_zorro, 121, 101, .0032, PORCELANA)
for l in (1, -1):
    m = lambda q: [(l * x, z) for x, z in q]
    # ojo rasgado: baja hacia la nariz
    O.placa(masc, m([(8, 1.6985), (15, 1.6935), (26, 1.6955), (36, 1.7045), (44, 1.7230), (35, 1.7255), (24, 1.7205), (13, 1.7110)]), .0028, .0010, bisel=.0003, redondo=.0012, mat=TRAJE, celda=.004)
    trazo(masc, m([(6, 1.7010), (13, 1.7135), (24, 1.7230), (36, 1.7290), (46, 1.7385), (44, 1.7480), (36, 1.7515)]), [.0019, .0050, .0065, .0071, .0062, .0043, .0012], .0034)       # la raya que sube del ojo
    trazo(masc, m([(27, 1.6915), (38, 1.6970), (47, 1.7075), (50, 1.7200)]), [.0009, .0047, .0050, .0009], .0034); trazo(masc, m([(35, 1.6860), (45, 1.6915), (54, 1.7035), (57, 1.7150)]), [.0009, .0040, .0040, .0009], .0034)
    trazo(masc, m([(60, 1.7110), (62, 1.7170), (61, 1.7240)]), [.0006, .0053, .0009], .0034)
    trazo(masc, m([(15, 1.7330), (17, 1.7390), (15.5, 1.7480)]), [.0068, .0062, .0009], .0034)                                                                     # gotas de la frente
    trazo(masc, m([(0, 1.6402), (10, 1.6400), (20, 1.6425), (30, 1.6490), (37, 1.6575), (43, 1.6625), (46.5, 1.6580), (44, 1.6535), (40.5, 1.6560)]), [.0022, .0028, .0031, .0037, .0047, .0053, .0056, .0047, .0016], .0032, n=60)      # la sonrisa y su voluta
    for a, z, r in ((62, 1.7425, .0060),): flor(masc, l * a, z, .0052, r * 1.75)
# el ojo en espiral de la frente
e = masc.escala((0, 1.757)); g = np.linspace(0, 1, 22); an = np.radians(-70 + 330 * g); r = .0148 - .0010 * g; trazo(masc, np.stack([r * np.cos(an) / e[0], 1.7590 + r * 1.05 * np.sin(an) / e[1]], 1), [.0028, .0056, .0068, .0062, .0022], .0027, n=48)
an = np.radians(-95 + 350 * g); r = .0062; trazo(masc, np.stack([r * np.cos(an) / e[0], 1.7600 + r * np.sin(an) / e[1]], 1), [.0047, .0062, .0062, .0053], .0027, n=36)
trazo(masc, [(0, 1.7545), (.6, 1.7460), (-1.2, 1.7370), (-.6, 1.7300)], [.0056, .0062, .0053, .0009], .0035); trazo(masc, [(-6, 1.7395), (0, 1.7425), (6, 1.7390)], [.0009, .0050, .0009], .0035); trazo(masc, [(-4, 1.7765), (-6.5, 1.7830), (-6, 1.7895)], [.0047, .0040, .0006], .0034)
# orejas: hueco rojo por delante, canto de porcelana
for l in (1, -1):
    b0, b1 = frente(l * 17, .30, .003), frente(l * 60, .30, .002); medio = (b0 + b1) / 2; punta = medio + A([-l * .020, .004, .080]); ancho = b1 - b0; atras = uni(np.cross(ancho, punta - medio)); atras = atras * np.sign(atras[1])
    def oreja(s, t, h=0., k=1.):
        """media caña que se cierra en la punta"""
        s, t = np.broadcast_arrays(A(s), A(t)); u = (2 * s - 1) * k; w = (1 - t)**.82; arco = np.sqrt(np.clip(1 - u * u, 0, 1)); return medio + (punta - medio) * t[..., None] + ancho * (u * .5 * w)[..., None] + atras * ((.027 * arco * w + h) + .010 * np.sin(np.pi * t) * .4)[..., None]
    V = []; ns, nt = 13, 11; S, T = np.meshgrid(np.linspace(0, 1, ns), np.linspace(-.12, 1, nt)); T = np.clip(T, -.12, .995); fuera_o = oreja(S, T).reshape(-1, 3); dentro_o = (oreja(S, np.clip(T * .96, -.12, .93), -.0035, .80)).reshape(-1, 3); n = ns * nt; F, MM = [], []
    for j in range(nt - 1):
        for i in range(ns - 1): q = (j * ns + i, j * ns + i + 1, (j + 1) * ns + i + 1, (j + 1) * ns + i); F += [q[::-1], tuple(n + x for x in q)]; MM += [PORCELANA, CARMIN]
    for i, d in ((0, 1), (ns - 1, -1)):
        for j in range(nt - 1): q = (j * ns + i, (j + 1) * ns + i, n + (j + 1) * ns + i, n + j * ns + i); F.append(q[::-1] if d > 0 else q); MM.append(PORCELANA)
    F += [((nt - 1) * ns + i, (nt - 1) * ns + i + 1, n + (nt - 1) * ns + i + 1, n + (nt - 1) * ns + i)[::-1] for i in range(ns - 1)]; MM += [PORCELANA] * (ns - 1); V = np.concatenate([fuera_o, dentro_o]); O.pon(V, F if l < 0 else [f[::-1] for f in F], MM)

# ------------------------------------------------------------------ PELO: tirante hacia el moño, y melena lisa
O.grupo = 'pelo'
hebras = lambda g, k=1.: .0013 * np.abs(np.sin(np.radians(g) * 17 + 1.3)) + .0011 * np.abs(np.sin(np.radians(g) * 29 + .4 * k))
def casquete(s, t):
    g = vuelta(s); x = np.abs(g); fin = curva(x, [(0, 48), (22, 46), (45, 47), (62, 56), (78, 63), (94, 61), (106, 66), (115, 88), (125, 112), (180, 116)]); b = 3 + (fin - 3) * A(t); return craneo.punto(g, b, .0100 + .0035 * np.sin(np.pi * np.clip(t, 0, 1)) + hebras(g) * paso(b, 4, 26) * 1.6 - .0075 * paso(t, .84, 1.) * (1 - paso(x, 55, 75)))
O.lienzo(casquete, 121, 30, .003, PELO, cerrado=True)
base = craneo.punto(180, 13, .006); eje = uni(A([0, .16, 1.])); xm = uni(np.cross(eje, (0, 1, 0))); ym = np.cross(eje, xm)
def mono(perfil, surco):
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); g = -s * math.tau; r = curva(t, [(k / (len(perfil) - 1), p[0]) for k, p in enumerate(perfil)]) * (1 + surco * np.abs(np.sin(g * 6 + t * 2.4))); z = curva(t, [(k / (len(perfil) - 1), p[1]) for k, p in enumerate(perfil)]); return base + eje * z[..., None] + xm * (r * np.cos(g))[..., None] + ym * (r * np.sin(g) * 1.12)[..., None] + A([0, .010, 0]) * (np.clip(z - .05, 0, 1) / .08)[..., None]
    return f
O.lienzo(mono([(.026, -.006), (.017, .006), (.0135, .018)], .10), 41, 6, .002, PELO, cerrado=True)
O.lienzo(mono([(.0140, .012), (.0152, .020), (.0145, .028), (.0156, .036), (.0148, .044), (.0158, .052), (.0140, .060)], 0.), 25, 26, .002, CINTA, cerrado=True)
O.lienzo(mono([(.0120, .056), (.0200, .070), (.0315, .092), (.0360, .114), (.0310, .133), (.0170, .145), (.0010, .148)], .07), 61, 22, .002, PELO, cerrado=True)
for g0, k in ((30, 1.), (150, 1.12), (265, 1.06)): t = np.linspace(0, 1, 5); a0 = math.radians(g0); O.tubo([base + eje * z + (xm * math.cos(a0 + .5 * z * 8) + ym * math.sin(a0 + .5 * z * 8)) * r * k for r, z in ((.018, .066), (.037, .090), (.043, .116), (.034, .140), (.016, .150))], [.0010, .0022, .0024, .0020, .0008], 5, PELO, suave=12)      # mechones sueltos

# ------------------------------------------------------------------ KIMONO: cuerpo ablusado sobre la faja, cuello alto y solapas
O.grupo = 'kimono'; O.parte = tronco_p; O.peso = 'cuerpo'
def holgura(g, z): r = np.radians(g); k = (1 - paso(z, 1.36, 1.46)) * (1 - G((g + 180) % 360 - 180, 0, 34) * G(z, 1.255, .085)); return curva(z, [(1.03, .012), (1.085, .020), (1.125, .036), (1.18, .034), (1.28, .022), (1.38, .015), (1.50, .011)]) + k * (.0036 * np.sin(z * 58 + 2.4 * np.sin(r * 2 + .6)) + .0030 * np.sin(r * 9 + z * 24) * (1 - paso(z, 1.20, 1.34)) + .0024 * np.sin(z * 31 - r * 3))
ropa = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura(g, z)), 1.03, 1.495, lambda z: np.stack([0 * z, .015 + 0 * z, zc(z)], -1), na=180, nb=90)
O.lienzo(lambda s, t: ropa.punto(vuelta(s), 1.488 - .448 * A(t)), 101, 48, .003, TELA, cerrado=True)
O.lienzo(lambda s, t: yugo.punto(*(lambda g, r: (r * np.sin(g), r * np.cos(g)))(np.radians(vuelta(s)), .066 + .112 * A(t)), .0125 + .001 * np.sin(np.radians(vuelta(s)) * 5)), 73, 12, .003, TELA, cerrado=True)
pesa_cuello = mezcla_pesos((1.46, {'spine_03': 1}), (1.52, {'spine_03': .7, 'neck_01': .3}), (1.575, {'neck_01': .85, 'head': .15}), (1.62, {'neck_01': .6, 'head': .4}))
aro_c = lambda z, h, sube=0.: lambda s: cuello.punto(vuelta(s), z + sube * np.cos(np.radians(vuelta(s))), h + .0010 * np.sin(np.radians(vuelta(s)) * 6 + z * 90))
O.lienzo(filas(aro_c(1.592, .0055, -.012), aro_c(1.578, .0085, -.012), aro_c(1.555, .0085, -.010), aro_c(1.535, .0095, -.006), lambda s: yugo.punto(.080 * np.sin(np.radians(vuelta(s))), .084 * np.cos(np.radians(vuelta(s))), .016)), 61, 18, .0035, TRAJE, pesa_cuello, cerrado=True)
O.tubo(cuello.punto(np.linspace(0, 360, 49), 1.592 - .012 * np.cos(np.radians(np.linspace(0, 360, 49))), .0065), .0026, 6, TRAJE, pesa_cuello, tapas=False)
def solapa(l, dentro_, ancho, h, mat, baja=1.12, cruce=-9.):
    """banda del escote: rodea la nuca, baja por el lado `l` y cruza el pecho"""
    def camino(w):
        r = dentro_ + w; n = [yugo.punto(l * r * math.sin(math.radians(g)), r * 1.05 * math.cos(math.radians(g)), h + .0125) for g in (180, 150, 118, 86, 58)]
        return A(n + [ropa.punto(l * (g + w * 330), z, h) for g, z in ((19, 1.445), (13.5, 1.390), (6.5, 1.320), (-1., 1.240), (cruce, baja))])
    a, b = camino(0.), camino(ancho); return O.lienzo(lambda s, t: suave(a, t) * (1 - s)[..., None] + suave(b, t) * s[..., None] + uni(ropa.punto(0, 1.4) - A([0, 0, zc(1.4)])) * (.0025 * np.sin(np.pi * s))[..., None], 6, 44, .0030, mat)
O.lienzo(filas(lambda s: yugo.punto(.056 * (1 - 2 * A(s)), .062, .0170), lambda s: yugo.punto(.050 * (1 - 2 * A(s)), .098, .0160), *[(lambda m, z: lambda s: ropa.punto(m * (1 - 2 * A(s)), z, .0045))(m, z) for m, z in ((19, 1.445), (14, 1.395), (8, 1.335), (2, 1.275))]), 11, 26, .0025, TRAJE)
for l, h in ((1, .0065), (-1, .0105)): solapa(l, .0650, .019, h + .0030, CINTA); solapa(l, .0790, .036, h + .0050, TELA)

# ------------------------------------------------------------------ MANGAS anchas, con el blasón rojo en cada brazo
O.grupo = 'manga_r'; O.parte = brazo_p; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.05, 1.6, tope=.13, suaviza=(12, .014))
cae = lambda g: .5 - .5 * np.cos(np.radians(g + 28))                # la bolsa de la manga cuelga por detrás y por debajo
def alto_manga(g, b, k=1): r = np.radians(g); k = k * paso(b, .35, .8) * (1 - G((A(g) + 180) % 360 - 180, 4, 62) * G(b, .60, .30)); return curva(b, [(-.05, .012), (.20, .018), (.50, .026), (.80, .036), (1.05, .044), (1.25, .056), (1.42, .066)]) * (1 + .75 * cae(g) * paso(b, .45, 1.35)) + k * (.0045 * np.sin(b * 15 + 1.7 * np.sin(r + .6)) + .0040 * np.sin(r * 5 + b * 5) + .0030 * np.sin(b * 29 - 2.2 * np.sin(r * 2)))
manga_f = Forma(brazo_p, lambda g, b: manga_c.punto(g, b, alto_manga(g, b)), -.05, 1.45, lambda b: suave([H['upperarm_r'], H['lowerarm_r'], H['hand_r']], b / 2), na=144, nb=70)
manga_l = Forma(brazo_p, lambda g, b: manga_c.punto(g, b, alto_manga(g, b, 0)), -.05, 1.45, lambda b: suave([H['upperarm_r'], H['lowerarm_r'], H['hand_r']], b / 2))
O.lienzo(lambda s, t: manga_f.punto(A(s) * 360, -.02 + (1.36 + .07 * cae(A(s) * 360)) * A(t)), 65, 44, .0035, TELA, cerrado=True)
O.tubo(manga_f.punto(np.linspace(0, 360, 49), 1.34 + .07 * cae(np.linspace(0, 360, 49)), 0.), .0030, 5, TRAJE, tapas=False)
O.espejo(inicio); inicio = len(O.piezas); emblema(manga_f, 4, .60, .050, .0036, 'hojas', 'cuerpo', manga_l); O.espejo(inicio)

# ------------------------------------------------------------------ HOMBROS angulosos del sobretodo, con su paño por delante y por detrás
O.grupo = 'hombros'; O.parte = yugo.parte; inicio = len(O.piezas)
pesa_ala = {'clavicle_r': .60, 'spine_03': .28, 'upperarm_r': .12}
def fila_h(x, h, sale=0., baja=0., largo_=1.):
    def f(s): y = (.128 - .262 * A(s)) * largo_; pico = 1 - .35 * np.abs(2 * A(s) - 1)**2.5; return yugo.punto(x - .012 * (2 * A(s) - 1)**2, y, h) + A([-1., 0, -.16]) * (sale * pico)[..., None] + A([0, 0, -1.]) * (baja * np.ones_like(pico))[..., None]
    return f
O.lienzo(filas(fila_h(.074, .0200, largo_=.62), fila_h(.105, .0235, largo_=.85), fila_h(.138, .0290), fila_h(.156, .0340, .014), fila_h(.162, .0350, .040), fila_h(.163, .0340, .051, .012), fila_h(.163, .0320, .053, .044)), 29, 34, .0050, TELA, pesa_ala)
O.tubo(fila_h(.163, .0325, .0535, .042)(np.linspace(0, 1, 25)), .0030, 6, TRAJE, pesa_ala); O.tubo(fila_h(.162, .0375, .043, .001)(np.linspace(.02, .98, 25)), .0014, 5, TRAJE, pesa_ala)
O.parte = tronco_p; O.peso = 'cuerpo'
O.lienzo(filas(lambda s: ropa.punto(24 + 34 * s, 1.470, .016), lambda s: ropa.punto(23 + 33 * s, 1.420, .017), lambda s: ropa.punto(19 + 27 * s, 1.330, .015), lambda s: ropa.punto(15 + 21 * s, 1.230, .013), lambda s: ropa.punto(12 + 17 * s, 1.150, .010), lambda s: ropa.punto(11 + 15 * s, 1.085, .004)), 14, 36, .0040, TELA)
O.espejo(inicio)
O.lienzo(filas(*[(lambda m, z, h: lambda s: ropa.punto(180 - m + 2 * m * s, z, h + .003 * np.exp(-((A(s) - .5) / .03)**2)))(m, z, h) for m, z, h in ((56, 1.474, .016), (54, 1.420, .017), (46, 1.330, .016), (36, 1.230, .014), (28, 1.150, .011), (25, 1.085, .005))]), 31, 36, .0040, TELA)
emblema(ropa, 180, 1.375, .050, .0240, 'cruz', 'cuerpo', torso_l)
# blasón del pecho y cordón rojo entre sus dos nudos
O.grupo = 'cordones'; emblema(ropa, 0, 1.255, .064, .0225, 'cruz', 'cuerpo', Forma(tronco_p, lambda g, z: torso_l.punto(g, z, .0225 + holgura(g, z)), 1.03, 1.495, lambda z: np.stack([0 * z, .015 + 0 * z, zc(z)], -1)))
flor(ropa, 24, 1.408, .0270, .0170, 'cuerpo', .0028); flor(ropa, -24, 1.408, .0270, .0170, 'cuerpo', .0028)
for l in (1, -1):
    for d in (0., 2.6): O.tubo(ropa.punto(l * A([23 - d, 19 - d, 13 - d, 7 - d * .6, 2]), A([1.392, 1.366, 1.345, 1.331, 1.324]), A([.0265, .0255, .0250, .0250, .0250])), .0021, 6, CARMIN, suave=16)
flor(ropa, 0, 1.320, .0265, .0110, 'cuerpo', .0022)

# ------------------------------------------------------------------ MELENA: cae recta por la espalda, con mechones por delante de los hombros
O.grupo = 'melena'; O.parte = cabeza_p
pesa_pelo = mezcla_pesos((1.10, {'spine_02': .6, 'spine_03': .4}), (1.26, {'spine_03': 1}), (1.44, {'spine_03': 1}), (1.53, {'spine_03': .55, 'neck_01': .45}), (1.60, {'neck_01': .55, 'head': .45}), (1.67, {'head': 1}))
onda_p = lambda s, k=1.: (.0030 * np.abs(np.sin(s * 41)) + .0024 * np.abs(np.sin(s * 67 + 1)) + .0020 * np.sin(s * 13)) * k
def en_espalda(m, z, h):
    """fila de pelo sobre la espalda, de medio ancho `m` en metros"""
    def f(s):
        s = A(s); w = z(s) if callable(z) else z; g = np.linspace(105, 255, 151); x = torso_l.punto(g, float(np.mean(w)))[:, 0]; return ropa.punto(np.interp(-m * kh * (1 - 2 * s), x, g), w, h + onda_p(s, 1.5))
    return f
punta_p = lambda s: 1.115 + .030 * np.abs(np.sin(s * 23)) + .018 * np.abs(np.sin(s * 57 + 1)) + .10 * (2 * s - 1)**4
O.lienzo(filas(lambda s: craneo.punto(113 + 134 * A(s), 74, .0165 + onda_p(A(s), .6)), lambda s: craneo.punto(113 + 134 * A(s), 92, .0190 + onda_p(A(s), .8)), lambda s: craneo.punto(113 + 134 * A(s), 112, .0250 + onda_p(A(s))),
               lambda s: cuello.punto(106 + 148 * A(s), 1.590, .034 + onda_p(A(s))), lambda s: cuello.punto(100 + 160 * A(s), 1.545, .044 + onda_p(A(s))), en_espalda(.112, 1.478, .046),
               en_espalda(.122, 1.420, .042), en_espalda(.126, 1.350, .037), en_espalda(.122, 1.260, .034), en_espalda(.112, 1.180, .031), en_espalda(.098, punta_p, .028)), 97, 60, .0040, PELO, pesa_pelo)
def mechon(p, r, plano=.42): O.tubo(p, r, 7, PELO, pesa_pelo, suave=30, ry=[x * plano for x in r])
for l in (1, -1):
    for g0, x, y, g1, z1, h, r in ((72, .066, .078, 26, 1.215, .0, .0068), (74.5, .072, .072, 30, 1.170, .004, .0056)):      # delante de la oreja, pegados a la máscara
        mechon(np.concatenate([[craneo.punto(l * (g0 + 4), 58, .0100)], cara.punto(l * A([g0 + 4, g0 + 4, g0 + 2]), A([1.728, 1.680, 1.625]), A([.0130, .0170, .0235]) + h), [yugo.punto(l * x, y, .046 + h)], ropa.punto(l * A([g1 + 6, g1 + 2, g1]), A([1.425, 1.340, z1]), A([.040, .036, .030]) + h)]), A([.35, .9, 1., 1., 1., .95, .75, .15]) * r)
    for g0, x, y, g1, z1, h, r in ((112, .080, .062, 33, 1.165, .0, .0105), (116, .092, .050, 39, 1.240, .003, .0090), (119, .072, .070, 23, 1.295, .005, .0055)):      # desde detrás de la oreja, por encima del hombro
        mechon(np.concatenate([[craneo.punto(l * g0, 72, .0130)], cara.punto(l * A([g0 + 1, g0 - 2]), A([1.690, 1.635]), A([.0150, .0220]) + h), [cuello.punto(l * (g0 - 22), 1.570, .036 + h)], [yugo.punto(l * x, y, .046 + h)], ropa.punto(l * A([g1 + 6, g1 + 2, g1]), A([1.425, 1.340, z1]), A([.040, .036, .030]) + h)]), A([.35, .9, 1., 1., 1., .95, .75, .15]) * r)
    for g0, x, y, g1, z1, r in ((122, .098, -.052, 118, 1.215, .0100),):      # los que asoman por detrás de la oreja y caen junto al brazo
        mechon(np.concatenate([[craneo.punto(l * g0, 76, .0130)], cara.punto(l * A([g0, g0 - 1]), A([1.690, 1.630]), A([.0170, .0260])), [cuello.punto(l * (g0 - 4), 1.560, .044)], [yugo.punto(l * x, y, .044)], ropa.punto(l * A([180 - 60, 180 - 57, 180 - 52]), A([1.420, 1.330, z1]), A([.046, .042, .036]))]), A([.4, .9, 1., 1., 1., .9, .7, .15]) * r)
# cordón rojo que ata la máscara
O.peso = 'head'; x = np.linspace(66, 294, 41); O.tubo(craneo.punto(x, 72 - 12 * np.sin(np.radians((x - 66) / 228 * 180))**.8, .0168), .0026, 6, CARMIN); O.tubo(craneo.punto(x, 75 - 12 * np.sin(np.radians((x - 66) / 228 * 180))**.8, .0165), .0022, 6, CARMIN)
for l in (1, -1): O.tubo(np.concatenate([masc.punto(l * A([63, 66, 68, 66]), A([1.733, 1.712, 1.690, 1.668]), .0050)]), .0018, 6, CARMIN, suave=12); O.tubo(masc.punto(l * A([66, 65.5]), A([1.668, 1.646]), .0050), [.0024, .0044], 7, CARMIN)

# ------------------------------------------------------------------ FAJA con su nudo y cordón rojo
O.grupo = 'faja'; O.parte = tronco_p; O.peso = {'pelvis': .5, 'spine_01': .5}
faja_f = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, .0330 + .0030 * np.sin((z - 1.03) * 170 + .5 * np.sin(np.radians(g) * 2)) - .004 * paso(np.abs(z - 1.078), .035, .055)), 1.018, 1.140, lambda z: np.stack([0 * z, .012 + 0 * z, zc(z)], -1), na=150, nb=40)
O.lienzo(lambda s, t: faja_f.punto(vuelta(s), 1.133 - .108 * A(t)), 91, 22, .0040, CUERO, cerrado=True)
for q, r in (([(-26, 1.086, .006), (-20, 1.108, .026), (-11, 1.104, .034), (-6, 1.080, .022), (-12, 1.058, .030), (-21, 1.062, .026), (-26, 1.084, .008)], .0110), ([(-4, 1.094, .004), (-10, 1.092, .026), (-17, 1.080, .030), (-24, 1.070, .010)], .0130)): O.tubo(faja_f.punto(*A(q).T), [r * .7, r, r * 1.1, r, r * .7], 9, CUERO, suave=26, ry=[r * .5, r * .75, r * .8, r * .75, r * .5])
for g0, g1, z1, r in ((-14, -9, .935, .017), (-18, -21, .965, .015)): O.tubo([faja_f.punto(g0, 1.075, .020), faja_f.punto((g0 + g1) / 2, 1.040, .028), cintura.punto(g1) * [1, 1, 0] + cintura.normal(g1) * .078 + A([0, 0, zc((1.04 + z1) / 2)]), cintura.punto(g1) * [1, 1, 0] + cintura.normal(g1) * .088 + A([0, 0, zc(z1)])], [r * .6, r, r * 1.1, r * 1.15], 8, CUERO, suave=16, ry=[.006, .005, .004, .003])
x = np.linspace(-1, 1, 25); O.tubo(faja_f.punto(20 + 46 * x, 1.050 - .012 * (1 - x**2), .0075), .0042, 7, CARMIN); O.tubo(faja_f.punto(np.linspace(66, 334, 45), 1.050, .0065), .0040, 7, CARMIN); O.tubo(faja_f.punto(20 + 44 * x, 1.062 - .006 * (1 - x**2), .0072), .0036, 7, CARMIN)

# ------------------------------------------------------------------ HAKAMA hasta el tobillo y cola del sobretodo. En el combate son tela viva
O.grupo = 'faldon'
def pesa_larga(V):
    z = zi(V[:, 2]); t = np.clip((1.06 - z) / .50, 0, 1); m = .86 * paso(t, .05, .75); d = paso(-V[:, 0], -.085, .085); b = paso(.60 - z, 0., .34) * .80; r = np.zeros((len(V), len(nombres))); r[:, nombres.index('pelvis')] = 1 - m
    for l, k in (('r', d), ('l', 1 - d)): r[:, nombres.index('thigh_' + l)] = m * k * (1 - b); r[:, nombres.index('calf_' + l)] = m * k * b
    return r
O.peso = pesa_larga
def tablas(g):
    """pliegues planos de la hakama: suben despacio y vuelven de golpe; el del centro es más hondo"""
    x = np.abs((g + 180) % 360 - 180); f = (x / 17.) % 1; s = np.where(f < .80, f / .80, (1 - f) / .20); return s - .5 - 1.1 * np.exp(-(x / 4.0)**2) - .5 * np.exp(-((x - 180) / 5.)**2)
def hakama(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); g = vuelta(s); P = cintura.punto(g); n = cintura.normal(g); lat = np.sin(np.radians(g))**2; z = 1.066 - .945 * t - .010 * np.sin(np.radians(g) * 3 + 1) * t
    return P * [1, 1, 0] + zc(z)[..., None] * ARRIBA + n * (.0160 + .030 * np.clip(2 * t, 0, 1) + (.125 + .020 * lat) * t**1.15 + (.0040 + .0170 * paso(t, .02, .8)) * tablas(g) + .004 * t * np.sin(np.radians(g) * 5 + t * 6) + h)[..., None]
O.lienzo(hakama, 211, 34, .0035, TELA, cerrado=True)
def cola(g0, g1, largo_, base_, vuelo, fase):
    f = falda(g0, g1, largo_, base_, vuelo, .0075, 2.6, fase, z0=1.060); return O.lienzo(f, 46, 18, .0040, TELA)
cola(62, 184, lambda s: .44 + .11 * (1 - s)**2.2 + .010 * np.sin(s * 19), .044, .125, .6); cola(176, 298, lambda s: .44 + .11 * s**2.2 + .010 * np.sin(s * 17), .040, .125, 2.0)

# ------------------------------------------------------------------ BRAZAL de laca con remaches y cordones rojos, y guante negro
O.grupo = 'brazal_r'; O.parte = brazo_p; O.peso = 'rigido'; inicio = len(O.piezas)
O.placa(ante, [(-132, .24), (-80, .12), (-40, .02), (0, -.02), (40, .02), (80, .12), (132, .24), (120, .55), (108, .86), (50, .885), (0, .89), (-50, .885), (-108, .86), (-120, .55)], .0110, .0070, bisel=.0030, redondo=.010, abomba=.002, celda=.010, dorso=True, relieve=lambda q: .0085 * paso(-q[:, 1], -.30, -.02) + .0030 * np.clip(1 - np.abs(q[:, 0]) / 34, 0, 1), guias=[[(0, .02), (0, .85)]], surcos=[[(-104, .78), (-50, .80), (0, .805), (50, .80), (104, .78)], [(-46, .10), (-40, .76)], [(46, .10), (40, .76)]])
O.tubo(ante.punto(A([-130, -80, -40, 0, 40, 80, 130]), A([.24, .12, .02, -.02, .02, .12, .24]), .0245), .0034, 7, PLACA, suave=36)
O.placa(ante, [(-126, .89), (0, .875), (126, .89), (126, 1.02), (0, 1.045), (-126, 1.02)], .0100, .0060, bisel=.0026, redondo=.006, abomba=.002, celda=.009, dorso=True)
for g, b in ((-58, .20), (58, .20), (-22, .12), (22, .12), (-70, .50), (70, .50), (-60, .74), (60, .74), (-12, .755), (14, .755)): bola(ante.punto(g, b, .0215 if b > .3 else .0265), .0038, CARMIN)
for a0, a1 in (((-58, .20), (-22, .12)), ((22, .12), (58, .20)), ((-60, .74), (-12, .755)), ((14, .755), (60, .74))): O.tubo(ante.punto(np.linspace(a0[0], a1[0], 7), np.linspace(a0[1], a1[1], 7), .0220 if a0[1] > .3 else .0270), .0020, 6, CARMIN)
flor(ante, 66, .62, .0230, .0110, None, .0020); flor(ante, -66, .36, .0240, .0110, None, .0020)
O.peso = 'hand_r'; mano.parte = brazo_p
O.placa(mano, [(-72, .02), (0, -.02), (70, .02), (80, .45), (74, .86), (34, .96), (0, .98), (-36, .96), (-76, .86), (-82, .45)], .0080, .0065, bisel=.0030, redondo=.010, abomba=.005, celda=.008, dorso=True, surcos=[[(-66, .70), (0, .78), (66, .70)]])
for g, b in ((-50, .28), (-18, .22), (18, .22), (50, .28), (-34, .82), (34, .82)): bola(mano.punto(g, b, .0185), .0033, CARMIN)
O.tubo(mano.punto(np.linspace(-50, 50, 9), .25 - .03 * np.cos(np.radians(np.linspace(-50, 50, 9) * 1.8)), .0185), .0018, 6, CARMIN)
O.espejo(inicio)

# ------------------------------------------------------------------ PIERNAS: polainas negras, tabi y sandalia
O.grupo = 'bota_r'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def oculta(z): return .026 * paso(z, .42, .60) * (1 - paso(z, .86, .97))      # lo que se afina la pierna bajo la hakama, para que no asome entre los pliegues
def polaina(s, t): g, b = A(s) * 360, .10 + .87 * A(t); h = .0060 + .0016 * np.abs(np.sin(A(t) * 34 + np.radians(g))); return pierna.punto(g, b, h - oculta(zi(pierna.punto(g, b, h)[..., 2])))
O.lienzo(polaina, 37, 34, .003, TRAJE, cerrado=True)
O.parte = pie_p
def tabi(s, t):
    b = -.045 + 1.21 * A(t); g = A(s) * -360; P = bota(g, b); hueco = np.exp(-((((g + 180) % 360 - 180) + 24) / 9)**2) * paso(b, .80, .92); P = P.copy(); P[..., 2] -= .012 * hueco * paso(P[..., 2], .012, .030); return P
O.lienzo(tabi, 41, 28, .003, TRAJE, cerrado=True); pon_suela(CUERDA); O.peso = 'foot_r'
for l in (1, -1): O.tubo(calzado.punto(l * A([96, 74, 48, 22, -4]), A([.40, .50, .60, .70, .82]), .0055), .0048, 6, CARMIN, suave=16)
O.tubo(calzado.punto(A([-4, -8, -12]), A([.80, .88, .96]), .0050), .0040, 6, CARMIN, suave=7); O.espejo(inicio)

# ------------------------------------------------------------------ LAS DOS KATANAS de la lámina, con los puños por delante
CINTO = {'pelvis': .5, 'spine_02': .5}; O.grupo = 'katanas_cinto'; O.parte = tronco_p; O.peso = CINTO
def envainada(M, L, cambia, vueltas_):
    inicio = len(O.piezas); katana(O, M, CINTO, funda=True, L=L)
    for q in O.piezas[inicio:]: q['M'] = [cambia.get(m, m) for m in q['M']]
    en = lambda q: A(q) @ M[:3, :3].T + M[:3, 3]; comba = lambda z: .045 * (A(z) - .125)**2 / L**2; t = np.linspace(0, math.tau, 15)
    for z0, n in vueltas_:                                 # cordón rojo apretado en la vaina
        for k in range(n): z = z0 + k * .0085; O.tubo(en(np.stack([.0198 * np.cos(t), .0288 * np.sin(t) + comba(z) + .002 * np.sin(t * 2 + k), np.full(15, z) + .004 * np.sin(t + k)], 1)), .0052, 6, CARMIN, tapas=False)
    return en, comba
MA = marco_entre((.015, -.385, 1.175), (-.500, .215, .815), (0, 0, -1)); en, comba = envainada(MA, .70, {CUERO: PLACA, PLACA: MECA, TELA: TRAJE, MECA: CUERDA}, ((.165, 3), (.255, 5), (.385, 4)))
for y, z, d in ((-.028, .27, .10), (-.026, .40, .08)): p0 = en([0, comba(z) - .030, z]); O.tubo([p0, p0 + A([-.006, -.010, -d * .5]), p0 + A([-.004, -.012, -d])], .0030, 6, CARMIN, suave=8); O.tubo([p0 + A([-.004, -.012, -d]), p0 + A([-.004, -.012, -d - .012]), p0 + A([-.004, -.012, -d - .050])], [.0035, .0075, .0090], 8, CARMIN)
O.tubo(np.concatenate([[en([.018, comba(.27), .27])], faja_f.punto(A([52, 66]), A([1.062, 1.052]), A([.030, .008]))]), .0036, 6, CARMIN, suave=10)
MB = marco_entre((.235, -.375, 1.190), (.310, .300, .850), (0, 0, -1)); en, comba = envainada(MB, .68, {CUERO: PLACA, PLACA: MECA, TELA: TRAJE, MECA: CARMIN}, ((.170, 4), (.300, 3)))
p0 = en([0, .014, -.128]); O.tubo([p0, p0 + A([.014, -.022, .004]), p0 + A([.020, -.034, -.030]), p0 + A([.020, -.036, -.090])], .0026, 6, CARMIN, suave=16)      # borla del pomo
bola(p0 + A([.020, -.036, -.094]), .0085, CARMIN); O.tubo([p0 + A([.020, -.036, z]) for z in (-.100, -.108, -.150, -.195)], [.0050, .0100, .0118, .0135], 10, CARMIN)

# ------------------------------------------------------------------ CUERPO: el mismo, aprobado. Piel en orejas y cuello; lo que tapan la máscara y el pelo no se guarda
nv = A([v.normal[:] for v in cuerpo.data.vertices]); pies = W[:, [nombres.index(x) for x in ('foot_r', 'foot_l', 'ball_r', 'ball_l')]].sum(1) > .60
z = zi(C.V[:, 2]); g = np.abs(np.degrees(np.arctan2(-C.V[:, 0], -(C.V[:, 1] + .035)))); cabeza_v = z > 1.545; bajo_masc = (g < 72) & (z > BAJO(g) + .006) | (z > 1.752) | (g > 126) & (z > 1.66); fuera_v = pies | bajo_masc
F = [f for f in C.F if not all(fuera_v[i] for i in f)]; O.pon(C.V + nv * np.where(cabeza_v, 0., .0014 - np.where(np.abs(C.V[:, 0]) < .24, oculta(z), 0.))[:, None], F, [PIEL if sum(cabeza_v[i] for i in f) * 2 > len(f) else TRAJE for f in F], W, grupo='traje')
