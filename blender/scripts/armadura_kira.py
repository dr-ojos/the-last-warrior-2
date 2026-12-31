"""Kira, calcada de la lámina que dio el usuario (salida/fichas/kira-lamina.png): armadura escarlata de placas sobre malla negra,
dos trenzas altas, botas de tacón, cintas rojas y espada de hoja roja. Va sobre el cuerpo «espadachina», hecho con sus proporciones:
sh taller.sh personaje espadachina --sexo mujer --musculo .5 --peso .34 --pecho .68 --medidas recursos/laminas/kira.json

Las placas se dibujan con los píxeles de la lámina: calco_lamina.py coloca el cuerpo en su postura y lleva cada punto a su sitio.
El color también sale de ella en todo lo que enseña. La espalda y los costados no se ven allí: son propuesta de Claude.
Aquí «placa» es la laca roja, «mecanismo» lo negro, «mimbre» el gris de hebillas, «cuerda» el rojo oscuro y «porcelana» las marcas blancas.
La versión anterior (la duelista de pelo blanco) está en git y en salida/armaduras/kira_clasica.
"""
from armadura_heroes import *
import calco_lamina as cl
ROJO, NEGRO, GRIS, VINO, BLANCO = PLACA, MECA, MIMBRE, CUERDA, PORCELANA
rz = np.random.default_rng(5); ladoc = A([1., 0, 0]); ALTO = float(H['pelvis'][2] / REF['pelvis'])
if a.color == '1fe9d8': a.color = 'ff3448'                  # la luz de las espinillas
# ------------------------------------------------------------------ cara: pintura propia, de frente, a las medidas de esta cabeza
_px = .180 * KX / 1024; _ojo = float(zc(1.7135)); O.cara = dict(x=.090 * KX, z0=_ojo - 911 * _px, z1=_ojo + 625 * _px, lado=(1024, 1536))      # píxeles cuadrados, con los ojos en la fila 625

# ------------------------------------------------------------------ el cuerpo con lo que abulta la armadura
GORDO = dict(upperarm=.0125, lowerarm=.0090, thigh=.0080, calf=.0120, foot=.010, ball=.010, pelvis=.0060, spine_01=.0030, spine_02=.0030, spine_03=.0040, clavicle=.0070)
ng = A([next((v for k, v in GORDO.items() if n.startswith(k)), 0.) for n in nombres]); nv_ = A([v.normal[:] for v in cuerpo.data.vertices]); gordo = W @ ng
def pecho_liso(V, radio=.034):
    """el peto es una coraza: se apoya en un pecho sin relieve, con la curva de alrededor"""
    V = V.copy(); ar = np.array(sorted({tuple(sorted((f[i], f[i - 1]))) for f in C.F for i in range(len(f))}), int)
    for l in (1, -1):
        z_ = (V[:, 0] * l > .035) & (V[:, 0] * l < .125) & (V[:, 2] > 1.22) & (V[:, 2] < 1.42) & (W[:, [i for i, n in enumerate(nombres) if n.startswith('spine')]].sum(1) > .4); c = V[np.flatnonzero(z_)[np.argmin(V[z_, 1])]]; print('PECHO', c.round(3)); d = np.linalg.norm(V - c, axis=1); D = V[(d > radio * .55) & (d < radio * 1.5) & (V[:, 1] < c[1] + .05)]; q = lambda P: np.stack([np.ones(len(P)), P[:, 0] - c[0], P[:, 2] - c[2], (P[:, 0] - c[0])**2, (P[:, 2] - c[2])**2, (P[:, 0] - c[0]) * (P[:, 2] - c[2])], 1)
        co = np.linalg.lstsq(q(D), D[:, 1], rcond=None)[0]; m = d < radio; k = np.clip((1 - d[m] / radio) / .45, 0, 1); V[m, 1] = V[m, 1] * (1 - k) + (q(V[m]) @ co) * k
        for _ in range(12): s_ = np.zeros_like(V); n_ = np.zeros(len(V)); np.add.at(s_, ar[:, 0], V[ar[:, 1]]); np.add.at(s_, ar[:, 1], V[ar[:, 0]]); np.add.at(n_, ar.ravel(), 1); m = d < radio * .8; V[m] = s_[m] / n_[m][:, None]
    return V
_v = pecho_liso(C.V); assert len(_v) == len(cuerpo.data.vertices); cuerpo.data.vertices.foreach_set('co', (A(cuerpo.data.vertices[0].co) - C.V[0] + _v).astype(np.float32).ravel()); cuerpo.data.update(); C.__dict__.update(Cuerpo(_v, C.F, W, nombres, H).__dict__); nv_ = A([v.normal[:] for v in cuerpo.data.vertices])      # el cuerpo cargado, no su archivo
CC = Cuerpo(C.V + nv_ * gordo[:, None], C.F, W, nombres, H)
padres = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
L = cl.Lamina(os.path.join(RAIZ, 'recursos', 'laminas', 'kira.json'), H, padres); calco_ = cl.Calco(L, CC)
import calco_piel; print('POSTURA', {k: np.round(np.degrees(v), 1).tolist() for k, v in L.w.items() if k in ('tronco', 'pelvis')}, {k: L.falla[k] for k in ('upperarm_r', 'upperarm_l', 'pecho_r', 'pecho_l', 'esternon', 'ombligo', 'neck_01')})
_c = lambda *p: os.path.join(RAIZ, 'recursos', 'caras', *p); O.tono = calco_piel.pinta(L, C.V, C.F, W[:, nombres.index('head')] > .5, L.d['molde'], O.cara, _c('kira_retoque.png'), (425, 275), 10, [tuple(p) for p in L.d['piel']], _c('kira_piel.png'), [tuple(p) for p in L.d['nariz']])
O.rostro = bpy.data.images.load(os.path.join(RAIZ, 'recursos', 'caras', 'kira_piel.png')); O.rostro.name = 'kira_rostro'; O.rostro.pack(); O.rostro.use_fake_user = True
O.lamina = dict(L=L, imagen=os.path.join(RAIZ, 'recursos', 'laminas', 'kira_pintura.png'), espejo=True, mates=dict(placa=1., mecanismo=1., mimbre=1., traje=1., cuero=1., cuerda=1., cinta=0., pelo=1.))
TR, BR, PI, PE = ('spine', 'pelvis', 'clavicle', 'thigh', 'neck'), ('upperarm', 'lowerarm', 'hand', 'clavicle'), ('thigh', 'calf', 'pelvis', 'spine_01'), ('foot', 'ball', 'calf')
t_p, b_p, l_p = CC.parte(*TR), CC.parte('upperarm', 'lowerarm', 'hand', 'clavicle', lado='r'), CC.parte('thigh', 'calf', 'pelvis', 'spine_01', lado='r')
tor = Cilindro(t_p, eje_v(.86, 1.52, lambda z: float(np.interp(z, (1.1, 1.3, 1.52), (.012, .020, .012)))), FRENTE, FUERA, .885, 1.50, tope=.30, suaviza=(5, .009), planos=(0, 0, 1), na=180, nb=120)
bra = Cilindro(b_p, [(0, H['upperarm_r']), (1, H['lowerarm_r'])], fuera_brazo, FRENTE, -.12, 1.06, tope=.13, suaviza=(9, .010))
ant = Cilindro(b_p, [(0, H['lowerarm_r']), (1, H['hand_r'])], dorso, pulgar, -.10, 1.08, tope=.10, suaviza=(9, .009))
man = Cilindro(C.parte('hand', 'index_01', 'middle_01', 'ring_01', 'pinky_01', lado='r'), [(0, H['hand_r']), (1, (H['middle_01_r'] + H['ring_01_r']) / 2)], dorso, pulgar, -.1, 1.25, tope=.09, suaviza=(8, .005))
ht, hk, hf = H['thigh_r'], H['calf_r'], H['foot_r']
leg = Cilindro(l_p, [(-1.42, ht + (ht - hk) * .42), (-1, ht), (0, hk), (1, hf)], FUERA, FRENTE, -1.36, 1.02, tope=.20, suaviza=(8, .012), na=144, nb=170)
hom = Esfera(CC.parte('upperarm', 'clavicle', 'spine_03', lado='r'), H['upperarm_r'], fuera_brazo + ARRIBA * .12, FRENTE, .085, .235, tope=.22, suaviza=.014)
yug = Esfera(CC.parte('spine', 'clavicle', 'neck', 'upperarm'), (0, 0, zc(1.495) - .135 * kh), ARRIBA, FUERA, .16 * kh, .30 * kh, tope=.35, suaviza=.012)
def pon(campo, partes, px, mat=ROJO, alto=.0055, base=-.0035, **k):
    """placa trazada en píxeles de la lámina"""
    ops = dict(bisel=.0018, redondo=.0025, celda=.0095); ops.update(k); sur = [calco_(campo, s, partes) for s in ops.pop('surcos', ())]; bot = [(*calco_(campo, [q[:2]], partes)[0], q[2]) for q in ops.pop('puntos', ())]; O.placa(campo, calco_(campo, px, partes), base, alto, mat=mat, surcos=sur, puntos=bot, color=GRIS, **ops)
def medio(campo, partes, px, mat=ROJO, **k):
    """placa simétrica: se traza la mitad de la derecha del personaje; 'c' marca los puntos del centro"""
    P = calco_(campo, [(q[1], q[2]) if q[0] == 'c' else q for q in px], partes); P[[i for i, q in enumerate(px) if q[0] == 'c'], 0] = 0; otra = [q * [-1, 1] for q in P[::-1] if abs(q[0]) > 1e-6]; ops = dict(base=-.0035, alto=.0055, bisel=.0018, redondo=.0025, celda=.0095); ops.update(k); O.placa(campo, np.concatenate([P, otra]), mat=mat, **ops)
def disco(campo, partes, x, y, r, mat=NEGRO, alto=.008, base=-.002):
    q = calco_(campo, [(x, y)], partes)[0]; e = campo.escala(q); O.placa(campo, [q + np.array([math.cos(t), math.sin(t)]) * r / e for t in np.linspace(0, math.tau, 17)[:-1]], base, alto, mat=mat, bisel=.0025, redondo=0, celda=.008)
def tira(campo, pts, ancho, mat=ROJO, **k):
    """banda en coordenadas del campo"""
    ops = dict(base=-.0035, alto=.0055, bisel=.0018, redondo=.0025, celda=.0095); ops.update(k); O.placa(campo, pts, mat=mat, **ops)

