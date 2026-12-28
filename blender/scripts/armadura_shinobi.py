"""Diseño del enemigo: shinobi de laca granate y telas azul noche, según la lámina del usuario. No lleva neón: es del jugador.

El lado derecho se dibuja y el izquierdo es su espejo, salvo lo que en la lámina va a un solo lado: el saquito con la etiqueta,
la cola del pañuelo, los nudos de la cintura y la katana de la espalda. La espalda no se ve en la lámina: es propuesta.
"""
from armadura_patrones import *
K = None
simetrica = lambda m: m + [(-x, y) for x, y in m[::-1] if x > 0]
def filas(*r):
    """tela que pasa por varias filas; cada una lleva de s a puntos"""
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); P = np.stack([q(s) for q in r]); n = len(r); x = np.clip(t * (n - 1), 0, n - 1.0001); i = np.floor(x).astype(int); u = (x - i)[..., None]
        def fila(k): return np.take_along_axis(P, np.clip(k, 0, n - 1)[None, ..., None], 0)[0]
        a, b, c, d = fila(i - 1), fila(i), fila(i + 1), fila(i + 2); return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
    return f
def mezcla_pesos(*tr):
    """pesos que cambian con la altura: [(z, {hueso: peso})] de abajo arriba"""
    Z = A([q[0] for q in tr]); M = np.zeros((len(tr), len(nombres)))
    for i, (_, d) in enumerate(tr):
        for k, w in d.items(): M[i, nombres.index(k)] = w
    return lambda V: np.stack([np.interp(zi(V[:, 2]), Z, M[:, j]) for j in range(len(nombres))], 1)
def nudo(c, r, eje, vueltas=4, mat=CUERDA, pesos=None, gordo=.0052):
    """vueltas de cuerda apretadas alrededor de `eje`, con un remate arriba"""
    eje = uni(eje); x = uni(np.cross(eje, (0, 1, .1))); y = np.cross(eje, x); g = np.linspace(0, math.tau, 13)
    for k in range(vueltas): O.tubo(A(c) + eje * ((k - (vueltas - 1) / 2) * gordo * 1.75) + (x * np.cos(g)[:, None] + y * np.sin(g)[:, None]) * (r * (1 + .06 * math.sin(k * 2.3))), gordo, 6, mat, pesos, tapas=False)
def bola(c, r, mat, pesos=None): O.tubo([A(c) + [0, 0, r * k] for k in (1., .80, .35, -.25, -.75, -1.)], [r * k for k in (.25, .72, 1., 1.02, .70, .25)], 9, mat, pesos)

# ------------------------------------------------------------------ CAPUCHA, VISERA Y MÁSCARA
O.grupo = 'capucha'; O.parte = cabeza_p; O.peso = 'head'
craneo = Globo(cabeza_p, (0, -.030, zc(1.715))); vuelta = lambda s: 180 - 360 * A(s)
def capucha(s, t):
    g = vuelta(s); fin = 66 + 34 * paso(np.abs(g), 48, 82); b = 3 + (fin - 3) * t; return craneo.punto(g, b, .0095 + .0030 * np.sin(np.radians(g) * 5 + t * 5) * t * (1 - .5 * t) + .0022 * np.sin(t * 17 + 1.4 * np.sin(np.radians(g) * 2)) * t)
O.lienzo(capucha, 73, 26, .003, TELA, cerrado=True); O.tubo([craneo.punto(0, 3, .0095) + [0, .004, -.004], craneo.punto(0, 3, .0100) + [0, .004, .002]], [.010, .004], 10, TELA)
O.lienzo(lambda s, t: cara.punto(64 + 232 * A(s), 1.735 - .150 * A(t), .0095 + .0035 * np.sin(A(s) * 21 + 4 * A(t)) * A(t) + .0040 * np.sin(np.pi * A(t))), 49, 14, .003, TELA)      # la nuca y las sienes
def cinta_frente(s, t): g = vuelta(s); return cara.punto(g, 1.748 - .034 * A(t) + .010 * np.cos(np.radians(g)), .0135 + .0035 * np.sin(np.pi * A(t)) + .0012 * np.sin(A(t) * 14 + np.radians(g) * 3))
O.lienzo(cinta_frente, 73, 7, .003, TELA, cerrado=True)

