"""Diseño del jefe de la explanada de la ciudad: samurái de acero con circuitos de luz roja, según la lámina del usuario.

La lámina lo enseña de frente, y sus placas se calcan de ella: `calco` lleva cada punto del dibujo a su sitio en el cuerpo.
La espalda, los costados y la nuca son propuesta. Su luz es roja; el turquesa sigue siendo solo del jugador.
"""
from armadura_patrones import *
if not any(x.startswith('--color') for x in sys.argv): a.color = 'ff1420'
O.canto = 1.15                                             # placas de filo vivo, de acero cortado
GRIS, LAZO, CLARO = PORCELANA, CARMIN, CUERDA              # acero oscuro, cordón rojo y tela clara del cinto: sus colores están en ASPECTOS['kurogane']
simetrica = lambda m: m + [(-x, y) for x, y in m[::-1] if x > 0]
es = lambda l, q: [(l * x, y) for x, y in q]

torso_l = Cilindro(tronco_p, eje_v(.86, 1.56, lambda z: float(np.interp(z, (1.1, 1.3, 1.52), (.012, .020, .012)))), FRENTE, FUERA, .88, 1.55, tope=.30, suaviza=(16, .032), planos=(0, 0, 1), na=180, nb=118)      # llega más arriba que el común, para la gola
rodilla = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -.30, .20, tope=.15, suaviza=(10, .016), na=120, nb=60)
class Pano(Campo):
    """cualquier superficie abierta f(s, t) -> puntos, para poner placas encima. s y t de 0 a 1; `fuera`: hacia dónde mira"""
    def __init__(s, parte, f, fuera, na=60, nb=40): s.parte = parte; a, b = np.linspace(0, 1, na), np.linspace(0, 1, nb); X, Y = np.meshgrid(a, b); P = f(X, Y); s._guarda(a, b, P, False, np.broadcast_to(A(fuera(P) if callable(fuera) else fuera), P.shape))
def calco(campo, mm, alto, ancho):
    """punto del dibujo (separación del centro, altura) -> (grados, z). `ancho` es la media silueta del dibujo a cada altura: la proporción se conserva en el cuerpo"""
    g = np.linspace(0, 92, 93)
    def f(q):
        r = []
        for x, y in q: z = alto(y); X = np.maximum.accumulate(-campo.punto(g, np.full(93, z))[:, 0]); u = min(abs(x) / float(np.interp(y, *A(ancho).T)), .999) * X[-1]; r.append((math.copysign(float(np.interp(u, X, g)), x), z))
        return r
    return f
def repesa(desde, pesos):
    """vuelve a pesar piezas ya puestas, luces incluidas, según la altura de cada punto"""
    for q in O.piezas[desde:]: q['W'] = pesos(q['V'])
def bloque(M, w, h, d, mat, r=.010, n=5):
    """caja de cantos redondos: M lleva (ancho, alto, fondo) al cuerpo, con el fondo hacia fuera"""
    g = np.concatenate([np.linspace(k * 90, k * 90 + 90, n) for k in range(4)]); cx, cy = np.repeat([1, -1, -1, 1], n), np.repeat([1, 1, -1, -1], n)
    def aro(k, z): R = max(r - k, .001); return np.stack([cx * (w / 2 - r) + R * np.cos(np.radians(g)), cy * (h / 2 - r) + R * np.sin(np.radians(g)), np.full(len(g), z)], 1)
    a_ = [aro(.0015, 0), aro(0, .002), aro(0, d - .006), aro(.0018, d - .0018), aro(.006, d)]; V = np.concatenate(a_) @ M[:3, :3].T + M[:3, 3]; m = 4 * n; F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(4) for i in range(m)] + [tuple(range(m))[::-1], tuple(4 * m + i for i in range(m))]
    return O.pon(V, F if np.linalg.det(M[:3, :3]) > 0 else [f[::-1] for f in F], mat)
def marco_en(P, N, arriba=ARRIBA): N = uni(N); y = uni(A(arriba) - N * np.dot(arriba, N)); M = np.eye(4); M[:3, 0] = np.cross(y, N); M[:3, 1] = y; M[:3, 2] = N; M[:3, 3] = P; return M
def funda(campo, b0, b1, h, ns, nt, mat, pesos='cuerpo', parte=None): O.lienzo(lambda s, t: campo.punto(180 - 360 * s, b0 + (b1 - b0) * t, h(s, t) if callable(h) else h), ns, nt, .003, mat, pesos, parte, cerrado=True)

# ------------------------------------------------------------------ piezas menudas: contornos curvos, remaches, rosetas y volutas
def perfil(q, n=5):
    """contorno cerrado y suave que pasa por los puntos; un tercer valor marca las esquinas vivas"""
    P = A([p[:2] for p in q]); viva = [len(p) > 2 for p in q]; m = len(P); r = []
    for i in range(m):
        a, b, j = P[i], P[(i + 1) % m], (i + 1) % m; L = np.linalg.norm(b - a); T = lambda k: uni(P[(k + 1) % m] - P[k - 1]) * L; ta, tb = (b - a if viva[i] else T(i)), (b - a if viva[j] else T(j)); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        r.append((2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * ta + (-2 * t**3 + 3 * t**2) * b + (t**3 - t**2) * tb)
    return np.concatenate(r)
def cuentas(P, N, r, mat, pesos=None, n=7):
    """remaches o cuentas en hilera: media bola en cada punto"""
    P, N = A(P), uni(N); X = uni(np.cross(N, uni(A([.31, .17, .93])))); Y = np.cross(N, X); g = np.arange(n) / n * math.tau; V, F = [], []
    for i in range(len(P)):
        k = len(V) * (2 * n + 1); c = X[i] * np.cos(g)[:, None] + Y[i] * np.sin(g)[:, None]; V.append(np.concatenate([P[i] + c * r, P[i] + c * r * .72 + N[i] * r * .62, [P[i] + N[i] * r * .92]])); F += [(k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j) for j in range(n)] + [(k + n + j, k + n + (j + 1) % n, k + 2 * n) for j in range(n)]
    return O.pon(np.concatenate(V), F, mat, pesos)
def remaches(campo, q, h, r=.0026, mat=MECA, pesos=None): q = A(q); return cuentas(campo.punto(q[:, 0], q[:, 1], h), campo.normal(q[:, 0], q[:, 1]), r, mat, pesos)
def en_linea(q, largo, campo=None, cerrado=False):
    """puntos a la misma distancia a lo largo de una línea del campo"""
    q = A(q); q = np.vstack([q, q[:1]]) if cerrado else q; t = np.linspace(0, len(q) - 1, len(q) * 24); f = np.stack([np.interp(t, np.arange(len(q)), q[:, i]) for i in (0, 1)], 1); p = campo.punto(f[:, 0], f[:, 1]) if campo else f; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; m = max(2, int(d[-1] / largo)); x = np.linspace(0, d[-1], m, endpoint=not cerrado); return np.stack([np.interp(x, d, f[:, i]) for i in (0, 1)], 1)
def roseta(M, R, h, n, mat, na=64, nr=7):
    """flor de pétalos redondeados, como la de la cima de un kabuto"""
    a_, t = np.meshgrid(np.arange(na) / na * math.tau, np.linspace(1, 0, nr)); p = np.abs(np.cos(a_ * n / 2)); r = R * t * (.86 + .14 * p**.6); z = h * (1 - t**2.4) * (.62 + .38 * p**.7 * paso(t, 0, .3)) + h * .25 * (1 - t); V = np.stack([r * np.cos(a_), r * np.sin(a_), z], -1).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    return O.pon(V, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr - 1) for i in range(na)], mat)

# ------------------------------------------------------------------ KABUTO: bóveda de láminas, visera, cuernos, frontal labrado, alas y cubrenucas
O.grupo = 'kabuto'; O.parte = cabeza_p; O.peso = 'head'
RX, RY, RZ, OC = .1010, .1200, .146, A([0, -.053, 1.742]); OC[2] = zc(1.742)
def boveda(g, b, h=0.):                                    # g: grados desde el frente hacia su derecha; b: 0 en la punta, 1 en el borde
    g, b, h = np.broadcast_arrays(A(g), A(b), A(h)); r = np.radians(g); f = b * math.radians(97); q = np.stack([-np.sin(r) * np.sin(f)**.92 * (RX + h), -np.cos(r) * np.sin(f)**.92 * (RY + h), np.cos(f) * (RZ + h)], -1); return OC + q