# ------------------------------------------------------------------ TORSO
O.grupo = 'peto'; O.parte = t_p; O.peso = 'cuerpo'; n0 = len(O.piezas); BL = dict(celda=.0085)
pon(tor, TR, [(441, 502), (446, 486), (456, 474), (470, 466), (484, 465), (500, 470), (518, 480), (532, 494), (541, 508), (543, 522), (538, 538), (526, 549), (508, 556), (492, 558), (474, 554), (458, 544), (446, 530), (440, 515)], alto=.0050, redondo=.006, surcos=[[(456, 478), (480, 474), (500, 484), (516, 500), (524, 520), (520, 540)], [(444, 500), (470, 496), (490, 500), (502, 520), (503, 552)]], **BL)
pon(tor, TR, [(436, 488), (438, 474), (441, 456), (453, 456), (451, 478), (447, 500), (440, 520), (433, 512)], NEGRO, alto=.0045, base=-.004, **BL)
pon(tor, TR, [(440, 454), (456, 453), (453, 474), (440, 471)], GRIS, alto=.0080, base=-.002, **BL)
pon(tor, TR, [(432, 526), (440, 536), (456, 550), (480, 562), (500, 567), (518, 573), (518, 582), (512, 590), (502, 585), (480, 571), (454, 561), (436, 550)], NEGRO, alto=.0040, **BL)
pon(tor, TR, [(466, 555), (485, 562), (483, 569), (464, 562)], GRIS, alto=.0062, base=-.002, bisel=.0012, **BL)
pon(tor, TR, [(498, 562), (520, 557), (537, 551), (545, 561), (532, 571), (518, 577), (505, 571)], **BL)
pon(tor, TR, [(436, 566), (442, 562), (452, 566), (458, 575), (457, 586), (450, 588), (438, 578), (432, 572)], alto=.0065, **BL)
pon(tor, TR, [(462, 570), (468, 564), (484, 572), (500, 580), (506, 588), (502, 597), (498, 604), (486, 598), (470, 594), (460, 590), (458, 579)], alto=.0072, **BL)
pon(tor, TR, [(456, 453), (474, 450.5), (491, 457.5), (484, 461.5), (487, 466), (472, 466), (457, 474)], alto=.0058, base=-.002, **BL)      # de la clavícula al peto, como en la lámina
pon(tor, TR, [(463, 434), (480, 436), (491, 443), (503, 449), (515, 456), (523, 470), (513, 466), (505, 461), (491, 452.5), (477, 448), (464, 446)], alto=.0085, base=-.001, **BL)
for q in ([(407, 548), (420, 553), (430, 563), (432, 573), (424, 571), (412, 562), (405, 555)], [(414, 566), (426, 575), (436, 581), (438, 592), (428, 588), (416, 576)], [(400, 536), (414, 541), (424, 550), (414, 550), (402, 545)]): pon(tor, TR, q, alto=.0062, **BL)
pon(tor, TR, [(489, 604), (500, 603), (513, 611), (518, 626), (522, 643), (508, 641), (499, 626), (492, 613)], alto=.0065, **BL)
pon(tor, TR, [(503, 648), (512, 645), (521, 649), (532, 662), (533, 669), (528, 684), (518, 684), (510, 670), (502, 656)], alto=.0072, **BL)
pon(tor, TR, [(501, 694), (511, 680), (520, 682), (526, 694), (529, 715), (529, 738), (520, 732), (511, 728), (508, 712), (502, 700)], alto=.0065, **BL)
pon(tor, TR, [(504, 594), (516, 598), (527, 609), (536, 623), (540, 648), (540, 668), (534, 668), (531, 656), (522, 642), (518, 616)], NEGRO, alto=.0030, **BL)
pon(tor, TR, [(520, 578), (532, 572), (546, 563), (551, 578), (554.5, 584), (555, 640), (555, 700), (554.5, 726), (552, 729), (546, 716), (543, 692), (540, 666), (541, 645), (538, 620), (530, 602), (518, 590)], alto=.0058, surcos=[[(540, 572), (549, 600), (550, 650), (548, 700)]], **BL)
O.espejo(n0)
medio(tor, TR, [('c', 553, 536), (544, 538), (547, 549), (543, 552), (548, 566), (553, 580), ('c', 556, 582)], alto=.0105, base=-.001, **BL)
medio(tor, TR, [('c', 552, 757), (540, 754), (532, 743), (523, 739), (519, 747), (515, 768), (520, 790), (523, 808), ('c', 539, 811)], alto=.0135, base=-.001, bisel=.0025, **BL)
medio(tor, TR, [('c', 555, 732), (546, 720), (540, 700), (532, 712), (532, 740), (541, 752), ('c', 552, 754)], NEGRO, alto=.0030, **BL)
# espalda: propuesta propia con el mismo lenguaje
tes = Cilindro(t_p, eje_v(.86, 1.52, lambda z: -.055), FRENTE, FUERA, .885, 1.50, tope=.34, suaviza=(4, .012), planos=(0, 0, 1), na=180, nb=110); _g = np.linspace(95, 265, 171)
def atr(x, z): x, z = np.broadcast_arrays(A(x), A(z)); return A([(np.interp(x_, tes.punto(_g, np.full(171, z_))[:, 0], _g), z_) for x_, z_ in zip(x.ravel(), z.ravel())])      # la espalda queda cerca del eje: los grados no sirven para medir
def dorsal(pts, alto=.0065, mat=ROJO, **k): ops = dict(base=-.0035, bisel=.0020, redondo=.003, celda=.0095); ops.update(k); O.placa(tes, atr(*A(pts).T), alto=alto, mat=mat, **ops)
n0 = len(O.piezas)
for q, h in (([(-.016, 1.452), (-.060, 1.462), (-.098, 1.430), (-.106, 1.385), (-.080, 1.345), (-.044, 1.322), (-.016, 1.350)], .0085), ([(-.050, 1.315), (-.086, 1.340), (-.112, 1.368), (-.114, 1.325), (-.092, 1.290), (-.062, 1.282)], .0070), ([(-.016, 1.312), (-.040, 1.306), (-.056, 1.272), (-.050, 1.242), (-.016, 1.262)], .0070), ([(-.060, 1.268), (-.092, 1.278), (-.096, 1.238), (-.076, 1.212), (-.056, 1.226)], .0060), ([(-.016, 1.245), (-.046, 1.228), (-.058, 1.196), (-.042, 1.172), (-.016, 1.182)], .0065), ([(-.016, 1.165), (-.038, 1.158), (-.056, 1.176), (-.076, 1.150), (-.054, 1.120), (-.016, 1.112)], .0065)): dorsal(q, h)
O.espejo(n0)
for k, z in enumerate(np.arange(1.462, 1.085, -.0262)): dorsal([(-.010, z + .011), (.010, z + .011), (.007, z - .011), (-.007, z - .011)], .0100, VINO if k % 2 else ROJO, redondo=.0015, celda=.006)
# cuello alto, abierto por delante
O.grupo = 'cuello'; pesa_cu = mezcla_pesos((1.46, {'spine_03': 1}), (1.53, {'spine_03': .5, 'neck_01': .5}), (1.60, {'neck_01': 1}))
def solapa(s, t, h=0.): g0 = 4 + 17 * A(t); g = g0 + (360 - 2 * g0) * A(s); x = np.abs(lado180(g)); alto = .088 + .008 * np.exp(-((x - 66) / 36)**2) + .008 * paso(x, 120, 180); z = 1.455 + alto * A(t); return cuello.punto(g, 1.50 + .16 * (z - zc(1.50)) / (zc(1.66) - zc(1.50)), .0068 + .0036 * A(t) + h)      # en metros de este cuerpo
O.lienzo(lambda s, t: cuello.punto(-62 + 124 * A(s), 1.50 + .16 * (1.452 + (.078 + .010 * paso(np.abs(2 * A(s) - 1), 0, .7)) * A(t) - zc(1.50)) / (zc(1.66) - zc(1.50)), .0034), 31, 10, .0024, NEGRO, pesa_cu, yug.parte)      # forro alto: tapa la garganta entre las dos solapas
O.lienzo(solapa, 91, 14, .0045, NEGRO, pesa_cu, yug.parte); u = np.linspace(0, 1, 91)
O.tubo(solapa(u, np.full(91, 1.)), .0020, 6, GRIS, pesa_cu); [O.tubo(solapa(np.full(12, s0), np.linspace(0, 1, 12)), .0021, 6, VINO, pesa_cu) for s0 in (.001, .999)]
for s0, s1, t0, t1 in ((.10, .24, .08, .82), (.255, .40, .05, .92), (.76, .90, .08, .82), (.60, .745, .05, .92), (.42, .58, .10, .95)): O.lienzo(lambda s, t: solapa(s0 + (s1 - s0) * A(s), t0 + (t1 - t0) * A(t), .0045), 13, 7, .0035, ROJO, pesa_cu, yug.parte)
O.parte = yug.parte; O.peso = 'cuerpo'; n0 = len(O.piezas)
ry = lambda g, r: (r * kh * math.sin(math.radians(g)), r * kh * math.cos(math.radians(g)))
for q, h in (([ry(18, .078), ry(18, .108), ry(48, .112), ry(82, .100), ry(82, .070), ry(48, .070)], .0080), ([ry(86, .070), ry(86, .102), ry(128, .100), ry(168, .098), ry(168, .070), ry(128, .068)], .0075), ([ry(50, .118), ry(44, .140), ry(62, .150), ry(84, .140), ry(84, .106)], .0070)): O.placa(yug, q, -.003, h, bisel=.0018, redondo=.003, celda=.0095)
O.espejo(n0)
pon(yug, ('spine', 'clavicle', 'neck'), [(434, 428), (441, 424), (452, 427), (467, 436), (464, 445), (458, 449), (443, 446), (437, 438)], alto=.0120, base=-.001); O.espejo(len(O.piezas) - 1)

