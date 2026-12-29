"""Kira, la duelista del ocaso de SoloWarriors, sobre el cuerpo «duelista» (sh taller.sh personaje duelista --sexo mujer --musculo .5 --peso .34).

La referencia es su aspecto aprobado allí (arpg/previews/kira-luna-rota.jpg y kira-selector-anime.jpg), que solo se ha leído:
pelo blanco con coleta alta violeta atada en rojo, embozo oscuro, bufanda roja de dos colas, chaqueta carmesí de vivos dorados
con la luna rota en la espalda, faldones, pantalón azul noche ceñido y botas. Figura propia, de proporciones humanas: cuello y
brazos finos, cintura marcada y solo dos láminas pequeñas en cada hombro. K es el Sol Carmesí, su sable curvo.
Aquí «cinta» es el pelo blanco, «pelo» el violeta, «carmin» la bufanda, «tela» la chaqueta, «placa» la laca oscura y «mimbre» el pantalón.
"""
from armadura_heroes import *
BLANCO, VIOLETA, BUFANDA, PANTALON = CINTA, PELO, CARMIN, MIMBRE
rz = np.random.default_rng(5); ladoc = A([1., 0, 0]); ALTO = float(H['pelvis'][2] / REF['pelvis'])      # tamaño frente al guerrero
encaja_cara('kira.jpg', 'kira')

# ------------------------------------------------------------------ PELO blanco, corto y con flequillo; coleta alta violeta
O.parte = cabeza_p; O.grupo = 'pelo'; O.peso = 'head'
FIN = [(0, 46), (22, 47), (45, 54), (62, 64), (78, 74), (94, 78), (106, 86), (115, 96), (125, 104), (180, 108)]; casquete(FIN, .0100, .0060, BLANCO)
c_ = lambda g, z, h: cara.punto(g, z, h)
nudo = craneo.punto(180, 16, .014); eje = uni(A([0, .48, .88])); xe = ladoc; ye = np.cross(eje, xe)
for k in range(40):                                         # peinado hacia arriba, al nudo
    g = (k + .5) / 40 * 360 - 180; x = abs(g)
    if x < 40: continue
    b1 = float(curva(x, FIN)) - rz.uniform(1, 6); r = rz.uniform(.0075, .0105); P0 = craneo.punto(g, b1, .0095); P3 = nudo + (xe * -math.sin(math.radians(g)) - ye * math.cos(math.radians(g)) * np.sign(ye[1]) * 1.) * .010 - eje * .004; m = [craneo.punto(g + (np.sign(g) * 180 - g) * f * .35, b1 + (20 - b1) * f, .0150) for f in (.35, .72)]
    hoja_pelo([P0] + m + [P3], A([.35, 1., .9, .5]) * r, .36, 6, 13, arriba=(0, -.3, 1), mat=BLANCO)
def fleco(g0, b0, pts, r, mat=BLANCO, alza=.020): hoja_pelo([craneo.punto(g0, b0, .008), craneo.punto(g0 + (pts[0][0] - g0) * .5, b0 + 13, alza + .005)] + [c_(*q) for q in pts], A([.45, 1.05, 1., .72, .40, .02][:len(pts) + 2] if len(pts) > 3 else [.45, 1.05, .9, .5, .02]) * r, .42, 6, 18, 'head', mat=mat)
for q in ((-6, 28, ((-13, 1.768, .024), (-20, 1.748, .020), (-25, 1.722, .014)), .0100), (-12, 30, ((-25, 1.765, .024), (-36, 1.738, .021), (-42, 1.705, .015)), .0110), (-20, 32, ((-39, 1.760, .024), (-52, 1.728, .020), (-58, 1.690, .015)), .0115), (-30, 36, ((-54, 1.750, .022), (-66, 1.705, .018), (-70, 1.655, .016)), .0110), (-2, 27, ((-3, 1.768, .024), (-6, 1.745, .020), (-4, 1.716, .014)), .0085),
          (3, 27, ((5, 1.768, .025), (8, 1.742, .021), (14, 1.712, .015)), .0095), (9, 27, ((17, 1.768, .025), (25, 1.742, .021), (31, 1.712, .015)), .0105), (16, 30, ((32, 1.764, .024), (44, 1.735, .021), (50, 1.698, .015)), .0110), (28, 34, ((48, 1.757, .024), (60, 1.720, .020), (66, 1.675, .016)), .0115)): fleco(*q)
