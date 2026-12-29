"""Banco de trabajo del kit del mundo. Cada pieza guarda a la vez su malla, lo que choca, lo que se pisa y sus luces.
Ejes de la pieza: x a la derecha, y arriba, z hacia el frente. Metros."""
import math
from contextlib import contextmanager
import numpy as np
from mundo_texturas import CAPAS

CAPA = {n: i for i, (n, _) in enumerate(CAPAS)}
METROS = [m for _, m in CAPAS]
PIEZAS = {}


def lineal(c):
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


class Pieza:
    def __init__(self, nombre, grupo='obra', sombra=True, lejos=0):
        self.nombre, self.grupo, self.sombra, self.lejos = nombre, grupo, sombra, lejos
        self.v, self.n, self.uv, self.c, self.i = [], [], [], [], {}        # caras por capa
        self.cuenta = 0; self.suelos, self.cajas, self.luces = [], [], []
        self.m = np.eye(4); self.pila = []; self.azar = np.random.default_rng(sum(map(ord, nombre)) * 131 + len(nombre)); PIEZAS[nombre] = self

    # --- marco
    @contextmanager
    def en(self, x=0, y=0, z=0, giro=0, inclina=0):
        a = np.eye(4); c, s = math.cos(giro), math.sin(giro); a[0, 0] = c; a[0, 2] = s; a[2, 0] = -s; a[2, 2] = c; a[:3, 3] = x, y, z
        if inclina:
            b = np.eye(4); c, s = math.cos(inclina), math.sin(inclina); b[0, 0] = c; b[0, 1] = -s; b[1, 0] = s; b[1, 1] = c; a = a @ b
        antes = self.m; self.m = antes @ a
        try: yield self
        finally: self.m = antes

    def punto(self, x, y, z): return (self.m @ np.array([x, y, z, 1.]))[:3]
    def giro(self): return math.atan2(self.m[0, 2], self.m[0, 0])

    # --- caras
    def cara(self, puntos, capa='liso', color=(.5, .5, .5), ao=None, uv=None, normales=None):
        p = np.array([self.punto(*q) for q in puntos]); k = len(p); n = np.zeros(3)
        for a in range(k): n += np.cross(p[a] - p[0], p[(a + 1) % k] - p[0])
        l = np.linalg.norm(n)
        if l < 1e-9: return
        n /= l; col = lineal(color) if isinstance(color, str) else color; m = METROS[CAPA[capa]]
        if uv is None:
            if abs(n[1]) > .92: uv = np.column_stack([p[:, 0], p[:, 2]]) / m
            else:
                t = np.cross([0, 1, 0], n); t /= np.linalg.norm(t); b = np.cross(n, t); uv = np.column_stack([p @ t, p @ b]) / m
        nn = np.tile(n, (k, 1)) if normales is None else np.array([self.m[:3, :3] @ np.asarray(q, float) for q in normales])
        ao = np.ones(k) if ao is None else np.broadcast_to(ao, k)
        self.v.append(p); self.n.append(nn); self.uv.append(np.asarray(uv, float)); self.c.append(np.column_stack([np.tile(col, (k, 1)), ao]))
        t = self.i.setdefault(capa, [])
        for a in range(1, k - 1): t.append((self.cuenta, self.cuenta + a, self.cuenta + a + 1))
        self.cuenta += k

    def caja(self, x, y, z, a, h, f, capa='liso', color='#888888', sin='', bisel=0, choca=False, pisa=False, giro=0, ao=(.72, 1)):
        """Base centrada en (x, z) a la altura y; a × h × f. `sin`: caras que no se ven (d u l r f b)."""
        if giro:
            with self.en(x, y, z, giro): return self.caja(0, 0, 0, a, h, f, capa, color, sin, bisel, choca, pisa, 0, ao)
        x0, x1, z0, z1, y1 = x - a / 2, x + a / 2, z - f / 2, z + f / 2, y + h; b = min(bisel, a * .3, f * .3, h * .3); lo, hi = ao
        q = lambda *p, s=(lo, lo, hi, hi): self.cara(p, capa, color, s)
        if not b:
            if 'f' not in sin: q((x0, y, z1), (x1, y, z1), (x1, y1, z1), (x0, y1, z1))
            if 'b' not in sin: q((x1, y, z0), (x0, y, z0), (x0, y1, z0), (x1, y1, z0))
            if 'r' not in sin: q((x1, y, z1), (x1, y, z0), (x1, y1, z0), (x1, y1, z1))
            if 'l' not in sin: q((x0, y, z0), (x0, y, z1), (x0, y1, z1), (x0, y1, z0))
            if 'u' not in sin: q((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), s=(hi,) * 4)
        else:
            e = [(x0 + b, z1), (x1 - b, z1), (x1, z1 - b), (x1, z0 + b), (x1 - b, z0), (x0 + b, z0), (x0, z0 + b), (x0, z1 - b)]
            cx, cz = x, z; ins = lambda p: (p[0] - math.copysign(b, p[0] - cx), p[1] - math.copysign(b, p[1] - cz)); yb = y1 - b
            for k in range(8):
                p, r = e[k], e[(k + 1) % 8]; q((p[0], y, p[1]), (r[0], y, r[1]), (r[0], yb, r[1]), (p[0], yb, p[1])); pi, ri = ins(p), ins(r)
                q((p[0], yb, p[1]), (r[0], yb, r[1]), (ri[0], y1, ri[1]), (pi[0], y1, pi[1]), s=(hi,) * 4)
            self.cara([(ins(p)[0], y1, ins(p)[1]) for p in e], capa, color, hi)
        if 'd' not in sin and y > .02: q((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), s=(lo * .8,) * 4)
        if choca: self.choque(x, z, a, f, y, y1)
        if pisa: self.suelo(x, z, a, f, y1)

    def cil(self, x, y, z, r0, r1, h, lados=10, capa='liso', color='#888888', tapa=True, choca=False, fase=0, ao=(.75, 1), suave=True):
        a = np.arange(lados + 1) / lados * 2 * math.pi + fase; m = METROS[CAPA[capa]]; vueltas = max(1, round(2 * math.pi * max(r0, r1) / m)); inc = (r0 - r1) / max(h, 1e-6)
        for k in range(lados):
            p, q = a[k], a[k + 1]; c = lambda t, r, yy: (x + math.sin(t) * r, yy, z + math.cos(t) * r); nn = lambda t: np.array([math.sin(t), inc, math.cos(t)]) / math.hypot(1, inc)
            self.cara([c(p, r0, y), c(q, r0, y), c(q, r1, y + h), c(p, r1, y + h)], capa, color, (ao[0], ao[0], ao[1], ao[1]), [(k / lados * vueltas, y / m), ((k + 1) / lados * vueltas, y / m), ((k + 1) / lados * vueltas, (y + h) / m), (k / lados * vueltas, (y + h) / m)],
                      [nn(p), nn(q), nn(q), nn(p)] if suave else None)
        if tapa and r1 > .01: self.cara([(x + math.sin(t) * r1, y + h, z + math.cos(t) * r1) for t in a[:-1]], capa, color, ao[1])
        if choca: self.choque(x, z, r0 * 1.8, r0 * 1.8, y, y + h)

    def tubo(self, a, b, r, lados=6, capa='liso', color='#555555', r1=None):
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; o = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); o /= np.linalg.norm(o); w = np.cross(d, o); r1 = r if r1 is None else r1; m = METROS[CAPA[capa]]
        t = np.arange(lados + 1) / lados * 2 * math.pi
        for k in range(lados):
            n0, n1 = o * math.cos(t[k]) + w * math.sin(t[k]), o * math.cos(t[k + 1]) + w * math.sin(t[k + 1])
            self.cara([a + n1 * r, a + n0 * r, b + n0 * r1, b + n1 * r1], capa, color, 1, [((k + 1) / lados, 0), (k / lados, 0), (k / lados, l / m), ((k + 1) / lados, l / m)], [n1, n0, n0, n1])

    def viga(self, a, b, an, al, capa='madera', color='#5a4030'):
        """Pieza de sección rectangular entre dos puntos cualesquiera."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; o = np.cross([0, 1, 0], d); o = o / np.linalg.norm(o) if np.linalg.norm(o) > 1e-6 else np.array([1., 0, 0]); w = np.cross(d, o); m = METROS[CAPA[capa]]
        e = [(-an / 2, -al / 2), (an / 2, -al / 2), (an / 2, al / 2), (-an / 2, al / 2)]; P = [[c + o * x + w * y for x, y in e] for c in (a, b)]
        for k in range(4):
            j = (k + 1) % 4; self.cara([P[0][k], P[0][j], P[1][j], P[1][k]][::-1], capa, color, 1, [(0, 0), (.12, 0), (.12, l / m), (0, l / m)][::-1])
        self.cara(P[0], capa, color); self.cara(P[1][::-1], capa, color)

    def tejado(self, x, y, z, a, f, alto, vuelo=.8, estilo='cuatro', color='#3c444c', capa='teja', curva=.22, remate='#2b3036', capas=4, bajo='#4a3526'):
        """Cubierta japonesa con el alero levantado en las esquinas. `dos`: a dos aguas con la cumbrera en x; `cuatro`: a cuatro aguas."""
        A, F = a / 2 + vuelo, f / 2 + vuelo; cumbre = A if estilo == 'dos' else max(.02, A - F * .92); n = 6
        def borde(t, lado):                                       # t 0 alero, 1 cumbrera
            yy = y + alto * (t ** (1 + curva * 2.2)) - 0; w = mez(A, cumbre, t); d = F * (1 - t); return yy, w, d
        def alza(s, t): return curva * 1.5 * abs(s) ** 3.2 * (1 - t) ** 2
        def panel(eje, signo):
            for k in range(capas):
                t0, t1 = k / capas, (k + 1) / capas; y0, w0, d0 = borde(t0, 0); y1, w1, d1 = borde(t1, 0)
                if eje: w0, d0, w1, d1 = d0, w0, d1, w1
                for j in range(n):
                    s0, s1 = j / n * 2 - 1, (j + 1) / n * 2 - 1
                    q = [(s0 * w0, y0 + alza(s0, t0), d0), (s1 * w0, y0 + alza(s1, t0), d0), (s1 * w1, y1 + alza(s1, t1), d1), (s0 * w1, y1 + alza(s0, t1), d1)]
                    q = [((x + signo * p[2]) if eje else (x + signo * p[0]), p[1], (z - signo * p[0]) if eje else (z + signo * p[2])) for p in q]
                    if abs(s1 * w1 - s0 * w1) < 1e-4: q = q[:3]
                    self.cara(q, capa, color, (.95, .95, 1, 1)[:len(q)])
            y0, w0, d0 = borde(0, 0)
            if eje: w0, d0 = d0, w0
            for j in range(n):                                    # canto del alero y tabica de madera
                s0, s1 = j / n * 2 - 1, (j + 1) / n * 2 - 1
                for h0, h1, r, col, cp in ((-.13, 0, 0, remate, 'liso'), (-.26, -.13, .12, bajo, 'madera')):
                    q = [(s0 * (w0 - r), y0 + alza(s0, 0) + h0, d0 - r), (s1 * (w0 - r), y0 + alza(s1, 0) + h0, d0 - r), (s1 * (w0 - r), y0 + alza(s1, 0) + h1, d0 - r), (s0 * (w0 - r), y0 + alza(s0, 0) + h1, d0 - r)]
                    self.cara([((x + signo * p[2]) if eje else (x + signo * p[0]), p[1], (z - signo * p[0]) if eje else (z + signo * p[2])) for p in q], cp, col, .8)
        for s in (1, -1): panel(0, s)
        if estilo == 'cuatro':
            for s in (1, -1): panel(1, s)
        else:
            for s in (1, -1):                                     # hastiales
                p = [(x + s * (A - vuelo * .7), y, z - s * -F), (x + s * (A - vuelo * .7), y, z - s * F)] ; k = [borde(t, 0) for t in np.linspace(0, 1, capas + 1)]
                pts = [(x + s * (A - vuelo * .6), q[0] - .1, z + s * q[2]) for q in k] + [(x + s * (A - vuelo * .6), q[0] - .1, z - s * q[2]) for q in k[-2::-1]]
                self.cara(pts, 'yeso', '#b9ae98', .8)
        yb = y + alto; bajo_ = y - .24; self.cara([(x - A + .15, bajo_, z - F + .15), (x + A - .15, bajo_, z - F + .15), (x + A - .15, bajo_, z + F - .15), (x - A + .15, bajo_, z + F - .15)], 'madera', bajo, .45)
        self.caja(x, yb - .10, z, cumbre * 2 + .1, .30, .34, 'liso', remate, bisel=.08)
        for s in (1, -1): self.caja(x + s * cumbre, yb - .06, z, .26, .62, .30, 'liso', remate, bisel=.08)
        if estilo == 'cuatro':
            for sx in (1, -1):
                for sz in (1, -1):
                    pts = [(x + sx * mez(A, cumbre, t), y + alto * t ** (1 + curva * 2.2) + curva * 1.5 * (1 - t) ** 2 + .07, z + sz * F * (1 - t)) for t in np.linspace(0, 1, 5)]
                    for p, q in zip(pts, pts[1:]): self.viga(p, q, .22, .2, 'liso', remate)

    def ventana(self, x, y, a, h, z=0, color=None, marco='#3a3f45', hondo=.09, repisa=True):
        """Ventana en el plano z del marco actual. El color guarda su azar: r, si está encendida; g, el tono de la luz."""
        r = self.azar.random(3) if color is None else color; e = .06
        n = max(1, round(a / 1.35)); self.cara([(x - a / 2, y, z + .02), (x + a / 2, y, z + .02), (x + a / 2, y + h, z + .02), (x - a / 2, y + h, z + .02)], 'ventana', tuple(r), 1, [(0, 1), (n, 1), (n, 0), (0, 0)])
        self.caja(x, y + h, z + hondo / 2, a + e * 2, e, hondo, 'liso', marco, 'b'); 
        for s in (-1, 1): self.caja(x + s * (a / 2 + e / 2), y, z + hondo / 2, e, h, hondo, 'liso', marco, 'bdu')
        self.caja(x, y - e, z + (hondo + .08 * repisa) / 2, a + e * 2 + .1 * repisa, e, hondo + .08 * repisa, 'liso', marco, 'b')

    def rotulo(self, x, y, z, a, h, celdas, color, hondo=.16, apaisado=False, giro=0, fuerza=1.6, marco='#22252b'):
        """Letrero de luz. `celdas`: signos del atlas; en vertical, uno por tramo."""
        with self.en(x, y, z, giro):
            self.caja(0, 0, -hondo / 2, a, h, hondo - .02, 'liso', marco)
            k = len(celdas)
            for j, c in enumerate(celdas):
                u, v = c % 4 / 4, c // 4 / 4; e = .012
                if apaisado: x0, x1, y0, y1 = -a / 2 + a * j / k, -a / 2 + a * (j + 1) / k, 0, h; va, vb = v + .055, v + .195
                else: x0, x1, y0, y1 = -a / 2, a / 2, h - h * (j + 1) / k, h - h * j / k; va, vb = v + e, v + .25 - e
                self.cara([(x0, y0, .01), (x1, y0, .01), (x1, y1, .01), (x0, y1, .01)], 'rotulo', color, 1, [(u + e, vb), (u + .25 - e, vb), (u + .25 - e, va), (u + e, va)])
                if not apaisado: self.cara([(x1, y0, -hondo), (x0, y0, -hondo), (x0, y1, -hondo), (x1, y1, -hondo)], 'rotulo', color, 1, [(u + e, vb), (u + .25 - e, vb), (u + .25 - e, va), (u + e, va)])
            self.luz(0, h / 2, .5, color, fuerza * (a * h) ** .5, 5 + 2 * max(a, h))

    def panel(self, x, y, z, a, h, color, giro=0, luz=0, alcance=6):
        """Rectángulo que da luz propia."""
        with self.en(x, y, z, giro):
            self.cara([(-a / 2, 0, 0), (a / 2, 0, 0), (a / 2, h, 0), (-a / 2, h, 0)], 'luz', color)
            if luz: self.luz(0, h / 2, .4, color, luz, alcance)

    def luz(self, x, y, z, color, fuerza=1, alcance=8): self.luces.append((*self.punto(x, y, z), *(lineal(color) if isinstance(color, str) else color), fuerza, alcance))

    # --- lo que se pisa y lo que choca: (x, z, medio ancho, medio fondo, giro, altura atrás, altura delante, alto)
    def suelo(self, x, z, a, f, y, y1=None):
        p = self.punto(x, 0, z); d = self.m[1, 3]; self.suelos.append((p[0], p[2], a / 2, f / 2, self.giro(), y + d, (y if y1 is None else y1) + d, 0))

    def choque(self, x, z, a, f, y0=0, y1=3, y0b=None):
        p = self.punto(x, 0, z); d = self.m[1, 3]; self.cajas.append((p[0], p[2], a / 2, f / 2, self.giro(), y0 + d, (y0 if y0b is None else y0b) + d, y1 - y0))

    # --- partes comunes
    def rampa(self, x, z, a, largo, y0, y1, capa='hormigon', color='#777a7c', peldano=.17, canto=.22, zanca='#3b4148', baranda=(True, True), abierta=False, tablero='liso'):
        """Tramo de escalera que sube hacia +z. Se pisa como un plano inclinado."""
        n = max(2, round(abs(y1 - y0) / peldano)); hh, ll = (y1 - y0) / n, largo / n
        for k in range(n):
            yy, zz = y0 + hh * (k + 1), z - largo / 2 + ll * (k + .5)
            if abierta: self.caja(x, yy - .06, zz, a, .06, ll + .04, capa, color)
            else: self.caja(x, yy - hh - canto * .6, zz, a, hh + canto * .6, ll, capa, color, 'b', ao=(.7, 1))
        self.suelo(x, z, a, largo, y0 + hh * .5, y1 + 0 * hh)
        for s, hay in zip((-1, 1), baranda):
            if zanca: self.viga((x + s * a / 2, y0 - .02, z - largo / 2), (x + s * a / 2, y1 - .02, z + largo / 2), .07, .30, 'liso', zanca)
            if hay: self.baranda((x + s * (a / 2 - .02), y0 + .05, z - largo / 2), (x + s * (a / 2 - .02), y1 + .05, z + largo / 2), zanca or color)

    def baranda(self, a, b, color='#3b4148', alto=1.02, cada=1.1, grueso=.022, choca=True, capa='liso'):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); n = max(1, round(l / cada)); up = np.array([0, alto, 0])
        for k in range(n + 1): p = a + (b - a) * k / n; self.tubo(p, p + up, grueso, 4, capa, color)
        for q in (1, .55): self.tubo(a + up * q, b + up * q, grueso * (1.15 if q == 1 else .8), 4, capa, color)
        if choca:
            c = (a + b) / 2; g = math.atan2(b[0] - a[0], b[2] - a[2])
            with self.en(c[0], 0, c[2], g): self.choque(0, 0, .10, l if abs(b[1] - a[1]) < .01 else math.hypot(b[0] - a[0], b[2] - a[2]), a[1], a[1] + alto, b[1])

    def datos(self):
        return dict(v=np.vstack(self.v), n=np.vstack(self.n), uv=np.vstack(self.uv), c=np.vstack(self.c), i={k: np.array(t, np.int32) for k, t in self.i.items()})


def mez(a, b, t): return a + (b - a) * t


def pieza(nombre, **k):
    """Decorador: la función recibe la pieza vacía y la construye."""
    def f(g): g(Pieza(nombre, **k)); return g
    return f
