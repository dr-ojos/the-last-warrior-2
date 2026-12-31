"""El Verdugo, jefe con yelmo de cuernos, tomado de la lámina del usuario (recursos/laminas/verdugo.png). No se copia el logotipo que lleva la lámina.

Cuerpo propio: sh taller.sh personaje coloso --sexo hombre --musculo 1 --peso .34 --altura .75 --medidas recursos/laminas/verdugo.json
Casi todo se traza en píxeles de la lámina (736 x 1104) con calco_px. La espalda y los costados, que no enseña, son propuesta propia.
«placa» acero oscuro, «mecanismo» cantos, remaches y cadenas, «porcelana» hueso, «tela» paño rojo, «carmin» su revés granate, «cinta» paño gris, «cuero» correas y mango, «traje» la carne negra, «neon» la rendija de los ojos,
«acero» la maza y «neon_hoja» su fuego. K es el martillo.
"""
import json
from armadura_patrones import *
import calco_lamina as cl
import calco_px as cp
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
ACE, CANTO, HUESO, ROJO, GRANATE, GRIS, CORREA, CARNE = PLACA, MECA, PORCELANA, TELA, CARMIN, CINTA, CUERO, TRAJE
if a.color == '1fe9d8': a.color = 'ff5a14'
rz = np.random.default_rng(11); LAM = os.path.join(RAIZ, 'recursos', 'laminas')
L = cl.Lamina(os.path.join(LAM, 'verdugo.json'), H, {b.name: b.parent.name if b.parent else None for b in rig.data.bones}); X = cp.Px(L, O); Y = lambda n: float(L.P[n][1])
# el dibujo, para sacar de él contornos rotos y pliegues
_i = bpy.data.images.load(os.path.join(LAM, 'verdugo.png')); _w, _h = _i.size; IM = np.array(_i.pixels[:]).reshape(_h, _w, 4)[::-1, :, :3] * 255; bpy.data.images.remove(_i); LUZ = IM @ [.3, .59, .11]; RG = IM[..., 0] - IM[..., 1]
FIG = (LUZ < 100) | (RG > 38) & (LUZ < 118) & (IM[..., 1] < 105); BLANCO = (LUZ > 98) & (RG < 88)
_fuera = cp.inunda(~FIG, [(485, 430), (268, 495), (322, 382), (540, 575), (600, 672), (110, 340)]); FIGURA = ~_fuera
cp.pinta(IM, FIGURA, os.path.join(LAM, 'verdugo_pintura.png')); cp.guarda(IM[330:750, 0:280] / 255., os.path.join(LAM, 'verdugo_martillo.png'), 3)
O.lamina = dict(L=L, imagen=os.path.join(LAM, 'verdugo_pintura.png'), espejo=False, escala=(_w, _h), refleja=('calf', 'foot', 'ball', 'lowerarm', 'hand', *DEDOS), mates=dict(placa=1., mecanismo=.9, porcelana=1., tela=1., carmin=1., cinta=1., cuero=1., traje=1.))
def borroso(M, n):
    for eje in (0, 1): c = np.cumsum(np.pad(M, [(n + 1, n) if e == eje else (0, 0) for e in (0, 1)], 'edge'), eje); M = (np.take(c, np.arange(2 * n + 1, c.shape[eje]), eje) - np.take(c, np.arange(c.shape[eje] - 2 * n - 1), eje)) / (2 * n + 1)
    return M
_b = borroso(borroso(np.minimum(LUZ, 130.), 2), 2); _B = borroso(borroso(np.minimum(LUZ, 130.), 12), 12); PLIEGUE = np.clip((_b - _B) / 28, -1, 1)
def en(M, q): q = A(q); x, y = np.clip(q[:, 0] - .5, 0, _w - 1.001), np.clip(q[:, 1] - .5, 0, _h - 1.001); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; return (M[j, i] * (1 - u) + M[j, i + 1] * u) * (1 - v) + (M[j + 1, i] * (1 - u) + M[j + 1, i + 1] * u) * v

# ------------------------------------------------------------------ CARNE: el cuerpo, más fino de malla y con las fibras del músculo a la vista
def parte_caras(V, F, W, n=1):
    for _ in range(n):
        V, W, F2, m = list(V), list(W), [], {}
        def medio(i, j):
            k = (min(i, j), max(i, j))
            if k not in m: m[k] = len(V); V.append((V[i] + V[j]) / 2); W.append((W[i] + W[j]) / 2)
            return m[k]
        for f in F:
            c = len(V); V.append(sum(V[i] for i in f) / len(f)); W.append(sum(W[i] for i in f) / len(f)); F2 += [(f[i], medio(f[i], f[(i + 1) % len(f)]), c, medio(f[i - 1], f[i])) for i in range(len(f))]
        V, W, F = A(V), A(W), F2
    return V, F, W
def vecinos(F, n): e = A([(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]).astype(int); return np.r_[e, e[:, ::-1]]
def liso(V, e, k, n):
    for _ in range(n): s_, c = np.zeros_like(V), np.zeros(len(V)); np.add.at(s_, e[:, 0], V[e[:, 1]]); np.add.at(c, e[:, 0], 1); V = V + k * (s_ / np.maximum(c, 1)[:, None] - V)
    return V
def normales(V, F): N = np.zeros_like(V); T = A([(f[0], f[k], f[k + 1]) for f in F for k in range(1, len(f) - 1)]).astype(int); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(N, T[:, k], n) for k in range(3)]; return uni(N)
ix = lambda *p: [i for i, n in enumerate(nombres) if n.startswith(p)]
CV, CF, CW = parte_caras(C.V, C.F, W); ar_ = vecinos(CF, len(CV)); CV = liso(CV, ar_, .5, 2)
def musculo(V, F, W):
    """haces alargados en la dirección de cada miembro, separados por surcos"""
    m = np.argmax(W, 1); N = normales(V, F); r = np.zeros(len(V)); eje = {}
    for i, n in enumerate(nombres): e = COLA[n] - H[n]; eje[i] = uni(A([.25, 0, 1.]) if n.startswith(('spine', 'pelvis', 'clavicle')) else e)
    for i in range(len(V)):
        e = eje[m[i]]; p = V[i]; q = (p - e * (p @ e) * .74) * 21; q = q + .25 * A(noise.noise_vector(Vector(p * 14))); d = noise.voronoi(Vector(q))[0]; s_ = min(1., (d[1] - d[0]) / .34); r[i] = s_ * (2 - s_) - .72 + .20 * noise.noise(Vector(p * 90))
    return N, r
nC, fib = musculo(CV, CF, CW); _z = zi(CV[:, 2]); mano_w, cab_w, pie_w = CW[:, ix('hand', *DEDOS, 'ik_hand')].sum(1), CW[:, ix('head')].sum(1), CW[:, ix('foot', 'ball')].sum(1); CV = CV + nC * (fib * .0052 * (1 - .75 * np.clip(mano_w + cab_w, 0, 1)))[:, None]
PC = L.posa(CV, CW, nombres); TC = [t for f in CF for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]; piel_t = BVHTree.FromPolygons(PC.tolist(), TC)
tronco_v = CW[:, ix('spine', 'pelvis', 'clavicle', 'neck', 'thigh')].sum(1) > .55; TT = [t for t in TC if all(tronco_v[i] for i in t)]; tronco_t = BVHTree.FromPolygons(PC.tolist(), TT)
def de_piel(P):
    """los pesos del cuerpo bajo cada punto"""
    r = np.zeros((len(P), len(nombres)))
    for i, p in enumerate(P): q, _, k, _ = piel_t.find_nearest(Vector(p)); t = A(TC[k]).astype(int); d = 1 / (np.linalg.norm(PC[t] - A(q), axis=1) + 1e-4); r[i] = (CW[t] * d[:, None]).sum(0) / d.sum()
    return r
def del_tronco(P):
    r = np.zeros((len(P), len(nombres)))
    for i, p in enumerate(P): q, _, k, _ = tronco_t.find_nearest(Vector(p)); t = A(TT[k]).astype(int); d = 1 / (np.linalg.norm(PC[t] - A(q), axis=1) + 1e-4); r[i] = (CW[t] * d[:, None]).sum(0) / d.sum()
    j = ix('upperarm', 'lowerarm', 'hand'); r[:, j] = 0; return r / r.sum(1, keepdims=True)
O.pon(CV, [f for f in CF if not all(mano_w[i] > .9 for i in f) and not all(cab_w[i] > .55 and _z[i] > 1.60 for i in f) and not all(pie_w[i] > .97 for i in f)], CARNE, CW, grupo='traje')