def fuera_b(g, b): e = .4; return uni(np.cross(boveda(A(g) - e, b) - boveda(A(g) + e, b), boveda(g, A(b) + .004) - boveda(g, A(b) - .004)) * -1)
_n = fuera_b(A([0.]), A([.6]))[0]; mano_b = 1. if _n[1] < 0 else -1.
fin_b = lambda g: .80 + .20 * paso(-np.cos(np.radians(A(g))), -.52, -.22)                    # por delante acaba bajo la visera
# dieciocho láminas: cada una monta sobre la siguiente y dobla el borde hacia arriba. La del centro queda encima
nodos = [0, 3.5, 7, 8.8, 9.7] + [10 + 20 * (k + u) for k in range(9) for u in (0, .03, .30, .60, .80, .92, .985) if 10 + 20 * (k + u) < 180] + [180]
G0 = A([x for x in nodos[::-1]] + [-x for x in nodos[1:]]); ng = len(G0); giro_s = lambda s: np.interp(s, np.linspace(0, 1, ng), G0)
def lamina_h(g): a_ = np.abs((A(g) + 180) % 360 - 180); u = np.where(a_ < 10, a_ / 10, ((a_ - 10) / 20) % 1); return .0004 + .0040 * u**5
O.lienzo(lambda s, t: boveda(giro_s(s), .035 + (fin_b(giro_s(s)) - .035) * t, lamina_h(giro_s(s)) * paso(t, .02, .16)), ng, 26, .004, CUERO, cerrado=True)
for k in range(9):
    for l in (1, -1): g = l * (10 + 20 * k); x = np.linspace(.085, float(fin_b(g)), 24); O.tubo(boveda(g - l * .30, x, .0030 + .0038 * paso(x, .05, .17)), .0014, 6, PLACA if k < 4 else GRIS, ry=.0018)      # el filo de acero de cada lámina
for l in (1, -1):                                          # refuerzo lateral: dos cintas de acero
    for d in (0, 9): O.tubo(boveda(l * (62 + d), np.linspace(.30, 1, 20), .0050), .0040, 8, PLACA if d else GRIS, ry=.0026)
aro_g = np.linspace(180, -180, 97)
O.lienzo(lambda s, t: boveda(180 - 360 * s, fin_b(180 - 360 * s) - .115 + .125 * t, .0062 + .0010 * np.sin(np.pi * t)), 97, 6, .0030, GRIS, cerrado=True)      # cerco que cose las láminas por abajo
for d, r in ((-.115, .0020), (-.022, .0016)): O.tubo(boveda(aro_g, fin_b(aro_g) + d, .0078), r, 7, PLACA, tapas=False)
gr = np.arange(-180, 180, 7.5); br = fin_b(gr) - .068; cuentas(boveda(gr, br, .0070), fuera_b(gr, br) * mano_b, .0030, PLACA, n=8)
cima = np.r_[np.c_[np.eye(3), OC + [0, 0, RZ - .0015]], [[0, 0, 0, 1]]]; M = cima.copy(); M[2, 3] -= .0030; roseta(M, .0300, .0070, 16, GRIS); M = cima.copy(); M[2, 3] += .0025; roseta(M, .0200, .0060, 12, PLACA)
O.torno([(.0100, .003), (.0104, .0070), (.0084, .0086), (.0072, .0100), (.0052, .0128), (.0024, .0150), (.0003, .0160)], 18, cima, PLACA)
def visera(s, t):                                          # nace en la frente y baja hacia delante como un ala corta, con las puntas marcadas
    g = (s - .5) * 140; c = np.cos(np.radians(g)); P = boveda(g, .755 + .05 * (1 - c), .003); n = uni(A(np.stack([-np.sin(np.radians(g)), -np.cos(np.radians(g)) * .9, 0 * g], -1))); esq = paso(np.abs(s - .5), .36, .5)
    return P + n * (t * (.012 + .026 * c + .007 * esq) + .008 * np.sin(np.pi * t) * c)[..., None] - ARRIBA * (.050 * t * (.62 + .38 * c - .06 * esq))[..., None]
v = Pano(cabeza_p, visera, lambda P: P - (OC - [0, 0, .06]), 90, 40); borde_v = [(.97, .86), (.86, .95), (.68, .985), (.5, .99), (.32, .985), (.14, .95), (.03, .86)]
O.placa(v, [(.0, .0), (.25, 0), (.5, 0), (.75, 0), (1., .0), (1., .86), (.985, .93), (.86, .985), (.68, 1.0), (.5, 1.), (.32, 1.0), (.14, .985), (.015, .93), (0, .86)], .0, .0046, bisel=.0014, redondo=.003, dorso=True, celda=.0075, mat=PLACA, surcos=[[(x, y - .20) for x, y in borde_v], [(x, y - .055) for x, y in borde_v]])
O.tubo(v.punto(*A([(.995, .10), (.998, .60), (.990, .92)] + [(x, y + .015) for x, y in borde_v[1:-1]] + [(.010, .92), (.002, .60), (.005, .10)]).T, .0024), .0030, 8, PLACA, suave=90)
remaches(v, en_linea([(x, y - .125) for x, y in borde_v], .0068, v), .0040, .0019, GRIS)
O.placa(v, [(.455, .20), (.545, .20), (.530, .44), (.5, .66), (.470, .44)], .0042, .0026, bisel=.0010, redondo=.001, celda=.004, mat=MECA)
# cuernos y frontal, calcados de la lámina: (x, y) en píxeles del recorte ampliado de la cabeza, con el centro en x = 677
K1 = .000421; YF = OC[1] - RY - .012
plano_f = Pano(cabeza_p, lambda s, t: np.stack([(s - .5) * -.40, YF + .010 + .24 * np.maximum(t * .22 - .045, 0) + .20 * (np.abs(s - .5) * .40)**1.2, zc(1.74) + t * .22], -1), FRENTE, 100, 60)
fr = lambda q, l=1: [(l * (x - 677) * K1 / .40 + .5, (1.7950 - (y * 1.0578 - 463.5) * .000398 - 1.74) / .22) for x, y in A(q)[:, :2]]
cuerno = perfil([(802, 425, 1), (790, 378, 1), (812, 331), (830, 290), (840, 260), (842, 238), (834, 222), (822, 212), (805, 205, 1), (824, 188), (847, 176), (866, 170), (881, 170, 1), (878, 181), (874, 191, 1), (887, 189), (896, 178), (892, 162, 1), (912, 142), (942, 125), (976, 114), (1012, 108), (1054, 108, 1), (1020, 129), (985, 160), (955, 198), (930, 238), (906, 284), (885, 325), (866, 360), (846, 392), (838, 425, 1)], 5)
for l in (1, -1):
    c_ = fr(cuerno, l); O.placa(plano_f, c_, .0048, .0046, bisel=.0015, redondo=.0003, celda=.0042, dorso=True, mat=PLACA, surcos=[fr(perfil([(812, 392, 1), (836, 340), (857, 285), (866, 235), (862, 205, 1), (884, 210), (912, 178), (950, 146), (1002, 122, 1), (962, 160), (928, 212), (897, 272), (866, 332), (838, 388, 1)], 4)[:-1], l)])
    for q in ([(850, 372), (872, 330), (893, 288), (916, 246), (940, 208), (968, 174), (1000, 145)],): O.tubo(plano_f.punto(*A(fr(q, l)).T, .0094), .0011, 5, GRIS, suave=26)      # nervio que recorre la hoja
banda = [(677, 436), (702, 434), (744, 428), (768, 402), (785, 376, 1), (796, 404), (822, 400), (850, 383, 1), (832, 418), (810, 453), (780, 478), (745, 495), (706, 503), (677, 505)]
media = perfil(banda, 4)[:-4]; lado_i = [(1354 - x, y) for x, y in media[::-1]]; O.placa(plano_f, fr(np.concatenate([media, lado_i[1:-1]])), .0098, .0048, bisel=.0014, redondo=.0003, celda=.0045, dorso=True, mat=MECA)
def cinta(q, r, mat, h=.0150, suave=40): O.tubo(plano_f.punto(*A(q).T, h), r, 6, mat, suave=suave)
for l in (1, -1):                                          # cenefa de acero y volutas de karakusa, con hojas entre una y otra
    cinta(fr(perfil(banda[:5], 4)[:17], l), .0017, PLACA, suave=0); cinta(fr(perfil(banda[4:8], 4)[:13], l), .0015, PLACA, suave=0); cinta(fr(perfil(banda[7:], 4)[:-4], l), .0018, PLACA, suave=0)
    for x, y, R, g0, vira in ((703, 470, 15, 200, 1), (738, 462, 16, 20, -1), (772, 444, 15, 215, 1), (797, 424, 11, 40, -1), (826, 409, 7, 200, 1)):
        a_ = np.radians(g0 + vira * np.linspace(0, 560, 26)); r_ = R * np.linspace(1, .12, 26); cinta(fr(np.stack([x + r_ * np.cos(a_), y + r_ * np.sin(a_)], 1), l), np.linspace(.0014, .0009, 5), PLACA, .0148, 0); z = A(fr([(x, y)], l)); cuentas(plano_f.punto(z[:, 0], z[:, 1], .0146), plano_f.normal(z[:, 0], z[:, 1]), .0017, PLACA)
    for q in ([(716, 482), (728, 490), (744, 484)], [(716, 444), (724, 440), (736, 442)], [(752, 470), (764, 472), (780, 464)], [(752, 440), (760, 428), (770, 420)], [(786, 446), (798, 444), (808, 434)], [(782, 402), (784, 412), (792, 414)]): cinta(fr(q, l), [.0004, .0019, .0004], PLACA, .0146, 9)