O.grupo = 'visera'
arco = lambda g, z0, z1, m=62: z1 - (z1 - z0) * (abs(g) / m)**2.2
O.placa(craneo, [(-57, 66), (-50, 56), (-34, 47), (0, 42.5), (34, 47), (50, 56), (57, 67), (34, 65), (0, 64), (-34, 65)], .0165, .0062, bisel=.0022, redondo=.006, abomba=.004, celda=.009, surcos=[[(-46, 60.5), (-28, 51), (0, 47), (28, 51), (46, 60.5)]])
O.placa(craneo, [(9 * math.cos(k / 16 * math.tau), 53.6 + 6.4 * math.sin(k / 16 * math.tau)) for k in range(16)], .0260, .0028, bisel=.0012, redondo=.0005, mat=MECA, celda=.004)       # el disco de la frente
O.placa(craneo, [(5.6 * math.cos(k / 14 * math.tau), 53.6 + 4.0 * math.sin(k / 14 * math.tau)) for k in range(14)], .0283, .0014, bisel=.0006, redondo=.0005, mat=PLACA, celda=.004)
O.placa(cara, simetrica([(0, 1.7760), (28, 1.7735), (50, 1.7640), (64, 1.7510), (66, 1.7320), (52, 1.7305), (36, 1.7302), (18, 1.7308), (0, 1.7290)]), .0135, .0062, bisel=.0022, redondo=.003, abomba=.003, celda=.008, surcos=[[(-60, 1.7365), (-30, 1.7352), (0, 1.7340), (30, 1.7352), (60, 1.7365)]])
for g in (-50, -31, -11, 11, 31, 50): bola(cara.punto(g, 1.7440 - .0035 * (g / 50)**2, .0212), .0034, MECA)
for l in (1, -1):                                          # carrillera: baja de la visera a la quijada, con el canto claro
    s = lambda q: [(l * x, y) for x, y in q]
    O.placa(cara, s([(57, 1.7480), (76, 1.7440), (84, 1.7180), (82, 1.6780), (68, 1.6420), (48, 1.6120), (36, 1.6060), (40, 1.6230), (53, 1.6460), (62, 1.6800), (61, 1.7180)]), .0140, .0060, bisel=.0024, redondo=.004, celda=.008, surcos=[s([(72, 1.7340), (76, 1.7000), (68, 1.6620), (50, 1.6260)])], puntos=())
    for g, z in ((66, 1.6560), (54, 1.6310), (76, 1.7260)): bola(cara.punto(l * g, z, .0212), .0034, MECA)
    O.tubo(cara.punto(l * A([85, 87, 85, 74, 56, 40]), A([1.742, 1.712, 1.676, 1.640, 1.609, 1.600]), .0150), .0028, 6, CUERDA, suave=16)
O.grupo = 'mascara'                                        # paño ceñido de la nariz al mentón y barbera de cuero lacado
def antifaz(s, t): g = -72 + 144 * A(s); alto = 1.7000 + .0060 * np.exp(-(g / 10)**2) + .0040 * (g / 72)**2; z = alto - (alto - 1.592) * A(t); return cara.punto(g, z, .0065 + .0125 * np.exp(-(g / 8.5)**2 - ((z - 1.674) / .014)**2) + .0030 * np.exp(-(g / 9)**2) * (1 - A(t)) + .0012 * np.sin(A(t) * 15 + np.radians(g) * 2.5) * np.sin(np.pi * A(t)))
O.lienzo(antifaz, 45, 16, .0028, TELA)
O.placa(cara, simetrica([(0, 1.6200), (16, 1.6215), (34, 1.6290), (44, 1.6240), (36, 1.6040), (18, 1.5930), (0, 1.5905)]), .0095, .0055, bisel=.0020, redondo=.003, celda=.007, surcos=[[(-34, 1.6205), (-15, 1.6135), (0, 1.6125), (15, 1.6135), (34, 1.6205)]])
for g in (-30, 30): bola(cara.punto(g, 1.6150, .0165), .0032, MECA)
O.tubo(cara.punto(np.linspace(-26, 26, 9), 1.6030 + .0035 * (np.linspace(-1, 1, 9))**2, .0165), .0022, 6, CUERDA)
O.grupo = 'ojos'                                           # mirada dura: párpado bajo, iris oscuro
for l in (1, -1):
    s = lambda q: [(l * x, y) for x, y in q]
    O.placa(cara, s([(9.5, 1.7105), (15, 1.7150), (21, 1.7175), (27, 1.7160), (22, 1.7105), (15, 1.7088)]), .0012, .0014, bisel=.0006, redondo=.0006, mat=CUERDA, celda=.004)
    O.placa(cara, s([(17.5 + 3.0 * math.cos(k / 12 * math.tau), 1.7127 + .0040 * math.sin(k / 12 * math.tau)) for k in range(12)]), .0026, .0008, bisel=.0004, redondo=.0003, mat=TRAJE, celda=.004)
    O.tubo(cara.punto(l * A([7, 12, 18, 24, 30]), A([1.7125, 1.7172, 1.7195, 1.7195, 1.7165]), .0030), .0019, 5, TRAJE)      # pestaña
    O.tubo(cara.punto(l * A([5, 12, 20, 29]), A([1.7190, 1.7230, 1.7275, 1.7300]), .0030), [.0016, .0030, .0030, .0012], 6, TRAJE)      # ceja en V