# ------------------------------------------------------------------ YELMO
O.grupo = 'yelmo'; yh = Y('head') - .010
X.huso('head', [(368, 172), (369, 190), (370, 206), (366, 222), (356, 246)], [(430, 164), (429, 186), (427, 204), (432, 220), (446, 238)], yh + .012, [.050, .064, .056, .052, .060], [.055, .060, .062, .072, .085], CARNE, n=14, m=18, a=1.5, b=.7, nombre='quijada')
yelmo_i, yelmo_d = [(390, 124.5), (381, 131), (374, 141), (369, 153), (365.5, 166), (366.5, 175), (375, 184.5), (386, 195), (396, 206)], [(390.6, 124.5), (401, 130), (409.5, 138), (415, 149), (419, 161), (421.5, 168.5), (415, 178), (406, 190), (397.4, 206)]
X.huso('head', yelmo_i, yelmo_d, yh, [.004, .044, .066, .080, .088, .090, .090, .087, .080], [.004, .058, .082, .094, .098, .092, .060, .020, .0], ACE, n=34, m=22, a=1.35, b=.82, a2=2, b2=.5, cresta=-.02)
# nuca y placas de la mandíbula, bajo el borde en V
X.huso('head', [(371, 158), (369, 176), (371, 196), (374, 212)], [(417, 156), (424, 174), (423, 194), (420, 210)], yh + .030, .0, [.066, .068, .062, .050], ACE, n=10, m=14)
ty = X.arbol('quijada'); fq = X.arbol('yelmo')
for p, cr in (([(366, 176), (377, 187), (396, 205), (396.6, 226), (386, 219), (377, 207), (369, 192)], [([(369, 182), (380, 200), (395, 218)], .006, 6)]), ([(428, 166), (418, 180), (398.4, 205), (398.2, 226), (409, 216), (419, 202), (428, 184)], [([(426, 172), (415, 196), (400, 218)], .006, 6)])): X.chapa('head', p, ty, .010, .010, mat=ACE, crestas=cr, celda=3)
fo = X.arbol('yelmo')      # ya con las placas de la mandíbula: la rendija va por encima de todo
for p in ([(377, 182), (379.4, 182.4), (384.8, 186.4), (382.6, 186.4)], [(407, 185.4), (409.4, 182.2), (415.4, 177), (414.6, 179.8)]):
    q_ = np.array([np.array(p).mean(0) + [a_, b_] for a_ in range(-5, 6) for b_ in range(-5, 6)]); y_ = X.sobre(fo, q_, 9.); m_ = y_ < 8; M_ = np.linalg.lstsq(np.c_[q_[m_], np.ones(m_.sum())], y_[m_], rcond=None)[0]; sal = float((np.c_[q_[m_], np.ones(m_.sum())] @ M_ - y_[m_]).max())      # un plano por encima de lo que haya alrededor
    print('OJO', p[0], m_.sum(), M_.round(4), round(sal, 4)); X.chapa('head', p, lambda q: np.c_[q, np.ones(len(q))] @ M_ - min(sal, .035) - .001, .0, .012, mat=NEON, celda=2)
for b_, t_, r_, dy in (((370, 146), (375, 124), 8, -.030), ((412.5, 145), (407, 121.5), 8, -.030), ((366, 184), (352, 173), 5.2, .01), ((369, 193), (361.5, 187), 3.6, .0), ((427, 176), (437.5, 163), 5.2, .01), ((428, 186), (432, 178), 3.4, .0)): X.pincho('head', b_, t_, r_, yh + dy, yh + dy - .012, ACE, 5, curvo=.35)
# ------------------------------------------------------------------ CUERNOS
O.grupo = 'cuernos'; ani = lambda t: .0046 * np.maximum(0, np.sin(t * 58)) * np.clip((.34 - t) / .12, 0, 1) + .0016 * np.sin(t * 75) * (t > .3) * (t < .85)
ci = [(368, 177), (349, 167.5), (331, 159), (315, 147.5), (303, 131), (296, 114), (295, 99), (302, 85), (314, 73), (331, 60), (345, 47), (356, 31), (366, 12)], [(371, 146), (358, 140), (346, 132), (336, 121.5), (330, 110), (329, 99), (331, 90), (338, 82.5), (347, 77.5), (353, 62), (359.5, 45), (364, 28), (367, 12)]
cd = [(412, 146), (423, 136.5), (434, 129), (444, 120.5), (450, 110), (452, 98), (449, 87), (442, 76), (433, 67), (425, 54), (417, 41), (411.5, 25), (408, 7)], [(422, 176), (437, 163), (452, 150), (467, 139), (479, 123), (488, 103), (485, 87), (479, 72), (468, 60), (447, 48.5), (430, 36), (419, 22), (409, 7)]
gr = [.034, .034, .036, .038, .038, .036, .033, .030, .027, .022, .016, .009, .001]; ye = [yh + .012, yh + .02, yh + .035, yh + .045, yh + .045, yh + .035, yh + .02, yh, yh - .015, yh - .03, yh - .04, yh - .045, yh - .045]
for I, D in (ci, cd): X.huso('head', I, D, ye, gr, gr, ACE, n=78, m=9, a=1.35, b=.82, anillos=ani)
def espinas(lista, y, hueso='head', mat=ACE):
    for b_, t_, r_ in lista: X.pincho(hueso, b_, t_, r_, y(b_) if callable(y) else y, y(t_) if callable(y) else y, mat, 4, curvo=.3)
yc_ = lambda q: float(np.interp(q[1], [12, 60, 100, 140, 175], [yh - .045, yh - .02, yh + .03, yh + .042, yh + .015]))
espinas([((309, 79), (315, 69), 3.6), ((298, 101), (293, 99), 2.6), ((300, 127), (294, 120), 3), ((313, 147), (319, 155), 3.6), ((332, 62), (336, 58), 2.4), ((330, 102), (334, 99.5), 2.2), ((334, 121), (337, 115), 3), ((344, 132), (347, 127), 2.4), ((345, 78), (346.5, 82), 3), ((470, 68), (463, 55), 4.2), ((444, 50), (448, 46.5), 2.6), ((484, 104), (489, 101), 3), ((466, 139), (459, 150.5), 3.8), ((434, 66), (430, 71), 3), ((449, 89), (446, 83), 2.4), ((438, 127), (440.5, 114), 3.2)], yc_)

# ------------------------------------------------------------------ GOLA: aro alto y abierto, con el broche y la anilla
O.grupo = 'gola'; yn = Y('neck_01'); hu_g = {'spine_03': .8, 'neck_01': .2}
arr = [(330, 212, yn + .015), (343, 217, yn - .060), (357, 222, yn - .098), (375, 221.5, yn - .118), (400, 212, yn - .124), (432, 202, yn - .095), (461, 192, yn + .010), (447, 189, yn + .085), (422, 187, yn + .120), (392, 190, yn + .130), (364, 198, yn + .112), (341, 206, yn + .075)]
aba = [(343, 246, yn + .010), (350, 263, yn - .070), (358, 277, yn - .118), (380, 268, yn - .145), (408, 256, yn - .142), (434, 243, yn - .105), (458, 229, yn + .010), (450, 250, yn + .095), (422, 262, yn + .140), (392, 267, yn + .150), (366, 263, yn + .130), (346, 254, yn + .085)]
_, GX = X.aro(hu_g, arr, aba, .007, ACE, n=96, m=12); tg = X.arbol('gola'); X.tubo3(hu_g, GX[0], .0042, CANTO, 6, True); X.tubo3(hu_g, GX[-1], .0040, ACE, 6, True)
X.chapa(hu_g, [(357, 221), (374.5, 220.5), (370, 229), (375, 238), (371, 250), (360, 252), (352, 247), (362, 232)], tg, .004, .008, mat=CARNE, celda=3)
X.chapa(hu_g, [(352, 256), (380, 254), (420, 240), (456, 222), (458, 229), (434, 243), (408, 257), (380, 269), (358, 278)], tg, .008, .010, mat=ACE, celda=4)      # el faldón de la gola, por encima
def anilla(hueso, c, r, y, g, mat=CANTO, k=1., grupo=None): th = np.linspace(0, 2 * math.pi, 28, endpoint=False); C_ = X.punto(np.stack([c[0] + r * np.cos(th), c[1] + r * k * np.sin(th)], 1), y); return X.tubo3(hueso, C_, g, mat, 8, True, grupo)
yg = lambda *q: float(X.sobre(tg, [q])[0]); anilla(hu_g, (368.5, 238), 5.4, yg(368, 238) - .012, .0034); anilla(hu_g, (361.5, 257), 12.6, yg(362, 257) - .016, .0038, k=1.05)
for q in ((387, 230), (416, 221), (445, 213), (344, 226)): X.remache(hu_g, q, 4.6, yg(*q) - .002, CANTO)

