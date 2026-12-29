"""Rai, el caballero de SoloWarriors, rehecho con los patrones de este proyecto.

Conserva lo que el usuario decidió allí: armadura de un solo color marfil y simétrica, ribetes y bandas de oro, hombreras con pared junto
al cuello y volutas, cadera y rodillas con púas, telas rojas, penacho de seda, escudo doblado por el medio y espada ancha de bronce. No tiene cara.
Lo que cambia es la factura: labrado trazado a medida, esmalte limpio, dorsos terminados y todas las piezas asentadas en el cuerpo.
"""
from armadura_labrado import *
O.canto = 1.0
ORO, BRONCE, FONDO, ROJO, GRANA, MALLA, FORRO, SEDA = PORCELANA, MECA, PINTURA, CARMIN, CINTA, TRAJE, MIMBRE, PELO
picos = lambda x0, x1, z, n, h, z0: [(x0 + (x1 - x0) * i / (2 * n), z - (h if i % 2 else 0)) for i in range(2 * n + 1)]

# ------------------------------------------------------------------ patrones con cuerpo robusto: el bulto va en la armadura, el cuerpo no cambia
tronco_s = Cilindro(tronco_p, eje_v(.86, 1.56, lambda z: float(np.interp(z, (1.1, 1.3, 1.52), (.012, .020, .012)))), FRENTE, FUERA, .88, 1.55, tope=.30, suaviza=(13, .026), planos=(0, 0, 1), na=180, nb=118)
fuerte = capa(tronco_s, lambda g, z: curva(np.clip(z, .88, 1.55), [(.88, .006), (1.10, .002), (1.20, .001), (1.32, .004), (1.42, .006), (1.50, .006), (1.55, .006)]))
rodilla = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -.32, .24, tope=.15, suaviza=(10, .016), na=120, nb=60)
P_ = [(0, 1.858, .0006, .0006, .0006), (0, 1.8530, .021, .026, .026), (0, 1.840, .044, .056, .055), (0, 1.819, .0650, .085, .083), (0, 1.790, .0830, .107, .105), (0, 1.755, .0940, .119, .114), (0, 1.720, .0995, .126, .116), (0, 1.690, .100, .130, .108), (0, 1.660, .092, .130, .096), (0, 1.630, .077, .124, .084), (0, 1.596, .060, .108, .072)]
P_ = A(P_)[:, 1:]; YC = -.050; arco = np.r_[0, np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 2])))]; S_ = lambda z: np.interp(-np.interp(A(z), (1.59, 1.755, 1.862), (1.59, 1.755, 1.858)), -P_[:, 0], arco); ZY = lambda z: z; zy = lambda z: zc(np.minimum(ZY(z), 1.80)) + np.maximum(ZY(z) - 1.80, 0)      # zc no pasa de la coronilla: por encima se suma lo que falta
def yelmo_f(g, b):
    z, l, f, t = (curva(b, list(zip(arco, P_[:, i]))) for i in range(4)); r = np.radians(g); s, c = np.sin(r), np.cos(r); n = 2.12; k = (np.abs(s)**n + np.abs(c)**n)**(-1 / n); return np.stack([-s * k * l * .900, YC - c * k * np.where(c > 0, f, t) * .925, zy(z)], -1)
casco = Forma(cabeza_p, yelmo_f, .004, arco[-1], lambda b: np.stack([0 * b, 0 * b + YC, zc(curva(b, list(zip(arco, P_[:, 0]))) * .55 + 1.715 * .45)], -1), na=160, nb=110)
ca = lambda q: [(g, float(S_(z))) for g, z in q]

# ------------------------------------------------------------------ YELMO: casquete de oro, frontal en caballete, visera afilada con respiraderos y nuca de láminas
O.grupo = 'casco'; O.parte = cabeza_p; O.peso = 'head'
O.lienzo(lambda s, t: casco.punto(180 - 360 * s, .006 + (S_(1.612) - .006) * t, .0005), 97, 46, .004, PLACA, cerrado=True)
O.lienzo(lambda s, t: casco.punto(92 - 184 * s, S_(1.785) + (S_(1.700) - S_(1.785)) * t, .0026), 60, 10, .002, TELA)      # la sombra de los ojos
medio = [(5, 1.856), (13, 1.8535), (30, 1.846), (55, 1.838), (84, 1.832), (92, 1.815), (94, 1.770), (94, 1.742), (84, 1.770), (62, 1.781), (40, 1.793), (18, 1.812), (6, 1.826)]
for l in (1, -1):
    h = chapa(casco, es(l, ca(medio)), .0026, .0018, .0017, mat=FONDO, bisel=.0006, redondo=.0012, celda=.006, dorso=False)
    sg = l; ta = suave(es(l, ca([(10, 1.836), (24, 1.822), (42, 1.815), (58, 1.800), (74, 1.796), (84, 1.782), (90, 1.758)])), 7); ramaje(h, ta, ((.10, .0085, 1, .8, 1.4, 2), (.24, .0110, -1, .9, 1.5, 2), (.40, .0080, 1, .8, 1.4, 1), (.52, .0125, -1, 1, 1.5, 3), (.70, .0075, 1, .8, 1.4, 1), (.80, .0090, -1, .9, 1.4, 2)), .00125, -sg, .0011)
    nuca = chapa(casco, es(l, ca([(97, 1.836), (140, 1.838), (174, 1.840), (174, 1.690), (140, 1.694), (112, 1.712), (97, 1.760)])), .0026, .0040, .0019, surcos=[es(l, ca([(108, 1.822), (106, 1.768), (118, 1.728), (166, 1.708)])), es(l, ca([(150, 1.828), (148, 1.712)]))], celda=.009)
cresta = np.concatenate([casco.punto(np.zeros(16), np.linspace(S_(1.826), .010, 16), .0035), casco.punto(np.full(26, 180.), np.linspace(.010, S_(1.688), 26), .0035)])
O.tubo(cresta, [.0036, .0052, .0056, .0054, .0044], 8, ORO, ry=[.0050, .0085, .0095, .0085, .0050]); O.tubo(cresta + A([0, 0, .0]), [.0058, .0076, .0080, .0076, .0062], 8, BRONCE, ry=[.0022, .0034, .0036, .0034, .0024])
cab = lambda q, k, w: k * np.clip(1 - np.abs(q[:, 0]) / w, 0, 1)**1.25
frontal = chapa(casco, simetrica(ca([(0, 1.826), (20, 1.806), (42, 1.7925), (64, 1.782), (90, 1.769), (92, 1.752), (72, 1.7545), (48, 1.7540), (24, 1.7440), (0, 1.7290)])), .0046, .0046, .0021, relieve=lambda q: cab(q, .0090, 34) + .0035 * np.exp(-((q[:, 1] - S_(1.757)) / .008)**2), celda=.0062, guias=[ca([(0, 1.820), (0, 1.735)])], surcos=[es(l, ca([(8, 1.806), (30, 1.778), (56, 1.768), (84, 1.762)])) for l in (1, -1)])
for l in (1, -1): voluta(frontal, (l * 74, float(S_(1.7645))), .0048, 180 if l > 0 else 0, l, 1.3, .0010, .0008, ORO, 16)
O.tubo(casco.punto(A([0, 0, 0]), A([float(S_(z)) for z in (1.824, 1.795, 1.732)]), A([.0102, .0186, .0186])), [.0012, .0021, .0012], 6, ORO)
visera = [(0, 1.7120), (24, 1.7290), (48, 1.7400), (70, 1.7430), (90, 1.7440), (93, 1.712), (88, 1.678), (72, 1.657), (48, 1.638), (22, 1.614), (0, 1.602)]; filo_v = lambda q: cab(q, .0135, 52) + .0040 * np.sin(np.pi * np.clip((q[:, 1] - S_(1.74)) / .12, 0, 1))
rend = [[(l * g, float(S_(z0 - .0002 * g))), (l * (g - 1.0), float(S_(z1 + .00065 * g)))] for l in (1, -1) for g, z0, z1 in ((13, 1.700, 1.640), (20.5, 1.705, 1.642), (28, 1.709, 1.644), (35.5, 1.712, 1.647), (43, 1.7145, 1.651), (50.5, 1.716, 1.656))]
v = chapa(casco, simetrica(ca(visera)), .0044, .0046, .0021, relieve=filo_v, celda=.0056, luz=rend, color=TELA, ancho=.0044, guias=[ca([(0, 1.706), (0, 1.607)])], surcos=[es(l, ca([(62, 1.732), (60, 1.690), (52, 1.655)])) for l in (1, -1)])
O.tubo(casco.punto(np.zeros(7), np.linspace(S_(1.710), S_(1.604), 7), 0.0098 + .0135 + .0040 * np.sin(np.linspace(.2, 2.9, 7))), [.0012, .0024, .0024, .0012], 6, ORO)
for l in (1, -1):
    q = casco.punto(l * 96., S_(1.742), .0040); broche(marco_en(q, casco.normal(l * 96., S_(1.742))), .0125, 'head')      # el eje de la visera
    cuentas(frontal, es(l, ca([(84, 1.759), (62, 1.7600)])), .0021)
    cuentas(nuca, es(l * (1 if l < 0 else 1), ca([(104, 1.828), (128, 1.829), (152, 1.830), (168, 1.700), (146, 1.700)])) if l < 0 else ca([(-104, 1.828)]), .0021)
