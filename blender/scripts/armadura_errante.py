"""Ronin, el espadachín errante de SoloWarriors, sobre el cuerpo del guerrero. En el juego se llama Ronin; el archivo lleva otro
nombre porque aquí «ronin» es la armadura del Último Guerrero.

La referencia es su aspecto aprobado allí (arpg/previews/ronin-antes-despues.jpg, abajo, y ronin-rostro.jpg), que solo se ha
leído: peto negro de cantos dorados y gastados con cordón rojo, kimono y hakama azul noche, bufanda carmesí de dos colas,
brazales largos, manos desnudas, coleta alta con un mechón gris, barba y cicatriz. Hombreras pequeñas que siguen al brazo,
mangas enteras y solo el bajo de la falda deshilachado, como pidió el usuario allí. K es su katana oscura de guarda dorada.
"""
from armadura_heroes import *
rz = np.random.default_rng(33)
cicatriz = lambda X, Y: G(X, np.interp(Y, [340, 450, 620, 760, 800, 900, 980, 1080], [262, 255, 268, 262, 246, 262, 240, 226]), 26) * paso(Y, 320, 350) * (1 - paso(Y, 1070, 1110)) * 2.2
encaja_cara('ronin.jpg', 'errante', sin_marca=cicatriz)

# ------------------------------------------------------------------ PELO: tirante hacia una coleta alta
O.parte = cabeza_p; O.grupo = 'pelo'; O.peso = 'head'
casquete([(0, 50), (22, 47), (45, 51), (62, 65), (78, 80), (94, 83), (106, 88), (115, 96), (125, 106), (180, 108)], .0125, .0060)
nudo = craneo.punto(180, 50, .020); eje = uni(A([0, .96, .22])); ladoc = A([1., 0, 0])
for k in range(34):                                         # mechones peinados hacia el nudo: dan surcos y brillo
    g = (k + .5) / 34 * 330 - 165; x = abs(g); b1 = float(curva(x, [(0, 50), (22, 47), (45, 51), (62, 64), (78, 78), (94, 82), (106, 87), (125, 102), (165, 104)])) - rz.uniform(1, 5); s = np.sign(g); r = rz.uniform(.0085, .0125)
    P0, P3 = craneo.punto(g, b1, .0120), nudo - eje * .006 + (ladoc * -math.sin(math.radians(g)) + ARRIBA * math.cos(math.radians(g)) * .7) * .013; m = [craneo.punto(g + s * (180 - x) * f * .9, b1 + (52 - b1) * f, .0165) for f in (.25, .5, .75)] if x > 60 else [craneo.punto(g * (1 - .0 * f), b1 * (1 - f), .0170) for f in (.35, .72)] + [craneo.punto(180 - g * .35, 22, .0170)]
    hoja_pelo([P0] + m + [P3], A([.35, .95, 1.05, .9, .55]) * r, .34, 6, 14, arriba=(0, -.3, 1), mat=MIMBRE if k in (19, 20) else PELO)
O.tubo([nudo - eje * .012, nudo, nudo + eje * .012, nudo + eje * .026], [.0165, .0175, .0175, .0160], 14, PELO)
for d in (-.004, .003, .010): t = np.linspace(0, math.tau, 21); O.tubo(nudo + eje * d + np.cos(t)[:, None] * ladoc * .0190 + np.sin(t)[:, None] * np.cross(eje, ladoc) * .0190, .0040, 6, CARMIN, tapas=False)
O.tubo([nudo + eje * .004 + ladoc * .015, nudo + ladoc * .036 - ARRIBA * .012, nudo + ladoc * .040 - ARRIBA * .055], [.0032, .0036, .0026], 6, CARMIN, suave=9)
# la coleta: en el combate es un hilo con peso, así que cae recta en reposo y pasa por fuera del peto
O.grupo = 'cola_pelo'
def mecha(ab, x, L, r, sale, mat=PELO, plano=.42):
    base = nudo + eje * .020 + ladoc * x * .10 + ARRIBA * .008 * ab; P = [base, base + eje * (.030 + .016 * ab) + ladoc * x * .30 + ARRIBA * .006 * ab, base + eje * (.048 + .024 * ab) + ladoc * x * .7 - ARRIBA * .040]
    P += [base + eje * (.046 + .024 * ab + sale * u) + ladoc * x * (.6 + .5 * u + .10 * math.sin(u * 5 + x * 60)) - ARRIBA * (.040 + (L - .04) * u) for u in (.25, .5, .75, 1.)]; hoja_pelo(P, A([.55, .95, 1.15, 1.1, .95, .7, .03]) * r, plano, 7, 24, arriba=(0, 1, .2), mat=mat)