# ------------------------------------------------------------------ TORSO: tiras de hueso rasgado sobre la carne
O.grupo = 'peto'
TIRAS = [([(355, 295), (357, 290), (372, 277), (390, 264), (405, 256), (420, 250), (430, 262), (412, 270), (404, 279), (388, 286)], .013), ([(346, 306), (370, 292), (392, 281), (412, 273), (432, 276), (446, 274), (446, 290), (453, 300), (430, 308), (406, 313), (386, 322), (368, 326), (358, 318)], .017),
         ([(356, 350), (362, 334), (368, 324), (388, 318), (410, 311), (440, 303), (452, 304), (462, 319), (456, 328), (436, 332), (418, 336), (404, 354), (384, 347), (372, 350)], .012), ([(382, 378), (390, 362), (400, 349), (424, 341), (440, 330), (456, 326), (466, 344), (458, 354), (440, 358), (424, 364), (410, 372)], .015), ([(414, 366), (426, 358), (444, 353), (462, 348), (460, 364), (452, 374), (438, 368)], .010),
         ([(318, 268), (336, 264), (346, 278), (354, 294), (338, 296), (322, 288)], .012), ([(306, 300), (312, 284), (326, 284), (338, 292), (350, 304), (344, 312), (340, 326), (326, 320), (300, 318), (302, 308)], .017), ([(298, 312), (320, 312), (336, 320), (340, 330), (342, 354), (328, 348), (314, 336)], .013), ([(304, 328), (322, 336), (332, 350), (342, 382), (326, 376), (314, 362)], .010)]
HM = borroso(BLANCO.astype(float), 1) > .42
for k, (zona, h_) in enumerate(TIRAS):
    for b_, hu_ in cp.contorno(HM, zona, 24, .55): X.chapa(del_tronco, b_, tronco_t, h_, .010, bisel=.75, mat=HUESO, celda=3.4, agujeros=[x for x in hu_ if len(x) > 3], relieve=lambda q, d: .0035 * en(PLIEGUE, q) * np.clip(d / 2, 0, 1), clase=50)
def domo(c, rx, ry, alto, hueso=del_tronco, arbol=None, mat=CARNE, giro=0.):
    th = np.linspace(0, 2 * math.pi, 22, endpoint=False); u, v = rx * np.cos(th), ry * np.sin(th); g = math.radians(giro); b_ = np.stack([c[0] + u * math.cos(g) - v * math.sin(g), c[1] + u * math.sin(g) + v * math.cos(g)], 1)
    def rel(q, d): x, y = q[:, 0] - c[0], q[:, 1] - c[1]; r2 = ((x * math.cos(g) + y * math.sin(g)) / rx)**2 + ((y * math.cos(g) - x * math.sin(g)) / ry)**2; return alto * np.sqrt(np.clip(1 - r2, 0, 1))
    return X.chapa(hueso, b_, arbol or tronco_t, .001, .012, mat=mat, celda=3, relieve=rel)
for c_, rx, ry, al, g in (((357, 326), 12, 15, .022, 0), ((375, 352), 17, 9, .016, 12), ((352, 356), 10, 20, .016, 4), ((372, 371), 16, 10, .017, -14), ((409, 380), 24, 10, .016, -16), ((430, 388), 18, 9, .014, -8), ((358, 390), 12, 14, .015, 8), ((386, 392), 18, 9, .016, -10), ((333, 392), 9, 16, .012, 0)): domo(c_, rx, ry, al, giro=g)
# por detrás, el mismo vendaje de hueso, traspuesto, y una espina de placas: propuesta propia
for k, (zona, h_) in enumerate(TIRAS):
    for b_, hu_ in cp.contorno(HM, zona, 24, .55): X.chapa(del_tronco, b_, tronco_t, h_, .010, bisel=.75, mat=HUESO, celda=3.4, agujeros=[x for x in hu_ if len(x) > 3], relieve=lambda q, d: .0035 * en(PLIEGUE, q) * np.clip(d / 2, 0, 1), reves=True, clase=50)
for k_, z_ in enumerate(np.linspace(1.150, 1.455, 9)): w_ = 11 - 4 * abs(k_ - 5) / 5; O.placa(torso, [(180 - w_, z_ + .012), (180, z_ + .004), (180 + w_, z_ + .012), (180 + w_ * .6, z_ - .014), (180, z_ - .030), (180 - w_ * .6, z_ - .014)], .012, .012, bisel=.004, celda=.008, mat=ACE, pesos='cuerpo', abomba=.010)

# ------------------------------------------------------------------ HOMBRERAS
def pinchos(lista, arbol, hueso, mat=ACE, lados=5):
    """(base, punta, radio, cuánto avanza la punta hacia la cámara)"""
    for b_, t_, r_, av in lista: y_ = float(X.sobre(arbol, [b_])[0]); X.pincho(hueso, b_, t_, r_, y_ + .010, y_ - av, mat, lados)
O.grupo = 'hombrera_l'; hl = {'upperarm_l': .62, 'clavicle_l': .38}; yl = Y('upperarm_l')
P1 = [(452, 253), (456, 238), (462, 220), (471, 204), (488, 196), (510, 196), (526, 203), (545, 209), (560, 215), (578, 221), (597, 224), (604, 238), (590, 257), (580, 272), (573, 290), (573, 306), (574, 323), (546, 314), (520, 306), (499.5, 299), (497, 288), (493, 277), (482, 268), (463, 260)]
X.bulto(hl, P1, yl + .01, .150, .105, ACE, celda=5.5, forma=.62, relieve=lambda q, d: .003 * en(PLIEGUE, q) * np.clip(d / 4, 0, 1)); tl = X.arbol('hombrera_l')
X.chapa(hl, [(452, 253), (456, 238), (462, 219), (471, 203), (483, 187), (495, 178), (507, 172), (502.5, 184), (505, 192), (510, 197), (496, 201), (484, 212), (475, 228), (471, 244), (463, 259)], lambda q: X.sobre(tl, q) - .004 - .030 * np.clip((205 - q[:, 1]) / 30, 0, 1), .010, .010, mat=ACE, celda=4, crestas=[([(456, 250), (464, 224), (476, 204), (492, 190), (506, 174)], .006, 5)])
X.tubo(hl, [(452.5, 253), (463, 260), (482, 268), (493, 277), (497, 288), (499.5, 299), (520, 306), (546, 314), (574, 323)], X.sobre(tl, [(455, 250), (466, 256), (483, 264), (496, 274), (500, 286), (503, 295), (521, 302), (546, 310), (570, 317)]) - .004, .0045, CANTO, 6, viva=True)
pinchos([((574, 248), (626, 216), 29, .02)], tl, hl, lados=9); pinchos([((527, 205), (555, 165), 18, .05), ((501, 222), (494, 198), 14, .075), ((524, 252), (524, 237), 12, .070), ((552, 240), (556, 227), 11, .060)], tl, hl); X.pincho(hl, (571, 312), (584, 317), 8, yl - .02, yl - .02, ACE, 4)
for q in ((474, 251), (516, 292), (558, 301)): X.remache(hl, q, 5.2, float(X.sobre(tl, [q])[0]) - .001, CANTO)
for b_, _u in cp.contorno(FIG, [(508, 300), (578, 318), (582, 350), (566, 344), (548, 330), (520, 322)], 40, .6): X.chapa(hl, b_, yl - .035, .0, .004, mat=ROJO, celda=4)
# por detrás, dos pinchos más y su canto
for b_, t_, r_ in (((515, 240), (505, 205), 15), ((545, 262), (560, 240), 15), ((512, 280), (508, 275), 11)): X.pincho(hl, b_, t_, r_, yl + .07, yl + .205, ACE, 5)
O.grupo = 'hombrera_r'; hr = {'upperarm_r': .62, 'clavicle_r': .38}; yr = Y('upperarm_r')
P2 = [(329, 228), (315, 236), (307, 249), (294, 254), (283, 262), (272, 277), (264, 285), (262, 300), (266, 314), (269, 326), (281, 322), (285, 309), (289, 296), (300, 287), (303, 270), (309, 256), (320, 244), (333, 233)]
P2b = [(329, 228), (315, 236), (307, 249), (294, 254), (283, 262), (272, 277), (264, 285), (262, 300), (266, 314), (269, 326), (281, 322), (292, 312), (304, 300), (316, 285), (326, 266), (334, 246), (335, 234)]
X.bulto(hr, P2b, yr + .015, .070, .110, ACE, celda=5, forma=.62); tr = X.arbol('hombrera_r'); X.chapa(hr, P2, lambda q: X.sobre(tr, q) - .030 * np.clip((q[:, 0] - 262) / 60, 0, 1), .012, .012, mat=ACE, celda=4)
tr = X.arbol('hombrera_r'); X.tubo(hr, [(332, 230), (318, 241), (308, 254), (302.5, 270), (300, 287), (289, 296), (284, 310), (280, 322)], X.sobre(tr, [(327, 232), (315, 243), (305, 255), (299, 270), (297, 285), (286, 296), (281, 310), (277, 320)]) - .004, .0055, CANTO, 6)
for b_, t_, r_ in (((284, 262), (266, 245), 13), ((269, 291), (250, 280), 13), ((273, 324), (261, 342), 7), ((298, 252), (299, 246), 4), ((265, 312), (259, 313), 3)): X.pincho(hr, b_, t_, r_, yr - .035, yr - .055, ACE, 4)
for b_, t_, r_ in (((290, 275), (270, 258), 15), ((282, 305), (262, 300), 13), ((312, 262), (308, 250), 13)): X.pincho(hr, b_, t_, r_, yr + .08, yr + .21, ACE, 5)
for q in ((294, 265), (290, 282), (276, 312)): X.remache(hr, q, 3.6, float(X.sobre(tr, [q])[0]) - .001, CANTO)
X.pincho('upperarm_r', (274, 352), (263, 372), 6, float(X.sobre(piel_t, [(280, 352)])[0]) + .02, float(X.sobre(piel_t, [(280, 352)])[0]) + .02, CARNE, 4)

