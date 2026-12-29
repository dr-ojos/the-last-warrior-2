"""Reparte la Capital del Dragón: laderas y barrio alto, puente, manzanas con su perfil de alturas, trenes, autopista, combates y descansos."""
import math
import numpy as np
from mundo_base import *
from mundo_trazado import Trazado, gira
from dragon_trazado import Senda
from capital_kit import ALTOS, BAJOS, MEDIDAS, MEDIOS, TORRES
from capital_relieve import AIRE, ANCHAS, CALLE, CALLES_VIA, CANAL, CAPITULOS, COMBATES, CUMBRE, EV, EXPLANADAS, SV, VIA_TREN, rumbo
S1 = rumbo(0, 1); ACERA = 3.4
CARAS = {'n': (0, 1), 's': (0, -1), 'e': (-1, 0), 'o': (1, 0)}                 # lado de la manzana y hacia dónde mira su fachada… al norte de la calle se mira al sur
DIAGONALES = [((240, -120), (730, -540)), ((1150, -120), (1620, 420)), ((1240, -930), (1620, -540)), ((330, -930), (640, -620))]      # avenidas que cortan la cuadrícula
ancho = lambda eje, v: ANCHAS.get((eje, v), 4.2)
PLAZAS = [(e, s, r + 3) for _, e, s, r, _, _ in COMBATES if 60 < e and s > -400] + [(540, 478, 25), (330, 60, 14), (900, -200, 15)]
SOLARES = [(870, 1022, -800, -652), (1206, 1274, -856, -784), (514, 566, 262, 300), (676, 744, 84, 124), (-34, 52, -8, 30)]      # torre, rascacielos final, templo, estación y noria