for ab, n, r in ((0., 7, .0165), (.55, 7, .0165), (1., 6, .0150)):
    for k in range(n): x = ((k + .5) / n * 2 - 1) * .070; mecha(ab, x, rz.uniform(.38, .56) - abs(x) * 1.6, r * rz.uniform(.85, 1.15), rz.uniform(-.02, .03))
mecha(1.25, .020, .50, .0115, .01, MIMBRE); mecha(1.25, .034, .43, .0080, .02, MIMBRE)
for k in range(14): mecha(rz.uniform(0, 1.3), rz.uniform(-.075, .075), rz.uniform(.36, .60), rz.uniform(.0022, .0036), rz.uniform(-.03, .06), PELO, .8)
# mechones sueltos de la frente y las sienes
O.grupo = 'pelo'
def suelto(P, r, mat=PELO, n=20): hoja_pelo(P, A([.3, 1., .95, .8, .5, .03]) * r, .5, 6, n, pesa_pelo, mat=mat)
c_ = lambda g, z, h: cara.punto(g, z, h)
suelto([craneo.punto(4, 36, .015), craneo.punto(9, 47, .024), c_(13, 1.765, .024), c_(17, 1.735, .021), c_(18, 1.700, .017), c_(15, 1.668, .018)], .0060)
suelto([craneo.punto(0, 35, .015), craneo.punto(-5, 46, .024), c_(-10, 1.765, .024), c_(-17, 1.738, .021), c_(-21, 1.715, .018), c_(-22, 1.690, .016)], .0050)
suelto([craneo.punto(12, 38, .015), craneo.punto(24, 50, .024), c_(33, 1.755, .023), c_(41, 1.715, .020), c_(43, 1.665, .018), c_(40, 1.620, .020)], .0068)
suelto([craneo.punto(-12, 38, .015), craneo.punto(-28, 50, .024), c_(-40, 1.750, .023), c_(-49, 1.700, .020), c_(-51, 1.645, .019), c_(-47, 1.600, .022)], .0074)
suelto([craneo.punto(-6, 37, .015), craneo.punto(-16, 48, .024), c_(-24, 1.752, .023), c_(-29, 1.722, .020), c_(-31, 1.694, .017), c_(-33, 1.672, .015)], .0034)
for l in (1, -1):
    suelto([craneo.punto(l * 52, 56, .013), craneo.punto(l * 66, 64, .021), c_(l * 72, 1.715, .021), c_(l * 74, 1.672, .021), c_(l * 71, 1.625, .025), c_(l * 66, 1.580, .034)], .0082); suelto([craneo.punto(l * 60, 60, .013), craneo.punto(l * 77, 70, .019), c_(l * 82, 1.700, .021), c_(l * 84, 1.650, .024), c_(l * 80, 1.600, .032), c_(l * 77, 1.565, .040)], .0060)
    for g0, z1, r in ((95, 1.60, .0095), (120, 1.575, .0115), (145, 1.57, .0115), (168, 1.575, .0110)): suelto([craneo.punto(l * g0, 78, .012), craneo.punto(l * g0, 96, .017), cuello.punto(l * g0, 1.630, .024), cuello.punto(l * g0, (1.630 + z1) / 2, .028), cuello.punto(l * g0, z1 + .008, .029), cuello.punto(l * g0, z1, .029)], r)      # la nuca

# ------------------------------------------------------------------ KIMONO azul noche, con el cuello blanco cruzado
O.grupo = 'kimono'; O.parte = tronco_p; O.peso = 'cuerpo'
def holgura(g, z): r = np.radians(g); return curva(z, [(1.02, .014), (1.10, .014), (1.20, .012), (1.38, .010), (1.50, .009)]) + paso(z, 1.36, 1.42) * .0022 * np.sin(r * 9 + z * 40)
ropa = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura(g, z)), 1.02, 1.495, centro, na=180, nb=90)
escote = lambda z: curva(z, [(1.28, -4), (1.36, 3), (1.40, 9), (1.44, 17), (1.50, 28)])
def paño_k(l, h0):
    def f(s, t): z = 1.488 - .460 * A(t); e = escote(z) + 1.; return ropa.punto(l * (e + (190 - e) * A(s)), z, h0)
    return f
for l, h0 in ((1, .0), (-1, .0020)):
    O.lienzo(paño_k(l, h0), 46, 40, .0026, TELA); O.lienzo(lambda s, t: yugo.punto(*(lambda g, r: (l * r * np.sin(g), r * np.cos(g)))(np.radians(40 + 142 * A(s)), .070 + .112 * A(t)), .0100 + h0 * .5 + .0022 * np.sin(A(s) * 19 + A(t) * 5) * A(t)), 31, 14, .0026, TELA)