# ------------------------------------------------------------------ BRAZALES
O.grupo = 'brazal_l'; bl = 'lowerarm_l'; ya = (Y('lowerarm_l') + Y('hand_l')) / 2; ybl = lambda q: np.interp(q[:, 1], [380, 520], [Y('lowerarm_l'), Y('hand_l')])
B1 = [(533, 406), (545, 393), (558, 376), (570, 362), (578, 358), (592, 362), (602, 370), (612, 385), (618, 400), (619, 440), (619, 480), (621, 515), (626, 545), (610, 538), (598, 528), (586, 507), (575, 500), (561, 496), (561, 470), (557, 452), (549, 436), (540, 427)]
X.bulto(bl, B1, ybl, .078, .070, ACE, celda=5.5, crestas=[([(577, 366), (579, 400), (581, 440), (584, 478), (586, 503)], .007, 7)], relieve=lambda q, d: .003 * en(PLIEGUE, q) * np.clip(d / 4, 0, 1)); tb = X.arbol('brazal_l')
X.chapa(bl, [(576, 358), (589, 351), (603, 342), (601, 355), (603, 371), (590, 367)], lambda q: ybl(q) - .035, .0, .016, mat=ACE, celda=4); X.chapa(bl, [(560, 497), (575, 501), (586, 508), (598, 528), (610, 538), (626, 545), (606, 540), (588, 528), (576, 519), (570, 505)], lambda q: ybl(q) - .046, .004, .014, mat=ACE, celda=3.5, crestas=[([(570, 500), (580, 517), (600, 531)], .005, 4)])
X.tubo(bl, [(533, 406), (545, 393), (558, 376), (570, 362), (578, 358)], X.sobre(tb, [(537, 406), (548, 395), (561, 379), (572, 366), (579, 362)]) - .002, .0035, CANTO, 6, viva=True); X.tubo(bl, [(561, 496), (575, 500), (586, 507), (598, 528), (610, 538), (626, 545)], X.sobre(tb, [(563, 492), (576, 496), (589, 505), (600, 522), (611, 532), (620, 536)]) - .003, .0035, CANTO, 6, viva=True)
pinchos([((605, 388), (643, 350), 16, .055), ((608, 416), (639, 402), 12.5, .050), ((612, 472), (631.5, 474), 13, .035), ((569, 408), (567, 399), 13, .040), ((578, 383), (579, 375), 9, .032), ((586, 466), (587, 458), 10, .034)], tb, bl, lados=4)
for q in ((543, 408), (602, 512), (571, 489)): X.remache(bl, q, 4, float(X.sobre(tb, [q])[0]) - .001, CANTO)
for b_, t_, r_ in (((598, 400), (606, 392), 13), ((590, 450), (596, 446), 12)): X.pincho(bl, b_, t_, r_, ya + .060, ya + .150, ACE, 4)
X.bulto(bl, [(511, 401), (519, 398), (525, 406), (534, 407), (540, 426), (533, 437), (528, 447), (520, 446), (514, 430)], Y('lowerarm_l') + .005, .036, .046, ACE, celda=4); X.bulto(bl, [(545, 507), (551, 489), (562, 494), (578, 503), (574, 514), (556, 508)], Y('hand_l'), .036, .040, ACE, celda=4)
X.bulto(bl, [(519, 424), (524, 406), (540, 402), (552, 412), (566, 440), (572, 470), (568, 500), (550, 499), (545, 480), (539, 460), (526, 446)], ybl, .034, .040, CARNE, celda=4, relieve=lambda q, d: .003 * en(PLIEGUE, q) * np.clip(d / 4, 0, 1), nombre='antebrazo')
O.grupo = 'brazal_r'; br_ = 'lowerarm_r'; ybr = lambda q: np.interp(q[:, 1], [420, 520], [Y('lowerarm_r'), Y('hand_r')])
B2 = [(222, 419), (229, 411), (241, 407), (252, 402), (249, 416), (251, 424), (256, 433), (249, 450), (243, 458), (234, 460), (229, 474), (220, 492), (214, 510), (205, 522), (191, 526), (198, 509), (211, 482), (218, 464), (217, 452), (224, 441)]
X.bulto(br_, B2, lambda q: ybr(q) - .012, .050, .060, ACE, celda=4.5, relieve=lambda q, d: .003 * en(PLIEGUE, q) * np.clip(d / 4, 0, 1)); tb2 = X.arbol('brazal_r')
for b_, t_, r_ in (((250, 408), (259, 384), 8), ((237, 412), (237, 399), 7), ((227, 428), (221, 417), 8), ((222, 452), (212, 451), 6), ((217, 470), (209, 474), 3)): y_ = float(ybr(A([b_]))[0]) - .02; X.pincho(br_, b_, t_, r_, y_, y_ - .02, ACE, 4)
X.remache(br_, (247, 437), 4.5, float(X.sobre(tb2, [(247, 437)])[0]) - .001, CANTO); X.bulto(br_, [(232, 462), (246, 458), (262, 462), (276, 478), (272, 486), (252, 500), (242, 514), (232, 522), (216, 520), (222, 498)], lambda q: ybr(q) + .010, .044, .046, CORREA, celda=5)
for b_, t_, r_ in (((235, 440), (222, 432), 12), ((225, 480), (214, 476), 11)): y_ = float(ybr(A([b_]))[0]); X.pincho(br_, b_, t_, r_, y_ + .04, y_ + .13, ACE, 4)