P = plano_f.punto(*A(fr([(677, 470)])).T, .0140)[0]; roseta(marco_en(P, plano_f.normal(.5, .4)), .0125, .0052, 12, PLACA); cuentas(P[None] + [0, -.0048, 0], [FRENTE], .0036, CARMIN, n=10)      # crisantemo con botón lacado
for l in (1, -1):                                          # fukigaeshi: alas curvas de acero con cenefa de cuentas y el blasón de tres aspas de la explanada
    e = [A([-l * x, y, zc(z)]) for x, y, z in ((.094, -.092, 1.790), (.148, -.114, 1.818), (.181, -.082, 1.763), (.120, -.084, 1.722))]
    def ala(s, t, e=e): s, t = s[..., None], t[..., None]; return (e[0] * (1 - s) + e[1] * s) * (1 - t) + (e[3] * (1 - s) + e[2] * s) * t + A([-l * .16, -1, .1]) * (.026 * np.sin(np.pi * s**.85) * (.75 + .25 * t)) + A([0, .010, 0]) * s**3
    w = Pano(cabeza_p, ala, A([0, -1, .1]), 80, 50); marco = lambda d: [(d * .9, d), (1 - d * .9, d), (1 - d * .9, 1 - d), (d * .9, 1 - d)]
    O.placa(w, marco(0), .0, .0046, bisel=.0014, redondo=.003, celda=.0068, dorso=True, mat=PLACA, surcos=[marco(.055) + marco(.055)[:1], marco(.155) + marco(.155)[:1]])
    remaches(w, en_linea(marco(.105), .0058, w, True), .0041, .0019, GRIS); L = A(en_linea(marco(.004), .008, w, True)); O.tubo(w.punto(*np.vstack([L, L[:1]]).T, .0024), .0026, 7, PLACA, tapas=False)
    u, vv = w.escala((.62, .5)); R = .0165; aro = lambda r, n=30: circulo((0, 0), r, n) / [u, vv] + [.62, .5]
    O.placa(w, aro(R), .0030, .0024, bisel=.0008, redondo=.0004, celda=.005, mat=MECA); L = aro(R); O.tubo(w.punto(*np.vstack([L, L[:1]]).T, .0056), .0013, 6, PLACA, tapas=False)
    for k in range(3):
        x = np.linspace(0, 1, 9); a_ = np.radians(120 * k + 150 * x); ext = np.stack([np.cos(a_), np.sin(a_)], 1) * (R * .84); inn = np.stack([np.cos(a_), np.sin(a_)], 1) * (R * (.20 + .60 * x[:, None]**.75)); O.placa(w, np.vstack([ext[:-1], inn[::-1]]) / [l * u, vv] + [.62, .5], .0050, .0024, bisel=.0008, redondo=.0010, celda=.004, mat=PLACA)
GN = 76                                                    # grados que quedan abiertos a cada lado de la cara
def nuca(g, k, t, h=0.):                                   # shikoro: cuatro filas en escalón; cada una sale por debajo de la anterior
    g, t, h = np.broadcast_arrays(A(g), A(t), A(h)); r = np.radians(g); e = .013 + .0165 * k + .017 * t + h; return np.stack([-np.sin(r) * (RX + e), OC[1] - np.cos(r) * (RY + e * .85), zc(1.738 - .0305 * k - .037 * t)], -1)
def fila(s, t, k): x = s * 34; d = x - np.floor(np.minimum(x, 33.999)); return nuca(GN + (360 - 2 * GN) * s, k, t * (1 + .05 * np.sin(np.pi * d)), .0022 * d**1.5 * paso(t, .02, .25))      # láminas pequeñas montadas, con el canto festoneado
for k in range(4):
    O.lienzo(lambda s, t: fila(s, t, k), 171, 6, .0036, MECA if k % 2 else CUERO); O.tubo(nuca(np.linspace(GN, 360 - GN, 81), k, 1.01, .0016), .0030 if k == 3 else .0019, 7, PLACA if k == 3 else GRIS); O.tubo(nuca(np.linspace(GN, 360 - GN, 81), k, .80, .0030), .0009, 5, GRIS)
    for g in np.linspace(GN + 7, 360 - GN - 7, 15):        # cordón rojo doble que cose cada fila con la de encima
        for d in (-.95, .95): O.tubo(nuca(np.full(5, g + d), k, A([.12, .17, .29, .41, .46]), A([.0010, .0044, .0050, .0050, .0014])), .0014, 6, LAZO, ry=.0012)
    if k:                                                  # rendijas de luz, por dentro y por fuera
        for g in np.linspace(GN + 13.4, 360 - GN - 13.4, 14): O.tubo(nuca(np.linspace(g - 3.1, g + 3.1, 4), k, .62, .0036), .0014, 5, NEON)
        for s0 in (.03, .085, .14, .195, .765, .82, .875, .93): O.tubo(nuca(GN + (360 - 2 * GN) * np.linspace(s0, s0 + .040, 4), k, .50, -.0050), .0020, 5, NEON)
    for l in (1, -1):                                      # cantos delanteros: una placa de acero por fila, en escalera, atada con su lazo rojo
        G = 180 + l * (180 - GN); f = lambda s, t, k=k, l=l, G=G: nuca(G, k, .55) + A([l * .0085, -.002, -.037]) * (1.50 * t - .67)[..., None] + A([l, 0, 0]) * ((s - .42) * .0200)[..., None] + A([0, -1, 0]) * (.0050 + .0012 * k + .0016 * np.sin(np.pi * s))[..., None]
        c_ = Pano(cabeza_p, f, FRENTE, 24, 40); O.placa(c_, [(0, .05), (.90, 0), (1, .95), (.12, 1)], 0, .0046, bisel=.0013, redondo=.0012, celda=.0045, dorso=True, mat=PLACA, surcos=[[(.18, .50), (.88, .46)], [(.20, .55), (.90, .51)]])
        for x in (.30, .66): O.tubo(c_.punto(np.full(5, x + .02), np.linspace(.13, .42, 5), A([.0040, .0066, .0070, .0066, .0040])), .0021, 7, LAZO)
        O.tubo(c_.punto(np.linspace(.20, .80, 5), np.linspace(.285, .265, 5), A([.0050, .0078, .0084, .0078, .0050])), .0019, 7, LAZO); remaches(c_, [(.58, .84)], .0042, .0021, GRIS)