for k in range(3):                                         # cubrenuca: tres láminas que abren hacia abajo, con el pico en el centro
    z = 1.700 - .030 * k; chapa(casco, [(98, S_(z - .004)), (140, S_(z)), (180, S_(z)), (220, S_(z)), (262, S_(z - .004)), (260, S_(z - .036)), (222, S_(z - .038)), (180, S_(z - .046)), (138, S_(z - .038)), (100, S_(z - .036))], .0032 + .0012 * k, .0040, .0019, onda=lambda q, z=z: .0100 * np.clip((q[:, 1] - S_(z)) / .040, 0, 1)**1.4 + .004 * k, pesos='head' if k < 2 else {'head': .5, 'neck_01': .5}, celda=.009)
M = np.eye(4); M[:3, 3] = [0, YC + .020, zy(1.8570)]; O.torno([(.0170, -.010), (.0172, .002), (.0140, .0045), (.0098, .008), (.0088, .016), (.0112, .021), (.0118, .027), (.0100, .030), (.0060, .030)], 20, M, ORO)
# penacho: mechones de seda que nacen juntos, suben y caen por detrás del cuello del yelmo
az = np.random.default_rng(4); base = M[:3, 3] + [0, 0, .024]
for i in range(64):
    u, w_ = az.uniform(-1, 1), az.uniform(0, 1); L = .84 + .28 * w_; x = u * (.072 - .016 * w_); t = np.linspace(0, 1, 15); s_ = az.uniform(-.012, .012)
    y = curva(t, [(0, 0), (.16, .018), (.38, .090), (.62, .172), (.82, .206), (1, .196)]) * L; z = curva(t, [(0, 0), (.16, .066), (.38, .096 + .020 * w_), (.62, .040 + .012 * w_), (.82, -.080), (1, -.225)]) * L; q = base + np.stack([x * paso(t, 0, .55) + s_ * np.sin(t * 7 + i), y - .014 * abs(u), z - .020 * abs(u) * t + .004 * np.sin(t * 9 + i * 2)], 1); O.tubo(q, [.0026, .0060, .0080, .0074, .0052, .0004], 6, SEDA, ry=[.0022, .0040, .0050, .0044, .0030, .0004], arriba=(1, 0, 0))

# ------------------------------------------------------------------ GOLA: cuello alto, abierto por delante, con su cenefa
O.grupo = 'gola'; O.parte = C.parte('spine', 'neck', 'clavicle'); O.peso = {'spine_03': .72, 'neck_01': .28}
G_ = A([(1.450, .184, .1300, .121), (1.480, .172, .1270, .116), (1.510, .152, .1230, .110), (1.540, .128, .1180, .103), (1.570, .1090, .1140, .098), (1.600, .0985, .1110, .096), (1.650, .1040, .1185, .103)])
def gola_f(g, z): l, f, t = (curva(np.clip(z, 1.45, 1.65), list(zip(G_[:, 0], G_[:, i]))) for i in (1, 2, 3)); r = np.radians(g); s, c = np.sin(r), np.cos(r); k = (np.abs(s)**2.2 + np.abs(c)**2.2)**(-1 / 2.2); return np.stack([-s * k * l * kh, -.012 - .012 * paso(z, 1.52, 1.62) - c * k * np.where(c > 0, f, t), zc(z)], -1)
gola = Forma(O.parte, gola_f, 1.45, 1.65, lambda z: np.stack([0 * z, 0 * z - .012, zc(z)], -1), na=120, nb=60)
alto_g = lambda g: 1.592 + .040 * paso(np.abs(g), 25, 95)
O.lienzo(lambda s, t: gola.punto(180 - 360 * s, 1.462 + (alto_g(180 - 360 * s) - 1.462) * t, .0), 97, 26, .006, PLACA, cerrado=True); g = np.linspace(180, -180, 97); O.tubo(gola.punto(g, alto_g(g), .0), .0042, 8, ORO, tapas=False); O.tubo(gola.punto(g, alto_g(g) - .010, .0030), .0013, 6, ORO, tapas=False)
O.lienzo(lambda s, t: gola.punto(180 - 360 * s, 1.500 + (alto_g(180 - 360 * s) - .006 - 1.500) * t, -.0055), 61, 8, .002, TELA, cerrado=True)
O.tubo(gola.punto(np.linspace(180, -180, 97), 1.4635, .0010), .0036, 7, ORO, tapas=False)
class Liso(Chapa):
    """adornos sobre una superficie de altura fija"""
    def __init__(s, c, h, pesos): s.c, s.pesos = c, pesos; s.H = lambda q: np.full(len(q), h)
gl = Liso(gola, .003, O.peso); g = np.linspace(-128, 128, 60); cenefa(gl, np.stack([g, 1.557 + .010 * paso(np.abs(g), 25, 95)], 1), .0145, .0013)
O.tubo(gola.punto(np.linspace(180, -180, 97), 1.520, .0036), .0015, 6, ORO, tapas=False)

# ------------------------------------------------------------------ PETO: pectorales, costillas y vientre marcados; el oro baja del cuello y se afila en el centro
O.grupo = 'peto'; O.parte = tronco_p; O.peso = 'rigido'; CORAZA = {'spine_03': .62, 'spine_02': .28, 'spine_01': .10}
def pesa_cota(V):
    """la cota va prendida a la coraza y, de la cintura para abajo, a la cadera: así el cuerpo no asoma al agacharse"""
    k = paso(zi(V[:, 2]), 1.10, 1.21); r = np.zeros((len(V), len(nombres)))
    for n, w in CORAZA.items(): r[:, nombres.index(n)] = k * w
    r[:, nombres.index('pelvis')] += 1 - k; return r
O.lienzo(lambda s, t: tronco_s.punto(180 - 360 * s, 1.490 - .59 * t, .0020), 73, 36, .003, MALLA, pesa_cota, cerrado=True)      # cota debajo de todo
def musculo(q):
    x, y = np.abs(q[:, 0]), q[:, 1]; bajo = 1.322 + .026 * np.clip((x - 24) / 40, 0, 1)**1.5; pec = paso(y, bajo - .008, bajo + .030) * (1 - paso(y, 1.405, 1.485)) * (1 - paso(x, 50, 82)) * paso(x, 1, 11); vientre = np.maximum(np.sin((y - 1.170) / .046 * np.pi), 0)**.7 * paso(y, 1.170, 1.186) * (1 - paso(y, 1.300, 1.312)) * (1 - paso(x, 20, 31)) * paso(x, 2, 7); costado = np.exp(-((x - 50) / 15)**2 - ((y - 1.255) / .045)**2)
    return .0115 * pec + .0055 * vientre + .0030 * costado
frente = simetrica([(0, 1.486), (20, 1.488), (40, 1.484), (56, 1.468), (66, 1.440), (74, 1.400), (86, 1.360), (97, 1.340), (98, 1.200), (70, 1.186), (40, 1.166), (16, 1.142), (0, 1.128)])
abanico = [es(l, suave([(a0, 1.315), (a1, 1.250), (a2, 1.175 + .012 * (a2 > 30))], 5)) for l in (1, -1) for a0, a1, a2 in ((34, 27, 13), (52, 44, 27), (70, 62, 46), (86, 79, 68))]
pe = chapa(fuerte, frente, .0060, .0062, .0030, relieve=musculo, celda=.0105, surcos=abanico, pesos=CORAZA)
baja = suave([(0, 1.134, 1), (3.2, 1.170), (4.2, 1.235), (6.5, 1.290), (13, 1.338), (25, 1.378), (42, 1.405), (60, 1.418, 1), (54, 1.452, 1), (36, 1.468), (16, 1.472), (0, 1.472, 1)], 7)      # media franja de oro
franja = np.concatenate([baja[:-1], (baja * [-1, 1])[1:-1][::-1]]); f_ = O.placa(fuerte, franja, 0., .0016, bisel=.0007, redondo=.0004, celda=.0085, dorso=False, mat=FONDO, onda=pe.H, pesos=pe.pesos); fr = Chapa(fuerte, lambda q: pe.H(q) + .0016, pe.p); L = np.vstack([franja, franja[:2]]); fr.tubo(L, .0022, ORO, .0002, 7)
for l in (1, -1):                                          # roleos compuestos para esta franja: tallo doble que baja y se afila
    ta = suave(es(l, [(3.6, 1.312), (6.0, 1.352), (11, 1.388), (19, 1.418), (30, 1.436), (43, 1.440), (56, 1.4400)]), 8); ramaje(fr, ta, ((.06, .0085, 1, .8, 1.4, 1), (.20, .0125, 1, .9, 1.45, 2), (.24, .0125, -1, .9, 1.5, 2), (.40, .0170, 1, 1., 1.5, 3), (.46, .0150, -1, 1., 1.5, 3), (.62, .0150, 1, 1., 1.45, 3), (.68, .0140, -1, 1., 1.45, 2), (.84, .0105, 1, .9, 1.4, 2), (.88, .0105, -1, .9, 1.4, 2)), .0017, -l, .0011)