for l in (1, -1):
    for g0, z1, r in ((62, 1.625, .0080), (70, 1.600, .0085), (79, 1.640, .0080)): hoja_pelo([craneo.punto(l * g0, 60, .008), craneo.punto(l * g0, 74, .017), cara.punto(l * (g0 + 3), 1.690, .015), cara.punto(l * (g0 + 4), z1, .014)], A([.5, 1., .75, .02]) * r, .4, 6, 14, 'head', mat=BLANCO)
    for k in range(6): g0 = rz.uniform(10, 70); b0 = rz.uniform(20, 40); hoja_pelo([craneo.punto(l * g0, b0, .010), craneo.punto(l * (g0 + 8), b0 + 12, .026), craneo.punto(l * (g0 + 18), b0 + 22, .034)], A([.4, .9, .02]) * .0050, .5, 5, 10, mat=BLANCO)      # puntas sueltas
    for g0, z1, r in ((112, 1.625, .0085), (128, 1.608, .0095), (144, 1.602, .0095), (160, 1.598, .0095), (174, 1.602, .0095)): hoja_pelo([craneo.punto(l * g0, 88, .008), craneo.punto(l * g0, 100, .013), cuello.punto(l * g0, 1.632, .013), cuello.punto(l * (g0 - 3), z1, .010)], A([.7, 1., .8, .02]) * r, .4, 6, 14, pesa_pelo, mat=BLANCO)
t = np.linspace(0, math.tau, 21)
O.tubo([nudo - eje * .010, nudo, nudo + eje * .012, nudo + eje * .030], [.0150, .0160, .0165, .0170], 14, BLANCO)
for d in np.linspace(.002, .026, 6): O.tubo(nudo + eje * d + np.cos(t)[:, None] * xe * .0185 + np.sin(t)[:, None] * ye * .0185, .0034, 6, BUFANDA, tapas=False)
O.grupo = 'cola_lazo'                                       # las dos puntas de la cinta roja
for s, L in ((1, .19), (-1, .15)):
    q0 = nudo + eje * .014 + xe * s * .016 + A([0, .010, 0]); O.lienzo(lambda s_, t_: q0 + xe * (s * (.020 * np.sin(np.minimum(A(t_) * 3, 1.5)) + .030 * A(t_)))[..., None] + A([0, 1., 0]) * (.018 + .016 * A(t_))[..., None] - ARRIBA * (L * A(t_)**1.1)[..., None] + (xe * .25 + A([0, 1., 0])) * ((2 * A(s_) - 1) * .012 * (.6 + .6 * A(t_)))[..., None], 5, 14, .0024, BUFANDA)
O.grupo = 'cola_pelo'
def mecha(ab, x, L, r, sale, mat=VIOLETA, plano=.42):
    base = nudo + eje * .024 + xe * x * .12 + A([0, .006 * ab, 0]); P = [base, base + eje * (.050 + .014 * ab) + xe * x * .35 + A([0, .012 + .006 * ab, 0]), base + eje * (.066 + .016 * ab) + xe * x * .7 + A([0, .040 + .012 * ab, 0])]
    P += [base + eje * .055 + A([0, .060 + .016 * ab + sale * u, 0]) + xe * x * (.8 + .5 * u + .10 * math.sin(u * 5 + x * 60)) - ARRIBA * (.010 + L * u) for u in (.25, .5, .75, 1.)]; hoja_pelo(P, A([.50, 1., 1.15, 1.1, .95, .7, .03]) * r, plano, 7, 26, arriba=(0, 1, .2), mat=mat)
for ab, n, r in ((0., 7, .0160), (.55, 7, .0160), (1., 6, .0145)):
    for k in range(n): x = ((k + .5) / n * 2 - 1) * .060; mecha(ab, x, rz.uniform(.44, .60) - abs(x) * 1.6, r * rz.uniform(.85, 1.15), rz.uniform(-.02, .03), BLANCO if k == 0 else VIOLETA)
for k in range(12): mecha(rz.uniform(0, 1.3), rz.uniform(-.070, .070), rz.uniform(.40, .64), rz.uniform(.0022, .0036), rz.uniform(-.03, .05), VIOLETA, .8)