# ------------------------------------------------------------------ PAÑUELO del cuello y su cola, que descansa sobre el hombro izquierdo
O.grupo = 'panuelo'
pesa_cuello = mezcla_pesos((1.46, {'spine_03': 1}), (1.52, {'spine_03': .7, 'neck_01': .3}), (1.575, {'neck_01': .8, 'head': .2}), (1.62, {'head': 1}))
rueda = lambda ro, h, fase: lambda s: yugo.punto(ro * np.sin(np.radians(vuelta(s))), ro * 1.04 * np.cos(np.radians(vuelta(s))), h + .003 * np.sin(np.radians(vuelta(s)) * 6 + fase))
aro_c = lambda z, h, fase, sube=0.: lambda s: cuello.punto(vuelta(s), z + sube * np.cos(np.radians(vuelta(s))), h + .0035 * np.sin(np.radians(vuelta(s)) * 4 + fase))
O.lienzo(filas(aro_c(1.618, .010, 0), aro_c(1.600, .020, .6), aro_c(1.580, .019, 1.4), aro_c(1.562, .028, 2.2, -.004), aro_c(1.542, .026, 3.1, -.004), aro_c(1.524, .035, 4.0), rueda(.098, .019, 1.), rueda(.118, .010, 2.)), 73, 34, .004, TELA, pesa_cuello, cerrado=True)
pl = lambda s, k=.0050: k * np.sin(A(s) * math.tau * 3.6 + .5)
pesa_cola = mezcla_pesos((1.40, {'spine_03': 1}), (1.50, {'spine_03': .75, 'clavicle_l': .25}), (1.56, {'spine_03': .45, 'neck_01': .55}), (1.61, {'neck_01': .4, 'head': .6}), (1.66, {'head': 1}))
cola = filas(lambda s: cara.punto(-(146 - 34 * s), 1.728, .0165 + pl(s, .0015)), lambda s: cara.punto(-(140 - 40 * s), 1.672, .0270 + pl(s, .003)), lambda s: cara.punto(-(132 - 44 * s), 1.615, .0360 + pl(s, .004)),
             lambda s: yugo.punto(-(.112 - .050 * s), .012 + .030 * s, .046 + pl(s)), lambda s: yugo.punto(-(.128 - .066 * s), .080 + .014 * s, .036 + pl(s)), lambda s: torso_l.punto(-(47 - 27 * s), 1.425, .043 + pl(s, .006)), lambda s: torso_l.punto(-(48 - 30 * s), 1.375, .045 + pl(s, .007)), lambda s: torso_l.punto(-(48 - 31 * s), 1.322 + .006 * np.sin(s * 9), .045 + pl(s, .008)))
O.lienzo(cola, 34, 34, .0035, TELA, pesa_cola)

# ------------------------------------------------------------------ CHAQUETA: mangas anchas hasta el brazal
O.grupo = 'manga_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.05, 1.6, tope=.13, suaviza=(12, .014))
def manga(s, t):
    g = A(s) * 360; b = .05 + 1.27 * A(t); r = np.radians(g); h = curva(b, [(.05, .006), (.30, .011), (.55, .019), (.80, .030), (.98, .026), (1.12, .032), (1.24, .017), (1.32, .006)]); k = paso(b, .45, .75) * (1 - .7 * paso(b, 1.18, 1.32))
    return manga_c.punto(g, b, h + k * (.0042 * np.sin(b * 27 + 1.7 * np.sin(r + .6)) + .0032 * np.sin(b * 47 - 2.2 * np.sin(r * 2)) + .0022 * np.sin(r * 5 + b * 6)))
O.lienzo(manga, 41, 44, .003, TELA, cerrado=True)

# ------------------------------------------------------------------ HOMBROS: guardabrazo acanalado, cinta y placa ancha encima
O.grupo = 'guardabrazo_r'
def canales(s, t):
    """casquete acanalado que se ciñe al brazo bajo la hombrera"""
    x = 2 * A(s) - 1; g = 86 * x - 2; return brazo.punto(g, .10 + .03 * x**2 + (.415 - .085 * np.abs(x)**2.4) * A(t), .0215 + .0034 * np.abs(np.sin(A(s) * np.pi * 11)) - .004 * np.abs(x)**6)