for z in np.arange(1.152, 1.305, .0165): cuentas(fr, [(0, z)], .0027 if z < 1.2 else .0032, ORO, .0002)
mz = marco_en(fuerte.punto(0., 1.4180, float(pe.H(A([(0, 1.418)]))[0]) + .002), fuerte.normal(0., 1.418)); broche(mz, .0190, pe.pesos)
q = fuerte.punto(-41., 1.4440, .016); N_ = fuerte.normal(-41., 1.444); broche(marco_en(q, N_), .0150, pe.pesos); bolas([q + N_ * .0045], [N_], .0068, ROJO, pe.pesos, None, 14)      # el broche de los cordones rojos
for dx, l_, w in ((-.007, .115, .0034), (.000, .150, .0038), (.007, .098, .0032), (.003, .070, .0030)): t = np.linspace(0, 1, 9); g_ = -41 - (dx / .0022) + 2.2 * np.sin(t * 5 + dx * 300); z = 1.436 - l_ * t; qq = np.stack([g_, z], 1); O.tubo(fuerte.punto(g_, z, pe.H(qq) + .0040), [w * .8, w, w * .9, w * 1.5, .0006], 7, ROJO, pe.pesos)
# dorso: omóplatos, canesú labrado, espina y tres láminas hasta el cinto
omo = lambda q: .0130 * np.exp(-((np.abs(q[:, 0] - 180) - 38) / 20)**2 - ((q[:, 1] - 1.385) / .055)**2) + .0075 * np.clip(1 - np.abs(q[:, 0] - 180) / 10, 0, 1)
D = lambda q: q + [(360 - x, y) for x, y in q[::-1] if abs(x - 180) > 1e-9]
es_ = chapa(fuerte, D([(110, 1.340), (106, 1.385), (114, 1.440), (128, 1.474), (150, 1.488), (180, 1.490)])[::1] + [(250, 1.262), (222, 1.244), (200, 1.226), (180, 1.212), (160, 1.226), (138, 1.244), (110, 1.262)], .0060, .0060, .0030, relieve=omo, celda=.0095, pesos=CORAZA, surcos=[suave(q, 6) for l in (1, -1) for q in ([(180 + l * 46, 1.420), (180 + l * 34, 1.330), (180 + l * 12, 1.235)], [(180 + l * 62, 1.370), (180 + l * 50, 1.300), (180 + l * 28, 1.242)])])
g = np.linspace(125, 235, 40); cenefa(es_, np.stack([g, 1.424 - .010 * np.cos(np.radians((g - 180) * 1.6))], 1), .0155, .0015); es_.tubo([(180, z) for z in np.linspace(1.396, 1.222, 16)], [.0016, .0032, .0032, .0016], ORO, .0002)
for l in (1, -1): ramaje(es_, suave([(180, 1.250), (180 + l * 5, 1.290), (180 + l * 4, 1.330), (180 + l * 11, 1.368), (180 + l * 17, 1.395)], 8), ((.10, .0085, -1, .8, 1.4, 1), (.34, .0125, 1, .9, 1.4, 2), (.52, .0110, -1, .9, 1.4, 1), (.74, .0160, 1, 1., 1.4, 2), (.90, .0130, -1, .9, 1.4, 2)), .0017, l, .0006)
for k in range(3):
    z = 1.250 - .038 * k; chapa(fuerte, [(104, z), (140, z), (180, z - .010), (220, z), (256, z), (256, z - .040), (222, z - .042), (180, z - .062), (138, z - .042), (104, z - .040)], .0045 - .0008 * k, .0046, .0021, onda=lambda q, z=z: .0050 * np.clip((z - q[:, 1]) / .045, 0, 1), relieve=lambda q: .0060 * np.clip(1 - np.abs(q[:, 0] - 180) / 9, 0, 1), pesos={'spine_01': .35, 'spine_02': .45, 'spine_03': .20} if k < 2 else {'pelvis': .35, 'spine_01': .65}, celda=.010)
for k in range(2):
    z = 1.196 - .034 * k; chapa(fuerte, [(99, z - .004), (60, z), (24, z - .010), (0, z - .034), (-24, z - .010), (-60, z), (-99, z - .004), (-99, z - .040), (-60, z - .040), (-24, z - .054), (0, z - .076), (24, z - .054), (60, z - .040), (99, z - .040)], .0040 - .0010 * k, .0044, .0020, relieve=lambda q: .0050 * np.clip(1 - np.abs(q[:, 0]) / 9, 0, 1), pesos={'spine_01': .45, 'spine_02': .45, 'spine_03': .10} if k == 0 else {'pelvis': .35, 'spine_01': .65})
for l in (1, -1):                                          # costado: correas y hebillas que cierran peto y espaldar
    for z in (1.300, 1.245): O.placa(fuerte, es(l, [(84, z - .009), (120, z - .009), (120, z + .009), (84, z + .009)]), .0128, .0028, bisel=.0010, redondo=.002, mat=CUERO, pesos=CORAZA); h = chapa(fuerte, es(l, [(97, z - .012), (106, z - .012), (106, z + .012), (97, z + .012)]), .0145, .0036, 0, mat=ORO, celda=.006, pesos=CORAZA, surcos=[es(l, [(99, z), (104, z)])])

# ------------------------------------------------------------------ HOMBROS: cúpula, dos láminas, pared del cuello y volutas. Los dos iguales
O.grupo = 'hombrera_r'; O.parte = hombro_p; HO = {'upperarm_r': .30, 'upperarm_twist_01_r': .30, 'clavicle_r': .40}; O.peso = HO; inicio = len(O.piezas)
hom = capa(hombro, lambda a_, b_: .006 + .022 * np.exp(-((b_ - .045) / .060)**2) * np.clip(1 - (np.abs(a_) / .13)**2, 0, 1))
O.placa(hom, [(-.082, .055), (-.045, .092), (.045, .092), (.082, .055), (.086, -.050), (.055, -.088), (-.055, -.088), (-.086, -.050)], -.004, .004, mat=TELA, dorso=True, celda=.016)
sube = lambda b1, b0, k: (lambda q: k * (1 - np.clip((q[:, 1] - b0) / (b1 - b0), 0, 1))**1.35)
for b1, b0, m, h, k in ((-.004, -.066, .090, .0050, .020), (.040, -.026, .094, .0074, .014)):
    c1 = chapa(hom, [(-m, b1 - .014), (-m * .5, b1), (0, b1 + .002), (m * .5, b1), (m, b1 - .014), (m * 1.06, b0 + .030), (m * .92, b0 + .006), (m * .55, b0 + .004), (m * .24, b0 - .008), (0, b0 - .018), (-m * .24, b0 - .008), (-m * .55, b0 + .004), (-m * .92, b0 + .006), (-m * 1.06, b0 + .030)], h, .0060, .0030, onda=sube(b1, b0, k), dorso=True, relieve=lambda q: .0060 * np.clip(1 - np.abs(q[:, 0]) / .018, 0, 1), celda=.0095, surcos=())
    x = np.linspace(-m * .90, m * .90, 40); cenefa(c1, np.stack([x, b0 + .022 - .012 * np.clip(1 - np.abs(x) / (m * .5), 0, 1) + .010 * paso(np.abs(x), m * .6, m)], 1), .0095, .00115)
cu = chapa(hom, [(-.092, .000), (-.092, .046), (-.074, .086), (-.040, .108), (0, .116), (.040, .108), (.074, .086), (.092, .046), (.092, .000), (.060, -.010), (.028, -.016), (0, -.026), (-.028, -.016), (-.060, -.010)], .0125, .0066, .0033, onda=sube(.10, -.02, .012), abomba=.004, dorso=True, celda=.0095, surcos=[suave([(x * .5, .092), (x, .050), (x * 1.06, .026)]) for x in (.030, .062, -.030, -.062)])
x = np.linspace(-.086, .086, 40); cenefa(cu, np.stack([x, .010 - .014 * np.clip(1 - np.abs(x) / .05, 0, 1)], 1), .0120, .0013); cuentas(cu, [(x_, .031 - .013 * max(0, 1 - abs(x_) / .05)) for x_ in np.linspace(-.080, .080, 11)], .0034, ORO)
# pared: arranca de la cúpula, rodea el cuello y se abre arriba
def pared_f(s, t): g = (s - .5) * 208; r = np.radians(g); pico = np.cos(r * .62); R = .094 - .010 * np.sin(np.pi * np.clip(t, 0, 1)) + .030 * paso(t, .45, 1.) * (.35 + .65 * np.abs(np.sin(r))); base_ = 1.492 - .052 * (np.abs(g) / 104)**2; alto = .012 + .112 * np.clip(pico, 0, 1)**1.30; return np.stack([(-.226 + np.cos(r) * R) * kh, -.014 - np.sin(r) * R * 1.12, zc(base_ + alto * t)], -1)
O.parte = yugo.parte; O.peso = {'clavicle_r': .62, 'spine_03': .38}; pared = Pano(O.parte, pared_f, lambda P: P - np.stack([0 * P[..., 0] - .226, 0 * P[..., 1] - .014, P[..., 2]], -1))
pa = chapa(pared, [(.02, 0), (.25, 0), (.5, 0), (.75, 0), (.98, 0), (1, .96), (.86, 1), (.5, 1), (.14, 1), (0, .96)], .0, .0060, .0040, celda=.010, redondo=.002)
cenefa(pa, [(x_, .44 + .10 * math.sin(math.pi * x_)) for x_ in np.linspace(.13, .87, 30)], .0145, .0014); pa.tubo([(x_, .80) for x_ in np.linspace(.08, .92, 30)], .0014, ORO)
O.lienzo(lambda s, t: pared_f(.03 + .94 * s, .02 + .94 * t) - pared.normal(.03 + .94 * s, .02 + .94 * t) * .0014, 40, 10, .0016, CUERO)      # forro que se ve por dentro
# volutas sobre la axila, asentadas en una plancha festoneada
O.parte = hombro_p; O.peso = HO; pl = chapa(hom, suave([(.030, .060, 1), (.080, .066), (.122, .040), (.134, -.004), (.122, -.034, 1), (.112, -.022, 1), (.100, -.050, 1), (.084, -.030, 1), (.064, -.054, 1), (.050, -.028, 1), (.030, -.036, 1), (.024, .010)], 4, True), .0250, .0050, .0022, mat=BRONCE, celda=.007, redondo=.0005, onda=lambda q: .010 * paso(-q[:, 1], -.04, .05) - .010 * paso(q[:, 0], .095, .135))
P0 = lambda a_, b_, h: marco_en(hom.punto(a_, b_, float(pl.H(A([(a_, b_)]))[0]) + h), hom.normal(a_, b_)); broche(P0(.094, .020, .002), .0270, HO); broche(P0(.050, -.008, .002), .0170, HO, BRONCE, ORO)
for a_, b_, R, g0, v_, r in ((.054, .036, .0180, -20, 1, .0036), (.116, -.014, .0150, 120, -1, .0032), (.082, -.026, .0135, 20, -1, .0030), (.034, .012, .0105, -60, 1, .0025), (.118, .046, .0100, 200, -1, .0025)): voluta(pl, (a_, b_), R, g0, v_, 1.7, r, r * .8, ORO, 30, 1, (1, 1))
O.espejo(inicio)