# ------------------------------------------------------------------ EMBOZO: tapa la nariz y la boca, con pliegues y canto dorado
O.grupo = 'mascara'; O.peso = 'head'
sube = lambda g: 1.684 - .0100 * paso(np.abs(g), 4, 34) + .0180 * paso(np.abs(g), 45, 90); baja = lambda g: 1.566 + .058 * paso(np.abs(g), 14, 80)
def embozo(s, t, h=0.):
    g = -96 + 192 * A(s); z = sube(g) - (sube(g) - baja(g)) * A(t); x = np.abs(g); pu = .0125 * np.exp(-(x / 11)**2) * G(z, 1.668, .022) + .0060 * np.exp(-(x / 26)**2) * G(z, 1.640, .030); pl = .0018 * np.sin(z * 420 + x * .10) * paso(x, 8, 30) * (1 - paso(x, 70, 92)); return cara.punto(g, np.maximum(z, 1.588), .0050 + pu + pl + h) + A([0, 0, 1.]) * (np.minimum(z - 1.588, 0) * ALTO)[..., None]
O.lienzo(embozo, 73, 26, .0026, TRAJE); O.tubo(embozo(np.linspace(0, 1, 73), np.full(73, .0), .0012), .0018, 6, ORO)
for l in (1, -1): O.tubo(np.concatenate([[embozo(np.full(1, .5 - l * .5), np.full(1, .35), .001)[0]], craneo.punto(l * A([112, 140, 168]), A([88, 86, 84]), A([.004, .005, .005]))]), .0032, 6, TRAJE, suave=16)

# ------------------------------------------------------------------ TOP oscuro
O.grupo = 'camiseta'; O.parte = tronco_p; O.peso = 'cuerpo'
liga = lambda g, z: .0036 + .0010 * np.sin(z * 70 - np.radians(g) * 4) * (1 - paso(z, 1.16, 1.28))
top = Forma(tronco_p, lambda g, z: torso.punto(g, z, liga(g, z)), 1.00, 1.49, centro, na=180, nb=80)
O.lienzo(lambda s, t: top.punto(vuelta(s), 1.486 - .466 * A(t)), 91, 42, .0022, TRAJE, cerrado=True)
O.lienzo(lambda s, t: cuello.punto(vuelta(s), 1.606 - .091 * A(t), .0034), 61, 12, .0022, TRAJE, {'neck_01': .7, 'spine_03': .3}, cabeza_p, cerrado=True); O.lienzo(lambda s, t: (lambda g, r: yugo.punto(r * np.sin(g), r * np.cos(g), .0040))(np.radians(vuelta(s)), .058 + .112 * A(t)), 73, 12, .0022, TRAJE, cerrado=True, parte=yugo.parte)
for l in (1, -1): O.tubo(top.punto(l * A([3, 12, 20]), A([1.300, 1.262, 1.180]), .0016), .0010, 4, ORO, suave=14)

# ------------------------------------------------------------------ CHAQUETA carmesí, abierta delante, con vivos de oro
O.grupo = 'chaqueta'
borde = lambda z: curva(z, [(1.02, 40), (1.10, 38), (1.16, 36), (1.26, 30), (1.36, 25), (1.44, 24), (1.50, 27)])
def holgura(g, z): r = np.radians(g); return curva(z, [(1.02, .0150), (1.10, .0105), (1.18, .0095), (1.28, .0105), (1.40, .0110), (1.50, .0100)]) + (1 - paso(z, 1.34, 1.46)) * (.0020 * np.sin(z * 60 - r * 5) + .0012 * np.sin(r * 9 + z * 30))
def fuera_de(g, z):
    """lo más saliente entre la chaqueta y el top: así el busto no la atraviesa"""
    P, Q = torso_l.punto(g, z, holgura(g, z)), torso.punto(g, z, .0098); c0 = centro(A(z) * np.ones(P.shape[:-1])); return np.where((np.linalg.norm(Q - c0, axis=-1) > np.linalg.norm(P - c0, axis=-1))[..., None], Q, P)
chq = Forma(tronco_p, fuera_de, 1.02, 1.495, centro, na=180, nb=90)
pesa_c = lambda V: (lambda k, W0: W0 * (1 - k) + np.eye(len(nombres))[nombres.index('pelvis')] * k)(paso(zi(V[:, 2]), 1.14, 1.045)[:, None], tronco_p.pesos(V))
def cuerpo_c(s, t): z = 1.488 - .440 * A(t); e = borde(z); return chq.punto(e + (360 - 2 * e) * A(s), z, 0.)
forrado(cuerpo_c, 97, 38, .0034, TELA, TRAJE, eje_c, pesa_c)
O.lienzo(lambda s, t: yugo.punto(*(lambda g, r: (r * np.sin(g), r * np.cos(g)))(np.radians(36 + 288 * A(s)), .064 + (.150 - .030 * G(A(s), 0, .16) - .030 * G(A(s), 1, .16)) * A(t)), .0088), 71, 14, .0028, TELA, {'spine_03': .75, 'clavicle_r': .125, 'clavicle_l': .125}, yugo.parte)
pesa_ala = {'clavicle_r': .60, 'spine_03': .26, 'upperarm_r': .14}
def fila_h(x, h, largo_=1.):
    def f(s): y = (.135 - .250 * A(s)) * largo_; return yugo.punto(x - .010 * (2 * A(s) - 1)**2, y, h - .013 * (1 - paso(s, 0, .16)) - .010 * paso(s, .86, 1))
    return f