O.lienzo(canales, 89, 9, .0050, PLACA)
borde_g = np.linspace(-88, 82, 24); O.tubo(brazo.punto(borde_g, .522 - .085 * (np.abs(borde_g - 3) / 93)**2.4, .0235), .0030, 6, CUERDA)
O.lienzo(lambda s, t: brazo.punto(A(s) * 360, .535 + .075 * A(t) + .012 * np.cos(np.radians(A(s) * 360)), .0245 + .0030 * np.sin(np.pi * A(t))), 41, 6, .003, CINTA, cerrado=True)
O.grupo = 'hombrera_r'; O.parte = yugo.parte; O.peso = {'clavicle_r': .62, 'spine_03': .20, 'upperarm_r': .18}
losa = [(.068, .122), (.072, .040), (.080, -.045), (.090, -.100), (.158, -.094), (.180, -.030), (.184, .040), (.174, .118), (.120, .136)]
O.placa(yugo, losa, .0190, .0070, bisel=.0030, redondo=.010, abomba=.004, celda=.011, dorso=True, surcos=[[(.080, .112), (.086, .020), (.100, -.086), (.150, -.080), (.170, -.020), (.172, .040), (.162, .106)], [(.086, .056), (.128, .066), (.168, .056)], [(.092, -.046), (.130, -.036), (.168, -.040)]])
sobre_h = lambda x, y, h=.0315: yugo.punto(x, y, h)
for p0, p1 in (((.088, .046), (.128, .004)), ((.092, .002), (.132, .044)), ((.128, .046), (.164, .004)), ((.132, .000), (.166, .042)), ((.086, .026), (.168, .022))): O.tubo(sobre_h(np.linspace(p0[0], p1[0], 6), np.linspace(p0[1], p1[1], 6)), .0026, 6, CUERDA)
for x, y in ((.086, .108), (.120, .118), (.154, .100), (.098, .084), (.140, .086), (.108, -.074), (.126, -.072), (.144, -.069), (.112, -.056), (.146, -.052)): bola(sobre_h(x, y, .0305), .0040, MECA)
O.espejo(inicio)

# ------------------------------------------------------------------ PETO
O.grupo = 'peto'; O.parte = tronco_p; O.peso = 'rigido'
O.placa(torso_l, simetrica([(0, 1.418), (16, 1.432), (32, 1.462), (44, 1.468), (56, 1.440), (62, 1.385), (60, 1.325), (30, 1.318), (0, 1.318)]), .0090, .0060, bisel=.0028, abomba=.002, celda=.013, surcos=[[(l * 7, 1.415), (l * 7, 1.330)] for l in (1, -1)] + [[(l * 20, 1.424), (l * 46, 1.440)] for l in (1, -1)])
for k in range(4):                                         # el cordón que cierra el centro
    z = 1.392 - .0165 * k
    for l in (1, -1): O.tubo([torso_l.punto(-l * 5.2, z, .0165), torso_l.punto(0, z - .006, .0205), torso_l.punto(l * 5.2, z - .012, .0165)], .0027, 6, CUERDA)
escalon = simetrica([(0, 1.352), (21, 1.352), (22, 1.334), (45, 1.332), (62, 1.318), (66, 1.230), (60, 1.142), (30, 1.134), (0, 1.132)])
rayas = [[(-14, 1.336), (30, 1.235)], [(34, 1.215), (54, 1.168)], [(-52, 1.300), (-30, 1.262)], [(-46, 1.196), (-22, 1.172)], [(8, 1.196), (30, 1.158)]]
O.placa(torso_l, escalon, .0170, .0070, bisel=.0032, redondo=.006, abomba=.005, celda=.013, surcos=rayas + [[(l * 24, 1.326), (l * 24, 1.150)] for l in (1, -1)] + [[(-58, 1.156), (-28, 1.150), (28, 1.150), (58, 1.156)]])
for g, z in [(l * g, z) for l in (1, -1) for g, z in ((11, 1.296), (32, 1.290), (11, 1.232), (32, 1.228), (50, 1.262))]: O.placa(torso_l, [(g - 1.6, z + .007), (g + 1.6, z + .007), (g + 1.6, z - .007), (g - 1.6, z - .007)], .0270, .0030, bisel=.0012, redondo=.0015, mat=MECA, celda=.006)
inicio = len(O.piezas)
O.placa(torso_l, [(64, 1.395), (84, 1.375), (104, 1.385), (122, 1.400), (124, 1.142), (92, 1.138), (62, 1.146), (68, 1.230), (64, 1.310)], .0080, .0055, bisel=.0026, celda=.014, surcos=[[(68, 1.280), (120, 1.280)], [(70, 1.212), (120, 1.212)]])
for z in (1.340, 1.246, 1.178): bola(torso_l.punto(74, z, .0140), .0040, MECA); bola(torso_l.punto(114, z, .0140), .0040, MECA)
O.espejo(inicio)
O.placa(torso_l, [(122, 1.420), (146, 1.462), (180, 1.472), (214, 1.462), (238, 1.420), (240, 1.300), (180, 1.292), (120, 1.300)], .0110, .0062, bisel=.0030, abomba=.003, celda=.014, surcos=[[(180, 1.460), (180, 1.304)], [(130, 1.412), (180, 1.436), (230, 1.412)]], puntos=())
O.placa(torso_l, [(120, 1.308), (180, 1.300), (240, 1.308), (238, 1.142), (180, 1.134), (122, 1.142)], .0140, .0062, bisel=.0030, abomba=.003, celda=.014, surcos=[[(126, 1.226), (180, 1.220), (234, 1.226)], [(180, 1.290), (180, 1.150)]])
for g, z in [(180 + l * g, z) for l in (1, -1) for g, z in ((14, 1.262), (40, 1.264), (14, 1.182), (40, 1.184), (30, 1.340), (12, 1.342))]: bola(torso_l.punto(g, z, .0220 if z < 1.3 else .0185), .0042, MECA)
# cordaje cruzado: pasa por los hombros, se cruza en el pecho y sujeta la katana por detrás
for l in (1, -1):
    for d in (0., .0085):
        O.tubo(np.concatenate([torso_l.punto(l * A([-46, -30, -14, 0, 13, 27]), A([1.338, 1.358, 1.380, 1.402, 1.424, 1.448]) + d, A([.0300, .0290, .0250, .0215 if l > 0 else .0285, .0235, .0200])), yugo.punto(l * A([.076 + d, .078 + d, .072 + d]), A([-.045, .010, .070]), .0130), torso_l.punto(180 - l * A([22, 10, 0, -14, -30, -40]), A([1.462, 1.425, 1.396, 1.340, 1.250, 1.150]) + d, A([.0225, .0225, .0215 if l > 0 else .0290, .0235, .0250, .0240]))]), .0044, 7, CUERDA, suave=60)
