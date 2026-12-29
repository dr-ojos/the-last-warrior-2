"""Piezas de La Senda del Dragón. Se suman a las de los pueblos y la flora del mundo abierto, que se reutilizan."""
import math, os
import numpy as np
from mundo_kit import *
from mundo_kit import mez
import mundo_pueblo
from mundo_pueblo import ROJO, MADERA, OSCURA, muro_casa
from mundo_flora import Arbol, HOJAS, ORO, ancha, mata, roca, siembra
AQUI = os.path.dirname(os.path.abspath(__file__)); ORO_, PIEDRA, LACRE = '#c99a3a', '#a7a59c', '#c23a22'


# --- estatuas: mallas ya talladas (dragon_estatuas.py)
def estatua(p, clave, k, x=0, y=0, z=0, color='#a9a89e', giro=0):
    d = np.load(f'{AQUI}/../../salida/entornos/dragon_estatuas.npz'); v, t = d[clave + '_v'] * k, d[clave + '_t']; c, s = math.cos(giro), math.sin(giro); v = np.column_stack([v[:, 0] * c + v[:, 2] * s + x, v[:, 1] + y, -v[:, 0] * s + v[:, 2] * c + z]); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v)
    for q in range(3): np.add.at(n, t[:, q], f)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; ao = .58 + .42 * suave(-.7, .7, n[:, 1]); col = np.tile(lineal(color), (len(v), 1))
    p.v.append(v); p.n.append(n); p.uv.append(v[:, :2] / 3.2); p.c.append(np.column_stack([col, ao])); p.i.setdefault('roca', []).extend([tuple(q) for q in (t + p.cuenta)]); p.cuenta += len(v)