# ------------------------------------------------------------------ BRAZOS: manga acolchada, brazal, codal con ala, avambrazo labrado y mano de láminas
O.grupo = 'manga_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas); acol = lambda f: (lambda s, t: .0040 + .0045 * np.abs(np.sin(t * f))**.6)
funda(brazo, .08, 1.02, acol(24), 37, 46, TELA); funda(ante, -.06, 1.0, acol(24), 37, 44, TELA)
O.grupo = 'brazal_r'; O.peso = 'rigido'
br = chapa(brazo, [(-104, .36), (-60, .30), (0, .28), (60, .30), (104, .36), (100, .66), (62, .72), (24, .73), (0, .77), (-24, .73), (-62, .72), (-100, .66)], .0095, .0050, 0, relieve=lambda q: .0040 * np.clip(1 - np.abs(q[:, 0]) / 16, 0, 1), celda=.010); q = A([(-101, .37), (-60, .312), (0, .292), (60, .312), (101, .37), (97, .652), (62, .708), (24, .718), (0, .756), (-24, .718), (-62, .708), (-97, .652)]); q = reparte(redondea(q * brazo.escala(q.mean(0)), .004), .008) / brazo.escala(q.mean(0)); br.tubo(np.vstack([q, q[:2]]), .0027, ORO, .0004, 7); g = np.linspace(-92, 92, 40); cenefa(br, np.stack([g, .645 + .040 * np.clip(1 - np.abs(g) / 40, 0, 1)], 1), .0095, .0011)
for b in (.42, .60): O.tubo(brazo.punto(np.linspace(100, 260, 20), b, .0115), .0046, 7, CUERO, ry=.0022)
CO = {'upperarm_twist_01_r': .2, 'upperarm_r': .25, 'lowerarm_r': .55}; codo_p = C.parte('upperarm', 'lowerarm', lado='r'); eje_c = uni(COLA['upperarm_r'] - H['upperarm_r']); fl = uni(uni(H['hand_r'] - H['lowerarm_r']) - eje_c); atras = uni(-fl + fuera_brazo * .35); O.parte = codo_p; O.peso = CO
codo = Esfera(codo_p, H['lowerarm_r'] - eje_c * .004, atras, np.cross(eje_c, atras), .055, .105, tope=.16, suaviza=.012, n=70); s_c = np.sign(np.dot(codo.ey, -eje_c)); Y = lambda q: [(x, s_c * y) for x, y in q]
co = chapa(codo, Y(suave([(0, .080, 1), (.030, .060), (.058, .044), (.070, .0), (.058, -.044), (.030, -.060), (0, -.076, 1), (-.030, -.060), (-.058, -.044), (-.070, 0), (-.058, .044), (-.030, .060)], 4, True)), .0130, .0062, .0030, abomba=.006, redondo=.001, relieve=lambda q: .0100 * np.clip(1 - np.abs(q[:, 0]) / .020, 0, 1), celda=.0075, guias=[Y([(0, .055), (0, -.052)])], surcos=[Y(suave([(x, .036), (x * 1.25, 0), (x, -.036)])) for x in (.026, -.026)])
for l in (1, -1):
    q = codo.punto(l * .070, 0., .0150); broche(marco_en(q, codo.normal(l * .070, 0.)), .0225, CO)
    pua(codo.punto(l * .034, s_c * .056, .020), uni(-eje_c * .9 + codo.normal(l * .03, 0.) * .5), .040, .0066, CO)
O.grupo = 'avambrazo_r'; O.parte = brazo_p; O.peso = 'rigido'
av = chapa(ante, [(-176, .20), (-120, .19), (-60, .17), (0, .10), (60, .17), (120, .19), (176, .20), (176, .84), (120, .84), (60, .85), (0, .88), (-60, .85), (-120, .84), (-176, .84)], .0100, .0056, .0025, onda=lambda q: .0120 * (1 - paso(q[:, 1], .10, .34)), celda=.0095, surcos=[suave([(x, .26), (x * 1.18, .50), (x, .78)]) for x in (78, 118, -78, -118)])
lb = O.placa(ante, suave([(0, .15, 1), (26, .24), (44, .32, 1), (40, .56), (24, .74), (0, .83, 1), (-24, .74), (-40, .56), (-44, .32, 1), (-26, .24)], 5, True), 0., .0030, bisel=.0010, redondo=.0004, celda=.006, dorso=False, mat=FONDO, onda=av.H, pesos=av.pesos); lz = Chapa(ante, lambda q: av.H(q) + .0030, av.p); q = suave([(0, .15, 1), (26, .24), (44, .32, 1), (40, .56), (24, .74), (0, .83, 1), (-24, .74), (-40, .56), (-44, .32, 1), (-26, .24)], 5, True); lz.tubo(np.vstack([q, q[:2]]), .0020, ORO)
for l in (1, -1):
    for x, b, R, g0, v_, n in ((21, .36, .0125, 180, 1, 2), (20, .53, .0108, 0, -1, 2), (11, .67, .0070, 180, 1, 1), (10, .255, .0062, 0, -1, 1)): voluta(lz, (l * x, b), R, g0 if l > 0 else 180 - g0, v_ * l, 1.6, .0013, .0008, ORO, 22, n)
lz.tubo([(0, b) for b in np.linspace(.19, .80, 12)], [.0008, .0017, .0008], ORO, .0006)
pu = chapa(ante, [(-178, .83), (-90, .82), (0, .81), (90, .82), (178, .83), (178, 1.01), (90, 1.02), (0, 1.04), (-90, 1.02), (-178, 1.01)], .0135, .0050, .0026, mat=ORO, onda=lambda q: .0095 * paso(-q[:, 1], -.95, -.83), celda=.009); g = np.linspace(-168, 168, 60); cenefa(pu, np.stack([g, .925 + 0 * g], 1), .0105, .0011)
for g, l_ in ((0, .036), (52, .030), (-52, .030)): pua(ante.punto(float(g), .20, .0250), uni(-uni(H['hand_r'] - H['lowerarm_r']) * .75 + ante.normal(float(g), .3) * .65), l_, .0062, av.pesos)
O.grupo = 'mano_r'; O.peso = 'hand_r'; mano.parte = brazo_p
funda(mano, -.08, 1.02, .0028, 25, 8, TELA); ma = chapa(mano, [(-64, .08), (0, .02), (62, .08), (70, .46), (62, .72), (0, .76), (-62, .72), (-68, .46)], .0060, .0052, .0018, celda=.007, surcos=[[(-24, .12), (-24, .68)], [(24, .12), (24, .68)]]); voluta(ma, (0, .38), .0088, 90, 1, 1.6, .0012, .0006, ORO, 20, 2, None)
for g in (-48, -17, 16, 47): chapa(mano, [(g - 13, .78), (g + 13, .78), (g + 14, .98), (g, 1.04), (g - 14, .98)], .0060, .0062, .0010, celda=.006, bisel=.0016, redondo=.002, mat=ORO, relieve=lambda q, g=g: .003 * np.clip(1 - np.abs(q[:, 0] - g) / 12, 0, 1))
for d in DEDOS:
    for k in (1, 2, 3):
        if d == 'thumb' and k == 1: continue
        h0, h1 = H[f'{d}_0{k}_r'], COLA[f'{d}_0{k}_r']; q = uni(np.cross(h1 - h0, pulgar if d != 'thumb' else dorso)); q = q * np.sign(np.dot(q, dorso)) if d != 'thumb' else uni(pulgar - uni(h1 - h0) * np.dot(pulgar, uni(h1 - h0)))
        c = Cilindro(C.parte(d, lado='r'), [(0, h0), (1, h1)], q, np.cross(q, h1 - h0) * np.sign(np.dot(np.cross(q, h1 - h0), pulgar) or 1), -.2, 1.2, tope=.022, suaviza=(12, .003), na=36, nb=16)
        O.placa(c, [(-62, .02), (62, .02), (66, .5), (46, .94), (0, 1.02), (-46, .94), (-66, .5)], .0020, .0036, celda=.006, bisel=.0013, redondo=.002, mat=PLACA if k < 3 else ORO, pesos=f'{d}_0{k}_r')
O.espejo(inicio)

# ------------------------------------------------------------------ CADERA: cinto, placa en punta, láminas de oro con hojas en abanico, escarcelas y faldón de malla
cad = capa(tronco_s, lambda g, z: .005 + 0 * z); CIN = {'pelvis': .55, 'spine_01': .45}
O.grupo = 'cinto'; O.parte = tronco_p; O.peso = CIN; aro = np.linspace(180, -180, 121)
O.lienzo(lambda s, t: cad.punto(180 - 360 * s, 1.142 - .036 * t, .0100 + .0020 * np.sin(np.pi * t)), 97, 6, .004, CUERO, cerrado=True)
for z in (1.140, 1.108): O.tubo(cad.punto(aro, z, .0130), .0020, 6, ORO, tapas=False)
for g in range(-168, 180, 12):
    if abs(g) > 26: bolas(cad.punto(A([g]), 1.124, .0128), cad.normal(A([g]), 1.124), .0036, ORO)
