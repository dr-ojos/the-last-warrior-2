"""Ren, el cazador de sombras de SoloWarriors, sobre el cuerpo del guerrero.

La lámina es art/ren-reference.png de aquel proyecto (frente, espalda y busto), que solo se ha leído: pelo revuelto azul casi
negro con el mechón blanco, abrigo largo de una pieza con vivo claro y forro azul, el arco blanco roto en el faldón y el bajo
en picos, mangas remangadas, camiseta, pantalón de bolsillos y botas. El usuario pidió allí una sola línea de hombro, cuello
corto, hombros ceñidos y pecho sin hinchar. K es su daga: el combate pone una en cada mano.
Aquí «carmin» es el forro azul, «mimbre» el pantalón, «porcelana» el mechón blanco y «cinta» el vivo del abrigo.
"""
from armadura_heroes import *
FORRO, PANTALON, CANA = CARMIN, MIMBRE, PORCELANA
rz = np.random.default_rng(12); ladoc = A([1., 0, 0])
def marca_ren(Q, x, z):
    """el tajo de luz cian de la mejilla izquierda"""
    u = np.clip(((x - .040) * .55 + (z - 1.678) * .835) / .026 + .5, 0, 1); d = np.abs(-(x - .040) * .835 + (z - 1.678) * .55); k = np.clip(1.4 - d / (.0022 * np.sin(np.pi * u) + 1e-6), 0, 1)[..., None] * (u > 0)[..., None] * (u < 1)[..., None]; return Q * (1 - k) + A([.55, .95, 1.]) * k
encaja_cara('ren.jpg', 'ren', encima=marca_ren)

# ------------------------------------------------------------------ PELO revuelto, con el mechón blanco sobre el ojo derecho
O.parte = cabeza_p; O.grupo = 'pelo'; O.peso = 'head'
casquete([(0, 46), (22, 47), (45, 54), (62, 66), (78, 78), (94, 84), (106, 92), (115, 100), (125, 107), (180, 112)], .0115, .0080)
c_ = lambda g, z, h: cara.punto(g, z, h)
def pico(g, b, dg, largo_, alto, r, sale=.012, mat=PELO):
    """mechón que nace estrecho en (g, b), se ahueca, baja por la cabeza y acaba en punta hacia fuera"""
    hoja_pelo([craneo.punto(g, b, .004), craneo.punto(g + dg * .15, b + largo_ * .22, .010 + alto * .8), craneo.punto(g + dg * .45, b + largo_ * .50, .012 + alto), craneo.punto(g + dg * .78, b + largo_ * .78, .012 + alto * .9 + sale * .2), craneo.punto(g + dg, b + largo_, .010 + alto * .75 + sale)], A([.10, .75, 1.05, .80, .42, .02]) * r, .42, 6, 16, mat=mat)
for b, n, L, alto, r in ((92, 15, 20, .004, .0105), (78, 17, 27, .007, .0115), (62, 20, 33, .010, .0125), (46, 20, 38, .013, .0130), (30, 18, 42, .016, .0135), (15, 14, 46, .018, .0140), (5, 9, 44, .020, .0140)):
    for k in range(n):
        g = (k + .5 + rz.uniform(-.3, .3)) / n * 360 - 180; x = abs(lado180(g))
        if b > 8 and x < 46 or b > 28 and x < 62 or b > 44 and x < 78 or b > 60 and x < 98: continue
        pico(g, b + rz.uniform(-5, 5), rz.uniform(-24, 24) + 12 * np.sign(lado180(g)), L * rz.uniform(.85, 1.15), alto * rz.uniform(.8, 1.25), r * rz.uniform(.85, 1.2), rz.uniform(.002, .020))