inicio = len(O.piezas); O.lienzo(filas(fila_h(.064, .0110, .72), fila_h(.095, .0118, .92), fila_h(.128, .0120), fila_h(.158, .0122), fila_h(.182, .0118)), 27, 18, .0034, TELA, pesa_ala, yugo.parte); O.espejo(inicio)
for l in (1, -1):
    z = np.linspace(1.478, 1.050, 40); O.tubo(chq.punto(l * borde(z), z, .0008), .0028, 6, ORO, pesa_c); O.tubo(chq.punto(l * (borde(z) + 6), z, .0020), .0010, 5, ORO, pesa_c)
    O.tubo(chq.punto(l * A([58, 74, 96, 128]), A([1.405, 1.300, 1.230, 1.200]), .0024), .0016, 5, ORO, suave=26); O.tubo(chq.punto(l * A([96, 100, 112, 124]), A([1.230, 1.160, 1.110, 1.060]), .0024), .0014, 5, ORO, suave=20)
# cuello subido, corto
base_ = [chq.punto(26, 1.470), yugo.punto(.084 * math.sin(math.radians(50)), .100 * math.cos(math.radians(50)), .0120)] + [yugo.punto(r * math.sin(math.radians(g)), r * math.cos(math.radians(g)), .0110) for g, r in ((78, .076), (108, .072), (142, .070), (180, .069))]; mitad = A(base_); PIE_C = np.concatenate([mitad, mitad[-2::-1] * [-1, 1, 1]])
def cuello_c(s, t): P = pasa(PIE_C, s); f = uni(P * [1, 1, 0]); return P + ARRIBA * (.034 * (1 - .65 * paso(np.abs(2 * A(s) - 1), .6, 1)) * A(t))[..., None] + f * (.003 + .012 * A(t))[..., None]
pesa_cu = {'spine_03': .7, 'neck_01': .3}; O.lienzo(cuello_c, 61, 8, .0034, TELA, pesa_cu, yugo.parte); O.tubo(cuello_c(np.linspace(0, 1, 61), np.full(61, 1.)), .0022, 5, ORO, pesa_cu)
# la luna rota de la espalda, bordada en oro
O.grupo = 'luna'; e = A([np.linalg.norm(chq.punto(170, 1.335) - chq.punto(178, 1.335)) / 8, np.linalg.norm(chq.punto(180, 1.355) - chq.punto(180, 1.315)) / .04]); cl = A([0, 1.335]); R0 = .066 * ALTO
ab = np.linspace(100, 260, 161); X = chq.punto(ab, 1.335)[:, 0]; en_x = lambda x: np.interp(x, X, ab)      # la espalda queda muy cerca del eje: los grados no sirven para medir
def luna(a0, a1, dx=0., dy=0., n=14):
    """trozo de la media luna entre dos ángulos"""
    def f(s, t): a_ = np.radians(a0 + (a1 - a0) * A(t)); k = np.sin(np.pi * np.clip((np.degrees(a_) - 50) / 260, 0, 1))**.75; r1 = R0; r0 = R0 * (1 - .46 * k); r = r0 + (r1 - r0) * A(s); return chq.punto(en_x(r * np.cos(a_) + dx), cl[1] + (r * np.sin(a_) + dy) / e[1], .0034)
    O.lienzo(f, 5, n, .0012, ORO, 'cuerpo', tronco_p)
luna(52, 128); luna(133, 190, -.004, .001); luna(195, 252, -.002, -.004); luna(257, 306, .003, -.006)
for x0, y0, w in ((.028, .030, .010), (.040, .012, .007), (.030, -.010, .008), (.046, -.022, .005)): O.lienzo(lambda s, t: chq.punto(en_x((x0 + w * (A(s) - .5) * (1.5 - A(t))) * ALTO), cl[1] + (y0 + w * 1.5 * (A(t) - .5) + w * .4 * (A(s) - .5)) * ALTO / e[1], .0036), 3, 3, .0010, ORO, 'cuerpo', tronco_p)      # esquirlas