O.grupo = 'cadera'; O.peso = {'pelvis': 1.}
O.lienzo(lambda s, t: cad.punto(180 - 360 * s, 1.120 - .070 * t, .0060 + .0060 * t), 97, 8, .003, MALLA, cerrado=True)
for l in (1, -1):
    for k, (z, m_) in enumerate(((1.112, ORO), (1.070, BRONCE))):      # dos láminas de oro que abrazan la cadera, con el borde en ondas
        g0, g1 = 21 + 3 * k, 172; onda = lambda q, z=z: .0110 * np.clip((z - q[:, 1]) / .05, 0, 1)
        c1 = chapa(cad, es(l, [(g0, z - .006), (60, z + .002), (110, z + .002), (g1, z - .002), (g1, z - .044), (150, z - .054), (128, z - .046), (104, z - .060), (80, z - .046), (56, z - .056), (38, z - .044), (g0, z - .040)]), .0105 + .0035 * (1 - k), .0052, .0024, mat=m_, onda=onda, celda=.0095); g = np.linspace(g0 + 5, g1 - 5, 60); cenefa(c1, es(l, np.stack([g, z - .0215 + 0 * g], 1)), .0115, .0012)
    for i, g in enumerate((40, 56, 72, 88, 104, 120, 136, 152)):      # hojas que nacen del cinto: crecen hacia el costado y caen en orden
        P, N = cad.punto(l * float(g), 1.113, .0150), cad.normal(l * float(g), 1.113); alto_ = .030 + .032 * math.sin(math.radians((g - 26) / 140 * 180)); lado_ = cad.punto(l * (g + 3.), 1.113) - cad.punto(l * float(g), 1.113); pua(P, uni(ARRIBA * 1.0 + N * .62 + uni(lado_) * .30), alto_, .0088, CIN, None, ORO if i % 2 == 0 else BRONCE, N * .22, .5, N)
    for g, z, R in ((44, 1.083, .0230), (92, 1.086, .0200)): P = cad.punto(l * float(g), z, .0290); broche(marco_en(P, cad.normal(l * float(g), z)), R, {'pelvis': 1.}, None, ORO if g < 60 else BRONCE, BRONCE if g < 60 else ORO)
placa_c = suave([(0, 1.150, 1), (8, 1.166), (17, 1.158), (25, 1.166, 1), (27, 1.120), (20, 1.080), (9, 1.030), (0, .985, 1)], 6); placa_c = np.concatenate([placa_c, (placa_c * [-1, 1])[1:-1][::-1]]); hb = chapa(cad, placa_c, .0230, .0062, .0030, mat=ORO, celda=.0062, redondo=.0006, relieve=lambda q: .0080 * np.clip(1 - np.abs(q[:, 0]) / 14, 0, 1)); q = (placa_c - [0, 1.088]) * [.76, .74] + [0, 1.090]
O.placa(cad, q, 0., .0012, bisel=.0005, redondo=.0004, celda=.006, dorso=False, mat=FONDO, onda=hb.H, pesos=hb.pesos); hf = Chapa(cad, lambda q: hb.H(q) + .0012, hb.p); hf.tubo(np.vstack([q, q[:2]]), .0014, ORO)
for l in (1, -1):
    ta = suave(es(l, [(1.5, 1.022), (4.5, 1.048), (6.5, 1.078), (7.5, 1.108), (12, 1.140)]), 8); ramaje(hf, ta, ((.05, .0055, -1, .8, 1.4, 1), (.26, .0085, 1, .9, 1.5, 2), (.34, .0060, -1, .8, 1.4, 1), (.55, .0115, 1, 1., 1.5, 2), (.80, .0080, -1, .9, 1.4, 1), (.92, .0085, 1, .9, 1.4, 2)), .0015, l, .0010)
bolas([cad.punto(0., 1.110, .0400)], [cad.normal(0., 1.110)], .0075, ROJO, hb.pesos, None, 14)
def plancha(g0, g1, largo, base, vuelo, z0): return Pano(tronco_p, falda(g0, g1, largo, base, vuelo, z0=z0), lambda P: P - np.stack([0 * P[..., 0], 0 * P[..., 0] + .02, P[..., 2]], -1), na=70, nb=40)
def peso_escarcela(lado, k):
    """la placa entera sigue a su muslo por igual, como si colgara de una bisagra: es acero, no se dobla. La de atrás gira menos"""
    return {'pelvis': 1 - k, 'thigh_' + lado: k}
for l, n_ in ((1, 'r'), (-1, 'l')):
    O.grupo = 'escarcela_' + n_; O.peso = peso_escarcela(n_, .90); m = lambda x, y: (x, y) if l > 0 else (-y, -x); X = lambda q: q if l > 0 else [(1 - x, y) for x, y in q]
    d = plancha(*m(22, 96), .240, .0150, .016, 1.052); iv = chapa(d, X([(0, 0), (.5, 0), (1, 0), (1, .66), (.80, .71), (.52, .81), (.24, .71), (0, .63)]), .0, .0055, .0026, onda=lambda q: .0085 * np.sin(np.pi * np.clip(q[:, 1], 0, 1)) + .0075 * np.clip(1 - np.abs(q[:, 0] - .5) / .16, 0, 1), celda=.0105, dorso=True, surcos=[X(suave([(x, .06), (x + .03 * (x - .5), .36), (x, .64)])) for x in (.24, .76)])
    ond = [(.01, .52), (.99, .52), (.99, .82), (.86, .90), (.72, .85), (.52, .99), (.32, .85), (.16, .90), (.01, .80)]; oz = chapa(d, X(ond), -.0075, .0050, .0024, mat=ORO, dorso=True, celda=.0105, onda=lambda q: .0040 + .0085 * np.sin(np.pi * np.clip(q[:, 1], 0, 1)) + .0075 * np.clip(1 - np.abs(q[:, 0] - .5) / .16, 0, 1))
    x = np.linspace(.07, .93, 40); cenefa(iv, X(np.stack([x, .575 + .085 * np.clip(1 - np.abs(x - .52) / .34, 0, 1)], 1).tolist()), .0125, .0013)
    O.peso = peso_escarcela(n_, .50); d = plancha(*m(102, 166), .220, .0150, .018, 1.052); iv = chapa(d, X([(0, 0), (.5, 0), (1, 0), (1, .63), (.74, .71), (.48, .79), (.22, .71), (0, .66)]), .0, .0055, .0026, onda=lambda q: .0085 * np.sin(np.pi * np.clip(q[:, 1], 0, 1)), celda=.0115, dorso=True, surcos=[X(suave([(x, .06), (x, .64)])) for x in (.30, .66)])
    ond = [(.01, .52), (.99, .52), (.99, .80), (.84, .90), (.68, .85), (.48, .98), (.28, .85), (.14, .90), (.01, .82)]; oz = chapa(d, X(ond), -.0075, .0050, .0024, mat=ORO, dorso=True, celda=.0105, onda=lambda q: .0040 + .0085 * np.sin(np.pi * np.clip(q[:, 1], 0, 1)))
    x = np.linspace(.07, .93, 36); cenefa(iv, X(np.stack([x, .580 + .070 * np.clip(1 - np.abs(x - .48) / .36, 0, 1)], 1).tolist()), .0120, .0013)
O.grupo = 'faldon_malla'; inicio = len(O.piezas); f = falda(180, -180, lambda s: .235 + .010 * np.abs(np.sin(s * math.tau * 11)), -.0030, .010, z0=1.058); O.lienzo(lambda s, t: f(s, t), 133, 14, .003, MALLA, cerrado=True)

# ------------------------------------------------------------------ TELAS: taparrabos rojo, paño granate detrás y capa corta en tiras, sujeta bajo la gola
def tira(g0, g1, largo, base, vuelo, z0, mat, n_puntas, sem, pliegue=.006, ns=30, nt=30, grueso=.0026):
    """paño con el bajo rasgado en puntas de distinto largo"""
    r = np.random.default_rng(sem); c = r.uniform(.0, 1, n_puntas + 1); L = lambda s: largo * (1 - .17 * np.abs((A(s) * n_puntas) % 1 - .5) * 2 * (.5 + np.interp(A(s) * n_puntas, np.arange(n_puntas + 1), c)) - .06 * np.interp(A(s) * n_puntas, np.arange(n_puntas + 1), c[::-1]))
    f = falda(g0, g1, L, base, vuelo, pliegue, 1.6, sem, z0=z0); return O.lienzo(lambda s, t: f(s, t), ns, nt, grueso, mat)
O.grupo = 'faldon_tela'; O.parte = tronco_p; O.peso = {'pelvis': 1.}
tira(-19, 19, .60, .0230, .055, 1.050, GRANA, 5, 3, .0070, 44, 36); tira(-13, 13, .53, .0330, .070, 1.050, ROJO, 3, 9, .0062, 36, 32)
tira(144, 216, .66, .0200, .075, 1.050, GRANA, 7, 5, .0080, 56, 36)
f = falda(-13, 13, .53, .0360, .070, .0062, 1.6, 9, z0=1.050)
for s_ in (.06, .94): O.tubo(f(np.full(18, s_), np.linspace(.02, .70, 18), .0012), .0016, 5, ORO)
repesa(inicio, pesa_falda)
O.grupo = 'capa'; O.parte = tronco_p; inicio = len(O.piezas)
def capa_f(x0, x1, largo, sem, d0):
    r = np.random.default_rng(sem); c = r.uniform(0, 1, 5)
    def f(s, t):
        L = largo * (1 - .20 * np.abs((s * 4) % 1 - .5) * 2 * (.4 + np.interp(s * 4, np.arange(5), c))); x = (x0 + (x1 - x0) * s) * (1 + .16 * t); z = 1.478 - L * t; g = 180 - np.degrees(np.arcsin(np.clip(x / .235, -.95, .95)))      # sigue la espalda y después cae recta
        y0 = fuerte.punto(360 - g, np.clip(z, 1.155, 1.478))[..., 1]; y0 = np.maximum(y0, .102 + .034 * paso(-z, -1.25, -1.0)); return np.stack([-x, y0 + .0165 + .0150 * paso(t, .02, .16) + d0 + .032 * paso(t, .25, 1) + .0110 * np.sin(s * 2.3 * math.tau + sem + 1.5 * t) * paso(t, .05, .5), zc(z)], -1)
    return f