def fleco(g0, b0, pts, r, mat=PELO, alza=.022): hoja_pelo([craneo.punto(g0, b0, .010), craneo.punto(g0 + (pts[0][0] - g0) * .5, b0 + 13, alza + .006)] + [c_(*q) for q in pts], A([.45, 1.05, 1., .72, .40, .02][:len(pts) + 2] if len(pts) > 3 else [.45, 1.05, .9, .5, .02]) * r, .42, 6, 18, 'head', mat=mat)
# el flequillo cae a los dos lados de la raya, que está un poco a su izquierda
for q in ((-6, 30, ((-13, 1.768, .026), (-21, 1.745, .022), (-27, 1.715, .015)), .0110), (-12, 32, ((-25, 1.765, .026), (-37, 1.735, .023), (-44, 1.700, .017)), .0125), (-20, 34, ((-39, 1.760, .026), (-53, 1.725, .022), (-60, 1.685, .017)), .0130), (-30, 38, ((-54, 1.750, .024), (-68, 1.710, .020), (-73, 1.665, .018)), .0125), (-2, 29, ((-4, 1.768, .026), (-8, 1.742, .022), (-9, 1.712, .017), (-6, 1.686, .017)), .0085),
          (28, 36, ((46, 1.757, .026), (57, 1.720, .022), (62, 1.680, .018)), .0130), (36, 40, ((60, 1.745, .024), (71, 1.705, .020), (76, 1.660, .018)), .0125), (6, 27, ((9, 1.768, .027), (8, 1.735, .022), (3, 1.700, .017), (0, 1.672, .018)), .0100), (3, 28, ((2, 1.768, .027), (-1, 1.738, .022), (-3, 1.716, .017)), .0080)): fleco(*q)
for q in ((5, 25, ((14, 1.772, .031), (22, 1.742, .027), (27, 1.712, .021), (26, 1.688, .019)), .0135), (7, 26, ((22, 1.768, .031), (34, 1.735, .027), (42, 1.700, .021)), .0110), (4, 25, ((9, 1.770, .031), (15, 1.738, .026), (17, 1.700, .020), (13, 1.672, .020)), .0085), (9, 27, ((29, 1.768, .030), (44, 1.742, .027), (56, 1.712, .024)), .0070)): fleco(*q, mat=CANA)
for l in (1, -1):
    for g0, z1, r in ((66, 1.652, .0095), (76, 1.640, .0100), (100, 1.655, .0110)): hoja_pelo([craneo.punto(l * g0, 62, .010), craneo.punto(l * g0, 76, .020), cara.punto(l * (g0 + 2), 1.700, .016), cara.punto(l * (g0 + 3), z1, .013)], A([.6, 1., .75, .02]) * r, .4, 6, 14, 'head')
    for g0, z1, r in ((112, 1.622, .0110), (122, 1.605, .0125), (133, 1.600, .0125), (144, 1.590, .0130), (155, 1.592, .0130), (166, 1.585, .0130), (176, 1.590, .0130)): hoja_pelo([craneo.punto(l * g0, 84, .010), craneo.punto(l * g0, 98, .018), cuello.punto(l * g0, 1.630, .018), cuello.punto(l * (g0 - 4), z1, .013)], A([.7, 1., .8, .02]) * r, .4, 6, 14, pesa_pelo)
# pendiente de la oreja izquierda
oreja = C.V[(W[:, nombres.index('head')] > .5) & (C.V[:, 0] > 0) & (np.abs(zi(C.V[:, 2]) - 1.668) < .008) & (C.V[:, 1] > -.045)]; po = oreja[oreja[:, 0].argmax()] + A([.003, 0, -.004]); t = np.linspace(0, math.tau, 15)
O.tubo(po + np.stack([.0*t, .0055 * np.sin(t), .0070 * np.cos(t) - .004], 1), .0014, 5, MECA, 'head', tapas=False); O.tubo([po - ARRIBA * .011, po - ARRIBA * .013, po - ARRIBA * .031, po - ARRIBA * .033], [.0020, .0038, .0038, .0020], 8, MECA, 'head')