# ------------------------------------------------------------------ HOMBROS y brazos
O.grupo = 'hombrera_r'; O.parte = hom.parte; O.peso = {'upperarm_r': .62, 'clavicle_r': .38}; n0 = len(O.piezas); BH = ('upperarm', 'clavicle')
pon(hom, BH, [(330, 450), (341, 436), (356, 426), (372, 421), (390, 424), (402, 432), (407, 446), (404, 456), (390, 456), (373, 455), (366, 462), (352, 467), (338, 463)], alto=.0130, base=-.010, abomba=.0035, celda=.010)
O.peso = {'upperarm_r': .85, 'clavicle_r': .15}
pon(hom, BH, [(338, 465), (352, 469), (366, 464), (374, 457), (391, 466), (388, 477), (376, 488), (362, 498), (353, 511), (349, 530), (343, 538), (332, 540), (329, 505), (326, 480), (329, 468)], alto=.0110, base=-.010, abomba=.0035, celda=.010)
pon(hom, BH, [(356, 508), (367, 494), (378, 489), (374, 515), (366, 522), (351, 529), (351, 518)], alto=.0085, base=-.008)
pon(hom, BH, [(353, 421), (358, 412), (372, 411), (376, 421), (366, 425)], alto=.0105, base=-.004, bisel=.003)
pon(hom, BH, [(386, 484), (392, 474), (402, 472), (400, 482), (389, 492)], alto=.0070, base=-.006)
O.placa(hom, [(-.030, -.100), (.030, -.098), (.046, -.050), (.020, -.020), (-.030, -.022), (-.052, -.054)] if hom.ey[2] > 9 else [(-.115, -.030), (-.115, .030), (-.070, .050), (-.048, .020), (-.048, -.030), (-.075, -.050)], -.010, .0110, abomba=.003, celda=.011, bisel=.0018)
O.grupo = 'brazo_r'; O.parte = b_p; O.peso = 'rigido'; AR = ('upperarm', 'lowerarm')
pon(bra, AR, [(338, 540), (352, 540), (356, 532), (374, 523), (381, 530), (384, 540), (374, 554), (360, 563), (355, 557), (345, 570), (330, 572), (331, 550)], alto=.0085, base=-.008)
pon(bra, AR, [(337, 574), (346, 571), (356, 561), (361, 566), (352, 600), (342, 620), (326, 621), (329, 600)], alto=.0075, base=-.008)
pon(bra, AR, [(360, 585), (371, 560), (378, 576), (390, 583), (385, 605), (378, 625), (374, 612), (366, 606), (356, 608), (354, 600)], alto=.0070, base=-.008)
for q in ([(165, .28), (125, .28), (118, .52), (140, .58), (168, .52)], [(160, .62), (128, .60), (122, .80), (140, .88), (164, .80)]): O.placa(bra, q, -.008, .0060, bisel=.0018, redondo=.003, celda=.010)
O.grupo = 'brazal_r'
pon(ant, AR, [(305, 647), (311, 662), (322, 692), (316, 716), (308, 722), (303, 716), (300, 730), (292, 742), (285, 745), (286, 715), (290, 690), (296, 665)], alto=.0120, base=-.004, bisel=.0024)
pon(ant, AR, [(320, 705), (326, 701), (332, 708), (350, 709), (366, 694), (363, 715), (358, 731), (352, 740), (345, 733), (330, 733), (314, 735), (312, 725)], alto=.0100, base=-.005)
pon(ant, AR, [(301, 731), (309, 722), (312, 738), (306, 765), (297, 790), (290, 804), (279, 808), (285, 775), (288, 748)], alto=.0080, base=-.006)
pon(ant, AR, [(345, 736), (354, 745), (343, 757), (331, 785), (322, 815), (306, 803), (312, 790), (328, 765)], alto=.0070, base=-.006)
pon(ant, AR, [(313, 740), (325, 734), (343, 736), (328, 764), (311, 790), (303, 800), (297, 796), (307, 765)], NEGRO, alto=.0045, base=-.006, abomba=.002)
for q in ([(150, .14), (205, .14), (200, .40), (178, .46), (152, .38)], [(150, .48), (176, .54), (202, .48), (196, .80), (160, .80)]): O.placa(ant, q, -.006, .0075, bisel=.0018, redondo=.003, celda=.010)
for g0, g1 in ((-28, 26), (32, 84), (90, 148), (154, 206), (212, 266), (272, 326)): O.placa(ant, [(g0, .90), ((g0 + g1) / 2, .885), (g1, .90), (g1, 1.055), (g0, 1.055)], -.003, .0120, bisel=.0028, redondo=.003, celda=.009, puntos=[((g0 + g1) / 2, .975, .0030)], color=GRIS)
O.grupo = 'mano_r'; O.parte = man.parte
for q, h in (([(-34, .18), (-4, .14), (-2, .62), (-14, .74), (-36, .64)], .0050), ([(4, .14), (34, .18), (36, .62), (14, .74), (3, .64)], .0055)): O.placa(man, q, .0005, h, bisel=.0014, redondo=.003, celda=.007)
for d in ('index', 'middle', 'ring', 'pinky', 'thumb'):
    J = [H[f'{d}_0{k}_r'] for k in (1, 2, 3)] + [COLA[f'{d}_03_r']]; r0 = {'thumb': .0112, 'pinky': .0082}.get(d, .0094)
    for k in range(3): x, y = J[k], J[k + 1]; e = y - x; O.tubo([x + e * .10, x + e * .22, x + e * .74, x + e * .86], [r0 * (1 - .10 * k) * f for f in (.86, 1.06, 1.02, .84)], 9, NEGRO if k else VINO if d in ('index', 'middle') else NEGRO, f'{d}_0{k + 1}_r', man.parte)
O.espejo(n0)

# ------------------------------------------------------------------ CADERA: cinturón, placas y bolsas
O.grupo = 'cadera_r'; O.parte = t_p; O.peso = {'pelvis': 1.}; n0 = len(O.piezas)
pon(tor, TR, [(402, 708), (412, 690), (430, 672), (450, 661), (466, 668), (474, 690), (478, 712), (486, 718), (479, 741), (470, 746), (452, 735), (430, 715), (418, 709)], alto=.0120, base=-.003, bisel=.0026, surcos=[[(420, 690), (452, 700), (474, 716)]])
pon(tor, TR, [(464, 725), (471, 714), (486, 722), (482, 736), (478, 739)], GRIS, alto=.0110, base=.007, bisel=.0018, redondo=.003)
pon(tor, TR, [(484, 724), (498, 732), (520, 746), (516, 758), (504, 762), (478, 744)], NEGRO, alto=.0070, base=-.002, bisel=.0018)
pon(tor, TR, [(488, 731), (510, 744), (502, 757), (481, 744)], GRIS, alto=.0100, base=.001, bisel=.0016)
O.placa(tor, [(100, 1.066), (122, 1.074), (136, 1.062), (138, .985), (122, .968), (101, .982)], -.002, .0125, bisel=.0024, redondo=.003, celda=.010, surcos=[[(100, 1.020), (138, 1.022)]])
dorsal([(-.004, 1.052), (-.052, 1.056), (-.052, 1.008), (-.004, 1.004)], .0085, NEGRO, base=-.002); dorsal([(-.022, 1.060), (-.046, 1.062), (-.046, 1.002), (-.022, 1.000)], .0120, GRIS, base=.002)
O.grupo = 'colas_r'; O.peso = {'pelvis': .72, 'thigh_r': .28}      # placas traseras, como escamas que siguen la cadera
dorsal([(-.006, .998), (-.060, 1.002), (-.066, .950), (-.034, .905), (-.006, .930)], .0110, base=-.001); dorsal([(-.070, 1.000), (-.116, .996), (-.124, .940), (-.098, .905), (-.072, .938)], .0100, base=-.001)
O.parte = l_p; O.peso = {'pelvis': .35, 'thigh_r': .65}; LE = ('thigh', 'calf', 'pelvis', 'spine_01')
pon(leg, LE, [(425, 757), (440, 752), (456, 770), (456, 800), (437, 820), (428, 812), (420, 795), (424, 775)], alto=.0110, base=-.002, bisel=.0022)
pon(leg, LE, [(436, 740), (466, 748), (455, 769), (440, 752)], NEGRO, alto=.0070)
O.peso = {'thigh_r': 1.}
pon(leg, LE, [(404, 800), (410, 797), (424, 805), (438, 820), (437, 838), (430, 846), (420, 832), (405, 830), (400, 815)], alto=.0085, base=-.003)
O.espejo(n0)
def bolsa(g0, g1, b0, b1, fondo, lado_):
    """caja de placas en el muslo: cuerpo, tapa y herrajes"""
    k = len(O.piezas); O.parte = l_p; O.peso = {'pelvis': .45, 'thigh_r': .55}; O.grupo = 'bolsa_' + lado_; m = (g0 + g1) / 2
    O.placa(leg, [(g0 + 3, b0), (g1 - 3, b0), (g1, b0 + .03), (g1, b1 - .05), (g1 - 5, b1), (g0 + 5, b1), (g0, b1 - .05), (g0, b0 + .03)], .004, fondo, bisel=.0060, redondo=.003, celda=.010, surcos=[[(g0, b0 + (b1 - b0) * .46), (m, b0 + (b1 - b0) * .50), (g1, b0 + (b1 - b0) * .46)]])
    O.placa(leg, [(g0 + 6, b0 + .025), (m, b0 + .015), (m, b0 + .15), (g0 + 6, b0 + .17)], fondo + .002, .0055, bisel=.0020, redondo=.003, celda=.010); O.placa(leg, [(m + 3, b0 + .05), (g1 - 5, b0 + .05), (g1 - 5, b0 + .125), (m + 3, b0 + .125)], fondo + .002, .0040, mat=VINO, bisel=.0016, redondo=.002, celda=.010)
    O.placa(leg, [(g0 + 4, b1 - .045), (g1 - 4, b1 - .045), (g1 - 7, b1 + .012), (g0 + 7, b1 + .012)], .008, fondo - .003, mat=VINO, bisel=.0030, redondo=.003, celda=.010); O.placa(leg, [(g0 + 8, b0 - .070), (g1 - 8, b0 - .070), (g1 - 8, b0 + .010), (g0 + 8, b0 + .010)], .001, .012, mat=NEGRO, bisel=.002, redondo=.002, celda=.010)
    return k