# ------------------------------------------------------------------ MÁSCARA de acero, calcada: puente, respiradero en Y, pómulos de una pieza y ojos de luz. Sin colmillos
O.grupo = 'mascara'
cara = Cilindro(cabeza_p, [(1.55, (0, -.035, zc(1.55))), (1.83, (0, -.035, zc(1.83)))], FRENTE, FUERA, 1.585, 1.80, tope=.17, suaviza=(20, .024), planos=(0, 0, 1), na=180, nb=90)      # rostro alisado: la chapa no copia la nariz
cr = calco(cara, None, lambda y: (1280 - 15 - y / 4.231) / 660, [(500, 205), (620, 205), (760, 190), (900, 130)]); cx = lambda l, q: es(l, cr(q)); px = lambda q: [((x - 677) * 1.0578, y * 1.0578 - 63.5) for x, y in A(q)[:, :2]]; cp = lambda l, q: cx(l, px(q))
def cuencas(q): g, z = np.abs(q[:, 0]), q[:, 1]; return -.0045 * np.exp(-((g - 27) / 19)**2 - ((z - (1.7015 + .0004 * g)) / .012)**2)
O.placa(cara, simetrica([(0, 1.782), (40, 1.780), (80, 1.770), (104, 1.745), (106, 1.690), (92, 1.648), (66, 1.614), (30, 1.594), (0, 1.590)]), .0035, .0045, mat=CUERO, relieve=cuencas, celda=.007)
funda(cara, 1.60, 1.775, lambda s, t: .0035 + 0 * s, 49, 14, CUERO, 'head')
medio = lambda q: simetrica(cr(px(q))); arista = lambda alto, ancho: lambda q: alto * np.clip(1 - np.abs(q[:, 0]) / ancho, 0, 1)
O.placa(cara, medio([(677, 604), (687, 608), (698, 634), (716, 640), (728, 656), (712, 674), (697, 697), (677, 704)]), .0082, .0046, bisel=.0011, redondo=.0004, celda=.0038, mat=PLACA, relieve=arista(.0042, 9), guias=[[(0, cr(px([(677, 610)]))[0][1]), (0, cr(px([(677, 698)]))[0][1])]])      # puente: cuña de dos caras planas
O.placa(cara, medio([(677, 706), (699, 701), (724, 662), (738, 668), (706, 712), (702, 780), (700, 846), (677, 848)]), .0062, .0040, bisel=.0011, redondo=.0008, celda=.0042, mat=MECA, relieve=arista(.0050, 13), surcos=[cr(px([(688, 712), (688, 842)])), [(-x, y) for x, y in cr(px([(688, 712), (688, 842)]))]])      # respiradero
for y in np.linspace(724, 834, 7): q = cr(px([(677, y)]))[0]; O.tubo(cara.punto(np.linspace(-5.2, 5.2, 7), q[1], .0116 + .0036 * (1 - np.abs(np.linspace(-1, 1, 7)))), .0011, 5, GRIS)      # lamas
O.placa(cara, medio([(677, 860), (698, 857), (722, 868), (744, 851), (772, 850), (757, 876), (731, 901), (702, 897), (677, 896)]), .0086, .0060, bisel=.0012, redondo=.0008, celda=.0042, mat=PLACA, relieve=lambda q: .0045 * (1 - paso(np.abs(q[:, 0]), 5, 15)), surcos=[cr(px([(692, 860), (694, 894)])), [(-x, y) for x, y in cr(px([(692, 860), (694, 894)]))]])      # barbilla
for l in (1, -1):
    O.placa(cara, cp(l, perfil([(697, 613, 1), (750, 598), (798, 581), (827, 575, 1), (822, 586), (788, 601), (742, 616), (699, 627, 1)], 3)), .0074, .0024, bisel=.0008, redondo=.0004, mat=NEON, celda=.004)      # ojo: raya de luz en ángulo
    O.placa(cara, cp(l, [(684, 604), (740, 589), (792, 571), (838, 560), (862, 536), (790, 546), (720, 570), (688, 588)]), .0082, .0064, bisel=.0013, redondo=.001, celda=.005, mat=CUERO, relieve=lambda q: .0035 * paso(-q[:, 1], -1.735, -1.715))      # ceño
    O.luz(cara, cp(l, [(772, 660), (806, 660), (840, 634)]), .0072, .0016, pesos='head')
    # pómulo y carrillo, de una sola plancha facetada: ala que sube hacia la sien y quijada que baja hasta la barbilla
    filo = lambda q: .0052 * np.clip(1 - np.abs(np.abs(q[:, 0]) - 17) / 13, 0, 1) * paso(-q[:, 1], -1.690, -1.655) + .0046 * paso(q[:, 1], 1.668, 1.682)
    O.placa(cara, cp(l, [(738, 661), (770, 668), (803, 673), (831, 652), (864, 618), (870, 640), (862, 663), (831, 690), (805, 707), (786, 708), (770, 723), (757, 749), (745, 790), (737, 832), (728, 860), (704, 850), (703, 782), (706, 718), (718, 700), (731, 682)]), .0088, .0062, bisel=.0012, redondo=.0008, celda=.0040, mat=PLACA, relieve=filo, guias=[cp(l, [(742, 712), (724, 780), (716, 846)]), cp(l, [(712, 712), (782, 702)])], surcos=[cp(l, [(744, 690), (786, 694), (826, 676), (858, 646)]), cp(l, [(722, 728), (752, 724)]), cp(l, [(708, 822), (736, 812)])])
    q = A(cp(l, [(735, 700), (746, 704)])); remaches(cara, q, .0182, .0015, MECA)
    # quijada: tres chapas negras montadas y dos conductos
    for q, h, m in (([(776, 727), (806, 712), (842, 690), (866, 668), (872, 700), (846, 742), (800, 790), (760, 826), (742, 836), (752, 788), (762, 752)], .0052, CUERO), ([(840, 700), (874, 676), (878, 716), (856, 768), (822, 812), (806, 800), (836, 756)], .0086, MECA), ([(796, 798), (818, 818), (782, 852), (748, 884), (738, 872), (760, 846)], .0080, GRIS)): O.placa(cara, cp(l, q), h, .0052, bisel=.0012, redondo=.0012, celda=.0048, mat=m, surcos=[cp(l, [(846, 716), (806, 762), (768, 800)]), cp(l, [(820, 712), (780, 756)])] if m == CUERO else [cp(l, [(864, 700), (846, 756), (822, 794)])] if m == MECA else ())
    for d in (0, 13): O.tubo(cara.punto(*A(cp(l, [(786 + d, 716), (780 + d, 752), (764 + d, 794), (748 + d, 830)])).T, .0118), .0017, 7, PLACA if d else GRIS, suave=18)
    remaches(cara, cp(l, [(862, 684), (828, 800), (772, 850)]), .0136, .0019, PLACA)

# ------------------------------------------------------------------ CUELLO: tela negra ceñida que deja ver su forma, con dos chapas en rombo
O.grupo = 'cuello'; O.peso = 'cuerpo'
def gola(s, t): g = 180 - 360 * s; return cuello.punto(g, 1.520 + .105 * t, .0048 + .0022 * np.sin(np.radians(g) * 2 + t * 24) * (1 - .4 * t) + .0065 * (1 - t))
O.lienzo(gola, 61, 20, .003, TELA, cerrado=True); O.peso = {'spine_03': .45, 'neck_01': .55}
for l in (1, -1):
    O.placa(cuello, es(l, [(4, 1.508), (20, 1.552), (52, 1.592), (100, 1.602), (150, 1.600), (150, 1.574), (100, 1.572), (62, 1.556), (30, 1.518), (16, 1.500)]), .0110, .0050, mat=CUERO, celda=.009, surcos=[es(l, [(24, 1.536), (56, 1.576), (100, 1.588), (146, 1.587)])])
    O.placa(cuello, es(l, [(44, 1.552), (58, 1.584), (72, 1.568), (62, 1.540)]), .0165, .0040, bisel=.0016, redondo=.002, celda=.006, mat=PLACA)