# ------------------------------------------------------------------ GARRAS: falanges con placas y uñas curvas, en reposo y para las dos manos
def garra():
    n0 = len(O.piezas); O.grupo = 'garra_r'; palma = uni(-dorso)
    def tramo(P0, P1, r0, r1, hueso, mat=CARNE, chato=.86, n=6, m=9, bulbo=.25):
        e = uni(P1 - P0); u = uni(dorso - e * (dorso @ e)); v = np.cross(e, u); P = []
        for t in np.linspace(-.06, 1.04, n):
            k = (r0 + (r1 - r0) * t) * (1 + bulbo * math.cos(2 * math.pi * t) * .6)
            for q in range(m): th = 2 * math.pi * q / m; P.append(P0 + (P1 - P0) * t + k * (math.cos(th) * u * chato + math.sin(th) * v))
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]; P = A(P); O.pon(P, X.derecha(P - P.mean(0), F), mat, hueso)
        # placa del dorso, con el canto de delante levantado
        P = []; 
        for t, k in ((.02, 1.10), (.5, 1.22), (.92, 1.42), (1.0, 1.0)):
            r_ = r0 + (r1 - r0) * t
            for th in np.linspace(-1.15, 1.15, 5): P.append(P0 + (P1 - P0) * t + r_ * k * (math.cos(th) * u * (1.12 if abs(th) < .1 else 1) + math.sin(th) * v))
        O.pon(A(P), [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(3) for j in range(4)] + [(i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j, i * 5 + j) for i in range(3) for j in range(4)], CARNE, hueso)
    h0, m1 = H['hand_r'], H['middle_01_r']
    for d in DEDOS:
        ns = [f'{d}_0{k}_r' for k in (1, 2, 3)]; g = .0165 if d != 'pinky' else .0135; g = .0185 if d == 'thumb' else g; J = [H[n] for n in ns] + [COLA[ns[2]]]
        for k in range(3): tramo(J[k], J[k + 1], g * (1 - .12 * k), g * (.90 - .12 * k), ns[k])
        e = uni(J[3] - J[2]); lar = .070 if d != 'thumb' else .064; ca = uni(palma - e * (palma @ e)); P, F, m = [], [], 7
        for i, t in enumerate(np.linspace(0, 1, 8)):          # la uña: un gancho que se cierra hacia la palma
            c = J[3] - e * .006 + e * lar * math.sin(t * 1.35) + ca * lar * .62 * (1 - math.cos(t * 1.5)); r_ = g * .80 * (1 - t)**.8 + .0004; ta = uni(e * math.cos(t * 1.35) + ca * math.sin(t * 1.5) * .7); u = uni(dorso - ta * (dorso @ ta)); v = np.cross(ta, u); P += [c + r_ * (math.cos(2 * math.pi * j / m) * u * 1.15 + math.sin(2 * math.pi * j / m) * v * .8) for j in range(m)]
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(7) for j in range(m)]; P = A(P); O.pon(P, X.derecha(P - P.mean(0), F), CARNE, ns[2])
        if d != 'thumb': tramo(h0 + (J[0] - h0) * .12, J[0], .019, .0175, 'hand_r', chato=.95)
    tramo(h0 + (H['thumb_01_r'] - h0) * .1, H['thumb_01_r'], .020, .019, 'hand_r'); tramo(h0 - uni(m1 - h0) * .035, h0 + (m1 - h0) * .35, .031, .036, 'hand_r', chato=.7, m=12)
    P = [h0 + (m1 - h0) * t + dorso * k + pulgar_u * w for t, w_, k in ((.10, .026, .020), (.45, .036, .032), (.92, .040, .030)) for w, k in ((-w_, k * .45), (0, k), (w_, k * .45))]; O.pon(A(P), [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(2) for j in range(2)] + [(i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j, i * 3 + j) for i in range(2) for j in range(2)], CARNE, 'hand_r'); O.espejo(n0)
pulgar_u = uni(pulgar - dorso * (pulgar @ dorso)); garra()

# ------------------------------------------------------------------ PIERNAS: rodillera, greba y escarpe. Se trazan en la izquierda, que es la que se ve, y pasan a la derecha
O.grupo = 'rodilla_l'; n0 = len(O.piezas); yk = Y('calf_l'); rod = {'calf_l': .55, 'thigh_l': .45}; muslo_t = piel_t
X.bulto(rod, [(478, 694), (492, 706), (507, 718), (519, 731), (514, 748), (523, 762), (518, 776), (511, 790), (498, 780), (482, 768), (464, 758), (449, 747), (463, 732), (470, 712)], yk + .010, .070, .020, ACE, celda=4.5, forma=.8, crestas=[([(478, 694), (491, 727), (511, 789)], .022, 13), ([(449, 747), (468, 742), (491, 727), (506, 731), (519, 731)], .012, 8)], canto=.006)
X.chapa(rod, [(480, 757), (500, 770), (511, 788), (521, 764), (526, 768), (512, 799), (496, 787), (478, 772)], yk - .030, .0, .030, mat=ACE, celda=4)
for p in ([(446, 690), (458, 676), (474, 682), (468, 700), (456, 712)], [(436, 700), (446, 692), (456, 714), (448, 720)], [(484, 684), (498, 692), (506, 708), (492, 700)]): X.chapa('thigh_l', p, piel_t, .012, .014, mat=ACE, celda=4)
O.grupo = 'greba_l'; ykf = lambda t: 0; gy = np.linspace(Y('calf_l'), Y('foot_l'), 8) + .008
X.huso('calf_l', [(464, 768), (465, 795), (470, 825), (487, 852), (503, 882), (517, 912), (527, 940), (533, 962)], [(541, 757), (556, 795), (564, 832), (563, 862), (561, 890), (561, 918), (569, 944), (579, 964)], gy, [.062, .070, .072, .066, .058, .052, .052, .058], [.060, .072, .080, .074, .060, .050, .046, .048], ACE, n=36, m=20, a=1.35, b=.82, a2=2, b2=.5, cresta=.12)
tgr = X.arbol('greba_l')
X.chapa('calf_l', [(468, 770), (492, 789), (515, 803), (522, 787), (530, 769), (541, 795), (541, 818), (536, 868), (518, 853), (496, 834), (482, 818)], tgr, .012, .014, mat=ACE, celda=4, crestas=[([(515, 803), (526, 836), (536, 868)], .010, 8), ([(468, 770), (492, 789), (515, 803), (522, 787), (530, 769)], .007, 4)])
for p in ([(482, 800), (491, 798), (497, 808), (491, 824), (484, 812)], [(531, 780), (543, 788), (549, 802), (545, 806), (534, 796)]): X.chapa('calf_l', p, tgr, .024, .014, mat=ACE, celda=3.5)
X.chapa('calf_l', [(523, 954), (529, 962), (534, 966), (541, 953), (551, 934), (566, 948), (574, 953), (582, 941), (581, 958), (592, 985), (574, 973), (556, 955), (544, 968), (534, 988), (529, 976)], lambda q: np.maximum(X.sobre(tgr, q), Y('foot_l') - .055), .014, .016, mat=ACE, celda=3.5, crestas=[([(551, 934), (556, 955)], .008, 8)])
def escarpe():
    """láminas que se montan del tobillo a la punta, sobre el pie derecho en reposo; O.espejo lo lleva al otro"""
    O.grupo = 'escarpe_r'; f, b_, pt = H['foot_r'], H['ball_r'], COLA['ball_r']; e = uni(A([*(pt - f)[:2], 0])); s_ = np.cross(e, ARRIBA); y0 = -.075; largo = float((pt - f)[:2] @ e[:2]) + .035; org = A([f[0], f[1], 0])
    an = lambda t: np.interp(t, [-.4, 0, .25, .55, .8, 1], [.034, .042, .046, .048, .033, .003]); al = lambda t: np.interp(t, [-.4, -.2, .0, .25, .5, .8, 1], [.075, .100, .118, .092, .062, .034, .012])
    cor = [-.27, .02, .20, .38, .56, .76, 1.0]
    for i in range(len(cor) - 1):
        t0, t1 = cor[i] - (.05 if i else 0), cor[i + 1]; P, n, m = [], 5, 13; hu_ = 'foot_r' if t1 < .60 else 'ball_r'
        for t in t0 + (t1 - t0) * np.linspace(0, 1, n)**(1.6 if i == 0 else 1):
            u = (t - t0) / (t1 - t0); k = 1 + .10 * (1 - u) * (i > 0) * 0 + .045 * u; ta = math.sqrt(max(.10, 1 - (1 - min(1, u * 1.9))**2)) if i == 0 else 1; w_, h_ = an(t) * k * ta, al(t) * k * (.55 + .45 * ta)
            for th in np.linspace(-1, 1, m): x_ = math.sin(th * 1.95) / math.sin(1.45) * w_ * (1 if abs(th) < .75 else 1) * .97; z_ = max(.002, h_ * (math.cos(th * 1.95) - math.cos(1.95)) / (1 - math.cos(1.95))); P.append(org + e * (t * largo + .030 * (1 - abs(th)) * u * (i < 5)) + s_ * x_ + ARRIBA * z_)
        P = A(P); N_ = len(P); P = np.r_[P, P * [1, 1, 0] + [0, 0, .001]]; F = [(a_ * m + j, a_ * m + j + 1, (a_ + 1) * m + j + 1, (a_ + 1) * m + j) for a_ in range(n - 1) for j in range(m - 1)]; F += [tuple(N_ + q for q in g_[::-1]) for g_ in F] + [(j, N_ + j, N_ + j + 1, j + 1) for j in range(m - 1)] + [((n - 1) * m + j + 1, N_ + (n - 1) * m + j + 1, N_ + (n - 1) * m + j, (n - 1) * m + j) for j in range(m - 1)]; O.pon(P, X.derecha(P - P.mean(0), F), ACE, hu_)
    for t, sg in ((-.10, 1), (-.10, -1)): B_ = org + e * t * largo + s_ * sg * .045 + ARRIBA * .100; T_ = B_ + s_ * sg * .030 + ARRIBA * .045 - e * .020; u, v = e * .018, ARRIBA * .024; P = A([B_ + u, B_ + v, B_ - u, B_ - v, T_]); O.pon(P, X.derecha(P - P.mean(0), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)]), ACE, 'foot_r')
O.espejo(n0); n1 = len(O.piezas); escarpe(); O.espejo(n1)