def camino(l, w, h):
    r = .0660 + w; return A([yugo.punto(l * r * math.sin(math.radians(g)), r * 1.04 * math.cos(math.radians(g)), h + .0095) for g in (180, 171, 150, 118, 86, 60)] + [ropa.punto(l * (float(escote(z)) + w * 330), z, h * (.4 if z < 1.44 else 1)) for z in (1.450, 1.420, 1.390, 1.370, 1.350)])
def banda(l, w0, w1, h, mat, n=36, bulto=.0024):
    a_, b_ = camino(l, w0, h), camino(l, w1, h); d = uni(ropa.punto(0, 1.4) - A([0, 0, zc(1.4)])); O.lienzo(lambda s, t: pasa(a_, t) * (1 - s)[..., None] + pasa(b_, t) * s[..., None] + d * (bulto * np.sin(np.pi * s))[..., None], 5, n, .0026, mat)
for l, h in ((1, .0030), (-1, .0062)): banda(l, -.0030, .0130, h + .0024, CINTA); banda(l, .0110, .0400, h, TELA)

# ------------------------------------------------------------------ PETO negro de cantos dorados, con su cordón rojo
O.grupo = 'peto'
arriba_p = lambda g: curva(np.abs(lado180(g)), [(0, 1.392), (24, 1.396), (40, 1.386), (62, 1.340), (88, 1.318), (112, 1.330), (138, 1.402), (180, 1.418)]); abajo_p = 1.098; CORTES = A([0, .20, .40, .60, .80, 1.])
def alto_p(g, u): k = np.clip(np.searchsorted(CORTES, u, 'right') - 1, 0, 4); v = (u - CORTES[k]) / (CORTES[k + 1] - CORTES[k]); return .0185 + .0042 * v - .0016 * k * .5
def placa_p(g, u, h=0.):
    g, u = np.broadcast_arrays(A(g), A(u)); z = arriba_p(g) + (abajo_p - arriba_p(g)) * u; return torso_l.punto(g, z, alto_p(g, u) + curva(z, [(1.09, .004), (1.16, .000), (1.42, .0)]) + h)
for k in range(5): u0, u1 = CORTES[k], CORTES[k + 1]; O.lienzo(lambda s, t: placa_p(vuelta(s), u0 + (u1 - u0) * (.001 + .998 * A(t))), 121, 7, .0052, PLACA, cerrado=True)
gg = np.linspace(0, 360, 121)
O.tubo(placa_p(gg, np.full(121, .0), .0015), .0046, 7, ORO, tapas=False); O.tubo(placa_p(gg, np.full(121, .999), .001), .0044, 7, ORO, tapas=False); O.tubo(placa_p(gg, np.full(121, .199), .0025), .0024, 6, ORO, tapas=False)
for u, h in ((.399, .0030), (.418, .0012)): O.tubo(placa_p(gg, np.full(121, u), h), .0030, 6, CARMIN, tapas=False)
for k in range(62): g0 = k * 360 / 62; O.tubo(placa_p([g0 - 1.2, g0 + .2, g0 + 1.4], A([.382, .402, .428]), A([.0025, .0065, .0020])), .0021, 5, CARMIN)
for u in (.10, .30, .50, .70, .90):                          # cordones de las láminas, de dos en dos
    for g0 in np.arange(-170, 181, 20.):
        for d in (-1.3, 1.3): O.tubo(placa_p([g0 + d, g0 + d], A([u - .030, u + .030]), .0030), .0016, 4, CUERO)
def gastado(campo, zonas, n, w=.0040, h=.0):
    """desconchones: el oro o el cobre que asoma bajo la laca, siempre junto a un canto"""
    for _ in range(n):
        (a0, a1), (b0, b1) = zonas; a_, b_ = rz.uniform(a0, a1), rz.uniform(b0, b1); L = rz.uniform(.006, .020); e = campo.escala((a_, b_)); f = rz.uniform(-.5, .5); trazo(campo, [(a_ + L * k * math.cos(f) / e[0], b_ + L * (k * math.sin(f) + .18 * math.sin(9 * k + a_)) / e[1]) for k in (0, .3, .65, 1)], [.0004, w * rz.uniform(.5, 1.2), w * rz.uniform(.3, .9), .0004], h, MECA, n=10)
