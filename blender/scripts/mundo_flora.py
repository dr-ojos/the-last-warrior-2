"""Árboles, matas y rocas del mundo. Las ramas llevan ramilletes curvados con las hojas del bosque de SoloWarriors.
Cada árbol tiene una copia ligera (`_l`) para la distancia."""
import math
import numpy as np
from mundo_kit import CAPA, METROS, PIEZAS, Pieza, lineal

HOJAS = ['cedro', 'abeto', 'haya', 'arce', 'sauce', 'ginkgo', 'helecho', 'hoja', 'flor', 'pino', 'glicina']      # celdas del atlas de 4 × 3, cada una con 2 × 2 ramilletes
for q, n in enumerate(HOJAS): CAPA['h_' + n] = 100 + q
while len(METROS) < 120: METROS.append(1.0)
CAPA['roca'], CAPA['corteza'] = 16, 17; METROS[16], METROS[17] = 3.2, 1.3
ORO = 2.39996


class Arbol(Pieza):
    def __init__(self, nombre, hoja, corteza='#5a4c40', ligero=False):
        super().__init__(nombre + ('_l' if ligero else ''), 'flora'); self.hoja, self.corteza, self.ligero = hoja, corteza, ligero; self.centro = np.array([0, 4., 0]); self.azar = np.random.default_rng(sum(map(ord, nombre)))

    def rama(self, a, b, r0, r1, comba=0, tramos=4, lados=7):
        """Rama curva; devuelve sus puntos."""
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); lado = np.cross(b - a, [.3, 1, .2]); lado /= np.linalg.norm(lado) + 1e-9
        if self.ligero: tramos, lados = max(1, tramos // 2), 4
        t = np.linspace(0, 1, tramos + 1); p = a + (b - a) * t[:, None] + lado * (np.sin(t * math.pi) * comba * l)[:, None] + np.array([0, 1, 0]) * (np.sin(t * math.pi) * abs(comba) * l * .4)[:, None]; rr = r0 + (r1 - r0) * t ** .8; m = METROS[17]
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; o = np.cross(d, [0.12, .05, 1]); o /= np.linalg.norm(o, axis=1)[:, None]; w = np.cross(d, o); c = np.linspace(0, 2 * math.pi, lados + 1); largo = 0
        for k in range(tramos):
            paso = np.linalg.norm(p[k + 1] - p[k])
            for j in range(lados):
                n = lambda i, q: o[i] * math.cos(c[q]) + w[i] * math.sin(c[q]); g = lambda i, q: p[i] + n(i, q) * rr[i]
                self.cara([g(k, j + 1), g(k, j), g(k + 1, j), g(k + 1, j + 1)], 'corteza', self.corteza, .85, [((j + 1) / lados, largo / m), (j / lados, largo / m), (j / lados, (largo + paso) / m), ((j + 1) / lados, (largo + paso) / m)], [n(k, j + 1), n(k, j), n(k + 1, j), n(k + 1, j + 1)])
            largo += paso
        return p

    def ramillete(self, p, giro, sube, largo, ancho, cae=.7, ladea=0, tono=1.0, hoja=None, color=None):
        """Lámina con dos dobleces que nace en `p` y crece hacia fuera."""
        hoja = hoja or self.hoja; r = self.azar; k = int(r.integers(4)); cel = HOJAS.index(hoja); cu, cv = (cel % 4) / 4, (cel // 4) / 3; u0, v0 = cu + (k % 2) / 8, cv + (k // 2) / 6; s, c = math.sin(giro), math.cos(giro); n = 1 if self.ligero else 2; q = []
        for j in range(n + 1):
            t = j / n; a = sube - cae * t * .5; f, h = largo * t * math.cos(a), largo * t * math.sin(a)
            for e in (-.5, .5): x = e * ancho * math.cos(ladea); y = h + e * ancho * math.sin(ladea); q.append((np.array([p[0] + s * f + c * x, p[1] + y, p[2] + c * f - s * x]), (u0 + (e + .5) / 8, v0 + (1 - t) / 6)))
        col = np.array(lineal(color) if isinstance(color, str) else color if color is not None else (.5, .5, .5)) * tono
        for j in range(n):
            f = [q[j * 2], q[j * 2 + 1], q[j * 2 + 3], q[j * 2 + 2]]; nn = [(x[0] - self.centro) / (np.linalg.norm(x[0] - self.centro) + 1e-6) + np.array([0, .35, 0]) for x in f]; nn = [v / np.linalg.norm(v) for v in nn]
            prof = [np.clip(.45 + .55 * np.linalg.norm((x[0] - self.centro) / self.copa), 0, 1) for x in f]
            self.cara([x[0] for x in f], 'h_' + hoja, tuple(col), prof, [x[1] for x in f], nn)

    copa = np.array([3., 3., 3.])

    def nube(self, c, radios, n, largo, sube=(0, .9), cae=.7, tonos=(.8, 1.15), color=None, hoja=None):
        """Ramilletes repartidos por la piel de un volumen, con algunos dentro."""
        r = self.azar; n = max(3, int(n * (.42 if self.ligero else 1))); k = 1.42 if self.ligero else 1
        for q in range(n):
            y = 1 - 2 * (q + .5) / n; a = q * ORO + r.random() * .6; w = math.sqrt(max(0, 1 - y * y)); f = .55 + .42 * r.random(); d = np.array([math.sin(a) * w, y, math.cos(a) * w]) * f; p = np.array(c) + d * radios
            self.ramillete(p, a + (r.random() - .5) * .7, sube[0] + (sube[1] - sube[0]) * (.5 + .5 * y) * (.7 + .5 * r.random()), largo * k * (.8 + .4 * r.random()), largo * k * .95, cae, (r.random() - .5) * .9, tonos[0] + (tonos[1] - tonos[0]) * (r.random() * .5 + .25 + .25 * y), hoja, color)


def siembra(nombre, hoja, corteza, crece, variantes=2):
    for v in range(1, variantes + 1):
        for ligero in (False, True): a = Arbol(f'{nombre}_{v}', hoja, corteza, ligero); crece(a, a.azar, v); a.choque(0, 0, a.tronco * 1.7, a.tronco * 1.7, 0, 5) if a.tronco else None


def cedro(a, r, v):
    H = 15 + 3 * v; a.tronco = .42; a.centro = np.array([0, H * .55, 0]); a.copa = np.array([2.6, H * .5, 2.6]); a.rama((0, -.3, 0), (.3, H, .1), .44, .05, .01, 6, 8); n = 17
    for k in range(5): g = k * 1.26; a.rama((math.sin(g) * .2, .5, math.cos(g) * .2), (math.sin(g) * .9, -.25, math.cos(g) * .9), .2, .06, .05, 2, 5)
    for f in range(n):
        t = .20 + .78 * f / (n - 1); y = H * t; w = 2.7 * (1 - t) ** .62 + .35; m = 6 if f < 11 else 4; m = m if not a.ligero else 3
        for q in range(m): g = f * 1.1 + q / m * 6.283 + r.random() * .5; l = w * (.8 + .4 * r.random()); a.ramillete((math.sin(g) * .12, y, math.cos(g) * .12), g, .18 - .35 * (1 - t), l * (1.1 if a.ligero else 1), l * (1.05 if a.ligero else .74), .75, (r.random() - .5) * .7, .75 + .35 * t + .12 * r.random())
    for q in range(4): a.ramillete((.3, H - .8, .1), q * 1.57, 1.2, 1.3, .8, .3)
def abeto(a, r, v):
    H = 10 + 2 * v; a.tronco = .3; a.centro = np.array([0, H * .4, 0]); a.copa = np.array([3, H * .5, 3]); a.rama((0, -.3, 0), (0, H, .1), .28, .03, .01, 5, 7); n = 14
    for f in range(n):
        t = .12 + .84 * f / (n - 1); y = H * t; w = 3.5 * (1 - t) ** .85 + .3; m = 8 if f < 7 else 5; m = m if not a.ligero else max(3, m // 2)
        for q in range(m): g = f * 1.3 + q / m * 6.283 + r.random() * .3; l = w * (.85 + .3 * r.random()); a.ramillete((0, y, 0), g, .10 - .42 * (1 - t), l, l * (.95 if a.ligero else .66), .35, (r.random() - .5) * .5, .7 + .4 * t + .1 * r.random())
    a.ramillete((0, H - .9, 0), 0, 1.4, 1.2, .6, 0); a.ramillete((0, H - .9, 0), 1.6, 1.4, 1.2, .6, 0)
def pino(a, r, v):
    a.tronco = .36; H = 7.4 + v; a.centro = np.array([.4, H * .55, 0]); a.copa = np.array([4, 3.4, 4]); q = a.rama((0, -.3, 0), (.9, H * .45, .3), .40, .27, .12, 4, 8); w = a.rama(q[-1], (-.2, H, -.2), .27, .10, -.14, 4, 7)
    for k in range(5): g = k * 1.3; a.rama((math.sin(g) * .2, .4, math.cos(g) * .2), (math.sin(g) * 1.0, -.25, math.cos(g) * 1.0), .18, .05, .06, 2, 5)
    for k, (t, l) in enumerate(((.30, 3.0), (.44, 2.8), (.56, 2.5), (.68, 2.1), (.80, 1.7), (1, .4))):
        g = k * 2.3 + v; o = q[-1] + (w[-1] - q[-1]) * max(0, (t - .4) / .6) if t > .4 else q[0] + (q[-1] - q[0]) * (t / .45); b = o + np.array([math.sin(g) * l, .35 + .3 * r.random(), math.cos(g) * l]); a.rama(o, b, .13, .04, .1, 3, 5)
        a.nube(b + np.array([0, .25, 0]), np.array([1.5 - .10 * k, .42, 1.5 - .10 * k]), 15, .95, (.3, 1.3), .3); 
        if l > 2: a.nube(o + (b - o) * .55 + np.array([math.cos(g) * .7, .5, -math.sin(g) * .7]), np.array([.9, .3, .9]), 7, .85, (.3, 1.3), .3)
def ancha(H, W, n, largo, abre=.55, cae=.7, nudos=6, tronco=.32):
    def f(a, r, v):
        k = .92 + .12 * v; h, w = H * k, W * k; a.tronco = tronco; a.centro = np.array([0, h * .62, 0]); a.copa = np.array([w, h * .42, w]); q = a.rama((0, -.3, 0), (.25 * (v - 1.5), h * .34, .1), tronco * 1.1, tronco * .75, .06, 3, 8)[-1]
        for j in range(5): g = j * 1.27 + v; a.rama((math.sin(g) * tronco * .5, .4, math.cos(g) * tronco * .5), (math.sin(g) * tronco * 2.8, -.25, math.cos(g) * tronco * 2.8), tronco * .5, .05, .06, 2, 5)
        for j in range(nudos):
            g = j * ORO + v; l = w * (.42 + .3 * r.random()) if j else w * .1; b = q + np.array([math.sin(g) * l, h * (.24 + abre * .5 * r.random() + (.18 if j == 0 else 0)), math.cos(g) * l]); c = a.rama(q, b, tronco * .55, tronco * .2, .10, 3, 6)
            for s in (-1, 1): e = b + np.array([math.sin(g + s * .8) * w * .26, h * .10, math.cos(g + s * .8) * w * .26]); a.rama(c[len(c) // 2], e, tronco * .25, .03, .06, 2, 4)
            a.nube(b + np.array([0, h * .05, 0]), np.array([w * .44, h * .16, w * .44]), n // nudos, largo, (.05, 1.1), cae)
        a.nube(a.centro, a.copa * .72, n // 4, largo * 1.1, (.0, 1.1), cae)
    return f
def sauce(a, r, v):
    ancha(8, 3.6, 60, 1.3, nudos=6, tronco=.4)(a, r, v); m = 46 if not a.ligero else 20
    for q in range(m): g = q * ORO; d = 2.2 + 1.7 * r.random(); y = 6.4 - .35 * d + r.random() * .8; a.ramillete((math.sin(g) * d, y, math.cos(g) * d), g, -.95, 3.2 + r.random(), 1.35 * (1.4 if a.ligero else 1), .9, 0, .85 + .3 * r.random())
def bambu(a, r, v):
    a.tronco = .28; a.centro = np.array([0, 7, 0]); a.copa = np.array([2.2, 4.4, 2.2])
    for k in range(6 + v):
        g = k * ORO; d = .25 + .22 * k; H = 8.5 + 3.5 * r.random(); b = np.array([math.sin(g) * d, 0, math.cos(g) * d]); c = b + np.array([math.sin(g) * 1.1, H, math.cos(g) * 1.1]); n = 6 if not a.ligero else 2; col = tuple(np.array([.115, .16, .035]) * (.8 + .5 * r.random()))
        for j in range(n):
            p0, p1 = b + (c - b) * np.array([(j / n) ** 1.6, j / n, (j / n) ** 1.6]), b + (c - b) * np.array([((j + 1) / n) ** 1.6, (j + 1) / n, ((j + 1) / n) ** 1.6]); a.tubo(p0, p1, .062 * (1 - .5 * j / n), 5 if not a.ligero else 3, 'liso', col, .058 * (1 - .5 * (j + 1) / n))
            if not a.ligero: a.cil(*p1, .075 * (1 - .5 * j / n), .06, .05, 5, 'liso', '#a8a878', False)
        for q in range(8 if not a.ligero else 4): t = .42 + .58 * (q + r.random()) / 8 * (1 if not a.ligero else 2); t = min(t, 1); p = b + (c - b) * np.array([t ** 1.6, t, t ** 1.6]); a.ramillete(p, r.random() * 6.3, .4, 1.7, .95 * (1.5 if a.ligero else 1), 1.2, 0, .8 + .5 * r.random(), 'sauce', (.42, .56, .34))
def seco(a, r, v):
    a.tronco = .3
    def abre(p, d, l, g, n):
        q = a.rama(p, p + d * l, g, g * .55, .12 * (1 if r.random() < .5 else -1), 3, 6)[-1]
        if n:
            for k in range(3): t = r.random() * 6.3 + k * 2.1; e = d + np.array([math.sin(t), .25, math.cos(t)]) * .85; abre(q, e / np.linalg.norm(e), l * (.55 + .2 * r.random()), g * .52, n - 1)
    abre(np.array([0, -.2, 0.]), np.array([.1, 1, .06]), 2.6 + .4 * v, .30, 3 if not a.ligero else 2)


siembra('cedro', 'cedro', '#5b4437', cedro); siembra('abeto', 'abeto', '#4b423a', abeto); siembra('pino', 'pino', '#584638', pino); siembra('haya', 'haya', '#5b5148', ancha(10.5, 4.4, 120, 1.55, .6))
siembra('arce', 'arce', '#4e4038', ancha(6.4, 3.5, 100, 1.25, .35, tronco=.25)); siembra('ginkgo', 'ginkgo', '#5a4c40', ancha(12, 3.0, 110, 1.45, .8, nudos=7)); siembra('cerezo', 'flor', '#4a3a36', ancha(6.6, 4.0, 110, 1.3, .35, tronco=.28)); siembra('sauce', 'sauce', '#50453a', sauce, 1)
siembra('bambu', 'sauce', '#5a5a30', bambu); siembra('seco', 'haya', '#8c8478', seco, 1)


def mata(nombre, hoja, n, largo, sube, cae, color=None, segunda=None):
    a = Arbol(nombre, hoja); a.tronco = 0; a.centro = np.array([0, -.2, 0]); a.copa = np.array([largo, largo, largo]); r = a.azar
    for k in range(n):
        h = (k * .618) % 1; a.ramillete((0, -.06, 0), k * ORO, sube[0] + (sube[1] - sube[0]) * h, largo * (.8 + .4 * r.random()), largo * .78, cae, .4 * (h - .5), .8 + .4 * h, None, color)
        if segunda and k % 2: a.ramillete((math.sin(k * ORO) * largo * .35, largo * .35, math.cos(k * ORO) * largo * .35), k * ORO, .9, largo * .5, largo * .5, .3, 0, 1, *segunda)
mata('helecho', 'helecho', 8, 1.0, (.5, 1.1), 1.5, (.33, .40, .27)); mata('mata', 'hoja', 10, 1.15, (.4, 1.3), .8, (.30, .38, .25)); mata('azalea', 'hoja', 9, 1.0, (.3, 1.2), .8, (.32, .40, .28), ('flor', (.62, .20, .34))); mata('junco', 'sauce', 6, 1.9, (1.2, 1.5), .5, (.46, .55, .36)); mata('zarza', 'haya', 8, 1.5, (.3, 1.2), .8)


def roca(nombre, a, h, f, sem, n=3, caras=5):
    """Peñasco cortado por planos, con la base enterrada."""
    p = Pieza(nombre, 'roca'); r = np.random.default_rng(sem); t = (1 + 5 ** .5) / 2; V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]; V = [np.array(v) / np.linalg.norm(v) for v in V]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        c = {}; G = []
        def med(i, j):
            k = (min(i, j), max(i, j))
            if k not in c: v = V[i] + V[j]; V.append(v / np.linalg.norm(v)); c[k] = len(V) - 1
            return c[k]
        for i, j, k in F: x, y, z = med(i, j), med(j, k), med(k, i); G += [(i, x, z), (j, y, x), (k, z, y), (x, y, z)]
        F = G
    V = np.array(V); planos = r.normal(size=(caras + 7, 3)); planos /= np.linalg.norm(planos, axis=1)[:, None]; hondo = .62 + .3 * r.random(len(planos)); radio = np.min(np.where(V @ planos.T > .05, hondo / np.maximum(V @ planos.T, .05), 9), axis=1); radio = np.minimum(radio, 1.05)
    q = V * 7; rugo = np.sin(q[:, 0] * 1.7 + sem) * np.sin(q[:, 1] * 2.1 + 1) * np.sin(q[:, 2] * 1.9 + 2); V = V * (radio * (1 + .05 * rugo))[:, None] * np.array([a / 2, h * .72, f / 2]) + np.array([0, h * .30, 0]); N_ = np.zeros_like(V)
    for i, j, k in F: m = np.cross(V[j] - V[i], V[k] - V[i]); N_[i] += m; N_[j] += m; N_[k] += m
    N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9
    for i, j, k in F:
        t3 = V[[i, j, k]]
        if t3[:, 1].max() < -.35: continue
        m = np.cross(t3[1] - t3[0], t3[2] - t3[0]); m /= np.linalg.norm(m) + 1e-9; nn = [N_[x] * .45 + m * .55 for x in (i, j, k)]; ej = np.argmax(np.abs(m)); uv = t3[:, [2, 1]] if ej == 0 else t3[:, [0, 2]] if ej == 1 else t3[:, [0, 1]]
        p.cara(t3, 'roca', '#83857f', np.clip(.45 + .55 * (t3[:, 1] + .2) / (h * .5), .4, 1), uv / 3.2, [x / np.linalg.norm(x) for x in nn])
    p.choque(0, 0, a * .74, f * .74, 0, h * .85); p.ancho, p.fondo = a, f


roca('roca_1', 1.6, 1.0, 1.3, 3, 2); roca('roca_2', 2.8, 1.9, 2.2, 8, 3); roca('roca_3', 4.4, 3.4, 3.4, 12, 3); roca('roca_4', 3.6, 1.3, 2.8, 21, 3); roca('penasco_1', 9, 8, 7, 33, 3, 8); roca('penasco_2', 14, 11, 9, 47, 3, 9); roca('aguja', 6, 15, 5, 52, 3, 8)