# ------------------------------------------------------------------ FALDÓN: paños rasgados. Cada uno sigue el contorno roto del dibujo y se devuelve al reposo con el reparto entre cadera y muslos
O.grupo = 'faldon'; O.parte = tronco_p; ycad = float(L.P['pelvis'][1]); ztal = float(X.punto((400, 440), ycad)[2])
iz_, de_ = lambda y: np.interp(y, [440, 520, 700, 850, 1010], [292, 268, 205, 172, 165]), lambda y: np.interp(y, [440, 500, 610, 700, 800, 1010], [470, 500, 545, 640, 745, 765])
def cono(q, capa=0., detras=False, onda=.013):
    """fondo del faldón en cada píxel: media elipse que se abre al bajar, con los pliegues del dibujo"""
    q = A(q); i, d = iz_(q[:, 1]), de_(q[:, 1]); xc = (i + d) / 2; u = np.clip((q[:, 0] - xc) / ((d - i) / 2 * 1.06), -1, 1); f = np.interp(q[:, 1], [430, 520, 700, 1010], [.150, .185, .250, .300]); s_ = np.sqrt(np.maximum(1 - u * u, .02)); y = ycad + .015 + np.interp(q[:, 1], [430, 1010], [0, .06]); return (y + f * s_ * .85 if detras else y - f * s_) - onda * en(PLIEGUE, q) - capa
def pesa(P):
    """cuánto sigue el paño a cada muslo"""
    r = np.zeros((len(P), len(nombres))); t = np.clip((ztal - .04 - P[:, 2]) / .75, 0, 1); k = .62 * t**.8; xm = (L.P['thigh_l'][0] + L.P['thigh_r'][0]) / 2; s_ = np.clip((P[:, 0] - xm) / .40 + .5, 0, 1); s_ = s_ * s_ * (3 - 2 * s_); r[:, nombres.index('pelvis')] = 1 - k; r[:, nombres.index('thigh_l')] = k * s_; r[:, nombres.index('thigh_r')] = k * (1 - s_); return r
_pl = np.array([CW[:, ix('thigh', 'pelvis', 'spine_01', 'calf')].sum(1) > .5]).ravel(); cadera_t = BVHTree.FromPolygons(PC.tolist(), [t for t in TC if all(_pl[i] for i in t)])
def por_delante(q, capa, onda):
    """el paño nunca queda metido en la cadera ni en el muslo"""
    return np.minimum(cono(q, capa, False, onda), X.sobre(cadera_t, q) - .016 - max(capa, 0) - onda * en(PLIEGUE, q))
def pano(zona, mat, capa=0., detras=False, mascara=FIG, celda=8., grueso=.0045, minimo=120, huecos=(), onda=.013):
    for b_, hu_ in (cp.contorno(mascara, zona, minimo, .5) if mascara is not None else [(A(zona), [])]):
        X.chapa(pesa, b_, (lambda q: cono(q, capa, detras, onda)) if detras or capa < -.05 else (lambda q: por_delante(q, capa, onda)), .0, grueso, mat=mat, celda=celda, agujeros=[x for x in [*hu_, *huecos] if len(x) > 3 and abs(np.sum(x[:, 0] * np.roll(x[:, 1], -1) - np.roll(x[:, 0], -1) * x[:, 1])) > 16], viva=True)
GR = [(300, 452), (404, 452), (400, 500), (396, 560), (388, 600), (380, 650), (372, 690), (366, 730), (358, 762), (346, 790), (337, 812), (336, 838), (339, 852), (334, 880), (325, 903), (331, 872), (322, 852), (309, 846), (300, 849), (297, 832), (290, 818), (278, 814), (266, 820), (260, 838), (246, 852), (240, 862), (246, 842), (250, 824), (247, 802), (256, 806), (268, 798), (276, 784), (272, 772), (262, 766), (250, 770), (236, 778), (208, 792), (222, 776), (233, 763), (216, 757), (196, 762), (178, 775), (196, 758), (214, 751), (240, 742), (262, 734), (280, 725), (298, 707), (308, 690), (310, 650), (308, 600), (304, 540)]
RO = [(400, 452), (440, 446), (466, 452), (486, 482), (504, 520), (518, 560), (535, 612), (560, 626), (580, 640), (610, 648), (640, 664), (648, 704), (636, 700), (600, 672), (586, 664), (592, 692), (612, 724), (640, 748), (690, 768), (728, 780), (736, 800), (736, 1012), (704, 1000), (690, 945), (600, 925), (584, 912), (572, 880), (565, 850), (552, 790), (542, 757), (529, 733), (503, 696), (480, 664), (466, 646), (462, 664), (450, 634), (438, 604), (422, 576), (410, 540), (403, 500)]
CE = [(392, 560), (402, 470), (406, 560), (412, 650), (420, 740), (432, 800), (444, 850), (458, 890), (476, 930), (490, 966), (480, 985), (464, 1015), (450, 940), (434, 890), (414, 850), (404, 800), (398, 742), (386, 716), (380, 737), (383, 690), (390, 655), (378, 642), (386, 600)]
NE = [(308, 520), (430, 520), (438, 610), (442, 700), (478, 800), (500, 850), (520, 892), (526, 915), (500, 920), (470, 880), (440, 1015), (400, 990), (386, 1000), (350, 960), (338, 948), (300, 932), (302, 890), (320, 850), (320, 700)]
IZ = [(300, 500), (305, 478), (311, 520), (307, 580), (300, 612), (296, 645), (291, 662), (287, 650), (278, 668), (268, 690), (254, 709), (262, 672), (270, 648), (280, 620), (290, 560)]
LA = [(286, 500), (292, 540), (280, 600), (266, 650), (262, 700), (270, 760), (262, 800), (256, 880), (252, 892), (240, 900), (232, 940), (206, 988), (170, 940), (160, 780), (196, 690), (232, 655), (250, 600), (262, 540)]
GD = [(548, 668), (586, 672), (622, 694), (640, 706), (642, 712), (664, 700), (700, 694), (735, 712), (736, 742), (704, 738), (682, 742), (678, 776), (650, 762), (622, 740), (590, 732), (560, 706)]
pano(NE, GRANATE, .075, True, celda=11); pano(LA, ROJO, -.030, celda=9); pano(GD, GRIS, -.030, celda=8); pano(RO, ROJO, .0, celda=9); pano(CE, ROJO, -.012, celda=8); pano(IZ, ROJO, .004, None, celda=8, mascara=None); pano(GR, GRIS, .022, mascara=None, celda=8)
CUADRO = {ROJO: ((416, 478), (466, 470), (590, 868), (716, 880)), GRIS: ((330, 500), (394, 476), (296, 760), (352, 740)), GRANATE: ((330, 760), (366, 760), (342, 915), (392, 950))}      # de dónde toma su pintura cada paño inventado
ytr = float(X.sobre(tronco_t, [(388, 436)], reves=True)[0]); ztop = float(X.punto((388, 424), ycad)[2]); xce = float(X.punto((386, 440), ycad)[0])
def trasero(g0, g1, largo, mat, capa, sem, vuelo=0., ondas=3.):
    """paño de costado o de espalda, propuesta propia: sale de debajo del cinto, cae en pliegues anchos y acaba roto. Ángulos desde el frente, hacia la izquierda del personaje"""
    r_ = np.random.default_rng(sem); n, m = 64, 44; s_ = np.linspace(0, 1, n); nd = max(5, int((g1 - g0) / 11)); pk = np.sort(np.r_[0, 1, r_.uniform(.05, .95, nd * 2 - 1)]); al = np.where(np.arange(len(pk)) % 2, r_.uniform(.88, 1., len(pk)), r_.uniform(.62, .86, len(pk))); dien = np.interp(s_, pk, al); f1, f2 = r_.uniform(0, 6, 2); P, Q = [], []; (a0, a1, b0, b1) = (np.array(x, float) for x in CUADRO[mat])
    for t in np.linspace(0, 1, m):
        for i, s in enumerate(s_):
            g = math.radians(g0 + (g1 - g0) * s + 5 * t * math.sin(f1 + s * 5)); lz = largo * dien[i] * t; k = lz / .95; a_, b_ = .172 + .25 * k**.9, (ytr - ycad) + .012 + .21 * k**.9; w_ = math.sin(s * ondas * 2 * math.pi + f1 + 1.2 * k) + .45 * math.sin(s * ondas * 4.6 * math.pi + f2 - k); on = .030 * (.12 + k) * (w_ - .35 * w_ * w_ * .5); fr = 1 if math.cos(g) < 0 else .9
            P.append([xce + math.sin(g) * (a_ + on + capa) + vuelo * k * k, ycad - math.cos(g) * (b_ * fr + on + capa) + .05 * k, ztop - lz]); u = dien[i] * t; Q.append([*((a0 * (1 - s) + a1 * s) * (1 - u) + (b0 * (1 - s) + b1 * s) * u), .93])
    P, Q = np.array(P), np.array(Q); N_ = len(P); dn = uni((P - [xce, ycad, 0]) * [1, 1, 0]); P = np.r_[P, P - dn * .005]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]; bor = [*[(i, i + 1) for i in range(n - 1)], *[(i * n + n - 1, (i + 1) * n + n - 1) for i in range(m - 1)], *[((m - 1) * n + i + 1, (m - 1) * n + i) for i in range(n - 1)], *[((i + 1) * n, i * n) for i in range(m - 1)]]; F = F + [tuple(N_ + q for q in f[::-1]) for f in F] + [(b_, a_, N_ + a_, N_ + b_) for a_, b_ in bor]
    if np.dot(np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][3]] - P[F[0][0]]), dn[0]) < 0: F = [f[::-1] for f in F]
    X.pon(P, F, mat, pesa, atributos=dict(px=np.r_[Q, Q]))