# ------------------------------------------------------------------ PETO, calcado del recorte del torso
O.grupo = 'peto'; O.parte = tronco_p; O.peso = 'rigido'
SIL = [(170, 262), (300, 278), (400, 296), (470, 312), (560, 318), (640, 296), (720, 268), (830, 254), (940, 262)]; ty = lambda y: (1280 - 205 - y / 2.826) / 660
t_l, t_ = calco(torso_l, None, ty, SIL), calco(torso, None, ty, SIL)
def coraza(s, t): g = 180 - 360 * s; z = 1.500 - .385 * t; return torso_l.punto(g, z, .0085)
O.lienzo(lambda s, t: torso.punto(180 - 360 * s, 1.478 - .368 * t, .0055 + .0045 * paso(-(1.478 - .368 * t), -1.40, -1.30)), 91, 40, .004, CUERO, 'cuerpo', cerrado=True)
O.placa(torso_l, simetrica(t_l([(0, 216), (70, 206), (116, 186), (134, 168), (160, 178), (170, 236), (132, 250), (68, 262), (34, 288), (0, 290)])), .0150, .0065, bisel=.0024, redondo=.003, abomba=.001, surcos=[t_l([(-92, 214), (-84, 252)]), t_l([(92, 214), (84, 252)]), t_l([(-30, 226), (-28, 286)]), t_l([(30, 226), (28, 286)])])
O.placa(torso_l, simetrica(t_l([(0, 294), (28, 294), (24, 336), (0, 340)])), .0135, .0050, mat=CUERO, celda=.010)
O.placa(torso_l, simetrica(t_l([(0, 344), (24, 340), (30, 372), (26, 404), (0, 406)])), .0125, .0050, mat=CUERO, celda=.010)
O.placa(torso_l, simetrica(t_l([(0, 410), (28, 410), (46, 448), (0, 452)])), .0125, .0055, mat=CUERO, celda=.010)
O.placa(torso, simetrica(t_([(0, 456), (48, 452), (104, 476), (150, 496), (168, 530), (118, 578), (98, 566), (60, 520), (0, 508)])), .0115, .0060, mat=CUERO, celda=.012, ancho=.0040, luz=[t_([(l * 34, 518), (l * 66, 530), (l * 104, 556)]) for l in (1, -1)], surcos=[t_([(-120, 508), (-56, 482), (0, 474), (56, 482), (120, 508)])])
for q, h in (([(0, 514), (50, 524), (64, 566), (40, 598), (0, 598)], .0125), ([(0, 602), (40, 602), (66, 652), (38, 690), (0, 690)], .0115), ([(0, 694), (40, 694), (74, 726), (50, 758), (0, 758)], .0105), ([(0, 762), (52, 762), (64, 800), (54, 836), (0, 850)], .0098), ([(0, 854), (56, 840), (66, 880), (64, 944), (0, 944)], .0090)): O.placa(torso, simetrica(t_(q)), h, .0055, mat=MECA, celda=.011, redondo=.003)
for l in (1, -1):
    T, U = (lambda q, l=l: es(l, t_l(q))), (lambda q, l=l: es(l, t_(q)))
    O.placa(torso_l, T([(38, 294), (72, 268), (138, 254), (176, 242), (206, 216), (238, 236), (232, 300), (212, 334), (102, 368), (64, 350), (30, 338)]), .0130, .0060, bisel=.0022, redondo=.003, abomba=.002, mat=CUERO, ancho=.0039, luz=[T([(196, 262), (150, 258), (62, 282), (34, 330)])], surcos=[T([(140, 352), (118, 306), (166, 272)])])      # pectoral negro con su circuito
    O.placa(torso_l, T([(142, 350), (124, 308), (168, 280), (206, 292), (206, 330)]), .0198, .0014, bisel=.0007, redondo=.002, mat=GRIS)
    O.placa(torso_l, T([(256, 232), (276, 262), (278, 340), (200, 336), (220, 304), (244, 262)]), .0135, .0065, bisel=.0022, redondo=.003, mat=PLACA, surcos=[T([(270, 288), (226, 306)])])
    O.placa(torso_l, T([(278, 346), (276, 404), (222, 438), (138, 468), (58, 436), (62, 412), (102, 374), (200, 342)]), .0145, .0075, bisel=.0026, redondo=.003, abomba=.003, mat=PLACA, guias=[T([(196, 350), (142, 462)])], surcos=[T([(194, 348), (140, 420), (138, 462)]), T([(194, 348), (232, 396), (226, 430)]), T([(140, 420), (72, 416)])])      # pectoral de acero
    O.placa(torso_l, T([(40, 352), (62, 358), (60, 392), (36, 404), (30, 374)]), .0135, .0055, bisel=.0018, redondo=.002, celda=.008, mat=PLACA)
    O.luz(torso_l, T([(28, 406), (46, 440), (138, 476), (168, 524), (224, 512), (276, 452)]), .0165, .0058, pesos='rigido')
    O.placa(torso, U([(288, 412), (232, 446), (148, 478), (172, 520), (222, 504), (296, 452)]), .0120, .0050, mat=CUERO, surcos=[U([(272, 432), (190, 482)])])
    O.placa(torso, U([(298, 458), (236, 518), (172, 530), (142, 566), (148, 596), (186, 628), (232, 606), (262, 566), (312, 530), (312, 474)]), .0135, .0075, bisel=.0026, redondo=.003, abomba=.002, mat=PLACA, surcos=[U([(286, 478), (238, 536), (188, 548), (158, 580)]), U([(238, 536), (256, 562)]), U([(188, 548), (206, 612)])])      # costilla de acero
    O.placa(torso, U([(316, 536), (268, 574), (240, 610), (262, 652), (300, 684), (304, 600)]), .0110, .0065, mat=CUERO, surcos=[U([(292, 580), (284, 650)])])
    O.placa(torso, U([(68, 560), (112, 584), (136, 610), (132, 650), (74, 692), (48, 690), (70, 652), (46, 602)]), .0110, .0065, bisel=.0022, mat=GRIS, redondo=.003, surcos=[U([(118, 592), (80, 680)])])
    O.placa(torso, U([(196, 632), (142, 602), (138, 656), (84, 702), (80, 728), (62, 800), (68, 860), (72, 944), (106, 944), (112, 850), (120, 822), (150, 728), (200, 660)]), .0120, .0075, bisel=.0026, redondo=.003, mat=PLACA, surcos=[U([(146, 660), (104, 716), (84, 806), (88, 930)]), U([(120, 822), (64, 806)])])      # tirante de acero hasta el cinto
    O.placa(torso, U([(258, 656), (206, 650), (156, 732), (126, 826), (112, 944), (196, 944), (236, 830), (262, 712)]), .0085, .0060, mat=CUERO, ancho=.0039, luz=[U([(246, 684), (184, 752), (150, 850), (124, 930)]), U([(196, 672), (162, 704)])], surcos=[U([(232, 716), (196, 800), (180, 930)])])
for l in (1, -1):                                          # tornillos en las esquinas de cada plancha de acero
    remaches(torso_l, es(l, t_l([(150, 196), (156, 230), (104, 246), (48, 272)])), .0215, .0028); remaches(torso_l, es(l, t_l([(264, 372), (262, 396), (148, 448), (72, 424), (206, 352)])), .0246, .0027); remaches(torso_l, es(l, t_l([(262, 256), (266, 324)])), .0200, .0024)
    remaches(torso, es(l, t_([(300, 484), (248, 554), (158, 596), (186, 614)])), .0220, .0026); remaches(torso, es(l, t_([(190, 648), (100, 712), (74, 852), (98, 932)])), .0197, .0024)
# espalda y costados: propuesta, con el mismo lenguaje
for l in (1, -1):
    B = lambda q, l=l: es(l, q)
    O.placa(torso_l, B([(172, 1.468), (150, 1.470), (122, 1.448), (112, 1.400), (126, 1.352), (156, 1.330), (170, 1.345)]), .0120, .0070, bisel=.0026, abomba=.003, mat=PLACA, surcos=[B([(166, 1.440), (140, 1.420), (124, 1.375)]), B([(140, 1.420), (146, 1.345)])])
    O.placa(torso_l, B([(110, 1.436), (98, 1.420), (97, 1.336), (112, 1.300), (150, 1.300), (156, 1.324), (122, 1.344), (108, 1.396)]), .0100, .0060, mat=CUERO, ancho=.0039, luz=[B([(106, 1.418), (102, 1.345), (118, 1.316), (148, 1.311)])])
    for k in range(3): z = 1.292 - .056 * k; O.placa(torso, B([(171, z), (112, z + .004), (97, z - .012), (102, z - .040), (171, z - .050)]), .0110 - .001 * k, .0060, mat=(GRIS, CUERO, PLACA)[k], surcos=[B([(160, z - .014), (118, z - .012)])], luz=[B([(160, z - .034), (124, z - .030)])] if k == 1 else ())
for k in range(10): z = 1.470 - .036 * k; O.placa(torso, [(174, z), (186, z), (188.5, z - .017), (184, z - .034), (176, z - .034), (171.5, z - .017)], .0140, .0085, mat=PLACA if k % 2 else MECA, bisel=.0032, celda=.010, luz=[[(177.5, z - .017), (182.5, z - .017)]] if k % 2 == 0 else ())

# ------------------------------------------------------------------ HOMBROS: tirantes con hebilla, escamas de acero, láminas atadas y escudo del brazo
O.grupo = 'tirantes'; O.parte = yugo.parte; inicio = len(O.piezas)
yy = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
O.placa(yugo, yy(.078, .128, -.105, .118), .0045, .0050, mat=TELA)
O.placa(yugo, yy(.071, .135, -.014, .068), .0090, .0190, bisel=.0040, redondo=.005, mat=CUERO, cajas=[yy(.082, .124, -.002, .054)], ancho=.0040)
O.placa(yugo, yy(.077, .129, .073, .118), .0085, .0140, bisel=.0028, redondo=.004, mat=MECA, cajas=[yy(.085, .121, .082, .110)], ancho=.0034)
O.placa(yugo, yy(.080, .126, -.066, -.018), .0085, .0095, bisel=.0028, redondo=.004, mat=MECA, luz=[[(.088, -.030), (.118, -.030)]])
O.placa(yugo, [(.128, .100), (.168, .060), (.176, .0), (.166, -.060), (.134, -.090), (.138, .0)], .0045, .0055, mat=CUERO, surcos=[[(.150, .062), (.156, 0), (.150, -.056)]])
O.parte = tronco_p
O.espejo(inicio)
O.grupo = 'hombrera_r'; O.parte = hombro_p; O.peso = {'upperarm_r': .30, 'upperarm_twist_01_r': .30, 'clavicle_r': .40}; inicio = len(O.piezas)
O.placa(hombro, [(-.088, .060), (-.050, .098), (.050, .098), (.088, .060), (.092, -.030), (.060, -.070), (-.060, -.070), (-.092, -.030)], .0060, .0050, mat=CUERO, dorso=True, celda=.016)
for k, (b1, b0, m, h) in enumerate(((.108, .044, .070, .0135), (.062, .000, .086, .0150), (.018, -.046, .092, .0165))):      # cada escama se levanta por abajo y tapa el arranque de la siguiente
    sube = lambda q, b0=b0, b1=b1: .0250 * (1 - np.clip((q[:, 1] - b0) / (b1 - b0), 0, 1))**1.3
    O.placa(hombro, [(-m * .80, b1 - .010), (-m * .30, b1), (m * .30, b1), (m * .80, b1 - .010), (m * 1.02, b0 + .026), (m * 1.06, b0 - .004), (m * .60, b0 + .008), (m * .50, b0 - .010), (0, b0 - .016), (-m * .50, b0 - .010), (-m * .60, b0 + .008), (-m * 1.06, b0 - .004), (-m * 1.02, b0 + .026)], h, .0062, bisel=.0026, redondo=.0015, dorso=True, onda=sube, mat=PLACA, celda=.012, surcos=[[(-m * .72, b0 + .020), (-m * .2, b0 + .012), (-m * .2, b0 + .046)], [(m * .72, b0 + .020), (m * .2, b0 + .012), (m * .2, b0 + .046)]], puntos=())
    for x in (-.84, .84): O.tubo(hombro.punto(A([x * m, x * m]), A([b0 + .026, b0 + .012]), h + .0062 + .0125), .0034, 6, LAZO)