# saquito con su etiqueta, en el pecho derecho
O.placa(torso_l, [(35, 1.352), (45, 1.352), (49, 1.332), (56, 1.292), (56, 1.262), (47, 1.246), (34, 1.246), (26, 1.262), (26, 1.292), (32, 1.332)], .0250, .0080, bisel=.0040, redondo=.008, abomba=.014, celda=.009, mat=CUERO, surcos=[[(38, 1.340), (34, 1.290), (33, 1.262)], [(43, 1.340), (49, 1.292), (49, 1.262)]])
nudo(torso_l.punto(40, 1.350, .0340), .0095, ARRIBA, 3, gordo=.0036); O.tubo([torso_l.punto(33, 1.362, .036), torso_l.punto(40, 1.355, .042), torso_l.punto(48, 1.366, .036)], [.0050, .0070, .0050], 7, CUERDA, suave=9)
O.placa(torso_l, [(37, 1.332), (44.5, 1.332), (44.5, 1.262), (37, 1.262)], .0520, .0022, bisel=.0008, redondo=.0012, mat=CINTA, celda=.007, dorso=True)
O.placa(torso_l, [(34, 1.340), (47.5, 1.340), (47.5, 1.332), (34, 1.332)], .0515, .0040, bisel=.0010, redondo=.0012, mat=CINTA, celda=.007, dorso=True)
for k in range(4): z = 1.322 - .0150 * k; O.tubo(torso_l.punto(A([39, 42.5]), z, .0548), .0011, 4, TRAJE); O.tubo(torso_l.punto(40.8, A([z + .004, z - .006]), .0548), .0011, 4, TRAJE)
# presilla y anilla del pecho izquierdo
O.tubo(torso_l.punto(-A([39, 42, 43, 41, 38, 37, 38]), A([1.326, 1.318, 1.272, 1.240, 1.240, 1.272, 1.318]), .0285), .0036, 6, CUERDA, suave=22); g = np.linspace(0, math.tau, 15); O.tubo(torso_l.punto(-54 + 3.6 * np.cos(g), 1.268 + .0125 * np.sin(g), .0260), .0022, 6, MECA, tapas=False)

# ------------------------------------------------------------------ CINTURA: faldar de placas, cuerda con nudos y faldón de tela
def caderas(g, z, h=0.):
    """contorno sin hendiduras que cae de la cintura; más abajo, por donde pasa la tela"""
    g, z = np.broadcast_arrays(A(g), A(z)); k = paso(1.150 - z, .0, .075)[..., None]; P = torso_l.punto(g, np.maximum(z, 1.05), .0100); Q = cintura.punto(g); n = cintura.normal(g); u = (g + 180) % 360 - 180; t = np.clip((1.062 - z) / .30, 0, 1.1); lat = np.sin(np.radians(g))**2
    Q = Q + n * (.0290 - .0090 * lat + (.012 + .022 * lat) * np.clip(1.4 * t, 0, 1) + np.where(np.abs(np.abs(u) - 92) < 32, .064, .066) * t**1.4)[..., None]; R = P * (1 - k) + Q * k; R[..., 2] = zc(z); return R + n * A(h)[..., None]