def suave(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


@pieza('coloso', lejos=1)
def _(p): estatua(p, 'coloso', 44, 0, -1.2); p.choque(0, 0, 26, 40, -2, 40)
@pieza('nio', lejos=1)
def _(p):                                                             # guardián de 13 m con la espada clavada
    p.caja(0, -1.5, 0, 9, 2.7, 9, 'sillar', PIEDRA, 'd', choca=True); p.caja(0, 1.2, 0, 7.6, .5, 7.6, 'piedra', PIEDRA, bisel=.12); estatua(p, 'nio', 7, 0, 1.7, -.6); y = 1.7 + 8.75
    p.viga((0, 1.7, 1.75), (0, y - .6, 1.75), .95, .28, 'roca', '#b4b8ba'); p.caja(0, y - .6, 1.75, 2.2, .3, .9, 'roca', '#8d8878', bisel=.08); p.tubo((0, y - .3, 1.75), (0, y + 1.5, 1.75), .24, 8, 'roca', '#7c7468'); p.choque(0, 0, 7, 7, 1, 14)


# --- la espada del coloso, de canto a canto del abismo. 146 m en z; la guarda queda en +z
def puente_hoja(p, z0, z1, n, ancho, f, punta=0):
    zs = np.linspace(z0, z1, n + 1); w = lambda z: ancho * (1 if z > z0 + punta else math.sqrt(max(.02, (z - z0) / punta))); acero, filo, lomo = '#aab4bc', '#dfe7ea', '#7d8890'
    for a, b in zip(zs, zs[1:]):
        ya, yb, wa, wb = f(a), f(b), w(a), w(b); q = lambda x0, x1, dy0, dy1, col, ao=1: p.cara([(x0 * wa, ya + dy0, a), (x0 * wb, yb + dy0, b), (x1 * wb, yb + dy1, b), (x1 * wa, ya + dy1, a)], 'liso', col, ao)
        q(-.5, -.30, 0, 0, lomo); q(-.30, .22, 0, 0, acero); q(.22, .30, 0, -.03, '#c9d3d8'); q(.30, .5, -.03, -.9, filo); q(.5, .1, -.9, -1.9, acero, .6); q(.1, -.5, -1.9, -1.9, lomo, .45); q(-.5, -.5, -1.9, 0, lomo, .8)
        p.suelo(-.08 * (wa + wb) / 2, (a + b) / 2, (wa + wb) / 2 * .80, b - a + .04, ya, yb)
        for s, x in ((-1, -.5), (1, .33)):
            with p.en(x * (wa + wb) / 2, 0, (a + b) / 2): p.choque(0, 0, .3, b - a, ya, ya + 1.2, yb)
@pieza('espada_coloso', lejos=1)
def _(p):
    f = lambda z: 1.5 * math.sin((z + 76) / 142 * math.pi); puente_hoja(p, -76, 66, 48, 8.4, f, 9); r = p.azar
    for k in range(26):                                               # musgo y hierba que ha crecido encima
        z = r.uniform(-60, 60); x = r.uniform(-4.0, -2.0); s = .4 + r.random() * .9; p.caja(x, f(z) - .1, z, s * 1.6, .16 + r.random() * .12, s * 2.2, 'paja', '#5f7d34', giro=r.random() * 3, bisel=.06)
    for z in np.arange(-54, 60, 19.):                                 # cuerdas sagradas con papeles
        y = f(z); p.cil(-4.3, y - .4, z, .22, .16, 3.1, 7, 'madera', MADERA); p.cil(2.9, y - .4, z, .22, .16, 3.1, 7, 'madera', MADERA); q = [(-4.3 + 7.2 * t, y + 2.5 - .7 * math.sin(math.pi * t), z) for t in np.linspace(0, 1, 9)]
        for a, b in zip(q, q[1:]): p.tubo(a, b, .10, 6, 'paja', '#d8bf86')
        for a in q[1:-1:2]:
            for s in (1, -1): p.cara([(a[0] - .14, a[1] - .75, z), (a[0] + .14, a[1] - .75, z + .05), (a[0] + .14, a[1], z), (a[0] - .14, a[1], z)][::s], 'liso', '#f4f0e6')
    # la guarda, un disco de 13 m de radio con el paso abierto en el centro
    R, z0, z1 = 13., 66, 67.6; m = 40; hueco = lambda t: min(3.9 / max(1e-3, abs(math.cos(t))), 7.4 / max(1e-3, abs(math.sin(t)))); pt = lambda t, r_, z: (math.cos(t) * r_, 1.8 + math.sin(t) * r_, z)
    for k in range(m):
        a, b = k / m * 6.2832, (k + 1) / m * 6.2832; ra, rb = R * (1 + .05 * math.cos(a * 8)), R * (1 + .05 * math.cos(b * 8)); ha, hb = hueco(a), hueco(b); col = '#6b6a5c'
        p.cara([pt(a, ha, z1), pt(a, ra, z1), pt(b, rb, z1), pt(b, hb, z1)], 'oxido', col); p.cara([pt(b, hb, z0), pt(b, rb, z0), pt(a, ra, z0), pt(a, ha, z0)], 'oxido', col); p.cara([pt(a, ra, z0), pt(b, rb, z0), pt(b, rb, z1), pt(a, ra, z1)], 'liso', ORO_); p.cara([pt(a, ha, z1), pt(b, hb, z1), pt(b, hb, z0), pt(a, ha, z0)], 'liso', ORO_, .8)
    p.suelo(0, 66.8, 7.6, 2.4, 0); p.choque(-8.6, 66.8, 9.2, 1.6, -4, 14); p.choque(8.6, 66.8, 9.2, 1.6, -4, 14)
@pieza('puno_coloso', lejos=1)
def _(p):                                                             # la empuñadura, 34 m, trenzada en rombos
    n = 17; R = lambda z: 2.7 + .35 * math.cos(z / 34 * 6.28)
    for k in range(n):
        z0, z1 = -17 + k * 2, -15 + k * 2; m = 12
        for j in range(m):
            a, b = j / m * 6.2832, (j + 1) / m * 6.2832; q = lambda t, z: (math.sin(t) * R(z) * 1.25, 1.2 + math.cos(t) * R(z), z); c = '#23324a' if (j + k) % 3 else '#d9d2bd'; p.cara([q(a, z1), q(b, z1), q(b, z0), q(a, z0)][::-1], 'paja', c)
    for z, r_ in ((-17.6, 3.6), (17, 3.5)): p.cil(0, 1.2, 0, .01, .01, .01, 3) if False else None; p.caja(0, -1.8, z, r_ * 2, 6.2, 1.2, 'liso', ORO_, bisel=.6)
    p.choque(0, 0, 7, 35, -3, 4.5)


# --- puentes
@pieza('puente_colgante', lejos=1)
def _(p):                                                             # 88 m en z, extremos a cota 0
    L, C, w = 88., 3.4, 3.4; f = lambda z: -C * (1 - (2 * z / L) ** 2); r = p.azar; n = 170
    for k in range(n):
        z = -L / 2 + L * (k + .5) / n; t = 8 * C * z / L / L
        if r.random() < .06 and 6 < k < n - 6: continue
        g = r.normal() * .03; a = w / 2 * (.94 + .10 * r.random()); p.cara([(-a, f(z) + g, z - .22), (-a, f(z) + g, z + .22), (a, f(z) - g, z + .22), (a, f(z) - g, z - .22)], 'madera', ['#a07850', '#8b6644', '#b38a60'][k % 3]); p.cara([(-a, f(z) - .08, z + .22), (a, f(z) - .08, z + .22), (a, f(z), z + .22), (-a, f(z), z + .22)], 'madera', '#6a4c34', .7)
    m = 44
    for k in range(m):
        a, b = -L / 2 + L * k / m, -L / 2 + L * (k + 1) / m; h = lambda z: f(z) + 1.15 + .35 * (2 * z / L) ** 4 * 2
        for s in (-1, 1):
            x = s * w / 2; p.tubo((x, f(a) - .06, a), (x, f(b) - .06, b), .07, 5, 'paja', '#b08c58'); p.tubo((x * 1.06, h(a), a), (x * 1.06, h(b), b), .06, 5, 'paja', '#c8a468'); p.tubo((x * 1.06, h(a), a), (x, f(a), a), .03, 4, 'paja', '#b08c58')
            if k % 4 == 2: c = ['#d6452c', '#f2efe6', '#2f8f8a', '#e8b23a'][k // 4 % 4]; [p.cara([(x * 1.06, h(a) - .62, a + .05), (x * 1.06 + s * .12, h(b) - .62, b - .35), (x * 1.06, h(b), b - .3), (x * 1.06, h(a), a)][::q], 'liso', c) for q in (1, -1)]
            with p.en(x, 0, (a + b) / 2): p.choque(0, 0, .12, b - a, f(a), f(a) + 1.1, f(b))
        p.suelo(0, (a + b) / 2, w + .2, b - a + .06, f(a), f(b))
    for e in (-1, 1):
        for s in (-1, 1): p.cil(s * (w / 2 + .35), -2, e * (L / 2 + .5), .34, .26, 6.6, 9, 'madera', LACRE, choca=True); p.cil(s * (w / 2 + .35), 4.6, e * (L / 2 + .5), .4, .06, .5, 9, 'liso', '#2a2422'); p.tubo((s * (w / 2 + .35), 4.0, e * (L / 2 + .5)), (s * (w / 2 + .1), 1.9, e * (L / 2 - 2)), .06, 5, 'paja', '#c8a468')
        p.viga((-w / 2 - 1.1, 4.1, e * (L / 2 + .5)), (w / 2 + 1.1, 4.1, e * (L / 2 + .5)), .3, .34, 'madera', LACRE); p.suelo(0, e * (L / 2 + 1), w + 1, 2.4, 0)
        for s in (-1, 1): p.cil(s * 1.2, 3.25, e * (L / 2 + .5), .2, .2, .5, 8, 'luz', '#ffb060')
        p.luz(0, 3, e * (L / 2 + .5), '#ffa850', 2.2, 10)


def puente_alto(nombre, largo, roto=False, w=8.4):
    """Puente de piedra y laca sobre las nubes; `roto`: el extremo +z acaba en el aire."""
    p = Pieza(nombre, lejos=1); n = round(largo / 4); f = (lambda t: .9 * t) if roto else (lambda t: 2.6 * (1 - (2 * t - 1) ** 2)); r = p.azar
    for k in range(n):
        a, b = k / n, (k + 1) / n; z0, z1 = -largo / 2 + largo * a, -largo / 2 + largo * b; y0, y1 = f(a), f(b); falta = roto and k >= n - 1
        for j in range(4):
            x0, x1 = -w / 2 + w * j / 4, -w / 2 + w * (j + 1) / 4
            if falta and r.random() < .55: continue
            c = ['#b9b4a6', '#aaa698', '#c4bfb0'][int(r.integers(3))]; p.cara([(x0 + .03, y0, z0 + .03), (x0 + .03, y1, z1 - .03), (x1 - .03, y1, z1 - .03), (x1 - .03, y0, z0 + .03)], 'piedra', c); p.cara([(x0, y0 - 1.1, z0), (x1, y0 - 1.1, z0), (x1, y1 - 1.1, z1), (x0, y1 - 1.1, z1)], 'piedra', '#77756c', .5)
            for zz, yy, q in ((z1, y1, 1), (z0, y0, -1)): p.cara([(x0, yy - 1.1, zz), (x1, yy - 1.1, zz), (x1, yy, zz), (x0, yy, zz)][::q], 'piedra', '#8d8a80', .7) if (falta or k in (0, n - 1) or roto) else None
        if not falta or not roto: p.suelo(0, (z0 + z1) / 2, w, z1 - z0 + .04, y0, y1)
        for s in (-1, 1):
            if falta: continue
            x = s * w / 2; p.viga((x, y0 - .6, z0), (x, y1 - .6, z1), .5, 1.3, 'piedra', '#9d998d')
            if not (roto and k > n - 3 and s > 0):
                for h, g in ((1.05, .20), (.55, .12)): p.viga((x, y0 + h, z0), (x, y1 + h, z1), g, g, 'madera', LACRE)
            p.caja(x, y0 - .1, z0, .42, 1.5, .42, 'madera', LACRE); p.cil(x, y0 + 1.4, z0, .24, .05, .42, 8, 'liso', ORO_)
            with p.en(x, 0, (z0 + z1) / 2): p.choque(0, 0, .4, z1 - z0, y0, y0 + 1.1, y1)
    pilas = [-largo / 2 + 13 + q * 26 for q in range(int((largo - 6) // 26))]
    for z in pilas:
        y = f((z + largo / 2) / largo); p.caja(0, -120, z, w * .74, 119 + y, 3.6, 'sillar', '#8f8d84', 'ud', ao=(.8, 1)); p.caja(0, y - 6, z, w * .92, 5, 4.6, 'sillar', '#a19e93', 'd', bisel=.4)
        for s in (-1, 1):                                             # arranque del arco
            for q in range(5): t0, t1 = q / 5, (q + 1) / 5; p.viga((0, y - 1.2 - 5.5 * (1 - t0) ** 2, z + s * (2 + 10.8 * t0)), (0, y - 1.2 - 5.5 * (1 - t1) ** 2, z + s * (2 + 10.8 * t1)), w * .8, 1.0, 'sillar', '#8f8d84') if not (roto and z + s * 12 > largo / 2) else None
    for z in np.arange(-largo / 2 + 2, largo / 2 - 3, 13):
        for s in (-1, 1):
            y = f((z + largo / 2) / largo); x = s * (w / 2 - .1); p.cil(x, y + 1.4, z, .11, .09, 1.7, 6, 'liso', '#2c2826'); p.cil(x, y + 3.0, z, .30, .34, .62, 6, 'luz', '#ffc070'); p.cil(x, y + 3.62, z, .52, .05, .34, 6, 'liso', '#2c2826')
        p.luz(0, f((z + largo / 2) / largo) + 2.6, z, '#ffa850', 1.9, 9)
puente_alto('puente_cielo', 104.8); puente_alto('puente_roto', 30, True)


# --- torii, puertas y templo
@pieza('torii_senda')
def _(p):                                                             # 6,8 m de paso
    for x in (-3.6, 3.6): p.cil(x, -.4, 0, .46, .42, .9, 10, 'liso', '#26221f'); p.cil(x, .5, 0, .30, .26, 5.6, 10, 'madera', LACRE, choca=True)
    p.caja(0, 4.7, 0, 9.0, .36, .28, 'madera', LACRE); p.caja(0, 5.05, 0, .62, 1.1, .2, 'madera', '#2c2826'); p.caja(0, 5.15, .11, .44, .9, .02, 'liso', ORO_)
    for s in (-1, 1): p.viga((0, 6.2, 0), (s * 5.2, 6.52, 0), .46, .38, 'madera', LACRE); p.viga((0, 6.5, 0), (s * 5.5, 6.9, 0), .64, .26, 'liso', '#26221f')
@pieza('torii_mar', lejos=1)
def _(p):                                                             # 26 m, con las patas en el agua
    for x in (-9, 9):
        p.cil(x, -7, 0, 1.55, 1.3, 25, 14, 'madera', LACRE, choca=True); p.cil(x, -7, 0, 2.2, 2.0, 7.6, 14, 'roca', '#6f6f68')
        for z in (-4.2, 4.2): p.cil(x, -7, z, .85, .7, 14.5, 12, 'madera', LACRE); p.cil(x, 7.5, z, 1.1, .1, .8, 12, 'liso', '#26221f'); p.viga((x, 1.8, 0), (x, 1.8, z * 1.15), .6, .8, 'madera', LACRE); p.viga((x, 5.6, 0), (x, 5.6, z * 1.2), .6, .8, 'madera', LACRE)
    p.caja(0, 13.6, 0, 24, 1.4, 1.2, 'madera', LACRE); p.caja(0, 15, 0, 2.4, 3.4, .7, 'madera', '#2c2826'); p.caja(0, 15.3, .37, 1.8, 2.8, .05, 'liso', ORO_)
    for s in (-1, 1): p.viga((0, 18.6, 0), (s * 7.5, 18.8, 0), 1.8, 1.5, 'madera', LACRE); p.viga((s * 7.4, 18.8, 0), (s * 14, 20.0, 0), 1.8, 1.5, 'madera', LACRE); p.viga((0, 19.8, 0), (s * 7.6, 20.1, 0), 2.5, 1.0, 'teja', '#3d4a50'); p.viga((s * 7.5, 20.1, 0), (s * 14.8, 21.6, 0), 2.5, 1.0, 'teja', '#3d4a50')
    q = [(-8.6 + 17.2 * t, 12.6 - 2.6 * math.sin(math.pi * t), .2) for t in np.linspace(0, 1, 15)]
    for a, b, t in zip(q, q[1:], np.linspace(0, 1, 14)): p.tubo(a, b, .34 + .5 * math.sin(math.pi * t), 8, 'paja', '#d8bf86')
    for a in q[2:-2:2]: p.tubo(a, (a[0], a[1] - 2.6, a[2]), .12, 5, 'paja', '#e8d5a4', .42); [p.cara([(a[0] + .7, a[1] - 2.2, .2), (a[0] + 1.3, a[1] - 2.3, .3), (a[0] + 1.3, a[1] - .2, .2), (a[0] + .7, a[1] - .2, .2)][::s], 'liso', '#f6f2e8') for s in (1, -1)]


def gradas(nombre, largo, sube, a, cada=9.):
    p = Pieza(nombre, lejos=1); p.rampa(0, 0, a, largo, 0, sube, 'piedra', '#b4b0a4', .19, zanca=None, baranda=(False, False), canto=3)
    for s in (-1, 1):
        x = s * (a / 2 + .45); p.viga((x, -.1, -largo / 2), (x, sube - .1, largo / 2), .9, 1.5, 'sillar', '#9b988d')
        with p.en(x, 0, 0): p.choque(0, 0, .9, largo, 0, .9, sube)
        for z in np.arange(-largo / 2 + 1, largo / 2, cada): y = sube * (z / largo + .5); p.caja(x, y, z, 1.0, 1.5, 1.0, 'piedra', '#a7a498', bisel=.1); p.cil(x, y + 1.5, z, .34, .5, .5, 8, 'liso', '#2c2826'); p.cil(x, y + 1.9, z, .38, .10, .8, 8, 'luz', '#ff9a40', False); p.luz(x, y + 2.2, z, '#ff9440', 2.2, 10)
gradas('gradas_1', 54, 8, 8.4); gradas('gradas_2', 138.8, 26, 13, 11.5)


@pieza('puerta_dragon', lejos=1)
def _(p):                                                             # portón de dos cuerpos, 8 m de paso
    for s in (-1, 1):
        x = s * 7.4; p.caja(x, -1, 0, 6.4, 2.2, 8, 'sillar', '#a19e93', 'd', bisel=.2, choca=True)
        with p.en(x, 1.2, 0): muro_casa(p, 5.2, 5.6, 5.4, 'madera', LACRE, sem=3 + s)
        p.choque(x, 0, 5.4, 6, 1, 8); [p.cil(s * 4.35, -.3, z, .5, .44, 7.2, 12, 'madera', LACRE, choca=True) for z in (-3.2, 3.2)]
    for z in (-3.2, 3.2): p.caja(0, 6.2, z, 21, .8, .7, 'madera', LACRE); p.caja(0, 7.0, z, 21, .3, .9, 'liso', ORO_)
    p.tejado(0, 7.4, 0, 20.4, 8.4, 1.9, 2.4, 'cuatro', '#35525a', curva=.34, remate='#c99a3a'); 
    with p.en(0, 8.7, 0): muro_casa(p, 14, 5, 3.2, 'yeso', '#ece4d2', sem=9)
    p.tejado(0, 12.0, 0, 14, 5, 4.2, 2.8, 'cuatro', '#35525a', curva=.42, remate='#c99a3a'); p.caja(0, 7.1, 4.0, 4.2, 1.7, .3, 'madera', '#2c2826'); p.caja(0, 7.3, 4.16, 3.6, 1.3, .03, 'liso', ORO_)
    for s in (-1, 1): p.cil(s * 2.6, 4.6, 3.4, .62, .62, 1.5, 12, 'luz', '#ff6a30'); p.cil(s * 2.6, 6.1, 3.4, .4, .4, .2, 10, 'liso', '#26221f'); p.cil(s * 2.6, 4.4, 3.4, .4, .4, .2, 10, 'liso', '#26221f'); p.luz(s * 2.6, 4.6, 4.6, '#ff8a40', 3.6, 13)


@pieza('templo_dragon', lejos=1)
def _(p):                                                             # 46 m de ancho, tres cubiertas
    p.caja(0, -4, 0, 46, 6.4, 30, 'sillar', '#a19e93', 'd', bisel=.3, choca=True); p.caja(0, 2.4, 0, 43, .5, 27, 'piedra', '#c4bfb0', bisel=.15)
    with p.en(0, 0, 18.2): p.rampa(0, 0, 13, 6.6, 2.4, 0, 'piedra', '#c4bfb0', .2, zanca=None, baranda=(False, False), canto=2)
    y = 2.9; medidas = [(30, 17, 6.2, 4.6), (22, 12, 4.4, 3.6), (14, 8, 3.8, 3.2)]
    for k, (a, f, h, v) in enumerate(medidas):
        with p.en(0, y, 0): muro_casa(p, a, f, h, 'madera' if k != 1 else 'yeso', LACRE if k != 1 else '#ece4d2', sem=40 + k)
        n = max(4, round(a / 4))
        for j in range(n + 1): x = (-a / 2 - 2) + (a + 4) * j / n; [p.cil(x, y - .3, s * (f / 2 + 2), .36, .32, h + .3, 10, 'madera', LACRE) for s in (-1, 1)]
        for s in (-1, 1): p.caja(0, y + h - .5, s * (f / 2 + 2), a + 5, .5, .5, 'madera', LACRE); p.caja(0, y + h, s * (f / 2 + 2), a + 5, .16, .7, 'liso', ORO_)
        ultimo = k == 2; p.tejado(0, y + h + .1, 0, a + 3, f + 3, 5.6 if ultimo else 2.6, v, 'cuatro', '#2f565e', curva=.40, remate='#c99a3a', capas=5)
        for s in (-1, 1):
            for z in (-1, 1): p.tubo((s * (a / 2 + 1.5 + v), y + h + .75, z * (f / 2 + 1.5 + v)), (s * (a / 2 + 2.8 + v), y + h + 2.0, z * (f / 2 + 2.6 + v)), .22, 6, 'liso', ORO_, .05); p.cil(s * (a / 2 + 1.2 + v), y + h - .9, z * (f / 2 + 1.2 + v), .30, .40, .8, 8, 'liso', ORO_)
        for x in np.linspace(-a / 2, a / 2, 5 if k < 2 else 3): p.cil(x, y + h - 2.0, f / 2 + 2.6, .42, .42, 1.1, 10, 'luz', '#ff7a34')
        p.luz(0, y + 3, f / 2 + 5, '#ff9444', 5.5, 24); y += h + (1.9 if not ultimo else 0)
    y += 5.6
    for s in (-1, 1): q = [(s * 3.2, y - .4, 0), (s * 4.4, y + 1.0, 0), (s * 4.0, y + 2.6, 0), (s * 2.9, y + 3.2, 0)]; [p.tubo(a, b, .42 - .1 * j, 7, 'liso', ORO_, .32 - .1 * j) for j, (a, b) in enumerate(zip(q, q[1:]))]
    p.choque(0, 0, 40, 25, 2, 24)


# --- descansos, sellos y cosas de la senda
@pieza('descanso')
def _(p):                                                             # capilla con campana donde se guarda el viaje
    p.caja(0, 0, 0, 3.6, .4, 3.0, 'sillar', PIEDRA, 'd', bisel=.08, choca=True); p.caja(0, .4, -.3, 1.9, .9, 1.5, 'piedra', PIEDRA, bisel=.06); p.caja(0, 1.3, -.3, 1.5, 1.4, 1.1, 'madera', LACRE); p.caja(0, 1.42, .27, 1.05, 1.1, .04, 'luz', '#ffc070'); [p.caja(x, 1.4, .3, .05, 1.15, .05, 'madera', '#2c2826') for x in (-.5, -.25, 0, .25, .5)]
    p.tejado(0, 2.75, -.3, 1.6, 1.3, .95, .75, 'dos', '#35525a', curva=.34, remate='#c99a3a')
    for s in (-1, 1): p.caja(s * 1.35, .4, .9, .34, 1.1, .34, 'piedra', PIEDRA, bisel=.05); p.cil(s * 1.35, 1.5, .9, .26, .30, .42, 6, 'luz', '#ffb458'); p.cil(s * 1.35, 1.92, .9, .46, .06, .32, 6, 'piedra', PIEDRA)
    p.tubo((-.7, 2.7, .75), (.7, 2.7, .75), .07, 6, 'paja', '#e0c68c'); p.luz(0, 1.8, 1.6, '#ffb458', 3.4, 13)
@pieza('sello')
def _(p):                                                             # altar del sello; la gema la pone el juego
    for k, (a, h) in enumerate(((6.4, .35), (4.9, .35), (3.4, .4))): p.cil(0, sum((.35, .35, .4)[:k]), 0, a / 2, a / 2 - .08, h, 8, 'piedra', ['#a7a498', '#b9b5a8', '#c8c3b4'][k], suave=False)
    p.choque(0, 0, 3.2, 3.2, 0, 1.6); p.cil(0, 1.1, 0, .85, .62, .5, 8, 'piedra', '#8d8a80', suave=False); p.cil(0, 1.6, 0, .62, .9, .3, 8, 'liso', ORO_, suave=False)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; x, z = math.sin(a) * 2.7, math.cos(a) * 2.7; p.caja(x, 0, z, .5, 2.7, .5, 'piedra', '#a7a498', bisel=.08, choca=True); p.cil(x, 2.7, z, .22, .3, .4, 6, 'luz', '#7fe8ff'); p.cil(x, 3.1, z, .42, .05, .3, 6, 'piedra', '#a7a498'); b = a + math.pi / 2; q = [(mez(x, math.sin(b) * 2.7, t), 2.35 - .5 * math.sin(math.pi * t), mez(z, math.cos(b) * 2.7, t)) for t in np.linspace(0, 1, 6)]; [p.tubo(c, d, .06, 5, 'paja', '#e0c68c') for c, d in zip(q, q[1:])]
@pieza('banderines')
def _(p):                                                             # 14 m en x
    for s in (-1, 1): p.cil(s * 7, -.4, 0, .11, .08, 5.4, 6, 'madera', MADERA, choca=True)
    q = [(-7 + 14 * t, 4.8 - 1.5 * math.sin(math.pi * t), 0) for t in np.linspace(0, 1, 15)]; c = ['#2f7fb8', '#f4f0e6', '#d6452c', '#3f9a5a', '#e8b23a']
    for k, (a, b) in enumerate(zip(q, q[1:])): p.tubo(a, b, .025, 3, 'liso', '#e8dcc0'); [p.cara([(a[0] + .1, a[1] - .75, .1), (b[0] - .1, b[1] - .75, .14), (b[0] - .1, b[1] - .02, 0), (a[0] + .1, a[1] - .02, 0)][::s], 'liso', c[k % 5]) for s in (1, -1)]
@pieza('farolillo')
def _(p): p.caja(0, 0, 0, .5, .06, .5, 'madera', MADERA); p.caja(0, .06, 0, .4, .44, .4, 'luz', '#ffb060'); p.luz(0, .4, 0, '#ffa850', .8, 4)
@pieza('mastil')
def _(p):                                                             # estandarte alto de la peregrinación
    p.cil(0, -.5, 0, .14, .08, 9.5, 7, 'madera', '#3a2c24', choca=True); p.tubo((0, 8.6, 0), (1.7, 8.6, 0), .05, 5, 'madera', '#3a2c24'); n = 9; f = lambda y: .16 * math.sin(y * 1.5)
    for k in range(n):
        y0, y1 = 8.5 - k * .72, 8.5 - (k + 1) * .72; c = LACRE if k not in (1, 2) else '#f4ead2'
        for s in (1, -1): p.cara([(.12, y1, f(y1)), (1.6, y1, f(y1) * 1.6), (1.6, y0, f(y0) * 1.6), (.12, y0, f(y0))][::s], 'yeso', c)
    p.cil(0, 9, 0, .16, .02, .4, 6, 'liso', ORO_)
@pieza('nao', lejos=1)
def _(p):                                                             # naufragio de 38 m, partido y vencido
    q = [(-19, .6, 9.5), (-17, 3.2, 7.6), (-12, 4.8, 6.0), (-4, 5.4, 5.2), (4, 5.4, 5.0), (11, 4.4, 5.6), (16, 2.4, 7.0), (19.5, .3, 9.2)]
    for i, ((z0, w0, h0), (z1, w1, h1)) in enumerate(zip(q, q[1:])):
        for s in (1, -1):
            for k in range(5):
                if s > 0 and i in (3, 4) and k in (1, 2, 3): continue       # el boquete
                g = lambda w, h, t: (s * w * math.sin(t * math.pi / 2) ** .6, h * t - 1.0 * (1 - t)); a, b, c, d = g(w0, h0, k / 5), g(w1, h1, k / 5), g(w1, h1, (k + 1) / 5), g(w0, h0, (k + 1) / 5); e = [(*a, z0), (*b, z1), (*c, z1), (*d, z0)]; col = ['#6d4c36', '#7b573e', '#5f4230'][(k + i) % 3]; p.cara(e[::-s], 'madera', col); p.cara(e[::s], 'madera', '#4a3426', .5)
        if i not in (3, 4): p.cara([(-w0 * .95, h0 * .8, z0), (-w1 * .95, h1 * .8, z1), (w1 * .95, h1 * .8, z1), (w0 * .95, h0 * .8, z0)], 'madera', '#8b6848')
    for z in (-3, 0, 3, 6): [p.tubo((s * 5.0, 4.6, z), (s * 3.6, .4, z), .22, 6, 'madera', '#4f3828') for s in (-1, 1)]
    p.tubo((0, 1, -7), (1.8, 19, -9.5), .5, 9, 'madera', '#7a5a42', .3); p.tubo((0, 2, 8), (-.6, 9.5, 9), .45, 8, 'madera', '#7a5a42', .4); p.tubo((-6.5, 15, -9), (7.5, 17.4, -9.2), .22, 6, 'madera', '#5f4632')
    for k in range(8):
        x0, x1 = -6 + 1.6 * k, -6 + 1.6 * (k + 1); y = 15.1 + .17 * (x0 + 6); l = [9, 7.6, 8.8, 4.6, 6.8, 3.2, 7.4, 5.2][k]; [p.cara([(x0, y - l, -8.4), (x1 - .1, y - l + .7, -8.1), (x1 - .1, y + .2, -9.1), (x0, y, -9.1)][::s], 'yeso', '#e9dfc8' if k % 3 else LACRE) for s in (1, -1)]
    p.choque(0, 0, 9, 36, -1, 7)
@pieza('costillar', lejos=1)
def _(p):                                                             # restos de un dragón antiguo: 40 m en z, se pasa por dentro
    h = '#ece4d0'; n = 10
    for k in range(n):
        z = -19 + 38 * k / (n - 1); r = 6.4 * math.sin(math.pi * (.22 + .62 * k / n)) ** .8; y = 1.35 * r; rota = k in (3, 7)
        for s in (-1, 1):
            q = [(s * r * math.sin(t), -1.4 + y * (1 + math.cos(t)) * .62, z + .9 * math.sin(t)) for t in np.linspace(.08, 2.45 if not (rota and s > 0) else 1.1, 9)]; [p.tubo(a, b, .42 - .035 * j, 7, 'yeso', h, .385 - .035 * j) for j, (a, b) in enumerate(zip(q, q[1:]))]; e = q[-1]; p.choque(e[0], z, .8, .8, -1, 3)
        p.caja(0, -1.4 + y * 1.2, z, 1.5, 1.2, 2.2, 'yeso', h, bisel=.35); p.tubo((0, -.4 + y * 1.24, z), (0, 1.6 + y * 1.24, z - .9), .3, 6, 'yeso', h, .05)


def isla(nombre, R, H, sem):
    """Isla que flota: pradera arriba y raíz de roca debajo."""
    p = Pieza(nombre, 'isla', lejos=1); r = np.random.default_rng(sem); n, m = 26, 9; f = r.random(6) * 6.3; borde = lambda a: R * (1 + .13 * math.sin(a * 2 + f[0]) + .08 * math.sin(a * 5 + f[1])); P = []
    for j in range(m + 1):
        t = j / m; fila = []
        for k in range(n): a = k / n * 6.2832; q = borde(a) * (1 - t) ** .62 * (1 + .16 * math.sin(a * 7 + t * 9 + f[2]) * t) + .02; fila.append((math.sin(a) * q, -H * t ** 1.25 - .5 * (j > 0) + .9 * math.sin(a * 4 + f[3]) * t, math.cos(a) * q))
        P.append(fila)
    for j in range(m):
        for k in range(n): q = (k + 1) % n; p.cara([P[j + 1][k], P[j + 1][q], P[j][q], P[j][k]], 'roca', '#a2998a' if j else '#8a7a5c', mez(1, .55, j / m))
    for k in range(n):
        q = (k + 1) % n; g = lambda a, s: (a[0] * s, .35 * (1 - s) ** .5 if s < 1 else 0, a[2] * s)
        for s0, s1 in ((1, .8), (.8, .4)): p.cara([g(P[0][k], s0), g(P[0][q], s0), g(P[0][q], s1), g(P[0][k], s1)], 'paja', '#7fae45')
        p.cara([g(P[0][k], .4), g(P[0][q], .4), (0, .35, 0)], 'paja', '#86b64a'); a = P[0][k]; b = P[0][q]; l = .5 + r.random() * 1.1; p.cara([(a[0] * 1.01, -l, a[2] * 1.01), (b[0] * 1.01, -.7, b[2] * 1.01), b, a], 'paja', '#5f8a38')
    for a in (0, math.pi / 4): 
        with p.en(0, 0, 0, a): p.suelo(0, 0, R * 1.38, R * 1.38, .3)
isla('isla_1', 9, 13, 3); isla('isla_2', 14, 20, 5); isla('isla_3', 20, 30, 8)


# --- árboles que mandan en su sitio
def viejo(a, r, v):                                                   # cedro de 34 m con el tronco como una torre
    H = 31 + 3 * v; a.tronco = 1.5; a.centro = np.array([0, H * .66, 0]); a.copa = np.array([6.5, H * .36, 6.5]); a.rama((0, -.6, 0), (.8, H, .4), 1.75, .16, .015, 8, 12)
    for k in range(9): g = k * .698 + v; a.rama((math.sin(g) * .9, 2.6 + r.random(), math.cos(g) * .9), (math.sin(g) * 3.7, -.6, math.cos(g) * 3.7), .75, .16, .10, 3, 7)
    n = 30
    for f in range(n):
        t = .36 + .62 * f / (n - 1); y = H * t; w = 6.4 * (1 - t) ** .60 + .8; m = (7 if f < 20 else 5) if not a.ligero else 4
        for q in range(m):
            g = f * 1.1 + q / m * 6.283 + r.random() * .5; l = w * (.75 + .45 * r.random()); p0 = (math.sin(g) * .5, y, math.cos(g) * .5)
            if f % 3 == 0 and not a.ligero: a.rama(p0, (math.sin(g) * l * .7, y - l * .10, math.cos(g) * l * .7), .16, .04, .05, 2, 4)
            a.ramillete(p0, g, .12 - .30 * (1 - t), l, l * (1.0 if a.ligero else .78), .8, (r.random() - .5) * .7, .75 + .35 * t + .12 * r.random())
def cerezo_viejo(a, r, v):
    ancha(23, 15.5, 620, 2.5, .38, nudos=11, tronco=1.5)(a, r, v); m = 150 if not a.ligero else 60
    for q in range(m): g = q * ORO; d = 7 + 9 * r.random(); y = 12.5 - .32 * d + r.random() * 3; a.ramillete((math.sin(g) * d, y, math.cos(g) * d), g, -1.05, 5 + 2.5 * r.random(), 2.0 * (1.4 if a.ligero else 1), .7, 0, .9 + .25 * r.random())
def madre(a, r, v):
    H = 58; a.tronco = 5.2; a.centro = np.array([0, H * .62, 0]); a.copa = np.array([26, H * .34, 26]); q = a.rama((0, -1, 0), (2, H * .52, -1), 5.6, 3.0, .03, 6, 16)[-1]
    for k in range(13): g = k * .483; l = 9 + 6 * r.random(); a.rama((math.sin(g) * 3.2, 6 + 4 * r.random(), math.cos(g) * 3.2), (math.sin(g) * l, -1.2, math.cos(g) * l), 2.1, .4, .14, 5, 8)
    for j in range(13):
        g = j * ORO; l = 12 + 9 * r.random(); y0 = H * (.30 + .02 * j); o = np.array([2 * y0 / H, y0, -y0 / H]) if j % 2 else q; b = np.array([math.sin(g) * l, y0 + 8 + 13 * r.random() + (6 if j % 2 == 0 else 0), math.cos(g) * l]); c = a.rama(o, b, 1.5, .4, .12, 4, 7)
        for s in (-1, 1): a.rama(c[2], b + np.array([math.sin(g + s) * 6, 4, math.cos(g + s) * 6]), .5, .08, .08, 3, 5)
        a.nube(b + np.array([0, 2, 0]), np.array([8.8, 4.6, 8.8]), 62, 4.4, (.0, 1.1), .7)
    a.nube(np.array([0, H * .84, 0]), np.array([13, 8, 13]), 120, 4.8, (.0, 1.2), .7)
    for y, k in ((7.5, 1.12), (8.1, 1.10)):                            # cuerda sagrada
        for j in range(24): f = lambda t: (math.sin(t) * 5.35 * k + .25, y - .5 * math.cos(t), math.cos(t) * 5.35 * k); a.tubo(f(j / 24 * 6.283), f((j + 1) / 24 * 6.283), .42, 7, 'paja', '#e0c68c')
    for j in range(9): t = j / 9 * 6.283; x, z = math.sin(t) * 6.3 + .25, math.cos(t) * 6.3; w = (math.cos(t) * .5, -math.sin(t) * .5); [a.cara([(x - w[0], 4.4, z - w[1]), (x + w[0], 4.4, z + w[1]), (x + w[0], 7.2, z + w[1]), (x - w[0], 7.2, z - w[1])][::s], 'liso', '#f8f4ea') for s in (1, -1)]
def glicina(a, r, v):
    ancha(6.4, 3.4, 60, 1.2, .3, nudos=5, tronco=.3)(a, r, v); m = 90 if not a.ligero else 34
    for q in range(m): g = q * ORO; d = 3.6 * math.sqrt(r.random()); a.ramillete((math.sin(g) * d, 5.2 - .20 * d + r.random() * .5, math.cos(g) * d), r.random() * 6.3, -1.35, 2.1 + 1.0 * r.random(), 1.2 * (1.4 if a.ligero else 1), .25, 0, .9 + .3 * r.random(), 'glicina')
siembra('viejo', 'cedro', '#6d5446', viejo); siembra('milenario', 'flor', '#4c3b38', cerezo_viejo, 1); siembra('madre', 'haya', '#5e5244', madre, 1); siembra('glicina', 'haya', '#5a4a42', glicina, 1)
siembra('nube', 'pino', '#5e4838', lambda a, r, v: PINO(a, r, v), 2) if False else None
mata('lirio', 'flor', 7, .8, (.8, 1.4), .5, (.95, .16, .12)); mata('campanilla', 'flor', 7, .62, (.5, 1.3), .5, (.42, .50, .98)); mata('margarita', 'flor', 7, .6, (.5, 1.3), .5, (.98, .92, .62)); mata('brezo', 'glicina', 8, .9, (.6, 1.3), .5)
roca('monolito', 5, 13, 4, 77, 3, 9); roca('laja', 7, 2.2, 5, 81, 3, 7)


# --- el dragón: recto en z, 100 m, cabeza en +z. El juego lo curva sobre su vuelo.
@pieza('dragon', grupo='dragon')
def _(p):
    L = 100.; C1, C2, VIENTRE, CRIN = '#2f8f86', '#1d5f66', '#f0dca8', '#f2f6f2'; n, m = 96, 14; z = lambda t: -50 + 84 * t                # el cuerpo va de la cola al cuello
    R = lambda t: 2.25 * (suave(-.02, .42, t) * (1 - .34 * suave(.70, 1, t)) + .02)
    for k in range(n):
        a, b = k / n, (k + 1) / n
        for j in range(m):
            q = [(math.sin(u) * R(t) * .92, math.cos(u) * R(t), z(t)) for t, u in ((a, j / m * 6.2832), (a, (j + 1) / m * 6.2832), (b, (j + 1) / m * 6.2832), (b, j / m * 6.2832))]; nn = [(q_[0], q_[1], 0) for q_ in q]; vi = 5 <= j <= 8; p.cara(q, 'yeso' if vi else 'teja', VIENTRE if vi else (C1 if (j in (0, 1, 12, 13)) else C2), .8 if vi else 1, [(j / m * 5, a * 34), ((j + 1) / m * 5, a * 34), ((j + 1) / m * 5, b * 34), (j / m * 5, b * 34)], [np.array(v) / (np.linalg.norm(v) + 1e-9) for v in nn])
        if k % 2 == 0: h = R(a) * (.95 + .25 * math.sin(k * 1.3)); y = R(a) * .92; [p.cara([(0, y, z(a) - .1), (0, y, z(b) + .9), (0, y + h, z(a) - 1.3)][::s], 'liso', '#e86a3a') for s in (1, -1)]
    for k in range(7):                                                # penacho de la cola
        g = k / 7 * 6.283; [p.cara([(0, .2, -49), (math.sin(g) * .9, math.cos(g) * .9, -53), (math.sin(g) * 2.4, math.cos(g) * 2.4, -60)][::s], 'liso', CRIN) for s in (1, -1)]
    # cabeza por secciones: z, centro y, medio ancho, medio alto
    def lof(sec, color, capa='liso', bajo=None, k_=12, x0=0):
        for (z0, y0, a0, b0), (z1, y1, a1, b1) in zip(sec, sec[1:]):
            for j in range(k_):
                f = lambda u, zz, yy, aa, bb: (x0 + math.copysign(abs(math.sin(u)) ** .8, math.sin(u)) * aa, yy + math.copysign(abs(math.cos(u)) ** .8, math.cos(u)) * bb, zz); u0, u1 = j / k_ * 6.2832, (j + 1) / k_ * 6.2832; q = [f(u0, z0, y0, a0, b0), f(u1, z0, y0, a0, b0), f(u1, z1, y1, a1, b1), f(u0, z1, y1, a1, b1)]
                if np.linalg.norm(np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))) > 1e-5: p.cara(q, capa, bajo if bajo and k_ * .3 < j < k_ * .7 else color)
    lof([(33, 0, 1.6, 1.7), (35.5, .3, 2.1, 1.9), (38, .6, 2.35, 2.0), (40, .75, 2.1, 1.75), (42, .55, 1.6, 1.25), (44.5, .35, 1.35, .95), (47, .35, 1.4, .95), (48.6, .30, 1.15, .75), (49.4, .2, .1, .1)], C1, 'teja', None, 14)           # cráneo y hocico
    lof([(36, -1.0, 1.7, .8), (39, -1.5, 1.55, .62), (43, -2.0, 1.2, .48), (46.4, -2.3, 1.0, .42), (47.8, -2.3, .1, .1)], C2, 'teja', VIENTRE)          # quijada abierta
    lof([(39, -1.0, 1.2, .3), (43, -1.45, .85, .22), (46.4, -1.6, .5, .15), (47.4, -1.4, .05, .05)], '#c8354a')                                           # lengua
    for s in (-1, 1):
        lof([(38.2, 1.9, .2, .1), (39.6, 2.15, .75, .45), (41.6, 1.75, .55, .35), (43, 1.2, .1, .1)], '#e8b23a', x0=s * 1.35)                             # ceja
        lof([(39.9, 1.35, .05, .05), (40.6, 1.4, .34, .40), (41.4, 1.35, .05, .05)], '#ffd23a', 'luz', x0=s * 1.78); lof([(47.4, 1.0, .1, .1), (48, 1.15, .42, .34), (48.8, .9, .1, .1)], C2, x0=s * .72)
        q = [(s * 1.1, 2.1, 37.5), (s * 1.7, 4.0, 35), (s * 2.4, 5.4, 31.5), (s * 2.6, 6.8, 28.5), (s * 2.1, 8.2, 26.5)]; [p.tubo(a, b, .46 - .09 * k, 8, 'liso', '#e9d9b0', .37 - .09 * k) for k, (a, b) in enumerate(zip(q, q[1:]))]; p.tubo(q[2], (s * 4.0, 6.6, 31.5), .22, 6, 'liso', '#e9d9b0', .03); p.tubo(q[1], (s * 3.0, 4.6, 36.4), .2, 6, 'liso', '#e9d9b0', .03)                       # astas
        q = [(s * 1.15, .3, 47.6), (s * 2.7, 1.4, 48.6), (s * 4.4, 1.2, 46), (s * 5.6, -.4, 41), (s * 6.2, .4, 35), (s * 7.2, -.6, 29)]; [p.tubo(a, b, .17 - .025 * k, 6, 'liso', '#e8b23a', .145 - .025 * k) for k, (a, b) in enumerate(zip(q, q[1:]))]                            # bigotes
        for k in range(9):
            zz = 40.5 + k * .85; p.tubo((s * (1.35 - k * .02), -.25 - .02 * k, zz), (s * (1.35 - k * .02), -1.05 - (.7 if k in (6, 7) else 0), zz + .1), .16, 5, 'liso', '#fffaf0', .01)
            if k < 6: p.tubo((s * (1.25 - k * .05), -1.55 - k * .1, 40.8 + k * .95), (s * (1.25 - k * .05), -.95 - k * .09, 40.9 + k * .95), .13, 5, 'liso', '#fffaf0', .01)
        for k in range(16):                                           # melena
            t = k / 15; y0, x0, z0 = 1.9 - 3.6 * t, s * (1.3 + .9 * math.sin(math.pi * t)), 36.2 - .6 * t; l = 6.5 + 3 * math.sin(k * 2.1); d = np.array([s * (.45 + .3 * math.sin(k)), .55 - 1.0 * t, -1.0]); d /= np.linalg.norm(d); a = np.array([x0, y0, z0]); b = a + d * l * .5 + np.array([0, .4, 0]); c = a + d * l; w = np.array([0, .62, .2]); [p.cara([tuple(a - w), tuple(b - w * .8), tuple(c), tuple(b + w * .8), tuple(a + w)][::q], 'liso', CRIN if k % 3 else '#bfe6dc') for q in (1, -1)]
    [p.tubo((0, -2.5, 46.2 - k * .5), (.5 * math.sin(k * 2), -4.6 - .3 * k, 45 - k * .9), .16, 5, 'liso', CRIN, .02) for k in range(5)]
    for t in (.80, .42):                                              # cuatro garras
        for s in (-1, 1):
            zz = z(t); a, b, c = (s * 1.6, -.8, zz), (s * 4.0, -2.0, zz - 2.0), (s * 4.4, -4.6, zz + .6); p.tubo(a, b, 1.0, 9, 'teja', C1, .62); p.tubo(b, c, .62, 9, 'teja', C2, .42); [p.tubo(c, (c[0] + s * dx, c[1] - .9, c[2] + dz), .26, 6, 'liso', '#e8b23a', .16) or p.tubo((c[0] + s * dx, c[1] - .9, c[2] + dz), (c[0] + s * dx * 1.25, c[1] - 1.9, c[2] + dz * 1.4), .16, 5, 'liso', '#fffaf0', .01) for dx, dz in ((-.6, 1.3), (.2, 1.6), (.95, 1.0), (0, -1.2))]; [p.cara([tuple(np.array(b) + [0, .4, .3]), tuple(np.array(b) + [s * .8, 1.6 + .3 * k, -2.2 - k]), tuple(np.array(b) + [0, -.3, -.3])][::q], 'liso', '#e86a3a') for k in range(3) for q in (1, -1)]