p0 = hombro.punto(-.012, .072, .010); O.tubo([p0, p0 + [-.004, 0, .026], p0 + [-.013, 0, .050], p0 + [-.030, 0, .074]], [.0090, .0085, .0060, .0008], 10, GRIS, ry=[.018, .016, .011, .0010], suave=14, arriba=(0, 1, 0))      # púa
O.tubo([p0 - [0, 0, .006], p0 + [-.002, 0, .012]], [.0135, .0118], 10, MECA, ry=[.022, .020], arriba=(0, 1, 0))
O.grupo = 'sode_r'; O.parte = brazo_p; O.peso = 'rigido'
O.placa(brazo, [(-72, .30), (-40, .25), (40, .25), (80, .30), (84, .62), (62, .80), (30, .84), (-30, .84), (-58, .80), (-78, .62)], .0105, .0055, bisel=.0024, redondo=.004, mat=CUERO, dorso=True, celda=.013, ancho=.0040, luz=[[(70, .34), (73, .61), (55, .765), (26, .80), (-26, .80), (-50, .765), (-67, .61), (-64, .34)]])
for k in range(2):
    b0 = .40 + .155 * k; onda = lambda q, b0=b0: .0090 * paso(q[:, 1], b0, b0 + .17)
    O.placa(brazo, [(-50, b0), (50, b0), (56, b0 + .165), (50, b0 + .185), (-50, b0 + .185), (-56, b0 + .165)], .0195 - .002 * k, .0060, bisel=.0022, redondo=.003, dorso=True, onda=onda, mat=PLACA if k else GRIS, celda=.012, surcos=[[(-46, b0 + .150), (46, b0 + .150)]])
    for g in (-38, -13, 13, 38):
        for d in (-3.4, 3.4): O.tubo(brazo.punto(np.full(3, g + d), np.linspace(b0 + .045, b0 + .080, 3), .0290 - .002 * k), .0030, 6, LAZO)
O.espejo(inicio)

# ------------------------------------------------------------------ BRAZOS: manga ceñida, guantelete en filo y mano de acero
O.grupo = 'manga_r'; O.peso = 'cuerpo'; inicio = len(O.piezas)
funda(brazo, .10, 1.02, lambda s, t: .0050 + .0030 * np.sin(t * 30 + 2.2 * np.sin(s * math.tau)) * paso(t, .45, .8), 37, 34, TELA)
funda(ante, -.06, 1.0, lambda s, t: .0045 + .0028 * np.sin(t * 40 + 2 * np.sin(s * math.tau)) * (1 - paso(t, .10, .25)), 37, 30, TELA)
O.grupo = 'guantelete_r'; O.peso = 'rigido'
O.placa(ante, [(-56, .30), (-46, .10), (-20, -.03), (6, -.10), (30, -.02), (48, .12), (52, .50), (40, .92), (-36, .92), (-52, .55)], .0105, .0080, bisel=.0030, redondo=.004, abomba=.002, dorso=True, mat=PLACA, celda=.011, relieve=lambda q: .0085 * np.clip(1 - np.abs(q[:, 0]) / 40, 0, 1) + .0150 * paso(-q[:, 1], -.14, .10), guias=[[(4, -.06), (2, .88)]], surcos=[[(-34, .10), (-26, .42), (-30, .86)], [(34, .10), (26, .36), (30, .86)], [(26, .36), (-26, .42)]])
O.placa(ante, [(56, .20), (92, .12), (124, .20), (120, .55), (98, .92), (46, .92), (56, .52)], .0085, .0065, mat=CUERO, celda=.011, ancho=.0039, luz=[[(68, .24), (70, .44), (60, .62), (58, .86)], [(98, .26), (98, .46)], [(92, .60), (84, .82)]])
O.placa(ante, [(-60, .22), (-96, .12), (-126, .20), (-122, .55), (-98, .92), (-42, .92), (-57, .55)], .0085, .0065, mat=CUERO, celda=.011, ancho=.0039, luz=[[(-72, .26), (-74, .50), (-62, .66), (-54, .86)], [(-100, .28), (-98, .52)]])
O.placa(ante, [(128, .20), (232, .20), (236, .55), (260, .92), (100, .92), (124, .55)], .0065, .0050, mat=MECA, surcos=[[(138, .36), (222, .36)], [(134, .54), (226, .54)], [(124, .72), (238, .72)]])
for b, r in ((.955, .0056), (.990, .0060)): O.tubo(ante.punto(np.linspace(-180, 180, 37), b, .0085), r, 8, CUERO, pesos={'lowerarm_twist_01_r': .6, 'hand_r': .4}, tapas=False)
O.peso = 'hand_r'; mano.parte = brazo_p
O.placa(mano, [(-60, .10), (0, .04), (58, .10), (68, .48), (62, .72), (-62, .72), (-68, .48)], .0060, .0060, bisel=.0022, redondo=.003, abomba=.002, celda=.007, mat=PLACA, surcos=[[(-24, .10), (-26, .70)], [(22, .10), (24, .70)]])
for g in (-48, -17, 16, 47): O.placa(mano, [(g - 13, .76), (g + 13, .76), (g + 14, .98), (g, 1.04), (g - 14, .98)], .0060, .0070, bisel=.0022, redondo=.002, celda=.006, mat=PLACA, relieve=lambda q, g=g: .003 * np.clip(1 - np.abs(q[:, 0] - g) / 12, 0, 1))
for d in DEDOS:
    for k in (1, 2, 3):
        if d == 'thumb' and k == 1: continue
        h0, h1 = H[f'{d}_0{k}_r'], COLA[f'{d}_0{k}_r']; q = uni(np.cross(h1 - h0, pulgar if d != 'thumb' else dorso)); q = q * np.sign(np.dot(q, dorso)) if d != 'thumb' else uni(pulgar - uni(h1 - h0) * np.dot(pulgar, uni(h1 - h0)))
        c = Cilindro(C.parte(d, lado='r'), [(0, h0), (1, h1)], q, np.cross(q, h1 - h0) * np.sign(np.dot(np.cross(q, h1 - h0), pulgar) or 1), -.2, 1.2, tope=.022, suaviza=(12, .003), na=36, nb=16)
        O.placa(c, [(-58, .04), (58, .04), (62, .5), (44, .92), (-44, .92), (-62, .5)], .0020, .0036, celda=.006, bisel=.0013, redondo=.002, mat=PLACA if k < 3 else GRIS, pesos=f'{d}_0{k}_r')
O.peso = 'rigido'; remaches(ante, [(-44, .50), (40, .50), (-30, .86), (34, .86)], .0190, .0026)
O.espejo(inicio)

# ------------------------------------------------------------------ CINTO a rayas con su nudo, bolsas y dos empuñaduras cortas
O.grupo = 'cinto'; O.parte = tronco_p; O.peso = {'pelvis': .5, 'spine_01': .5}
def banda(z0, z1, h, mat, ns=73): O.lienzo(lambda s, t: torso.punto(180 - 360 * s, z1 + (z0 - z1) * t, h + .0025 * np.sin(np.pi * t)), ns, 6, .003, mat, cerrado=True)
banda(1.056, 1.132, .0170, CUERO); banda(1.101, 1.123, .0205, CLARO); banda(1.066, 1.088, .0205, CLARO)
nudo = torso.punto(0, 1.094, .030)
def cabo(pts, r, mat, ry): O.tubo([nudo + A(q) for q in pts], r, 10, mat, ry=ry, suave=16, arriba=(0, -1, 0))
for l in (1, -1):
    for d, mat in ((-.0105, CLARO), (.0, CUERO), (.0105, CLARO)):      # dos vueltas cruzadas, cada una de tres tiras
        cabo([(l * .074, .010, .012 * l + d), (l * .036, -.004 - .006 * (l > 0), .012 * l + d), (0, -.012 - .008 * (l > 0), d), (-l * .034, -.006, -.020 * l + d), (-l * .058, .000, -.034 * l + d)], .0062, mat, .0052)