faldar = Forma(tronco_p, lambda g, b: caderas(g, 1.150 - .165 * A(b)), 0, 1, lambda b: np.stack([0 * b, .012 + 0 * b, zc(1.150 - .165 * b)], -1))
O.grupo = 'faldon_placas'; O.peso = pesa_falda
O.placa(faldar, simetrica([(0, .02), (30, .02), (52, .04), (60, .50), (59, .97), (30, 1.0), (0, 1.0)]), .0085, .0062, bisel=.0028, redondo=.005, celda=.014, dorso=True, surcos=[[(-54, .90), (0, .92), (54, .90)], [(6, .42), (34, .84)], [(-40, .30), (-22, .62)]])
inicio = len(O.piezas)
O.placa(faldar, [(62, .10), (90, .06), (116, .10), (122, .50), (124, .90), (92, .97), (60, .90)], .0045, .0060, bisel=.0028, redondo=.006, celda=.014, dorso=True, surcos=[[(66, .80), (92, .86), (118, .80)]]); O.espejo(inicio)
O.placa(faldar, [(120, .06), (180, .02), (240, .06), (238, .92), (180, .98), (122, .92)], .0085, .0060, bisel=.0028, redondo=.006, celda=.014, dorso=True, surcos=[[(128, .82), (180, .87), (232, .82)], [(180, .08), (180, .80)]])
O.grupo = 'faldon'
O.lienzo(falda(-66, 66, lambda s: .300 + .012 * np.sin(s * 8), .026, .060, .0100, 3.0, .4), 60, 16, .0035, TELA)
O.lienzo(falda(54, 134, lambda s: .255 + .014 * np.sin(s * 7 + 1), .018, .062, .0090, 2.2, 1.1), 36, 14, .0035, TELA); O.lienzo(falda(-134, -54, lambda s: .255 + .014 * np.sin(s * 7), .018, .062, .0090, 2.2, 2.0), 36, 14, .0035, TELA)
O.lienzo(falda(124, 236, lambda s: .305 + .012 * np.sin(s * 9), .026, .070, .0110, 3.0, .8), 54, 16, .0035, TELA)
fd = falda(-24, -17, .235, .041, .062, z0=1.050); O.lienzo(fd, 4, 14, .003, TRAJE)      # correa que asoma bajo el faldar
O.grupo = 'faldon_cuerdas'
fuera = lambda g, z, h=0.: caderas(g, z, A(h) + .0205 * np.interp(A(z), [.965, .990], [.60, 1]))      # encima del faldar y, más abajo, encima de la tela
aro = np.linspace(0, 360, 61)
for d in (0., .0098): O.tubo(fuera(aro, 1.137 - d, .0010), .0050, 7, CUERDA, tapas=False)
for caida, h in ((.042, .001), (.062, .004)): x = np.linspace(-1, 1, 17); O.tubo(fuera(38 * x, 1.122 - caida * (1 - x**2), h), .0054, 7, CUERDA)
for l in (1, -1): c = fuera(l * 41, 1.116, .010); nudo(c, .0125, ARRIBA, 5); bola(c + A([0, 0, .030]), .0125, CUERDA); O.tubo([c + [0, 0, .026], fuera(l * 49, 1.150, .010)], [.0060, .0045], 7, CUERDA)
def lazo(g0, g1, z1, h=0., r=.0048): m = (g0 + g1) / 2; O.tubo(fuera(A([m + (g0 - m) * .35, g0, g0, m, g1, g1, m + (g1 - m) * .35]), A([1.092, 1.060, z1 + .030, z1, z1 + .030, 1.060, 1.092]), .004 + h), r, 7, CUERDA, suave=30)
lazo(43.5, 48.5, .945); O.tubo(fuera(A([39.5, 38.5, 38, 37.5]), A([1.092, 1.02, .93, .868]), .005), .0052, 7, CUERDA, suave=14); bola(fuera(37.5, .858, .006), .0125, CUERDA)
lazo(-37.5, -42.5, .930); lazo(-44.0, -49.0, .968, .003)
# rollo de cuerda sujeto a la cadera derecha: en la lámina lo lleva en la mano, que aquí empuña la katana
for k, (g0, g1, z1) in enumerate(((78, 88, .800), (80.5, 91, .830), (76, 85.5, .770))): lazo(g0, g1, z1, .004 * k, .0044)
nudo(fuera(83.5, 1.090, .008), .0120, ARRIBA, 3)