# ------------------------------------------------------------------ FALDONES de la chaqueta: tela viva en el combate
O.grupo = 'faldon'
def pesa_larga(V):
    z = zi(V[:, 2]); t = np.clip((1.05 - z) / .50, 0, 1); m = .86 * paso(t, .05, .75); d = paso(-V[:, 0], -.085, .085); r = np.zeros((len(V), len(nombres))); r[:, nombres.index('pelvis')] = 1 - m
    for l, k in (('r', d), ('l', 1 - d)): r[:, nombres.index('thigh_' + l)] = m * k
    return r
bajo = lambda s: np.interp(s, [0, .10, .22, .36, .488, .5, .512, .64, .78, .90, 1], [.300, .400, .500, .545, .640, .40, .640, .545, .500, .400, .300])
def cola(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); z = 1.080 - bajo(s) * t; g0 = 40 + 16 * t; g = g0 + (360 - 2 * g0) * s; P0 = chq.punto(g, np.maximum(z, 1.030), -.0030 + .0060 * paso(t, .03, .10)); n = cintura.normal(g); at = np.sin(np.radians(g) / 2)**2; lat = np.sin(np.radians(g))**2
    o = np.sin(s * 5 * math.tau + .6) + .35 * np.sin(s * 11 * math.tau + 1.2 + 2 * t); return P0 * [1, 1, 0] + zc(z)[..., None] * ARRIBA + n * ALTO * (.006 * paso(t, 0, .25) + (.034 + .080 * at + .036 * lat) * t**.95 + .015 * paso(t, 0, .7) * np.sign(o) * np.abs(o)**.85 + h)[..., None]
O.peso = pesa_larga; forrado(cola, 121, 24, .0034, TELA, TRAJE, eje_c); x = np.linspace(0, 1, 120); y = np.linspace(0, 1, 36)
O.tubo(cola(x, np.full(120, .995)), .0024, 5, ORO); O.tubo(cola(x, np.full(120, .955), .0024), .0009, 5, ORO)
for s0 in (.003, .4965, .5035, .997): O.tubo(cola(np.full(36, s0), y), .0024, 5, ORO)

# ------------------------------------------------------------------ MANGAS ceñidas y dos láminas pequeñas en cada hombro
O.grupo = 'manga_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.05, 1.5, tope=.13, suaviza=(12, .012))
def alto_m(g, b): r = np.radians(g); return curva(b, [(-.05, .0085), (.15, .0085), (.45, .0090), (.75, .0100), (1.0, .0115), (1.2, .0120)]) + paso(b, .25, .6) * (.0030 * np.abs(np.sin(b * 14 + 1.5 * np.sin(r + .5))) - .0010)
O.lienzo(lambda s, t: manga_c.punto(A(s) * 360, -.05 + 1.27 * A(t), alto_m(A(s) * 360, -.05 + 1.27 * A(t))), 49, 40, .0030, TELA, cerrado=True)
O.tubo(manga_c.punto(np.full(30, 40.), np.linspace(.05, 1.18, 30), .0135), .0013, 5, ORO)
def lama(b0, b1, m0, h): 
    f = lambda s, t: brazo.punto(4 + (A(s) - .5) * m0 * (1 - .10 * A(t)), b0 + (b1 - b0) * (A(t) * (1 + .16 * (1 - (2 * A(s) - 1)**2))), h + .0045 * A(t) - .004 * np.abs(2 * A(s) - 1)**4)
    O.lienzo(f, 23, 8, .0042, PLACA); x_ = np.linspace(0, 1, 23); O.tubo(f(x_, np.full(23, .995)), .0026, 6, ORO); O.tubo(f(x_, np.full(23, .0)), .0020, 6, ORO); [O.tubo(f(np.full(8, s0), np.linspace(0, 1, 8)), .0022, 6, ORO) for s0 in (0., 1.)]
lama(.02, .20, 118, .0150); lama(.17, .34, 106, .0125); O.espejo(inicio)

# ------------------------------------------------------------------ BRAZALES y guantes oscuros
O.grupo = 'brazal_r'; O.peso = 'rigido'; inicio = len(O.piezas); g = np.linspace(0, 360, 37)
funda(ante, .16, .95, lambda s, t: .0040 + .0014 * np.sin(np.pi * A(t)), 45, 12, CUERO, 'rigido', brazo_p)
for b, r, m in ((.16, .0026, ORO), (.95, .0024, ORO), (.36, .0024, BUFANDA), (.39, .0024, BUFANDA), (.74, .0024, BUFANDA), (.77, .0024, BUFANDA)): O.tubo(ante.punto(g, b, .0054), r, 6, m, tapas=False)
O.placa(ante, simetrica([(0, .22), (17, .28), (20, .52), (12, .80), (0, .88)]), .0048, .0034, mat=PLACA, bisel=.0012, redondo=.003, celda=.008); O.espejo(inicio)