peto_c = Forma(tronco_p, lambda g, u: placa_p(g, u), 0., 1., lambda u: np.stack([0 * u, .015 + 0 * u, zc(1.39 - .29 * u)], -1), na=180, nb=60)
for u in (.17, .36, .57, .78, .96): gastado(peto_c, ((-180, 180), (u - .03, u + .01)), 9, .0036, .0034)
# tirantes de cordón y sus lazos
def lazo(P, n, r, gordo=.0026, cola=.06, mat=CARMIN, pesos=None):
    n = uni(n); x = uni(np.cross(ARRIBA, n)); y = np.cross(n, x); t = np.linspace(0, math.tau, 13)
    for g0 in (28, 152, -28 - 180 + 180, 208):
        a_ = math.radians(g0); q = r * (.62 + .46 * np.cos(t)); w = r * .34 * np.sin(t); O.tubo(P + (q * math.cos(a_) - w * math.sin(a_))[:, None] * x + (q * math.sin(a_) + w * math.cos(a_))[:, None] * y + n * .003, gordo, 6, mat, pesos, tapas=False)
    bolas([P + n * .002], [n], gordo * 2.1, mat, pesos, None, 9)
    for s in (1, -1): O.tubo([P, P + x * s * r * .30 - y * cola * .5 + n * .004, P + x * s * r * .45 - y * cola + n * .002], [gordo, gordo, gordo * 1.4], 6, mat, pesos, suave=8)
for l in (1, -1):
    P = np.concatenate([torso_l.punto(l * A([28, 29, 31]), A([1.380, 1.415, 1.445]), A([.028, .028, .026])), [yugo.punto(l * x, y, .026) for x, y in ((.098, .100), (.104, .040), (.104, -.030), (.098, -.085))], torso_l.punto(l * A([150, 151]), A([1.440, 1.395]), A([.026, .027]))])
    for d in (-.0045, .0045): O.tubo(P + ladoc * d, .0042, 6, CARMIN, suave=30)
    lazo(torso_l.punto(l * 28.5, 1.402, .034), torso_l.normal(l * 28.5, 1.402), .021, cola=.050)

# ------------------------------------------------------------------ MANGAS enteras: ceñidas al hombro y con bolsa desde el codo
O.grupo = 'manga_r'; O.parte = brazo_p; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.05, 1.6, tope=.13, suaviza=(12, .014)); cae = lambda g: .5 - .5 * np.cos(np.radians(g + 20))
def alto_manga(g, b, d=0.): r = np.radians(g); k = paso(b, .35, .9); return curva(b, [(-.05, .012), (.15, .014), (.40, .018), (.70, .030), (1.0, .046), (1.25, .056), (1.45, .060)]) * (1 + 1.05 * cae(g) * paso(b, .45, 1.25)) - d + k * (.0060 * np.sin(r * 6 + 1.4 * np.sin(b * 5)) + .0045 * np.sin(b * 13 + 1.7 * np.sin(r + .6)) + .0030 * np.sin(r * 11 - b * 7))
hasta = lambda g: 1.24 + .16 * cae(g)
def manga(s, t, d=0.): g = A(s) * 360; b = -.05 + (hasta(g) + .05) * A(t); return manga_c.punto(g, b, alto_manga(g, b, d))
forrado(manga, 65, 40, .0040, TELA, TRAJE, (H['upperarm_r'] + H['hand_r']) / 2 + A([.0, .0, .0])); O.tubo(manga(np.linspace(0, 1, 65), np.full(65, 1.)), .0026, 5, TRAJE, tapas=False); O.espejo(inicio)

# ------------------------------------------------------------------ HOMBRERAS: cinco láminas ceñidas que siguen al brazo
O.grupo = 'sode_r'; O.peso = 'cuerpo'; inicio = len(O.piezas); O.parte = brazo_p
def sode(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); k = np.clip(np.floor(t * 5), 0, 4); v = t * 5 - k; return brazo.punto(2 + (s - .5) * (150 - 10 * t), .03 + .60 * t, .0205 + .0050 * v + .0050 * t + h)
for k in range(5): O.lienzo(lambda s, t: sode(s, (k + .001 + .998 * A(t)) / 5), 25, 5, .0048, PLACA)
x = np.linspace(0, 1, 25)
for t_, r, m in ((.0, .0046, ORO), (.999, .0046, ORO), (.199, .0018, MECA), (.399, .0018, MECA), (.599, .0018, MECA), (.799, .0018, MECA)): O.tubo(sode(x, np.full(25, t_), .0020), r, 6, m)
for s0 in (0., 1.): O.tubo(sode(np.full(24, s0), np.linspace(0, .999, 24), .0010), .0042, 6, ORO)
for k in range(5):
    for s0 in np.linspace(.12, .88, 6):
        for d in (-.012, .012): O.tubo(sode([s0 + d, s0 + d], A([(k + .32) / 5, (k + .72) / 5]), .0034), .0016, 4, CUERO)
sode_c = Pano(brazo_p, lambda a_, b_: sode(a_, b_), lambda P: P - (H['upperarm_r'] + H['lowerarm_r']) / 2, (0, 1), (0, .999), 50, 60)
for t_ in (.16, .36, .57, .77, .95): gastado(sode_c, ((.05, .95), (t_ - .03, t_ + .02)), 3, .0036, .0032)
O.peso = {'clavicle_r': .6, 'upperarm_r': .4}; O.tubo([yugo.punto(.150, .0, .020), sode(.5, .0, .004) + ARRIBA * .004, sode(.5, .05, .006)], .0036, 6, CARMIN, suave=8); O.espejo(inicio)