# ------------------------------------------------------------------ BRAZAL Y MITÓN
O.grupo = 'brazal_r'; O.parte = brazo_p; O.peso = 'rigido'; inicio = len(O.piezas)
O.placa(ante, [(-126, .20), (-60, .13), (0, .10), (60, .13), (126, .20), (116, .55), (104, .93), (50, .955), (0, .96), (-50, .955), (-104, .93), (-116, .55)], .0150, .0068, bisel=.0028, redondo=.008, abomba=.002, celda=.010, dorso=True, surcos=[[(-96, .74), (-40, .755), (0, .76), (40, .755), (96, .74)], [(-20, .22), (-20, .66)], [(26, .22), (26, .66)]])
for g in (-58, -36, -14, 8, 30, 52): O.placa(ante, [(g - 6, .795), (g + 6, .795), (g + 6, .885), (g - 6, .885)], .0230, .0034, bisel=.0012, redondo=.002, mat=MECA, celda=.006)
for g, b in ((-30, .60), (2, .66), (34, .60)): bola(ante.punto(g, b, .0225), .0038, MECA)
for b, d in ((.170, .006), (.205, .006), (.965, -.004), (.990, -.006)): O.tubo(ante.punto(np.linspace(0, 360, 33), b + .012 * np.cos(np.radians(np.linspace(0, 360, 33))), .0225 + d), .0036, 6, CUERDA, tapas=False)
O.tubo([ante.punto(-62, .16, .024), ante.punto(-70, .12, .033), ante.punto(-78, .17, .030), ante.punto(-80, .26, .026)], .0034, 6, CUERDA, suave=12); O.tubo([ante.punto(-60, .17, .024), ante.punto(-60, .24, .028), ante.punto(-66, .32, .025)], .0034, 6, CUERDA, suave=9)
O.peso = 'hand_r'; mano.parte = brazo_p
O.placa(mano, [(-66, .02), (0, -.02), (62, .02), (76, .45), (72, .92), (34, 1.02), (0, 1.04), (-36, 1.02), (-74, .92), (-78, .45)], .0075, .0062, bisel=.0028, redondo=.010, abomba=.005, celda=.008, dorso=True, surcos=[[(-60, .78), (0, .86), (60, .78)]])
for g in (-44, -16, 14, 42): bola(mano.punto(g, .90 - .0006 * abs(g), .0170), .0034, MECA)
O.espejo(inicio)

# ------------------------------------------------------------------ PANTALÓN, RODILLERA Y ESPINILLERA
O.grupo = 'pantalon'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas); 
def bombacho(s, t):
    """ancho en el muslo y recogido justo encima de la rodillera"""
    g = s * 360; b = .02 + 1.05 * t; r = np.radians(g); bulto = curva(b, [(0, .004), (.25, .016), (.55, .044), (.76, .060), (.86, .050), (.915, .018), (1.07, .008)]); pl = .0060 * np.sin(r * 7 + 3 * t) + .0036 * np.sin(r * 12 - 5 * t + 1) + .0050 * np.sin(b * 34 + 2.2 * np.sin(r * 2)) * paso(b, .50, .80); return muslo.punto(g, b, bulto + pl * paso(b, .1, .6) * (1 - paso(b, .82, .91)))
O.lienzo(bombacho, 53, 34, .003, TELA, cerrado=True); O.espejo(inicio)
O.grupo = 'espinillera_r'; O.peso = {'calf_r': .80, 'thigh_twist_02_r': .20}; inicio = len(O.piezas)
O.placa(pierna, [(-24, -.095), (30, -.115), (90, -.125), (150, -.115), (204, -.095), (200, .020), (150, .055), (90, .065), (30, .055), (-20, .020)], .0275, .0066, bisel=.0028, redondo=.008, abomba=.002, celda=.011, dorso=True, surcos=[[(-14, -.075), (90, -.100), (194, -.075)]])
O.tubo(pierna.punto(np.linspace(-24, 204, 27), -.100 - .024 * np.sin(np.radians(np.linspace(0, 180, 27))), .0322), .0026, 6, CUERDA)
O.peso = 'rigido'
O.lienzo(lambda s, t: pierna.punto(A(s) * 360, .070 + .100 * A(t), .0185 + .0022 * np.sin(A(t) * 13) + .0030 * np.sin(np.pi * A(t))), 41, 10, .003, CUERDA, cerrado=True)
O.lienzo(lambda s, t: pierna.punto(A(s) * 360, .102 + .030 * A(t) + .006 * np.sin(np.radians(A(s) * 360) * 2), .0240 + .0010 * np.sin(np.pi * A(t))), 41, 4, .0028, CINTA, cerrado=True)
bola(pierna.punto(92, .118, .0290), .0095, CINTA); O.placa(pierna, [(84, .125), (101, .125), (107, .165), (99, .225), (92, .245), (85, .222), (78, .165)], .0225, .0040, bisel=.0014, redondo=.003, mat=CINTA, celda=.008, dorso=True)
O.tubo(pierna.punto(A([96, 104, 116, 122]), A([.120, .150, .185, .215]), .0265), .0026, 6, CUERDA, suave=10)
O.placa(pierna, [(-22, .165), (30, .155), (90, .150), (150, .155), (202, .165), (194, .50), (180, .850), (134, .875), (90, .880), (46, .875), (0, .850), (-14, .50)], .0120, .0068, bisel=.0028, redondo=.006, celda=.011, dorso=True, relieve=lambda q: .0070 * np.clip(1 - np.abs(q[:, 0] - 90) / 20, 0, 1), guias=[[(90, .17), (90, .86)]], surcos=[[(48, .20), (56, .83)], [(132, .20), (124, .83)]])
for b in (.34, .60): O.lienzo(lambda s, t, b=b: pierna.punto(198 + 148 * A(s), b + .035 * A(t), .0050 + .0100 * np.abs(2 * A(s) - 1)**6), 19, 3, .003, CUERO)      # correas de la pantorrilla
O.peso = {'calf_twist_01_r': .75, 'foot_r': .25}
O.lienzo(lambda s, t: pierna.punto(A(s) * 360, .835 + .130 * A(t), .0105 + .0042 * np.sin(A(t) * 16 + 1.3 * np.sin(np.radians(A(s) * 360) * 2)) + .0055 * np.sin(np.pi * A(t))), 41, 16, .003, TELA, cerrado=True)
O.espejo(inicio)