q = calco_(leg, [(405, 730), (386, 729), (412, 742), (375, 851), (346, 842), (398, 815)], LE); g_in, g_out = q[2, 0], q[4, 0]; bolsa(min(-6, g_out), g_in, q[:2, 1].mean(), q[3:5, 1].mean(), .034, 'r'); k = bolsa(4, 40, q[:2, 1].mean() + .03, q[3:5, 1].mean() - .02, .026, 'l'); O.espejo(k); del O.piezas[k:k + (len(O.piezas) - k) // 2]
for p_ in O.piezas[k:]: p_['G'] = 'bolsa_l'

# ------------------------------------------------------------------ PIERNAS
O.grupo = 'muslo_r'; O.parte = l_p; O.peso = {'thigh_r': 1.}; n0 = len(O.piezas); BM = dict(celda=.012)
pon(leg, LE, [(410, 826), (418, 830), (432, 852), (450, 880), (474, 914), (484, 942), (478, 966), (470, 1000), (464, 1040), (458, 1060), (452, 1045), (446, 1037), (424, 1034), (415, 1032), (419, 990), (424, 940), (429, 892), (426, 868), (412, 866), (400, 847)], alto=.0085, base=-.005, bisel=.0022, surcos=[[(432, 880), (428, 940), (422, 1000), (418, 1030)], [(470, 925), (458, 970), (450, 1030)]], **BM)
pon(leg, LE, [(396, 852), (411, 869), (427, 891), (423, 940), (418, 990), (414, 1032), (404, 1045), (398, 1062), (388, 1062), (382, 1040), (378, 1000), (374, 950), (371, 900), (378, 872)], alto=.0078, base=-.005, bisel=.0020, **BM)
pon(leg, LE, [(457, 890), (463, 886), (472, 897), (475, 912), (470, 911)], alto=.0060, base=-.004)
g_m = calco_(leg, [(372, 950)], LE)[0, 0]
O.placa(leg, [(g_m - 3, -.80), (g_m - 40, -.86), (g_m - 62, -.78), (g_m - 62, -.40), (g_m - 44, -.24), (g_m - 6, -.22)], -.005, .0072, bisel=.0020, redondo=.003, celda=.012, surcos=[[(g_m - 34, -.84), (g_m - 34, -.26)]])
O.placa(leg, [(g_m - 66, -.70), (g_m - 88, -.62), (g_m - 88, -.34), (g_m - 74, -.24), (g_m - 66, -.36)], -.005, .0062, mat=VINO, bisel=.0018, redondo=.003, celda=.012)
O.grupo = 'rodilla_r'; O.peso = {'thigh_r': .5, 'calf_r': .5}; KN = ('thigh', 'calf')
pon(leg, KN, [(412, 1040), (418, 1034), (448, 1038), (455, 1050), (455, 1062), (446, 1062), (412, 1056), (402, 1074), (400, 1062)], NEGRO, alto=.0065, base=-.006)
pon(leg, KN, [(413, 1054), (447, 1059), (451, 1080), (449, 1103), (441, 1107), (419, 1104), (397, 1083)], alto=.0190, base=-.004, bisel=.0050, abomba=.002, surcos=[[(414, 1060), (420, 1102)], [(446, 1062), (441, 1104)]])
O.peso = {'thigh_r': .3, 'calf_r': .7}
pon(leg, KN, [(396, 1084), (418, 1106), (441, 1109), (450, 1105), (443, 1135), (432, 1160), (422, 1178), (402, 1177), (397, 1160), (389, 1143), (384, 1130), (390, 1121), (387, 1100)], alto=.0140, base=-.004, bisel=.0040, surcos=[[(419, 1108), (408, 1174)]])
pon(leg, KN, [(398, 1178), (422, 1179), (432, 1162), (440, 1152), (436, 1172), (422, 1199), (396, 1198), (384, 1178), (380, 1152), (388, 1150)], NEGRO, alto=.0050, base=-.006)
for x, y, r in ((379, 1104, .017), (377, 1140, .013)): disco(leg, KN, x, y, r, GRIS, alto=.0085, base=-.004)
O.placa(leg, [(150, -.12), (205, -.12), (205, -.05), (150, -.05)], -.008, .0050, mat=NEGRO, bisel=.0018, redondo=.003, celda=.010); O.placa(leg, [(152, -.03), (203, -.03), (203, .05), (152, .05)], -.008, .0055, mat=NEGRO, bisel=.0018, redondo=.003, celda=.010)
O.grupo = 'espinilla_r'; O.peso = {'calf_r': 1.}; CA = ('calf', 'thigh')
pon(leg, CA, [(370, 1148), (377, 1152), (384, 1180), (395, 1201), (420, 1203), (430, 1190), (438, 1163), (441, 1190), (437, 1215), (427, 1240), (424, 1262), (417, 1300), (411, 1350), (408, 1400), (408, 1446), (401, 1443), (383, 1443), (378, 1454), (370, 1440), (366, 1400), (362, 1340), (359, 1290), (359, 1247), (376, 1228), (366, 1206), (357, 1184), (361, 1165)], alto=.0085, base=-.005, bisel=.0024, surcos=[[(391, 1214), (387, 1300), (384, 1400)], [(419, 1212), (411, 1270), (404, 1340), (400, 1405)], [(380, 1410), (404, 1410)]], **BM)
pon(leg, CA, [(355, 1190), (366, 1210), (374, 1227), (358, 1244), (349, 1240), (346, 1212)], NEGRO, alto=.0040, base=-.005)
ql = calco_(leg, [(355.5, 1197), (363, 1220)], CA); O.luz(leg, ql, .0005, .0042, mat=NEON); O.luz(leg, [(q_[0] * -1 + 180, q_[1]) for q_ in ql] if False else ql + [0, .0], .0006, .0042, mat=NEON)
g_c = calco_(leg, [(360, 1300)], CA)[0, 0]
O.placa(leg, [(g_c - 4, .30), (g_c - 26, .26), (g_c - 30, .56), (g_c - 14, .70), (g_c - 3, .66)], -.006, .0045, mat=NEGRO, bisel=.0018, redondo=.003, celda=.011)
for q_, h in (([(g_c - 30, .10), (g_c - 74, .06), (g_c - 92, .16), (g_c - 88, .42), (g_c - 62, .52), (g_c - 33, .30)], .0085), ([(g_c - 34, .36), (g_c - 60, .56), (g_c - 86, .47), (g_c - 82, .76), (g_c - 50, .84), (g_c - 24, .74), (g_c - 33, .60)], .0075)): O.placa(leg, q_, -.005, h, bisel=.0022, redondo=.003, celda=.012)
g_i = calco_(leg, [(424, 1262)], CA)[0, 0]
for q_, h in (([(g_i + 6, .16), (g_i + 48, .08), (g_i + 70, .18), (g_i + 66, .44), (g_i + 40, .52), (g_i + 8, .34)], .0080), ([(g_i + 9, .40), (g_i + 38, .57), (g_i + 62, .50), (g_i + 54, .78), (g_i + 26, .82), (g_i + 10, .72)], .0070)): O.placa(leg, q_, -.005, h, bisel=.0022, redondo=.003, celda=.012)

# ------------------------------------------------------------------ BOTAS de tacón
O.grupo = 'bota_r'; hb = H['ball_r']; dz = A([hb[0] - hf[0], hb[1] - hf[1], 0]); dz = uni(dz); tac_v = C.V[(W[:, nombres.index('foot_r')] > .6)]; talon = tac_v[np.argmax(tac_v[:, 1])]; punta = COLA['ball_r'] * [1, 1, 0] + dz * .030 + ARRIBA * .016
f_p = CC.parte('foot', 'ball', 'calf', lado='r'); O.parte = f_p; lado_b = uni(np.cross(dz, ARRIBA))
eje_b = [(-.45, hf + ARRIBA * .055 + dz * -.004), (0, hf + dz * .004), (1, hb * [1, 1, 0] + ARRIBA * .030), (2, punta)]
bot = Cilindro(f_p, eje_b, ARRIBA + dz * .8, FUERA, -.42, 1.62, tope=.13, suaviza=(12, .012), na=96, nb=90)
en_eje = lambda b: np.stack([np.interp(b, [e[0] for e in eje_b], [e[1][i] for e in eje_b]) for i in range(3)], -1)
def cana(s, t):
    g = A(s) * 360; b = -.40 + 2.42 * A(t); P = bot.punto(g, np.minimum(b, 1.55), -.0030 * (1 - paso(b, -.2, .3)) + .0010 + .0015 * paso(b, .8, 1.3)); f = np.clip((b - 1.55) / .47, 0, 1)[..., None]; c = en_eje(np.full(np.shape(b), 1.55)); q = c + (P - c) * np.sqrt(np.clip(1 - f**2.2, 0, 1)) * [1, 1, .8] + (en_eje(b) - c) * 1.0; q = np.where(f > 0, q, P); q[..., 2] = np.maximum(q[..., 2], .0125); return q
pesa_bo = lambda V: (lambda kf, kb: np.eye(len(nombres))[nombres.index('calf_r')] * kf + np.eye(len(nombres))[nombres.index('ball_r')] * kb + np.eye(len(nombres))[nombres.index('foot_r')] * (1 - kf - kb))(paso(V[:, 2], hf[2] + .010, hf[2] + .050)[:, None] * (paso((V - hf) @ dz, .05, .02)[:, None]), paso((V - hb) @ dz, -.018, .016)[:, None])
O.lienzo(cana, 49, 54, .0030, NEGRO, pesa_bo, cerrado=True)
O.peso = pesa_bo; PF = ('foot', 'ball', 'calf')
def zapato(px, mat=ROJO, **k): ops = dict(alto=.0060, base=-.002, celda=.009); ops.update(k); pon(bot, PF, px, mat, **ops)
zapato([(380, 1500), (401, 1498), (408, 1515), (414, 1545), (420, 1578), (414, 1571), (408, 1566), (385, 1566), (376, 1577), (369, 1574), (367, 1540), (372, 1518)], alto=.0085, surcos=[[(383, 1504), (387, 1562)], [(402, 1504), (408, 1562)]])
for q_, m, h in (([(-34, 1.12), (34, 1.12), (30, 1.52), (-30, 1.52)], ROJO, .0060), ([(38, 1.02), (84, .96), (98, 1.30), (60, 1.58), (33, 1.50)], ROJO, .0050), ([(-38, 1.02), (-84, .96), (-98, 1.30), (-60, 1.58), (-33, 1.50)], ROJO, .0050), ([(56, .28), (96, .16), (104, .60), (72, .86), (50, .72)], ROJO, .0060), ([(-56, .28), (-96, .16), (-104, .60), (-72, .86), (-50, .72)], ROJO, .0060), ([(110, -.06), (150, -.02), (150, .34), (112, .44)], ROJO, .0065), ([(-110, -.06), (-150, -.02), (-150, .34), (-112, .44)], ROJO, .0065), ([(154, -.18), (206, -.18), (206, .20), (180, .28), (154, .20)], VINO, .0060)): O.placa(bot, q_, -.002, h, mat=m, bisel=.0016, redondo=.003, celda=.009)
O.peso = {'calf_r': .45, 'foot_r': .55}
for q_, h in (([(28, -.36), (62, -.38), (74, -.12), (52, .12), (32, -.04)], .0055), ([(-28, -.36), (-62, -.38), (-74, -.12), (-52, .12), (-32, -.04)], .0055), ([(84, -.38), (132, -.36), (128, -.12), (88, -.10)], .0045), ([(-84, -.38), (-132, -.36), (-128, -.12), (-88, -.10)], .0045)): O.placa(bot, q_, -.002, h, bisel=.0022, redondo=.003, celda=.009)
# suela y tacón
t_ = np.linspace(0, 1, 25)[:-1]; B = cana(*np.meshgrid(np.linspace(0, 1, 97), np.linspace(.50, 1, 26))); pla = B.reshape(-1, 3); u_, v_ = (pla - hb) @ dz, (pla - hb) @ lado_b; us = np.linspace(-.030, u_.max(), 16); lados = []
for sg in (1, -1): lados.append([np.r_[us[i], sg * max(.003, (sg * v_[np.abs(u_ - us[i]) < .010]).max() if (np.abs(u_ - us[i]) < .010).any() else .003)] for i in range(16)])

for l_ in lados: v__ = np.convolve(np.pad([q[1] for q in l_], 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); l_[:] = [np.r_[q[0], y * .97] for q, y in zip(l_, v__)]
cont = A(lados[0] + lados[1][::-1]); med = cont.mean(0); n = len(cont); V = []
for k, z in ((.93, .0), (.96, .003), (.97, .011), (.94, .014), (.75, .016)): q = med + (cont - med) * k; V.append(hb * [1, 1, 0] + dz * q[:, :1] + lado_b * q[:, 1:] + ARRIBA * (z + np.maximum(-q[:, :1] - .012, 0) * .55 * (z > .010)))
F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [tuple(range(n))[::-1], tuple(4 * n + i for i in range(n))]; ar = area(np.concatenate(V)[:n, :2]); O.pon(np.concatenate(V), F if ar > 0 else [f[::-1] for f in F], NEGRO, {'ball_r': 1.})
bt = talon + dz * .034; zt = float(bt[2]) - .006; M = []
for k, (z, x, y0, y1) in enumerate(((zt + .012, .0190, -.022, .036), (zt - .008, .0200, -.026, .034), (zt - .032, .0160, -.018, .020), (zt * .35, .0135, -.011, .011), (.012, .0130, -.012, .011), (.012, .0140, -.013, .012), (.0, .0140, -.013, .012))): c = bt * [1, 1, 0] + ARRIBA * z; M.append(A([c + lado_b * (x * sx) + dz * (y0 if sy < 0 else y1) for sx, sy in ((-1, -1), (-.55, -1.), (.55, -1.), (1, -1), (1, 1), (-1, 1))]) - dz * (np.abs(A([0, 1, 1, 0, 0, 0])) * .006)[:, None])
m6 = 6; V = np.concatenate(M); F = [(j * m6 + i, j * m6 + (i + 1) % m6, (j + 1) * m6 + (i + 1) % m6, (j + 1) * m6 + i) for j in range(len(M) - 1) for i in range(m6)] + [tuple(range(m6))[::-1], tuple((len(M) - 1) * m6 + i for i in range(m6))]; c0 = V.mean(0); f0 = V[list(F[0])]; mira = np.dot(np.cross(f0[1] - f0[0], f0[2] - f0[0]), f0.mean(0) - M[0].mean(0)); O.pon(V, F if mira > 0 else [f[::-1] for f in F], [VINO] * (m6 * 4) + [NEGRO] * (len(F) - m6 * 4), {'foot_r': 1.})
O.espejo(n0)

# ------------------------------------------------------------------ PELO: raya al medio, flequillo, dos mechones largos, nuca recogida y dos trenzas altas
O.parte = cabeza_p; O.grupo = 'pelo'; O.peso = 'head'
FIN = [(0, 40), (20, 50), (30, 66), (38, 86), (45, 97), (51, 95), (57, 89), (64, 82), (75, 82), (82, 91), (92, 100), (180, 100)]      # patilla delante de la oreja, arco por encima y nuca
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
ALZA = .0215                                                # cuerpo del pelo sobre la coronilla, medido en la foto
def casco(a, b, h): return craneo.punto(a, b, A(h) + ALZA * np.exp(-(A(b) / 46.)**2))
c0_ = A([0, -.030, zc(1.715)]); raiz = lambda l: casco(l * 75, 24 if l > 0 else 27, .0170); O.nudo = tuple(float(abs(v) if i == 0 else v) for i, v in enumerate(raiz(-1)))
def fuera_de(P, h):
    """distancia de cada punto a la cabeza hinchada `h`"""
    d = P - c0_; r = np.linalg.norm(d, axis=-1); a_ = np.degrees(np.arctan2(-d[..., 0], -d[..., 1])); b_ = np.degrees(np.arccos(np.clip(d[..., 2] / np.maximum(r, 1e-6), -1, 1))); return r - np.linalg.norm(casco(a_, np.clip(b_, 3, 119), 0.) - c0_, axis=-1) - h
def al_craneo(q, h):
    """píxeles de la lámina -> punto sobre la cabeza hinchada `h`; lo que cae fuera de ella se queda en su borde"""
    q = A(q); R_, P_ = L.R['head'], L.P['head']; o_ = (L.ojo - P_) @ R_ + H['head']; d_ = L.rayo(q) @ R_; t0 = np.linalg.norm(c0_ - o_); t = np.linspace(t0 - .20, t0 + .10, 220); f = fuera_de(o_ + d_[:, None] * t[None, :, None], A(h)[:, None] if np.ndim(h) else h); r = np.zeros(len(q))
    for i in range(len(q)):
        k = np.flatnonzero(f[i] < 0)
        if len(k) and k[0] > 0: j_ = k[0]; r[i] = t[j_ - 1] + (t[j_] - t[j_ - 1]) * f[i, j_ - 1] / (f[i, j_ - 1] - f[i, j_])
        else: r[i] = t[np.argmin(f[i])]
    return o_ + d_ * r[:, None]
def capa(borde, h, bulto=.0040, cae=None, paso_=1.9, pesos='head', fondo=None, tinte=False):
    """Capa de pelo recortada por su contorno en la lámina: abombada en el centro y fina en el filo. `cae`: (fila, avance) donde deja la mejilla y cuelga hacia el cuello"""
    b = A(borde); m = len(b); u = np.linspace(0, m, m * 6, endpoint=False); k = u.astype(int); f = (u - k)[:, None]; p0, p1, p2, p3 = (b[(k + d) % m] for d in (-1, 0, 1, 2)); b = .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f**2 + (3 * p1 - p0 - 3 * p2 + p3) * f**3)
    no_ = np.roll(b, -1, 0) - np.roll(b, 1, 0); no_ = np.stack([no_[:, 1], -no_[:, 0]], 1); no_ /= np.maximum(np.linalg.norm(no_, axis=1, keepdims=True), 1e-9); ar_ = np.sum(b[:, 0] * np.roll(b[:, 1], -1) - np.roll(b[:, 0], -1) * b[:, 1]); b = b - no_ * np.sign(ar_) * .5      # hacia dentro: el borde de la foto trae luz del fondo
    X, Y = np.meshgrid(np.arange(b[:, 0].min(), b[:, 0].max(), paso_), np.arange(b[:, 1].min(), b[:, 1].max(), paso_)); X[1::2] += paso_ / 2; g = np.stack([X.ravel(), Y.ravel()], 1); b2 = np.roll(b, -1, 0); cr = ((b[:, 1] > g[:, 1:2]) != (b2[:, 1] > g[:, 1:2])) & (g[:, :1] < (b2[:, 0] - b[:, 0]) * (g[:, 1:2] - b[:, 1]) / (b2[:, 1] - b[:, 1] + 1e-12) + b[:, 0]); dist = lambda q: np.min(np.linalg.norm(q[:, None] - b[None], axis=2), 1); g = g[(cr.sum(1) % 2 == 1)]; g = g[dist(g) > paso_ * .55]
    ve, _, ca, *_ = delaunay_2d_cdt([Vector(p) for p in np.vstack([b, g])], [], [list(range(len(b)))], 1, 1e-4); q = A([v[:] for v in ve]); d = dist(q); al = h + bulto * (1 - np.exp(-d / 3.2)); P = al_craneo(q, al)
    if fondo is not None:                                   # lo que la cámara ve de refilón no se va hacia la oreja: el mechón guarda su ancho
        R_, P_ = L.R['head'], L.P['head']; o_ = (L.ojo - P_) @ R_ + H['head']; d_ = L.rayo(q) @ R_; s_ = .008; ex = np.clip((P[:, 1] - fondo) / s_, -30, 30); y_ = P[:, 1] - s_ * np.log1p(np.exp(ex)); P = o_ + d_ * ((y_ - o_[1]) / d_[:, 1])[:, None]
    if cae:
        y0, y1, av = cae; k = paso(q[:, 1], y0, y0 + 26); ref = np.median(P[np.abs(q[:, 1] - y0) < 5, 1]); R_, P_ = L.R['head'], L.P['head']; o_ = (L.ojo - P_) @ R_ + H['head']; d_ = L.rayo(q) @ R_; yy = ref + av * paso(q[:, 1], y0 - 6, y1) - bulto * (1 - np.exp(-d / 3.2)); Q = o_ + d_ * ((yy - o_[1]) / d_[:, 1])[:, None]; P = P * (1 - k[:, None]) + Q * k[:, None]
    n = len(P); dentro = P - uni(P - c0_) * (.0012 + .0022 * (1 - np.exp(-d / 3.2)))[:, None]; F = [tuple(f) for f in ca]; nf = np.mean([np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ (P[f[0]] - c0_) for f in F]); F = F if nf > 0 else [f[::-1] for f in F]; ar = {}
    for f in F:
        for i, j in zip(f, f[1:] + f[:1]): ar[(i, j)] = ar.get((i, j), 0) + 1
    F2 = F + [tuple(i + n for i in f[::-1]) for f in F] + [(j, i, i + n, j + n) for (i, j) in ar if (j, i) not in ar]; p_ = O.pon(np.vstack([P, dentro]), F2, PELO, pesos)
    if tinte: p_['at'] = dict(tinte=np.r_[np.ones(n), np.zeros(n)])
def mecha(p, ancho, h, n=13, roma=False):
    """punta de flequillo: un mechón fino por su eje en la lámina, que acaba en nada"""
    q = pasa(A(p), np.linspace(0, 1, n)); t = np.gradient(q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); no_ = np.stack([-t[:, 1], t[:, 0]], 1); u = np.linspace(0, 1, n); w = ancho / 2 * (np.interp(u, [0, .70, .84, .93, .98, 1.], [1., 1., .86, .55, .24, .04]) if roma else np.interp(u, [0, .35, .62, .85, 1.], [1., .96, .74, .38, .02])); g = .0016 * np.interp(u, [0, .7, 1.], [1., .8, .15])
    h = h - .0045 * (1 - paso(u, 0, .40)); iz, ce, de = al_craneo(q - no_ * w[:, None], h), al_craneo(q, h + g), al_craneo(q + no_ * w[:, None], h); at = ce - uni(ce - c0_) * (g * 1.6)[:, None]; V = np.stack([iz, ce, de, at], 1).reshape(-1, 3)
    F = [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i) for j in range(n - 1) for i in range(4)] + [(3, 2, 1, 0), tuple((n - 1) * 4 + i for i in range(4))]; f0 = V[list(F[0])]; mira = np.cross(f0[1] - f0[0], f0[2] - f0[0]) @ (f0.mean(0) - at[0]); O.pon(V, F if mira > 0 else [f[::-1] for f in F], PELO, 'head')['at'] = dict(tinte=np.repeat((u < .62) * 1., 4) * np.tile([1., 1., 1., 0.], n))      # la punta no: la foto trae ahí el color de la piel