# ------------------------------------------------------------------ BRAZALES largos, vendas rojas y mano desnuda
O.grupo = 'brazal_r'; O.peso = 'rigido'; inicio = len(O.piezas); g = np.linspace(0, 360, 41)
funda(ante, .22, .90, lambda s, t: .0068 + .0030 * (1 - A(t)) + .0012 * np.abs(np.sin(A(s) * math.pi * 7)), 71, 14, PLACA, 'rigido', brazo_p)
for k in range(7): O.tubo(ante.punto(np.full(12, k * 360 / 7), np.linspace(.23, .89, 12), .0085 + .0026 * (1 - np.linspace(0, 1, 12))), .0017, 5, MECA)
for b, r in ((.22, .0040), (.90, .0036)): O.tubo(ante.punto(g, b, .0098), r, 7, ORO, tapas=False)
for b in (.175, .195, .150): O.tubo(ante.punto(g, b + .010 * np.sin(np.radians(g + b * 900)), .0105), .0046, 7, CARMIN, tapas=False)
for b in (.755, .782, .809): O.tubo(ante.punto(g, b + .008 * np.sin(np.radians(g + b * 2000)), .0100), .0038, 7, CARMIN, tapas=False)
for b in (.30, .50, .70, .86): gastado(ante, ((-120, 120), (b - .05, b + .03)), 4, .0032, .0098)
O.espejo(inicio)

# ------------------------------------------------------------------ BUFANDA carmesí
O.grupo = 'bufanda'; O.parte = yugo.parte
pesa_buf = mezcla_pesos((1.38, {'spine_03': 1}), (1.49, {'spine_03': .85, 'neck_01': .15}), (1.56, {'spine_03': .45, 'neck_01': .55}), (1.62, {'neck_01': 1}))
en_y = lambda g, r, h: yugo.punto(r * np.sin(np.radians(g)), r * np.cos(np.radians(g)), h)
def fila_b(que):
    def f(s): g = vuelta(s); return que(g, G(lado180(g), 0, 40), G(lado180(A(g) - 180), 0, 60))
    return f
capas = filas(fila_b(lambda g, d, e: cuello.punto(g, 1.532 - .012 * d, .010)), fila_b(lambda g, d, e: cuello.punto(g, 1.560 - .016 * d + .010 * e, .017)), fila_b(lambda g, d, e: cuello.punto(g, 1.572 - .020 * d + .012 * e, .031 + .006 * e)), fila_b(lambda g, d, e: cuello.punto(g, 1.556 - .022 * d + .008 * e, .049 + .012 * e)),
              fila_b(lambda g, d, e: en_y(g, .118 + .022 * d, .050 + .004 * e)), fila_b(lambda g, d, e: en_y(g, .143 + .040 * d, .042)), fila_b(lambda g, d, e: en_y(g, .158 + .056 * d - .012 * e, .027)), fila_b(lambda g, d, e: en_y(g, .150 + .056 * d - .012 * e, .012)))
eje_b = np.stack([np.zeros(5), np.full(5, -.005), zc(np.linspace(1.3, 1.7, 5))], 1)
def bufanda(s, t):
    P = capas(s, t); r = np.radians(vuelta(s)); c0 = np.stack([0 * P[..., 0], -.005 + 0 * P[..., 0], P[..., 2] - .03], -1); n = uni(P - c0); u = A(t) * 5.6 + .55 * np.sin(r + .8) + .30 * np.sin(2 * r); v = u - np.floor(u); return P + n * (.0075 * (np.abs(np.sin(np.pi * u))**.7 - .5) * np.sin(np.pi * np.clip(t, 0, 1))**.5 + .0020 * np.sin(r * 11 + A(t) * 9))[..., None]
O.lienzo(bufanda, 145, 54, .0040, CARMIN, pesa_buf, cerrado=True)
O.tubo([en_y(148, .122, .050), en_y(146, .140, .056), en_y(143, .160, .052)], [.016, .024, .017], 10, CARMIN, pesa_buf, suave=9)      # el nudo, detrás del hombro izquierdo
def atras(x, z, h):
    """por detrás del peto: a `x` metros del centro"""
    x, z, h = np.broadcast_arrays(A(x), A(z), A(h)); r = np.empty(x.shape + (3,)); ab = np.linspace(100, 260, 81)
    for i in np.ndindex(x.shape): zz = float(np.clip(z[i], 1.06, 1.47)); X = torso_l.punto(ab, zz)[:, 0]; r[i] = torso_l.punto(np.interp(-x[i], X[::1], ab), zz, .034 + h[i]); r[i][2] = zc(z[i]); r[i][1] += .10 * max(0, 1.10 - z[i])
    return r
