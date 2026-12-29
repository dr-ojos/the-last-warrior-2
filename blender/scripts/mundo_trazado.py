"""Reparte por el relieve todo lo que se construye y todo lo que crece. Marco del mapa (e, s); ver mundo_base.py."""
import math
import numpy as np
from mundo_base import *
from mundo_relieve import CAMINOS, LAGO, PATIOS, ZONAS

PLANTA, FONDO = 3.4, 10.5
VIEJO = (-564, 180, -174, 146)            # el distrito y el arrabal de siempre
AZAR = np.random.default_rng(2612)

# bocas que unen el distrito con la ciudad nueva: (x0, z0, x1, z1, semiancho), en coordenadas del mundo
BOCAS = [(200, 110, 266, 110, 6), (200, 36, 266, 36, 4.6), (200, 266, 266, 266, 5.2), (-8, 110, -74, 110, 4.2), (0, 36, -74, 36, 4.2), (134, 4, 134, -60, 5.4), (178, 4, 178, -60, 4.4), (83, 4, 83, -60, 4.2),
         (-38, 235, -74, 235, 4), (-45, 496, -74, 496, 3.4), (188, 474, 266, 474, 4), (9.5, 676, 9.5, 706, 4.4)]
# tres sectores con su propia trama, para que las calles mueran en T en las rondas
SECTORES = [([-244, -176, -116, -48, 20, 94, 162, 240, 330, 392, 470, 552], [-540, -486, -420, -366, -300, -236, -182]),
            ([188, 262, 330, 408, 484, 552], [-182, -110, -27, 24, 68, 154]),
            ([-244, -198, -136, -70, 20, 94, 176, 250, 330, 418, 480, 552], [154, 214, 276, 346, 404, 470, 530])]
ANCHAS = {('v', 20): 7.4, ('v', 330): 7, ('h', -300): 7, ('h', 276): 7, ('h', 24): 6.8, ('h', 214): 7.6, ('v', 188): 6, ('h', -182): 6, ('h', 154): 6}
NOMBRES = {('v', 20): 'Bulevar de la Garza', ('v', 330): 'Avenida del Trueno', ('h', -300): 'Avenida del Norte', ('h', 276): 'Avenida del Sur', ('h', 24): 'Gran vía de la Forja', ('h', 214): 'Paseo del Viaducto', ('v', 188): 'Ronda de Levante', ('h', -182): 'Ronda del Norte', ('h', 154): 'Ronda del Sur'}
CALLEJAS = {                                                             # callejas de los barrios: radio y puntos
    'Calle del Molino': (3.2, [(-770, -520), (-670, -540), (-570, -510), (-505, -420)]), 'Calle de la Acequia': (3.2, [(-670, -540), (-655, -440), (-700, -350), (-670, -262)]), 'Calle de los Telares': (3, [(-780, -420), (-800, -330), (-740, -270), (-670, -262), (-590, -215)]),
    'Escalera de los Faroles': (3.2, [(300, -690), (290, -800), (330, -925), (430, -985), (530, -935)]), 'Calle del Mirador': (3, [(360, -790), (430, -768), (500, -810), (520, -930)]), 'Cima de los Faroles': (3, [(330, -925), (385, -870), (430, -870)]),
    'Calle de la Vega': (3.2, [(-860, 560), (-780, 480), (-680, 470), (-600, 530), (-620, 660)]), 'Calle del Granero': (3, [(-1010, 330), (-920, 380), (-800, 390), (-680, 470)]),
    'Calle del Dique': (3.2, [(100, 690), (30, 760), (20, 865)]), 'Calle de las Barcas': (3.2, [(160, 790), (290, 755), (395, 800), (410, 900), (340, 985), (250, 980)]), 'Calle de las Redes': (3, [(210, 850), (310, 865), (408, 890)]),
    'Calle de los Pescadores': (3.2, [(-240, 1545), (-190, 1500), (-100, 1490), (20, 1500)]), 'Ribera de Levante': (3.4, [(745, -520), (752, -380), (735, -220), (745, -60), (770, 80)]), 'Calle de los Tilos': (3.2, [(-560, -184), (-540, -290), (-430, -300), (-330, -270), (-262, -250)]),
    'Calle del Cobre': (3, [(-660, -640), (-600, -600), (-560, -510)]), 'Calle de las Tejedoras': (3, [(-760, -520), (-745, -610), (-660, -640), (-670, -540)]), 'Acequia Alta': (3.2, [(-85, -620), (-20, -650), (50, -700), (20, -765)]), 'Calle del Naranjo': (3.2, [(-195, 575), (-100, 640), (0, 655), (85, 660)]), 'Calle de la Loza': (3, [(-100, 640), (-110, 750), (-60, 875)]),
    'Calle del Estaño': (3.2, [(-610, 70), (-650, 150), (-600, 215), (-470, 215)]), 'Calle de los Olmos': (3.2, [(-690, 40), (-705, -80), (-650, -150), (-576, -170)]), 'Ribera del Hierro': (3.2, [(742, 500), (738, 600), (705, 700)]), 'Calle del Junco': (3, [(620, -940), (700, -1000), (640, -1060), (530, -935)]), 'Calle del Lago': (3, [(-950, 10), (-930, 110), (-1015, 160)]),
    'Calle de los Ciruelos': (3.2, [(-560, 158), (-470, 215), (-360, 235), (-262, 214)]), 'Bajada al Muelle': (4, [(-130, 1570), (-125, 1612)]), 'Camino de las Eras': (3, [(-520, 740), (-640, 790), (-590, 820)]),
}
PARCELAS = {'Calle del Molino': 1, 'Calle de la Acequia': 1, 'Calle de los Telares': 1, 'Escalera de los Faroles': 1, 'Calle del Mirador': 1, 'Cima de los Faroles': 1, 'Calle de la Vega': 1, 'Calle del Granero': 1, 'Calle del Dique': 1, 'Calle de las Barcas': 1, 'Calle de las Redes': 1, 'Calle de los Pescadores': 1, 'Ribera de Levante': 1, 'Calle de los Tilos': 1, 'Calle de los Ciruelos': 1, 'Camino de las Eras': 1, 'Calle del Cobre': 1, 'Calle de las Tejedoras': 1, 'Acequia Alta': 1, 'Calle del Naranjo': 1, 'Calle de la Loza': 1, 'Calle del Estaño': 1, 'Calle de los Olmos': 1, 'Ribera del Hierro': 1, 'Calle del Junco': 1, 'Calle del Lago': 1,
            'Ronda del Molino': .55, 'Cuesta de los Faroles': .6, 'Camino de la Vega': .45, 'Camino del Dique': .6, 'Ribera del Dique': .5, 'Camino del Sur': .4, 'Costa Baja': .3, 'Camino del Lago': .35, 'Diques del Arroz': .35}


def rumbo(de, ds): return math.atan2(ds, -de)
def gira(t, x, z):
    """Un desplazamiento de la pieza, en el marco del mapa."""
    c, s = math.cos(t), math.sin(t); return x * s - z * c, x * c + z * s


PLAZAS = ['Plaza de la Garza', 'Plaza del Trueno', 'Plaza de los Gatos', 'Plaza de las Cigarras', 'Plaza de la Carpa', 'Plaza del Sauce', 'Plaza de los Relojeros', 'Plaza de la Marea', 'Plaza de los Zorros', 'Plaza del Tambor']