def cap_g(g, t):
    g = A(g); x = np.abs(lado180(g)); B = curva(x, FIN); b = 3 + (B - 3) * A(t); P = casco(g, b, 0.); nu = A(O.nudo); d = P - np.where(P[..., :1] > 0, 1, -1) * [nu[0], 0, 0] - [0, nu[1], nu[2]]; fi = np.arctan2(d[..., 1], .8 * d[..., 0] * np.where(P[..., 0] > 0, 1, -1) - .6 * d[..., 2]); raya = np.exp(-(P[..., 0] / .0035)**2) * (b < 70); atras = paso(x, 94, 110)
    return casco(g, b, .0142 - .0046 * np.exp(-((x - 106) / 26)**2) * paso(b, 40, 85) - .0008 * paso(t, .86, 1.) * atras + .0050 * np.sin(np.pi * np.clip(t, 0, 1)) + (.0009 * np.abs(np.sin(fi * 9 + .6)) + .0007 * np.abs(np.sin(fi * 17))) * paso(b, 6, 24) * (1 - paso(t, .8, 1.)) - .0026 * raya - .0136 * paso(t, .50, 1.) * (1 - atras))
O.lienzo(lambda s, t: cap_g(vuelta(s), t), 181, 44, .0012, PELO, cerrado=True)
# la nuca: el pelo sube tirante desde el cuello, pegado a la piel en el nacimiento
import rostro
VM, FM, (pv_, pf_) = rostro.moldea(C.V, C.F, W[:, nombres.index('head')] > .5, **L.d['molde']); VM = rostro.aplana_orejas(VM, W[:, nombres.index('head')] > .5); nu_b = BVHTree.FromPolygons([Vector(p) for p in VM], [tuple(f) for f, s_ in zip(C.F, W[np.array([f[0] for f in C.F], int)][:, [nombres.index(n) for n in ('head', 'neck_01')]].sum(1) > .3) if s_]); ZN = np.linspace(zc(1.50), zc(1.74), 40); GN = np.linspace(70, 290, 111); eje_n = lambda z: A([0, float(np.interp(z, [zc(1.50), zc(1.66)], [.012, -.020])), z]); RN = np.full((len(ZN), len(GN)), np.nan)
for i_, z_ in enumerate(ZN):
    for j_, g_ in enumerate(np.radians(GN)):
        D_ = A([-math.sin(g_), -math.cos(g_), 0]); r_ = nu_b.ray_cast(Vector(eje_n(z_) + D_ * .25), Vector(-D_), .25)
        if r_[0] is not None: RN[i_, j_] = .25 - r_[3]