class Capital(Senda):
    def __init__(self, m, piezas):
        super().__init__(m, piezas); self.perfil = []; self.azar = np.random.default_rng(1964); self.fijas = []
        # tope: hasta qué cota puede subir algo sin tapar la ruta. Al sur de la calle se edifica bajo; bajo la autopista, por debajo del tablero
        n = 512; self.tope = np.full((n, n), 1e3); e = np.arange(n) * 8 - LADO / 2; ee, ss = np.meshgrid(e, e); vias = [np.column_stack([m['ruta'][k] for k in 'esy'])[::2]] + [l['puntos'][::2] for k, l in m['lineas'].items() if k in CALLES_VIA]
        for v in vias:
            for a, b, y in v:
                if a < -100: continue
                w = (np.abs(ee - a) < 9.5) & (ss > b - 4) & (ss < b + 74); self.tope = np.where(w, np.minimum(self.tope, y + 2.8 + np.maximum(0, ss - b) * .64), self.tope)
                if y > 12: w = np.hypot(ee - a, ss - b) < 26; self.tope = np.where(w, np.minimum(self.tope, y - 5), self.tope)
    def techo(self, e, s): return float(self.tope[int(np.clip((s + LADO / 2) / 8, 0, 511)), int(np.clip((e + LADO / 2) / 8, 0, 511))])
    def libre(self, e, s, r=1.): return float(en(self.m['camino'], e, s)) > min(r, 2) and float(en(self.m['agua'], e, s)) > 2 and not self.choca((e - 1, e + 1, s - 1, s + 1)) and all(math.hypot(e - b[1], s - b[2]) > b[3] - 1 for b in COMBATES)

    # ------------------------------------------------------------------ calles
    def funde(self):
        """Une manzanas de dos en dos lejos de la ruta: salen calles en T y bloques largos, no un damero."""
        r = np.random.default_rng(7); ni, nj = len(EV) - 1, len(SV) - 1; self.cerradas = {}; self.union = {}; usada = set(); lista = [(i, j) for i in range(ni) for j in range(nj)]; r.shuffle(lista)
        for i, j in map(tuple, lista):
            for eje in (['v', 'h'] if r.random() < .5 else ['h', 'v']):
                o = (i + 1, j) if eje == 'v' else (i, j + 1)
                if o[0] >= ni or o[1] >= nj or (i, j) in usada or o in usada or r.random() < .30: continue
                v, x0, x1 = (EV[o[0]], SV[j], SV[j + 1]) if eje == 'v' else (SV[o[1]], EV[i], EV[i + 1]); m = (v, (x0 + x1) / 2) if eje == 'v' else ((x0 + x1) / 2, v)
                if ancho(eje, v) >= 7 or (eje == 'h' and v in (150, 60, 330)) or float(en(self.m['d0'], *m)) < 48 or any(math.hypot(m[0] - e, m[1] - s) < q + 40 for e, s, q in PLAZAS) or abs(m[1] - 215) < 45: continue
                self.cerradas.setdefault((eje, v), []).append((x0, x1)); self.union[i, j] = o; usada |= {(i, j), o}; break
    def abierta(self, eje, v, x): return not any(a + ancho('h' if eje == 'v' else 'v', a) - .5 < x < b - ancho('h' if eje == 'v' else 'v', b) + .5 for a, b in self.cerradas.get((eje, v), []))
    def tramos_calle(self, eje, v):
        otra = SV if eje == 'v' else EV; oa = 'h' if eje == 'v' else 'v'; x = otra[0] - 8; r = []
        for a, b in sorted(self.cerradas.get((eje, v), [])): r.append((x, a + ancho(oa, a))); x = b - ancho(oa, b)
        return [*r, (x, otra[-1] + 8)]
    def lejos_diagonal(self, q, d):
        for (a, b), (c, e) in DIAGONALES:
            l = math.hypot(c - a, e - b); u, v = (c - a) / l, (e - b) / l
            t = [((x - a) * u + (y - b) * v, (x - a) * v - (y - b) * u) for x in (q[0], (q[0] + q[1]) / 2, q[1]) for y in (q[2], (q[2] + q[3]) / 2, q[3])]
            if max(n for _, n in t) > -d and min(n for _, n in t) < d and max(k for k, _ in t) > 0 and min(k for k, _ in t) < l: return False
        return True

    def calles_(self):
        h = self.m['h']; urb = np.full((N, N), 1e3, np.float32); s0, sr = CANAL
        self.funde()
        for v in EV:
            for a, b in self.tramos_calle('v', v): urb = np.minimum(urb, np.maximum(np.abs(E - v) - ancho('v', v), np.maximum(a - S, S - b)))
        for v in SV:
            for a, b in self.tramos_calle('h', v): urb = np.minimum(urb, np.maximum(np.abs(S - v) - ancho('h', v), np.maximum(a - E, E - b)))
        for (a, b), (c, e) in DIAGONALES: l = math.hypot(c - a, e - b); u, w = (c - a) / l, (e - b) / l; k = (E - a) * u + (S - b) * w; urb = np.minimum(urb, np.maximum(np.abs((E - a) * w - (S - b) * u) - 6, np.maximum(-k, k - l)))
        for e, s, r in PLAZAS: urb = np.minimum(urb, np.hypot(E - e, S - s) - r + 1)
        for v in EV: p = (np.abs(E - v) < ancho('v', v) + 3) & (np.abs(S - s0) < sr + 5); h = np.where(p, CALLE, h); self.m['agua'] = np.where(p, 6, self.m['agua'])     # puentes del canal, macizos
        self.m['h'] = h.astype(np.float32); seco = (self.m['ciudad'] > .5) & (h > 5.5); self.urbana = np.where(seco, urb, 1e3).astype(np.float32); self.campo = seco; self.seco = seco
        for q in SOLARES: self.ocupa(q, False)
        for e, s, r in PLAZAS: self.ocupa((e - r, e + r, s - r, s + r), False)
        self.ocupa((EV[0] - 120, EV[-1] + 90, VIA_TREN - 8, VIA_TREN + 8), False); self.ocupa((-200, 1900, s0 - sr - 2, s0 + sr + 2), False)

    def zona(self, e, s):
        if s > 175 and e < 720: return 'faroles'
        if s > 175: return 'ribera'
        if e > 590 and s > -245 and e < 1000: return 'neon'
        if s > -245 and e >= 1000 or s > 0 or e < 200: return 'centro'
        if -470 < s and 860 < e < 1300: return 'cruce'
        return 'altos'
    REPARTO = dict(faroles=([*BAJOS, 'machiya', 'machiya', 'machiya', *MEDIOS[:2]], .0), ribera=([*BAJOS, *MEDIOS, *ALTOS[:3]], .05), neon=([*MEDIOS, *MEDIOS, *BAJOS[4:], *ALTOS[:2]], .10), centro=([*MEDIOS, *ALTOS, *BAJOS[:3]], .22), cruce=([*ALTOS, *MEDIOS], .60), altos=([*ALTOS, *MEDIOS[3:]], .62))

    def edifica(self, tipo, e, s, t):
        a, f, H = MEDIDAS[tipo]; lejos = math.hypot(e - 1240, s + 820); suerte = (abs(e * 7.13 + s * 3.77) % 1.); alza = 1.
        if tipo in TORRES and H >= 108 and 60 < lejos < 640 and suerte < .72: alza = min(2.05, (206 + 74 * suerte) / H); H *= alza          # alrededor de la azotea final asoman las coronas de otras torres
        q = self.cuadro(e, s, a - .3, f - .3, t); x = [self.techo(u, v) for u in (q[0], e, q[1]) for v in (q[2], s, q[3])]
        if CALLE + H + (3 if H < 22 else 0) > min(x) or not self.lejos_diagonal(q, 8.5) or self.choca(q) or not self.seco[int((s + LADO / 2) / PASO), int((e + LADO / 2) / PASO)]: return False
        self.pon(tipo, e, s, t, CALLE, a=alza); self.ocupa(q, False)
        if H > 22: self.perfil.append((e, s, CALLE, a, f, H, t, self.azar.random()))
        return True

    def manzanas(self):
        r = self.azar; maq = ['edificio_machiya2_1', 'edificio_machiya2_2', 'edificio_machiya3_3', 'edificio_machiya3_5']; MEDIDAS.update({n: (self.piezas[n].ancho + .6, self.piezas[n].fondo + 1, self.piezas[n].plantas * 3.4 + 1) for n in maq})
        for i in range(len(EV) - 1):
            for j in range(len(SV) - 1):
                if (i, j) in self.union.values(): continue
                k, l = self.union.get((i, j), (i, j)); e0, e1, s0, s1 = EV[i] + ancho('v', EV[i]) + ACERA, EV[k + 1] - ancho('v', EV[k + 1]) - ACERA, SV[j] + ancho('h', SV[j]) + ACERA, SV[l + 1] - ancho('h', SV[l + 1]) - ACERA; ce, cs = (e0 + e1) / 2, (s0 + s1) / 2; w, d = e1 - e0, s1 - s0; tipos, torre = self.REPARTO[self.zona(ce, cs)]
                if min(w, d) < 12: continue
                if r.random() < torre and d > 33 and w > 40:                      # dos rascacielos por manzana, con su plaza
                    n = max(1, int(w // 38)); puestas = 0
                    for q in range(n):
                        e = e0 + w * (q + .5) / n
                        for _ in range(6):
                            t = TORRES[int(r.integers(len(TORRES)))]
                            if MEDIDAS[t][0] < w / n - 1 and MEDIDAS[t][1] < d and self.edifica(t, e, s1 - MEDIDAS[t][1] / 2 - (4 if d > 44 else .5), S1): puestas += 1; break
                    if puestas:
                        for q in range(6): self.planta_('ginkgo', e0 + w * (q + .5) / 6, s1 - 1.0, .55)
                        if d > 62: self.hilera(tipos, e0, e1, s0, 'n_', r, maq)
                        continue
                self.hilera(tipos, e0, e1, s1, 'n', r, maq); self.hilera(tipos, e0, e1, s0, 's', r, maq)
                self.hilera(tipos, s0 + 15.5, s1 - 15.5, e0, 'o', r, maq); self.hilera(tipos, s0 + 15.5, s1 - 15.5, e1, 'e', r, maq)
    def hilera(self, tipos, a, b, borde, lado, r, maq):
        """Edificios pegados a la acera de un lado de la manzana, hasta llenarlo."""
        t = {'n': S1, 's': rumbo(0, -1), 'n_': rumbo(0, -1), 'o': rumbo(-1, 0), 'e': rumbo(1, 0)}[lado]; x = a; antes = ''
        while x < b - 7.5:
            hecho = False
            for k in range(9):
                n = tipos[int(r.integers(len(tipos)))] if k < 5 else BAJOS[int(r.integers(8))]; n = maq[int(r.integers(4))] if n == 'machiya' else n; w, f, H = MEDIDAS[n]
                if x + w > b + .5 or (n == antes and k < 6): continue
                m = x + w / 2; e, s = {'n': (m, borde - f / 2), 's': (m, borde + f / 2), 'n_': (m, borde + f / 2), 'o': (borde + f / 2, m), 'e': (borde - f / 2, m)}[lado]
                if self.edifica(n, e, s, t): antes = n; x += w + .25 + (r.random() < .16) * 2.2; hecho = True; break
            if not hecho: x += 4

    # ------------------------------------------------------------------ calle por calle
    def planta_(self, tipo, e, s, k=1.): self.plantas.append((tipo, e, s, k, self.azar.random()))
    def mobiliario_(self):
        r = self.azar; P = self.pon; cerca = lambda e, s: float(en(self.m['d0'], e, s)); y = CALLE
        for eje, lista, otra in (('v', EV, SV), ('h', SV, EV)):
            for v in lista:
                w = ancho(eje, v); a, b = otra[0], otra[-1]; punto = lambda x, d: (v + d, x) if eje == 'v' else (x, v + d); largo = rumbo(0, 1) if eje == 'v' else rumbo(1, 0); x = a + 6; k = 0
                while x < b:
                    cruza = min(abs(x - o) - ancho('h' if eje == 'v' else 'v', o) for o in otra) if self.abierta(eje, v, x) else 0; e, s = punto(x, 0); k += 1; x += 7.5
                    if cerca(e, s) > 175 or cruza < 7 or not self.seco[int((s + LADO / 2) / PASO), int((e + LADO / 2) / PASO)] or any(math.hypot(e - q[0], s - q[1]) < q[2] + 5 for q in PLAZAS) or (870 < e < 1022 and -800 < s < -652): continue
                    if w >= 5 and k % 3 == 0: P('trazos', e, s, largo, y)
                    for lado in (-1, 1):
                        g = self.azar.random(); fe, fs = punto(x - 7.5, lado * (w + .7)); t = rumbo(-lado, 0) if eje == 'v' else rumbo(0, -lado)
                        if (k + (lado > 0) * 2) % 4 == 0: P('luminaria', fe, fs, t, y)
                        elif g < .34: self.planta_('ginkgo' if self.zona(e, s) != 'faroles' else 'cerezo', fe, fs, .50 + .12 * r.random())
                        elif g < .42: P('bicis', *punto(x - 7.5, lado * (w + 1.2)), t, y)
                        elif g < .50: P('expendedora', *punto(x - 7.5, lado * (w + ACERA - .55)), t, y)
                        elif g < .54: P('jardinera', fe, fs, t, y)
                        if w >= 4 and r.random() < (.40 if self.zona(e, s) != 'faroles' else .12): c = f'coche_{1 + int(r.integers(7))}'; P(c, *punto(x - 6.4, lado * (w - 1.25)), largo + (math.pi if (lado > 0) == (eje == 'v') else 0), y)
        for a in EV:
            for b in SV:
                if cerca(a, b) > 190 or not self.seco[int((b + LADO / 2) / PASO), int((a + LADO / 2) / PASO)] or any(math.hypot(a - q[0], b - q[1]) < q[2] for q in PLAZAS) or (870 < a < 1022 and -800 < b < -652): continue
                wv, wh = ancho('v', a), ancho('h', b)
                for l in (-1, 1): self.abierta('v', a, b + l * (wh + 9)) and P('cebra', a, b + l * (wh + 3.2), S1, y, x=wv / 6.2); self.abierta('h', b, a + l * (wv + 9)) and P('cebra', a + l * (wv + 3.2), b, rumbo(1, 0), y, x=wh / 6.2)
                if max(wv, wh) >= 5: P('semaforo', a - wv - .8, b - wh - .8, rumbo(1, 0), y); P('semaforo', a + wv + .8, b + wh + .8, rumbo(-1, 0), y)
        for (a, b), (c, e) in DIAGONALES:                                           # las diagonales, con su arbolado
            l = math.hypot(c - a, e - b); u, w = (c - a) / l, (e - b) / l
            for k in np.arange(14, l - 10, 11):
                q = a + u * k, b + w * k
                if min(min(abs(q[0] - v) - ancho('v', v) for v in EV), min(abs(q[1] - v) - ancho('h', v) for v in SV)) < 5: continue
                P('trazos', *q, rumbo(u, w), y, z=.5)
                for l_ in (-1, 1): p = q[0] - w * 7.2 * l_, q[1] + u * 7.2 * l_; self.choca((p[0] - 1, p[0] + 1, p[1] - 1, p[1] + 1)) or self.planta_('ginkgo', *p, .58)

    def solares(self):
        """Donde no cupo un edificio hay un jardín de barrio: árboles, farolillos, máquinas y bicicletas."""
        r = np.random.default_rng(515); a = np.arange(-LADO / 2 + 20, LADO / 2 - 20, 8.5)
        for e0 in a[a > -140]:
            for s0 in a:
                e, s = e0 + r.uniform(-2.2, 2.2), s0 + r.uniform(-2.2, 2.2); g = r.random()
                if float(en(self.m['d0'], e, s)) > 190 or float(en(self.urbana, e, s)) < 5.5 or float(en(self.via, e, s)) < 9 or float(en(self.plaza_, e, s)) < 4 or (870 < e < 1022 and -800 < s < -652) or any(math.hypot(e - q[0], s - q[1]) < q[2] + 5 for q in PLAZAS) or self.choca((e - 2.6, e + 2.6, s - 2.6, s + 2.6)): continue
                if g < .52: self.planta_(['cerezo', 'ginkgo', 'arce', 'cerezo', 'haya'][int(r.integers(5))], e, s, .62 + .26 * r.random())
                elif g < .66: self.pon('farolon', e, s, S1, CALLE, a=.8, x=.8, z=.8)
                elif g < .78: self.pon('jardinera', e, s, S1 if r.random() < .5 else rumbo(1, 0), CALLE)
                elif g < .84: self.pon('expendedora', e, s, S1, CALLE)
                elif g < .90: self.pon('bicis', e, s, S1, CALLE)

    def tren(self):
        x = 652 - 24 * 29; e1 = EV[-1] + 80
        while x < e1:
            if 676 < x + 12 < 744: pass
            self.pon('via', x + 12, VIA_TREN, rumbo(1, 0), CALLE); x += 24
            if float(en(self.urbana, x, VIA_TREN)) > .9 and self.seco[int((VIA_TREN + LADO / 2) / PASO), int((min(x, 2000) + LADO / 2) / PASO)]: self.pon('via_pilar', x, VIA_TREN, rumbo(1, 0), CALLE)
        self.pon('estacion', 710, VIA_TREN, rumbo(1, 0), CALLE)

    # ------------------------------------------------------------------ puente y autopista
    def volado(self):
        P = self.pon
        for nombre, a, b, c, d, y0, y1 in self.m['ruta']['teselas']:
            alza = abs(y1 - y0); sube = y1 >= y0; m = ((a + c) / 2, (b + d) / 2); l = math.dist((a, b), (c, d)); base = 'puente' if nombre == 'puente' else 'pista'; abierta = any(math.hypot(m[0] - e, m[1] - s) < r + 7.2 and y > 20 for _, e, s, r, y, _ in COMBATES); cod = {0: '0', .5: '05', 1: '1', 1.5: '15', 2: '2'}[round(alza * 2) / 2]
            P(f'{base}_{cod}{"x" if abierta else ""}', *m, rumbo(c - a, d - b) if sube else rumbo(a - c, b - d), min(y0, y1), z=l / 12)
        for e in (-580, -180): P('puente_torre', e, 150, rumbo(1, 0), 38)
        P('puente_cable', -380, 150, rumbo(1, 0), 38); P('puente_cable_lado', -646, 150, rumbo(-1, 0), 38); P('puente_cable_lado', -114, 150, rumbo(1, 0), 38)
        for k in range(3): P('puente_torre', -10 + k * 0, 150, rumbo(1, 0), 38) if False else None
        for n, tipo in ((2, 'plaza_puente'), (6, 'plaza_pista'), (7, 'plaza_pista')):
            _, e, s, r, y, _ = COMBATES[n]; P(tipo, e, s, 0, y); R = r + (2.1 if n == 2 else 3.0); m = round(6.2832 * R / 3.1)
            for k in range(m):
                a = (k + .5) / m * 6.2832; pe, ps = e + math.sin(a) * R, s + math.cos(a) * R; i = int(np.argmin(np.hypot(self.R[:, 0] - pe, self.R[:, 1] - ps)))
                if math.hypot(self.R[i, 0] - pe, self.R[i, 1] - ps) > 7.0: P('valla_luz', pe, ps, rumbo(-math.sin(a), -math.cos(a)), y)
                if k % 5 == 0 and math.cos(a) < .2 and math.hypot(self.R[i, 0] - pe, self.R[i, 1] - ps) > 8: P('farolon', pe - math.sin(a) * 1.0, ps - math.cos(a) * 1.0, S1, y)
        c = np.column_stack([self.R[:, 0], self.R[:, 1], self.R[:, 2]])[self.R[:, 3] > 5.6]; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))])
        for x in np.arange(30, d[-1], 34):                                          # pilares de la autopista, donde no caen en la calzada
            for dx in (0, 6, -6, 11, -11):
                i = int(np.searchsorted(d, x + dx)); i = min(i, len(c) - 2); e, s, y = c[i]
                if y > 15 and float(en(self.urbana, e, s)) > 1.4: t = c[i + 1] - c[i - 1]; P('pista_pilar', e, s, rumbo(t[0], t[1]), CALLE, a=(y - 1.3 - CALLE) / 10); self.ocupa((e - 5, e + 5, s - 5, s + 5), False); break
        x = 60.
        for e in (-520, -300, -240, -60, 10): i, t = self.tramo(e, 150); P('luminaria', e, 144.4, rumbo(0, 1), float(self.R[i, 2])) if False else None

    # ------------------------------------------------------------------ hitos
    def hitos(self):
        P = self.pon; y = CALLE; ce, cs, cy = CUMBRE
        P('torre_dragon', 946, -726, S1 + math.pi / 4 * 0, y); P('cima', ce, cs, S1, cy); self.perfil.append((ce, cs, CALLE, 46, 46, cy - CALLE, S1, .5))
        # barrio de los faroles
        P('puerta_farol', 292, 330, rumbo(-1, 0), y); P('templo_dragon', 540, 280, S1, y, x=.62, z=.62, a=.62); P('pagoda_alta', 498, 464, S1, y); P('pagoda_alta', 582, 288, S1, y); self.ocupa((486, 510, 452, 476)); self.ocupa((568, 596, 276, 300), False)
        for e in (258, 312, 330, 350, 370, 390, 412, 452, 474, 494, 588, 606): P('guirnalda', e, 330, rumbo(1, 0), y, x=.86)
        for e in (350, 358, 366, 374, 382, 390, 398, 408, 452, 460, 468, 476, 484, 492): [P('puesto', e, 330 + l * 4.0, rumbo(0, -l), y) for l in (-1,)]; 
        for e in (354, 378, 402, 456, 480): P('farolon', e, 334.8, S1, y)
        for s in (170, 188, 240, 262, 284, 306): P('guirnalda', 240, s, rumbo(0, 1), y, x=.86) if abs(s - 215) > 14 else None
        for k, (de, ds) in enumerate(((-16, -8), (-20, 4), (17, -10), (20, 6), (-9, -17), (10, -18))): self.fijas.append(('arce_1' if k % 2 else 'pino_1', 540 + de, 478 + ds, y, .8))
        for a in np.arange(.4, 6.2, .55): P('farol_piedra', 540 + math.sin(a) * 18, 478 + math.cos(a) * 18, 0, y) if abs(math.sin(a)) > .3 else None
        # el gran cruce: pasos en diagonal y pantallas alrededor
        for a in range(4):
            g = a * math.pi / 2 + math.pi / 4
            for q in (-9, 9): P('cebra', 1060 + math.sin(g) * q * (1 if a < 2 else 2.0), -290 + math.cos(g) * q * (1 if a < 2 else 2.0), math.pi / 2 - g + math.pi / 2, y) if a < 2 else None
        for a in range(4): g = a * math.pi / 2; P('cebra', 1060 + math.sin(g) * 21, -290 + math.cos(g) * 21, rumbo(math.sin(g), math.cos(g)), y, x=1.4)
        for t, e, s in (('cartel_cruce', 1033, -327), ('cartel_cruce', 1087, -327), ('rasca_1', 1003, -336), ('rasca_4', 1117, -336), ('rasca_9', 1096, -406), ('rasca_7', 1022, -408)):
            a, f, H = MEDIDAS[t]; q = self.cuadro(e, s, a, f, S1)
            if not self.choca((q[0] + 3, q[1] - 3, q[2] + 3, q[3] - 3)): P(t, e, s, S1, y); self.ocupa(q, False); self.perfil.append((e, s, y, a, f, H, S1, .4))
        for e, s, t in ((1030, -262, .3), (1092, -262, -.3), (836, 78, 0), (656, 78, 0), (1002, -306, 0)): P('metro', e, s, S1 + t * 0, y)
        for e, s, t in ((728, 60, rumbo(-1, 0)), (820, 18, S1), (820, -98, S1), (820, -232, S1), (660, 60, rumbo(-1, 0)), (930, -290, rumbo(-1, 0)), (1060, -348, S1)): P('arco_neon', e, s, t, y, x=1.02 if e < 900 else 1.24, a=1 if e < 900 else 1.1)
        for a in range(4): g = a * math.pi / 2 + math.pi / 4; e, s = 1060 + math.sin(g) * 21, -290 + math.cos(g) * 21; P('foco_alto', e, s, rumbo(-math.sin(g), -math.cos(g)), y)
        for e, s in ((806, -146), (834, -176), (806, -176), (834, -146)): P('foco_alto', e, s, rumbo(820 - e, -160 - s), y, a=.7, x=.8, z=.8)
        # bahía
        P('noria', 8, 8, S1, y); P('faro', -664, 214, 0) if self.alto(-664, 214) > 2 else None
        for e, s, g in ((-560, 60, .4), (-470, 90, 1.2), (-330, 40, 2.2), (-250, 96, .2), (-600, 110, 2.8), (-150, 60, 1.6), (-380, 84, .9), (-520, 20, 2.0), (-200, 6, .7), (-440, 200, 1.0), (-300, 196, 2.5)): P('yakata', e, s, g, 0, x=1.25, z=1.25, a=1.25)
        for k in range(26): e, s = -75 + (k % 4) * 11, -250 + (k // 4) * 15 * 1; self.libre(e, s, .5) and P('contenedores', e, s, S1, y)
        for s in (-120, -20): P('grua', -84, s - 90, rumbo(-1, 0), y, x=1.4, z=1.4, a=1.4)
        P('nudo_viento', 1236, -766, 0, 58); i, t = self.tramo(1196, -752); P('torii_grande', 1198, -752, rumbo(*t), 58, x=.8, z=.8, a=.8); self.extra['puerta'] = [1198, -752, 58, rumbo(*t)]
        self.extra['vientos'] += [dict(de=[1236, -766, 58.1], a=[1240, -831, cy], alto=16), dict(de=[-762, 330, self.alto(-762, 330)], a=[-742, 138, 38], alto=16)]
        # descenso: torii, faroles y banderines sobre las nubes
        for e, s in ((-1640, -1172), (-1450, -960), (-1300, -762), (-1186, -640)): i, t = self.tramo(e, s); P('torii_senda', e, s, rumbo(*t), float(self.R[i, 2]), x=1.2, z=1.2, a=1.2)
        for f in np.linspace(.08, 1.96, 25): i = int(np.interp(f, self.R[:, 3], np.arange(len(self.R)))); e, s = self.junto(self.R[i, 0], self.R[i, 1], 6.2 * (1 if int(f * 20) % 2 else -1)); self.libre(e, s, 1.2) and P('farol_piedra' if f < .95 else 'farol_calle', e, s, S1)
        for e, s in ((-1576, -1136), (-1476, -930)): i, t = self.tramo(e, s); P('banderines', *self.junto(e, s, 1), rumbo(*t), float(self.R[i, 2]))
        for e, s in ((-1712, -1206), (-1668, -1212), (-1712, -1172)): P('mastil', e, s, S1)

    def ladera(self):
        """El barrio de las colinas: casas a los dos lados, postes con sus cables y máquinas de bebidas."""
        r = self.azar; R = self.R; i0, i1 = (int(np.interp(v, R[:, 3], np.arange(len(R)))) for v in (1.02, 2.06)); ant = None
        for k, i in enumerate(range(i0, i1, 6)):
            e, s = R[i, :2]
            if any(math.hypot(e - b[1], s - b[2]) < b[3] + 9 for b in COMBATES): ant = None; continue
            i_, t = self.tramo(e, s)
            for l in (1, -1):
                q = self.junto(e, s, l * (13.5 + 2 * r.random())); y = self.alto(*q)
                if self.choca((q[0] - 8, q[0] + 8, q[1] - 8, q[1] + 8)) or float(en(self.m['camino'], *q)) < 6 or abs(y - R[i, 2]) > 7 or (l < 0 and y > R[i, 2] - .5 and k % 2): continue
                n = np.array([e, s]) - q; g = rumbo(*n); self.allana(*q, 13, 11, g, y); self.pon(f'casa_{1 + int(r.integers(5))}', *q, g); self.ocupa((q[0] - 7.5, q[0] + 7.5, q[1] - 7.5, q[1] + 7.5))
            p = self.junto(e, s, 5.4)
            if k % 1 == 0 and self.libre(*p, .4):
                y = self.alto(*p); self.pon('poste', *p, rumbo(*t), y)
                if ant and 10 < math.dist(p, ant[:2]) < 34: m = ((p[0] + ant[0]) / 2, (p[1] + ant[1]) / 2); self.pon('cables', *m, rumbo(p[0] - ant[0], p[1] - ant[1]), (y + ant[2]) / 2, z=math.dist(p, ant[:2]) / 26)
                ant = (*p, y)
            if k % 4 == 1: q = self.junto(e, s, -5.2); self.libre(*q, .6) and self.pon('expendedora', *q, rumbo(e - q[0], s - q[1]))
        self.pon('santuario_urbano', *self.junto(-1000, -370, 7), S1)

    def combates(self):
        P = self.pon
        for n, e, s, r, y, v in COMBATES: self.batallas.append((n, e, s, r, v, y))
        for k in (0, 1):
            n, e, s, q, y, _ = COMBATES[k]
            for j in range(20):
                a = (j + .5) / 20 * 6.2832; pe, ps = e + math.sin(a) * (q + 1.4), s + math.cos(a) * (q + 1.4)
                if float(en(self.via, pe, ps)) < 3.2 or abs(self.alto(pe, ps) - y) > 2.5: continue
                if math.cos(a) > .2: j % 3 == 0 and P('farol_piedra', pe, ps, S1); continue
                if k == 0: P('mastil' if j % 2 else 'farol_piedra', pe, ps, S1)
                elif j % 2: self.arbol('cerezo', pe + math.sin(a) * 3, ps + math.cos(a) * 3, 1.1)
                else: P('farolon', pe, ps, S1)
        for n, e, s, q, y, _ in COMBATES[3:6]:
            for j in range(16):
                a = (j + .5) / 16 * 6.2832; pe, ps = e + math.sin(a) * (q + 1.6), s + math.cos(a) * (q + 1.6)
                if float(en(self.via, pe, ps)) > 7 and math.cos(a) < .35: P('farolon' if n.startswith('Patio') else 'luminaria', pe, ps, rumbo(-math.sin(a), -math.cos(a)), y)
        self.batallas += [('Paso de las Agujas', -1580, -1138, 9, ['recluta', 'recluta'], None), ('Curva del Mirador', -1290, -760, 10, ['veterano', 'recluta'], None), ('Cuesta de los Postes', -1110, -410, 11, ['recluta', 'veterano'], None), ('Entrada del Puente', -600, 150, 11, ['veterano', 'recluta'], 38), ('Muelle de Oriente', 160, 150, 11, ['recluta', 'recluta', 'veterano'], 6), ('Calle de los Puestos', 400, 330, 9, ['recluta', 'recluta'], 6), ('Bajo las Vías', 640, 86, 10, ['veterano', 'recluta'], 6), ('Avenida del Neón', 820, 20, 11, ['veterano', 'recluta', 'recluta'], 6), ('Rampa del Cielo', 1060, -440, 9, ['veterano', 'recluta'], None), ('Curva de la Torre', 838, -690, 9, ['veterano', 'veterano'], None), ('Contenedores del Puerto', -780, 338, 15, ['veterano', 'recluta', 'recluta'], None)]
        for n, e, s, r, v in (('Santuario del Monte', -1262, -310, 14, ['veterano', 'recluta']), ('Callejón de los Gatos', 330, 60, 11, ['veterano', 'veterano']), ('Jardín de la Pagoda', 540, 478, 17, ['campeon']), ('Calle del Cine', 900, -200, 12, ['campeon', 'recluta'])):
            y = self.alto(e, s); P('sello', e, s - 7, S1, y); self.extra['sellos'].append([n, e, s - 7, y]); self.batallas.append((n, e, s + 2, r, v, y)); [P('farolon', e + a * 5.5, s - 7, S1, y) for a in (-1, 1)]
        P('torii_grande', -1246, -323, rumbo(-1, .8)); P('salon_menor', -1276, -334, S1, a=.9, x=.9, z=.9)
        for e, s, r in ((-1262, -310, 15), (540, 478, 24)): self.losa = np.minimum(self.losa, np.hypot(E - e, S - s) - r + fbm(12, 861, 3) * 2)
        self.losa = np.minimum(self.losa, np.maximum(np.abs(E - 540) - 26, np.maximum(262 - S, S - 312))); self.losa = np.where(np.hypot(E - 540, S - 330) < 24, 9, self.losa)

    def aventura(self):
        for n, e, s in (('Bajada de la Cumbre', -1676, -1184), ('Cresta de las Nubes', -1400, -790), ('Primera Farola', -1150, -600), ('Mirador de los Cerezos', -968, -240), ('Cabecera del Puente', -770, 116), ('Muelle de los Faroles', 110, 150), ('Puerta del Gran Farol', 268, 330), ('Canal de las Linternas', 640, 262), ('Estación de Ryūkyō', 640, 60), ('Bulevar Eléctrico', 820, -78), ('Boca del Cruce', 960, -290), ('Subida a la Autopista', 1060, -372), ('Pie de la Torre', 1000, -812), ('Última Puerta', 1176, -752)):
            i, t = self.tramo(e, s); q = self.R[i]; y = float(q[2]); d = 5.0 if q[3] < 2 else 4.6; pe, ps = self.junto(e, s, d) if q[3] < 2.2 else self.junto(e, s, 3.6 if q[3] > 5.5 else 4.4); self.extra['descansos'].append([n, float(q[0]), float(q[1]), y]); self.pon('descanso', pe, ps, S1, y)
        for e, s, y in ((-1740, -1216, None), (-1290, -905, None), (-775, -330, None), (-1130, -520, None), (-792, 350, None), (-420, 134, 38), (240, 100, 6), (540, 498, 6), (430, 300, 6), (730, -20, 6), (900, -120, 6), (1140, -290, 6), (890, -636, 40), (1140, -766, 58)): self.extra['amuletos'].append([e, s, self.alto(e, s) if y is None else y])

    # ------------------------------------------------------------------ lo que crece
    def verde(self):
        m = self.m; h = m['h']; gy, gx = np.gradient(h, PASO); pende = np.hypot(gx, gy); r = np.random.default_rng(99); seco = self.seco.astype(np.float32)
        def rejilla(paso, azar, orilla, alcance):
            a = np.arange(-LADO / 2 + 6, LADO / 2 - 6, paso); e, s = np.meshgrid(a, a); e = (e + r.uniform(-azar, azar, e.shape)).ravel(); s = (s + r.uniform(-azar, azar, s.shape)).ravel(); q = (en(m['d0'], e, s) < alcance) & (en(seco, e, s) < .02); e, s = e[q], s[q]; y = en(h, e, s); q = (y > 1.6) & (en(m['agua'], e, s) > 1.4) & (en(m['camino'], e, s) > orilla) & (en(self.losa, e, s) > 1) & (en(self.plaza_, e, s) > 1.5) & (en(self.tapa.astype(np.float32), e, s) < .05)
            e, s = e[q], s[q]; libre = np.array([not self.choca((a - 1.3, a + 1.3, b - 1.3, b + 1.3)) for a, b in zip(e, s)], bool); return e[libre], s[libre]
        def siembra(e, s, tipos, k0, k1): [self.plantas.append((t, a, b, k0 + k1 * r.random(), r.random())) for t, a, b in zip(tipos, e, s)]
        e, s = rejilla(6.4, 2.8, 2.6, 420); cap, d0, p = en(m['cap'], e, s), en(m['d0'], e, s), en(pende, e, s); az, cl = r.random(len(e)), r.random(len(e)); tupido = en(fbm(150, 951, 4), e, s); q = cl < np.clip(np.where(cap < .95, .30, .36) + tupido * .7, .03, .8) * mezcla(1, .4, suave(120, 380, d0)) * mezcla(.4, 1, suave(3, 14, d0)) * (1 - suave(.8, 1.25, p)); elige = lambda *n: np.array(n, dtype='<U12')[np.minimum((az * len(n)).astype(int), len(n) - 1)]
        tipos = np.select([cap < .85, cap < 1.2], [elige('pino', 'pino', 'arce', 'pino', 'arce', 'cedro'), elige('pino', 'cerezo', 'haya', 'cerezo')], elige('cerezo', 'cerezo', 'haya', 'cerezo', 'bambu', 'haya', 'cerezo')); siembra(e[q], s[q], tipos[q], .78, .5)
        self.sombra = np.zeros((N, N), np.float32); pe, ps = np.array([x[1] for x in self.plantas]), np.array([x[2] for x in self.plantas]); np.add.at(self.sombra, (np.clip(((ps + LADO / 2) / PASO + .5).astype(int), 0, N - 1), np.clip(((pe + LADO / 2) / PASO + .5).astype(int), 0, N - 1)), 1.); self.sombra = np.clip(difumina(self.sombra, 4) * 11, 0, 1) * (1 - seco)
        e, s = rejilla(3.1, 1.5, .7, 130); cap, p, cam = en(m['cap'], e, s), en(pende, e, s), en(m['camino'], e, s); az, cl = r.random(len(e)), r.random(len(e)); prado = en(ruido(24, 981), e, s) * .5 + .5; q = cl < (.10 + .16 * suave(8, 1.5, cam) + .4 * suave(.55, .75, prado)) * (1 - suave(.8, 1.2, p)); tipos = np.where(cap < .9, elige('mata', 'brezo', 'lirio', 'helecho'), np.where(prado > .55, elige('margarita', 'campanilla', 'azalea', 'margarita'), elige('mata', 'helecho', 'azalea', 'margarita'))); siembra(e[q], s[q], tipos[q], .75, .55)
        e, s = rejilla(9, 4.2, 2.2, 300); p, cam, ag = en(pende, e, s), en(m['camino'], e, s), en(m['agua'], e, s); cl, az = r.random(len(e)), r.random(len(e))
        for a in np.nonzero(cl < .03 + .30 * suave(.45, 1, p) + .2 * (ag < 6))[0]: grande = p[a] > .7 and cam[a] > 12; t = ['penasco_1', 'penasco_2', 'aguja', 'roca_3', 'laja'][int(az[a] * 5)] if grande and az[a] < .85 else f'roca_{1 + int(az[a] * 3.99)}'; t = 'roca_2' if t == 'roca_3' and cam[a] < 5 else t; self.plantas.append((t, e[a], s[a], .7 + .7 * r.random(), r.random()))
        self.plantas = [p for p in self.plantas if not (-702 < p[1] < -655 and abs(p[2] - 150) < 11)]          # nada crece bajo el estribo del puente
        for t, e, s, y, k_ in self.fijas: self.pon(t, e, s, r.random() * 6, y, x=k_, a=k_, z=k_)


def compone(m, piezas):
    t = Capital(m, piezas); t.via = distancia(t.R[:, :2], 60)
    for l in m['lineas'].values(): t.via = np.minimum(t.via, distancia(l['puntos'][:, :2], 60))
    for _, e, s, r, y, _ in COMBATES:
        t.plaza_ = np.minimum(t.plaza_, np.hypot(E - e, S - s) - r + 1.5) if y < 200 and (e, s) not in ((-420, 150), (890, -620), (1140, -748)) else t.plaza_
    t.calles_(); t.volado(); t.hitos(); t.combates(); t.aventura(); t.ladera(); t.manzanas(); t.tren(); t.mobiliario_(); t.solares(); t.verde(); return t
