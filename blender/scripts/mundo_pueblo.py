"""Piezas de los suburbios, los templos, la industria, el castillo y el campo."""
import math
import numpy as np
from mundo_kit import *

ROJO, TINTA_, MADERA, OSCURA, CAL = '#a23a28', '#2b3036', '#6d4e38', '#4a3426', '#b9b09c'


def muro_casa(p, a, f, h, capa, color, y=0, vanos=3, sem=1):
    """Cuerpo de casa con pilares vistos, celosías y ventanas de papel."""
    r = np.random.default_rng(sem); p.caja(0, y, 0, a, h, f, capa, color, 'u', ao=(.6, .95))
    for g, an, z in ((0, a, f / 2), (math.pi, a, f / 2), (math.pi / 2, f, a / 2), (-math.pi / 2, f, a / 2)):
        with p.en(math.sin(g) * z, y, math.cos(g) * z, g):
            n = max(2, round(an / 1.9)); q = an / n
            for k in range(n + 1): p.caja(-an / 2 + q * k, 0, .03, .16, h, .16, 'madera', OSCURA, 'du')
            for yy in (.0, h - .2): p.caja(0, yy, .02, an, .18, .14, 'madera', OSCURA)
            for k in range(n):
                x = -an / 2 + q * (k + .5); v = r.random()
                if g == 0 and k == n // 2: p.ventana(x, .18, q - .3, h - .7, .02, (.96, .05, .5), '#3a281e', repisa=False)
                elif v < .6:
                    p.ventana(x, .75, q - .5, h - 1.5, .02, (r.random() * .5 + (.5 if g == 0 else 0), .05, r.random()), '#3a281e')
                    if v < .34: [p.caja(x - q / 2 + .36 + j * (q - .72) / 5, .7, .12, .045, h - 1.4, .045, 'madera', '#3a281e', 'du') for j in range(6)]


def casa(nombre, a, f, plantas, sem, techo, capa, color):
    p = Pieza(nombre, lejos=1); p.ancho, p.fondo = a + 2, f + 2; h = 2.9
    p.caja(0, 0, 0, a + 1.7, .42, f + 1.7, 'piedra', '#6f7272', 'd', bisel=.05); p.caja(0, .42, .55, a + .9, .1, f + 1.5, 'madera', '#7b5b42')
    with p.en(0, .5, 0): muro_casa(p, a, f, h, capa, color, 0, 3, sem)
    if plantas == 1: p.tejado(0, .5 + h, 0, a, f, 2.3, 1.25, 'dos' if sem % 2 else 'cuatro', techo)
    else:
        p.tejado(0, .5 + h, 0, a, f, 1.3, 1.2, 'cuatro', techo); q = .72
        with p.en(0, .5 + h + .55, -.2): muro_casa(p, a * q, f * q, 2.7, 'yeso', CAL, 0, 3, sem + 7)
        p.tejado(0, .5 + h + 3.2, -.2, a * q, f * q, 1.9, 1.05, 'dos', techo)
    p.caja(0, 0, f / 2 + 1.5, 1.8, .22, .8, 'piedra', '#7b7e7d', bisel=.04)
    for s in (-1, 1): p.cil(s * 1.3, 2.05, f / 2 + .95, .17, .17, .46, 8, 'luz', '#ff9a50'); p.luz(s * 1.3, 2, f / 2 + 1.3, '#ff9a50', 1.4, 8)
    if sem % 3 == 0:
        x = a / 2 + 1.0; p.caja(x, 0, -.4, 1.1, .9, 2.4, 'madera', '#5a4334'); [p.cil(x + .56, .15 + .22 * (j % 3), -1.4 + j * .35, .1, .1, .1, 6, 'madera', '#8a6a48') for j in range(7)]
    p.choque(0, 0, a + 1.4, f + 1.4, 0, 6 if plantas == 2 else 4)


casa('casa_1', 9, 7, 1, 1, '#414a50', 'yeso', '#a89c86'); casa('casa_2', 8, 7, 2, 2, '#39434a', 'madera', '#5f4532'); casa('casa_3', 11, 7, 1, 3, '#4a4644', 'madera', '#74543a'); casa('casa_4', 10, 8, 2, 4, '#3d4644', 'yeso', '#9b9486'); casa('casa_5', 7, 6, 1, 6, '#54463c', 'yeso', '#8c8474')


@pieza('granero', lejos=1)
def _(p):
    p.caja(0, 0, 0, 7.4, .9, 6.4, 'sillar', '#6e7070', 'd'); p.caja(0, .9, 0, 6.6, 4.2, 5.6, 'yeso', '#c4bda8', 'ud', ao=(.65, 1)); p.caja(0, .9, 0, 6.7, 1.3, 5.7, 'azulejo', '#39424a', 'ud')
    p.tejado(0, 5.1, 0, 6.6, 5.6, 2.2, .7, 'dos', '#353e46'); p.caja(0, .9, 2.86, 1.9, 2.5, .16, 'madera', '#3d2c22'); p.caja(0, 3.9, 2.84, .9, .9, .14, 'madera', '#3d2c22'); p.caja(0, .0, 3.6, 2.4, .45, .9, 'piedra', '#737675'); p.choque(0, 0, 7.4, 6.4, 0, 5)


@pieza('molino', lejos=1)
def _(p):
    p.caja(0, 0, 0, 7, .8, 6, 'sillar', '#6e7070', 'd'); 
    with p.en(0, .8, 0): muro_casa(p, 6.4, 5.4, 3, 'madera', '#5f4532', sem=9)
    p.tejado(0, 3.8, 0, 6.4, 5.4, 2.6, 1, 'dos', '#8a7a58', 'paja', .12)
    for x in (3.7, 4.6):
        for k in range(16): a, b = k / 16 * 2 * math.pi, (k + 1) / 16 * 2 * math.pi; p.viga((x, 1.4 + 2.5 * math.sin(a), 2.5 * math.cos(a)), (x, 1.4 + 2.5 * math.sin(b), 2.5 * math.cos(b)), .1, .28, 'madera', '#4a3426')
        for k in range(8): a = k / 8 * 2 * math.pi; p.viga((x, 1.4, 0), (x, 1.4 + 2.4 * math.sin(a), 2.4 * math.cos(a)), .1, .12, 'madera', '#4a3426')
    for k in range(16): a = k / 16 * 2 * math.pi; p.viga((3.7, 1.4 + 2.55 * math.sin(a), 2.55 * math.cos(a)), (4.6, 1.4 + 2.55 * math.sin(a), 2.55 * math.cos(a)), .5, .07, 'madera', '#5d4430')
    p.tubo((3, 1.4, 0), (5, 1.4, 0), .16, 8, 'madera', '#3d2c22'); p.choque(0, 0, 7.4, 6.2, 0, 4); p.choque(4.2, 0, 1.4, 5, 0, 4); p.luz(0, 2, 3.4, '#ff9a50', 1.6, 9)


@pieza('tapia')
def _(p):
    p.caja(0, 0, 0, 6, .35, .55, 'piedra', '#6f7272', 'd'); p.caja(0, .35, 0, 6, 1.35, .32, 'yeso', '#a89f8b', 'd', ao=(.62, 1)); p.choque(0, 0, 6, .5, 0, 2)
    for s in (0, math.pi):
        with p.en(0, 0, 0, s): p.cara([(-3.05, 1.68, .52), (3.05, 1.68, .52), (3.05, 2.02, 0), (-3.05, 2.02, 0)], 'teja', '#3c454c'); p.cara([(-3.05, 1.60, .50), (3.05, 1.60, .50), (3.05, 1.68, .52), (-3.05, 1.68, .52)], 'liso', TINTA_); p.cara([(3.05, 1.6, .5), (-3.05, 1.6, .5), (-3.05, 1.7, 0), (3.05, 1.7, 0)], 'madera', OSCURA, .5)
    p.caja(0, 1.98, 0, 6.1, .12, .18, 'liso', TINTA_)


@pieza('portillo')
def _(p):
    for x in (-1.2, 1.2): p.caja(x, 0, 0, .24, 2.6, .24, 'madera', OSCURA, choca=True)
    p.tejado(0, 2.5, 0, 2.6, .5, .55, .55, 'dos', '#3c454c', capas=2); p.caja(0, 2.2, 0, 2.9, .2, .2, 'madera', OSCURA); p.cil(.75, 1.7, .3, .14, .14, .4, 8, 'luz', '#ff9a50'); p.luz(.7, 1.8, .6, '#ff9a50', 1.3, 7)


@pieza('valla_bambu')
def _(p):
    r = p.azar
    for k in range(34): p.tubo((-2.95 + k * .178, 0, 0), (-2.95 + k * .178, 1.35 + r.random() * .1, 0), .042, 5, 'liso', tuple(np.array([.20, .17, .075]) * (.8 + .5 * r.random())))
    for y in (.35, 1.05): p.tubo((-3, y, .06), (3, y, .06), .04, 5, 'liso', '#7a6a3c')
    p.choque(0, 0, 6, .2, 0, 1.4)


@pieza('pozo')
def _(p):
    p.cil(0, 0, 0, 1.05, 1.0, .85, 12, 'piedra', '#727574', choca=True); p.cil(0, .83, 0, .8, .8, .03, 12, 'liso', '#0a0f12')
    for x in (-1, 1): p.caja(x, 0, 0, .14, 2.5, .14, 'madera', OSCURA)
    p.tubo((-1.1, 2.0, 0), (1.1, 2.0, 0), .07, 6, 'madera', MADERA); p.tejado(0, 2.45, 0, 2.2, 1.4, .6, .3, 'dos', '#7d6e50', 'paja', .05, capas=2); p.tubo((0, 1.2, 0), (0, 2, 0), .02, 4, 'liso', '#8a7a5a'); p.cil(0, .95, 0, .18, .2, .3, 8, 'madera', MADERA)