for fila in RN:                                             # la oreja no cuenta: se pasa por debajo de ella
    v_ = ~np.isnan(fila); fila[:] = np.interp(GN, GN[v_], fila[v_]) if v_.any() else .06; xg = 180 - np.abs(GN - 180); m_ = (xg > 76) & (xg < 113); fila[m_] = np.minimum(fila[m_], np.interp(GN[m_], GN[~m_], fila[~m_]))
for _ in range(3): RN[1:-1] = (RN[:-2] + 2 * RN[1:-1] + RN[2:]) / 4; RN[:, 1:-1] = (RN[:, :-2] + 2 * RN[:, 1:-1] + RN[:, 2:]) / 4
def piel_n(g, z, h):
    g = A(g) % 360; i = np.clip((z - ZN[0]) / (ZN[1] - ZN[0]), 0, len(ZN) - 1.001); j = np.clip((g - GN[0]) / (GN[1] - GN[0]), 0, len(GN) - 1.001); a, b = i.astype(int), j.astype(int); e, f = i - a, j - b; r = RN[a, b] * (1 - e) * (1 - f) + RN[a + 1, b] * e * (1 - f) + RN[a, b + 1] * (1 - e) * f + RN[a + 1, b + 1] * e * f; D = np.stack([-np.sin(np.radians(g)), -np.cos(np.radians(g)), 0 * g], -1); return np.stack([0 * z, np.interp(z, [zc(1.50), zc(1.66)], [.012, -.020]), z], -1) + D * (r + h)[..., None]
zb = float(L.H['head'][2]); LINEA = [(80, 1.618), (88, 1.604), (98, 1.592), (112, 1.582), (128, 1.576), (146, 1.573), (162, 1.571), (180, 1.570)]      # nacimiento del pelo, en metros de este cuerpo
def nuca(s, t):
    g = 81 + 198 * A(s); t = A(t); x = np.abs(lado180(g)); b0 = curva(x, FIN) - 9; b = np.minimum(b0 + 46 * t, 119); h = .0004 + .0132 * (1 - t)**1.1 * (1 - .5 * paso(t, .4, .9)); P0 = casco(g, b, h + .0008 * np.sin(np.pi * np.clip(t * 4, 0, 1))); z0 = casco(g, b0, .013)[..., 2]; zh = curva(x, LINEA) + .0016 * np.sin(g * 1.7) + .0012 * np.sin(g * 4.1 + 1); z = z0 + (zh - z0) * t; w = paso(t, .12, .70)[..., None]; return P0 * (1 - w) + piel_n(g, z, h + .0006 * np.abs(np.sin(np.radians(g) * 26)) * np.sin(np.pi * t)) * w
O.lienzo(nuca, 111, 30, .0010, PELO, 'cuerpo', C.parte('head', 'neck'))
rz2 = np.random.default_rng(7)
for g_ in np.r_[np.linspace(92, 268, 30) + rz2.uniform(-2, 2, 30)]:                     # pelusa del nacimiento: puntas cortas pegadas al cuello
    z_ = float(curva(abs(lado180(g_)), LINEA)); lg = rz2.uniform(.006, .013); hoja_pelo([piel_n(A([g_]), A([z_ + .010]), A([.0022]))[0], piel_n(A([g_]), A([z_ - lg * .4]), A([.0010]))[0], piel_n(A([g_ + rz2.uniform(-2.5, 2.5)]), A([z_ - lg]), A([.0003]))[0]], A([1., .7, .03]) * .0030, .28, 5, 7, pesos='cuerpo')
for l in (1, -1):                                           # y en la sien y sobre la oreja, para que el borde no parezca un casco
    for g_ in np.r_[np.linspace(41, 50, 4), 84., 90.]:
        g_ += rz2.uniform(-2.2, 2.2); b1 = float(curva(g_, FIN)); lg = rz2.uniform(4, 9) * (1.6 if g_ < 50 else .6); hoja_pelo([craneo.punto(l * g_, b1 - 5, .0008), craneo.punto(l * (g_ - 1), b1 + lg * .35, .0016), craneo.punto(l * (g_ + rz2.uniform(4, 9)), b1 + lg, .0006)], A([1., .7, .03]) * .0017, .26, 5, 7)
NUDO = {}
for l in (1, -1):                                           # anillo ancho y liso, con dos cantos de acero
    P = raiz(l); eje = uni(A([l * -.62, .10, .76])); NUDO[l] = (P, eje); O.tubo([P - eje * .012, P - eje * .003, P + eje * .001, P + eje * .022, P + eje * .025], [.0158, .0176, .0180, .0172, .0156], 26, NEGRO)
    for d, r, m in ((.0000, .0178, GRIS), (.0075, .0180, ROJO), (.0150, .0176, ROJO), (.0225, .0170, GRIS)): x_ = uni(np.cross(eje, FRENTE)); y_ = np.cross(eje, x_); t = np.linspace(0, math.tau, 29); O.tubo(P + eje * d + np.cos(t)[:, None] * x_ * r + np.sin(t)[:, None] * y_ * r, .0016 if m == ROJO else .0019, 6, m, tapas=False)