for i, (x0, x1, L, mat) in enumerate(((-.156, -.044, .80, ROJO), (.044, .156, .80, ROJO), (-.166, -.062, .93, GRANA), (.062, .166, .93, GRANA))): O.lienzo(capa_f(x0, x1, L, 11 + i % 2, .0075 * (i < 2)), 30, 36, .0026, mat)
def pesa_capa(V):
    z = zi(V[:, 2]); r = np.zeros((len(V), len(nombres))); a_ = paso(z, 1.22, 1.42); b_ = paso(z, .98, 1.18); bajo = .55 * (1 - paso(z, .60, .98)); d = paso(-V[:, 0], -.09, .09)
    r[:, nombres.index('spine_03')] = a_; r[:, nombres.index('spine_02')] = (1 - a_) * b_; q = (1 - a_) * (1 - b_); r[:, nombres.index('pelvis')] = q * (1 - bajo); r[:, nombres.index('thigh_r')] = q * bajo * d; r[:, nombres.index('thigh_l')] = q * bajo * (1 - d); return r
repesa(inicio, pesa_capa); O.peso = CORAZA
for l in (1, -1):                                          # cada paño cuelga de una barra prendida al espaldar con dos medallones
    x0, x1 = sorted((l * .040, l * .166)); f = capa_f(x0, x1, .9, 1, .0085); O.tubo(f(np.linspace(0, 1, 16), np.full(16, .008)), .0070, 8, ORO, ry=.0050, arriba=(0, 1, 0))
    for x in (.12, .80): P = f(A([x if l > 0 else 1 - x]), A([.010]))[0]; broche(marco_en(P + [0, .004, 0], [0, 1, .15]), .0170, CORAZA, None, ORO, BRONCE); O.tubo([P + [0, .002, 0], P - [0, .034, 0]], .0055, 7, BRONCE)

# ------------------------------------------------------------------ PIERNAS: malla, quijote con cinta roja, rodillera con quilla, greba, tobillera y escarpe
O.grupo = 'pantalon'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas); funda(muslo, .0, 1.06, .0060, 45, 30, MALLA); funda(pierna, -.12, .98, .0050, 41, 26, MALLA)
O.grupo = 'quijote_r'; O.peso = {'thigh_r': .5, 'thigh_twist_01_r': .25, 'thigh_twist_02_r': .25}; mu = capa(muslo, lambda g, b: .007 + 0 * b)
qj = chapa(mu, [(-40, .24), (10, .20), (60, .17), (110, .19), (150, .26), (164, .34), (160, .74), (128, .78), (88, .86), (48, .80), (0, .78), (-44, .74)], .0060, .0062, .0028, relieve=lambda q: .0110 * np.clip(1 - np.abs(q[:, 0] - 88) / 40, 0, 1)**1.2, celda=.0105, surcos=[suave([(x, .24), (88 + (x - 88) * 1.1, .50), (88 + (x - 88) * .8, .76)]) for x in (40, 136)] + [suave([(0, .24), (-6, .50), (6, .74)])])
qt = chapa(mu, [(172, .30), (270, .26), (312, .28), (310, .70), (270, .76), (176, .72)], .0040, .0052, .0024, celda=.011, surcos=[suave([(x, .32), (x, .70)]) for x in (214, 268)], relieve=lambda q: .0045 * np.clip(1 - np.abs(q[:, 0] - 240) / 26, 0, 1))
def aro_m(b0, h, r, mat, ry=None): g = np.linspace(180, -180, 73); d = np.where((g > -42) & (g < 162), qj.H(np.stack([g, 0 * g + b0], 1)), .0098); d = np.convolve(np.r_[d[-4:-1], d, d[1:4]], np.ones(5) / 5, 'same')[3:-3]; O.tubo(mu.punto(g, b0, d + h), r, 8, mat, ry=ry, tapas=False)
O.lienzo(lambda s, t: mu.punto(-38 + 198 * s, .425 + .070 * t, qj.H(np.stack([(-38 + 198 * s).ravel(), (0 * t).ravel()], 1)).reshape(s.shape) + .0022 + .0016 * np.sin(np.pi * t)), 70, 6, .0022, ROJO)
O.lienzo(lambda s, t: mu.punto(160 + 162 * s, .425 + .070 * t, .0122 + .0016 * np.sin(np.pi * t)), 50, 6, .0022, ROJO)
for b in (.418, .502): qj.tubo(np.stack([np.linspace(-39, 161, 50), np.full(50, b)], 1), .0026, ORO, .0020); O.tubo(mu.punto(np.linspace(160, 322, 40), b, .0120), .0024, 6, ORO)
q = mu.punto(-2., .460, float(qj.H(A([(-2, .46)]))[0]) + .005); broche(marco_en(q, mu.normal(-2., .46)), .0220, qj.pesos)
RO = {'calf_r': .56, 'thigh_twist_02_r': .44}; O.grupo = 'rodillera_r'; O.peso = RO; ro = capa(rodilla, lambda g, b: .008 + 0 * b)
rd = chapa(ro, suave([(88, -.245, 1), (106, -.205), (126, -.190), (150, -.165, 1), (158, -.080), (148, .020), (122, .062), (88, .115, 1), (54, .062), (28, .020), (18, -.080), (26, -.165, 1), (50, -.190), (70, -.205)], 4, True), .0110, .0070, .0036, abomba=.006, redondo=.001, relieve=lambda q: .0220 * np.clip(1 - np.abs(q[:, 0] - 88) / 46, 0, 1)**1.1 * paso(-q[:, 1], -.12, .02), celda=.0082, guias=[[(88, -.22), (88, .10)]])
g = np.linspace(32, 144, 44); cenefa(rd, np.stack([g, -.050 + .042 * np.clip(1 - np.abs(g - 88) / 44, 0, 1)], 1), .0145, .0014); rd.tubo([(88, b) for b in np.linspace(-.215, .095, 12)], [.0010, .0026, .0010], ORO, .0002)
for g, b, R, m1, m2 in ((2, -.050, .0310, ORO, BRONCE), (12, .068, .0165, BRONCE, ORO)): q = ro.punto(float(g), b, .0170); broche(marco_en(q, ro.normal(float(g), b)), R, RO, None, m1, m2, 10)
for g in (38, 138): pua(ro.punto(float(g), -.165, .0200), uni(ARRIBA + ro.normal(float(g), -.16) * .55), .046, .0088, RO)
for k in range(2): b0 = .085 + .070 * k; c1 = chapa(ro if False else pierna, [(14 + 4 * k, b0 - .008), (50, b0), (88, b0 + .010), (126, b0), (162 - 4 * k, b0 - .008), (158 - 4 * k, b0 + .064), (124, b0 + .078), (88, b0 + .104), (52, b0 + .078), (18 + 4 * k, b0 + .064)], .0165 - .0045 * k, .0048, .0022, mat=ORO, onda=lambda q, b0=b0: .0060 * np.clip((q[:, 1] - b0) / .08, 0, 1), relieve=lambda q: .0080 * np.clip(1 - np.abs(q[:, 0] - 88) / 26, 0, 1), celda=.009, pesos={'calf_r': .80, 'thigh_twist_02_r': .20} if k == 0 else {'calf_r': 1.}); g = np.linspace(28, 148, 40); cenefa(c1, np.stack([g, b0 + .034 + .020 * np.clip(1 - np.abs(g - 88) / 50, 0, 1)], 1), .0085, .0010)
O.grupo = 'greba_r'; O.peso = {'calf_r': .5, 'calf_twist_01_r': .3, 'calf_twist_02_r': .2} if 'calf_twist_02_r' in nombres else {'calf_r': 1.}
gr = chapa(pierna, [(-4, .16), (40, .15), (88, .16), (136, .15), (180, .16), (178, .80), (88, .80), (-2, .80)], .0085, .0060, .0024, relieve=lambda q: .0110 * np.clip(1 - np.abs(q[:, 0] - 88) / 34, 0, 1), celda=.0105, surcos=[suave([(88 + s_ * a0, .24), (88 + s_ * a1, .48), (88 + s_ * a2, .76)]) for s_ in (1, -1) for a0, a1, a2 in ((20, 34, 22), (56, 66, 54))], guias=[[(88, .18), (88, .78)]])
gt = chapa(pierna, [(184, .12), (268, .10), (352, .12), (352, .80), (268, .80), (184, .80)], .0070, .0056, .0024, celda=.011, surcos=[suave([(268 + s_ * 26, .16), (268 + s_ * 34, .42), (268 + s_ * 14, .76)]) for s_ in (1, -1)], relieve=lambda q: .0040 * np.clip(1 - np.abs(q[:, 0] - 268) / 16, 0, 1))
for b in (.30, .62):                                       # charnelas y correas de los costados
    for g in (0, 180): h = chapa(pierna, [(g - 7, b - .026), (g + 11, b - .026), (g + 11, b + .026), (g - 7, b + .026)], .0140, .0032, 0, mat=ORO, celda=.007, redondo=.002, surcos=[[(g + 2, b - .024), (g + 2, b + .024)]]); cuentas(h, [(g - 3, b), (g + 7, b)], .0016, BRONCE)