def cola_b(x0, x1, w, L, fase):
    raiz_ = en_y(146, .150, .052)
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); u = 2 * s - 1; an = w * (.45 + .55 * paso(t, 0, .22)) * (1 + .10 * np.sin(t * 9 + fase)); flecos = 1 + .055 * np.sin(s * 19 + fase) + .045 * np.sin(s * 43); z = raiz_[2] - .012 - L * t * flecos; x = x0 + (x1 - x0) * t + u * an / 2; P = atras(x, z, .018 + .012 * np.sin(u * 7 + t * 3 + fase) + .020 * t); k = paso(t, 0, .12)[..., None]; return (raiz_ + ladoc * (u * an * .35)[..., None] - ARRIBA * (L * t)[..., None]) * (1 - k) + P * k
    return f
O.parte = tronco_p; O.peso = 'spine_03'; O.grupo = 'cola_bufanda1'; O.lienzo(cola_b(.105, .135, .115, .66, .3), 17, 34, .0034, CARMIN)
O.grupo = 'cola_bufanda2'; O.lienzo(cola_b(.070, .050, .095, .52, 2.1), 15, 28, .0034, CARMIN)

# ------------------------------------------------------------------ FALDA: hakama azul noche de bajo deshilachado, y el kimono por encima detrás
O.grupo = 'faldon'; O.peso = pesa_falda
harapo = lambda s, n: np.abs(((s * n + .35 * np.sin(s * n * 2.1)) % 1) * 2 - 1)
def tablas(g): x = np.abs(lado180(g)); f = (x / 14.) % 1; return np.where(f < .78, f / .78, (1 - f) / .22) - .5
def hakama(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); g = vuelta(s); n = cintura.normal(g); lat = np.sin(np.radians(g))**2; L = .600 + .050 * harapo(s, 17) + .030 * harapo(s, 41) - .020; r = np.radians(g)
    return cintura.punto(g) * [1, 1, 0] + zc(1.060 - L * t)[..., None] * ARRIBA + n * (.0140 + (.075 + .030 * lat) * t**.95 + (.0020 + .0150 * paso(t, .02, .7)) * tablas(g) + .008 * t * np.sin(r * 5 + 2 * t) + h)[..., None]
forrado(hakama, 241, 24, .0036, TRAJE, TRAJE, eje_c, cerrado=True)
def faldon_k(g0, g1, L0, fase):
    m = reparto(g0, g1, 1.045, cintura)
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); g = m(s); n = cintura.normal(g); L = L0 + .055 * harapo(s + fase, 5) + .022 * harapo(s, 14); o = np.sin(s * 3.5 * math.tau + fase) + .35 * np.sin(s * 8 * math.tau + 2 * t); return cintura.punto(g) * [1, 1, 0] + zc(1.062 - L * t)[..., None] * ARRIBA + n * (.024 + .112 * t**.95 + .017 * paso(t, 0, .7) * np.sign(o) * np.abs(o)**.8)[..., None]
    return f
for g0, g1, L0, fa in ((118, 242, .500, .3), (62, 112, .440, 1.4), (248, 298, .440, 2.2)): forrado(faldon_k(g0, g1, L0, fa), max(24, int((g1 - g0) * .55)), 20, .0034, TELA, TRAJE, eje_c)
# escarcelas: láminas negras con canto de oro y un cordón rojo
O.grupo = 'kusazuri'
def escarcela(g0, g1, L, vuelo, filas_=4):
    m = reparto(g0, g1, 1.045, cintura)
    def f(s, t, h=0.):
        s, t = np.broadcast_arrays(A(s), A(t)); g = m(.5 + (s - .5) * (1 + .10 * t)); n = cintura.normal(g); k = np.clip(np.floor(t * filas_), 0, filas_ - 1); v = t * filas_ - k; return cintura.punto(g) * [1, 1, 0] + zc(1.036 - L * t)[..., None] * ARRIBA + n * (.0390 + vuelo * t + .0050 * v + h)[..., None]
    N = max(9, int((g1 - g0) / 4))
    for k in range(filas_): O.lienzo(lambda s, t: f(s, (k + .001 + .998 * A(t)) / filas_), N, 5, .0046, PLACA)
    x = np.linspace(0, 1, N); y = np.linspace(0, .999, 20)
    for t_, r, mt in ((0., .0036, ORO), (.999, .0046, ORO)) + tuple((j / filas_ - .001, .0019, MECA) for j in range(1, filas_)): O.tubo(f(x, np.full(N, t_), .0020), r, 6, mt)
    for s0 in (0., 1.): O.tubo(f(np.full(20, s0), y, .0010), .0040, 6, ORO)
    t_ = 2 / filas_ + .045; O.tubo(f(x, np.full(N, t_), .0040), .0032, 6, CARMIN); O.tubo(f(x, np.full(N, t_ + .030), .0040), .0026, 6, CARMIN)
    for j in range(filas_):
        for s0 in np.linspace(.18, .82, 3):
            for d in (-.025, .025): O.tubo(f([s0 + d, s0 + d], A([(j + .30) / filas_, (j + .62) / filas_]), .0034), .0015, 4, CUERO)
    c = Pano(tronco_p, f, lambda P: P * [1, 1, 0] - [0, .015, 0], (0, 1), (0, .999), 40, 50)
    for j in range(filas_): gastado(c, ((.06, .94), ((j + .8) / filas_ - .03, (j + .95) / filas_)), 2, .0034, .0032)
    for s0 in (.2, .5, .8): O.tubo([f(s0, .0, .002), cintura.punto(m(s0)) * [1, 1, 0] + ARRIBA * zc(1.066) + cintura.normal(m(s0)) * .026], .0032, 6, CARMIN)