# flequillo y mechones, por sus contornos en la lámina; las puntas van sueltas, una a una
capa([(505, 242), (497, 242), (485, 249), (473, 261), (464, 275), (457, 291), (452.4, 312), (453.6, 316.5), (457.5, 311.5), (463, 305.5), (469, 298.5), (475, 291.5), (480, 287.5), (487.5, 279), (493, 267), (500, 253)], .0165, .0026, tinte=True)
capa([(503, 243), (497, 256), (490, 270), (487, 283), (485.2, 296), (485.4, 307), (489, 310), (494, 312.5), (499.5, 314.6), (505, 316), (510.5, 314.4), (516, 311), (520.8, 307), (522.6, 295), (522, 277), (516, 260), (509, 245)], .0185, .0050, tinte=True)
capa([(502, 241), (506, 252), (513, 269), (519, 282), (523.5, 292), (525.2, 297), (528, 305), (532, 311.5), (536.5, 317.5), (540.3, 322.5), (542, 306), (543, 295), (540, 277), (533, 259), (521, 245)], .0165, .0026, tinte=True)
# el borde lo hacen pocos mechones anchos y curvos, montados unos sobre otros y calcados uno a uno; muchas puntas iguales parecen un peine
for p, w, h in (([(492, 262), (487.5, 288), (486.5, 313.5)], 6.6, .0212), ([(520, 262), (523, 288), (518.6, 313.5)], 6.6, .0214), ([(496, 262), (492, 292), (491.5, 316)], 7.4, .0224), ([(515, 262), (518, 292), (513.6, 317)], 7.4, .0226), ([(509, 262), (512, 296), (508.2, 320)], 7.8, .0236), ([(500, 262), (497, 296), (497, 318.8)], 7.8, .0234), ([(504, 262), (504.5, 296), (502.4, 321.8)], 7.8, .0244)): mecha(p, w, h, 27, True)
for p, w, h in (([(482, 276), (472, 292), (463.5, 313)], 2.2, .0196), ([(478, 280), (466, 296), (456.5, 317)], 2.6, .0190), ([(527, 284), (532, 302), (533.5, 320)], 2.4, .0194), ([(533, 286), (538.5, 306), (539, 324.5)], 2.8, .0190)): mecha(p, w, h, 19)
cuello_ = mezcla_pesos((1.50, {'neck_01': .7, 'head': .3}), (1.60, {'neck_01': .35, 'head': .65}), (1.67, {'head': 1}))
cuelga = lambda q: [(x, y if y < 344 else 344 + (y - 344) * 1.30) for x, y in q]      # visto de frente cae más corto que dibujado: llega al cuello del traje
capa(cuelga([(503, 243), (492, 242), (478, 247), (464, 257), (452, 271), (442, 290), (437, 310), (435, 330), (435, 348), (436.3, 366), (438.5, 382), (441, 398), (443.5, 409), (444.5, 396), (443.5, 380), (444, 364), (446.5, 348), (451, 332), (456, 316), (461, 298), (470, 280), (484, 262), (497, 250)]), .0212, .0046, cae=(344, 420, .010), pesos=cuello_, fondo=-.052)
capa(cuelga([(507, 241), (520, 242), (533, 249), (544, 261), (551.5, 279), (554.5, 300), (553.5, 320), (550, 340), (545, 360), (539, 380), (534, 398), (527, 414), (524.5, 417), (528, 400), (531, 382), (533.5, 364), (536, 347), (538.5, 330), (540, 310), (538, 288), (531, 268), (519, 252)]), .0212, .0046, cae=(344, 420, .006), pesos=cuello_, fondo=-.088)
for b_, fo in (([(452, 322), (449.5, 336), (451, 348), (455, 358), (460, 366), (457, 356), (454.5, 344), (454.5, 330)], -.060), ([(538, 330), (535.5, 342), (530.5, 353), (525, 359), (531.5, 350), (534.5, 338)], -.092)): capa(b_, .0150, .0012, paso_=1.2, fondo=fo)
def cordon(q, rx, ry, bri, sem, centro, n=16):
    """mechón redondo de la trenza; lleva apuntado por dónde van sus hebras y cuánta luz le toca a cada punto"""
    t = uni(np.gradient(q, axis=0)); u = A([0, -1., 0]); g = np.arange(n) / n * math.tau; V, HE, LU = [], [], []; largo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    for i in range(len(q)):
        x = uni(np.cross(t[i], u)); u = uni(np.cross(x, t[i])); no_ = x * np.cos(g)[:, None] + u * np.sin(g)[:, None]; V.append(q[i] + x * (rx[i] * np.cos(g))[:, None] + u * (ry[i] * np.sin(g))[:, None]); f_ = q[i] - centro[i]; k = np.linalg.norm(f_); fue = no_ @ (f_ / k) if k > 1e-5 else np.zeros(n); arr = np.clip(no_[:, 2] * .5 + .5, 0, 1); HE.append(np.stack([np.cos(g) * 9 + sem * 23, np.sin(g) * 9, np.full(n, largo[i] * 20)], 1)); LU.append(np.clip(bri[i] * (.36 + .30 * fue + .20 * arr), 0, 1))
    m = len(q); p = O.pon(np.concatenate(V), [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m - 1) for i in range(n)] + [tuple(range(n)), tuple((m - 1) * n + i for i in range(n))[::-1]], CARMIN, 'head'); p['at'] = dict(hebra=np.concatenate(HE), luz=np.concatenate(LU))
BORDE = [(-.150, 1.5450), (-.122, 1.5520), (-.098, 1.5620), (-.0770, 1.5735), (-.0700, 1.5860), (-.0695, 1.6010)]      # de la barbilla al ángulo, a la altura de la boca, y por la rama hasta justo bajo el lóbulo
OREJA = dict(delante=(.0672, -.0830), detras=(.0800, -.0490), z0=1.5970, alto=.0470)      # donde la enseña la lámina, con la cabeza ya girada
# trenzas: suben por encima del anillo, caen y llegan al pecho
for l in (1, -1):
    P, eje = NUDO[l]; O.grupo = 'cola_trenza1' if l > 0 else 'cola_trenza2'; f_ = A([-l, 0, 0])
    linea = A([P + eje * .018, P + eje * .034 + f_ * .008, P + eje * .030 + f_ * .032, P + f_ * .054 - ARRIBA * .008 + FRENTE * .004, P + f_ * .061 - ARRIBA * .070 + FRENTE * .014, P + f_ * .074 - ARRIBA * .162 + FRENTE * .034, P + f_ * .092 - ARRIBA * .262 + FRENTE * .056, P + f_ * .106 - ARRIBA * .344 + FRENTE * .064])
    linea = linea - ARRIBA * (np.array([0, .003, .007, .006, 0, 0, 0, 0]) * (l < 0))[:, None] + f_ * (np.array([0, 0, 0, 0, -.004, -.001, .009, .015]) if l > 0 else np.array([0, -.005, -.019, -.012, .008, .024, .049, .066]))[:, None]; n = 260; q = pasa(linea, np.linspace(0, 1, n))
    for _ in range(60): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = 118; u = np.linspace(0, 1, m); q = np.stack([np.interp(u, d / d[-1], q[:, i]) for i in range(3)], 1); tg = uni(np.gradient(q, axis=0)); an = uni(np.cross(tg, FRENTE)); al = np.cross(an, tg); gr = np.interp(u, [0, .05, .13, .30, .60, .85, 1.], [.86, 1.08, 1.08, .90, .80, .66, .44]); abre = paso(u, .10, .24)
    for k in range(3):
        fa = u**.92 * math.tau * 3.9 + k * math.tau / 3; lob = np.abs(np.sin(fa)); bri = abre * (.25 + .95 * np.abs(np.sin(2 * fa))**.75) + (1 - abre) * (.35 + .75 * np.exp(-((u - .085) / .045)**2)); c_ = np.sin(fa)[:, None]
        cordon(q + an * c_ * (.0098 * gr * abre)[:, None] + al * (np.sin(2 * fa) * .0060 * gr * abre)[:, None] + (an * math.cos(k * 2.1) + al * math.sin(k * 2.1)) * (.0042 * gr * (1 - abre))[:, None], gr * (.0092 + .0026 * lob * abre + .0030 * (1 - abre)), gr * (.0084 + .0016 * lob * abre + .0036 * (1 - abre)), bri, k + (l > 0) * 3, q)
    fin = q[-1]; O.tubo([fin + ARRIBA * .006, fin - ARRIBA * .012], [.0080, .0074], 10, NEGRO, 'head'); O.tubo([fin - ARRIBA * .001, fin - ARRIBA * .005], .0090, 10, GRIS, 'head')
    for k in range(9): x, y = rz.uniform(-.008, .008), rz.uniform(-.005, .005); lg = rz.uniform(.055, .095); hoja_pelo([fin - ARRIBA * .008, fin + f_ * (.004 + x) + FRENTE * y - ARRIBA * .032, fin + f_ * (.010 + x * 1.6) + FRENTE * y * 1.5 - ARRIBA * lg * .7, fin + f_ * (.006 + x * 2.0) + FRENTE * y * 2 - ARRIBA * lg], A([.7, 1., .6, .03]) * .0058, .6, 6, 14)
O.grupo = 'pelo'; lob = A([-(OREJA['delante'][0] + .0068), OREJA['delante'][1] + .0135, OREJA['z0'] + .0032])      # el pendiente, en el lóbulo
for l in (1, -1): p_ = lob * [l, 1, 1]; fu = A([-l, 0, 0.]); O.tubo([p_ - fu * .001, p_ + fu * .0012, p_ + fu * .0022], [.0017, .0019, .0008], 10, ROJO); O.tubo([p_ + fu * .0010, p_ + fu * .0014 - ARRIBA * .004, p_ + fu * .0012 - ARRIBA * .011], [.0007, .0010, .0002], 6, GRIS)

# ------------------------------------------------------------------ CINTAS rojas: salen de la cintura y se mueven con ella
def cinta(nombre, raiz_, pts, w0, giro, pesos, marca=0):
    O.grupo = nombre; n = 40; q = pasa(A([raiz_] + [raiz_ + A(p_) for p_ in pts]), np.linspace(0, 1, n)); tg = uni(np.gradient(q, axis=0))
    def f(s, t):
        i = np.clip(np.rint(A(t) * (n - 1)).astype(int), 0, n - 1); an = uni(np.cross(tg[i], A([0, 1., .15]))); no = np.cross(tg[i], an); g = giro * A(t); w = w0 * (.55 + .45 * paso(t, 0, .2)); u = 2 * A(s) - 1; corte = np.maximum(A(t) - .90, 0) / .10; P = q[i] + (an * np.cos(g)[..., None] + no * np.sin(g)[..., None]) * (u * w / 2)[..., None]; return P + tg[i] * (corte * (np.abs(u) - .5) * w * .9)[..., None]
    O.lienzo(f, 7, n, .0016, CINTA, pesos, t_p)
    for t0 in ([.42, .47, .52] if marca else []): O.lienzo(lambda s, t: f(.26 + .48 * A(s) * (1 if t0 != .47 else .55), t0 + .022 * A(t)) + FRENTE * .0014, 3, 3, .0008, BLANCO, pesos, t_p)