O.tubo([nudo + [.0, -.014, .026], nudo + [.004, -.026, .010], nudo + [.004, -.026, -.010], nudo + [0, -.014, -.026]], .014, 10, CLARO, ry=.006, suave=12, arriba=(0, -1, 0))
inicio = len(O.piezas); O.grupo = 'bolsas'; O.peso = {'pelvis': .75, 'spine_01': .25}
for g, w, h, d, sz in ((58, .078, .096, .040, 1.082), (100, .066, .090, .036, 1.080)):
    P, N = torso.punto(g, sz, .0190), uni(torso.normal(g, sz) * [1, 1, 0]); M = marco_en(P, N); bloque(M, w, h, d, CUERO, .011)
    M2 = marco_en(P + N * (d - .004) + ARRIBA * h * .17, N); bloque(M2, w + .004, h * .62, .0075, MECA, .012); M3 = marco_en(P + N * (d + .002) - ARRIBA * h * .08, N); bloque(M3, .015, .012, .0050, PLACA, .003); bloque(marco_en(P + N * (d + .001) - ARRIBA * h * .20, N), .010, .026, .0036, GRIS, .003)
for g, s in ((82, 1.),):
    P, N = torso.punto(g, 1.040, .030), uni(torso.normal(g, 1.04) * [1, 1, 0]); d = uni(N * .62 - ARRIBA * .78); O.tubo([P, P + d * .105], [.0125, .0115], 12, MECA)
    for k in range(5): O.tubo([P + d * (.018 + k * .017), P + d * (.026 + k * .017)], .0140, 12, CUERO)
    for k in (.004, .100): O.tubo([P + d * k, P + d * (k + .008)], .0155, 12, PLACA)
O.espejo(inicio)

# ------------------------------------------------------------------ KUSAZURI: faldones de láminas atadas. En el combate son tela viva
O.grupo = 'kusazuri'; O.parte = tronco_p; O.peso = {'pelvis': 1.}; inicio = len(O.piezas)
def faldon(g0, g1, largo, base, vuelo, filas, lazos, claros=(), fin='', z0=1.052):
    """filas de una sola lámina curva; cada una cuelga de la de arriba por dentro"""
    f = falda(g0, g1, largo, base, vuelo, z0=z0); c = Pano(tronco_p, f, lambda P: P - A([0, .0, 0]) * 1 - np.stack([0 * P[..., 0], 0 * P[..., 0] + .02, P[..., 2]], -1), 70, 40); n = filas; paso_ = 1 / n
    O.lienzo(lambda s, t: f(.02 + .96 * s, .97 * t, -.004), 26, 18, .003, TELA)
    for k in range(n):
        t0, t1 = k * paso_ - (.10 * paso_ if k else 0), (k + 1) * paso_ + .10 * paso_ * (k < n - 1); an = .035 * (1 - k / max(1, n - 1)); ult = k == n - 1; onda = lambda q, t0=t0, t1=t1: .0075 * np.clip((q[:, 1] - t0) / (t1 - t0), 0, 1)
        L = [[(.055, t0 + (t1 - t0) * .46), (.055, t1 - .040), (.36, t1 - .040)], [(.945, t0 + (t1 - t0) * .46), (.945, t1 - .040), (.64, t1 - .040)]] if ult and fin == 'L' else ()
        O.placa(c, [(an, t0), (1 - an, t0), (1 - an * .6, t1), (an * .6, t1)], .0020 + .0012 * k, .0052, bisel=.0020, redondo=.003, dorso=True, onda=onda, mat=(PLACA if k in claros else GRIS if ult else CUERO), celda=.013, luz=L, ancho=.0043, surcos=[] if L else [[(.06, t1 - .10 * paso_ - .008), (.94, t1 - .10 * paso_ - .008)]])
        for j in range(lazos):                             # trenza negra que baja y nudo rojo doble en cada lámina
            s = .09 + .82 * j / (lazos - 1); ht = lambda t, k=k, t0=t0, t1=t1: .0020 + .0012 * k + .0055 + .0075 * np.clip((A(t) - t0) / (t1 - t0), 0, 1); tt = np.linspace(t0 + (t1 - t0) * (.16 if k else .05), t0 + (t1 - t0) * (.34 if k else .50), 3); e = .0085 / float(c.escala((s, t0))[0])
            for d in (-e, e): O.tubo(c.punto(np.full(3, s + d), tt, ht(tt) + .0012), .0046, 6, LAZO)
            if not ult: tt = np.linspace(t0 + (t1 - t0) * (.42 if k else .56), t1 - .02, 4); [O.tubo(c.punto(np.full(4, s + d * .9), tt, ht(tt) + .0002), .0030, 5, MECA) for d in (-e, 0, e)]
    return c
def liso(g0, g1, largo, base, vuelo, z0=1.052, marco=True, mat=CUERO):
    """escudo negro de una pieza con el circuito en el canto"""
    c = Pano(tronco_p, falda(g0, g1, largo, base, vuelo, z0=z0), lambda P: P - np.stack([0 * P[..., 0], 0 * P[..., 0] + .02, P[..., 2]], -1), 60, 40); O.placa(c, [(0, 0), (1, 0), (1, .93), (.94, 1), (.06, 1), (0, .93)], 0, .0060, bisel=.0024, redondo=.004, dorso=True, mat=mat, celda=.015, ancho=.0040, luz=[[(.86, .30), (.93, .36), (.93, .945), (.10, .945)], [(.80, .06), (.76, .20)]] if marco > 0 else [[(.14, .30), (.07, .36), (.07, .945), (.90, .945)], [(.20, .06), (.24, .20)]], surcos=[[(.10, .84), (.90, .84)]]); return c
faldon(-19, 19, .255, .0340, .034, 5, 5, fin='L')           # el del centro
for l in (1, -1):
    m = lambda x, y: (x, y) if l > 0 else (-y, -x)
    liso(*m(27, 74), .395, .0160, .040, marco=-l); faldon(*m(37, 88), .285, .0330, .070, 5, 3, claros=(0, 1, 2), fin='L'); liso(*m(62, 104), .345, .0230, .062, marco=-l)
    faldon(*m(112, 160), .300, .0300, .066, 5, 3, claros=(1, 3), fin='L')
faldon(164, 196, .330, .0260, .060, 5, 3, fin='L')
repesa(inicio, pesa_falda)