trasero(70, 290, .86, GRANATE, -.022, 1, .06, 5); trasero(58, 128, .98, ROJO, .0, 2, .16, 2.2); trasero(134, 212, .95, ROJO, .004, 3, .10, 2.6); trasero(222, 296, .93, ROJO, .0, 4, .0, 2.2); trasero(108, 168, .70, GRIS, .020, 5, .12, 1.8); trasero(186, 240, .58, GRIS, .020, 6, .04, 1.6)

# ------------------------------------------------------------------ CINTOS, calavera, cadenas y anilla
O.grupo = 'cinto'; hc = {'pelvis': .75, 'spine_01': .25}; yp = ycad + .015
def cinto(arriba, abajo, fr, tr_, mat, grueso, n0_=11, abre=.006):
    """banda alrededor de la cintura: el frente sigue la línea del dibujo y por detrás se cierra"""
    def lazo(p):
        p = A(p); x = np.linspace(p[0, 0], p[-1, 0], n0_); y = np.interp(x, p[:, 0], p[:, 1]); u = np.linspace(-1, 1, n0_); s_ = np.sqrt(np.maximum(1 - u * u, 0)); f = [(a_, b_, yp - fr * c_) for a_, b_, c_ in zip(x, y, s_)]; u2 = np.linspace(1, -1, n0_)[1:-1]; xm, am = (x[0] + x[-1]) / 2, (x[-1] - x[0]) / 2; yb = np.interp(xm + u2 * am, [x[0], x[-1]], [y[0], y[-1]]); return f + [(xm + v * am, w - 6 * math.sqrt(1 - v * v), yp + tr_ * math.sqrt(1 - v * v)) for v, w in zip(u2, yb)]
    return X.aro(hc, lazo(arriba), lazo(abajo), grueso, mat, n=100, m=7, abre=abre)
_, c1 = cinto([(300, 412), (330, 414), (365, 414), (390, 403), (415, 394), (440, 394), (464, 403)], [(300, 432), (330, 436), (365, 436), (390, 429), (415, 421), (440, 420), (461, 421)], .165, ytr - yp + .030, ACE, .010); X.tubo3(hc, c1[0], .0040, CANTO, 6, True); X.tubo3(hc, c1[-1], .0038, ACE, 6, True)
_, c2 = cinto([(298, 432), (365, 436), (395, 431), (430, 429), (463, 436)], [(296, 450), (365, 453), (392, 452), (430, 446), (471, 453)], .158, ytr - yp + .024, CORREA, .008); tci = X.arbol('cinto'); yq = lambda *q: float(X.sobre(tci, [q])[0])
tfa = X.arbol('faldon'); yf = lambda q: np.minimum(X.sobre(tci, q), por_delante(q, 0, 0))
X.chapa(hc, [(396, 428), (402, 424), (420, 424), (428, 436), (437, 455), (462, 470), (495, 484), (503, 512), (497, 526), (470, 508), (440, 492), (424, 476), (412, 456)], yf, .016, .010, mat=ACE, celda=5, canto=CANTO)
X.chapa(hc, [(297, 404), (310, 408), (322, 412), (318, 432), (309, 430), (300, 431), (304, 420)], yf, .018, .012, mat=ACE, celda=4); X.chapa(hc, [(306, 440), (299, 470), (291, 498), (269, 525), (261, 532), (270, 500), (283, 470), (295, 446)], yf, .016, .008, mat=CORREA, celda=5)
for q in ((389, 414), (412, 410), (433, 412), (347, 420), (410, 434), (417, 447), (427, 461), (308, 420), (450, 480)): X.remache(hc, q, 3.8, float(yf(A([q]))[0]) - .018, CANTO)
# calavera: bóveda hinchada con cuencas, nariz y pómulos hundidos o salidos; los dientes, sueltos
CAL = [(340, 397.5), (330, 402), (322, 412), (319.5, 423), (319, 434), (317, 441), (323, 445), (328, 450), (332, 460), (337, 463), (344, 461), (347, 452), (350, 446), (358, 441), (366, 435), (363, 425), (360, 412), (352, 402)]
def hondo(q, d):
    e_ = lambda c, rx, ry, g=0.: ((((q[:, 0] - c[0]) * math.cos(g) + (q[:, 1] - c[1]) * math.sin(g)) / rx)**2 + (((q[:, 1] - c[1]) * math.cos(g) - (q[:, 0] - c[0]) * math.sin(g)) / ry)**2); z = lambda r: np.clip((1.15 - r) / .45, 0, 1)
    return -.034 * np.maximum(z(e_((324.5, 433), 6.0, 6.0)), z(e_((350, 432), 8.4, 7.2, -.2))) - .022 * z(e_((336, 443), 3.4, 5.2)) + .007 * np.exp(-((q[:, 1] - 424 - .1 * abs(q[:, 0] - 337)) / 3.)**2) + .008 * np.exp(-e_((359, 439), 6, 4)) - .012 * z(e_((349, 453), 4, 5))
ysk = yq(345, 430); O.grupo = 'calavera'; X.bulto(hc, CAL, ysk - .010, .062, .012, HUESO, celda=2.6, relieve=hondo); tk = X.arbol('calavera')
for x_, y_, l_ in ((330.5, 455, 6), (334, 457, 8), (337.8, 458, 8), (341.6, 457, 8), (345.2, 455, 7), (348.2, 452, 6)): X.pincho(hc, (x_, y_ - 3), (x_ + .3, y_ + l_), 2.3, ysk - .052, ysk - .050, HUESO, 5, hunde=.004)
X.tubo(hc, [(363, 437), (361, 448), (361.5, 459), (355, 467), (346, 472)], [ysk - .012, ysk - .018, ysk - .026, ysk - .034, ysk - .040], [.004, .0058, .0066, .0060, .003], HUESO, 7)
X.chapa(hc, [(322, 452), (329, 463), (337, 470), (350, 468), (361, 457), (363, 466), (352, 478), (337.5, 488), (327, 474)], ysk - .012, .0, .018, mat=ACE, celda=4, crestas=[([(337, 470), (337.5, 488)], .012, 10)])
O.grupo = 'cadenas'; hp_ = {'pelvis': 1.}
yk_ = lambda *q: float(min(por_delante(A([q]), .022, 0)[0], yq(*q) if q[1] < 455 else 9)); hk = lambda pts, s_=.016: (pts, [yk_(*q) - s_ for q in pts])
for pts, l_, r_ in (([(312, 446), (315, 462), (320, 476), (334, 492)], .036, .0036), ([(371, 442), (375, 456), (366, 474), (342, 491)], .036, .0036), ([(430, 487), (444, 503), (458, 522), (470, 534), (485, 541)], .052, .0050), ([(460, 432), (470, 420), (477, 419), (473, 434), (485, 446), (489, 459), (478, 461), (469, 454), (463, 444)], .036, .0036), ([(300, 498), (294, 520), (288, 540), (282, 560)], .036, .0034)): X.cadena(hp_, *hk(pts), l_, r_, CANTO)
ya_ = yk_(337, 512) - .020; anilla(hp_, (337, 513), 18.4, ya_, .0070); anilla(hp_, (337, 493), 5, ya_ - .004, .0045); X.pincho(hp_, (335.5, 535), (336, 571), 5, ya_, ya_, CANTO, 4)
X.chapa(hp_, [(480, 539), (500, 537), (511, 545), (514, 565), (502, 562), (488, 556)], lambda q: por_delante(q, .0, 0), .018, .012, mat=CORREA, celda=4)