class Trazado:
    def __init__(self, m, piezas):
        self.m, self.piezas, self.indice = m, piezas, {n: i for i, n in enumerate(piezas)}; self.filas = []; self.celdas = {}; self.batallas = []; self.calles = []; self.lugares = []
        self.urbana = np.full((N, N), 1e3, np.float32); self.losa = np.full((N, N), 1e3, np.float32); self.hierro = np.full((N, N), 1e3, np.float32); self.arroz = np.zeros((N, N), np.float32); self.tapa = np.zeros((N, N), bool)

    def alto(self, e, s): return float(en(self.m['h'], e, s))

    def pon(self, tipo, e, s, t=0, y=None, x=1, z=1, a=1, hunde=0):
        self.filas.append((self.indice[tipo], e, s, (self.alto(e, s) if y is None else y) - hunde, t, x, a, z, AZAR.random())); return len(self.filas) - 1

    # --- ocupación, con cajas alineadas al mapa en celdas de 32 m
    def cuadro(self, e, s, w, d, t):
        c, n = abs(math.cos(t)), abs(math.sin(t)); a, b = (w * n + d * c) / 2, (w * c + d * n) / 2; return e - a, e + a, s - b, s + b

    def choca(self, q):
        for i in range(int(q[0] // 32), int(q[1] // 32) + 1):
            for j in range(int(q[2] // 32), int(q[3] // 32) + 1):
                for r in self.celdas.get((i, j), ()):
                    if q[0] < r[1] and q[1] > r[0] and q[2] < r[3] and q[3] > r[2]: return True
        return False

    def ocupa(self, q, tapa=True):
        for i in range(int(q[0] // 32), int(q[1] // 32) + 1):
            for j in range(int(q[2] // 32), int(q[3] // 32) + 1): self.celdas.setdefault((i, j), []).append(q)
        if tapa: self.tapa[ventana(q[0] + 1, q[1] - 1, q[2] + 1, q[3] - 1)] = True

    def allana(self, e, s, w, d, t, y, fuera=5):
        """Asienta el terreno bajo una construcción."""
        r = math.hypot(w, d) / 2 + fuera + 2; v = ventana(e - r, e + r, s - r, s + r); de, ds = E[v] - e, S[v] - s; c, n = math.cos(t), math.sin(t)
        x, z = de * n + ds * c, -de * c + ds * n; q = np.maximum(np.maximum(np.abs(x) - w / 2, 0), np.maximum(np.abs(z) - d / 2, 0)); k = (1 - suave(.8, fuera, q)) * (self.m['agua'][v] > 1) * suave(-.5, 2.5, self.m['camino'][v])
        self.m['h'][v] = mezcla(self.m['h'][v], y, k)

    def fila(self, tipo, a, b, y=None, paso=6, cierra=True):
        """Tramos iguales (tapia, valla, muralla) de `a` a `b`, estirados para casar."""
        l = math.dist(a, b); n = max(1, round(l / paso)); t = rumbo(-(b[1] - a[1]), b[0] - a[0]); k = l / n / paso
        for j in range(n): f = (j + .5) / n; self.pon(tipo, mezcla(a[0], b[0], f), mezcla(a[1], b[1], f), t, y, x=k)

    # ------------------------------------------------------------------ ciudad
    def red_urbana(self):
        c = self.m['ciudad']; dentro = lambda e, s: float(en(c, e, s)) < -4; e0, e1, s0, s1 = VIEJO
        en_viejo = lambda e, s: e0 - 6 < e < e1 + 6 and s0 - 6 < s < s1 + 6
        def tramo(eje, fijo, a, b):
            p, q = ((fijo, a), (fijo, b)) if eje == 'v' else ((a, fijo), (b, fijo)); me, ms = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            if en_viejo(me, ms) or not dentro(*p) or not dentro(*q): return
            ancha = ANCHAS.get((eje, fijo)); r = ancha or (4.6 + (abs(fijo) * 7 % 11) * .1)
            if not ancha and AZAR.random() < .10: return
            if not ancha and AZAR.random() < .15: r = 2.7
            self.calles.append((p, q, r, NOMBRES.get((eje, fijo), '')))
        hechas = set()
        for vv, hh in SECTORES:
            for e in vv:
                for a, b in zip(hh, hh[1:]): tramo('v', e, a, b)
            for s in hh:
                for a, b in zip(vv, vv[1:]):
                    if (s, a) in hechas: continue
                    if s in (-182, 154) and vv is SECTORES[1][0]: continue
                    hechas.add((s, a)); tramo('h', s, a, b)
        for q in (((-574, -182), (-244, -182), 5, 'Ronda del Norte'), ((-574, 154), (-244, 154), 5, 'Ronda del Sur'), ((-574, -182), (-574, 154), 5, 'Ronda de Poniente'), ((552, 60), (606, 60), 6.6, 'Carretera del Hierro'), ((540, 400), (566, 400), 6.2, ''), ((262, -540), (262, -566), 4.6, ''), ((-60, -540), (-60, -566), 4.4, ''), ((-60, -540), (-48, -540), 4.4, ''), ((240, -540), (262, -540), 4.6, ''), ((20, -540), (20, -604), 4.6, ''), ((60, 530), (60, 566), 4.8, ''), ((20, 530), (60, 530), 4.8, ''), ((-190, 530), (-190, 566), 4.6, '')): self.calles.append(q)
        for (x0, z0, x1, z1, r) in BOCAS: self.calles.append(((CZ - z0, x0 - CX), (CZ - z1, x1 - CX), r, ''))
        for p, q, r, _ in self.calles: self.urbana = np.minimum(self.urbana, distancia([p, q], r + 14) - r)

    def edificios(self):
        self.edif = []; tipos = [p for p in self.piezas.values() if p.nombre.startswith('edificio_')]; c = self.m['ciudad']; radio = {}
        for p, q, r, _ in self.calles:
            eje = 'v' if p[0] == q[0] else 'h'; a0, a1 = (p[1], q[1]) if eje == 'v' else (p[0], q[0]); radio.setdefault((eje, p[0] if eje == 'v' else p[1]), []).append((min(a0, a1), max(a0, a1), r))
        def ancho(eje, fijo, a, b): return max((r for u, w, r in radio.get((eje, fijo), ()) if u < (a + b) / 2 < w), default=0)
        def fila(a, b, cara, plantas):
            """Edificios en hilera desde `a` hasta `b`, de izquierda a derecha según se miran de frente, dando a `cara`."""
            t = rumbo(*cara); ux, us = gira(t, 1, 0); l = (b[0] - a[0]) * ux + (b[1] - a[1]) * us
            if l < 0: a, b, l = b, a, -l
            x = .3; previo = None
            while l - x >= 10:
                n = int(np.clip(plantas + AZAR.integers(-1, 2), 2, 4)); hueco = 3.7 if AZAR.random() < .52 else 0; op = [p for p in tipos if p.plantas == n and p.ancho + hueco <= l - x] or [p for p in tipos if p.ancho <= l - x]
                if not op: break
                p = op[int(AZAR.integers(len(op)))]; esc = p.ancho + 3.5 <= l - x and hueco > 0; e, s = a[0] + ux * (x + p.ancho / 2) - cara[0] * FONDO / 2, a[1] + us * (x + p.ancho / 2) - cara[1] * FONDO / 2; q = self.cuadro(e, s, p.ancho - .2, FONDO - .2, t); qe = None
                ok = all(float(en(c, i, j)) < 3 for i in q[:2] for j in q[2:]) and not self.choca(q)
                if ok:
                    self.pon(p.nombre, e, s, t, 0); self.ocupa(q); d = dict(e=e, s=s, t=t, a=p.ancho, n=p.plantas, abre={0: [], 1: [], 2: [], 3: []}, pieza=p)
                    if previo and abs(previo[1] - x) < .05 and previo[0]['n'] == p.plantas: previo[0]['abre'][1].append((0, 2.2)); d['abre'][3].append((0, 2.2))
                    if esc:
                        g = gira(t, p.ancho / 2, 0); self.pon(f'escalera_{p.plantas}', e + g[0], s + g[1], t + math.pi / 2, 0); g = gira(t, p.ancho / 2 + 1.75, 0); self.ocupa(self.cuadro(e + g[0], s + g[1], 3.0, 8.2, t)); d['abre'][1] = [((3.35 if p.plantas % 2 else -3.35), 1.7)]; d['escalera'] = True
                    self.edif.append(d); previo = (d, x + p.ancho) if not esc else None
                x += p.ancho + (3.6 if esc else .02)
        self.patios = []
        bloques = []
        for k, (vv, hh) in enumerate(SECTORES):
            v = vv + [600]; h = ([-566] if k == 0 else []) + hh + ([566] if k == 2 else [])
            bloques += [(v, h, i, j) for i in range(len(v) - 1) for j in range(len(h) - 1)]
        for v, h, i, j in bloques:
                re0, re1, rs0, rs1 = ancho('v', v[i], h[j], h[j + 1]), ancho('v', v[i + 1], h[j], h[j + 1]), ancho('h', h[j], v[i], v[i + 1]), ancho('h', h[j + 1], v[i], v[i + 1])
                if not (re0 or re1 or rs0 or rs1): continue
                a, b, p, q = v[i] + (re0 or 1), v[i + 1] - (re1 or 1), h[j] + (rs0 or 1), h[j + 1] - (rs1 or 1); me, ms = (a + b) / 2, (p + q) / 2
                if VIEJO[0] - 4 < me < VIEJO[1] + 4 and VIEJO[2] - 4 < ms < VIEJO[3] + 4: continue
                if float(en(c, me, ms)) > 6 or b - a < 14 or q - p < 14: continue
                alto = 3.6 - .0022 * math.hypot(me - 100, ms) + (.5 if max(re0, re1, rs0, rs1) > 6.5 else 0); plan = AZAR.random()
                if plan < .075 and 40 < b - a < 80 and float(en(c, me, ms)) < -45: self.plaza(a, b, p, q); continue
                if rs0: fila((a, p + .2), (b, p + .2), (0, -1), alto)
                if rs1: fila((a, q - .2), (b, q - .2), (0, 1), alto)
                k0, k1 = p + (FONDO + 1.6 if rs0 else 0), q - (FONDO + 1.6 if rs1 else 0)
                if re0 and k1 - k0 > 10.4: fila((a + .2, k0), (a + .2, k1), (-1, 0), alto)
                if re1 and k1 - k0 > 10.4: fila((b - .2, k0), (b - .2, k1), (1, 0), alto)
                self.patio(a + 11.6, b - 11.6, k0, k1)
        # hileras sueltas en las rondas que dan al distrito
        self.pasarelas(); 
        for d in self.edif: self.pretiles(d)

    def pasarelas(self):
        self.puentes = 0
        for i, d in enumerate(self.edif):
            if d['abre'][0]: continue
            cara = gira(d['t'], 0, 1); mejor = None
            for g in self.edif:
                if g is d or g['abre'][0] or not (g['n'] == d['n'] or g['n'] == d['n'] + 1): continue
                o = gira(g['t'], 0, 1)
                if o[0] * cara[0] + o[1] * cara[1] > -.9: continue
                de, ds = g['e'] - d['e'], g['s'] - d['s']; lejos = de * cara[0] + ds * cara[1] - FONDO; lado = de * -cara[1] + ds * cara[0]
                if 4.5 < lejos < 21.5 and abs(lado) < (d['a'] + g['a']) / 2 - 2.6 and (g['n'] == d['n'] or lejos > 9.5) and (mejor is None or lejos < mejor[1]): mejor = (g, lejos, lado)
            if not mejor or AZAR.random() > .62: continue
            g, lejos, _ = mejor; ux, us = gira(d['t'], 1, 0); xg = (g['e'] - d['e']) * ux + (g['s'] - d['s']) * us; lo, hi = max(-d['a'] / 2, xg - g['a'] / 2) + 1.3, min(d['a'] / 2, xg + g['a'] / 2) - 1.3; x = (lo + hi) / 2; sube = g['n'] - d['n']
            ok = [l for l in (6, 8, 10, 12, 14, 16, 18, 20) if not (sube and l < 10)]; l = min(ok, key=lambda q: abs(q - lejos)); m = (ux * x + cara[0] * (FONDO / 2 + lejos / 2), us * x + cara[1] * (FONDO / 2 + lejos / 2))
            q = (d['e'] + m[0], d['s'] + m[1])
            if 206 < q[1] < 222 and min(d['n'], g['n']) * PLANTA < 11: continue             # por ahí pasa el viaducto
            self.pon(f'pasarela_{l}{"d" if sube else ""}', *q, d['t'], d['n'] * PLANTA, z=(lejos + .1) / l); d['abre'][0].append((x, 1.8)); gx = gira(g['t'], 1, 0); g['abre'][0].append((((q[0] - g['e']) * gx[0] + (q[1] - g['s']) * gx[1]), 1.8)); self.puentes += 1

    def pretiles(self, d):
        y = d['n'] * PLANTA
        for k, (g, largo, fuera) in enumerate(((0, d['a'], FONDO / 2), (math.pi / 2, FONDO, d['a'] / 2), (math.pi, d['a'], FONDO / 2), (-math.pi / 2, FONDO, d['a'] / 2))):
            t = d['t'] + g; o = gira(t, 0, fuera); u = gira(t, 1, 0); x = -largo / 2
            for c, w in sorted(d['abre'][k]) + [(largo / 2 + 9, 18)]:
                f = min(largo / 2, c - w / 2)
                if f - x > .12: m = (x + f) / 2; self.pon('pretil', d['e'] + o[0] + u[0] * m, d['s'] + o[1] + u[1] * m, t, y, x=f - x)
                for z in (c - w / 2, c + w / 2):
                    if abs(z) < largo / 2: self.pon('pretil_poste', d['e'] + o[0] + u[0] * z, d['s'] + o[1] + u[1] * z, t, y)
                x = c + w / 2

    def plaza(self, a, b, p, q):
        e, s = (a + b) / 2, (p + q) / 2; w, d = b - a, q - p; self.losa = np.minimum(self.losa, rect(a, b, p, q, 1)); r = min(w, d) / 2
        self.pon('santuario_urbano', e, p + 3.4, rumbo(0, 1), 0); self.pon('torii', e, p + 9, rumbo(0, 1), 0)
        for i in (-1, 1):
            for j in (-1, 1):
                self.arbol('cerezo' if (i + j) else 'ginkgo', e + i * (w / 2 - 4), s + j * (d / 2 - 4), .9); self.pon('jardinera', e + i * (w / 2 - 7.5), s + j * (d / 2 - 2.2), 0 if j else 1, 0); self.pon('banco', e + i * (w / 2 - 2), s + j * d * .18, rumbo(-i, 0), 0)
            self.pon('farola', e + i * (w / 2 - 1.2), s, rumbo(-i, 0), 0); self.pon('farol_piedra', e + i * 4, p + 6, 0, 0)
        self.pon('expendedora', a + 1.4, s + 6, rumbo(1, 0), 0); self.pon('puesto', b - 5, q - 3, rumbo(0, 1), 0); self.ocupa((a, b, p, q), False); n = sum('Plaza d' in b[0] for b in self.batallas); self.batallas.append((PLAZAS[n % len(PLAZAS)], e, s + 2, min(13, r - 4), ['recluta', 'recluta', 'veterano'], 0))

    def patio(self, a, b, p, q):
        """El corazón de la manzana: se entra por los huecos de las escaleras."""
        w, d = b - a, q - p
        if w < 8 or d < 8: return
        e, s = (a + b) / 2, (p + q) / 2; k = AZAR.random(); r = AZAR
        if w > 26 and d > 24 and k < .45:                                  # otra pareja de edificios dentro
            tipos = [x for x in self.piezas.values() if x.nombre.startswith('edificio_') and x.plantas < 4 and x.ancho <= 12]; x = tipos[int(r.integers(len(tipos)))]; t = rumbo(0, 1); qd = self.cuadro(e - 2, s, x.ancho, FONDO, t)
            if not self.choca(qd): self.pon(x.nombre, e - 2, s, t, 0); self.ocupa(qd); g = gira(t, x.ancho / 2, 0); self.pon(f'escalera_{x.plantas}', e - 2 + g[0], s + g[1], t + math.pi / 2, 0); self.edif.append(dict(e=e - 2, s=s, t=t, a=x.ancho, n=x.plantas, abre={0: [], 1: [((3.35 if x.plantas % 2 else -3.35), 1.7)], 2: [], 3: []}, pieza=x)); self.ocupa(self.cuadro(e - 2 + g[0] * 1.3, s + g[1] * 1.3, 3.4, 8.4, t))
        elif k < .8:
            for _ in range(int(w * d / 90)): ee, ss = r.uniform(a + 1, b - 1), r.uniform(p + 1, q - 1); self.arbol(r.choice(['haya', 'arce', 'pino', 'cerezo']), ee, ss, .8)
            self.pon('farol_piedra', e, s, 0, 0); self.pon('banco', e + 2.6, s, rumbo(-1, 0), 0)
        for _ in range(int(2 + w * d / 130)):
            x = ['cajas', 'basura', 'expendedora', 'jardinera', 'bidones', 'farol_calle'][int(r.integers(6))]; ee, ss = (r.uniform(a, b), r.choice([p + .5, q - .5])) if r.random() < .5 else (r.choice([a + .5, b - .5]), r.uniform(p, q)); qd = (ee - 1.2, ee + 1.2, ss - 1.2, ss + 1.2)
            if not self.choca(qd): self.pon(x, ee, ss, rumbo(e - ee, s - ss) if abs(e - ee) > 1 else 0, 0); self.ocupa(qd)

    def mobiliario(self):
        """Farolas, postes y cosas de la acera en las calles nuevas."""
        for p, q, r, nombre in self.calles:
            l = math.dist(p, q)
            if l < 20 or VIEJO[0] < p[0] < VIEJO[1] and VIEJO[2] < p[1] < VIEJO[3]: continue
            ue, us = (q[0] - p[0]) / l, (q[1] - p[1]) / l; ne, ns = -us, ue; k = 0
            for d in np.arange(9, l - 6, 13.0):
                lado = 1 if k % 2 else -1; e, s = p[0] + ue * d + ne * lado * (r - .55), p[1] + us * d + ns * lado * (r - .55); k += 1
                if float(en(self.urbana, e, s)) < -1.1 or (r < 3 and k % 3): continue
                self.pon('farola' if r > 4 else 'farol_calle', e, s, rumbo(-ne * lado, -ns * lado))
                if AZAR.random() < .42 and r > 4:
                    x = ['expendedora', 'banco', 'jardinera', 'puesto', 'conos', 'basura', 'cajas'][int(AZAR.choice(7, p=[.26, .2, .16, .1, .1, .09, .09]))]; dd = d + 5.5; e, s = p[0] + ue * dd + ne * lado * (r - .75), p[1] + us * dd + ns * lado * (r - .75)
                    if x != 'puesto' or r > 5.4: self.pon(x, e, s, rumbo(-ne * lado, -ns * lado))
            if 4 < r < 7 and l > 52 and AZAR.random() < .7:
                lado = 1 if AZAR.random() < .5 else -1; m = int(l // 26)
                for j in range(m + 1): d = l / 2 + (j - m / 2) * 26; self.pon('poste', p[0] + ue * d + ne * lado * (r - .3), p[1] + us * d + ns * lado * (r - .3), rumbo(ue, us), 0); j < m and self.pon('cables', p[0] + ue * (d + 13) + ne * lado * (r - .3), p[1] + us * (d + 13) + ns * lado * (r - .3), rumbo(ue, us), 0)

    def viaducto(self):
        s = 214; e = 94 + 12
        for k in range(36):
            c = e + 24 * k
            if c > 940: break
            roto = k in (20, 26); abierto = k in (4, 15, 34)
            self.pon('viaducto_roto' if roto else 'viaducto_abierto' if abierto else 'viaducto', c, s, rumbo(1, 0), 0)
            if abierto: self.pon('viaducto_estacion', c, s, rumbo(1, 0), 0)
        self.batallas.append(('El viaducto roto', e + 24 * 20, s, 9, ['recluta', 'recluta'], 7)); self.lugares.append(('Viaducto del tren viejo', e + 24 * 12, s))

    # ------------------------------------------------------------------ barrios de casas
    def barrios(self):
        for nombre, dens in PARCELAS.items():
            l = self.m['lineas'][nombre]; p, r = l['puntos'], l['radio']; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
            for lado in (-1, 1):
                x = 9 + (6 if lado > 0 else 0)
                while x < d[-1] - 8:
                    i = int(np.searchsorted(d, x)); paso = 13.5 + 5 * AZAR.random(); x += paso
                    if AZAR.random() > dens or i < 2 or i > len(p) - 3: continue
                    t = p[i + 1, :2] - p[i - 1, :2]; t /= np.linalg.norm(t) + 1e-9; ne, ns = -t[1] * lado, t[0] * lado; self.casa(p[i, 0], p[i, 1], ne, ns, r, p[i, 2])

        for (p, q, lado) in (((-566, -182), (-250, -182), (0, -1)), ((-566, 154), (-250, 154), (0, 1)), ((-574, 150), (-574, -178), (-1, 0))):
            l = math.dist(p, q)
            for d in np.arange(10, l - 6, 16.5): self.casa(p[0] + (q[0] - p[0]) * d / l, p[1] + (q[1] - p[1]) * d / l, *lado, 5, 0)

    def casa(self, e, s, ne, ns, r, y):
        tipo = ['casa_1', 'casa_2', 'casa_3', 'casa_4', 'casa_5', 'granero'][int(AZAR.choice(6, p=[.22, .2, .16, .2, .15, .07]))]; q = self.piezas[tipo]; w, f = getattr(q, 'ancho', 8), getattr(q, 'fondo', 7); lejos = r + 4.6 + f / 2 + AZAR.random() * 1.5; c = (e + ne * lejos, s + ns * lejos); t = rumbo(-ne, -ns); cu = self.cuadro(*c, w + 3, f + 3, t)
        if self.choca(cu) or VIEJO[0] - 12 < c[0] < VIEJO[1] + 12 and VIEJO[2] - 12 < c[1] < VIEJO[3] + 12: return
        if min(float(en(self.m['agua'], a, b)) for a in cu[:2] for b in cu[2:]) < 7 or min(float(en(self.m['camino'], a, b)) for a in cu[:2] for b in cu[2:]) < .6 or min(float(en(self.urbana, a, b)) for a in cu[:2] for b in cu[2:]) < 1: return
        yy = y + float(np.clip(self.alto(*c) - y, -1.0, 1.4)); self.allana(*c, w + 2, f + 2, t, yy, 7); self.pon(tipo, *c, t, yy); self.ocupa(cu)
        g = lambda x, z: tuple(np.add(c, gira(t, x, z))); z = f / 2 + 3.4; ancho = w / 2 + 2
        if AZAR.random() < .6:                                             # tapia o seto al frente, con portillo
            k = 'tapia' if AZAR.random() < .55 else 'valla_bambu'; self.fila(k, g(-ancho, z), g(-1.7, z)); self.fila(k, g(1.7, z), g(ancho, z)); k == 'tapia' and self.pon('portillo', *g(0, z), t)
        else: self.pon('farol_piedra', *g(2.0, z - .4), t)
        for x, zz in ((-ancho + 1, z - 1.6), (ancho - 1, z - 1.7), (-ancho - 1, -f / 2), (ancho + .5, -f / 2 - 1)):
            if AZAR.random() < .5: self.arbol(AZAR.choice(['arce', 'cerezo', 'pino', 'haya', 'azalea', 'mata']), *g(x, zz), .62 + .25 * AZAR.random())
        k = AZAR.random(); at = g(0, -f / 2 - 4.2)
        if k < .4 and float(en(self.m['agua'], *at)) > 5 and not self.choca(self.cuadro(*at, 6, 5.5, t)) and float(en(self.m['camino'], *at)) > 5: self.pon('huerto', *at, t); self.ocupa(self.cuadro(*at, 6, 5.5, t))
        elif k < .55: self.pon('pozo', *g(ancho - .6, -f / 2 - 1.8), t)
        elif k < .68: self.pon('carro', *g(-ancho + .4, f / 2 + 1), t + 1.2)

    def caminos(self):
        """Puentes, faroles y señales a lo largo de los caminos."""
        for q in self.m['puentes']:
            a, b = q['a'], q['b']; piedra = q['camino'].startswith('Carretera'); l = q['largo'] + 3; op = (32, 56, 68) if piedra else (16, 24, 32, 40, 52)
            n = max(1, math.ceil(l / (op[-1] * 1.12))); tr = l / n; k = min((o for o in op), key=lambda o: abs(o - tr)); u = ((b[0] - a[0]) / q['largo'], (b[1] - a[1]) / q['largo']); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            for j in range(n): d = (j - (n - 1) / 2) * tr; self.pon(f'puente_{"piedra" if piedra else "rojo"}_{k}', m[0] + u[0] * d, m[1] + u[1] * d, rumbo(*u), q['cota'] + .06, z=(tr + .1) / k, x=max(.85, min(1.5, q['radio'] * 2 / (8 if piedra else 4.6) * .95)))
            self.ocupa((min(a[0], b[0]) - 5, max(a[0], b[0]) + 5, min(a[1], b[1]) - 5, max(a[1], b[1]) + 5), False)
        for nombre, l in self.m['lineas'].items():
            p = l['puntos']; r = l['radio']; cada = 6 if nombre in PARCELAS else 8
            for i in range(4, len(p) - 4, cada):
                t = p[i + 1, :2] - p[i - 1, :2]; t /= np.linalg.norm(t) + 1e-9; lado = 1 if (i // cada) % 2 else -1; e, s = p[i, 0] - t[1] * lado * (r + .5), p[i, 1] + t[0] * lado * (r + .5)
                if float(en(self.m['agua'], e, s)) < 2 or float(en(self.m['ciudad'], e, s)) < -6 or self.choca((e - .6, e + .6, s - .6, s + .6)) or 760 < e < 1320 and 40 < s < 900: continue
                self.pon('farol_piedra' if nombre not in PARCELAS or i % 2 else 'farol_calle', e, s, rumbo(t[1] * lado, -t[0] * lado))

    # ------------------------------------------------------------------ industria y puerto
    def industria(self):
        P = self.pon; t = rumbo(0, 1); T = rumbo(1, 0); self.hierro = np.minimum(np.minimum(self.hierro, rect(764, 1296, 44, 636, 12)), rect(812, 1310, 560, 897, 3))
        vias = [((784, 130), (1290, 130), 6), ((784, 470), (1290, 470), 6), ((860, 60), (860, 880), 5.5), ((1070, 60), (1070, 880), 6), ((1250, 60), (1250, 690), 5.5), ((784, 300), (1290, 300), 5.5), ((860, 690), (1250, 690), 5.5)]
        for a, b, r in vias:
            self.calles.append((a, b, r, 'Calle del Hierro')); self.urbana = np.minimum(self.urbana, distancia([a, b], r + 14) - r); l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
            for k, d in enumerate(np.arange(16, l - 8, 27.)): lado = 1 if k % 2 else -1; P('foco', a[0] + u[0] * d - u[1] * lado * (r + .6), a[1] + u[1] * d + u[0] * lado * (r + .6), rumbo(u[1] * lado, -u[0] * lado), 0)
        def ob(tipo, e, s, g=t, w=None, d=None, **k): q = self.piezas[tipo]; self.ocupa(self.cuadro(e, s, w or getattr(q, 'ancho', 6), d or getattr(q, 'fondo', 4), g)); return P(tipo, e, s, g, 0, **k)
        # naves en hilera, unidas por pasarelas a la altura de la cubierta
        for e, s in ((895, 95), (930, 95), (965, 95), (1112, 95), (1150, 95), (1200, 95), (895, 168), (930, 168), (1190, 168), (1225, 168)): pass
        for e, s in ((900, 90), (936, 90), (1000, 90), (1110, 90), (1150, 90), (1210, 90), (900, 165), (936, 165), (1200, 165), (900, 435), (936, 435), (1000, 435), (1110, 435), (1150, 435), (1210, 435), (900, 655), (1110, 655), (1150, 655), (1210, 655), (936, 655), (1000, 655), (1110, 235), (1150, 235), (1210, 235), (900, 540), (1000, 540), (1110, 540), (1150, 540), (1210, 540)): ob('nave', e, s)
        for e, s in ((820, 90), (820, 215), (820, 400), (820, 560), (1272, 215), (1272, 380), (950, 540), (1050, 612)): ob('silos', e, s, T if e in (820, 1272) else t, 7 if 0 else 18, 7)
        for e, s in ((820, 165), (820, 255), (820, 345), (820, 500), (820, 615), (1272, 90)): ob('tanque', e, s, t, 13, 12)
        for s in (90, 165, 435, 655, 235, 540):
            for a in (900, 1110):
                if (a, s) in ((1110, 165), (900, 235), (900, 540)): continue
                m = a + 18 + (0 if a == 900 else 2); l = 10 if a == 900 else 14; P(f'pasarela_{l}', m, s + 2.5, T, 7, z=1.02)
        for e, s in ((900, 90), (936, 435), (1200, 165), (1110, 435), (1150, 655), (900, 655)): P('escalera_hierro', e + 13 + 1.2, s + 4 - 0, rumbo(0, -1), 0, a=7 / 6)
        # patio del horno: arena grande
        ob('horno_alto', 1010, 205, t, 16, 16); self.batallas.append(('Patio del Horno', 1010, 250, 20, ['veterano', 'veterano', 'recluta', 'recluta'], 0)); ob('silos', 940, 212, t, 18, 7); ob('chimenea', 975, 185, t, 5, 5); ob('chimenea', 1040, 180, t, 5, 5)
        for k in range(4): P('tuberia', 958 + 12 * k, 222 + .0 * k, 0 + rumbo(0, 1), 0)
        for k in range(3): P('pasarela_hierro', 982, 232 + 12 * k, rumbo(0, 1), 0); P('pasarela_hierro', 988 + 12 * k + .2, 268.8, T, 0)
        P('escalera_hierro', 982, 221.0 - .3, rumbo(0, 1), 0); P('escalera_hierro', 1029.2, 268.8, rumbo(-1, 0), 0)
        for e, s in ((995, 236), (1030, 238), (1026, 262), (994, 258)): P('bidones' if e < 1000 else 'bobinas', e, s, e, 0)
        for e, s in ((990, 246), (1030, 250)): P('fogata', e, s, 0, 0)
        # taller en ruinas
        ob('nave_abierta', 1165, 365); ob('nave_abierta', 920, 365); self.batallas += [('Taller en ruinas', 1165, 368, 12, ['veterano', 'recluta', 'recluta'], 0), ('Fundición vieja', 920, 368, 12, ['recluta', 'recluta', 'recluta'], 0)]
        for e, s in ((1000, 340), (1022, 340), (1000, 365), (1022, 365), (1000, 392), (1022, 392)): ob('tanque', e, s, t, 13, 12)
        for k in range(2):
            for j in range(3): P('pasarela_12', 1011, 340 + 26 * j - (1 if j == 2 else 0), T, 7, z=.95)
        # laberinto de contenedores
        r = np.random.default_rng(8); self.batallas.append(('Patio de contenedores', 960, 770, 14, ['recluta', 'recluta', 'veterano'], 0))
        for i in range(9):
            for j in range(9):
                e, s = 884 + i * 20, 712 + j * 18
                if abs(e - 1070) < 12 or math.hypot(e - 960, s - 770) < 15 or s > 846: continue
                for k in range(int(r.integers(1, 4))):
                    g = T if r.random() < .8 else t; h = 0; c = f'contenedor_{int(r.integers(1, 5))}'; ee, ss = e, s - 5 + k * 3.0
                    P(c, ee, ss, t, 0)
                    if r.random() < .4: P(f'contenedor_{int(r.integers(1, 5))}', ee + r.uniform(-.4, .4), ss, t, 2.6)
                if r.random() < .3: P('rampa_carga', e + 5.6, s - 5, rumbo(-1, 0), 0)
                self.ocupa((e - 4, e + 4, s - 7, s + 7), False)
        # muelle
        for e in (900, 990, 1160, 1250): ob('grua', e, 880, rumbo(0, 1), 9, 26)
        for e in np.arange(830, 1300, 24.): P('foco' if int(e) % 48 < 24 else 'bidones', e, 893, rumbo(0, -1), 0)
        for e, s in ((1140, 780), (1200, 780), (1140, 830), (1220, 740)): ob('nave' if s == 780 and e == 1200 else 'silos', e, s, t)
        self.batallas.append(('Muelle de las grúas', 1070, 850, 17, ['campeon', 'recluta'], 0))
        for a, b in (((770, 50), (770, 120)), ((770, 142), (770, 288)), ((770, 312), (770, 458)), ((770, 482), (770, 630)), ((772, 48), (1290, 48)), ((1294, 50), (1294, 540))): self.fila('valla', a, b, 0)
        for e, s in ((790, 230), (790, 560), (1284, 232), (1284, 420)): P('torre_electrica', e, s, 0, 0)
        for _ in range(520):
            e, s = r.uniform(780, 1285), r.uniform(56, 880); q = (e - 2, e + 2, s - 2, s + 2)
            if self.choca(q) or float(en(self.urbana, e, s)) < 1 or any(math.hypot(e - b[1], s - b[2]) < b[3] - 2 for b in self.batallas): continue
            P(['bidones', 'cajas', 'bobinas', 'basura', 'conos', 'carro', 'cajas', 'bidones', 'bobinas', 'cascotes'][int(r.integers(10))], e, s, r.random() * 6, 0); self.ocupa(q)
        # apilados junto a las naves y vía muerta que cruza el polígono
        for e, s, g in ((968, 90, t), (968, 100, t), (1180, 92, t), (1180, 102, t), (968, 165, t), (1172, 165, t), (968, 435, t), (1180, 440, t), (1040, 440, T), (1040, 520, t), (965, 640, t), (1180, 650, t), (1040, 100, t), (1180, 240, t), (880, 225, t), (880, 238, t), (1235, 300 + 25, T), (1090, 330, t), (1090, 400, t), (845, 440, t)):
            q = self.cuadro(e, s, 3, 7, g)
            if self.choca(q) or float(en(self.urbana, e, s)) < 3: continue
            P(f'contenedor_{int(r.integers(1, 5))}', e, s, g, 0); r.random() < .5 and P(f'contenedor_{int(r.integers(1, 5))}', e, s, g + r.uniform(-.06, .06), 2.6); self.ocupa(q)
        for k in range(62): P('rieles', 786 + 8 * k, 322, rumbo(1, 0), .02)

    # --- relleno de patios y jardines: nada cerca de lo ya puesto, de los caminos de losa ni del centro de un combate
    def hueco(self, q, e, s, r, losa=0):
        if float(en(self.losa, e, s)) < losa or float(en(self.m['camino'], e, s)) < r or float(en(self.m['agua'], e, s)) < 2 or any(math.hypot(e - b[1], s - b[2]) < b[3] * .72 for b in self.batallas): return False
        return all(math.hypot(e - a, s - b) > r + c for a, b, c in q)

    def cercanos(self, q):
        n = list(self.piezas); ancho = lambda t: 9 if t.startswith(('rampa', 'puente', 'salon', 'pagoda', 'homenaje', 'escalera')) else 5 if t.startswith(('muralla', 'torre', 'campanario', 'escalinata')) else 2.2
        return [(f[1], f[2], ancho(n[f[0]])) for f in self.filas if q[0] - 12 < f[1] < q[1] + 12 and q[2] - 12 < f[2] < q[3] + 12]

    def viste(self, q, tipos, n, semilla, y=None):
        r = np.random.default_rng(semilla); ya = self.cercanos(q)
        for _ in range(n * 3):
            if n <= 0: return
            e, s = r.uniform(q[0], q[1]), r.uniform(q[2], q[3])
            if self.hueco(ya, e, s, 2.0, -9): self.pon(tipos[int(r.integers(len(tipos)))], e, s, r.random() * 6.28, y); ya.append((e, s, 2.4)); n -= 1

    def siembra(self, q, tipos, n, semilla):
        r = np.random.default_rng(semilla); ya = self.cercanos(q); grandes = ('pino', 'cerezo', 'arce', 'ginkgo', 'cedro', 'seco')
        for _ in range(n):
            e, s = r.uniform(q[0], q[1]), r.uniform(q[2], q[3]); t = tipos[int(r.integers(len(tipos)))]; g = t in grandes
            if self.hueco(ya, e, s, 2.6 if g else .7, 1.0): self.arbol(t, e, s, .7 + .5 * r.random()); ya.append((e, s, 2.6 if g else .6))

    # ------------------------------------------------------------------ castillo
    def castillo(self):
        P = self.pon; c3, c2, c1, cm, cp = (PATIOS[k] for k in ('tercero', 'segundo', 'primero', 'mirador', 'poniente')); r = np.random.default_rng(4); S0, S1, E0, E1 = rumbo(0, -1), rumbo(0, 1), rumbo(-1, 0), rumbo(1, 0)
        def lienzo(a, b, y, cara, faltan=()):
            """Muralla de `a` a `b` por el borde de un patio; el adarve queda 8 m por encima de `y`."""
            l = math.dist(a, b); n = max(1, round(l / 12)); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); k = l / n / 12
            for j in range(n):
                if j in faltan: continue
                d = l * (j + .5) / n; P(['muralla', 'muralla_vieja', 'muralla'][int(r.integers(3))], a[0] + u[0] * d, a[1] + u[1] * d, cara, y, x=k * 1.004)
        y3, y2, y1 = c3[4], c2[4], c1[4]
        # tercer patio: entrada por levante, muros al sur y a poniente
        lienzo((1016, -933), (1094, -933), y3, S1, (3,)); P('muralla_rota', 1055 + 6.5, -933, S1, y3, x=1.07); lienzo((1106, -933), (1196, -933), y3, S1); P('torre', 1100, -933, S1, y3); P('torre_rota', 1012, -936, S1, y3); P('torre', 1200, -934, S1, y3)
        P('muralla_puerta', 1200, -978, E1, y3); lienzo((1200, -939), (1200, -969), y3, E1); lienzo((1200, -987), (1200, -1006), y3, E1); lienzo((1012, -941), (1012, -1006), y3, E0)
        P('rampa_castillo', 1040, -943, S1, y3); P('rampa_castillo', 1188, -939.5, E1, y3)
        # rampa de tierra al segundo patio y puente alto desde el adarve
        P('rampa_castillo', 1150, -1015.9, S0, y3, a=10 / 8); self.batallas.append(('Tercer patio', 1105, -968, 17, ['veterano', 'recluta', 'recluta'], y3))
        P('torre', 1088, -1016, S1, y2 - 8); P('puente_castillo_36', 1094, -973.6, S1, y3 + 8, z=76 / 36 * 0 + 1.0) if False else None
        # segundo patio
        lienzo((966, -1024), (1080, -1024), y2, S1, (4,)); lienzo((1160 - 3, -1106), (1160 - 3, -1034), y2, E1, (2,)); lienzo((963, -1106), (963, -1070), y2, E0); P('torre', 963, -1026, S1, y2); P('torre_rota', 1157, -1108, S1, y2); P('torre', 963, -1108, S1, y2)
        P('puente_castillo_36', 939, -1026 + 2, E0, y2 + 8, z=40 / 36); P('torre_rota', 916, -1024, S1, cp[4] + 8); P('muralla_vieja', 905, -1024 + 0, S1, cp[4] + 8, x=.9)
        P('rampa_castillo', 916, -1036.5 - 0, S1, cp[4], a=2); self.batallas.append(('Baluarte de poniente', 905, -1058, 12, ['recluta', 'recluta'], cp[4]))
        P('rampa_castillo', 1040, -1115.2, S0, y2, a=12 / 8); P('rampa_castillo', 985, -1034, S1, y2)
        self.batallas.append(('Patio de los Estandartes', 1070, -1066, 18, ['veterano', 'veterano', 'recluta'], y2))
        # mirador de levante, al otro lado del barranco
        P('puente_castillo_36', 1178, -1108, E1, y2 + 8, z=36 / 36); P('torre', 1200, -1108, S1, cm[4]); lienzo((1206, -1108), (1236, -1108), cm[4], S0); P('rampa_castillo', 1212, -1098.0, S0, cm[4])
        # primer patio y torre del homenaje
        P('homenaje', 1046, -1172, S1, y1); lienzo((990, -1202), (1097, -1202), y1, S0, (3,)); lienzo((988, -1196), (988, -1128), y1, E0); lienzo((1098, -1196), (1098, -1128), y1, E1, (1,)); P('torre_rota', 988, -1200, S1, y1); P('torre', 1098, -1200, S1, y1); P('torre_rota', 1098, -1126, S1, y1 - 2)
        P('rampa_castillo', 1000, -1192, S0, y1); self.batallas.append(('Torre del homenaje', 1062, -1138, 14, ['campeon'], y1))
        # puentes altos entre patios: del adarve del segundo a la torre del tercero, y del primero al segundo
        P('puente_castillo_26', 1100, -951.0 - 0, S0, y3 + 8, z=30 / 26 * 1.0) if False else None
        for e, s, y in ((1040, -990, y3), (1130, -950, y3), (1070, -1040, y2), (1000, -1080, y2), (1120, -1050, y2), (1010, -1150, y1), (1080, -1160, y1), (1220, -1130, cm[4]), (900, -1040, cp[4])): P('estandarte', e, s, S1, y); P('fogata', e + 3, s + 2, 0, y); P('cascotes', e - 5, s + 3, e, y)
        for e, s, y in ((1030, -962, y3), (1175, -960, y3), (990, -1050, y2), (1140, -1085, y2), (1015, -1135, y1)): P('pilar_roto', e, s, e, y); P('cajas', e + 6, s - 2, s, y)
        lienzo((988, -1123), (1033, -1123), y1, S1); lienzo((1048, -1123), (1090, -1123), y1, S1, (1,)); lienzo((1096, -1024), (1142, -1024), y2, S1); lienzo((1238, -1146), (1238, -1084), cm[4], E1, (2,)); lienzo((1190, -1148), (1234, -1148), cm[4], S0); lienzo((882, -1076), (882, -1014), cp[4], E0, (1,))
        # empedrado comido por la hierba, y lo que dejó el asedio
        via = lambda p, r_: np.maximum(distancia(p, 40) - r_ + fbm(14, 941, 3) * 4.5, -6)
        for p, r_ in (([(1200, -978), (1105, -968), (1040, -966)], 5), ([(1150, -970), (1150, -1034), (1070, -1066), (1040, -1108)], 5), ([(1040, -1126), (1062, -1138), (1046, -1160)], 5), ([(1104, -968), (1106, -968)], 15), ([(1069, -1066), (1071, -1066)], 16), ([(1061, -1138), (1063, -1138)], 13), ([(1212, -1086), (1214, -1130)], 5), ([(904, -1058), (906, -1058)], 10)): self.losa = np.minimum(self.losa, via(p, r_))
        for (e0, e1, s0, s1, c), n in ((c3, 46), (c2, 48), (c1, 26), (cm, 10), (cp, 10)):
            q = (e0 + 7, e1 - 7, s0 + 8, s1 - 8); self.viste(q, ['cascotes', 'cascotes', 'cascotes', 'pilar_roto', 'cajas', 'estandarte', 'carro', 'empalizada', 'tienda_campana', 'bloque', 'cascotes', 'fogata'], n, int(e0), c); self.siembra(q, ['seco', 'pino', 'zarza', 'mata', 'zarza', 'mata', 'helecho', 'roca_1', 'roca_2'], n * 3, int(e0) + 1)
        self.ocupa((872, 1262, -1240, -905), False); self.tapa[ventana(985, 1196, -1200, -936)] = False

    # ------------------------------------------------------------------ templos, lago y demás lugares
    def templos(self):
        P = self.pon; S1, S0, E1 = rumbo(0, 1), rumbo(0, -1), rumbo(1, 0); y = 92
        P('salon_mayor', -1060, -1140, S1, y); P('pagoda_alta', -1112, -1112, S1, y); P('campanario', -1008, -1108, S1, y); P('salon_menor', -1000, -1150, S1, y); P('torii_grande', -1060, -1058, S1, y); self.fila('tapia', (-1138, -1168), (-982, -1168), y); self.fila('tapia', (-1138, -1168), (-1138, -1054), y); self.fila('tapia', (-982, -1054), (-982, -1168), y); self.fila('tapia', (-1138, -1052), (-1068, -1052), y); self.fila('tapia', (-1052, -1052), (-982, -1052), y)
        for k in range(5): P('escalinata', -1060, -1047 + 10 * k * .88 , S1, 92 - 5.2 * (k + 1), a=1.04, z=.88)
        for k in range(8): P('escalinata', -1060, -971 + 9.5 * k, S1, 66 - 4 * (k + 1), a=.8, z=.95)
        for s in np.arange(-968, -900, 7.): P('torii', -1060, s, S1, 66 - 32 * (s + 976) / 76, x=1.75, a=1.25, z=1.3)
        for i in (-1, 1):
            for s in (-1092, -1078, -1066): P('farol_piedra', -1060 + i * 6, s, 0, y)
            P('guardian', -1060 + i * 7, -1056, S1, y); P('guardian', -1060 + i * 8, -978, S1, 66); P('farol_piedra', -1060 + i * 8, -998, 0, 66); P('campanario' if i < 0 else 'salon_menor', -1060 + i * 38, -1010, S1, 66); self.arbol('ginkgo', -1060 + i * 26, -1082, 1.1); self.arbol('cerezo', -1060 + i * 20, -1000, 1)
        self.losa = np.minimum(self.losa, np.minimum(np.minimum(rect(-1066, -1054, -1135, -1050, 0), rect(-1092, -1028, -1100, -1062, 2)), rect(-1084, -1036, -1036, -980, 2))); self.ocupa((-1142, -978, -1172, -972), False); self.ocupa((-1068, -1052, -1060, -890), False)
        self.batallas += [('Atrio de las Mil Gradas', -1060, -1082, 15, ['veterano', 'veterano'], 92), ('Descanso de la escalinata', -1060, -1004, 12, ['recluta', 'recluta'], 66)]
        # jardines de los dos templos
        for q, arboles, n in (((-1134, -986, -1164, -1058), ['pino', 'cerezo', 'arce', 'ginkgo', 'azalea', 'azalea', 'azalea', 'mata', 'roca_2', 'helecho'], 230), ((-1112, -1008, -1038, -978), ['cerezo', 'pino', 'azalea', 'azalea', 'mata', 'roca_1'], 90), ((-620, -512, 1062, 1192), ['arce', 'arce', 'cedro', 'azalea', 'azalea', 'mata', 'helecho', 'roca_2'], 170)): self.siembra(q, arboles, n, n)
        for q, n in (((-1130, -990, -1160, -1060), 16), ((-616, -516, 1066, 1188), 12)): self.viste(q, ['farol_piedra', 'farol_piedra', 'banco', 'estandarte'], n, n, None)
        # santuario del lago
        e, s, n = LAGO[0], LAGO[1], LAGO[3]; P('salon_menor', -1282, 142, E1, n + 1.4); P('torii_grande', -1205, 124, E1, n - 1.6); P('farol_piedra', -1254, 158, 0); P('farol_piedra', -1254, 132, 0); self.arbol('cerezo', -1290, 172, 1); self.arbol('pino', -1296, 118, .9); self.arbol('pino', -1190, 70, .8)
        for k in range(-6, 23): P('muelle_madera', -1057 - 8.0 * k - 4, 78 + 3.2 * k, rumbo(-1, .4), n + .75, z=1.07)
        self.batallas.append(('Santuario del Espejo', -1258, 146, 9, ['veterano'], n + 1.4)); [P('barca', a, b, c, n - .15) for a, b, c in ((-1100, 40, 1), (-1130, 210, 2.2), (-1340, 60, .4))]
        # templo de los arces, con estanque
        P('salon_mayor', -560, 1150 + 2, S1, 14) if False else P('salon_mayor', -566, 1140, S0 + math.pi, 14); P('pagoda_alta', -606, 1118, S1, 14); P('campanario', -522, 1122, S1, 14); P('torii', -590, 1062, S1, 14); P('torii_grande', -553, 1072, S1); self.ocupa((-622, -510, 1096, 1160), False); self.losa = np.minimum(self.losa, rect(-582, -548, 1090, 1170, 2)); self.batallas.append(('Templo de los Arces', -560, 1172, 12, ['veterano', 'recluta'], 14))
        for k in range(12): a = k / 12 * 6.283; self.arbol('arce', -560 + math.sin(a) * 58, 1130 + math.cos(a) * 52, .9 + .3 * AZAR.random())
        # cementerio
        r = np.random.default_rng(3)
        for i in range(13):
            for j in range(9):
                e, s = 1282 + i * 7.2 + r.uniform(-1, 1), -470 + j * 9 + r.uniform(-1, 1)
                if float(en(self.m['camino'], e, s)) < 2.5 or math.hypot(e - 1330, s + 440) < 14 or r.random() < .18: continue
                P(f'tumba_{int(r.integers(1, 5))}', e, s, S1 + r.uniform(-.12, .12), hunde=.05); r.random() < .16 and P('farol_piedra', e + 2, s + 1.5, 0); r.random() < .05 and self.arbol('seco', e + 3, s - 3, .9)
        P('salon_menor', 1352, -486, S1); self.allana(1352, -486, 16, 16, S1, self.alto(1352, -486)); P('torii', 1330, -392, S1); self.batallas.append(('Mil Linternas', 1330, -440, 13, ['veterano', 'recluta', 'recluta'], None)); self.ocupa((1276, 1376, -500, -396), False)
        # llano de los estandartes
        r = np.random.default_rng(14)
        for _ in range(70): a, d = r.random() * 6.283, 24 + 110 * r.random() ** .7; e, s = 480 + math.sin(a) * d, 1320 + math.cos(a) * d; self.seco(e, s) and P(['estandarte', 'estandarte', 'estandarte', 'cascotes', 'carro', 'empalizada'][int(r.integers(6))], e, s, r.random() * 6.3)
        for e, s, g in ((430, 1370, 1), (445, 1390, 2), (520, 1380, 4), (540, 1290, 5), (420, 1262, .4)): P('tienda_campana', e, s, g); P('fogata', e + 6, s - 2, 0)
        self.batallas.append(('Llano de los Estandartes', 480, 1322, 24, ['campeon', 'veterano', 'recluta', 'recluta'], None))
        # cantera
        for e, s, g, h in ((112, -1300, 0, None), (232, -1290, 3.1, None), (160, -1232, 1.57, None)): P('andamio', e, s, g)
        for k in range(9): P('rieles', 120 + 8 * k * .98, -1262 - 1.2 * k, rumbo(1, -.12))
        for e, s in ((128, -1262), (171, -1268)): P('vagoneta', e, s, rumbo(1, -.12))
        r = np.random.default_rng(5)
        for _ in range(26): a, d = r.random() * 6.283, 50 + 60 * r.random(); e, s = 170 + math.sin(a) * d * 1.2, -1310 + math.cos(a) * d; float(en(self.m['camino'], e, s)) > 3 and P('bloque', e, s, r.random() * 3, hunde=.1)
        self.batallas.append(('Cantera de Kuro', 160, -1246, 12, ['veterano', 'recluta', 'recluta'], None))
        # termas
        for e, s, g in ((-420, -1112, S1), (-436, -1118, S1 + .5), (-404, -1118, S1 - .5), (-392, -1160, S0), (-452, -1118, 1)): P('tarima', e, s, g)
        P('casa_4', -440, -1088, S0 + math.pi); P('casa_3', -398, -1090, S1); self.fila('valla_bambu', (-470, -1100), (-470, -1140)); self.fila('valla_bambu', (-374, -1100), (-374, -1130)); [P('farol_piedra', a, b, 0) for a, b in ((-430, -1150), (-406, -1146), (-442, -1122), (-383, -1141))]; self.ocupa((-460, -380, -1110, -1076), False)
        # aldea de pescadores y faro
        for k in range(9): P('muelle_madera', -125, 1612 + 8 * k, S1, -4.6)
        for k in range(4): P('muelle_madera', -133 - 8 * k, 1652, rumbo(-1, 0), -4.6); P('muelle_madera', -117 + 8 * k, 1676, rumbo(1, 0), -4.6)
        for e, s, g in ((-148, 1660, 0), (-140, 1690, 1.4), (-108, 1662, 3), (-90, 1684, .4), (-60, 1640, 2), (-200, 1650, 5)): P('barca', e, s, g, -6.15)
        for e, s in ((-150, 1604), (-100, 1604), (-90, 1596), (-165, 1598)): P('redes', e, s, AZAR.random() * 3); P('cajas', e + 5, s, 1)
        self.batallas.append(('Embarcadero', -125, 1590, 10, ['recluta', 'recluta'], None))
        P('faro', 1512, 1016, S1); P('casa_1', 1486, 1026, S1); self.allana(1486, 1026, 12, 10, S1, self.alto(1486, 1026)); self.batallas.append(('Cabo del Faro', 1500, 990, 9, ['veterano'], None)); self.ocupa((1476, 1522, 1004, 1036), False)
        # molinos junto al agua y bosque de torii entre los cedros
        for e, s, g in ((-520, -455, S1), (-1040, 285, S0 + math.pi)): self.allana(e, s, 9, 8, g, self.alto(e, s)); P('molino', e, s, g); self.ocupa((e - 6, e + 6, s - 6, s + 6))
        l = self.m['lineas']['Camino de los Cedros']['puntos']
        for i in range(34, 84, 2): t = l[i + 1, :2] - l[i - 1, :2]; float(en(self.m['agua'], l[i, 0], l[i, 1])) > 3 and P('torii', l[i, 0], l[i, 1], rumbo(*t), l[i, 2], x=2.15, a=1.3, z=1.3)
        l = self.m['lineas']['Senda del Bambú']['puntos']
        for i in range(20, len(l) - 20, 14): t = l[i + 1, :2] - l[i - 1, :2]; P('torii', l[i, 0], l[i, 1], rumbo(*t), l[i, 2], x=2, a=1.2, z=1.2)
        self.batallas += [('Claro del Bambú', -1090, -470, 10, ['veterano', 'recluta'], None), ('Paso de los Cedros', -200, -800, 9, ['recluta', 'recluta'], None), ('Plaza del Molino', -655, -440, 8, ['recluta', 'recluta'], None), ('Eras de la Vega', -860, 560, 9, ['recluta', 'recluta'], None), ('Cima de los Faroles', 400, -868, 9, ['veterano'], None), ('Plaza del Dique', 210, 850, 9, ['recluta', 'veterano'], None)]
        # arrozales: bancales inundados alrededor de la vega
        d = np.hypot((E + 830) / 1.35, S - 680) - 210 + fbm(130, 921, 3) * 40; d = np.maximum(d, 14 - self.m['agua']); u, v = (E * .94 + S * .34) / 34, (S * .94 - E * .34) / 26; lin = np.minimum(np.abs(u - np.round(u)) * 34, np.abs(v - np.round(v)) * 26)
        self.campo = (d < 0) & (self.m['camino'] > 4) & ~self.tapa; cota = 1.4 + .5 * np.round(ruido(90, 931) * 2); dentro = self.campo & (lin > 1.9)
        k = suave(0, 14, -d) * suave(4, 9, self.m['camino']); self.m['h'] = np.where(self.campo, mezcla(self.m['h'], 1.16 + .62 * suave(3.0, .4, lin), k), self.m['h']); lleno = dentro & (k > .9); self.m['nivel'] = np.where(self.campo & (k > .25), 1.38, self.m['nivel']); self.arroz = lleno

    def seco(self, e, s): return float(en(self.m['agua'], e, s)) > 3 and float(en(self.m['camino'], e, s)) > 1 and self.alto(e, s) > MAR + 1

    # ------------------------------------------------------------------ lo que crece
    def arbol(self, tipo, e, s, k=1): self.plantas.append((tipo, e, s, k, AZAR.random())) if hasattr(self, 'plantas') else setattr(self, 'plantas', [(tipo, e, s, k, AZAR.random())])

    def bosque(self):
        m = self.m; h = m['h']; gy, gx = np.gradient(h, PASO); pende = np.hypot(gx, gy); tupido = suave(-.10, .30, fbm(210, 951, 4)); r = np.random.default_rng(99); cerca = lambda e, s, d, ch: 1 - suave(d * .7, d, np.hypot(ch[0] - e, ch[1] - s))
        def rejilla(paso, azar):
            a = np.arange(-LADO / 2 + 6, LADO / 2 - 6, paso); e, s = np.meshgrid(a, a); e = (e + r.uniform(-azar, azar, e.shape)).ravel(); s = (s + r.uniform(-azar, azar, s.shape)).ravel(); y = en(h, e, s); q = (y > MAR + 1.2) & (en(m['ciudad'], e, s) > 4) & (en(m['agua'], e, s) > 1.4) & (en(m['camino'], e, s) > 1.6) & (en(self.urbana, e, s) > 1.5) & (en(self.losa, e, s) > 1) & (en(self.hierro, e, s) > 3) & (en(self.tapa.astype(np.float32), e, s) < .05) & (en(self.arroz.astype(np.float32), e, s) < .05)
            e, s, y = e[q], s[q], y[q]; libre = np.array([not self.choca((a - 1.3, a + 1.3, b - 1.3, b + 1.3)) for a, b in zip(e, s)]); return e[libre], s[libre], y[libre]
        e, s, y = rejilla(6.0, 2.7); p = en(pende, e, s); t = en(tupido, e, s); ch = (e, s); agua = en(m['agua'], e, s); cam = en(m['camino'], e, s); cl = r.random(len(e)); az = r.random(len(e)); rodal = en(ruido(64, 961), e, s) * .5 + .5; tier = en(m['tierra'], e, s)
        Z = lambda k, d: cerca(ZONAS[k][1], ZONAS[k][2], d, ch); claro = sum(Z(k, d) * f for k, d, f in (('arrozales', 330, .8), ('estandartes', 210, .95), ('tumbas', 130, .75), ('cantera', 170, .8), ('dique', 260, .6), ('molino', 260, .55), ('faroles', 260, .5), ('faro', 160, .7), ('pescadores', 180, .7), ('castillo', 250, .55)))
        dens = np.clip((.18 + .74 * t) * (1 - np.clip(claro, 0, .97)), 0, 1); dens = np.maximum(dens, np.maximum(Z('bambu', 280) * .92, np.maximum(Z('cedros', 260) * .85, Z('arces', 170) * .6))); dens *= 1 - suave(.75, 1.15, p); dens *= np.where(tier < 40, .35, 1) * (1 - .9 * suave(150, 210, y)); q = cl < dens; tipos = np.full(len(e), 'haya', dtype='<U8')
        norte = suave(-420, -780, s); alto = suave(30, 80, y)
        tipos = np.select([(Z('bambu', 280) > .25) & (az < .9 * Z('bambu', 280) + .1), Z('estandartes', 260) + Z('tumbas', 160) > .4, Z('arces', 260) > .1, (agua < 13) & (az < .55), (tier < 60) & (az < .7), (alto > .5) & (az < .8), norte > rodal, (rodal < .34), rodal < .52, rodal < .66, rodal < .78],
                          ['bambu', 'seco', 'arce', 'sauce', 'pino', 'abeto', 'cedro', 'haya', 'cerezo', 'arce', 'pino'], 'ginkgo'); tipos = np.where((tipos == 'cedro') & (az < .25), 'abeto', tipos); tipos = np.where((Z('arces', 260) > .1) & (az > .8), 'cedro', tipos); tipos = np.where((Z('castillo', 330) > .2) & (az < .75), 'pino', tipos)
        for a in np.nonzero(q)[0]: self.plantas.append((tipos[a], e[a], s[a], .78 + .5 * r.random(), r.random()))
        self.sombra = np.zeros((N, N), np.float32); pe = np.array([x[1] for x in self.plantas]); ps = np.array([x[2] for x in self.plantas]); np.add.at(self.sombra, (np.clip(((ps + LADO / 2) / PASO + .5).astype(int), 0, N - 1), np.clip(((pe + LADO / 2) / PASO + .5).astype(int), 0, N - 1)), 1.0); self.sombra = np.clip(difumina(self.sombra, 3) * 9, 0, 1)
        # sotobosque
        e, s, y = rejilla(4.6, 2.2); ch = (e, s); so = en(self.sombra, e, s); p = en(pende, e, s); agua = en(m['agua'], e, s); cl = r.random(len(e)); az = r.random(len(e)); cam = en(m['camino'], e, s)
        q = cl < np.where(agua < 4, .5, .15 + .32 * so + .16 * suave(9, 2, cam) + .34 * suave(.25, .6, en(ruido(26, 981), e, s)) * (1 - so)) * (1 - suave(.8, 1.2, p)) * (1 - .8 * suave(120, 190, y)); tipos = np.select([(agua < 4) & (y < 20), (so > .3) & (az < .5), az < .72, az < .82], ['junco', 'helecho', 'mata', 'azalea'], 'zarza')
        for a in np.nonzero(q)[0]: self.plantas.append((tipos[a], e[a], s[a], .7 + .6 * r.random(), r.random()))
        # arroz en hileras
        a = np.arange(-1300, -400, 1.25); b = np.arange(380, 1000, 1.9); ee, ss = np.meshgrid(a, b); ee = (ee + r.uniform(-.2, .2, ee.shape)).ravel(); ss = ss.ravel(); q = en(difumina(self.arroz.astype(np.float32), 1), ee, ss) > .93; q &= en(ruido(70, 971), ee, ss) > -.25
        for a, b in zip(ee[q], ss[q]): self.plantas.append(('arroz', a, b, 1.5 + .45 * r.random(), r.random()))
        # rocas: laderas, orillas y costa
        e, s, y = rejilla(9, 4.2); p = en(pende, e, s); agua = en(m['agua'], e, s); tier = en(m['tierra'], e, s); cl = r.random(len(e)); az = r.random(len(e)); cam = en(m['camino'], e, s)
        q = cl < .03 + .36 * suave(.45, 1.0, p) + .22 * (agua < 5) + .28 * (tier < 34)
        for a in np.nonzero(q)[0]:
            grande = p[a] > .7 and cam[a] > 14; t = ['penasco_1', 'penasco_2', 'aguja', 'roca_3', 'roca_3'][int(az[a] * 5)] if grande and az[a] < .8 else f'roca_{1 + int(az[a] * 3.99)}'
            if t == 'roca_3' and cam[a] < 5: t = 'roca_2'
            self.plantas.append((t, e[a], s[a], .7 + .7 * r.random(), r.random()))

    # ------------------------------------------------------------------ luz que baña el suelo
    def luces(self):
        L = np.zeros((N, N, 3), np.float32); lista = list(self.piezas.values()); total = 0
        for (i, e, s, y, t, x, a, z, _) in self.filas:
            for (lx, ly, lz, cr, cg, cb, f, alc) in lista[i].luces:
                de, ds = gira(t, lx * x, lz * z); pe, ps = e + de, s + ds; h = self.alto(pe, ps); arriba = y + ly * a - h; f2 = f * max(.12, 1 - max(0, arriba - 5) / 16); v = ventana(pe - alc, pe + alc, ps - alc, ps + alc); q = np.clip(1 - ((E[v] - pe) ** 2 + (S[v] - ps) ** 2) / alc ** 2, 0, 1) ** 2; L[v] += q[..., None] * np.array([cr, cg, cb], np.float32) * f2 * .42; total += 1
        self.n_luces = total; return L


def compone(m, piezas):
    t = Trazado(m, piezas); t.plantas = []; t.red_urbana(); t.viaducto(); t.edificios(); t.mobiliario(); t.industria(); t.castillo(); t.caminos(); t.templos(); t.barrios(); t.bosque(); return t