# ------------------------------------------------------------------ PIERNAS: pantalón negro, muslera, rodillera y greba
O.grupo = 'pantalon'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def pernera(s, t): g = s * 360; b = .02 + 1.02 * t; r = np.radians(g); return muslo.punto(g, b, curva(b, [(0, .004), (.3, .010), (.7, .017), (.92, .015), (1.05, .006)]) + (.0034 * np.sin(b * 30 + 2.4 * np.sin(r)) + .0022 * np.sin(r * 9 + 4 * b)) * paso(b, .2, .6))
O.lienzo(pernera, 49, 34, .003, TELA, cerrado=True); funda(pierna, -.10, .98, .0050, 41, 26, TELA)
O.grupo = 'muslera_r'; O.peso = 'rigido'
O.placa(muslo, [(66, .22), (100, .16), (128, .30), (134, .56), (118, .72), (92, .66), (72, .50)], .0165, .0065, bisel=.0026, redondo=.004, mat=GRIS, surcos=[[(82, .28), (102, .40), (98, .62)], [(102, .40), (126, .44)]], ancho=.0040, luz=[[(74, .28), (78, .46)]])
O.placa(muslo, [(64, .70), (96, .70), (122, .77), (150, .70), (152, .82), (122, 1.0), (96, .95), (66, .84)], .0175, .0080, bisel=.0030, redondo=.004, abomba=.003, mat=PLACA, surcos=[[(98, .72), (108, .84), (100, .93)], [(108, .84), (148, .78)]], puntos=())
O.placa(muslo, [(56, .24), (20, .20), (-20, .24), (-24, .70), (0, .86), (40, .84), (56, .70)], .0150, .0060, mat=CUERO, surcos=[[(40, .30), (30, .76)]], ancho=.0040, luz=[[(-8, .32), (-8, .66), (12, .78)]])
O.placa(muslo, [(-60, .20), (-120, .20), (-124, .70), (-90, .86), (-52, .72)], .0150, .0060, mat=MECA, surcos=[[(-90, .26), (-90, .78)]])
O.grupo = 'greba_r'; O.peso = {'calf_r': .78, 'thigh_twist_02_r': .22}
O.placa(rodilla, [(44, -.17), (74, -.235), (98, -.235), (128, -.18), (144, -.10), (136, -.02), (112, .055), (70, .055), (48, -.02), (36, -.10)], .0170, .0085, bisel=.0036, redondo=.004, abomba=.004, dorso=True, mat=PLACA, celda=.011, relieve=lambda q: .0065 * np.clip(1 - np.abs(q[:, 0] - 88) / 34, 0, 1), guias=[[(86, -.22), (86, .045)]], surcos=[[(76, -.225), (66, -.14), (72, .04)], [(98, -.225), (108, -.14), (106, .04)], [(66, -.14), (108, -.14)], [(108, -.14), (138, -.10)], [(66, -.14), (42, -.10)]])
O.placa(rodilla, [(112, -.225), (130, -.185), (124, -.150), (108, -.170)], .0275, .0025, bisel=.0010, redondo=.002, mat=MECA, celda=.007); O.placa(rodilla, [(62, -.215), (48, -.180), (52, -.150), (68, -.170)], .0275, .0025, bisel=.0010, redondo=.002, mat=MECA, celda=.007)
O.placa(pierna, [(148, -.13), (178, -.12), (196, .0), (176, .09), (116, .085), (140, .0)], .0110, .0060, mat=CUERO, dorso=True, ancho=.0040, luz=[[(150, .0), (138, .040), (122, .065)]]); O.placa(pierna, [(34, -.13), (2, -.12), (-14, .0), (6, .09), (62, .085), (44, .0)], .0110, .0060, mat=CUERO, dorso=True, ancho=.0040, luz=[[(26, -.04), (30, .03), (44, .065)]])
O.peso = 'rigido'
O.placa(pierna, [(48, .115), (70, .150), (106, .150), (130, .115), (150, .100), (156, .150), (136, .235), (140, .40), (128, .78), (54, .78), (42, .40), (44, .235), (24, .150), (30, .100)], .0110, .0080, bisel=.0032, redondo=.004, abomba=.002, mat=PLACA, celda=.012, relieve=lambda q: .0085 * np.clip(1 - np.abs(q[:, 0] - 88) / 40, 0, 1) * paso(q[:, 1], .10, .20), guias=[[(88, .16), (88, .77)]], surcos=[[(72, .24), (70, .77)], [(104, .24), (106, .77)], [(152, .130), (118, .215), (106, .30)], [(28, .130), (60, .215), (70, .30)], [(72, .45), (104, .45)]])
O.placa(pierna, [(66, .090), (110, .090), (122, .150), (108, .220), (96, .285), (80, .285), (68, .220), (54, .150)], .0205, .0060, bisel=.0024, redondo=.003, dorso=True, mat=CUERO, celda=.010, surcos=[[(76, .13), (100, .13), (96, .24), (80, .24), (76, .13)]])
O.placa(pierna, [(80, .285), (96, .285), (99, .44), (94, .465), (82, .465), (77, .44)], .0240, .0028, bisel=.0010, redondo=.002, mat=GRIS, celda=.009)
O.placa(pierna, [(162, .115), (206, .125), (212, .45), (200, .78), (134, .78), (146, .42), (142, .245)], .0085, .0065, mat=CUERO, celda=.013, ancho=.0041, luz=[[(168, .135), (166, .205), (150, .255), (150, .325)], [(152, .37), (143, .72)], [(166, .40), (162, .50)], [(158, .66), (156, .72)]], surcos=[[(190, .16), (194, .45), (184, .74)]])
O.placa(pierna, [(18, .115), (-26, .125), (-32, .45), (-20, .78), (48, .78), (36, .42), (38, .245)], .0085, .0065, mat=CUERO, celda=.013, ancho=.0041, luz=[[(12, .135), (14, .205), (30, .255), (30, .325)], [(28, .37), (39, .72)], [(14, .40), (18, .50)]], surcos=[[(-10, .16), (-14, .45), (-4, .74)]])
O.placa(pierna, [(-34, .12), (-90, .10), (-146, .12), (-152, .45), (-156, .78), (-24, .78), (-38, .45)], .0075, .0065, mat=MECA, celda=.013, ancho=.0040, luz=[[(-90, .16), (-90, .34)], [(-90, .60), (-90, .72)]], surcos=[[(-60, .16), (-64, .50), (-50, .74)], [(-120, .16), (-116, .50), (-130, .74)]])
O.placa(pierna, [(30, .79), (58, .765), (88, .80), (118, .765), (150, .79), (158, .875), (118, .86), (88, .885), (58, .86), (22, .875)], .0125, .0075, bisel=.0028, redondo=.003, dorso=True, mat=PLACA, celda=.010, surcos=[[(66, .79), (64, .855)], [(110, .79), (112, .855)]])
O.placa(pierna, [(162, .79), (270, .78), (378, .79), (374, .865), (270, .87), (166, .865)], .0100, .0055, mat=CUERO, celda=.013)
remaches(pierna, [(62, .74), (118, .74), (58, .42), (122, .42), (50, .16), (130, .16)], .0196, .0028)
O.espejo(inicio)

# ------------------------------------------------------------------ BOTAS: caña negra, cintas de acero y suela gruesa
O.grupo = 'bota_r'; O.parte = pie_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
O.lienzo(lambda s, t: bota(s * -360, -.045 + 1.21 * t), 41, 28, .003, CUERO, cerrado=True); desde = len(O.piezas); pon_suela(PLACA); pon_suela(MECA); q = O.piezas[-1]; q['V'][:, 2] *= .42; q['V'][:, :2] = q['V'][:, :2].mean(0) + (q['V'][:, :2] - q['V'][:, :2].mean(0)) * 1.012
O.lienzo(lambda s, t: pierna.punto(180 - 360 * s, .84 + .17 * t, .0100 + .0030 * np.sin(t * 16)), 41, 12, .003, TELA, {'calf_twist_01_r': .5, 'foot_r': .5}, pierna_p, cerrado=True)
O.peso = 'foot_r'
for b0, b1, h, mat in ((.27, .39, .0110, PLACA), (.40, .50, .0065, CUERO), (.52, .63, .0095, PLACA)): O.placa(calzado, [(-84, b0 + .08), (-36, b0 + .015), (0, b0), (36, b0 + .015), (84, b0 + .08), (90, b1 + .06), (38, b1 + .015), (0, b1), (-38, b1 + .015), (-90, b1 + .06)], h, .0055, celda=.010, bisel=.0022, redondo=.003, mat=mat, surcos=[[(-24, b0 + .02), (-26, b1)], [(24, b0 + .02), (26, b1)]] if mat == PLACA else ())
for l in (1, -1): O.luz(calzado, es(l, [(62, .475), (44, .515), (36, .60)]), .0088, .0036); O.placa(calzado, es(l, [(96, .16), (70, .30), (92, .44), (100, .66), (128, .60), (130, .20)]), .0040, .0055, celda=.010, mat=GRIS, surcos=[es(l, [(104, .26), (112, .56)])])
O.peso = {'foot_r': .35, 'ball_r': .65}; O.placa(calzado, [(-92, .76), (-40, .70), (0, .69), (40, .70), (92, .76), (80, .95), (38, 1.07), (0, 1.10), (-38, 1.07), (-80, .95)], .0030, .0058, celda=.009, bisel=.0024, mat=PLACA, surcos=[[(-34, .71), (-30, .90), (0, .96), (30, .90), (34, .71)], [(-30, .90), (-70, .95)], [(30, .90), (70, .95)]])
O.peso = 'foot_r'; talon = Cilindro(pie_p, [(0, (H['foot_r'][0], ytob, .0)), (.10, (H['foot_r'][0], ytob, .10 * kt))], FUERA, FRENTE, .012, .098, tope=.10, suaviza=(10, .010), planos=(0, 0, 1), na=72, nb=30)
O.placa(talon, [(20, .026), (0, .062), (-24, .088), (-90, .094), (-156, .088), (-180, .062), (-200, .026)], .0120, .0065, celda=.011, bisel=.0026, mat=PLACA, ancho=.0039, luz=[[(-76, .072), (-104, .072)]], surcos=[[(-58, .03), (-58, .085)], [(-122, .03), (-122, .085)]])
O.espejo(inicio)

# ------------------------------------------------------------------ TRAJE: el cuerpo aprobado, en negro
nv = A([v.normal[:] for v in cuerpo.data.vertices]); pies = W[:, [nombres.index(x) for x in ('foot_r', 'foot_l', 'ball_r', 'ball_l')]].sum(1) > .60
tapada = (W[:, nombres.index('head')] > .5) & ((C.V[:, 2] > zc(1.632)) | ((C.V[:, 1] < -.080) & (C.V[:, 2] > zc(1.572))))                # la cabeza va entera bajo el casco y la máscara
O.pon(C.V + nv * .0012, [f for f in C.F if not all(pies[i] for i in f) and not any(tapada[i] for i in f)], TRAJE, W, grupo='traje')
K = None                                                   # en el combate empuña la katana común de acero: así el filo rojo sigue avisando solo del golpe que no se para