# ------------------------------------------------------------------ CAMISETA y colgante
O.grupo = 'camiseta'; O.parte = tronco_p; O.peso = 'cuerpo'
liga = lambda g, z: .0062 + .0016 * np.sin(np.radians(g) * 3 + z * 46) * (1 - paso(z, 1.30, 1.42)) + .0012 * np.sin(z * 80 - np.radians(g) * 4) * (1 - paso(z, 1.18, 1.30))
cami = Forma(tronco_p, lambda g, z: torso.punto(g, z, liga(g, z)), 1.00, 1.49, centro, na=180, nb=80); cuello_c = lambda g: 1.476 - .030 * G(lado180(g), 0, 30)
O.lienzo(lambda s, t: (lambda g: cami.punto(g, cuello_c(g) - (cuello_c(g) - 1.02) * A(t)))(vuelta(s)), 97, 44, .0024, TRAJE, cerrado=True)
gg = np.linspace(0, 360, 97); O.tubo(cami.punto(gg, cuello_c(gg), .0008), .0032, 6, TRAJE, tapas=False)
cad = np.concatenate([cuello.punto([90, 60], [1.535, 1.522], [.004, .004]), torso.punto([26, 12, 0, -12, -26], [1.480, 1.440, 1.415, 1.440, 1.480], [.007, .0085, .0095, .0085, .007]), cuello.punto([-60, -90], [1.522, 1.535], [.004, .004])]); O.tubo(cad, .0013, 5, MECA, suave=40); O.tubo([torso.punto(0, 1.414, .010), torso.punto(0, 1.396, .0115), torso.punto(0, 1.380, .011)], [.0018, .0045, .0010], 6, MECA)

# ------------------------------------------------------------------ ABRIGO de una pieza: cuerpo, solapa, cuello y faldón comparten el mismo borde
O.grupo = 'abrigo'
borde = lambda z: curva(z, [(1.02, 36), (1.10, 36), (1.20, 36), (1.32, 33), (1.42, 30), (1.50, 30)])
def holgura(g, z): r = np.radians(g); at = .5 - .5 * np.cos(r); return curva(z, [(1.02, .024), (1.10, .019), (1.20, .018), (1.30, .017), (1.40, .015), (1.50, .013)]) + (1 - paso(z, 1.36, 1.47)) * (.0034 * np.sin(r * 5 + z * 34) * at + .0022 * np.sin(z * 52 - r * 6))
abr = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura(g, z)), 1.02, 1.495, centro, na=180, nb=90)
pesa_a = lambda V: (lambda k, W0: W0 * (1 - k) + np.eye(len(nombres))[nombres.index('pelvis')] * k)(paso(zi(V[:, 2]), 1.14, 1.045)[:, None], tronco_p.pesos(V))
def cuerpo_a(s, t): z = 1.488 - .440 * A(t); e = borde(z); return abr.punto(e + (360 - 2 * e) * A(s), z, 0.)
forrado(cuerpo_a, 101, 38, .0040, TELA, FORRO, eje_c, pesa_a)
O.lienzo(lambda s, t: yugo.punto(*(lambda g, r: (r * np.sin(g), r * np.cos(g)))(np.radians(40 + 280 * A(s)), .066 + (.150 - .030 * G(A(s), 0, .16) - .030 * G(A(s), 1, .16)) * A(t)), .0112), 71, 14, .0030, TELA, {'spine_03': .75, 'clavicle_r': .125, 'clavicle_l': .125}, yugo.parte)
pesa_ala = {'clavicle_r': .60, 'spine_03': .26, 'upperarm_r': .14}
def fila_h(x, h, largo_=1., baja=0.):
    def f(s): y = (.150 - .272 * A(s)) * largo_; return yugo.punto(x - .010 * (2 * A(s) - 1)**2, y, h - .016 * (1 - paso(s, 0, .16)) - .012 * paso(s, .86, 1)) - ARRIBA * (baja * np.ones_like(A(s)))[..., None]
    return f
inicio = len(O.piezas); forrado(filas(fila_h(.064, .0135, .72), fila_h(.095, .0145, .92), fila_h(.128, .0150), fila_h(.158, .0155), fila_h(.180, .0160), fila_h(.192, .0150, 1., .003)), 27, 20, .0040, TELA, FORRO, (-.10, .01, 1.30), pesa_ala, yugo.parte); O.tubo(fila_h(.186, .0178)(np.linspace(.13, .88, 25)), .0011, 5, TRAJE, pesa_ala); O.espejo(inicio)
base_c = lambda: [abr.punto(30, 1.468), yugo.punto(.088 * math.sin(math.radians(52)), .104 * math.cos(math.radians(52)), .0145)] + [yugo.punto(r * math.sin(math.radians(g)), r * math.cos(math.radians(g)), .0140) for g, r in ((78, .080), (108, .076), (142, .074), (180, .073))]
mitad = A(base_c()); PIE_C = np.concatenate([mitad, mitad[-2::-1] * [-1, 1, 1]])
def cuello_a(s, t):
    """cuello alto y abierto; corto, para que se vea el del guerrero"""
    P = pasa(PIE_C, s); x = np.abs(2 * A(s) - 1); f = uni(P * [1, 1, 0] - [0, .0, 0]); al = .070 + .014 * paso(x, .55, 1.); return P + ARRIBA * (al * A(t))[..., None] + f * (.004 + (.022 + .026 * paso(x, .35, .95)) * A(t)**1.3)[..., None] + A([0, -1., 0]) * (.016 * paso(x, .7, 1.) * A(t))[..., None]