raiz_c = lambda x: tes.punto(*atr(x, 1.030)[0], .012)
cinta('cola_cinta1', raiz_c(-.035), [(-.06, .06, -.09), (-.14, .10, -.23), (-.22, .12, -.38), (-.29, .14, -.54), (-.37, .13, -.72)], .044, 2.0, {'pelvis': 1.})
cinta('cola_cinta2', raiz_c(.035), [(.08, .06, -.08), (.17, .11, -.18), (.24, .13, -.31), (.33, .14, -.42), (.42, .15, -.56)], .036, -2.2, {'pelvis': 1.})
cod = ant.punto(-150, .10, .006)
cinta('cola_cinta3', cod, [(-.06, .05, -.04), (-.13, .08, -.12), (-.16, .09, -.22), (-.13, .09, -.31), (-.06, .10, -.36)], .028, 1.8, {'lowerarm_r': 1.})

# ------------------------------------------------------------------ espada larga de hoja roja y guarda mecánica
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
def espada(LH=.86):
    G0 = .118; ov = lambda z, rx, ry, n=12, y=0., x=0.: np.stack([x + rx * np.cos(np.arange(n) / n * math.tau), y + ry * np.sin(np.arange(n) / n * math.tau), np.full(n, z)], 1)
    def lof(an, mat): n = len(an[0]); m = len(an); K.pon(np.concatenate(an), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))], mat)
    def caja(x0, x1, y0, y1, z0, z1, mat, b=.0022, sesgo=0.):
        x0, x1, y0, y1 = (v * (.72 if z0 > .06 else .9) for v in (x0, x1, y0, y1)); b *= .8
        r = lambda z, k: A([(x0 + k, y0 + b, z), (x0 + b, y0 + k, z), (x1 - b, y0 + k, z), (x1 - k, y0 + b, z), (x1 - k, y1 - b, z), (x1 - b, y1 - k, z), (x0 + b, y1 - k, z), (x0 + k, y1 - b, z)]) + A([0, sesgo * (z - z0) / max(z1 - z0, 1e-6), 0]); lof([r(z0, b), r(z0 + b, 0), r(z1 - b, 0), r(z1, b)], mat)
    # puño de anillos rojos con juntas negras
    for k, z in enumerate(np.arange(-.128, .058, .0124)): lof([ov(z, .0112, .0146), ov(z + .0012, .0128, .0165), ov(z + .0052, .0132, .0169), ov(z + .0090, .0128, .0165), ov(z + .0102, .0112, .0146)], PLACA)
    lof([ov(-.130, .0106, .0140), ov(.090, .0106, .0140)], MECA); caja(-.0135, .0135, -.0185, .0185, -.158, -.129, MECA, .004); caja(-.0142, .0142, -.0125, .0060, -.152, -.137, PLACA)
    # guarda: bloques facetados, trazados sobre la foto ampliada (x, y de ese recorte)
    qg = lambda X, Y: ((( X - 500) * .969 + (Y - 500) * .247) * .000205, .060 + ((X - 500) * -.247 + (Y - 500) * .969) * .000205)
    def prisma(px, hx, mat, b=.0016):
        """bloque de contorno libre, igual por las dos caras y con el canto matado"""
        q = A([qg(*p_) for p_ in px]); q = q if area(q) > 0 else q[::-1]; m = len(q); a_, d_ = np.roll(q, 1, 0) - q, np.roll(q, -1, 0) - q; a_ /= np.linalg.norm(a_, axis=1, keepdims=True); d_ /= np.linalg.norm(d_, axis=1, keepdims=True); no_ = np.stack([-d_[:, 1], d_[:, 0]], 1) + np.stack([a_[:, 1], -a_[:, 0]], 1); no_ /= np.maximum(np.linalg.norm(no_, axis=1, keepdims=True), .3); i_ = q + no_ * b
        an = [np.c_[np.full(m, x), p_] for x, p_ in ((-hx, i_), (-hx + b, q), (hx - b, q), (hx, i_))]; K.pon(np.concatenate(an), [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [tuple(range(m))[::-1], tuple(3 * m + i for i in range(m))], mat)
    for px, hx, mat in (([(438, 488), (556, 516), (548, 548), (430, 522)], .0158, ACERO), ([(430, 522), (548, 548), (536, 640), (424, 618)], .0146, MECA), ([(452, 602), (498, 578), (526, 618), (498, 650), (458, 652)], .0160, PLACA),
                        ([(345, 520), (388, 514), (412, 560), (396, 612), (336, 667), (296, 626)], .0118, MECA), ([(298, 687), (342, 655), (364, 702), (346, 757), (310, 762), (292, 716)], .0104, MECA), ([(368, 574), (396, 566), (402, 604), (378, 616)], .0132, PLACA), ([(335, 545), (376, 530), (388, 550), (330, 600), (318, 590)], .0128, CUERO),
                        ([(560, 628), (590, 636), (586, 692), (562, 772), (545, 802), (516, 790), (534, 700)], .0104, MECA), ([(536, 690), (556, 694), (546, 738), (526, 730)], .0118, PLACA),
                        ([(372, 618), (430, 606), (534, 636), (560, 702), (522, 764), (402, 872), (338, 772), (350, 690)], .0122, MECA), ([(384, 636), (412, 650), (424, 756), (412, 822), (392, 800), (356, 746), (362, 690)], .0140, PLACA), ([(504, 656), (530, 684), (508, 742), (438, 818), (424, 800), (468, 736)], .0140, PLACA), ([(444, 682), (470, 668), (484, 696), (462, 718), (440, 708)], .0150, PLACA),
                        ([(402, 878), (336, 776), (352, 768), (408, 846), (520, 742), (526, 764)], .0134, ACERO), ([(318, 758), (354, 768), (304, 926), (260, 918)], .0080, PLACA), ([(244, 932), (304, 918), (332, 942), (302, 1016), (232, 1014)], .0092, MECA), ([(258, 950), (292, 940), (300, 960), (284, 996), (250, 996)], .0102, PLACA), ([(470, 768), (524, 762), (492, 892), (424, 872)], .0078, PLACA)): prisma(px, hx, mat)
    comba = lambda s: .085 * np.maximum(A(s) - .30, 0)**2; N, w0, ani = 46, .0152, []
    def anchos(s): pu = max(0., (s - .90) / .10); w = w0 * (1 - .16 * s); c = float(comba(s)); lomo, filo = c + w * (1 - 1.55 * pu**1.6), c - w * (1 - .10 * pu); return lomo, filo, .0044 * (1 - .35 * s) * (1 - .82 * pu)
    for i in range(N + 1): s = i / N; lo, fi, g = anchos(s); z = G0 + s * LH; m1, m2 = fi + (lo - fi) * .80, fi + (lo - fi) * .24; ani.append(A([(0, lo, z), (-g, m1, z), (-g * .92, m2, z), (0, fi, z), (g * .92, m2, z), (g, m1, z)]))
    F, MM = [], []
    for j in range(N):
        for i in range(6): F.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)); MM.append(PLACA if i in (2, 3) else CUERO if i in (0, 5) else ACERO)
    F += [tuple(range(6))[::-1], tuple(N * 6 + i for i in range(6))]; MM += [ACERO, ACERO]; K.pon(np.concatenate(ani), F, MM)
    # todo lo dibujado va por las dos caras: x es el costado, u de 0 a 1 a lo ancho (del filo al lomo) y s a lo largo
    def cara_h(l, s, u, h=.0004): s, u = np.broadcast_arrays(A(s), A(u)); lo, fi, g = np.vectorize(anchos)(s); gx = g * np.interp(u, [0, .24, .80, 1.], [0, .92, 1., 0]); return np.stack([l * (gx + h), fi + (lo - fi) * u, G0 + s * LH], -1)
    for l in (1, -1):
        n = 40; s = np.linspace(.075, .985, n)
        for u0, u1, s0, s1, m in ((.315, .375, .055, .985, NEON), (.955, .985, .10, .90, PINTURA)):
            s = np.linspace(s0, s1, n); V = np.concatenate([cara_h(l, s, np.full(n, u0)), cara_h(l, s, np.full(n, u1))]); F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; K.pon(V, F if l < 0 else [f[::-1] for f in F], m)
        def pinta(polis, s0, u0, al, an, m=BLANCO):          # emblema: x a lo largo de la hoja, y a lo ancho
            for q in polis:
                q = A(q); q = q if area(q) > 0 else q[::-1]; q2, _, tri, *_ = delaunay_2d_cdt([Vector(v) for v in q], [(i, (i + 1) % len(q)) for i in range(len(q))], [], 1, 1e-6); q2 = A([v[:] for v in q2]); V = cara_h(l, s0 + q2[:, 0] * al / LH, u0 + (q2[:, 1] if l < 0 else 1 - q2[:, 1]) * an, .0007); K.pon(V, [tuple(t_ if l < 0 else t_[::-1]) for t_ in tri][::1], m)
        ba = lambda x0, y0, x1, y1, w=.13: (lambda d: [np.array([x0, y0]) + d, np.array([x1, y1]) + d, np.array([x1, y1]) - d, np.array([x0, y0]) - d])((lambda v: np.array([-v[1], v[0]]) / np.hypot(*v) * w / 2)(np.array([x1 - x0, y1 - y0])))
        hexa = [(math.cos(t) * .5 + .5, math.sin(t) * .5 + .5) for t in np.radians(np.arange(0, 360, 60))]; pinta([[hexa[i], hexa[(i + 1) % 6], tuple(np.array(hexa[(i + 1) % 6]) * .72 + .14), tuple(np.array(hexa[i]) * .72 + .14)] for i in range(6)] + [ba(.5, .22, .5, .78, .12), ba(.32, .36, .32, .66, .10), ba(.68, .36, .68, .66, .10)], .105, .45, .028, .46)
        pinta([ba(0, .5, 1, .5, .10), ba(0, .15, .6, .15, .07), ba(0, -.15, .8, -.15, .07)], .40, .62, .050, .30)
espada()

# ------------------------------------------------------------------ CUERPO
viste_cuerpo(lambda z, g, de: np.zeros(len(z), bool), entra=.0004, tapa_pelo=lambda tapa, ga: (tapa < 40) | (ga > 118) & (tapa < 98), guante=lambda z, g, de: de('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand'), tela=lambda z, g, de: de('neck', 'spine', 'clavicle') & (z > 1.46) & (z < 1.577), quita=lambda z, de: de('ball') | de('foot') & (z < .09), molde=L.d['molde'], orejas=OREJA, borde=BORDE, quijada_=[(-.155, 1.5385), (-.110, 1.5500), (-.068, 1.5780), (-.050, 1.5930), (0., 1.6000), (.06, 1.6000)])