for g0, g1, L, v in ((8, 44, .255, .060), (-44, -8, .255, .060), (56, 100, .235, .055), (-100, -56, .235, .055), (112, 146, .245, .070), (-146, -112, .245, .070)): escarcela(g0, g1, L, v)

# ------------------------------------------------------------------ FAJA y cuerda anudada
O.grupo = 'faja'; O.parte = tronco_p; O.peso = CIN
faja_c = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, .0290 + .0014 * np.sin((z - 1.03) * 300 + np.radians(g)) - .005 * paso(np.abs(z - 1.078), .035, .055)), 1.010, 1.140, lambda z: np.stack([0 * z, .012 + 0 * z, zc(z)], -1), na=150, nb=40)
O.lienzo(lambda s, t: faja_c.punto(vuelta(s), 1.128 - .096 * A(t)), 91, 20, .0036, TELA, cerrado=True)
for z, r, m in ((1.098, .0036, CARMIN), (1.090, .0036, CARMIN), (1.062, .0058, CINTA), (1.050, .0058, CINTA)): O.tubo(faja_c.punto(gg, z + .004 * np.sin(np.radians(gg * 2 + z * 900)), .0045), r, 6, m, tapas=False)
Pn = faja_c.punto(-10, 1.058, .012); lazo(Pn, cintura.normal(-10), .034, .0062, .10, CINTA, {'pelvis': .8, 'spine_01': .2})
for s in (1, -1): q = Pn + ladoc * s * .0153 - ARRIBA * .100; O.tubo([q, q - ARRIBA * .012, q - ARRIBA * .040], [.0075, .0095, .0110], 9, CINTA, 'pelvis')

# ------------------------------------------------------------------ PIERNAS: pantalón recogido, espinilleras negras y tabi con sandalia
O.grupo = 'pantalon_r'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
O.lienzo(pantalon, 53, 24, .003, TRAJE, cerrado=True)
O.grupo = 'espinillera_r'; O.peso = 'rigido'
funda(pierna, .10, .90, lambda s, t: .0110 + .0020 * np.abs(np.sin(A(s) * math.pi * 9)), 73, 18, PLACA, 'rigido')
y = np.linspace(.10, .90, 20)
for g0 in (90, 28, 152): O.tubo(pierna.punto(np.full(20, g0), y, .0135), .0036, 6, ORO)
for g0 in (59, 121, 0, 180, 215, 250, 290, 325): O.tubo(pierna.punto(np.full(20, g0), y, .0130), .0018, 5, MECA)
for b, r in ((.10, .0044), (.90, .0044)): O.tubo(pierna.punto(g, b, .0135), r, 7, ORO, tapas=False)
for b in (.795, .820, .845, .150, .175): O.tubo(pierna.punto(g, b + .006 * np.sin(np.radians(g + b * 2000)), .0150), .0036, 7, CARMIN, tapas=False)
for b in (.25, .45, .65): gastado(pierna, ((10, 170), (b - .08, b + .08)), 5, .0034, .0142)
O.espejo(inicio)
O.grupo = 'tabi_r'; O.parte = pie_p; O.peso = 'cuerpo'; inicio = len(O.piezas); O.lienzo(lambda s, t: bota(s * -360, -.045 + 1.21 * t), 37, 28, .003, TRAJE, cerrado=True); pon_suela(CUERO)
def correa(pts, w): p = A(pts); O.tubo(calzado.punto(p[:, 0], p[:, 1], .0030), w, 8, CUERO, suave=18, ry=[q * .42 for q in w], arriba=(0, 0, 1))
correa([(98, .46), (60, .56), (20, .70), (0, .82)], [.0080, .0090, .0080, .0060]); correa([(-98, .50), (-60, .60), (-20, .72), (0, .82)], [.0080, .0090, .0080, .0060]); correa([(-100, .30), (-50, .36), (0, .39), (50, .36), (100, .30)], [.0075, .0080, .0085, .0080, .0075]); O.espejo(inicio)