pesa_cu = {'spine_03': .62, 'neck_01': .38}; forrado(cuello_a, 61, 12, .0042, TELA, TELA, (0, 0, 1.45), pesa_cu, yugo.parte)
O.tubo(cuello_a(np.linspace(0, 1, 61), np.full(61, .985)), .0022, 5, TELA, pesa_cu)
# costuras de la espalda
z = np.linspace(1.46, 1.07, 24); O.tubo(abr.punto(np.full(24, 180.), z, .0022), .0010, 4, TRAJE, pesa_a); O.tubo(abr.punto(np.linspace(118, 242, 40), 1.392 + .012 * np.cos(np.linspace(-2, 2, 40)), .0022), .0010, 4, TRAJE, pesa_a)
for l in (1, -1): O.tubo(abr.punto(180 + l * np.linspace(52, 34, 24), np.linspace(1.385, 1.07, 24), .0022), .0010, 4, TRAJE, pesa_a)

# FALDÓN: tela viva en el combate, de bajo en picos y abierto por detrás
def pesa_larga(V):
    z = zi(V[:, 2]); t = np.clip((1.05 - z) / .50, 0, 1); m = .86 * paso(t, .05, .75); d = paso(-V[:, 0], -.085, .085); b = paso(.60 - z, 0., .34) * .80; r = np.zeros((len(V), len(nombres))); r[:, nombres.index('pelvis')] = 1 - m
    for l, k in (('r', d), ('l', 1 - d)): r[:, nombres.index('thigh_' + l)] = m * k * (1 - b); r[:, nombres.index('calf_' + l)] = m * k * b
    return r
bajo = lambda s: np.interp(s, [0, .10, .20, .33, .485, .5, .515, .67, .80, .90, 1], [.735, .565, .690, .585, .720, .44, .720, .585, .690, .565, .735]) + .008 * np.sin(s * 61)
def cola(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); z = 1.080 - bajo(s) * t; g0 = 36 + 7 * t; g = g0 + (360 - 2 * g0) * s; P0 = abr.punto(g, np.maximum(z, 1.030), -.0040 + .0070 * paso(t, .03, .10)); n = cintura.normal(g); at = np.sin(np.radians(g) / 2)**2; lat = np.sin(np.radians(g))**2
    o = np.sin(s * 5 * math.tau + .6) + .35 * np.sin(s * 11 * math.tau + 1.2 + 2 * t); return P0 * [1, 1, 0] + zc(z)[..., None] * ARRIBA + n * (.006 * paso(t, 0, .25) + (.050 + .095 * at + .062 * lat) * t**1.08 + .019 * paso(t, 0, .7) * np.sign(o) * np.abs(o)**.85 + h)[..., None]
O.grupo = 'faldon'; O.peso = pesa_larga; forrado(cola, 141, 28, .0040, TELA, FORRO, eje_c)
# el vivo claro recorre todo el borde: cuello, solapa y faldón
O.grupo = 'abrigo'; O.peso = 'cuerpo'
for l in (1, -1):
    e = lambda f: f if l > 0 else 1 - f; y = np.linspace(0, 1, 40); O.tubo(cuello_a(np.full(12, e(.004)), np.linspace(0, 1, 12)), .0032, 6, CINTA, pesa_cu); z = np.linspace(1.470, 1.050, 40); O.tubo(abr.punto(l * borde(z), z, .0006), .0032, 6, CINTA, pesa_a)
    O.grupo = 'faldon'; O.tubo(cola(np.full(40, e(.002)), y, .0004), .0032, 6, CINTA, pesa_larga); O.grupo = 'abrigo'