@pieza('farol_piedra')
def _(p):
    p.cil(0, 0, 0, .42, .34, .22, 6, 'piedra', '#7b7e7c', suave=False); p.cil(0, .22, 0, .14, .12, .85, 8, 'piedra', '#7b7e7c'); p.cil(0, 1.07, 0, .16, .34, .16, 6, 'piedra', '#7b7e7c', suave=False); p.cil(0, 1.23, 0, .19, .19, .34, 6, 'luz', '#ffb060', suave=False)
    for k in range(6): a = k * math.pi / 3; p.caja(math.sin(a) * .22, 1.23, math.cos(a) * .22, .08, .34, .08, 'piedra', '#7b7e7c', giro=a)
    p.cil(0, 1.57, 0, .52, .10, .30, 6, 'piedra', '#696d6a', suave=False); p.cil(0, 1.86, 0, .08, .02, .2, 6, 'piedra', '#7b7e7c'); p.choque(0, 0, .7, .7, 0, 2); p.luz(0, 1.4, 0, '#ffa850', 1.7, 8)


@pieza('huerto')
def _(p):
    r = p.azar
    for k in range(5):
        z = -2.4 + k * 1.2; p.cara([(-3, 0, z + .45), (3, 0, z + .45), (3, .2, z), (-3, .2, z)], 'grava', '#4a3826'); p.cara([(3, 0, z - .45), (-3, 0, z - .45), (-3, .2, z), (3, .2, z)], 'grava', '#4a3826')
        for q in range(11): c = tuple(np.array([.045, .13, .03]) * (1 + r.random())); x = -2.7 + q * .54; p.cil(x, .15, z, .22, .05, .2 + .2 * r.random(), 5, 'liso', c)