# ------------------------------------------------------------------ BUFANDA roja
O.grupo = 'bufanda'; O.parte = yugo.parte
pesa_buf = mezcla_pesos((1.38, {'spine_03': 1}), (1.49, {'spine_03': .85, 'neck_01': .15}), (1.56, {'spine_03': .45, 'neck_01': .55}), (1.62, {'neck_01': 1}))
en_y = lambda g, r, h: yugo.punto(r * np.sin(np.radians(g)), r * np.cos(np.radians(g)), h)
def fila_b(que):
    def f(s): g = vuelta(s); return que(g, G(lado180(g), 0, 40), G(lado180(A(g) - 180), 0, 60))
    return f
capas = filas(fila_b(lambda g, d, e: cuello.punto(g, 1.532 - .010 * d, .010)), fila_b(lambda g, d, e: cuello.punto(g, 1.556 - .012 * d + .010 * e, .016)), fila_b(lambda g, d, e: cuello.punto(g, 1.566 - .016 * d + .012 * e, .029 + .005 * e)), fila_b(lambda g, d, e: cuello.punto(g, 1.552 - .020 * d + .008 * e, .044 + .010 * e)),
              fila_b(lambda g, d, e: en_y(g, .116 + .018 * d, .044 + .004 * e)), fila_b(lambda g, d, e: en_y(g, .134 + .030 * d, .034)), fila_b(lambda g, d, e: en_y(g, .140 + .044 * d, .022)), fila_b(lambda g, d, e: en_y(g, .134 + .044 * d, .013)))
def bufanda(s, t):
    P = capas(s, t); r = np.radians(vuelta(s)); c0 = np.stack([0 * P[..., 0], -.005 + 0 * P[..., 0], P[..., 2] - .03], -1); n = uni(P - c0); u = A(t) * 4.6 + .55 * np.sin(r + .8) + .30 * np.sin(2 * r); return P + n * (.0066 * (np.abs(np.sin(np.pi * u))**.7 - .5) * np.sin(np.pi * np.clip(t, 0, 1))**.5 + .0016 * np.sin(r * 11 + A(t) * 9))[..., None]
O.lienzo(bufanda, 131, 46, .0034, BUFANDA, pesa_buf, cerrado=True); O.tubo([en_y(148, .108, .048), en_y(146, .124, .054), en_y(143, .140, .050)], [.013, .020, .014], 10, BUFANDA, pesa_buf, suave=9)
def atras(x, z, h):
    x, z, h = np.broadcast_arrays(A(x), A(z), A(h)); r = np.empty(x.shape + (3,)); ab = np.linspace(100, 260, 81)
    for i in np.ndindex(x.shape): zz = float(np.clip(z[i], 1.06, 1.47)); X = torso_l.punto(ab, zz)[:, 0]; r[i] = torso_l.punto(np.interp(-x[i], X, ab), zz, .020 + h[i]); r[i][2] = zc(z[i]); r[i][1] += .12 * max(0, 1.10 - z[i])
    return r
def cola_b(x0, x1, w, L, fase):
    raiz_ = en_y(146, .132, .050)
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); u = 2 * s - 1; an = w * (.45 + .55 * paso(t, 0, .22)) * (1 + .10 * np.sin(t * 9 + fase)); z = zi(raiz_[2]) - .012 - L * t * (1 + .10 * u); x = x0 + (x1 - x0) * t + u * an / 2; P = atras(x, z, .020 + .011 * np.sin(u * 6 + t * 3 + fase) + .020 * t); k = paso(t, 0, .12)[..., None]; return (raiz_ + ladoc * (u * an * .35)[..., None] - ARRIBA * (L * ALTO * t)[..., None]) * (1 - k) + P * k
    return f
O.parte = tronco_p; O.peso = 'spine_03'
for n, q in (('cola_bufanda1', (.085, .115, .092, .70, .3)), ('cola_bufanda2', (.055, .035, .078, .55, 2.1))): O.grupo = n; f = cola_b(*q); O.lienzo(f, 15, 32, .0030, BUFANDA); O.tubo(f(np.linspace(0, 1, 15), np.full(15, .985)), .0018, 5, ORO)