O.grupo = 'faldon'; O.tubo(cola(np.linspace(0, 1, 140), np.full(140, .996), .0002), .0016, 5, TELA, pesa_larga)
# el arco blanco, roto en trozos, en el faldón izquierdo
falda_c = Pano(tronco_p, lambda s, t: cola(s, t), lambda P: P * [1, 1, 0] - [0, .015, 0], (.55, .985), (.20, .97), 70, 50)
ang = np.linspace(-40, 235, 34)
for i, a0 in enumerate(ang):
    if i % 7 == 5: continue
    for j, (r0, r1) in enumerate(((.112, .126), (.127, .138))):
        a1 = a0 + rz.uniform(5.6, 7.8); a2 = a0 + (j * 1.5) + rz.uniform(-1, 1); d = rz.uniform(-.002, .002); c0 = A([.800, .640]); ee = A(falda_c.escala(c0)); q = [c0 + A([-(r + d) * math.cos(math.radians(x)), -(r + d) * math.sin(math.radians(x)) * 1.05]) / ee for r, x in ((r0, a2), (r1, a2 + rz.uniform(-2, 2)), (r1, a1), (r0, a1 + rz.uniform(-2, 2)))]
        O.lienzo(lambda s, t: (lambda u, v: falda_c.punto(*[((q[0][k] * (1 - u) + q[3][k] * u) * (1 - v) + (q[1][k] * (1 - u) + q[2][k] * u) * v) for k in (0, 1)], .0032))(A(s), A(t)), 3, 3, .0006, CINTA, pesa_larga)

# ------------------------------------------------------------------ MANGAS remangadas por encima del codo
O.grupo = 'manga_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.05, 1.5, tope=.13, suaviza=(12, .012))
def alto_m(g, b): r = np.radians(g); k = paso(b, .15, .6); return curva(b, [(-.05, .0110), (.15, .0125), (.45, .0165), (.75, .0210), (1.0, .0230), (1.2, .0215)]) + k * (.0058 * np.abs(np.sin(b * 13 + 1.5 * np.sin(r + .5) + .4 * np.sin(3 * r))) - .0020 + .0022 * np.sin(r * 5 + b * 8))
O.lienzo(lambda s, t: manga_c.punto(A(s) * 360, -.05 + 1.13 * A(t), alto_m(A(s) * 360, -.05 + 1.13 * A(t))), 57, 44, .0036, TELA, cerrado=True)
for k, (b0, b1, h) in enumerate(((1.02, 1.17, .0060), (1.09, 1.23, .0100))): O.lienzo(lambda s, t: manga_c.punto(A(s) * 360, b0 + (b1 - b0) * A(t) + .012 * np.sin(np.radians(A(s) * 360) * 2 + k), .0215 + h + .0050 * np.sin(np.pi * A(t)) + .0016 * np.sin(np.radians(A(s) * 360) * 7 + 9 * A(t))), 57, 8, .0038, TELA, cerrado=True)
O.espejo(inicio)
# guantes sin dedos: muñequera y nudillera
O.grupo = 'guante_r'; O.peso = 'rigido'; inicio = len(O.piezas); g = np.linspace(0, 360, 41)
funda(ante, .80, .985, lambda s, t: .0044 + .0010 * np.sin(np.pi * A(t)), 41, 7, CUERO, 'rigido', brazo_p); O.tubo(ante.punto(g, .80, .0056), .0022, 6, CUERO, tapas=False); O.tubo(ante.punto(g, .885, .0062), .0030, 6, CUERO, tapas=False, ry=.0060)
O.placa(ante, [(-9, .868), (9, .868), (9, .902), (-9, .902)], .0085, .0025, mat=MECA, bisel=.0008, redondo=.002, celda=.006); O.espejo(inicio)