@pieza('carro')
def _(p):
    p.caja(0, .75, 0, 1.4, .1, 2.6, 'madera', MADERA); [p.caja(s * .68, .85, 0, .06, .4, 2.6, 'madera', MADERA) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(12): a, b = k / 12 * 2 * math.pi, (k + 1) / 12 * 2 * math.pi; p.viga((s * .85, .65 + .62 * math.sin(a), .62 * math.cos(a)), (s * .85, .65 + .62 * math.sin(b), .62 * math.cos(b)), .1, .12, 'madera', OSCURA)
        for k in range(6): a = k / 6 * 2 * math.pi; p.viga((s * .85, .65, 0), (s * .85, .65 + .6 * math.sin(a), .6 * math.cos(a)), .06, .07, 'madera', OSCURA)
        p.viga((s * .45, .75, 1.2), (s * .45, .45, 3.0), .09, .1, 'madera', OSCURA)
    for q in range(4): p.cil(-.3 + (q % 2) * .6, .85, -.7 + (q // 2) * .9, .3, .26, .55, 8, 'paja', '#a08a58')
    p.choque(0, 0, 1.9, 2.8, 0, 1.2)


@pieza('espantapajaros')
def _(p):
    p.tubo((0, 0, 0), (0, 2, 0), .05, 5, 'madera', MADERA); p.tubo((-.8, 1.45, 0), (.8, 1.45, 0), .045, 5, 'madera', MADERA); p.cil(0, .8, 0, .36, .22, .75, 8, 'liso', '#4a5a6a'); p.cil(0, 1.6, 0, .17, .17, .32, 8, 'paja', '#b09a64'); p.cil(0, 1.88, 0, .5, .04, .26, 10, 'paja', '#a08850')


# --- puentes: rojo arqueado y de piedra; largo en z, y = 0 a la cota del camino
def puente(largo, rojo):
    p = Pieza(f'puente_{"rojo" if rojo else "piedra"}_{largo}', lejos=1); n = max(6, largo // 3); alto = largo * .055 if rojo else .25; w = 4.6 if rojo else 8.0; f = lambda t: alto * (1 - (2 * t - 1) ** 2); c = '#a03426' if rojo else '#7f8280'
    for k in range(n):
        a, b = k / n, (k + 1) / n; z0, z1 = -largo / 2 + largo * a, -largo / 2 + largo * b; y0, y1 = f(a), f(b)
        if rojo:
            m = max(2, round((z1 - z0) / .42))
            for q in range(m): t0, t1 = q / m, (q + 1) / m; p.viga((0, mez(y0, y1, t0) - .05, mez(z0, z1, t0)), (0, mez(y0, y1, t1) - .05, mez(z0, z1, t1) - .04), w, .10, 'madera', '#7a5a40' if (q + k) % 3 else '#694b36')
        else: p.cara([(-w / 2, y0, z0), (-w / 2, y1, z1), (w / 2, y1, z1), (w / 2, y0, z0)], 'hormigon', '#6a6e70', .95)
        p.suelo(0, (z0 + z1) / 2, w, z1 - z0 + .02, y0, y1)
        for s in (-1, 1):
            p.viga((s * w / 2, y0 - .25, z0), (s * w / 2, y1 - .25, z1), .3, .55, 'madera' if rojo else 'piedra', c)
            with p.en(s * (w / 2 - .02), 0, (z0 + z1) / 2): p.choque(0, 0, .26, z1 - z0, y0, y0 + 1.05, y1)
            if rojo:
                p.caja(s * w / 2, y0 - .2, z0, .2, 1.35, .2, 'madera', c); p.cil(s * w / 2, y0 + 1.15, z0, .12, .02, .22, 6, 'liso', '#2a2422')
                for h, g in ((1.0, .12), (.55, .08)): p.viga((s * w / 2, y0 + h, z0), (s * w / 2, y1 + h, z1), g, g, 'madera', c)
            else: p.viga((s * w / 2, y0 + .45, z0), (s * w / 2, y1 + .45, z1), .26, .95, 'piedra', c)
    for s in (-1, 1): p.caja(s * w / 2, -.3, largo / 2, .22 if rojo else .6, 1.6, .22 if rojo else .6, 'madera' if rojo else 'piedra', c, choca=True); p.caja(s * w / 2, -.3, -largo / 2, .5, 1.5, .5, 'madera' if rojo else 'piedra', c)
    m = max(1, round(largo / 12))
    for k in range(1, m + 1):
        t = k / (m + 1); z = -largo / 2 + largo * t
        if rojo: [p.tubo((s * w * .42, -7, z), (s * w * .42, f(t) - .3, z), .2, 8, 'madera', '#6a2a20') for s in (-1, 1)]; p.viga((-w / 2, f(t) - .9, z), (w / 2, f(t) - .9, z), .2, .3, 'madera', '#6a2a20')
        else: p.caja(0, -8, z, w * .8, 7.8 + f(t), 1.6, 'sillar', '#6e7272', 'ud')
    for s in (-1, 1):
        for e in (-1, 1): p.cil(s * w / 2, 1.3 if rojo else 1.25, e * largo / 2, .15, .15, .34, 6, 'luz', '#ffb060'); 
        p.luz(0, 1.6, s * largo / 2, '#ffa850', 1.8, 9)
    p.ancho, p.fondo = w, largo


for l in (16, 24, 32, 40, 52): puente(l, True)
for l in (32, 56, 68): puente(l, False)


# --- templos
@pieza('torii')
def _(p):
    for x in (-1.9, 1.9): p.cil(x, 0, 0, .30, .28, .4, 10, 'liso', '#26221f'); p.cil(x, .4, 0, .21, .18, 4.0, 10, 'madera', ROJO, choca=True)
    p.caja(0, 3.25, 0, 5.0, .26, .22, 'madera', ROJO); p.caja(0, 3.5, 0, .4, .8, .16, 'madera', OSCURA)
    for s in (-1, 1): p.viga((0, 4.42, 0), (s * 3.0, 4.62, 0), .34, .28, 'madera', ROJO); p.viga((0, 4.66, 0), (s * 3.15, 4.90, 0), .46, .20, 'liso', '#26221f')


@pieza('torii_grande', lejos=1)
def _(p):
    for x in (-3.8, 3.8):
        p.cil(x, 0, 0, .75, .7, .7, 12, 'piedra', '#6f7371'); p.cil(x, .7, 0, .46, .38, 7.6, 12, 'madera', ROJO, choca=True)
        for z in (-1.5, 1.5): p.cil(x, 0, z, .26, .22, 3.2, 8, 'madera', ROJO); p.viga((x, 1.2, 0), (x, 1.2, z), .2, .26, 'madera', ROJO); p.viga((x, 2.7, 0), (x, 2.7, z * 1.2), .2, .26, 'madera', ROJO)
    p.caja(0, 6.2, 0, 9.8, .5, .42, 'madera', ROJO); p.caja(0, 6.7, 0, .9, 1.5, .3, 'madera', OSCURA)
    for s in (-1, 1): p.viga((0, 8.5, 0), (s * 5.8, 8.95, 0), .62, .5, 'madera', ROJO); p.viga((0, 8.95, 0), (s * 6.1, 9.45, 0), .85, .34, 'liso', '#26221f')
    for k in range(5): p.cil(-2.4 + k * 1.2, 5.55, 0, .12, .05, .6, 6, 'liso', '#d8d0bc')
    p.viga((-3.6, 6.0, .1), (3.6, 6.0, .1), .22, .22, 'paja', '#b09a68')


@pieza('pagoda_alta', lejos=1)
def _(p):
    p.caja(0, 0, 0, 11, 1.1, 11, 'sillar', '#707473', 'd', choca=True); p.suelo(0, 0, 11, 11, 1.1); y = 1.1; a = 7.2
    with p.en(0, 0, 6.6): p.rampa(0, 0, 3, 2.2, 1.1, 0, 'piedra', '#7b7e7c', zanca=None, baranda=(False, False))
    for k in range(5):
        h = 3.3 if k == 0 else 2.0
        with p.en(0, y, 0): muro_casa(p, a, a, h, 'madera' if k % 2 else 'yeso', '#8a3022' if k % 2 else CAL, sem=k + 20)
        if k: 
            for g in range(4):
                with p.en(0, y + .1, 0, g * math.pi / 2): p.baranda((-a / 2 - .4, 0, a / 2 + .4), (a / 2 + .4, 0, a / 2 + .4), ROJO, .6, .9, .035, False)
        y += h; p.tejado(0, y, 0, a, a, 1.25 if k < 4 else 2.6, 1.7, 'cuatro', '#37423f', capas=3)
        for sx in (-1, 1):
            for sz in (-1, 1): p.cil(sx * (a / 2 + 1.5), y - .6, sz * (a / 2 + 1.5), .1, .14, .3, 6, 'liso', '#8a6a30')
        y += .75; a *= .86
    p.tubo((0, y + 1, 0), (0, y + 6.5, 0), .12, 6, 'liso', '#8a6a30'); [p.cil(0, y + 2.4 + q * .45, 0, .5 - q * .04, .5 - q * .04, .08, 10, 'liso', '#8a6a30') for q in range(7)]
    p.choque(0, 0, 7.4, 7.4, 1.1, 20); p.luz(0, 3, 5.4, '#ffa050', 3.2, 14)


def salon(nombre, a, f, h, esc, techo, sem):
    p = Pieza(nombre, lejos=1); b = 1.0; p.ancho, p.fondo = a + 6, f + 7
    p.caja(0, 0, 0, a + 4.4, b, f + 4.4, 'sillar', '#707473', 'd', choca=True); p.caja(0, b, 0, a + 4, .12, f + 4, 'madera', '#80604a'); p.suelo(0, 0, a + 4.4, f + 4.4, b + .12)
    with p.en(0, 0, f / 2 + 3.2): p.rampa(0, 0, min(5, a * .5), 2.2, b + .12, 0, 'piedra', '#7b7e7c', zanca=None, baranda=(False, False))
    with p.en(0, b + .12, 0): muro_casa(p, a, f, h, 'madera', '#8a3a28' if sem % 2 else '#5e4534', sem=sem)
    p.choque(0, 0, a, f, b, b + h + 2)
    n = max(3, round(a / 3))
    for k in range(n + 1): x = -a / 2 - 1.4 + (a + 2.8) * k / n; p.cil(x, b + .1, f / 2 + 1.6, .2, .18, h, 10, 'madera', ROJO); p.choque(x, f / 2 + 1.6, .4, .4, b, b + h)
    for g, w, z in ((0, a + 3.6, f / 2 + 1.7), (math.pi, a + 3.6, f / 2 + 1.7)):
        with p.en(0, b + h - .25, 0, g): p.caja(0, 0, z, w, .32, .28, 'madera', ROJO)
    p.tejado(0, b + h + .15, 0, a, f, h * .95, 2.6, 'cuatro', techo, curva=.3); 
    with p.en(0, b + h + 1.6 * esc, 0): p.tejado(0, 0, 0, a * .72, f * .5, h * .85, 1.3, 'dos', techo)
    for x in (-a * .3, 0, a * .3): p.cil(x, b + h - 1.2, f / 2 + 1.9, .3, .3, .8, 10, 'luz', '#ff8a3c'); 
    p.luz(0, b + 2.4, f / 2 + 2.6, '#ff9a50', 4.2, 16)
    p.caja(0, b + .12, f / 2 + .9, 1.8, .7, .8, 'madera', '#7a5438')


salon('salon_mayor', 17, 12, 4.4, 1.3, '#36423e', 31); salon('salon_menor', 9, 7, 3.3, 1.0, '#3c4644', 32)


@pieza('campanario', lejos=1)
def _(p):
    p.caja(0, 0, 0, 6, 1.0, 6, 'sillar', '#707473', 'd', choca=True); p.suelo(0, 0, 6, 6, 1.0)
    with p.en(0, 0, 4): p.rampa(0, 0, 2, 2, 1, 0, 'piedra', '#7b7e7c', zanca=None, baranda=(False, False))
    for x in (-1.9, 1.9):
        for z in (-1.9, 1.9): p.tubo((x * 1.08, 1, z * 1.08), (x * .92, 4.6, z * .92), .19, 8, 'madera', MADERA); p.choque(x, z, .5, .5, 1, 5)
    for y in (1.9, 4.2):
        for g in range(4):
            with p.en(0, y, 0, g * math.pi / 2): p.caja(0, 0, 1.85, 4.2, .22, .16, 'madera', MADERA) if y > 3 or g % 2 else None
    p.tejado(0, 4.6, 0, 3.8, 3.8, 1.9, 1.3, 'cuatro', '#37423f'); p.cil(0, 2.4, 0, .68, .55, 1.3, 14, 'liso', '#4f6a58'); p.cil(0, 3.7, 0, .55, .2, .3, 14, 'liso', '#4f6a58'); p.cil(0, 2.4, 0, .72, .72, .12, 14, 'liso', '#3d5447'); p.tubo((-2.6, 2.9, .9), (-.9, 2.9, .3), .12, 8, 'madera', OSCURA)


@pieza('guardian')
def _(p):
    p.caja(0, 0, 0, 1.3, .3, 1.7, 'piedra', '#767a78', bisel=.05, choca=True); p.caja(0, .3, 0, 1.0, .7, 1.4, 'piedra', '#7e8280', bisel=.05); r = '#858986'
    p.viga((0, 1.3, -.35), (0, 1.75, .25), .5, .62, 'piedra', r); p.cil(0, 1.75, .3, .34, .28, .5, 8, 'piedra', r); p.caja(0, 1.85, .62, .3, .24, .26, 'piedra', r, bisel=.05); [p.tubo((s * .2, 1.0, .5), (s * .2, 1.7, .35), .11, 6, 'piedra', r) for s in (-1, 1)]; [p.cil(s * .22, 2.2, .22, .1, .02, .22, 5, 'piedra', r) for s in (-1, 1)]; p.tubo((0, 1.2, -.6), (0, 2.0, -.75), .12, 6, 'piedra', r, .2); p.choque(0, 0, 1.2, 1.6, 0, 2.2)


for k in range(4):
    p = Pieza(f'tumba_{k + 1}'); r = p.azar; c = ['#767a7a', '#6a706e', '#82847e', '#70747a'][k]; p.caja(0, 0, 0, 1.2, .25, 1.2, 'piedra', c, bisel=.05); p.caja(0, .25, 0, .85, .25, .85, 'piedra', c, bisel=.04)
    if k < 2: p.caja(0, .5, 0, .46, 1.0 + .3 * k, .46, 'piedra', c, bisel=.05)
    elif k == 2: p.cil(0, .5, 0, .3, .34, .4, 8, 'piedra', c); p.cil(0, .9, 0, .5, .15, .25, 4, 'piedra', c, suave=False, fase=math.pi / 4); p.cil(0, 1.15, 0, .2, .02, .5, 8, 'piedra', c)
    else: p.caja(.05, .5, 0, .8, 1.1, .22, 'piedra', c, bisel=.08)
    p.cil(-.4, .25, .5, .06, .07, .22, 6, 'liso', '#4a5a50'); p.choque(0, 0, 1.0, 1.0, 0, 1.4)
    if k % 2 == 0: p.cil(.38, .25, .5, .06, .05, .12, 6, 'luz', '#ffb060'); p.luz(.4, .5, .6, '#ffa850', .7, 4)


@pieza('estandarte')
def _(p):
    p.cil(0, 0, 0, .07, .05, 5.6, 6, 'madera', OSCURA); p.tubo((0, 5.4, 0), (1.05, 5.4, 0), .035, 4, 'madera', OSCURA); n = 7
    for k in range(n):
        y0, y1 = 5.35 - k * .55, 5.35 - (k + 1) * .55; f = lambda y: .10 * math.sin(y * 1.9)
        for s in (1, -1):
            q = [(.06, y1, f(y1)), (1.0, y1, f(y1) * 1.4), (1.0, y0, f(y0) * 1.4), (.06, y0, f(y0))]; p.cara(q if s > 0 else q[::-1], 'liso', '#8c2a26' if k != 1 else '#d0c6b0')


@pieza('arroz')
def _(p):                                                             # manojo de arroz, se siembra en hileras
    r = p.azar
    for k in range(9):
        a = r.random() * 6.3; d = .10 + r.random() * .12; h = .5 + r.random() * .25; c = tuple(np.array([.16, .22, .045]) * (.8 + .5 * r.random())); x, z = math.sin(a) * .05, math.cos(a) * .05; n = (math.cos(a) * .02, -math.sin(a) * .02)
        for s in (1, -1): q = [(x - n[0], 0, z - n[1]), (x + n[0], 0, z + n[1]), (x + math.sin(a) * d, h, z + math.cos(a) * d)]; p.cara(q[::s], 'liso', c, (.5, .5, 1))


# --- industria
AC, OX = '#56636b', '#7a5a48'


@pieza('nave', lejos=1)
def _(p):                                                             # 26 × 16 con cubierta en diente de sierra que se puede pisar
    a, f, h = 26, 16, 7.0; p.ancho, p.fondo = a, f; p.caja(0, 0, 0, a, 1.2, f, 'ladrillo', '#6e4a3c', 'ud', ao=(.55, .9)); p.caja(0, 1.2, 0, a, h - 1.2, f, 'chapa', '#6f7f86', 'ud', ao=(.8, 1)); p.choque(0, 0, a, f, 0, h - .3); p.suelo(0, 0, a, f, h)
    p.cara([(-a / 2, h, f / 2), (a / 2, h, f / 2), (a / 2, h, -f / 2), (-a / 2, h, -f / 2)], 'hormigon', '#62686a')
    for k in range(4):
        x = -9.75 + k * 6.5; z = -3.2; w = 4.4
        p.cara([(x - w / 2, h, z + 4), (x + w / 2, h, z + 4), (x + w / 2, h + 1.9, z - 4 + 5), (x - w / 2, h + 1.9, z + 1)], 'chapa', '#5d6a70'); p.cara([(x + w / 2, h, z - 4), (x - w / 2, h, z - 4), (x - w / 2, h + 1.9, z + 1), (x + w / 2, h + 1.9, z + 1)], 'ventana', (.8, .3, .4), 1, [(4, 1), (0, 1), (0, 0), (4, 0)])
        for s in (-1, 1): p.cara([(x + s * w / 2, h, z + 4), (x + s * w / 2, h, z - 4), (x + s * w / 2, h + 1.9, z + 1)][::s], 'chapa', '#5d6a70')
        p.choque(x, z, w, 8, h, h + 1.9)
    for g, an, z in ((0, a, f / 2), (math.pi, a, f / 2), (math.pi / 2, f, a / 2), (-math.pi / 2, f, a / 2)):
        with p.en(math.sin(g) * z, 0, math.cos(g) * z, g):
            n = round(an / 4.33)
            for k in range(n + 1): p.caja(-an / 2 + an * k / n, 0, .1, .35, h, .3, 'oxido', AC, 'd')
            p.caja(0, h - .1, .1, an + .3, .5, .4, 'oxido', AC); p.caja(0, h + .4, .02, an, .5, .1, 'chapa', '#59666c')
            for k in range(n):
                x = -an / 2 + an * (k + .5) / n
                if g == 0 and k == n // 2: p.caja(x, 0, .12, 3.9, 4.4, .14, 'oxido', '#4d5a60'); p.panel(x, 4.7, .32, 1.6, .2, '#ffd49a', luz=2.6, alcance=12); [p.caja(x, .4 + q * .55, .2, 3.8, .06, .06, 'liso', '#3b4449') for q in range(8)]
                else: p.ventana(x, 4.0, 2.9, 1.5, .03, None, '#3b4449')
    p.rotulo(-7, 5.2, f / 2 + .5, 5.0, 1.3, [9, 12, 15], '#ff7a3c', .2, True)
    for x, z in ((10.5, 5.5), (-11, 5.6)): p.cil(x, h, z, .5, .5, 1.2, 10, 'chapa', '#7c878b'); p.cil(x, h + 1.2, z, .75, .1, .5, 10, 'chapa', '#5d686c'); p.choque(x, z, 1.1, 1.1, h, h + 1.6)


@pieza('nave_abierta', lejos=1)
def _(p):                                                             # taller en ruinas: se entra, y tiene una galería a 4 m
    a, f, h = 30, 20, 8.5; p.ancho, p.fondo = a, f; r = p.azar
    for x in np.linspace(-15, 15, 7):
        for z in (-10, 10): p.caja(x, 0, z, .5, h, .5, 'oxido', OX, choca=True); p.caja(x, 0, z, 1.0, .4, 1.0, 'hormigon', '#767a7b')
        if abs(x + 5) > .1:
            p.viga((x, h, -10), (x, h + 2.2, 0), .25, .4, 'oxido', OX); p.viga((x, h, 10), (x, h + 2.2, 0), .25, .4, 'oxido', OX); p.viga((x, h, -10), (x, h, 10), .16, .2, 'oxido', OX)
            for q in range(6): z = -8.3 + q * 3.3; p.tubo((x, h, z), (x, h + 2.2 * (1 - abs(z + 1.6) / 10), z + 1.6), .06, 4, 'liso', '#5a4236')
    for z in (-10, -6.6, -3.3, 0, 3.3, 6.6, 10): p.viga((-15, h + 2.3 - abs(z) * .22, z), (15, h + 2.3 - abs(z) * .22, z), .12, .16, 'oxido', OX)
    for k in range(6):
        for s in (-1, 1):
            if r.random() < .5: x0 = -15 + k * 5; w = 2.4 + r.random() * 2.4; zz = 10 if r.random() < .6 else 5; p.cara([(x0, h + .15 + (10 - zz) * .22, s * zz), (x0 + w, h + .15 + (10 - zz) * .22, s * zz), (x0 + w, h + 1.3 + (10 - zz) * .11, s * (zz - 4.8)), (x0, h + 1.3 + (10 - zz) * .11, s * (zz - 4.8))][::s], 'chapa', '#6b7a80'); p.cara([(x0, h + .12 + (10 - zz) * .22, s * zz), (x0 + w, h + .12 + (10 - zz) * .22, s * zz), (x0 + w, h + 1.27 + (10 - zz) * .11, s * (zz - 4.8)), (x0, h + 1.27 + (10 - zz) * .11, s * (zz - 4.8))][::-s], 'chapa', '#4b565a', .6)
    for k in range(6): p.caja(-12.5 + k * 5, 0, -10, 4.6, [3.2, 1.2, 5.5, 2.2, 4.4, .9][k], .3, 'ladrillo', '#6e4a3c', choca=True)
    # galería al fondo
    p.caja(0, 3.85, -7.9, 30, .16, 3.4, 'oxido', '#5f6a70', pisa=True); p.baranda((-15, 4, -6.2), (8.6, 4, -6.2), '#4d5960'); p.baranda((10.6, 4, -6.2), (15, 4, -6.2), '#4d5960'); [p.caja(x, 0, -6.4, .22, 3.85, .22, 'oxido', OX, choca=True) for x in (-10, -5, 0, 5)]
    with p.en(9.6, 0, -3.1, math.pi): p.rampa(0, 0, 1.9, 6.2, 0, 4.0, 'oxido', '#66727a', .2, abierta=True)
    p.caja(-6, 0, 2, 3.2, 1.5, 2.2, 'oxido', '#5a6a60', bisel=.1, choca=True); p.cil(-6, 1.5, 2, .5, .5, .9, 10, 'oxido', '#6e5a4a'); p.luz(-6, 2, 4, '#ff9040', 2.4, 12); p.panel(-6, .5, 3.12, 1.2, .5, '#ff7a30')
    p.luz(6, 5, 0, '#ffd9a0', 2.6, 14); p.caja(6, h - .8, 0, 1.2, .16, .3, 'luz', '#ffe0b0')


@pieza('silos', lejos=1)
def _(p):
    for x in (-6.2, 0, 6.2): p.cil(x, 0, 0, 2.9, 2.9, 13, 18, 'hormigon', '#7f8488', False, True); p.cil(x, 13, 0, 3.0, .6, 1.7, 18, 'chapa', '#6d777c'); p.choque(x, 0, 5.4, 5.4, 0, 13); [p.cil(x, y, 0, 2.96, 2.96, .18, 18, 'oxido', OX, False) for y in (3, 7, 11)]
    p.caja(0, 14.4, 0, 16, .14, 1.3, 'oxido', '#5f6a70'); p.baranda((-8, 14.5, .6), (8, 14.5, .6), AC, choca=False); p.tubo((3.1, 0, 3.0), (3.1, 14, 3.0), .16, 6, 'oxido', OX); p.panel(0, 12.6, 3.05, .6, .25, '#ff5038', luz=1, alcance=8)


@pieza('chimenea', lejos=1)
def _(p):
    p.caja(0, 0, 0, 4.4, 2.2, 4.4, 'ladrillo', '#6e4a3c', 'd', choca=True); p.cil(0, 2.2, 0, 1.7, 1.05, 26, 16, 'ladrillo', '#7a5040', False); [p.cil(0, y, 0, mez(1.75, 1.1, (y - 2) / 26) + .04, mez(1.75, 1.1, (y - 2) / 26) + .02, .35, 16, 'oxido', OX, False) for y in (8, 15, 22, 27.6)]; p.cil(0, 27.9, 0, .8, .8, .1, 12, 'liso', '#120c0a')
    for g in range(4): p.luz(math.sin(g * 1.57) * 2, 20, math.cos(g * 1.57) * 2, '#ff4030', .3, 4)


@pieza('tanque', lejos=1)
def _(p):
    p.cil(0, 0, 0, 5.2, 5.2, .3, 24, 'hormigon', '#74787a'); p.cil(0, .3, 0, 4.8, 4.8, 6.7, 24, 'oxido', '#7c8a90', False); p.cil(0, 7, 0, 4.8, 4.8, .02, 24, 'oxido', '#6e7b80'); p.suelo(0, 0, 8.4, 8.4, 7.0); p.choque(0, 0, 8.2, 8.2, 0, 6.8); p.choque(0, 0, 4.2, 9.4, 0, 6.8); p.choque(0, 0, 9.4, 4.2, 0, 6.8); p.suelo(0, 0, 4.4, 9.6, 7.0); p.suelo(0, 0, 9.6, 4.4, 7)
    for k in range(20):
        a, b = k / 20 * 2 * math.pi, (k + 1) / 20 * 2 * math.pi
        if k == 5: continue                                          # hueco de la escalera, a la derecha
        p.baranda((4.7 * math.sin(a), 7, 4.7 * math.cos(a)), (4.7 * math.sin(b), 7, 4.7 * math.cos(b)), AC, 1.0, 9)
    with p.en(5.75, 0, -4.5, 0): p.rampa(0, 0, 1.5, 9.8, 0, 7.0, 'oxido', '#66727a', .2, abierta=True, baranda=(False, True))
    p.caja(5.4, 6.9, 1.1, 2.2, .1, 1.7, 'oxido', '#66727a', pisa=True); p.baranda((6.5, 7, .3), (6.5, 7, 1.9), AC); p.baranda((4.6, 7, 1.95), (6.5, 7, 1.95), AC); p.luz(5.8, 2, -9, '#ffd9a0', 1.6, 8)


for k, c in enumerate(('#8c3a2c', '#2f5f73', '#7d7a3c', '#4d6650')):
    p = Pieza(f'contenedor_{k + 1}'); p.caja(0, .12, 0, 6.06, 2.48, 2.44, 'chapa', c, 'd', ao=(.7, 1)); p.choque(0, 0, 6.06, 2.44, 0, 2.5); p.suelo(0, 0, 6.06, 2.44, 2.6)
    for x in (-3.0, 3.0):
        for z in (-1.2, 1.2): p.caja(x, 0, z, .16, 2.62, .16, 'liso', tuple(np.array(lineal(c)) * .7))
    for y in (.02, 2.5): [p.caja(0, y, z, 6.0, .14, .14, 'liso', tuple(np.array(lineal(c)) * .7)) for z in (-1.2, 1.2)]
    [p.tubo((3.08, .3, z), (3.08, 2.4, z), .03, 4, 'liso', '#8a8f90') for z in (-.7, -.25, .25, .7)]
p = Pieza('rampa_carga'); p.rampa(0, 0, 2.0, 5.0, 0, 2.6, 'oxido', '#66727a', .2, abierta=True)
for z in (-1.2, .9): [p.caja(x, 0, z, .12, (z + 2.5) * .5, .12, 'oxido', OX) for x in (-.9, .9)]


@pieza('grua', lejos=1)
def _(p):                                                             # pórtico del muelle, 22 m de luz en z
    for z in (-11, 11):
        for x in (-4, 4): p.viga((x, 0, z), (x * .55, 16, z), .9, .9, 'oxido', '#8c6a2c'); p.choque(x, z, 1.3, 1.3, 0, 6); p.caja(x, 0, z, 1.6, .9, 2.0, 'oxido', AC)
        p.viga((-4, 1.4, z), (4, 1.4, z), .6, .7, 'oxido', '#8c6a2c'); p.viga((-3.4, 6, z), (2.6, 15, z), .3, .3, 'oxido', '#8c6a2c'); p.viga((3.4, 6, z), (-2.6, 15, z), .3, .3, 'oxido', '#8c6a2c')
    for x in (-2.1, 2.1):
        p.viga((x, 16.4, -13), (x, 16.4, 25), .6, 1.0, 'oxido', '#9a7430')
        for k in range(12): z = -12 + k * 3; p.tubo((x, 16.9, z), (x, 18.4, z + 1.5), .1, 4, 'oxido', '#9a7430'); p.tubo((x, 18.4, z + 1.5), (x, 16.9, z + 3), .1, 4, 'oxido', '#9a7430')
        p.viga((x, 18.4, -11), (x, 18.4, 23), .24, .24, 'oxido', '#9a7430')
    p.caja(0, 14.0, 4, 3.0, 2.2, 3.0, 'oxido', AC); p.panel(0, 14.5, 5.55, 2.2, 1.2, '#ffe0b0', luz=2, alcance=16); [p.tubo((x, 6, 14), (x, 16, 14), .04, 4, 'liso', '#1c1f22') for x in (-.8, .8)]; p.caja(0, 5, 14, 6, 1.0, 2.4, 'oxido', '#8c6a2c'); p.luz(0, 9, 6, '#ffd9a0', 4, 22)


@pieza('tuberia')
def _(p):                                                             # 12 m en x, a 4,6 m
    for x in (-5, 5): p.viga((x, 0, -.9), (x, 5.0, -.7), .2, .2, 'oxido', OX); p.viga((x, 0, .9), (x, 5.0, .7), .2, .2, 'oxido', OX); p.caja(x, 4.3, 0, .24, .24, 2.2, 'oxido', OX); p.choque(x, 0, .5, 2.2, 0, 4)
    for z, r, c in ((-.55, .34, '#7c8a8c'), (.2, .24, '#8a5a40'), (.68, .16, '#6d7c60')): p.tubo((-6, 4.55 + r, z), (6, 4.55 + r, z), r, 10, 'oxido', c); [p.tubo((x - .06, 4.55 + r, z), (x + .06, 4.55 + r, z), r * 1.25, 10, 'liso', '#4d5558') for x in (-3, 2, 5.9)]


@pieza('pasarela_hierro', lejos=1)
def _(p):                                                             # 12 m en z, piso a 6 m
    p.caja(0, 5.88, 0, 2.4, .12, 12, 'oxido', '#66727a', 'fb'); p.suelo(0, 0, 2.4, 12.3, 6)
    for s in (-1, 1): p.baranda((s * 1.2, 6, -6), (s * 1.2, 6, 6), AC); p.viga((s * 1.15, 5.7, -6), (s * 1.15, 5.7, 6), .16, .4, 'oxido', OX); [p.tubo((s * 1.15, 5.5, z), (s * 1.15, 4.9, z + 1.5), .05, 4, 'oxido', OX) for z in (-6, -3, 0, 3)]
    for s in (-1, 1): p.caja(s * 1.1, 0, 0, .26, 5.6, .26, 'oxido', OX, choca=True)
    p.viga((-1.1, .5, 0), (1.1, 5, 0), .1, .1, 'oxido', OX); p.panel(1.22, 5.6, 0, .5, .12, '#ffd9a0', math.pi / 2, 1.5, 9)


@pieza('escalera_hierro', lejos=1)
def _(p):                                                             # sube hacia +z hasta 6 m; llega a z = 5
    p.rampa(0, 0, 2.2, 9.6, 0, 6.0, 'oxido', '#66727a', .2, abierta=True); [p.caja(s, 0, 2.5, .2, 4.2, .2, 'oxido', OX) for s in (-1, 1)]; p.caja(0, 5.88, 5.4, 2.4, .12, 1.3, 'oxido', '#66727a', pisa=True); [p.baranda((s * 1.2, 6, 4.8), (s * 1.2, 6, 6), AC) for s in (-1, 1)]


@pieza('horno_alto', lejos=1)
def _(p):
    p.cil(0, 0, 0, 6.5, 6.2, 2.4, 20, 'hormigon', '#6c7072', choca=True); p.cil(0, 2.4, 0, 4.4, 5.0, 6, 20, 'oxido', '#6e5a50', False); p.cil(0, 8.4, 0, 5.0, 3.1, 11, 20, 'oxido', '#6a6460', False); p.cil(0, 19.4, 0, 3.1, 1.8, 3, 20, 'oxido', '#5a5450'); p.choque(0, 0, 12, 12, 0, 10)
    for y, r in ((5, 6.2), (12, 5.2), (19, 4.2)):
        p.cil(0, y, 0, r, r, .16, 20, 'oxido', '#58646a')
        for k in range(20): a, b = k / 20 * 2 * math.pi, (k + 1) / 20 * 2 * math.pi; p.tubo((r * math.sin(a), y + 1.1, r * math.cos(a)), (r * math.sin(b), y + 1.1, r * math.cos(b)), .04, 4, 'liso', AC); p.tubo((r * math.sin(a), y + .1, r * math.cos(a)), (r * math.sin(a), y + 1.1, r * math.cos(a)), .03, 4, 'liso', AC)
    for s in (-1, 1): p.tubo((s * 3, 20, 0), (s * 8.5, 27, 0), .55, 10, 'oxido', '#7a6a5c'); p.tubo((s * 8.5, 27, 0), (s * 9.5, 2, 0), .6, 10, 'oxido', '#7a6a5c'); p.cil(s * 9.5, 0, 0, 1.3, 1.1, 3, 12, 'oxido', '#5a5450', choca=True)
    p.panel(0, .5, 6.3, 2.6, 1.6, '#ff6a20'); p.luz(0, 1.6, 8, '#ff6a20', 7, 24); p.caja(0, 0, 9.5, 1.4, .35, 7, 'ladrillo', '#4a3630', 'd'); p.cara([(-.4, .37, 13), (.4, .37, 13), (.4, .37, 6), (-.4, .37, 6)], 'luz', '#ff5a18'); p.luz(0, .8, 11, '#ff5a18', 3, 12)


@pieza('valla')
def _(p):
    for x in (-3, 0, 3): p.tubo((x, 0, 0), (x, 2.3, 0), .05, 5, 'liso', '#7a8286')
    for k in range(25): x = -3 + k * .25; p.tubo((x, .1, 0), (x, 2.1, 0), .012, 3, 'liso', '#7a8286')
    for y in (.15, 1.1, 2.1): p.tubo((-3, y, 0), (3, y, 0), .025, 4, 'liso', '#7a8286')
    p.choque(0, 0, 6, .2, 0, 2.2)


@pieza('foco')
def _(p):
    p.cil(0, 0, 0, .3, .28, .6, 8, 'hormigon', '#767a7b', choca=True); p.cil(0, .6, 0, .13, .09, 8.4, 8, 'oxido', AC); p.caja(0, 8.9, 0, 2.6, .12, .16, 'oxido', AC)
    for x in (-1, 0, 1): p.caja(x, 8.6, .2, .6, .42, .3, 'liso', '#33393d'); p.cara([(x - .24, 8.62, .37), (x + .24, 8.62, .37), (x + .24, 8.98, .37), (x - .24, 8.98, .37)], 'luz', '#ffe6bf')
    p.luz(0, 7, 3, '#ffdca8', 5.5, 19)


@pieza('bidones')
def _(p):
    r = p.azar
    for x, z in ((0, 0), (.75, .1), (-.7, .25), (.3, .75), (-.35, -.65)): c = ['#2f5f73', '#8c3a2c', '#6e6a40'][int(r.integers(3))]; p.cil(x, 0, z, .31, .31, .92, 12, 'oxido', c); [p.cil(x, y, z, .33, .33, .05, 12, 'oxido', c, False) for y in (.28, .6)]
    p.choque(0, 0, 2.0, 1.8, 0, 1)


@pieza('fogata')
def _(p):
    p.cil(0, 0, 0, .33, .33, .85, 10, 'oxido', '#5a4236', False, True); p.cil(0, .72, 0, .28, .28, .02, 10, 'luz', '#ff7a28')
    for k in range(5): a = k * 1.26; p.cara([(math.sin(a) * .22 - .1, .74, math.cos(a) * .22), (math.sin(a) * .22 + .1, .74, math.cos(a) * .22), (math.sin(a) * .06, 1.3 + .2 * (k % 2), math.cos(a) * .06)], 'luz', '#ff8a30'); p.cara([(math.sin(a) * .22 + .1, .74, math.cos(a) * .22), (math.sin(a) * .22 - .1, .74, math.cos(a) * .22), (math.sin(a) * .06, 1.3 + .2 * (k % 2), math.cos(a) * .06)], 'luz', '#ff8a30')
    p.luz(0, 1.3, 0, '#ff7a30', 4, 13)


@pieza('bobinas')
def _(p):
    for x, y in ((-1.4, 0), (0, 0), (1.4, 0), (-.7, 1.15), (.7, 1.15)): p.tubo((x, y + .7, -.7), (x, y + .7, .7), .68, 14, 'oxido', '#8a8f92'); [p.cara([(x + .68 * math.sin(k * .4488), y + .7 + .68 * math.cos(k * .4488), z) for k in range(14)][::-1 if z > 0 else 1], 'oxido', '#6e7478') for z in (-.7, .7)]
    p.choque(0, 0, 4.2, 1.5, 0, 2.4)


@pieza('torre_electrica', lejos=1)
def _(p):
    q = [(0, 2.6), (9, 1.5), (18, .8), (25, .5)]
    for (y0, a), (y1, b) in zip(q, q[1:]):
        for sx in (-1, 1):
            for sz in (-1, 1): p.tubo((sx * a, y0, sz * a), (sx * b, y1, sz * b), .11, 4, 'oxido', '#6a7276')
        m = 2
        for k in range(m):
            t0, t1 = k / m, (k + 1) / m; c, d = mez(a, b, t0), mez(a, b, t1); h0, h1 = mez(y0, y1, t0), mez(y0, y1, t1)
            for g in range(4):
                with p.en(0, 0, 0, g * math.pi / 2): p.tubo((-c, h0, c), (d, h1, d), .05, 4, 'oxido', '#6a7276'); p.tubo((c, h0, c), (-d, h1, d), .05, 4, 'oxido', '#6a7276'); p.tubo((-d, h1, d), (d, h1, d), .05, 4, 'oxido', '#6a7276')
    for y, w in ((18, 5), (21.5, 4.2), (25, 3.4)): p.viga((-w, y, 0), (w, y, 0), .2, .25, 'oxido', '#6a7276'); [p.cil(s * w * .95, y - .9, 0, .1, .14, .8, 6, 'liso', '#8a7a60') for s in (-1, 1)]
    [p.choque(x, z, .8, .8, 0, 4) for x in (-2.6, 2.6) for z in (-2.6, 2.6)]


# --- castillo en ruinas. El adarve va a 8 m; los muros cierran en talud
PIEDRA = '#767b7a'
def talud(p, a, f, h, y=0, ensancha=1.0, capa='sillar', color=PIEDRA, x=0, z=0, lados='fblr'):
    A, F = a / 2, f / 2; k = 4
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k; e0, e1 = ensancha * (1 - t0) ** 1.8, ensancha * (1 - t1) ** 1.8; y0, y1 = y + h * t0, y + h * t1; o = (.6 + .1 * i, .6 + .1 * i, .7 + .1 * i, .7 + .1 * i)
        ef0, ef1 = (e0 if 'f' in lados else 0), (e1 if 'f' in lados else 0); eb0, eb1 = (e0 if 'b' in lados else 0), (e1 if 'b' in lados else 0); el0, el1 = (e0 if 'l' in lados else 0), (e1 if 'l' in lados else 0); er0, er1 = (e0 if 'r' in lados else 0), (e1 if 'r' in lados else 0)
        if 'f' in lados: p.cara([(x - A - el0, y0, z + F + ef0), (x + A + er0, y0, z + F + ef0), (x + A + er1, y1, z + F + ef1), (x - A - el1, y1, z + F + ef1)], capa, color, o)
        if 'b' in lados: p.cara([(x + A + er0, y0, z - F - eb0), (x - A - el0, y0, z - F - eb0), (x - A - el1, y1, z - F - eb1), (x + A + er1, y1, z - F - eb1)], capa, color, o)
        if 'r' in lados: p.cara([(x + A + er0, y0, z + F + ef0), (x + A + er0, y0, z - F - eb0), (x + A + er1, y1, z - F - eb1), (x + A + er1, y1, z + F + ef1)], capa, color, o)
        if 'l' in lados: p.cara([(x - A - el0, y0, z - F - eb0), (x - A - el0, y0, z + F + ef0), (x - A - el1, y1, z + F + ef1), (x - A - el1, y1, z - F - eb1)], capa, color, o)


def almenado(p, x0, x1, y, z, roto=0):
    """Tapia encalada con saeteras y tejadillo, sobre el borde del muro."""
    r = p.azar; x = x0
    while x < x1 - .1:
        w = min(3, x1 - x); c = x + w / 2; h = 1.5 if r.random() > roto else .3 + r.random() * .8
        p.caja(c, y, z, w, h, .3, 'yeso', '#a8a08e', 'd', ao=(.6, 1), choca=True)
        if h > 1.4: p.cara([(x - .02, y + h, z + .42), (x + w + .02, y + h, z + .42), (x + w + .02, y + h + .34, z), (x - .02, y + h + .34, z)], 'teja', '#3c454c'); p.cara([(x + w + .02, y + h, z - .42), (x - .02, y + h, z - .42), (x - .02, y + h + .34, z), (x + w + .02, y + h + .34, z)], 'teja', '#3c454c'); p.caja(c, y + h - .06, z, w, .08, .8, 'madera', OSCURA); p.caja(c, y + .6, z, .22, .4, .32, 'liso', '#1a1c1e')
        x += w


def muralla(nombre, largo, roto, brecha=None):
    p = Pieza(nombre, lejos=1); f, h = 5, 8; tramos = [(-largo / 2, largo / 2)] if not brecha else [(-largo / 2, brecha[0]), (brecha[1], largo / 2)]
    for a, b in tramos:
        c = (a + b) / 2; talud(p, b - a, f, h, x=c, ensancha=1.5, lados='fb' + ('r' if brecha and b < largo / 2 else '') + ('l' if brecha and a > -largo / 2 else '')); p.cara([(a, h, f / 2), (b, h, f / 2), (b, h, -f / 2), (a, h, -f / 2)], 'piedra', '#7c807e'); p.suelo(c, 0, b - a + .3, f, h); p.choque(c, 0, b - a, f + .8, 0, h - .4); almenado(p, a, b, h, f / 2 - .2, roto)
        for x in np.arange(a, b, 3.1): p.caja(min(x + .7, b - .7), h, -f / 2 + .15, 1.3, .22 + .2 * p.azar.random(), .3, 'piedra', '#747876')
    if brecha:
        r = p.azar
        for k in range(26): x = mez(*brecha, r.random()); z = (r.random() - .5) * 9; s = .5 + r.random() * 1.1; p.caja(x, -.1, z, s * 1.3, s * .8, s, 'piedra', '#6e7270', giro=r.random() * 3, bisel=.08, choca=s > 1.1 and abs(z) > 2)
        w = brecha[1] - brecha[0]; p.viga((brecha[0] - .6, h + .02, .3), (brecha[1] + .6, h + .02, .3), 1.8, .14, 'madera', '#6a4e38'); p.suelo(sum(brecha) / 2, .3, w + 1.4, 1.8, h + .08); [p.viga((brecha[0] - .8, h - .16, z), (brecha[1] + .8, h - .16, z), .2, .22, 'madera', OSCURA) for z in (-.4, 1.0)]
    p.ancho, p.fondo = largo, f + 3


muralla('muralla', 12, .12); muralla('muralla_vieja', 12, .6); muralla('muralla_rota', 18, .5, (-3.6, 3.0))


@pieza('muralla_puerta', lejos=1)
def _(p):                                                             # portón con paso de 5 m y adarve por encima
    for s in (-1, 1): talud(p, 5, 6, 8, x=s * 5.4, ensancha=1.2); p.choque(s * 5.4, 0, 5.4, 6.6, 0, 7.6); p.cara([(s * 5.4 - 2.5, 8, 3), (s * 5.4 + 2.5, 8, 3), (s * 5.4 + 2.5, 8, -3), (s * 5.4 - 2.5, 8, -3)], 'piedra', '#7c807e')
    for z in (-2.2, 2.2): p.caja(0, 5.4, z, 7, .7, .7, 'madera', OSCURA); [p.caja(s * 2.7, 0, z, .7, 5.6, .7, 'madera', OSCURA, choca=True) for s in (-1, 1)]
    p.caja(0, 6.1, 0, 6.4, 1.9, 5.4, 'madera', '#5c4433'); p.suelo(0, 0, 16, 6, 8); p.caja(0, 7.9, 0, 6.4, .1, 6, 'madera', '#6a4e38')
    for s in (-1, 1): almenado(p, -8 if s > 0 else -8, 8, 8, s * 2.8, .15)
    with p.en(-2.5, 0, 2.6, -1.9): p.caja(1.2, .1, 0, 2.3, 5.0, .2, 'madera', '#4d382a'); [p.caja(1.2, y, .12, 2.3, .16, .08, 'oxido', '#3a3c3e') for y in (.8, 2.4, 4.2)]
    for s in (-1, 1): p.cil(s * 3.5, 3.4, 3.4, .22, .22, .6, 8, 'luz', '#ff8a3c'); p.luz(s * 3.2, 3.5, 4, '#ff8a3c', 2.6, 12)
    p.ancho, p.fondo = 16, 9


def torre(nombre, rota):
    p = Pieza(nombre, lejos=1); a = 9; talud(p, a, a, 8, ensancha=1.8); p.choque(0, 0, a + 1.4, a + 1.4, 0, 7.6); p.cara([(-a / 2, 8, a / 2), (a / 2, 8, a / 2), (a / 2, 8, -a / 2), (-a / 2, 8, -a / 2)], 'piedra', '#7c807e'); p.suelo(0, 0, a, a, 8); r = p.azar
    # cuerpo de guardia abierto en las cuatro caras: se cruza por dentro
    for x in (-3.4, 3.4):
        for z in (-3.4, 3.4): p.caja(x, 8, z, .5, 3.6 if not rota or x + z < 1 else 1.4 + r.random(), .5, 'madera', OSCURA, choca=True)
    for g in range(4):
        with p.en(0, 8, 0, g * math.pi / 2):
            for s in (-1, 1):
                if rota and g in (0, 1) and s > 0: p.caja(s * 2.5, 0, 3.4, 1.4, .5 + r.random(), .28, 'yeso', '#a8a08e', choca=True); continue
                p.caja(s * 2.5, 0, 3.4, 1.4, 3.4, .28, 'yeso', '#a8a08e', choca=True); p.caja(s * 2.5, .1, 3.43, 1.42, 1.1, .3, 'madera', OSCURA)
            if not rota: p.caja(0, 2.7, 3.4, 7, .5, .3, 'madera', OSCURA)
    if not rota:
        p.tejado(0, 11.6, 0, 7, 7, 1.5, 1.4, 'cuatro', '#39424a'); 
        with p.en(0, 12.5, 0): muro_casa(p, 4.8, 4.8, 2.2, 'yeso', '#b4ac98', sem=40)
        p.tejado(0, 14.7, 0, 4.8, 4.8, 2.2, 1.2, 'dos', '#39424a'); p.luz(0, 10.6, 0, '#ff9a50', 2.4, 10)
    else:
        for k in range(5): p.viga((-3.4 + r.random() * 3, 8.1, -3 + k * 1.3), (-3.4 + r.random() * 2, 11 + r.random(), -3.2 + k * 1.2), .22, .25, 'madera', '#33261e')
        p.cara([(-4.6, 11.4, 1), (-1.4, 12.1, 1), (-1.4, 12.4, -4.4), (-4.6, 11.2, -4.6)], 'teja', '#39424a'); p.cara([(-1.4, 12.05, 1), (-4.6, 11.35, 1), (-4.6, 11.15, -4.6), (-1.4, 12.35, -4.4)], 'madera', OSCURA, .6)
        for k in range(12): s = .4 + r.random() * .7; an = r.random() * 6.3; p.caja(math.sin(an) * 6.6, 0, math.cos(an) * 6.6, s * 1.3, s, s, 'piedra', '#6e7270', giro=an, bisel=.06)
    p.ancho, p.fondo = 12, 12


torre('torre', False); torre('torre_rota', True)


@pieza('rampa_castillo', lejos=1)
def _(p):                                                             # sube hacia +z hasta 8 m en 15 m
    p.rampa(0, 0, 4.0, 15, 0, 8.0, 'piedra', '#7b7f7d', .2, zanca=None, baranda=(False, False), canto=1)
    for s in (-1, 1):
        p.cara([(s * 2, -.5, -7.5), (s * 2, -.5, 7.5), (s * 2, 8, 7.5)][::-s], 'sillar', PIEDRA, .8)
        with p.en(s * 2.0, 0, 0): p.choque(0, 0, .3, 15, 0, .7, 8); p.viga((0, .2, -7.5), (0, 8.2, 7.5), .4, .5, 'piedra', '#6f7371')


for largo in (18, 26, 36):                                            # puentes altos de madera, con tramos vencidos
    p = Pieza(f'puente_castillo_{largo}', lejos=1); n = largo // 2; r = p.azar; w = 3.2; f = lambda t: -.02 * largo * (1 - (2 * t - 1) ** 2) * .6
    for k in range(n * 5):
        t0, t1 = k / n / 5, (k + 1) / n / 5; cojo = r.random() < .12; an = w if not cojo else w * .55; x = 0 if not cojo else (w - an) / 2 * (1 if r.random() < .5 else -1)
        p.viga((x, f(t0) - .05, -largo / 2 + largo * t0), (x, f(t1) - .05, -largo / 2 + largo * t1 - .04), an, .09, 'madera', ['#6a4e38', '#5c4331', '#755843'][k % 3])
    for k in range(6): t0, t1 = k / 6, (k + 1) / 6; p.suelo(0, -largo / 2 + largo * (t0 + t1) / 2, w, largo / 6 + .05, f(t0), f(t1)); [p.viga((s * w * .44, f(t0) - .3, -largo / 2 + largo * t0), (s * w * .44, f(t1) - .3, -largo / 2 + largo * t1), .28, .42, 'madera', OSCURA) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(n + 1): t = k / n; z = -largo / 2 + largo * t; p.caja(s * w / 2, f(t) - .3, z, .15, 1.4, .15, 'madera', OSCURA)
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n; roto = r.random() < .22 and 1 < k < n - 2
            if not roto: p.viga((s * w / 2, f(t0) + 1, -largo / 2 + largo * t0), (s * w / 2, f(t1) + 1, -largo / 2 + largo * t1), .1, .12, 'madera', '#5c4331'); p.choque(s * w / 2, -largo / 2 + largo * (t0 + t1) / 2, .2, largo / n, f(t0), f(t0) + 1.1, f(t1))
    for k in range(1, max(2, largo // 12) + 1):
        t = k / (max(2, largo // 12) + 1); z = -largo / 2 + largo * t; [p.viga((s * 2.4, -16, z), (s * 1.3, f(t) - .5, z), .36, .36, 'madera', '#3f2e23') for s in (-1, 1)]; [p.viga((-1.5 - q * .25, -4 - q * 4, z), (1.5 + q * .25, -4 - q * 4, z), .2, .26, 'madera', '#3f2e23') for q in range(3)]; p.viga((-1.5, -4, z), (1.8, -8, z), .14, .16, 'madera', '#3f2e23')
    for k in (0, n): 
        z = -largo / 2 + largo * k / n; p.cil(w / 2, 1.0, z, .15, .15, .36, 6, 'luz', '#ff8a3c'); p.luz(w / 2 - .4, 1.2, z, '#ff8a3c', 1.8, 9)
    p.ancho, p.fondo = w, largo


@pieza('homenaje', lejos=1)
def _(p):                                                             # torre del homenaje derruida: tres niveles que se suben por dentro
    r = p.azar; a, f = 24, 20; talud(p, a, f, 6, ensancha=2.4); p.choque(0, 0, a + 2, f + 2, 0, 4.6); p.cara([(-a / 2, 6, f / 2), (a / 2, 6, f / 2), (a / 2, 6, -f / 2), (-a / 2, 6, -f / 2)], 'piedra', '#7c807e'); p.suelo(0, 0, a, f + 1.2, 6)
    with p.en(5, 0, f / 2 + 6.4, math.pi): p.rampa(0, 0, 4.4, 12, 0, 6, 'piedra', '#7b7f7d', .2, zanca=None, baranda=(False, False), canto=1); [p.cara([(s * 2.2, -.5, -6), (s * 2.2, -.5, 6), (s * 2.2, 6, 6)][::-s], 'sillar', PIEDRA, .8) for s in (-1, 1)]
    def nivel(y, an, fo, h, faltan):
        for g, w, z in ((0, an, fo / 2), (math.pi, an, fo / 2), (math.pi / 2, fo, an / 2), (-math.pi / 2, fo, an / 2)):
            n = round(w / 3)
            with p.en(math.sin(g) * z, y, math.cos(g) * z, g):
                for k in range(n):
                    x = -w / 2 + w * (k + .5) / n; roto = r.random() < faltan or (g == 0 and abs(x - 5) < 2.4 and y < 7)
                    if roto and not (g == 0 and abs(x - 5) < 2.4 and y < 7): hh = .3 + r.random() * 1.0; p.caja(x, 0, 0, w / n, hh, .34, 'yeso', '#9c9482', choca=True)
                    elif not roto: p.caja(x, 0, 0, w / n, h, .34, 'yeso', '#a8a08e', 'd', ao=(.6, 1), choca=True); p.caja(x, 0, .02, w / n, 1.2, .38, 'madera', OSCURA); p.caja(x, 1.8, .02, .9, .9, .38, 'liso', '#15171a')
                    if r.random() > faltan * .7: p.caja(-w / 2 + w * k / n, 0, 0, .42, h, .42, 'madera', OSCURA, choca=True)
    nivel(6, 20, 16, 4.0, .28)
    # primer piso: medio forjado y escalera interior
    y1 = 10.2; p.caja(-3.2, y1 - .2, -1.6, 13.4, .2, 12.4, 'madera', '#6a4e38', pisa=True); [p.caja(x, 6, z, .4, 4, .4, 'madera', OSCURA, choca=True) for x in (-6, 0) for z in (-4, 2)]
    with p.en(6.0, 0, .4, math.pi): p.rampa(0, 0, 2.2, 7, 6, y1, 'madera', '#6a4e38', .2, zanca=OSCURA, abierta=True)
    p.caja(5.2, y1 - .2, -4.1, 4.0, .2, 2.4, 'madera', '#6a4e38', pisa=True); p.baranda((7.2, y1, -5.2), (7.2, y1, -2.9), OSCURA)
    p.baranda((3.5, y1, -2.6), (3.5, y1, 4.6), OSCURA); p.baranda((-9.9, y1, 4.6), (3.5, y1, 4.6), OSCURA)
    y2 = 14.2; p.caja(-6.6, y2 - .2, -3.6, 6.4, .2, 8, 'madera', '#6a4e38', pisa=True); [p.caja(x, y1, z, .36, 3.8, .36, 'madera', OSCURA, choca=True) for x in (-9.5, -3.7) for z in (-7.3, .2)]
    with p.en(-.1, 0, -6.2, -math.pi / 2): p.rampa(0, 0, 1.9, 6.6, y1, y2, 'madera', '#6a4e38', .2, zanca=OSCURA, abierta=True)
    p.baranda((-3.4, y2, -5.2), (-3.4, y2, .4), OSCURA); p.baranda((-9.8, y2, .4), (-3.4, y2, .4), OSCURA); p.baranda((-9.8, y2, -7.6), (-9.8, y2, .4), OSCURA); p.baranda((-9.8, y2, -7.6), (-3.4, y2, -7.6), OSCURA)
    p.cil(-6.6, y2, -3.6, .35, .5, .6, 8, 'oxido', '#4a3c34', choca=True); p.cil(-6.6, y2 + .5, -3.6, .4, .4, .05, 8, 'luz', '#ff7a28'); p.luz(-6.6, y2 + 1, -3.6, '#ff7a30', 5, 18); p.luz(2, 8, 3, '#ff8a40', 3, 12)
    for k in range(7): x = -9 + k * 3; p.viga((x, 10, -8), (x + r.random() - .5, 13 + r.random() * 3.5, -8 + r.random()), .3, .3, 'madera', '#33261e')
    p.cara([(-11.5, 10.0, -9.8), (-2, 10.0, -9.8), (-2, 11.2, -7.6), (-11.5, 11.2, -7.6)][::-1], 'teja', '#39424a'); p.cara([(-11.5, 9.95, -9.8), (-2, 9.95, -9.8), (-2, 11.15, -7.6), (-11.5, 11.15, -7.6)], 'madera', OSCURA, .6)
    for k in range(30): s = .5 + r.random() * 1.0; an = r.random() * 6.3; p.caja(math.sin(an) * (15 + r.random() * 3), 0, math.cos(an) * (13 + r.random() * 3), s * 1.4, s * .8, s, 'piedra', '#6e7270', giro=an, bisel=.08) if not (abs(math.sin(an) * 15 - 5) < 4 and math.cos(an) > 0) else None
    p.ancho, p.fondo = 28, 26


@pieza('pilar_roto')
def _(p):
    p.caja(0, 0, 0, 1.5, .5, 1.5, 'piedra', PIEDRA, bisel=.08, choca=True); p.cil(0, .5, 0, .52, .46, 2.2, 12, 'piedra', '#7e8280'); p.cil(1.5, -.1, .8, .5, .48, .8, 12, 'piedra', '#747876'); p.choque(0, 0, 1.2, 1.2, 0, 2.6)


@pieza('cascotes')
def _(p):
    r = p.azar
    for k in range(16): s = .25 + r.random() ** 2 * 1.0; x, z = r.normal(0, 1.3), r.normal(0, 1.1); p.caja(x, -.08, z, s * 1.4, s * .85, s, 'piedra', '#6e7270', giro=r.random() * 3, bisel=.05)


@pieza('empalizada')
def _(p):
    r = p.azar
    for k in range(18): x = -2.9 + k * .34; h = 2.3 + r.random() * .4; p.cil(x, 0, 0, .16, .15, h, 6, 'madera', ['#5c4433', '#6a5040'][k % 2]); p.cil(x, h, 0, .15, .01, .35, 6, 'madera', '#7a6048')
    p.tubo((-3, 1.6, .16), (3, 1.6, .16), .07, 5, 'madera', OSCURA); p.choque(0, 0, 6, .4, 0, 2.6)


@pieza('tienda_campana', lejos=1)
def _(p):
    a, f, h = 4.4, 5.2, 3.0
    for s in (1, -1): p.cara([(s * a / 2, .0, f / 2 * s), (s * a / 2, 0, -f / 2 * s), (0, h, -f / 2 * s), (0, h, f / 2 * s)], 'yeso', '#94866c'); p.cara([(s * (a / 2 - .05), .0, -f / 2 * s), (s * (a / 2 - .05), 0, f / 2 * s), (0, h - .05, f / 2 * s), (0, h - .05, -f / 2 * s)], 'yeso', '#5c5242', .5)
    p.cara([(a / 2, 0, -f / 2), (-a / 2, 0, -f / 2), (0, h, -f / 2)], 'yeso', '#85785f'); p.cara([(-a / 2, 0, f / 2), (-.5, 0, f / 2), (0, h, f / 2)], 'yeso', '#85785f'); p.cara([(.5, 0, f / 2), (a / 2, 0, f / 2), (0, h, f / 2)], 'yeso', '#85785f')
    p.tubo((0, 0, f / 2 + .1), (0, h + .3, f / 2 + .1), .06, 5, 'madera', OSCURA); p.choque(0, 0, 3.4, 5, 0, 2); p.luz(0, 1.2, 2.2, '#ff9a50', 1.5, 7)


# --- costa, campo y termas
@pieza('muelle_madera')
def _(p):                                                             # 8 m en z
    for k in range(26): p.caja(0, -.1, -3.9 + k * .312, 2.6, .1, .28, 'madera', ['#7a5f48', '#6a513e', '#83684f'][k % 3])
    p.suelo(0, 0, 2.6, 8.2, 0); [p.cil(x, -6, z, .15, .15, 6.7, 7, 'madera', '#4d392b', choca=False) for x in (-1.35, 1.35) for z in (-3, 3)]; [p.viga((x, -.25, -4), (x, -.25, 4), .16, .24, 'madera', OSCURA) for x in (-1, 1)]


@pieza('barca')
def _(p):
    q = [(-2.9, .0, .75), (-2.2, .45, .45), (-.8, .75, .30), (.9, .75, .30), (2.2, .5, .45), (3.0, .0, .85)]
    for (z0, w0, h0), (z1, w1, h1) in zip(q, q[1:]):
        for s in (1, -1):
            a = [(s * w0, h0 + .3, z0), (s * w1, h1 + .3, z1), (s * w1 * .6, .0, z1 * .93), (s * w0 * .6, .0, z0 * .93)]; p.cara(a[::s], 'madera', '#6a4a34'); p.cara(a[::-s], 'madera', '#54392a', .6)
        p.cara([(-w0 * .6, .06, z0 * .93), (w0 * .6, .06, z0 * .93), (w1 * .6, .06, z1 * .93), (-w1 * .6, .06, z1 * .93)][::-1], 'madera', '#5e4230', .7)
    for z in (-1, .8): p.caja(0, .42, z, 1.4, .07, .3, 'madera', '#7a5a42')
    p.tubo((-.3, .5, -1.5), (.9, .8, 1.6), .035, 5, 'madera', '#8a6a4c'); p.choque(0, 0, 1.5, 5, 0, 1)


@pieza('redes')
def _(p):
    for x in (-2.4, 0, 2.4): p.tubo((x, 0, 0), (x, 2.1, 0), .06, 5, 'madera', MADERA)
    p.tubo((-2.6, 2.0, 0), (2.6, 2.0, 0), .05, 5, 'madera', MADERA)
    for k in range(20): x = -2.3 + k * .245; p.tubo((x, 2, .03), (x + .2 * math.sin(k), .5 + .2 * math.sin(k * 1.7), .12), .012, 3, 'liso', '#7d8a84')
    for y in (.7, 1.0, 1.3, 1.6): p.tubo((-2.3, y, .08), (2.3, y - .1, .08), .012, 3, 'liso', '#7d8a84')
    p.choque(0, 0, 5, .3, 0, 2)


@pieza('faro', lejos=1)
def _(p):
    p.cil(0, 0, 0, 5.4, 5.0, 1.0, 18, 'sillar', '#74787a'); p.choque(0, 0, 9, 9, 0, 1); p.suelo(0, 0, 8, 8, 1)
    with p.en(0, 0, 5.8): p.rampa(0, 0, 2.2, 2.4, 1, 0, 'piedra', '#7b7e7c', zanca=None, baranda=(False, False))
    p.cil(0, 1, 0, 3.0, 2.0, 17, 18, 'yeso', '#c0b8a6', False); p.choque(0, 0, 5.4, 5.4, 1, 20); [p.cil(0, y, 0, mez(3.0, 2.0, (y - 1) / 17) + .03, mez(3.0, 2.0, (y + 2.4 - 1) / 17) + .03, 2.4, 18, 'yeso', '#8c3428', False) for y in (4, 10)]
    p.cil(0, 18, 0, 2.9, 2.9, .25, 18, 'hormigon', '#6d7174'); [p.baranda((2.8 * math.sin(k * .5236), 18.2, 2.8 * math.cos(k * .5236)), (2.8 * math.sin((k + 1) * .5236), 18.2, 2.8 * math.cos((k + 1) * .5236)), AC, 1, 9, choca=False) for k in range(12)]
    p.cil(0, 18.2, 0, 1.4, 1.4, 2.6, 12, 'luz', '#ffe2a8', False); [p.tubo((1.45 * math.sin(k * 1.047), 18.2, 1.45 * math.cos(k * 1.047)), (1.45 * math.sin(k * 1.047), 20.8, 1.45 * math.cos(k * 1.047)), .06, 4, 'liso', '#30363a') for k in range(6)]; p.cil(0, 20.8, 0, 1.9, .1, 1.5, 12, 'teja', '#39424a'); p.caja(0, 1, 2.95, 1.2, 2.2, .3, 'madera', OSCURA); p.luz(0, 6, 6, '#ffe2a8', 5, 26)


@pieza('tarima')
def _(p):                                                             # entarimado de las termas, 6 × 4
    for k in range(20): p.caja(-2.85 + k * .3, .32, 0, .27, .08, 4, 'madera', ['#7d6048', '#6d5340'][k % 2])
    p.suelo(0, 0, 6, 4, .40); [p.caja(x, 0, z, .16, .34, .16, 'madera', OSCURA) for x in (-2.7, 0, 2.7) for z in (-1.8, 1.8)]; p.cil(2.3, .4, 1.3, .22, .24, .3, 9, 'madera', '#8a6a4c'); p.cil(2.3, .4, .7, .18, .2, .22, 9, 'madera', '#8a6a4c')


@pieza('andamio', lejos=1)
def _(p):                                                             # cantera: dos pisos con escalera
    for x in (-3, 0, 3):
        for z in (-1.3, 1.3): p.tubo((x, 0, z), (x, 7.4, z), .1, 6, 'madera', '#7a6048'); p.choque(x, z, .25, .25, 0, 7)
    for y in (3.2, 6.2): p.caja(0, y - .1, 0, 6.4, .1, 2.7, 'madera', '#6a513e', pisa=True); p.baranda((-3.2, y, -1.3), (3.2, y, -1.3), MADERA); p.baranda((3.2, y, -1.3), (3.2, y, 1.3), MADERA)
    with p.en(-5.8, 0, 0, math.pi / 2): p.rampa(0, 0, 1.5, 5.4, 0, 3.2, 'madera', '#6a513e', .22, zanca=MADERA, abierta=True)
    with p.en(.4, 0, 2.2, math.pi / 2): p.rampa(0, 0, 1.4, 5.0, 3.2, 6.2, 'madera', '#6a513e', .22, zanca=MADERA, abierta=True)
    p.caja(-2.7, 3.1, 1.9, 1.3, .1, 1.3, 'madera', '#6a513e', pisa=True); p.caja(3.0, 6.1, 1.9, 1.1, .1, 1.3, 'madera', '#6a513e', pisa=True); p.luz(-3, 4, 1.6, '#ffb060', 1.6, 8)


@pieza('vagoneta')
def _(p):
    p.caja(0, .45, 0, 1.2, .8, 1.8, 'oxido', '#6a5040', 'u', bisel=0); p.caja(0, .3, 0, .9, .16, 2.0, 'liso', '#33383b'); [p.tubo((x - .06, .26, z), (x + .06, .26, z), .26, 10, 'liso', '#2a2e30') for x in (-.5, .5) for z in (-.6, .6)]; p.caja(0, 1.1, 0, 1.1, .1, 1.7, 'grava', '#6e6a66'); p.choque(0, 0, 1.3, 2, 0, 1.2)


@pieza('rieles')
def _(p):
    for x in (-.5, .5): p.caja(x, .06, 0, .07, .09, 8, 'liso', '#7a5a48')
    for k in range(10): p.caja(0, 0, -3.7 + k * .82, 1.7, .08, .24, 'madera', '#4a382c')


@pieza('bloque')
def _(p): p.caja(0, 0, 0, 2.6, 1.5, 1.7, 'piedra', '#868a88', 'd', bisel=.06, choca=True, pisa=True); p.caja(2.4, 0, .5, 1.5, 1.0, 1.4, 'piedra', '#7e8280', 'd', giro=.4, bisel=.05, choca=True)


@pieza('escalinata', lejos=1)
def _(p):                                                             # 8 m de ancho, 10 m en z, sube 5 hacia -z
    p.rampa(0, 0, 8, 10, 5, 0, 'piedra', '#7d817f', .2, zanca=None, baranda=(False, False), canto=3)
    for s in (-1, 1): p.viga((s * 4.2, 5.1, -5), (s * 4.2, .1, 5), .5, .7, 'piedra', '#6f7371')