# ------------------------------------------------------------------ SAYA a la cintura y la katana que empuña
O.grupo = 'katana_cinto'; O.parte = tronco_p; CINTO = {'pelvis': .6, 'spine_01': .4}; O.peso = CINTO; inicio = len(O.piezas); MA = marco_entre((.075, -.300, 1.165), (.330, .470, .930), (0, 0, -1))
def saya(M, L=.78):
    """vaina vacía: la hoja va en la mano"""
    T = lambda q: A(q) @ M[:3, :3].T + M[:3, 3]; z = np.linspace(0, L, 20); cb = lambda q: .045 * (A(q) / L)**2; O.tubo(T(np.stack([0 * z, cb(z), z], 1)), [.0165, .0150, .0135], 12, PLACA, ry=[.0255, .0235, .0210], arriba=M[:3, 1])
    for q0, l in ((0, .022), (.13, .012), (.21, .012), (L - .030, .030)): w = np.linspace(q0, q0 + l, 4); O.tubo(T(np.stack([0 * w, cb(w), w], 1)), .0175, 12, ORO, ry=.0268, arriba=M[:3, 1])
    for k in range(5): w = .150 + k * .011; t = np.linspace(0, math.tau, 13); O.tubo(T(np.stack([.0185 * np.cos(t), float(cb(w)) + .0278 * np.sin(t), np.full(13, w)], 1)), .0042, 6, CARMIN, tapas=False)
    O.tubo([T([.018, .0, .17]), T([.03, -.02, .19]) - ARRIBA * .05, T([.03, -.01, .20]) - ARRIBA * .13], [.0036, .0036, .0050], 6, CARMIN, suave=10)
saya(MA)
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
def ocaso_k(L=.80):
    """hoja casi negra de filo claro, guarda redonda dorada y puño trenzado en negro"""
    katana(K, np.eye(4), 'hand_r', L=L)
    for q in K.piezas: q['M'] = [{TELA: TRAJE, MECA: CINTA, PLACA: ORO}.get(m, m) for m in q['M']]
    G0 = .125; M = np.eye(4); comba = lambda z: .055 * (z - G0)**2 / L**2; N, ani, w0 = 40, [], .0182
    K.torno([(.0001, G0 - .009), (.036, G0 - .0085), (.041, G0 - .0070), (.041, G0 - .0020), (.036, G0 - .0005), (.0001, G0)], 28, M, ORO)
    for k in range(6): g0 = k * math.tau / 6; t = np.linspace(0, math.tau, 13); K.tubo(np.stack([.024 * math.cos(g0) + .0085 * np.cos(t), .024 * math.sin(g0) + .0085 * np.sin(t), np.full(13, G0 + .0004)], 1), .0016, 5, PLACA, tapas=False); K.tubo(np.stack([.024 * math.cos(g0) + .0085 * np.cos(t), .024 * math.sin(g0) + .0085 * np.sin(t), np.full(13, G0 - .0090)], 1), .0016, 5, PLACA, tapas=False)
    for i in range(N + 1):
        s = i / N; z = G0 + s * L; w = w0 * (1 - .18 * s); gr = .0038 * (1 - .35 * s); c = comba(z); pu = max(0., (s - .93) / .07); lomo, filo = c + w, c - w + 2 * w * pu**1.5 * .95; gr *= 1 - .85 * pu; m1, m2 = filo + (lomo - filo) * .62, filo + (lomo - filo) * .27; ani.append(A([(0, lomo, z), (-gr, m1, z), (-gr * .70, m2, z), (0, filo, z), (gr * .70, m2, z), (gr, m1, z)]))
    V = np.concatenate(ani); F, MM = [], []
    for j in range(N):
        for i in range(6): F.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)); MM.append(ACERO if i in (2, 3) else PLACA)
    F += [tuple(range(6))[::-1], tuple(N * 6 + i for i in range(6))]; MM += [PLACA, ACERO]; K.pon(V, F, MM)
ocaso_k()

# ------------------------------------------------------------------ CUERPO
viste_cuerpo(lambda z, g, de: de('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand') | de('lowerarm') | de('spine', 'clavicle', 'neck') & (z > 1.36) & (np.abs(g) < 40), quita=lambda z, de: de('thigh', 'pelvis') & (z < 1.0) & (z > .62) & False)