# ------------------------------------------------------------------ MARTILLO
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p; X.K = K
G = (H['middle_01_r'] + H['hand_r']) / 2; G = L.lleva(L.R, L.P, 'hand_r', G); G = X.punto((214, 557), G[1] - .012); T0 = X.punto((104, 612), G[1] - .118); z_k = uni(T0 - G); LK = float(np.linalg.norm(T0 - G)); y_k = uni(-ARRIBA + z_k * (ARRIBA @ z_k)); x_k = np.cross(y_k, z_k); X.marco = (np.stack([x_k, y_k, z_k]), G)      # filas: ejes del arma en el mundo; el filo (-Y) mira hacia arriba y Z va a la cabeza
yf0 = G[1] - .165; esq = {'f': ((77, 543), (111, 720), 0.), 'd': ((148, 526), (177, 700), .080), 'i': ((40, 543), (70, 718), .145), 'a': ((112, 523), (137, 699), .225)}
def bloque_maza():
    import bmesh
    b = bmesh.new(); v = {}
    for k, (u, d, y_) in esq.items(): v[k, 0] = b.verts.new(X.punto(u, yf0 + y_)); v[k, 1] = b.verts.new(X.punto(d, yf0 + y_ + .035))
    o_ = 'fdai'; b.faces.new([v[k, 0] for k in o_]); b.faces.new([v[k, 1] for k in o_[::-1]]); [b.faces.new([v[p, 0], v[p, 1], v[q, 1], v[q, 0]]) for p, q in zip(o_, o_[1:] + o_[0])]; bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.bevel(b, geom=list(b.edges), offset=.0065, segments=1, affect='EDGES'); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .03], cuts=5, use_grid_fill=True); b.normal_update()
    for w in b.verts: w.co += w.normal * (.0035 * noise.noise(w.co * 26) - .0045 * max(0, noise.noise(w.co * 11 + Vector((3, 1, 7))) - .32) * 3)
    b.verts.index_update(); P, F = A([w.co[:] for w in b.verts]), [tuple(w.index for w in f.verts) for f in b.faces]; b.free(); return P, F
X.pon(*bloque_maza(), ACERO, 'arma', nombre='maza'); tm = X.arbol('maza'); ym = lambda *q: float(X.sobre(tm, [q])[0])
cara = lambda k0, k1: uni(np.cross(X.punto(esq[k1][0], yf0 + esq[k1][2]) - X.punto(esq[k0][0], yf0 + esq[k0][2]), X.punto(esq[k0][1], yf0 + esq[k0][2] + .035) - X.punto(esq[k0][0], yf0 + esq[k0][2]))); nd, ni_ = cara('f', 'd'), cara('f', 'i'); cen = X.punto((108, 621), yf0 + .13); nd, ni_ = (n_ * np.sign(n_ @ (L.ojo - cen)) for n_ in (nd, ni_)); lb = uni(X.punto((111, 720), yf0 + .035) - X.punto((77, 543), yf0))
def boca(c, n_):
    """la boca del horno: aro grueso, fondo encendido"""
    u = lb; v = np.cross(n_, u); th = np.linspace(0, 2 * math.pi, 40, endpoint=False); cir = lambda r, h: c + n_ * h + r * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v); pr = [(.066, -.004), (.064, .009), (.052, .012), (.046, .004), (.044, -.0)]; P = np.concatenate([cir(*p) for p in pr]); m = 40; F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(4) for j in range(m)]; F = F if np.dot(np.cross(P[1] - P[0], P[m] - P[0]), P[0] - c) > 0 else [f[::-1] for f in F]; X.pon(P, F, ACERO, 'arma', nombre='boca'); D = cir(.046, .0015); X.pon(np.r_[D, [c + n_ * .010]], [((j + 1) % m, j, m) if np.dot(np.cross(D[j] - D[(j + 1) % m], c + n_ * .01 - D[(j + 1) % m]), n_) > 0 else (j, (j + 1) % m, m) for j in range(m)], HOJA, 'arma', nombre='boca')
ch = X.punto((119, 581), ym(119, 581)); boca(ch, nd); gi = lambda p: cen + 2 * ((p - cen) @ lb) * lb - (p - cen); gn = lambda n_: 2 * (n_ @ lb) * lb - n_; boca(gi(ch), gn(nd))
def cono3(c, n_, largo, r, lados=11, inc=0.):
    u = lb; v = np.cross(n_, u); th = np.arange(lados) * 2 * math.pi / lados; ti = c + uni(n_ + lb * inc) * largo; an2 = lambda r_, h: c + n_ * h + r_ * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v); P = np.r_[an2(r * 1.12, -.01), an2(r * 1.10, .006), an2(r, .009), [ti]]; k = lados; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(2) for j in range(k)] + [(2 * k + j, 2 * k + (j + 1) % k, 3 * k) for j in range(k)]; P, F = X.suelta(P, F); X.pon(P, X.derecha(P - P.mean(0), F), ACERO, 'arma')
def cono_px(b_, t_, r, dy, lados=11): y_ = ym(*b_); X.pincho('arma', b_, t_, r, y_ + .012, y_ + dy, ACERO, lados, giro=.2)
cono_px((74, 655), (9, 677), 22, -.075); cono_px((150, 655), (207, 660), 21, -.10); p_i, p_d = X.punto((74, 655), ym(74, 655)), X.punto((150, 655), ym(150, 655)); cono3(gi(p_d), gn(nd), .150, .046); cono3(gi(p_i), gn(ni_), .060, .046)
for b_, t_, r, dy in (((64, 534), (53, 507), 10, .02), ((47, 577), (14, 575), 11, .0), ((143, 527), (151, 507), 11, .0), ((92, 716), (91, 741), 9, .0), ((142, 706), (144, 737), 9, .0)): cono_px(b_, t_, r, dy, 5)
# mango con su vendaje, cuello de espinas y contera. Sigue por detrás del cuerpo
E1 = G - z_k * .50; E0 = G + z_k * (LK - .085); X.tubo3('arma', [E1 + (E0 - E1) * t for t in np.linspace(0, 1, 12)], .0165, CORREA, 12)
for t in np.linspace(0, 1, 66):
    if .02 < t < .97: c = E1 + (E0 - E1) * t; u = uni(np.cross(z_k, [0, 0, 1.])); v = np.cross(z_k, u); th = np.linspace(0, 2 * math.pi, 14, endpoint=False); X.tubo3('arma', c + .0165 * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v) + z_k * (np.cos(th) * .004)[:, None], .0042, CORREA, 5, True)
for t, r in ((0., .026), (.93, .030), (.985, .036)): c = E1 + (E0 - E1) * t; u = uni(np.cross(z_k, [0, 0, 1.])); v = np.cross(z_k, u); th = np.linspace(0, 2 * math.pi, 18, endpoint=False); X.tubo3('arma', c + r * .7 * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v), r * .42, ACERO, 7, True)
yy = G[1] - .02
for b_, t_, r, dy in (((158, 566), (170, 533), 8, -.02), ((166, 574), (174, 556), 7, -.03), ((166, 583), (176, 607), 8, .0), ((172, 580), (190, 603), 7, .0)): X.pincho('arma', b_, t_, r, yy, yy + dy, ACERO, 4, curvo=.3)
X.pincho('arma', (195, 566), (195, 566.1), 1, yy, yy, ACERO, 4); T_ = E1 - z_k * .06; X.tubo3('arma', [E1, E1 - z_k * .025, T_], [.024, .018, .001], ACERO, 8)
# el fuego: la llama del dibujo, con cuerpo
FU = borroso(((IM[..., 0] > 238) & (LUZ > 158) & ((IM[..., 1] - IM[..., 2] > 47) | (LUZ > 234))).astype(float), 1) > .5; O_ = O.grupo
for zona, y_, al, mi in (([(78, 340), (170, 340), (172, 470), (200, 470), (200, 560), (160, 560), (147, 528), (100, 532), (60, 530), (80, 440)], yf0 + .13, .075, 90),):
    for b_, hu_ in cp.contorno(FU, zona, mi, .7): X.bulto('arma', b_, y_, al * .42, al * .42, HOJA, celda=5, forma=.8, canto=.002, nombre='llama')
_k = lambda P: (P - G) @ X.marco[0].T; K.recta = dict(lamina=L, imagen=os.path.join(LAM, 'verdugo_martillo.png'), ventana=(0, 330, 280, 750), desde=-.09, cabeza=(_k(cen), lb @ X.marco[0].T, .13))
ma = np.eye(4); ma[:3, :3] = np.stack([x_k, y_k, z_k], 1); ma[:3, 3] = G; K.recta['matriz'] = ma
_r = os.path.join(LAM, 'verdugo.json'); _d = json.load(open(_r)); _m = [[round(float(v), 5) for v in f] for f in ma]
if _d.get('arma_matriz') != _m: _d['arma_matriz'] = _m; _f = open(_r, 'w'); json.dump(_d, _f, indent=1); _f.close()