# ------------------------------------------------------------------ PANTALÓN azul noche ceñido, faja roja y botas altas
O.grupo = 'pantalon'; O.parte = tronco_p; O.peso = 'cuerpo'
cad_c = Cilindro(C.parte('spine', 'pelvis', 'thigh'), eje_v(.86, 1.10, lambda z: .012), FRENTE, FUERA, .90, 1.10, tope=.30, suaviza=(8, .012), planos=(0, 0, 1), na=144, nb=40)
O.lienzo(lambda s, t: cad_c.punto(vuelta(s), 1.075 - .148 * A(t), .0050), 81, 14, .0026, PANTALON, cerrado=True)
O.grupo = 'pernera_r'; O.parte = pierna_p; inicio = len(O.piezas)
pata = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -1.06, 1.0, tope=.17, suaviza=(8, .014))
O.lienzo(lambda s, t: pata.punto(A(s) * 360, -1.05 + 1.40 * A(t), .0050 + .0016 * paso(-1.05 + 1.40 * A(t), -.4, -.05) * np.sin((-1.05 + 1.40 * A(t)) * 30 + 2 * np.sin(np.radians(A(s) * 360))) + .0006), 57, 44, .0026, PANTALON, cerrado=True)
O.tubo(pata.punto(np.full(40, 4.), np.linspace(-.98, .12, 40), .0075), .0012, 5, ORO)
def alta(s, t): g_ = A(s) * 360; b = .08 + .96 * A(t); return pata.punto(g_, np.minimum(b, .985), curva(b, [(.08, .0115), (.30, .0085), (.60, .0085), (.85, .0095), (.93, .0090), (1.04, .0020)]) + .0010 * np.sin(b * 40 + np.radians(g_) * 2) * paso(b, .6, .8) + .0060 * np.cos(np.radians(g_ - 90)) * (1 - paso(b, .08, .20))) - ARRIBA * (np.maximum(b - .985, 0) * .45 * ALTO)[..., None]
O.grupo = 'bota_r'; O.lienzo(alta, 49, 34, .0034, CUERO, cerrado=True); O.tubo(alta(np.linspace(0, 1, 49), np.zeros(49)), .0026, 6, ORO, tapas=False)
for b in (.42, .455, .84, .875): O.tubo(pata.punto(g, b, .0112), .0026, 6, BUFANDA, tapas=False)
O.placa(pata, simetrica([(0, .14), (24, .18), (27, .48), (16, .76), (0, .82)]) if False else [(90 + a_, b_) for a_, b_ in simetrica([(0, .14), (24, .18), (27, .48), (16, .76), (0, .82)])], .0100, .0040, mat=PLACA, bisel=.0014, redondo=.004, celda=.010, guias=[[(90, .16), (90, .80)]], relieve=lambda q: .004 * np.clip(1 - np.abs(q[:, 0] - 90) / 24, 0, 1))
O.parte = pie_p; O.lienzo(lambda s, t: bota(s * -360, -.045 + 1.21 * t), 37, 28, .003, CUERO, cerrado=True); pon_suela(TRAJE); O.espejo(inicio)
O.grupo = 'faja'; O.parte = tronco_p; O.peso = CIN
faja_c = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, .0175 + .0012 * np.sin((z - 1.03) * 300 + np.radians(g)) - .003 * paso(np.abs(z - 1.090), .030, .050)), 1.02, 1.16, lambda z: np.stack([0 * z, .012 + 0 * z, zc(z)], -1), na=150, nb=40); gg = np.linspace(0, 360, 97)
O.lienzo(lambda s, t: faja_c.punto(vuelta(s), 1.134 - .080 * A(t)), 91, 18, .0032, BUFANDA, cerrado=True)
for z_ in (1.108, 1.084): O.tubo(faja_c.punto(gg, z_ + .003 * np.sin(np.radians(gg * 2 + z_ * 900)), .0030), .0024, 6, ORO, tapas=False)
Pn = faja_c.punto(14, 1.094, .006); n_ = cintura.normal(14); O.tubo([Pn + ladoc * .016, Pn + n_ * .008, Pn - ladoc * .016], [.008, .012, .008], 9, BUFANDA, suave=9)
for dx, L in ((-.010, .20), (.012, .155)): O.lienzo(lambda s, t: Pn + n_ * (.006 + .030 * A(t))[..., None] + ladoc * (dx * (1 + 1.5 * A(t)) + (2 * A(s) - 1) * .013)[..., None] - ARRIBA * (L * A(t))[..., None], 5, 12, .0024, BUFANDA, {'pelvis': .75, 'thigh_r': .25})
# vaina en la cadera izquierda
O.grupo = 'katana_cinto'; CINTO = {'pelvis': .6, 'spine_01': .4}; O.peso = CINTO; MA = marco_entre((.110, -.170, 1.120), (.330, .470, .800), (0, 0, -1)); T = lambda q: A(q) @ MA[:3, :3].T + MA[:3, 3]; cb = lambda q: .055 * (A(q) / .66)**2; z = np.linspace(0, .66, 20)
O.tubo(T(np.stack([0 * z, cb(z), z], 1)), [.0145, .0135, .0115], 12, CUERO, ry=[.0230, .0215, .0190], arriba=MA[:3, 1])
for q0, l in ((0, .022), (.14, .012), (.22, .012), (.632, .028)): w = np.linspace(q0, q0 + l, 4); O.tubo(T(np.stack([0 * w, cb(w), w], 1)), .0155, 12, ORO, ry=.0242, arriba=MA[:3, 1])