tb = lambda g: .765 - .055 * np.clip(1 - np.abs(((A(g) - 88 + 180) % 360) - 180) / 46, 0, 1); O.lienzo(lambda s, t: pierna.punto(88 + 360 * s, tb(88 + 360 * s) + (.925 - tb(88 + 360 * s)) * t, .0165 + .0120 * paso(t, .3, 1) + .0060 * paso(-t, -.18, 0)), 97, 12, .0044, ORO, cerrado=True); g = np.linspace(88, 448, 97)
O.tubo(pierna.punto(g, tb(g), .0235), .0028, 7, ORO, tapas=False); O.tubo(pierna.punto(g, .925, .0295), .0030, 7, ORO, tapas=False); to = Chapa(pierna, lambda q: .0192 + .0120 * paso((q[:, 1] - tb(q[:, 0])) / (.925 - tb(q[:, 0])), .3, 1), O.piezas[-1]); g = np.linspace(88, 448, 110); cenefa(to, np.stack([g, .868 + 0 * g], 1), .0110, .0012)
for g in (10, 166, 268): pua(pierna.punto(float(g), .79, .0220), uni(ARRIBA * .9 + pierna.normal(float(g), .8) * .8), .034, .0074, to.pesos, None, BRONCE)
O.grupo = 'escarpe_r'; O.parte = pie_p; O.peso = 'cuerpo'; O.lienzo(lambda s, t: bota(s * -360, -.045 + 1.21 * t), 49, 34, .003, PLACA, cerrado=True); pon_suela(BRONCE)
for k in range(6):                                         # láminas del empeine en galones regulares, la de atrás monta sobre la siguiente, y puntera de oro
    b0 = .235 + .100 * k; PE = 'foot_r' if k < 4 else {'foot_r': .45, 'ball_r': .55}; chapa(calzado, [(-104, b0 + .010), (-52, b0 + .012), (0, b0 + .020), (52, b0 + .012), (104, b0 + .010), (104, b0 + .118), (52, b0 + .128), (0, b0 + .162), (-52, b0 + .128), (-104, b0 + .118)], .0088 - .0009 * k, .0036, .0016, relieve=lambda q: .0055 * np.clip(1 - np.abs(q[:, 0]) / 30, 0, 1), celda=.008, pesos=PE)
pt = chapa(calzado, [(-104, .840), (-52, .850), (0, .872), (52, .850), (104, .840), (92, 1.00), (46, 1.085), (0, 1.125), (-46, 1.085), (-92, 1.00)], .0040, .0048, .0022, mat=ORO, relieve=lambda q: .0070 * np.clip(1 - np.abs(q[:, 0]) / 30, 0, 1), celda=.0065, pesos='ball_r'); g = np.linspace(-92, 92, 34); cenefa(pt, np.stack([g, .905 + .020 * np.clip(1 - np.abs(g) / 60, 0, 1)], 1), .0085, .0010)
for l in (1, -1): voluta(pt, (l * 34, 1.000), .0095, 90, l, 1.6, .0013, .0004, BRONCE, 22, 2)
talon = Cilindro(pie_p, [(0, (H['foot_r'][0], ytob, .0)), (.10, (H['foot_r'][0], ytob, .10 * kt))], FUERA, FRENTE, .012, .098, tope=.10, suaviza=(10, .010), planos=(0, 0, 1), na=72, nb=30); chapa(talon, [(20, .024), (0, .062), (-24, .090), (-90, .098), (-156, .090), (-180, .062), (-200, .024)], .0100, .0050, .0020, celda=.009, pesos='foot_r', surcos=[[(-58, .030), (-60, .086)], [(-122, .030), (-120, .086)]])
O.espejo(inicio)