# ------------------------------------------------------------------ PANTALÓN de bolsillos, cinturón ceñido y cadena
O.grupo = 'pantalon'; O.parte = tronco_p; O.peso = 'cuerpo'
cad_c = Cilindro(C.parte('spine', 'pelvis', 'thigh'), eje_v(.86, 1.10, lambda z: .012), FRENTE, FUERA, .90, 1.08, tope=.30, suaviza=(8, .012), planos=(0, 0, 1), na=144, nb=40)
O.lienzo(lambda s, t: cad_c.punto(vuelta(s), 1.062 - .135 * A(t), .0100 + .0010 * np.sin(np.radians(vuelta(s)) * 6 + 20 * A(t))), 81, 14, .0030, PANTALON, cerrado=True)
O.grupo = 'pernera_r'; O.parte = pierna_p; inicio = len(O.piezas)
pata = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -1.06, 1.0, tope=.17, suaviza=(10, .016))
def alto_pt(g, b): r = np.radians(g); k = paso(b, -.55, -.1); return curva(b, [(-1.06, .009), (-.7, .013), (-.3, .018), (0., .024), (.30, .023), (.52, .025), (.68, .025), (.78, .016)]) + k * (.0048 * np.sin(b * 17 + 2.1 * np.sin(r + .4)) + .0036 * np.sin(r * 5 - b * 6)) + .0070 * paso(b, .42, .60) * np.abs(np.sin(b * 26 + 1.2 * np.sin(2 * r)))
O.lienzo(lambda s, t: pata.punto(A(s) * 360, -1.05 + 1.80 * A(t), alto_pt(A(s) * 360, -1.05 + 1.80 * A(t))), 65, 56, .0030, PANTALON, cerrado=True)
O.tubo(pata.punto(np.full(40, 2.), np.linspace(-1.0, .60, 40), alto_pt(2., np.linspace(-1., .6, 40)) + .0018), .0011, 4, TRAJE)
bol = lambda s, t, b0, b1, a0, a1, h: pata.punto(a0 + (a1 - a0) * A(s), b0 + (b1 - b0) * A(t), .025 + h - .010 * (2 * np.abs(A(s) - .5))**6 - .009 * (2 * np.abs(A(t) - .5))**6)
O.lienzo(lambda s, t: bol(s, t, -.50, -.13, -34, 38, .0), 17, 17, .0040, PANTALON, 'cuerpo'); O.lienzo(lambda s, t: bol(s, t, -.53, -.40, -37, 41, .0055), 17, 7, .0040, PANTALON, 'cuerpo')
for a_ in (-16, 20): O.tubo([pata.punto(a_, -.43, .0295), pata.punto(a_, -.43, .0350)], [.0050, .0040], 9, MECA)
O.espejo(inicio)
O.grupo = 'cinturon'; O.parte = tronco_p; O.peso = {'pelvis': .75, 'spine_01': .25}
O.lienzo(lambda s, t: cad_c.punto(vuelta(s), 1.071 - .034 * A(t), .0150), 81, 5, .0042, CUERO, cerrado=True)
O.placa(cad_c, [(-10, 1.074), (10, 1.074), (10, 1.034), (-10, 1.034)], .0165, .0035, mat=MECA, bisel=.0010, redondo=.003, celda=.008); O.placa(cad_c, [(-6, 1.066), (6, 1.066), (6, 1.042), (-6, 1.042)], .0195, .0018, mat=CUERO, bisel=.0005, redondo=.002, celda=.006)
for g0 in (22, -22): O.tubo(cad_c.punto(np.full(5, g0), np.linspace(1.078, 1.030, 5), .0185), .0034, 6, PANTALON, ry=.0018)
cd = cad_c.punto([30, 36, 46, 56, 62], [1.036, 1.005, .985, .998, 1.034], [.022, .026, .028, .027, .022]); cd = pasa(cd, np.linspace(0, 1, 27))
for i in range(26):                                         # eslabones alternos
    m, d = (cd[i] + cd[i + 1]) / 2, uni(cd[i + 1] - cd[i]); u = uni(np.cross(d, ARRIBA + A([.1, .2, 0]))); w = np.cross(d, u); u = u if i % 2 else w; t = np.linspace(0, math.tau, 9); O.tubo(m + d * (np.cos(t) * .0062)[:, None] + u * (np.sin(t) * .0034)[:, None], .0011, 4, MECA, 'pelvis', tapas=False)