# ------------------------------------------------------------------ TABI con el dedo partido y sandalia de cáñamo
O.grupo = 'bota_r'; O.parte = pie_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def tabi(s, t):
    b = -.045 + 1.21 * A(t); g = A(s) * -360; P = bota(g, b); hueco = np.exp(-((((g + 180) % 360 - 180) + 24) / 9)**2) * paso(b, .80, .92); P = P.copy(); P[..., 2] -= .012 * hueco * paso(P[..., 2], .012, .030); return P      # la hendidura entre el pulgar y el resto
O.lienzo(tabi, 41, 28, .003, TELA, cerrado=True); pon_suela(CUERDA)
O.peso = 'foot_r'
for b, d in ((.085, 0.), (.125, .002)): O.tubo(calzado.punto(np.linspace(-112, 112, 21), b + .10 + .07 * np.cos(np.radians(np.linspace(-112, 112, 21))) , .0060 + d), .0036, 6, CUERDA)
for l in (1, -1): O.tubo(calzado.punto(l * A([96, 74, 48, 22, -4]), A([.40, .50, .60, .70, .82]), .0055), .0040, 6, CUERDA, suave=16)
O.tubo(calzado.punto(A([-4, -8, -12]), A([.80, .88, .96]), .0050), .0038, 6, CUERDA, suave=7); O.tubo(calzado.punto(A([0, 0, 0]), A([.30, .50, .70]), .0055), .0034, 6, CUERDA, suave=9)
O.espejo(inicio)

# ------------------------------------------------------------------ KATANA a la espalda, en diagonal, con el puño sobre el hombro derecho
O.grupo = 'katana_espalda'; O.parte = tronco_p; O.peso = {'spine_03': .85, 'spine_02': .15}; inicio = len(O.piezas)
M = marco_entre((-.262, .138, 1.560), (.560, .130, 1.215), (0, 0, -1)); katana(O, M, O.peso, funda=True, L=.72)
for q in O.piezas[inicio:]: q['M'] = [{CUERO: TRAJE, PLACA: MECA, TELA: TRAJE, MECA: CUERO}.get(m, m) for m in q['M']]
for z in (.30, .315, .52, .535, .80, .815): t = np.linspace(0, math.tau, 15); y = .045 * (z - .125)**2 / .72**2; O.tubo(np.stack([.0195 * np.cos(t), .0285 * np.sin(t) + y, np.full(15, z)], 1) @ M[:3, :3].T + M[:3, 3], .0040, 6, CUERDA, tapas=False)
for z, g in ((.31, 196), (.53, 172)): y = .045 * (z - .125)**2 / .72**2; O.tubo([A([0, y - .026, z]) @ M[:3, :3].T + M[:3, 3], torso_l.punto(g, 1.40, .030), torso_l.punto(g + (8 if g > 180 else -8), 1.43, .022)], .0045, 6, CUERDA, suave=9)

# ------------------------------------------------------------------ CUERPO: el mismo, aprobado. Piel en los ojos y los dedos; lo que tapa la capucha no se guarda
nv = A([v.normal[:] for v in cuerpo.data.vertices]); pies = W[:, [nombres.index(x) for x in ('foot_r', 'foot_l', 'ball_r', 'ball_l')]].sum(1) > .60
z = zi(C.V[:, 2]); g = np.degrees(np.arctan2(-C.V[:, 0], -(C.V[:, 1] + .035))); ojos = (np.abs(g) < 66) & (z > 1.660) & (z < 1.758); fuera_v = pies | ((z > 1.560) & ~ojos); dedo = np.array([nombres[i].startswith(DEDOS) for i in C.manda])
F = [f for f in C.F if not all(fuera_v[i] for i in f)]; O.pon(C.V + nv * np.where(ojos | dedo, 0., .0012)[:, None], F, [PIEL if sum(ojos[i] or dedo[i] for i in f) * 2 > len(f) else TRAJE for f in F], W, grupo='traje')
