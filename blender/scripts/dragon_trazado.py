"""Reparte por La Senda del Dragón lo que se construye, lo que crece y lo que se vive: explanadas de combate, sellos, descansos, corrientes de aire y amuletos."""
import math
import numpy as np
from mundo_base import *
from mundo_trazado import Trazado, gira
from dragon_relieve import CAPITULOS, COMBATES, CUMBRE, EXPLANADAS, GRADAS, ISLAS, LAGOS, LUGARES, RIOS, VANOS, rumbo
S1 = rumbo(0, 1)                                          # mirando a la cámara


class Senda(Trazado):
    def __init__(self, m, piezas):
        super().__init__(m, piezas); self.plantas = []; self.campo = np.zeros((N, N), bool); self.plaza_ = np.full((N, N), 1e3, np.float32); self.extra = dict(descansos=[], sellos=[], vientos=[], amuletos=[], hitos=[], vapores=[], lugares=[]); r = m['ruta']; self.R = np.column_stack([r['e'], r['s'], r['y'], r['cap']]); self.aire = r['aire']; self.azar = np.random.default_rng(88)

    def tramo(self, e, s):
        i = int(np.argmin(np.hypot(self.R[:, 0] - e, self.R[:, 1] - s))); a, b = self.R[max(0, i - 2)], self.R[min(len(self.R) - 1, i + 2)]; t = (b - a)[:2]; return i, t / np.linalg.norm(t)
    def junto(self, e, s, fuera, avance=0):
        """un punto a `fuera` metros de la senda; positivo, hacia el fondo de la pantalla"""
        i, t = self.tramo(e, s); n = np.array([t[1], -t[0]]); n = n if n[1] < 0 else -n; q = self.R[i, :2] + n * fuera + t * avance; return float(q[0]), float(q[1])

    # ------------------------------------------------------------------ paso a paso
    def obra(self):
        P = self.pon; R = self.R
        # puentes
        P('espada_coloso', 208, 820, rumbo(1, 0), 54); P('puno_coloso', 318, 806, rumbo(1, -.10), 55.4); self.ocupa((296, 342, 796, 814), False)
        for k in ('colgante_1', 'colgante_2'): (a, b) = VANOS[k]; l = math.dist(a, b); y = self.R[self.tramo(*a)[0], 2]; P('puente_colgante', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, rumbo(b[0] - a[0], b[1] - a[1]), y, z=l / 88)
        a, b = VANOS['piedra']; P('puente_cielo', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, rumbo(b[0] - a[0], b[1] - a[1]), 209, z=math.dist(a, b) / 104.8)
        a, b = VANOS['roto']; l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); ya, yb = R[self.tramo(*a)[0], 2], R[self.tramo(*b)[0], 2]
        P('puente_roto', a[0] + u[0] * 15, a[1] + u[1] * 15, rumbo(*u), ya); P('puente_roto', b[0] - u[0] * 15, b[1] - u[1] * 15, rumbo(-u[0], -u[1]), yb); w = lambda p, d, y: [p[0] + u[0] * d, p[1] + u[1] * d, y]; self.extra['vientos'] += [dict(de=w(a, 22, ya + .66), a=w(b, -19, yb + .6), alto=13), dict(de=w(b, -22, yb + .66), a=w(a, 19, ya + .6), alto=13)]
        for (e, s, r_) in ((-457, 944, 40),): i, t = self.tramo(e, s); P('puente_rojo_40', e, s, rumbo(*t), R[i, 2] - .1)
        self.gradas(); self.fila_torii()
        # playa
        P('torii_mar', -1560, 1470, rumbo(.25, -1), 0, x=1.15, a=1.15, z=1.15); P('nao', -1330, 1382, rumbo(1, .35), 1.4, hunde=.6); P('costillar', -1355, 1318, rumbo(*self.tramo(-1355, 1318)[1]), 3.4)
        for e, s, g, k in ((-1160, 1330, .2, 1), (-1132, 1318, -.3, 3), (-1096, 1252, .4, 5), (-1176, 1216, 0, 2), (-1140, 1190, .3, 1)): self.casa_(k, e, s, S1 + g)
        for e, s, g in ((-1290, 1362, .4), (-1190, 1366, 2.2), (-1440, 1350, 1.2)): P('barca', e, s, g)
        for e, s in ((-1200, 1290), (-1186, 1294), (-1150, 1292)): P('redes', e, s, self.azar.random())
        for k in range(5): P('muelle_madera', -1186 - 2 * k, 1372 + 8 * k, rumbo(-.25, 1), .9)
        # cerezos: aldea del molino, arrozales
        for e, s, g, k in ((-690, 1160, .1, 2), (-664, 1130, -.2, 4), (-640, 1094, .3, 1), (-560, 1004, 0, 5), (-868, 1052, .2, 3), (-600, 936, -.2, 2), (-575, 912, .3, 1)): self.casa_(k, e, s, S1 + g)
        for e, s, g in ((-478, 910, rumbo(1, .3)), (-446, 984, rumbo(-1, -.2))): self.allana(e, s, 9, 8, g, self.alto(e, s)); P('molino', e, s, g); self.ocupa((e - 6, e + 6, s - 6, s + 6))
        for t in np.linspace(.06, .94, 11): i = int(np.interp(1 + t, R[:, 3], np.arange(len(R)))); q = R[i]; e, s = self.junto(q[0], q[1], 7 if i % 2 else -7); self.libre(e, s, 3) and P('farol_piedra', e, s, 0)
        self.sello('Cerezo Milenario', -738, 884, 'cerezo'); self.arbol('milenario', -752, 858, 1.05); [self.arbol('cerezo', -738 + math.sin(a) * 36, 884 + math.cos(a) * 34, 1.1) for a in np.arange(.9, 5.6, .52)]
        # coloso
        P('coloso', 316, 742, rumbo(-.35, 1), 52); self.allana(316, 742, 46, 66, rumbo(-.35, 1), 53, 16); self.ocupa((284, 350, 704, 786), False); self.sello('Palma del Coloso', 452, 756, 'coloso')
        for e, s, g in ((40, 776, .3), (66, 846, 2), (400, 840, 1), (402, 900, 2.2), (100, 786, 0)): P('monolito', e, s, g, hunde=1.2, a=.55 + .3 * self.azar.random())
        for e, s in ((-60, 846), (40, 850), (100, 850), (372, 806), (480, 890), (420, 800), (-90, 790)): P('pilar_roto', e, s, e); P('cascotes', e + 4, s - 3, s)
        P('pagoda_alta', -110, 772, S1 + .2); self.allana(-110, 772, 14, 14, S1 + .2, self.alto(-110, 772)); self.ocupa((-120, -100, 762, 782), False)
        # bosque de los kami
        self.arbol('madre', 902, 604, 1.0); self.ocupa((888, 918, 592, 618), False); self.sello('Árbol Madre', 896, 640, 'kami')
        for q in range(9): i = int(np.interp(3.10 + q * .09, R[:, 3], np.arange(len(R)))); e, s = self.junto(R[i, 0], R[i, 1], 6.5 * (1 if q % 2 else -1)); self.libre(e, s, 3) and P('farol_piedra', e, s, 0)
        P('salon_menor', 706, 700, S1 + .3); self.allana(706, 700, 16, 16, S1 + .3, self.alto(706, 700)); self.ocupa((694, 718, 688, 712), False); i, t = self.tramo(690, 866); P('torii_grande', 690, 866, rumbo(*t), R[i, 2]); i, t = self.tramo(590, 562); P('torii_grande', 590, 562, rumbo(*t), R[i, 2])
        # garganta
        for e, s in ((340, 402), (110, 360), (-150, 334), (-330, 246), (-400, 160)): q = self.junto(e, s, 5.6); P('mastil', *q, S1)
        for e, s in ((300, 396), (-120, 330), (-300, 270), (-424, 60)): i, t = self.tramo(e, s); P('banderines', *self.junto(e, s, 1), rumbo(*t), R[i, 2])
        self.sello('Repisa del Trueno', -572, 346, 'trueno')
        for e, s, y, n in ISLAS: P(n, e, s, 1.2 + e, y); 
        v = lambda a, b, alto: self.extra['vientos'].append(dict(de=list(a), a=list(b), alto=alto)); i1, i2 = ISLAS[1], ISLAS[0]; v((-164, 331, self.alto(-164, 331)), (i2[0] + 3, i2[1] - 5, i2[2] + .3), 24); v((i2[0] + 7, i2[1] + 4, i2[2] + .3), (i1[0] - 3, i1[1] + 1, i1[2] + .3), 20); v((i1[0] + 3, i1[1] - 4, i1[2] + .3), (-104, 332, self.alto(-104, 332)), 12)
        # torii, cresta y cumbre
        P('pagoda_alta', -34, -166, S1 - .2); self.allana(-34, -166, 13, 13, S1 - .2, self.alto(-34, -166)); self.ocupa((-44, -24, -176, -156), False)
        for e, s in ((-400, -40), (-350, -112), (232, -434), (330, -490), (520, -636), (700, -816), (886, -998)): i, t = self.tramo(e, s); [P('mastil', *self.junto(e, s, q), S1) for q in (5.6,)]
        ce, cs, cy = CUMBRE; P('templo_dragon', ce + 4, cs - 40, S1, cy); self.ocupa((ce - 26, ce + 34, cs - 62, cs - 20), False); P('puerta_dragon', 1000, -1110, rumbo(1, -1), 214); self.extra['puerta'] = [1000, -1110, 214, rumbo(1, -1)]
        for e, s, g in ((ce - 38, cs - 20, .9), (ce + 40, cs + 4, -1.1), (ce - 30, cs + 33, 2.2), (ce + 24, cs + 40, 3.6)): P('nio', e, s, S1 + g * 0 + math.atan2(0, 1), cy, x=1.0)
        for s_ in (-1, 1): P('nio', 1000 + s_ * 13 - 7, -1110 + s_ * 13 + 7, rumbo(-1, 1), 214)
        for k in range(16):
            a = k / 16 * 6.283; e, s = ce + math.sin(a) * 23.5, cs + math.cos(a) * 23.5
            if math.cos(a) > .3 and math.sin(a) < -.25: continue
            P('farol_piedra' if k % 2 else 'mastil', e, s, S1, cy)
        self.losa = np.minimum(self.losa, np.hypot(E - ce, S - cs) - 47)

    def casa_(self, k, e, s, t):
        self.allana(e, s, 12, 10, t, self.alto(e, s)); self.pon(f'casa_{k}', e, s, t); self.ocupa((e - 7, e + 7, s - 7, s + 7)); q = gira(t, 6.5, 5); self.libre(e + q[0], s + q[1], .5) and self.pon('carro' if k % 2 else 'pozo', e + q[0], s + q[1], t)
    def libre(self, e, s, r=1.): return float(en(self.m['camino'], e, s)) > min(r, 2) and float(en(self.m['agua'], e, s)) > 2 and not self.choca((e - 1, e + 1, s - 1, s + 1)) and all(math.hypot(e - b[1], s - b[2]) > b[3] - 1 for b in COMBATES)

    def gradas(self):
        for k, ((ae, as_, ay), (be, bs, by)) in enumerate(GRADAS): l = math.dist((ae, as_), (be, bs)); self.pon(f'gradas_{k + 1}', (ae + be) / 2, (as_ + bs) / 2, rumbo(be - ae, bs - as_), ay, z=l / (54, 138.8)[k])
    def fila_torii(self):
        R = self.R; d = self.m['ruta']['d']; i0, i1 = (self.tramo(e, s)[0] for e, s in ((-226, -188), (164, -398))); x = d[i0]
        while x < d[i1]:
            i = int(np.searchsorted(d, x)); e, s, y = R[i, :3]; x += 5.2
            if any(math.hypot(e - b[1], s - b[2]) < b[3] + 2 for b in COMBATES): continue
            t = self.tramo(e, s)[1]; self.pon('torii_senda', e, s, rumbo(*t), y)
        for e, s in ((-1040, 1160), (-900, 1086), (-130, 826), (404, 878), (300, -470), (712, -826)): i, t = self.tramo(e, s); self.pon('torii_senda', e, s, rumbo(*t), R[i, 2])

    # ------------------------------------------------------------------ explanadas de combate
    def explanadas(self):
        P = self.pon; r = self.azar
        for k, (n, e, s, q, y, rivales) in enumerate(COMBATES):
            self.batallas.append((n, e, s, q, rivales, y)); d = np.hypot(E - e, S - s) - q + 2.2 + fbm(15, 843 + k, 3) * 1.1; self.plaza_ = np.minimum(self.plaza_, d)
            if k not in (0, 1, 3): self.losa = np.minimum(self.losa, d)
            m = 20                                                  # el marco: en pie al fondo y a los lados, bajo hacia la cámara
            for j in range(m):
                a = (j + .5) / m * 6.2832; pe, ps = e + math.sin(a) * (q + 1.4), s + math.cos(a) * (q + 1.4)
                if float(en(self.m['camino'] * 0 + self.via, pe, ps)) < 3.2 or abs(self.alto(pe, ps) - y) > 2.5: continue
                frente = math.cos(a) > .2; t = S1 if not frente else rumbo(-math.sin(a), -math.cos(a)); h = self.alto(pe, ps); g = lambda n_, **o: P(n_, pe, ps, o.pop('t', t), h, **o)
                if frente: g('farol_piedra') if j % 3 == 0 else g(['roca_1', 'roca_2'][j % 2], t=r.random() * 6, a=.6, x=.8, z=.8); continue
                if k == 0: g('mastil') if j % 3 == 0 else g('empalizada', t=rumbo(-math.sin(a), -math.cos(a))) if j % 3 == 1 else g('redes')
                elif k == 1: self.arbol('cerezo', pe + math.sin(a) * 3, ps + math.cos(a) * 3, 1.05) if j % 2 else g('farol_piedra')
                elif k == 2: g('monolito', a=.5 + .35 * r.random(), hunde=.6, x=.8, z=.8, t=r.random() * 6) if j % 2 else g('mastil')
                elif k == 3: g('farol_piedra') if j % 2 else self.arbol('viejo', pe + math.sin(a) * 6, ps + math.cos(a) * 6, .9)
                elif k == 4: g('mastil') if j % 2 else g('roca_3', t=r.random() * 6)
                elif k == 5: g('farol_piedra') if j % 2 else self.arbol('arce', pe + math.sin(a) * 3.4, ps + math.cos(a) * 3.4, 1.15)
                else: g('mastil') if j % 2 else g('farol_piedra')
            if k in (2, 6): [P('nio', e + x * (q + 7), s - 9, S1, y - .3) for x in (-1, 1)] if k == 2 else [P('nio', e + x * 12, s - q - 6, S1, self.alto(e + x * 12, s - q - 6)) for x in (-1, 1) if abs(self.alto(e + x * 12, s - q - 6) - y) < 6]
            if k == 4: P('monolito', e - 6, s - q - 4, 1, hunde=1); P('monolito', e + 8, s - q - 5, 2, hunde=2)
        menores = [('Paso de los Arrozales', -908, 944, 9, ['recluta', 'recluta'], 20), ('Vado del Ryūgawa', -540, 960, 11, ['recluta', 'veterano'], None), ('Guarda de la Espada', 330, 836, 12, ['veterano', 'recluta'], 55), ('Sombra de los Cedros', 590, 562, 11, ['veterano', 'recluta'], None), ('Fuente Escondida', 650, 490, 8, ['recluta', 'recluta'], 86.6), ('Cornisa del Viento', 100, 356, 9, ['recluta', 'veterano'], None), ('Umbral de los Torii', -380, -92, 11, ['veterano', 'recluta'], 152), ('Mirador de los Arces', -18, -122, 10, ['veterano'], 169), ('Primera Nieve', 300, -470, 10, ['recluta', 'recluta', 'veterano'], None), ('Isla del Vacío', ISLAS[0][0], ISLAS[0][1], 9, ['veterano'], ISLAS[0][2] + .3)]
        self.batallas += menores

    def sello(self, nombre, e, s, clase):
        y = self.alto(e, s); q = next((r for a, b, r, _ in EXPLANADAS if math.hypot(a - e, b - s) < 9), 12); self.pon('sello', e, s - 7, S1, y); self.extra['sellos'].append([nombre, e, s - 7, y]); self.batallas.append((nombre, e, s + 2, max(11, q - 1), {'cerezo': ['veterano', 'veterano'], 'coloso': ['campeon'], 'kami': ['veterano', 'veterano', 'recluta'], 'trueno': ['campeon', 'recluta']}[clase], y)); self.losa = np.minimum(self.losa, np.hypot(E - e, S - s + 7) - 7 + fbm(12, 861, 3) * 2)
        for a in (-1, 1): self.pon('farol_piedra', e + a * 6, s - 3, S1, y); self.pon('mastil', e + a * 8.5, s - 9, S1, self.alto(e + a * 8.5, s - 9))

    def aventura(self):
        for n, e, s, f in (('Orilla del Alba', -1480, 1300, 5.2), ('Cala de los Pescadores', -1070, 1196, 5.4), ('Ladera de los Cerezos', -640, 1058, 5.6), ('Molino del Ryūgawa', -340, 942, 5.6), ('Ofrenda del Coloso', 104, 822, 5.6), ('Linde de los Kami', 520, 918, 5.6), ('Raíces Hondas', 520, 520, 5.4), ('Refugio del Viento', 60, 341, 4.8), ('Paso del Trueno', -400, 165, 4.8), ('Pie de los Mil Torii', -330, -130, 5.6), ('Linde de la Nieve', 230, -432, 5.4), ('Puente del Cielo', 726, -840, 5.0), ('Puerta del Dragón', 966, -1076, 6)):
            pe, ps = self.junto(e, s, f); i, t = self.tramo(e, s); y = float(self.R[i, 2]); self.allana(pe, ps, 4, 3.6, S1, y, 3); self.pon('descanso', pe, ps, S1, y); q = self.R[i]; self.extra['descansos'].append([n, float(q[0]), float(q[1]), y]); self.ocupa((pe - 3, pe + 3, ps - 3, ps + 3), False)
        for e, s, y in ((-1500, 1476, None), (-936, 1010, None), (440, 734, None), (872, 652, None), (648, 484, None), (ISLAS[1][0] + 1, ISLAS[1][1] + 3, ISLAS[1][2] + .3), (-18, -128, None), (-560, 340, None), (-1172, 1404, 1.2)): self.extra['amuletos'].append([e, s, self.alto(e, s) if y is None else y])
        r = self.azar; m = self.m
        for k in range(46): i = int(r.integers(380, 460)); e, s = -470 + r.normal() * 90, 950 + r.normal() * 90
        c = curva([p[:2] for p in RIOS['Ryūgawa'][8:14]], 7.)
        for q in c: e, s = q + r.normal(size=2) * 3.0; w = float(en(m['nivel'], e, s)); w > self.alto(e, s) + .4 and self.pon('farolillo', e, s, r.random() * 3, w - .03)

    # ------------------------------------------------------------------ los caminos apartados y sus lugares
    def en_via(self, nombre, e, s):
        """el punto de un camino más próximo a (e, s) y hacia dónde va"""
        q = self.m['lineas'][nombre]['puntos']; i = int(np.argmin(np.hypot(q[:, 0] - e, q[:, 1] - s))); t = (q[min(len(q) - 1, i + 2)] - q[max(0, i - 2)])[:2]; return q[i], t / np.linalg.norm(t)
    def ladera(self, nombre, e, s, fuera, avance=0):
        """como `junto`, para un camino apartado; positivo, hacia el fondo de la pantalla"""
        q, t = self.en_via(nombre, e, s); n = np.array([t[1], -t[0]]); n = n if n[1] < 0 or abs(n[1]) < 1e-6 and n[0] > 0 else -n; w = q[:2] + n * fuera + t * avance; return float(w[0]), float(w[1])
    def hilera(self, nombre, a, b, cada, lados, haz):
        """llama a haz(e, s, lado, k, dirección) cada tantos metros de un camino, entre dos sitios"""
        q = self.m['lineas'][nombre]['puntos']; i, j = (int(np.argmin(np.hypot(q[:, 0] - x[0], q[:, 1] - x[1]))) for x in (a, b)); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]); x, k = d[i], 0
        while x < d[j]:
            m = int(np.searchsorted(d, x)); t = (q[min(len(q) - 1, m + 1)] - q[max(0, m - 1)])[:2]; t = t / np.linalg.norm(t); n = np.array([t[1], -t[0]])
            for l in lados: haz(float(q[m, 0] + n[0] * l), float(q[m, 1] + n[1] * l), l, k, t)
            x += cada; k += 1
    def cruce(self, nombre, rio, cerca, largo):
        """puente rojo donde un camino corta un río"""
        a, b = self.m['lineas'][nombre]['puntos'], curva([p[:2] for p in RIOS[rio]], 3); a = a[np.hypot(a[:, 0] - cerca[0], a[:, 1] - cerca[1]) < 60]; d = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1]); i, j = np.unravel_index(np.argmin(d), d.shape); e, s = b[j]; q = self.m['lineas'][nombre]['puntos']; k = int(np.argmin(np.hypot(q[:, 0] - e, q[:, 1] - s))); u = v = k
        while math.dist(q[u, :2], q[k, :2]) < largo / 2: u -= 1
        while math.dist(q[v, :2], q[k, :2]) < largo / 2: v += 1
        a, b = q[u].copy(), q[v].copy(); f = np.linspace(0, 1, v - u + 1)[:, None]; q[u:v + 1, :2] = a[:2] * (1 - f) + b[:2] * f; self.pon(f'puente_rojo_{largo}', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, rumbo(*(b - a)[:2]), (a[2] + b[2]) / 2 - .05, z=math.dist(a[:2], b[:2]) / largo); self.vanos.append((a[:2], b[:2]))

    def apartados(self):
        P, r, X, alto = self.pon, self.azar, self.extra, self.alto; suelto = lambda e, s, m=3.6: float(en(self.via, e, s)) > m
        def casa(k, e, s, g=0): self.casa_(k, e, s, S1 + g)
        def salon(n, e, s, y, g=0, lado=16): P(n, e, s, S1 + g, y); self.ocupa((e - lado / 2, e + lado / 2, s - lado / 2, s + lado / 2), False)
        def solar(e, s, q): self.losa = np.minimum(self.losa, np.hypot(E - e, S - s) - q + fbm(13, 863, 3) * 1.6)
        # --- puentes
        self.cruce('Camino de la Sal', 'Ryūgawa', (-850, 1400), 52); self.cruce('Camino de la Luna', 'Hondonada', (1158, 940), 32); self.cruce('Camino de la Luna', 'Hondonada', (796, 564), 32); P('puente_rojo_52', 905, 1264, rumbo(0, 1), 36.95, z=70 / 52); self.vanos.append(((905, 1229), (905, 1299)))
        # --- la costa: aldea de la sal, faro y bambú
        for e, s, g, k in ((-730, 1506, .3, 1), (-708, 1492, 0, 3), (-684, 1488, -.2, 5), (-656, 1506, -.3, 2), (-636, 1524, -.5, 1)): casa(k, e, s, g)
        for e, s, g in ((-716, 1556, .5), (-672, 1560, 2.4), (-740, 1548, 1.1), (-650, 1556, .2)): P('barca', e, s, g)
        for k in range(6): P('redes', -664 - 7 * k, 1514 + 1.5 * (k % 2), S1 + r.normal() * .1) if suelto(-664 - 7 * k, 1514) else None
        s = 1552
        while s < 1660 and (alto(-694, s) > -1.2 or s < 1584): P('muelle_madera', -694, s, rumbo(0, 1), 1.5); s += 8
        P('barca', -688, s - 6, .4, .1); P('barca', -701, s - 14, 2.9, .1); P('torii_mar', -640, 1662, S1, -.6, x=.62, a=.62, z=.62)
        P('faro', -452, 1480, S1, alto(-456, 1500)); self.ocupa((-460, -444, 1472, 1488), False); salon('casa_farero', -474, 1488, alto(-474, 1488), .3, 6); [P('empalizada', -470 + 6 * k, 1513, S1, a=.5) for k in range(5) if k != 2]
        self.hilera('Camino de la Sal', (-330, 1320), (-262, 1130), 13, (0,), lambda e, s, l, k, t: P('torii_senda', e, s, rumbo(*t))); [P('jizo_%d' % (1 + k % 3), -316 + 2.2 * k, 1229, S1) for k in range(9) if suelto(-316 + 2.2 * k, 1229)]
        self.hilera('Camino de la Sal', (-1050, 1326), (-890, 1402), 26, (4.4,), lambda e, s, l, k, t: P('farol_piedra', e, s, 0)); self.hilera('Camino de la Sal', (-808, 1402), (-456, 1496), 30, (-4.6,), lambda e, s, l, k, t: P('mastil', e, s, S1) if k % 2 else P('farol_piedra', e, s, 0))
        # --- el lago: pabellón de oro, torii en el agua, sauces y barcas con farol
        y = 36.8; solar(905, 1222, 13); P('pabellon_luna', 905, 1194, S1, y); self.ocupa((893, 917, 1183, 1204), False); P('torii_mar', 838, 1210, rumbo(-1, .5), 34.6, x=.52, a=.52, z=.52); [P('farol_piedra', 905 + x, 1229, 0, y) for x in (-7, 7)]
        for e, s, g in ((868, 1262, .5), (950, 1240, 2.2), (846, 1168, 1.1)): P('barca', e, s, g, 34.62)
        for k in range(70): a, d = r.random() * 6.283, 38 + 46 * r.random(); e, s = 905 + math.sin(a) * d, 1204 + math.cos(a) * d; float(en(self.m['nivel'], e, s)) > alto(e, s) + .4 and abs(e - 905) > 6 and P('farolillo', e, s, r.random() * 3, 34.6)
        for a in np.arange(1.9, 4.5, .26): self.arbol('sauce' if int(a * 10) % 2 else 'cerezo', 905 + math.sin(a) * 97, 1204 + math.cos(a) * 97, 1.05)
        for a, t in ((2.2, 'arce'), (4.0, 'arce'), (2.9, 'pino'), (3.4, 'pino')): self.arbol(t, 905 + math.sin(a) * 23, 1204 + math.cos(a) * 23, .8)
        self.hilera('Camino de la Luna', (640, 1012), (760, 1240), 24, (4.4,), lambda e, s, l, k, t: P('farol_piedra', e, s, 0))
        self.hilera('Camino de la Luna', (1240, 872), (1200, 572), 6.4, (-5.6, 5.6), lambda e, s, l, k, t: self.arbol('glicina', e + r.normal() * .5, s + r.normal() * .5, .92 + .2 * r.random())); self.hilera('Camino de la Luna', (1254, 860), (1190, 566), 19, (0,), lambda e, s, l, k, t: P('torii_senda', e, s, rumbo(*t)) if k % 3 == 1 else None)
        self.hilera('Camino de la Luna', (1190, 566), (880, 496), 34, (4.6,), lambda e, s, l, k, t: P('monolito', e, s + (-3 if l > 0 else 3), k, hunde=1.4, a=.5) if k % 2 else P('farol_piedra', e, s, 0))
        # --- pozas y monasterio
        casa(3, -924, 616, -.3); P('tarima', -958, 656, S1 + .5, 60.2); P('tarima', -976, 634, S1 - .2, 61.2)
        for n, e, s, q, l, _ in LAGOS[1:]:
            X['vapores'].append([e, s, l, q])
            for k in range(15):
                a = k / 15 * 6.283 + r.random() * .2; pe, ps = e + math.sin(a) * (q + .7), s + math.cos(a) * (q + .7)
                if suelto(pe, ps, 3.2): P('roca_%d' % (1 + k % 2), pe, ps, r.random() * 6, None, x=.8, a=.55, z=.8)
            P('farolillo', e + q * .4, s - q * .3, 1, l); P('farolillo', e - q * .5, s + q * .2, 2, l)
        y = 120; solar(-930, 288, 27); salon('salon_mayor', -940, 262, y, .1, 24); salon('gran_campana', -908, 268, y, -.15, 15); salon('pagoda_alta', -970, 280, y, .2, 14); q, t = self.en_via('Senda de los Monjes', -986, 338); P('torii_grande', q[0], q[1], rumbo(*t), q[2]); [P('farol_piedra', -930 + math.sin(a) * 27, 288 + math.cos(a) * 27, 0) for a in np.arange(-1.2, 1.3, .3) if suelto(-930 + math.sin(a) * 27, 288 + math.cos(a) * 27)]; [P('nio', -940 + x, 278, S1, y, x=.62, a=.62, z=.62) for x in (-12, 12)]
        self.hilera('Senda de los Monjes', (-896, 860), (-898, 700), 17, (4.2,), lambda e, s, l, k, t: P('farol_piedra', e, s, 0)); self.hilera('Senda de los Monjes', (-1004, 556), (-1012, 396), 9, (0,), lambda e, s, l, k, t: P('torii_senda', e, s, rumbo(*t), None, x=.94)); self.hilera('Senda de los Monjes', (-850, 296), (-600, 340), 26, (4.6,), lambda e, s, l, k, t: P('mastil', e, s, S1))
        # --- el castillo
        y = 170; solar(-878, -80, 41); P('castillo_negro', -866, -126, S1, y); self.ocupa((-888, -844, -146, -106), False); q, t = self.en_via('Camino del Castillo', -838, -72); g = rumbo(*t); P('muralla_puerta', q[0], q[1], g, y)
        self.fila('muralla', (-838, -82), (-838, -118), y, 14); P('torre', -838, -124, S1, y); self.fila('muralla', (-886, -130), (-902, -130), y, 14); P('torre', -910, -130, S1, y); P('torre_rota', -838, -44, S1, y); self.fila('muralla_rota', (-838, -62), (-838, -50), y, 14); P('torre', -930, -80, S1, y); self.fila('muralla', (-930, -72), (-930, -48), y, 14)
        for k in range(9): a = -1.25 + k * .31; e, s = -878 + math.sin(a) * 41, -80 + math.cos(a) * 41; P(['cascotes', 'pilar_roto', 'farol_piedra'][k % 3], e, s, k, None)
        for e, s in ((-890, -100), (-880, -100), (-852, -100), (-844, -100), (-908, -60), (-852, -56)): P('estandarte_negro', e, s, S1, y)
        self.hilera('Camino del Castillo', (-640, -58), (-850, -72), 13, (5.0,), lambda e, s, l, k, t: P('estandarte_negro', e, s, S1)); self.hilera('Camino del Castillo', (-520, -46), (-650, -58), 24, (5.0,), lambda e, s, l, k, t: P('farol_piedra', e, s, 0)); self.hilera('Camino del Castillo', (-926, -116), (-880, -296), 26, (4.8,), lambda e, s, l, k, t: P('mastil', e, s, S1))
        # --- mil budas
        P('buda_gigante', -689, -404, S1 - .1, 188); self.ocupa((-700, -678, -415, -393), False)
        def jizo(e, s, l, k, t):
            q = math.hypot(e + 700, s + 376)
            if q < 15 or r.random() < .10: return
            P('jizo_%d' % (1 + int(r.random() * 2.7)), e + r.normal() * .15, s + r.normal() * .15, rumbo(-t[1] * np.sign(l), t[0] * np.sign(l)) + r.normal() * .12, None, *([.9 + .4 * r.random()] * 1))
        self.hilera('Camino del Castillo', (-862, -314), (-590, -360), 2.1, (-4.7, 4.7, 5.9), jizo); [P('jizo_%d' % (1 + k % 3), -689 + math.sin(a) * d, -388 + math.cos(a) * d, S1, None, 1.25, 1.25, 1.25) for d in (13.5, 15.2) for k, a in enumerate(np.arange(1.75, 4.6, .15)) if abs(math.sin(a) * d) > 9.5]
        # --- el zorro y las islas
        self.hilera('Paso del Zorro', (166, -726), (127, -916), 5.6, (0,), lambda e, s, l, k, t: P('torii_senda', e, s, rumbo(*t))); y = 224; solar(130, -946, 20); salon('salon_menor', 130, -962, y, 0, 15); [P('zorro_guardian', 130 + x, -953, S1 - x * .02, y) for x in (-12, 12)]; [P('farol_piedra', 130 + x, -930 - abs(x) * .6, 0, y) for x in (-14, 14)]; self.hilera('Paso del Zorro', (298, -500), (180, -714), 30, (5.2,), lambda e, s, l, k, t: P('mastil', e, s, S1))
        i, t = self.tramo(708, -822); fin = self.R[i]; at = self.junto(708, -822, 3.1, 9); est = [((138, -932), (150, -938), None, y)] + [((ISLAS[k][0], ISLAS[k][1]), None, None, ISLAS[k][2] + .3) for k in (4, 5, 6, 2)] + [((fin[0], fin[1]), None, at, fin[2])]; radio = dict(isla_1=9, isla_2=14, isla_3=20); rr = [0] + [radio[ISLAS[k][3]] for k in (4, 5, 6, 2)] + [0]
        def borde_(k, hacia):
            (ce, cs), ida, vuelta, h = est[k]
            if k == 0: return [*ida, h]
            if k == 5: return [*vuelta, h]
            d = np.array(est[hacia][0]) - [ce, cs]; d = d / np.linalg.norm(d) * rr[k] * .55; return [float(ce + d[0]), float(cs + d[1]), h]
        for a in range(5): b = a + 1; la, lb = [*est[a][0], est[a][3]], [*est[b][0], est[b][3]]; X['vientos'] += [dict(de=borde_(a, b), a=lb, alto=17), dict(de=borde_(b, a), a=la, alto=17)]
        # --- mil espadas y la torre
        P('espada_general', 835, 52, S1, 122); self.ocupa((827, 843, 44, 60), False); n = 0
        while n < 520:
            a, d = r.random() * 6.283, 12 + 58 * r.random() ** 1.25; e, s = 822 + math.sin(a) * d, 88 + math.cos(a) * d
            if suelto(e, s, 4.4) and math.hypot(e - 822, s - 56) > 5: P(f'espada_{1 + int(r.random() * 5)}', e, s, r.random() * 6.283, None, *([1.15 + 1.1 * r.random() ** 1.6] * 3))
            n += 1
        for e, s in ((800, 60), (846, 66), (790, 96), (858, 100), (836, 50)): P('mastil', e, s, S1); P('cascotes', e + 4, s + 5, e)
        self.hilera('Camino de las Espadas', (690, 222), (806, 136), 16, (-5.2, 5.2), lambda e, s, l, k, t: P(f'espada_{1 + (k * 2 + (l > 0)) % 5}', e, s, k, None, 1.9, 1.9, 1.9)); self.hilera('Camino de las Espadas', (512, 390), (690, 222), 28, (4.8,), lambda e, s, l, k, t: P('farol_piedra', e, s, 0) if k % 2 else P('mastil', e, s, S1))
        solar(596, -200, 15); P('esfera_estrellas', 596, -212, S1 + .3, 152); self.ocupa((588, 604, -220, -204), False); salon('pagoda_alta', 574, -218, alto(574, -218), .2, 14); [P('farol_piedra', 596 + x, -190 - abs(x) * .4, 0) for x in (-13, 13)]; self.hilera('Camino de las Espadas', (560, -214), (270, -374), 30, (4.9,), lambda e, s, l, k, t: P('farol_piedra', e, s, 0))
        # --- descansos, amuletos y combates
        for n, v, e, s in (('Hoguera de la Sal', 'Camino de la Sal', -634, 1542), ('Embarcadero de la Luna', 'Camino de la Luna', 850, 1302), ('Sombra de las Glicinas', 'Camino de la Luna', 1286, 690), ('Baños del Alba', 'Senda de los Monjes', -916, 676), ('Puerta de la Grulla', 'Camino del Castillo', -800, -56), ('Altar del Zorro', 'Paso del Zorro', 150, -752), ('Vela de los Caídos', 'Camino de las Espadas', 808, 6)):
            q, t = self.en_via(v, e, s); pe, ps = self.ladera(v, e, s, self.m['lineas'][v]['radio'] + 1.7); y = float(q[2]); self.allana(pe, ps, 4, 3.6, S1, y, 3); P('descanso', pe, ps, S1, y); X['descansos'].append([n, float(q[0]), float(q[1]), y, v]); self.ocupa((pe - 3, pe + 3, ps - 3, ps + 3), False)
        for e, s, y in ((-444, 1504, None), (888, 1210, None), (-974, 660, None), (-952, 286, None), (-702, -390, None), (122, -950, None), (812, 66, None), (606, -200, None)): X['amuletos'].append([e, s, alto(e, s) if y is None else y])
        self.batallas += [('Muelle de la Sal', -690, 1536, 13, ['recluta', 'recluta', 'veterano'], None), ('Bambú de los Susurros', -306, 1240, 10, ['veterano', 'recluta'], None), ('Pabellón de la Luna', 905, 1219, 11, ['campeon'], None), ('Campana del Monasterio', -930, 292, 19, ['veterano', 'veterano', 'recluta'], 120), ('Patio de la Grulla Negra', -874, -74, 21, ['veterano', 'veterano', 'recluta'], 170), ('Guardia del Zorro', 130, -940, 13, ['veterano', 'veterano'], 224),
                          ('Isla de los Vientos', ISLAS[6][0], ISLAS[6][1], 9, ['veterano', 'recluta'], ISLAS[6][2] + .3), ('Campo de las Mil Espadas', 822, 92, 21, ['campeon'], 122), ('Torre de las Estrellas', 596, -194, 10, ['veterano', 'recluta'], None)]
        X['lugares'] = [[n, e, s, alto(e, s) if y is None else y, q, f] for n, e, s, y, q, f in LUGARES]

    # ------------------------------------------------------------------ fuegos, faroles y cantos del camino
    def luminarias(self):
        """fuego donde se pelea y se reza, antorchas donde el camino oscurece y faroles de papel junto a las casas"""
        P = self.pon; R = self.R; via = lambda e, s: float(en(self.via, e, s)); puestos = [(self.filas[k][1], self.filas[k][2]) for k in range(len(self.filas)) if self.filas[k][0] in (self.indice['farol_piedra'],)]
        def pon(n, e, s, r=.9, hueco=2.6, y=None, t=0., ancho=2.7):
            if self.choca((e - r, e + r, s - r, s + r)) or via(e, s) < ancho or float(en(self.m['agua'], e, s)) < 1.2 or any(math.hypot(e - a, s - b) < hueco for a, b in puestos) or float(en(self.plaza_, e, s)) < 1 or any(math.hypot(e - b[1], s - b[2]) < b[3] + .6 for b in self.batallas): return False
            h = self.alto(e, s)
            if abs(self.alto(e + 1, s) - h) > .9 or abs(self.alto(e, s + 1) - h) > .9 or (y is not None and abs(h - y) > 2.2): return False
            P(n, e, s, t, h); puestos.append((e, s)); self.ocupa((e - r, e + r, s - r, s + r), False); return True
        for k, (n, e, s, q, y, _) in enumerate(COMBATES):             # cada explanada, entre braseros
            for a in (math.pi - .62, math.pi + .62, math.pi / 2 + .12, -math.pi / 2 - .12, .95, -.95): pon('brasero' if k not in (0, 4) else 'kagaribi', e + math.sin(a) * (q + 2.6), s + math.cos(a) * (q + 2.6), 1., 2.2, y, 0, 3.4) or pon('brasero' if k not in (0, 4) else 'kagaribi', e + math.sin(a + .16) * (q + 3), s + math.cos(a + .16) * (q + 3), 1., 2., y, 0, 3.4)
        fila = [list(f) for f in self.filas]; de = lambda *n: [f for f in fila if list(self.piezas)[f[0]] in n]
        for f in de('torii_grande', 'torii_mar', 'puerta_dragon', 'muralla_puerta'):      # a los lados de cada puerta
            w = 7. if f[0] == self.indice['torii_grande'] else 11.
            for a in (-1, 1): g = gira(f[4], a * w, 3.4); pon('kagaribi', f[1] + g[0], f[2] + g[1])
        for f in de('nio', 'coloso', 'gran_campana', 'pabellon_luna', 'salon_menor', 'salon_mayor', 'pagoda_alta', 'faro', 'esfera_estrellas', 'espada_general', 'templo_dragon'):
            c = next(iter(self.piezas[list(self.piezas)[f[0]]].cajas), (0, 0, 5, 5)); w, z = c[2] + 2.2, c[3] + 3.2
            for a in (-1, 1): g = gira(f[4], a * min(w, 9), z); pon('brasero' if f[0] != self.indice['nio'] else 'kagaribi', f[1] + g[0], f[2] + g[1], 1.)
        for f in de('zorro_guardian'):
            for a, z in ((-2.4, 2.6), (2.4, 2.6), (-3.8, .4), (3.8, .4)): g = gira(f[4], a, z); pon('kitsunebi', f[1] + g[0], f[2] + g[1], .4, 1.6)
        for f in de('casa_1', 'casa_2', 'casa_3', 'casa_4', 'casa_5', 'casa_farero', 'molino'):
            g = gira(f[4], -5.2, 6.4); pon('farol_colgante', f[1] + g[0], f[2] + g[1], .6, 2, None, f[4] + .3)
        for f in de('descanso'):                                      # el descanso ya está al borde del camino: su hoguera, a un lado y sin estrecharlo
            any(pon('hoguera', f[1] + g[0], f[2] + g[1], .6, 1., None, 0., .9) for g in (gira(f[4], x, z) for x, z in ((3.9, -.4), (-3.9, -.4), (4., -1.8), (-4., -1.8), (4., .8), (-4., .8), (1.6, -4.), (-1.6, -4.), (5., -1.), (-5., -1.))))
        for nombre, l in self.m['lineas'].items():                    # las antorchas, más juntas donde hay menos luz
            q = l['puntos']; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]); x, k = 12., 0
            while x < d[-1] - 8:
                i = int(np.searchsorted(d, x)); cap = float(q[i, 3]); cada = 24 if cap > 2.8 and (cap < 4.05 or cap > 4.85) else 40; t = (q[min(len(q) - 1, i + 2)] - q[max(0, i - 2)])[:2]; t = t / np.linalg.norm(t); n = np.array([t[1], -t[0]]); lado = 1 if k % 2 else -1; f = l['radio'] + 1.1; clase = 'farol_colgante' if .9 < cap < 2 and k % 3 == 0 else 'antorcha'; pon(clase, q[i, 0] + n[0] * lado * f, q[i, 1] + n[1] * lado * f, .5, 8, float(q[i, 2]), rumbo(*t) + (math.pi if lado > 0 else 0), l['radio'] + .5); x += cada; k += 1

    def bordillos(self):
        """cantos rodados y matas en la orilla de los caminos, a rachas"""
        r = np.random.default_rng(131); usada = np.minimum(self.plaza_, self.losa)
        for nombre, l in self.m['lineas'].items():
            q = l['puntos']; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))])
            for lado in (-1, 1):
                x = 2.; racha = r.random() * 50
                while x < d[-1] - 2:
                    i = int(np.searchsorted(d, x)); t = (q[min(len(q) - 1, i + 1)] - q[max(0, i - 1)])[:2]; t = t / (np.linalg.norm(t) + 1e-9); n = np.array([t[1], -t[0]]) * lado; f = l['radio'] + .12 + r.random() * .45; e, s = q[i, 0] + n[0] * f, q[i, 1] + n[1] * f; x += 2.1 + r.random() * .9; w = math.sin(x * .061 + racha) + .7 * math.sin(x * .143 + racha * 2.1)
                    if w < -.25 or float(en(self.m['agua'], e, s)) < 1. or float(en(usada, e, s)) < .6 or float(en(self.m['camino'], e, s)) < -.35 or self.choca((e - .3, e + .3, s - .3, s + .3)) or abs(self.alto(e, s) - float(q[i, 2])) > 1.1: continue
                    giro = rumbo(*t) + math.pi / 2; self.cantos.append((f'canto_{1 + int(r.integers(3))}', e, s, .85 + .55 * r.random(), giro + (r.random() - .5) * .35))

    # ------------------------------------------------------------------ lo que crece
    def bosque(self):
        m = self.m; h = m['h']; gy, gx = np.gradient(h, PASO); pende = np.hypot(gx, gy); r = np.random.default_rng(99); isla = np.hypot(E - CUMBRE[0], S - CUMBRE[1]) - 62
        # arrozales en bancales
        d = np.hypot((E + 985) / 1.25, S - 925) - 100 + fbm(60, 921, 3) * 22; d = np.maximum(d, np.maximum(4 - m['camino'], 12 - m['agua'])); k = suave(0, 9, -d); f = h / 1.5; cota = np.floor(f) * 1.5; q = f - np.floor(f); bancal = mezcla(cota + .10 + 1.5 * suave(.86, 1, q), cota + .28, suave(.14, .06, q)); dentro = (d < -9) & ~self.tapa; self.m['h'] = h = np.where((d < 0) & ~self.tapa, mezcla(h, bancal, k), h); lleno = dentro & (q > .16) & (q < .84); self.m['nivel'] = np.where(lleno, cota + .24, m['nivel']); self.campo = (d < 0) & ~self.tapa; self.arroz = lleno
        def rejilla(paso, azar, orilla=1.6):
            a = np.arange(-LADO / 2 + 6, LADO / 2 - 6, paso); e, s = np.meshgrid(a, a); e = (e + r.uniform(-azar, azar, e.shape)).ravel(); s = (s + r.uniform(-azar, azar, s.shape)).ravel(); q = en(m['d0'], e, s) < 420; e, s = e[q], s[q]; y = en(h, e, s); q = (y > 1.3) & (en(m['agua'], e, s) > 1.4) & (en(m['camino'], e, s) > orilla) & (en(self.losa, e, s) > 1) & (en(self.plaza_, e, s) > 1.5) & (en(self.campo.astype(np.float32), e, s) < .05) & (en(self.tapa.astype(np.float32), e, s) < .05) & (en(isla, e, s) > 0)
            e, s, y = e[q], s[q], y[q]; libre = np.array([not self.choca((a - 1.3, a + 1.3, b - 1.3, b + 1.3)) for a, b in zip(e, s)]); return e[libre], s[libre], y[libre]
        aire = np.full((N, N), 1e3, np.float32)                       # nada crece pegado a la boca de un puente ni a su tablero
        for a, b in self.vanos: aire = np.minimum(aire, distancia([a, b], 24))
        def siembra(e, s, tipos, k0=.78, k1=.5): [self.plantas.append((t, a, b, k0 + k1 * r.random(), r.random())) for t, a, b in zip(tipos, e, s)]
        e, s, y = rejilla(6.2, 2.8, 2.6); q = en(aire, e, s) > 6; e, s, y = e[q], s[q], y[q]; cap, d0, p, agua = (en(m[k], e, s) if k != 'p' else en(pende, e, s) for k in ('cap', 'd0', 'p', 'agua')); az, cl = r.random(len(e)), r.random(len(e)); tupido = en(fbm(150, 951, 4), e, s); rodal = en(ruido(70, 961), e, s) * .5 + .5; c = np.floor(cap + (en(ruido(50, 963), e, s)) * .22).clip(0, 6).astype(int)
        base = np.array([.16, .40, .20, .30, .34, .56, .16])[c]; dens = np.clip(base + tupido * np.array([.4, .8, .7, .3, .6, .7, .4])[c], .02, .85) * mezcla(1, .32, suave(120, 330, d0)) * mezcla(.45, 1, suave(3, 14, d0)) * (1 - suave(.8, 1.25, p)); q = cl < dens
        elige = lambda *n: np.array(n, dtype='<U12')[np.minimum((az * len(n)).astype(int), len(n) - 1)]
        tipos = np.select([c == 0, (c == 1) & (agua < 12), c == 1, c == 2, c == 3, c == 4, c == 5], [elige('pino'), elige('sauce', 'cerezo', 'cerezo', 'junco'), np.where(rodal < .72, elige('cerezo', 'cerezo', 'cerezo', 'cerezo', 'cerezo', 'cerezo', 'haya'), np.where(rodal < .84, 'bambu', 'haya')), elige('haya', 'pino', 'ginkgo', 'haya', 'cerezo'), elige('cedro', 'abeto', 'haya', 'cedro', 'glicina'), elige('pino', 'pino', 'arce', 'haya', 'abeto'), elige('arce', 'arce', 'arce', 'arce', 'arce', 'ginkgo', 'pino')], elige('abeto', 'abeto', 'pino'))
        canas = np.hypot(e + 306, s - 1236) + tupido * 60; tipos = np.where((canas < 96) & (az < .93), 'bambu', tipos); q |= (canas < 96) & (cl < .80) & (p < 1)      # el bambú de los susurros
        siembra(e[q], s[q], tipos[q])
        # gigantes de los kami, muy espaciados
        e, s, y = rejilla(17, 6, 4.5); cap = en(m['cap'], e, s); q = (cap > 2.85) & (cap < 3.98) & (en(pende, e, s) < .8) & (en(m['d0'], e, s) < 170) & (r.random(len(e)) < .82); siembra(e[q], s[q], ['viejo'] * int(q.sum()), .72, .46)
        self.sombra = np.zeros((N, N), np.float32); pe, ps = np.array([x[1] for x in self.plantas]), np.array([x[2] for x in self.plantas]); peso = np.array([4. if x[0] == 'viejo' else 30. if x[0] in ('milenario', 'madre') else 1. for x in self.plantas]); np.add.at(self.sombra, (np.clip(((ps + LADO / 2) / PASO + .5).astype(int), 0, N - 1), np.clip(((pe + LADO / 2) / PASO + .5).astype(int), 0, N - 1)), peso); self.sombra = np.clip(difumina(self.sombra, 4) * 11, 0, 1)
        # sotobosque y flores por capítulo; campos enteros de lirios rojos en la tumba del coloso
        e, s, y = rejilla(3.1, 1.5, .7); q = en(m['d0'], e, s) < 150; e, s, y = e[q], s[q], y[q]; cap = en(m['cap'], e, s); so, p, agua, cam = (en(k, e, s) for k in (self.sombra, pende, m['agua'], m['camino'])); az, cl = r.random(len(e)), r.random(len(e)); prado = en(ruido(24, 981), e, s) * .5 + .5; c = np.floor(cap + en(ruido(40, 983), e, s) * .2).clip(0, 6).astype(int); arena_ = en(m['arena'], e, s)
        dens = np.where(agua < 4, .35, np.array([.05, .13, .12, .20, .12, .10, .05])[c] + .16 * suave(8, 1.5, cam) + np.array([0, .40, .55, .15, .10, .10, 0])[c] * suave(.55, .75, prado)) * (1 - suave(.8, 1.2, p)) * (1 - .9 * arena_); q = cl < dens
        tipos = np.select([(agua < 4) & (y < 60), c == 0, c == 1, (c == 2) & (prado > .55), c == 2, c == 3, c == 4, c == 5], [elige('junco', 'mata'), elige('mata', 'zarza'), np.where(prado > .55, elige('margarita', 'campanilla', 'margarita', 'azalea'), elige('mata', 'helecho', 'azalea', 'margarita', 'hortensia')), elige('lirio'), elige('mata', 'brezo', 'lirio'), elige('helecho', 'helecho', 'mata', 'hortensia', 'campanilla', 'helecho'), elige('mata', 'brezo', 'zarza', 'margarita', 'susuki'), elige('susuki', 'lirio', 'helecho', 'zarza', 'susuki', 'mata')], elige('mata', 'zarza')); siembra(e[q], s[q], tipos[q], .75, .55)
        a = np.arange(-1130, -840, 1.25); b = np.arange(800, 1050, 1.9); ee, ss = np.meshgrid(a, b); ee, ss = ee.ravel(), ss.ravel(); q = en(difumina(lleno.astype(np.float32), 1), ee, ss) > .9; siembra(ee[q], ss[q], ['arroz'] * int(q.sum()), 1.4, .4)
        # rocas
        e, s, y = rejilla(9, 4.2, 2.2); q = (en(m['d0'], e, s) < 300) & (en(aire, e, s) > 13); e, s, y = e[q], s[q], y[q]; p, agua, cam, tier, cap = (en(k, e, s) for k in (pende, m['agua'], m['camino'], m['tierra'], m['cap'])); cl, az = r.random(len(e)), r.random(len(e)); q = cl < .03 + .30 * suave(.45, 1, p) + .24 * (agua < 5) + .26 * (tier < 34) + .05 * (cap > 5.6)
        for a in np.nonzero(q)[0]:
            grande = p[a] > .7 and cam[a] > 12; t = ['penasco_1', 'penasco_2', 'aguja', 'roca_3', 'laja'][int(az[a] * 5)] if grande and az[a] < .85 else f'roca_{1 + int(az[a] * 3.99)}'; t = 'roca_2' if t == 'roca_3' and cam[a] < 5 else t; self.plantas.append((t, e[a], s[a], .7 + .7 * r.random(), r.random()))
        for (ie, is_, iy, n) in ISLAS: ra = dict(isla_1=9, isla_2=14, isla_3=20)[n]; [self.fijas.append((t, ie + math.sin(g) * ra * .72, is_ + math.cos(g) * ra * .72 - .5, iy + .1, k_)) for t, g, k_ in (('cerezo_1', 2.6, .9), ('cerezo_2', 3.6, .8), ('arce_1', 4.6, .7), ('roca_2', 1.6, .8), ('margarita', .4, 1.2), ('margarita', 5.6, 1.2))]
        self.roquedos(rejilla, aire)
        for t, e, s, y, k_ in self.fijas: self.pon(t, e, s, r.random() * 6, y, x=k_, a=k_, z=k_)

    def roquedos(self, rejilla, aire):
        """afloramientos en grupo sobre las laderas peladas: una peña que manda, rocas a su pie y monte bajo que las cose al prado.
        Van siempre al norte del camino, para no tapar al guerrero, y con su propio azar: lo ya sembrado no se mueve"""
        m = self.m; r = np.random.default_rng(1409); gy, gx = np.gradient(m['h'], PASO); cam_ = np.concatenate([self.R[:, :2]] + [l['puntos'][:, :2] for l in m['lineas'].values()])
        a = np.arange(-LADO / 2 + 20, LADO / 2 - 20, 15.); ee, ss = np.meshgrid(a, a); ee, ss = (ee + r.uniform(-6, 6, ee.shape)).ravel(), (ss + r.uniform(-6, 6, ss.shape)).ravel(); vale = lambda k, e, s: en(k, e, s)
        q = (vale(m['d0'], ee, ss) < 130) & (vale(m['camino'], ee, ss) > 8) & (vale(m['agua'], ee, ss) > 7) & (vale(m['h'], ee, ss) > 2.5) & (vale(aire, ee, ss) > 22) & (vale(self.losa, ee, ss) > 8) & (vale(self.plaza_, ee, ss) > 10) & (vale(self.campo.astype(np.float32), ee, ss) < .05); ee, ss = ee[q], ss[q]
        p = np.hypot(vale(gx, ee, ss), vale(gy, ee, ss)); cap = vale(m['cap'], ee, ss); mancha = vale(ruido(85, 1411), ee, ss) * .5 + .5; c = np.floor(cap).clip(0, 6).astype(int); quiere = np.array([.50, .16, .26, .12, .62, .10, .22])[c] * suave(.20, .50, mancha) * (1 - suave(1.1, 1.5, p)) * mezcla(.6, 1.2, suave(.10, .5, p)) * mezcla(1.9, .8, suave(18, 60, vale(m['camino'], ee, ss))); q = r.random(len(ee)) < quiere; dados = r.random((len(ee), 40)); puestas = 0
        hechas = []
        for i in np.nonzero(q)[0]:
            e, s, d = ee[i], ss[i], dados[i]; cerca = cam_[np.argmin((cam_[:, 0] - e) ** 2 + (cam_[:, 1] - s) ** 2)]
            if e - cerca[0] < 6 or self.choca((e - 4, e + 4, s - 4, s + 4)) or any(math.hypot(e - u, s - v) < 20 for u, v in hechas): continue
            hechas.append((e, s)); puestas += 1; k = (1.0 + .75 * d[0]) * float(mezcla(.50, 1, suave(10, 34, vale(m['camino'], e, s)))); self.plantas.append((['penasco_1', 'penasco_2', 'aguja', 'penasco_1'][int(d[1] * 4)] if c[i] else ['penasco_1', 'penasco_2', 'laja'][int(d[1] * 3)], e, s, k, d[2])); g0 = d[3] * 6.28
            for j in range(3 + int(d[4] * 3)):
                g = g0 + j * 2.1 + d[5 + j] * .9; f = (2.3 + 2.4 * d[11 + j]) * k; u, v = e + math.sin(g) * f - 1.2, s + math.cos(g) * f
                if vale(m['camino'], u, v) > 3 and not self.choca((u - 1, u + 1, v - 1, v + 1)): self.plantas.append((f'roca_{1 + int(d[17 + j] * 3.99)}', u, v, (.75 - .09 * j) * (1 + .5 * d[23 + j]), d[29 + j]))
            monte = [('zarza', 'brezo', 'susuki', 'mata'), ('azalea', 'margarita', 'mata', 'hortensia'), ('brezo', 'lirio', 'mata', 'zarza'), ('helecho', 'helecho', 'hortensia', 'mata'), ('brezo', 'azalea', 'helecho', 'susuki'), ('susuki', 'zarza', 'helecho', 'mata'), ('zarza', 'mata', 'zarza', 'mata')][c[i]]
            for j in range(9):
                g = j * 2.4 + d[35] * 6; f = (1.9 + .62 * j) * k * .8; u, v = e + math.sin(g) * f - 1., s + math.cos(g) * f
                if vale(m['camino'], u, v) > 1.2 and not self.choca((u - .6, u + .6, v - .6, v + .6)): self.plantas.append((monte[(j + int(d[36] * 4)) % 4], u, v, .95 + .55 * d[(j * 7) % 40], d[(j * 11) % 40]))
        # corros de flor en los prados abiertos de la playa y de la garganta
        a = np.arange(-LADO / 2 + 20, LADO / 2 - 20, 3.4); ee, ss = np.meshgrid(a, a); ee, ss = (ee + r.uniform(-1.6, 1.6, ee.shape)).ravel(), (ss + r.uniform(-1.6, 1.6, ss.shape)).ravel(); cap = vale(m['cap'], ee, ss)
        q = (vale(m['d0'], ee, ss) < 75) & ((cap < .95) | ((cap > 4) & (cap < 4.95))) & (vale(m['camino'], ee, ss) > .9) & (vale(m['agua'], ee, ss) > 3) & (vale(m['h'], ee, ss) > 5) & (vale(self.losa, ee, ss) > 1.5) & (vale(self.plaza_, ee, ss) > 1.5) & (vale(self.campo.astype(np.float32), ee, ss) < .05) & (np.hypot(vale(gx, ee, ss), vale(gy, ee, ss)) < .8); ee, ss, cap = ee[q], ss[q], cap[q]
        corro = vale(ruido(26, 1423), ee, ss) * .5 + .5; clase = vale(ruido(60, 1427), ee, ss) * .5 + .5; q = r.random(len(ee)) < .62 * suave(.60, .74, corro)
        for e, s, c_, g in zip(ee[q], ss[q], clase[q], r.random(int(q.sum()))):
            if not self.choca((e - .8, e + .8, s - .8, s + .8)): self.plantas.append((('brezo' if g < .75 else 'susuki') if c_ < .5 else ('margarita' if g < .8 else 'brezo'), e, s, .8 + .5 * g, (g * 7) % 1))


def compone(m, piezas):
    t = Senda(m, piezas); t.fijas = []; t.vanos = [tuple(map(np.array, v)) for v in VANOS.values()]; t.via = distancia(t.R[:, :2], 60)
    for l in m['lineas'].values(): t.via = np.minimum(t.via, distancia(l['puntos'][:, :2], 60))
    t.obra(); t.explanadas(); t.aventura(); t.apartados(); t.cantos = []; t.luminarias(); t.bordillos(); t.bosque(); return t