# ------------------------------------------------------------------ BOTAS altas de cordones
O.grupo = 'bota_r'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def cana(s, t): g = A(s) * 360; b = .64 + .40 * A(t); return pata.punto(g, np.minimum(b, .985), curva(b, [(.64, .0200), (.70, .0165), (.85, .0140), (.93, .0130), (1.04, .0030)]) + .0016 * np.sin(b * 60 + np.radians(g) * 2)) - ARRIBA * (np.maximum(b - .985, 0) * .45)[..., None]
O.lienzo(cana, 45, 18, .0040, CUERO, cerrado=True)
for b, r in ((.645, .0042), (.700, .0034), (.800, .0030)): O.tubo(pata.punto(g, b, .0200 if b < .7 else .0170), r, 6, CUERO, tapas=False, ry=r * 1.8)
O.placa(pata, [(-12, .688), (6, .688), (6, .714), (-12, .714)], .0190, .0025, mat=MECA, bisel=.0008, redondo=.002, celda=.007)
O.parte = pie_p; O.lienzo(lambda s, t: bota(s * -360, -.045 + 1.21 * t), 37, 28, .003, CUERO, cerrado=True); pon_suela(TRAJE); O.peso = 'foot_r'
for k in range(6): b = .30 + .062 * k; O.tubo(calzado.punto([-26, 0, 26], [b + .02, b, b + .02], [.0040, .0058, .0040]), .0021, 5, TRAJE, suave=7)
O.espejo(inicio)

# ------------------------------------------------------------------ DAGA: la que se empuña y las dos vainas de los riñones
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
def daga(L=.46):
    """acero oscuro de un filo, con el canto violeta. Origen en el puño; la hoja sube por +Z y el filo mira a -Y"""
    ov = lambda z, rx, ry, n=12, y=0.: np.stack([rx * np.cos(np.arange(n) / n * math.tau), y + ry * np.sin(np.arange(n) / n * math.tau), np.full(n, z)], 1)
    def lof(an, mat, tapas=True): n = len(an[0]); m = len(an); K.pon(np.concatenate(an), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))] if tapas else []), mat)
    lof([ov(z, .0120 + .0012 * math.sin(z * 210), .0158 + .0012 * math.sin(z * 210) + .002 * math.cos(z * 30)) for z in np.linspace(-.072, .058, 27)], CUERO); lof([ov(-.090, .006, .008), ov(-.086, .0125, .0165), ov(-.074, .0135, .0180), ov(-.070, .0115, .0155)], MECA)
    lof([ov(.056, .010, .020), ov(.060, .0125, .036), ov(.068, .0125, .038), ov(.073, .009, .024)], MECA); G0 = .070; N, ani = 34, []
    for i in range(N + 1):
        s = i / N; z = G0 + s * L; w = .0205 * (1 - .10 * s) * (1 + .16 * math.sin(math.pi * min(1, s * 1.15))); gr = .0042 * (1 - .4 * s); c = .030 * s * s; pu = max(0., (s - .74) / .26); lomo, filo = c + w * (1 - pu**1.6 * .9), c - w * (1 - pu**2.6 * 1.15); gr *= 1 - .85 * pu; m1, m2 = filo + (lomo - filo) * .60, filo + (lomo - filo) * .30; ani.append(A([(0, lomo, z), (-gr, m1, z), (-gr * .7, m2, z), (0, filo, z), (gr * .7, m2, z), (gr, m1, z)]))
    F, MM = [], []
    for j in range(N):
        for i in range(6): F.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)); MM.append(PINTURA if i in (2, 3) else PLACA)
    F += [tuple(range(6))[::-1], tuple(N * 6 + i for i in range(6))]; MM += [PLACA, PINTURA]; K.pon(np.concatenate(ani), F, MM)
daga()

# ------------------------------------------------------------------ CUERPO
viste_cuerpo(lambda z, g, de: de('lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand') | de('spine', 'clavicle', 'neck') & (z > 1.40), guante=lambda z, g, de: de('hand', 'ik_hand', 'index_01', 'middle_01', 'ring_01', 'pinky_01', 'thumb_01'), tela=lambda z, g, de: de('clavicle', 'spine', 'upperarm') & (z > 1.34) & (np.abs(g) > 40), nariz=1.05, quijada=.11)