# ------------------------------------------------------------------ SOL CARMESÍ: sable curvo de guarda solar con su gema
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
def sol(L=.78):
    M, G0 = np.eye(4), .105; ov = lambda z, rx, ry, n=14, y=0.: np.stack([rx * np.cos(np.arange(n) / n * math.tau), y + ry * np.sin(np.arange(n) / n * math.tau), np.full(n, z)], 1)
    def lof(an, mat, tapas=True): n = len(an[0]); m = len(an); K.pon(np.concatenate(an), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))] if tapas else []), mat)
    lof([ov(z, .0108, .0150) for z in np.linspace(-.105, .095, 5)], CARMIN)
    for lado in (1, -1): a_ = np.linspace(0, math.tau * 4 * lado, 80); K.tubo(np.stack([.0122 * np.cos(a_), .0164 * np.sin(a_), np.linspace(-.100, .090, 80)], 1), .0021, 5, TRAJE)
    lof([ov(-.128, .004, .006), ov(-.122, .0115, .0160), ov(-.106, .0130, .0180), ov(-.100, .0112, .0155)], ORO)
    K.torno([(.0001, G0 - .010), (.020, G0 - .009), (.024, G0 - .005), (.020, G0 - .001), (.0001, G0)], 20, M, ORO)
    for k in range(10):                                     # rayos del sol
        a_ = k * math.tau / 10; d = A([math.cos(a_), math.sin(a_), 0]); lado = A([-math.sin(a_), math.cos(a_), 0]); L1 = .046 if k % 2 == 0 else .034; K.tubo([A([0, 0, G0 - .005]) + d * .016, A([0, 0, G0 - .005]) + d * L1 * .68 + lado * .004, A([0, 0, G0 - .004]) + d * L1 - lado * .003], [.0072, .0055, .0005], 6, ORO, suave=8, ry=[.0036, .0030, .0005], arriba=(0, 0, 1))
    for s in (1, -1): K.tubo([[s * .0100, 0, G0 - .004], [s * .0165, 0, G0 - .002], [s * .0205, 0, G0]], [.0080, .0070, .0012], 10, CARMIN)
    comba = lambda z: .105 * ((z - G0) / L)**2.1; N, ani, w0 = 44, [], .0172
    for i in range(N + 1):
        s = i / N; z = G0 + s * L; w = w0 * (1 - .10 * s + .22 * math.sin(math.pi * min(1, max(0, s - .35) / .65))); gr = .0036 * (1 - .35 * s); c = comba(z); pu = max(0., (s - .84) / .16); lomo, filo = c + w * (1 - .15 * pu), c - w + 2 * w * pu**1.7 * .92; gr *= 1 - .85 * pu; m1, m2 = filo + (lomo - filo) * .62, filo + (lomo - filo) * .27; ani.append(A([(0, lomo, z), (-gr, m1, z), (-gr * .70, m2, z), (0, filo, z), (gr * .70, m2, z), (gr, m1, z)]))
    F, MM = [], []
    for j in range(N):
        for i in range(6): F.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)); MM.append(PINTURA if i in (2, 3) else ACERO)
    F += [tuple(range(6))[::-1], tuple(N * 6 + i for i in range(6))]; MM += [ACERO, PINTURA]; K.pon(np.concatenate(ani), F, MM)
sol()

# ------------------------------------------------------------------ CUERPO
viste_cuerpo(lambda z, g, de: de('spine', 'clavicle', 'neck') & (z > 1.50), entra=.0045, guante=lambda z, g, de: de('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand'), tela=lambda z, g, de: de('clavicle', 'spine', 'upperarm') & (z > 1.34) & (np.abs(g) > 36), nariz=.75, menton=.7, quijada=.05)