# ------------------------------------------------------------------ ESCUDO: dos paredes que se doblan en una arista. Va en el antebrazo izquierdo, separado de la armadura
O.grupo = 'escudo'; O.parte = brazo_p; ESC = {'lowerarm_l': 1.}; O.peso = ESC; esp = A([-1, 1, 1]); codo_l, mano_l = H['lowerarm_l'], H['hand_l']; baja_ = uni(mano_l - codo_l); fuera_e = dorso * esp; fuera_e = uni(fuera_e - baja_ * np.dot(fuera_e, baja_)); ME = np.eye(4); ME[:3, 1] = -baja_; ME[:3, 2] = fuera_e; ME[:3, 0] = np.cross(ME[:3, 1], ME[:3, 2]); ME[:3, 3] = codo_l + (mano_l - codo_l) * .78 + fuera_e * .125
def esc_f(u, v_): d = np.sqrt(A(u)**2 + .006**2) - .006; z = -.34 * d * (1 + .45 * d) - .11 * (v_ + .03)**2 + .062; return ME[:3, 3] + np.stack([u, v_, z], -1) @ ME[:3, :3].T
ESU = Pano(brazo_p, esc_f, fuera_e, (-.36, .36), (-.70, .61), 120, 190); nudo_e = A(sorted([0] + [s_ * x for s_ in (1, -1) for x in (.01,)]))
silueta = suave([(0, .580, 1), (-.026, .508), (-.070, .430), (-.150, .362), (-.240, .326), (-.330, .312, 1), (-.322, .160), (-.290, -.020), (-.236, -.200), (-.160, -.390), (-.076, -.560), (0, -.680, 1)], 6); borde_e = np.concatenate([silueta, (silueta * [-1, 1])[1:-1][::-1]])
pl_e = chapa(ESU, borde_e, .0, .0085, .0070, celda=.020, redondo=.0004, guias=[[(0, .56), (0, -.66)]], mat=PLACA, pesos=ESC); dentro_e = lambda k: paralela(borde_e if area(borde_e) > 0 else borde_e[::-1], k)
mb = dentro_e(.0350); pl_e.tubo(np.vstack([mb, mb[:2]]), .0030, ORO, .0, 7); mc = dentro_e(.0110); pl_e.tubo(np.vstack([mc, mc[:2]]), .0022, ORO, .0, 6)
for l in (1, -1):                                          # marco: cenefa de oro que recorre los dos cantos de cada lado
    cen = paralela(silueta * [l, 1] if l > 0 else (silueta * [l, 1])[::-1], .0225, False); cen = cen if abs(cen[len(cen) // 2, 0]) < abs((silueta * [l, 1])[len(cen) // 2, 0]) else paralela(silueta * [l, 1] if l < 0 else (silueta * [l, 1])[::-1], .0225, False); corte = int(np.argmax(np.abs(cen[:, 0]))); a1, a2 = cen[2:corte - 1], cen[corte + 2:-3]
    for tr in (a1, a2):
        if len(tr) > 4: cenefa(pl_e, tr, .0100, .0013, borde=.0008)
campo_e = suave([(.0125, .262, 1), (.050, .312), (.110, .290), (.170, .296), (.238, .270), (.256, .210), (.240, .130), (.232, .040), (.206, -.050), (.186, -.140), (.150, -.230), (.112, -.330), (.066, -.440), (.0125, -.540, 1)], 6)
rojos = {}
for l in (1, -1):
    q = campo_e * [l, 1]; O.placa(ESU, q, .0085, .0016, bisel=.0008, redondo=.0004, celda=.016, dorso=False, mat=ROJO, pesos=ESC); cr = Chapa(ESU, lambda q: np.full(len(q), .0101), pl_e.p); cr.tubo(np.vstack([q, q[:2]]), .0022, ORO, .0004); uno = (1, 1)
    ta = suave([(.034, -.480), (.058, -.390), (.052, -.290), (.092, -.185), (.082, -.075), (.124, .035), (.104, .145), (.138, .255)], 9) * [l, 1]
    ramaje(cr, ta, ((.05, .0240, -1, .55, 1.4, 1), (.15, .0360, 1, .62, 1.4, 2), (.26, .0460, -1, .72, 1.4, 3), (.36, .0440, 1, .72, 1.4, 3), (.48, .0620, -1, .86, 1.4, 3), (.60, .0560, 1, .82, 1.4, 3), (.72, .0700, -1, .95, 1.4, 3), (.82, .0560, 1, .84, 1.4, 3), (.94, .0600, -1, .86, 1.4, 3), (.98, .0360, 1, .7, 1.4, 2)), .0066, l, .0022, PLACA, (1, 1))
q = suave([(0, .520, 1), (-.026, .450), (-.074, .384), (-.128, .346, 1), (-.070, .332), (0, .322, 1)], 5); q = np.concatenate([q, (q * [-1, 1])[1:-1][::-1]]); O.placa(ESU, q, .0085, .0016, bisel=.0008, redondo=.0004, celda=.012, dorso=False, mat=FONDO, pesos=ESC); cr = Chapa(ESU, lambda q: np.full(len(q), .0101), pl_e.p); cr.tubo(np.vstack([q, q[:2]]), .0020, ORO)
for l in (1, -1):
    ramaje(cr, suave([(.108, .345), (.078, .356), (.050, .372), (.026, .404), (.012, .470)], 8) * [l, 1], ((.04, .0085, 1, .8, 1.4, 1), (.30, .0125, -1, 1., 1.45, 2), (.42, .0105, 1, .9, 1.4, 2), (.60, .0095, -1, .9, 1.4, 1), (.72, .0070, 1, .8, 1.3, 1)), .0021, l, .0010, ORO, (1, 1))
O.tubo(ESU.punto(np.zeros(60), np.linspace(.570, -.665, 60), .0120), [.0050, .0072, .0072, .0050], 8, ORO, ry=[.0070, .0100, .0100, .0070])      # la arista
for y in (.300, .175, .050, -.075, -.200, -.325, -.450): q = ESU.punto(0., y, .0180); O.placa(ESU, [(0, y + .026), (.012, y), (0, y - .026), (-.012, y)], .0170, .0060, bisel=.0030, redondo=.001, celda=.006, mat=ORO, pesos=ESC)
um = ESU.punto(0., .112, .0190); broche(marco_en(um, fuera_e, -baja_), .0400, ESC, None, ORO, BRONCE, 12)
# reverso terminado: tablas forradas, armazón de hierro, almohadilla y dos correas por donde pasa el brazo
q = dentro_e(.0100); O.placa(ESU, q, -.0052, .0048, bisel=.0008, redondo=.001, celda=.026, dorso=True, mat=FORRO, guias=[[(0, .53), (0, -.64)]], pesos=ESC)
for y in (.255, .060, -.150, -.350): w = float(np.interp(y, [-.68, -.39, -.02, .312], [0, .160, .290, .322])) - .016; x = np.linspace(-w, w, 23); O.tubo(ESU.punto(x, np.full(23, y), -.0070), .0085, 8, BRONCE, ESC, ry=.0026); X = np.linspace(-w * .94, w * .94, 7); bolas(ESU.punto(X, y, -.0088), -ESU.normal(X, y), .0042, ORO, ESC)
q = dentro_e(.0140); O.tubo(ESU.punto(*np.vstack([q, q[:2]]).T, -.0060), .0060, 7, CUERO, ESC, ry=.0036, tapas=False)
eje_b = lambda k: codo_l + (mano_l - codo_l) * k
for k in (.36, .74):                   # correas que abrazan el antebrazo
    c_ = eje_b(k); lat = ME[:3, 0]; R = float(np.linalg.norm(ante.punto(np.linspace(-180, 170, 36), k) - (H['lowerarm_r'] + (H['hand_r'] - H['lowerarm_r']) * k), axis=1).mean()) + .0225; g = np.radians(np.linspace(-68, 248, 25)); P = c_ + lat * (np.cos(g) * R)[:, None] - fuera_e * (np.sin(g) * R * .92)[:, None]; pie_a = [ESU.P.reshape(-1, 3)[np.argmin(np.linalg.norm(ESU.P.reshape(-1, 3) - (P[i] + fuera_e * .05), axis=1))] for i in (0, -1)]; O.tubo(np.vstack([[pie_a[0] - fuera_e * .006], P, [pie_a[1] - fuera_e * .006]]), .0130, 8, CUERO, ESC, ry=.0030, arriba=-baja_); bolas([p_ - fuera_e * .008 for p_ in pie_a], [-fuera_e] * 2, .0075, ORO, ESC, None, 10)

# ------------------------------------------------------------------ ESPADA ancha de bronce, en la mano derecha
esc = bpy.context.scene; ad = rig.animation_data; mudo = [t.mute for t in ad.nla_tracks]
for t in ad.nla_tracks: t.mute = True
ad.action = bpy.data.actions['Sword_Idle']
if ad.action.slots: ad.action_slot = ad.action.slots[0]
esc.frame_set(12); bpy.context.view_layer.update(); q = lambda n: A(rig.pose.bones[n].head); mm = A(rig.pose.bones['hand_r'].matrix)
hoja = uni(q('index_01_r') - q('pinky_01_r')); nud = q('middle_01_r'); filo = nud - q('hand_r'); filo = uni(filo - hoja * np.dot(filo, hoja)); palma = (q('middle_03_r') + q('ring_03_r')) / 2 - nud; palma = palma - hoja * np.dot(palma, hoja); palma = uni(palma - filo * np.dot(palma, filo)); centro = (q('index_01_r') + q('pinky_01_r')) / 2 + palma * .026 - filo * .012
agarre = np.eye(4); agarre[:3, 0] = np.cross(-filo, hoja); agarre[:3, 1] = -filo; agarre[:3, 2] = hoja; agarre[:3, 3] = centro; agarre = A(rig.data.bones['hand_r'].matrix_local) @ np.linalg.inv(mm) @ agarre
ad.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
for t, m in zip(ad.nla_tracks, mudo): t.mute = m
def espada(M, pesos):
    """con el origen en el centro del puño, la hoja sube por +Z y los filos miran a ±Y"""
    M = A(M); T = lambda q: A(q) @ M[:3, :3].T + M[:3, 3]; aro_ = lambda z, rx, ry, n=16: np.stack([rx * np.cos(np.arange(n) / n * math.tau), ry * np.sin(np.arange(n) / n * math.tau), np.full(n, z)], 1)
    def lof(an, mat, tapas=True): n = len(an[0]); V = np.concatenate([T(r) for r in an]); m = len(an); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))] if tapas else []); O.pon(V, F, mat, pesos)
    lof([aro_(z, .0125 + .0012 * math.sin((z + .06) * 26), .0155 + .0012 * math.sin((z + .06) * 26)) for z in np.linspace(-.075, .070, 14)], CUERO)
    for l in (1, -1): t = np.linspace(0, 1, 60); O.tubo(T(np.stack([.0140 * np.cos(l * t * math.tau * 5), .0170 * np.sin(l * t * math.tau * 5), -.072 + .138 * t], 1)), .0014, 5, ORO, pesos)
    lof([aro_(z, r * .82, r) for z, r in ((-.074, .0160), (-.080, .0190), (-.088, .0200), (-.098, .0250), (-.112, .0265), (-.124, .0210), (-.131, .0110), (-.134, .0050))], ORO)
    for l in (1, -1): bolas([T([(l * .0205, 0, -.109)])[0]], [M[:3, 0] * l], .0100, ROJO, pesos, None, 14)
    lof([aro_(z, .0185, .0215) for z in (.066, .069)] + [aro_(.080, .0200, .0300), aro_(.092, .0180, .0300), aro_(.096, .0120, .0260)], ORO)
    for l in (1, -1):                                      # guarda en alas que se curvan hacia la hoja
        for k, (al, z0, w) in enumerate(((.118, .082, .0095), (.090, .090, .0070), (.062, .096, .0055))): t = np.linspace(0, 1, 13); O.tubo(T(np.stack([0 * t, l * (.012 + al * t), z0 + .012 * np.sin(t * 2.6) + (.050 - .010 * k) * t**2.4], 1)), [w, w * 1.05, w * .8, w * .5, .0006], 9, ORO if k != 1 else BRONCE, pesos, arriba=M[:3, 0], ry=[w * 1.05, w, w * .85, w * .55, .0006])
        bolas([T([(l * .0190, 0, .084)])[0]], [M[:3, 0] * l], .0125, ROJO, pesos, None, 16); g = np.linspace(0, math.tau, 21); O.tubo(T(np.stack([np.full(21, l * .0192), .0140 * np.cos(g), .084 + .0140 * np.sin(g)], 1)), .0020, 6, ORO, pesos, tapas=False)
    N = 44; L = .880; an = []
    for i in range(N + 1): s = i / N; w = .0335 * (1 + .10 * math.sin(s * math.pi) - .22 * s) * (1 if s < .84 else max((1 - (s - .84) / .16), 0)**.72) + .0002; g = .0062 * (1 - .45 * s) * (1 if s < .90 else max((1 - (s - .90) / .10), .05)); z = .094 + s * L; an.append(A([(0, w, z), (-g * .62, w * .62, z), (-g, w * .26, z), (-g * .70, 0, z), (-g, -w * .26, z), (-g * .62, -w * .62, z), (0, -w, z), (g * .62, -w * .62, z), (g, -w * .26, z), (g * .70, 0, z), (g, w * .26, z), (g * .62, w * .62, z)]))
    n = 12; V = np.concatenate([T(r) for r in an]); F, MM = [], []
    for j in range(N):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); MM.append(ORO if i in (0, 5, 6, 11) else BRONCE)
    F += [tuple(range(n))[::-1], tuple(N * n + i for i in range(n))]; MM += [BRONCE, ORO]; O.pon(V, F, MM, pesos)
    for l in (1, -1):                                      # labrado del tercio fuerte: un tallo con hojas a los dos lados
        z = np.linspace(.115, .500, 30); O.tubo(T(np.stack([np.full(30, l * .0050), .0040 * np.sin((z - .115) * 62), z], 1)), [.0014, .0016, .0004], 5, ORO, pesos)
        for k in range(7): u = np.linspace(0, 1, 6); s_ = 1 if k % 2 else -1; O.tubo(T(np.stack([l * (.0056 - .0010 * u), s_ * (.002 + .0120 * np.sin(u * 2.2)), .135 + .050 * k + .026 * u], 1)), [.0006, .0014, .0002], 5, ORO, pesos)
O.grupo = 'espada_mano'; O.parte = brazo_p; espada(agarre, 'hand_r')

# ------------------------------------------------------------------ TRAJE: la malla con la forma exacta del cuerpo. La cabeza va entera dentro del yelmo
nv = A([v.normal[:] for v in cuerpo.data.vertices]); pies = W[:, [nombres.index(x) for x in ('foot_r', 'foot_l', 'ball_r', 'ball_l')]].sum(1) > .60; tapada = (W[:, nombres.index('head')] > .5) & (C.V[:, 2] > zc(1.632))
brazo_w = W[:, [i for i, n in enumerate(nombres) if n.startswith(('upperarm', 'lowerarm'))]].sum(1); bajo_peto = (brazo_w < .55) & (C.V[:, 2] > zc(1.150)) & (C.V[:, 2] < zc(1.462))      # lo que tapa la coraza no se dibuja: no puede asomar
O.pon(C.V + nv * .0012, [f for f in C.F if not all(bajo_peto[i] for i in f) and not all(pies[i] for i in f) and not any(tapada[i] for i in f)], TELA, W, grupo='traje')
K = None
