"""El acabado de La Senda del Dragón: fuegos y faroles, árboles de copa mullida, arbustos, cantos del camino y cuerdas sagradas.
Se importa después de dragon_kit.py y dragon_lugares.py y rehace algunas piezas solo para la senda; la capital y el mundo abierto conservan las suyas."""
import math
import numpy as np
import mundo_flora
from mundo_kit import *
from mundo_kit import mez
from mundo_pueblo import MADERA
from mundo_flora import Arbol, HOJAS, ORO, ancha, bambu, pino
from dragon_kit import LACRE, ORO_, PIEDRA, cerezo_viejo, glicina, madre, suave
from dragon_lugares import bulto

HIERRO, BRASA, PAPEL, SOGA = '#2b2725', '#ff7a24', '#ffc27c', '#d8bf86'


def fuego(p, x, y, z, talla=1., tipo=0):
    """Una llama viva: la dibuja el juego. `tipo` 0 leña, 1 fuego de zorro."""
    p.__dict__.setdefault('fuegos', []).append([*(round(float(v), 3) for v in p.punto(x, y, z)), talla, tipo])
def torno(p, perfil, lados=10, capa='piedra', color=PIEDRA, suaves=True, x=0, z=0, fase=0, ao=(.7, 1)):
    for (r0, y0), (r1, y1) in zip(perfil, perfil[1:]):
        if abs(y1 - y0) < 1e-3: p.cara([(x + math.sin(k / lados * 6.2832 + fase) * r_, y0, z + math.cos(k / lados * 6.2832 + fase) * r_) for r_ in (max(r0, r1),) for k in range(lados)], capa, color, ao[1]); continue
        p.cil(x, y0, z, r0, r1, y1 - y0, lados, capa, color, False, suave=suaves, fase=fase, ao=ao)
def lazo(p, puntos, r, capa='paja', color=SOGA, lados=6): [p.tubo(a, b, r, lados, capa, color) for a, b in zip(puntos, puntos[1:])]
def rayo(p, x, y, z, k=.3, giro=0.):
    """papel sagrado en zigzag, visto por las dos caras"""
    with p.en(x, y, z, giro):
        for j, d in enumerate((0, .35, 0, .35)):
            q = [(-k * .5 + d * k, -k * .8 * (j + 1), .02 * j), (k * .5 + d * k, -k * .8 * (j + 1), .02 * j), (k * .5 + d * k, -k * .8 * j, .02 * j), (-k * .5 + d * k, -k * .8 * j, .02 * j)]; p.cara(q, 'liso', '#f8f4ea'); p.cara(q[::-1], 'liso', '#f8f4ea')
def cine(nombre, y, r=.16, papeles=6, k=.5, aire=.06):
    """cuerda sagrada ceñida a la piedra: mide su contorno a esa altura"""
    p = PIEZAS[nombre]; v = np.vstack(p.v); t = np.concatenate([np.array(q) for q in p.i.values()]); a, b = v[t[:, [0, 1, 2]]].reshape(-1, 3), v[t[:, [1, 2, 0]]].reshape(-1, 3); q = (a[:, 1] - y) * (b[:, 1] - y) < 0; s = ((y - a[q, 1]) / (b[q, 1] - a[q, 1]))[:, None]; c = a[q] + (b[q] - a[q]) * s; g, d = np.arctan2(c[:, 0], c[:, 2]), np.hypot(c[:, 0], c[:, 2]); n = 30; R = np.array([d[np.abs((g - w + math.pi) % (2 * math.pi) - math.pi) < .16].max(initial=.1) for w in np.arange(n) / n * 6.2832]); R = np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2) + r * .7 + aire
    for s_, w in ((0, 1.), (r * 1.3, .86)): P = [(math.sin(j / n * 6.2832) * (R[j % n]), y - s_ - .25 * k * math.sin(j / n * 18.85) * .3, math.cos(j / n * 6.2832) * (R[j % n])) for j in range(n + 1)]; lazo(p, P, r * w)
    for j in range(papeles): i = round(j / papeles * n) % n; w = i / n * 6.2832; rayo(p, math.sin(w) * (R[i] + r), y - r, math.cos(w) * (R[i] + r), k, w)


# --- fuegos
def cesta(p, y, r0, r1, h, n=9):
    """jaula de hierro con leña ardiendo"""
    for k in range(n): a = k / n * 6.2832; p.tubo((math.sin(a) * r0, y, math.cos(a) * r0), (math.sin(a) * r1, y + h, math.cos(a) * r1), .022, 4, 'liso', HIERRO)
    for t in (0, .5, 1): r = mez(r0, r1, t); lazo(p, [(math.sin(j / 12 * 6.2832) * r, y + h * t, math.cos(j / 12 * 6.2832) * r) for j in range(13)], .026, 'liso', HIERRO, 4)
    p.cil(0, y + .04, 0, r0 * .9, r1 * .8, h * .55, 8, 'liso', '#3a2016'); p.cil(0, y + h * .55, 0, r1 * .74, r1 * .5, .05, 8, 'luz', BRASA)
    for k in range(5): a = k * 1.257 + .3; p.tubo((math.sin(a) * r1 * .95, y + h * .55, math.cos(a) * r1 * .95), (-math.sin(a) * r1 * .25, y + h * (1.25 + .1 * (k % 2)), -math.cos(a) * r1 * .25), .055, 5, 'madera', '#3b271c', .035)
@pieza('antorcha')
def _(p):                                                             # caña atada con soga y cestillo de hierro
    p.cil(0, -.3, 0, .085, .07, 2.35, 7, 'madera', '#6d5236'); p.tubo((.42, -.1, .1), (.03, 1.25, 0), .05, 6, 'madera', '#5d452e'); p.tubo((-.3, -.1, .34), (-.02, 1.2, .02), .05, 6, 'madera', '#5d452e')
    for y in (1.12, 1.22, 1.95): p.cil(0, y, 0, .115, .115, .07, 8, 'paja', SOGA)
    cesta(p, 2.02, .10, .24, .34, 7); fuego(p, 0, 2.24, 0, .78); p.luz(0, 2.7, 0, '#ff8c3c', 2.6, 12); p.choque(0, 0, .4, .4, 0, 2.4)
@pieza('kagaribi')
def _(p):                                                             # jaula colgada de un trípode, como en las fiestas de río
    for k in range(3): a = k * 2.0944 + .5; p.tubo((math.sin(a) * .74, -.05, math.cos(a) * .74), (-math.sin(a) * .16, 2.05, -math.cos(a) * .16), .05, 6, 'liso', HIERRO)
    p.cil(0, 1.52, 0, .13, .13, .14, 8, 'paja', SOGA); lazo(p, [(math.sin(j / 12 * 6.2832) * .52, .62, math.cos(j / 12 * 6.2832) * .52) for j in range(13)], .03, 'liso', HIERRO, 4)
    cesta(p, 1.72, .20, .46, .52, 11); fuego(p, 0, 2.05, 0, .98); p.luz(0, 2.7, 0, '#ff8636', 3.4, 15); p.choque(0, 0, 1.2, 1.2, 0, 2.4)
@pieza('brasero')
def _(p):                                                             # pebetero de bronce sobre un loto de piedra
    torno(p, [(.92, -.3), (.92, .16), (.80, .24), (.62, .30), (.40, .46), (.34, .80), (.42, .96), (.66, 1.06), (.66, 1.12), (.3, 1.12)], 8, 'piedra', '#a5a296', False)
    for k in range(8): a = k / 8 * 6.2832; bulto(p, math.sin(a) * .56, .33, math.cos(a) * .56, .22, .15, .13, 'piedra', '#b4b1a4', 6, 4, giro=a, cabecea=-.5)
    torno(p, [(.34, 1.10), (.62, 1.22), (.80, 1.42), (.84, 1.60)], 14, 'liso', '#6d4a22'); p.cil(0, 1.58, 0, .90, .90, .10, 14, 'liso', ORO_); p.cil(0, 1.60, 0, .77, .77, .085, 14, 'liso', '#2a1a14'); p.cil(0, 1.64, 0, .66, .5, .07, 10, 'luz', BRASA)
    for k in range(4): a = k / 4 * 6.2832 + .785; p.cil(math.sin(a) * .80, 1.34, math.cos(a) * .80, .11, .11, .09, 7, 'liso', ORO_); lazo(p, [(math.sin(a) * (.86 + .10 * math.sin(j / 6 * 3.14)), 1.40 - .26 * math.sin(j / 6 * 3.14) , math.cos(a) * (.86 + .10 * math.sin(j / 6 * 3.14))) for j in range(7)], .02, 'liso', ORO_, 4)
    for k in range(6): a = k * 1.047; p.tubo((math.sin(a) * .6, 1.62, math.cos(a) * .6), (-math.sin(a) * .12, 1.98, -math.cos(a) * .12), .07, 5, 'madera', '#3b271c', .045)
    fuego(p, 0, 1.68, 0, 1.12); p.luz(0, 2.6, 0, '#ff8434', 4.4, 17); p.choque(0, 0, 1.7, 1.7, 0, 2)
@pieza('hoguera')
def _(p):
    for k in range(9): a = k / 9 * 6.2832; bulto(p, math.sin(a) * .62, .05, math.cos(a) * .62, .20, .15, .15, 'roca', '#8b8880', 7, 4, giro=a)
    p.cil(0, -.1, 0, .52, .46, .14, 9, 'liso', '#241a16'); p.cil(0, .05, 0, .36, .2, .04, 8, 'luz', BRASA)
    for k in range(6): a = k * 1.047 + .2; p.tubo((math.sin(a) * .46, .03, math.cos(a) * .46), (-math.sin(a) * .06, .56, -math.cos(a) * .06), .06, 5, 'madera', '#3b271c', .035)
    fuego(p, 0, .12, 0, 1.15); p.luz(0, 1.0, 0, '#ff8636', 3.2, 13); p.choque(0, 0, 1.2, 1.2, 0, .6)
@pieza('kitsunebi')
def _(p):                                                             # fuego de zorro: una llama pálida sobre un cuenco votivo
    torno(p, [(.26, -.2), (.26, .10), (.12, .18), (.10, .62), (.24, .72), (.27, .80), (.2, .80)], 8, 'piedra', '#b7b8bd', False); p.cil(0, .80, 0, .17, .1, .03, 8, 'luz', '#c9b4ff'); fuego(p, 0, .84, 0, .7, 1); p.luz(0, 1.3, 0, '#a48cff', 1.3, 9); p.choque(0, 0, .5, .5, 0, 1)


# --- faroles
def farol_piedra(p):
    """linterna de santuario: loto, caña con anillos, cámara con celosía y tejadillo de puntas vueltas"""
    G, C = '#8f918a', '#a3a499'; torno(p, [(.50, -.2), (.50, .14), (.44, .19)], 6, 'piedra', G, False); torno(p, [(.44, .19), (.36, .30), (.20, .36)], 12, 'piedra', C)
    torno(p, [(.155, .34), (.145, .66), (.19, .69), (.19, .77), (.145, .80), (.135, 1.10)], 10, 'piedra', C); torno(p, [(.14, 1.08), (.26, 1.16), (.40, 1.22), (.42, 1.31), (.30, 1.31)], 6, 'piedra', G, False)
    p.cil(0, 1.31, 0, .20, .20, .37, 6, 'luz', PAPEL, False, suave=False, ao=(1, 1))
    for k in range(6):
        a = k * math.pi / 3; p.caja(math.sin(a) * .245, 1.30, math.cos(a) * .245, .075, .39, .075, 'piedra', C, giro=a); b = a + math.pi / 6
        for y in (1.42, 1.54): p.caja(math.sin(b) * .205, y, math.cos(b) * .205, .19, .025, .03, 'piedra', G, giro=b)
        p.caja(math.sin(b) * .205, 1.31, math.cos(b) * .205, .025, .37, .03, 'piedra', G, giro=b)
    torno(p, [(.34, 1.66), (.62, 1.70), (.60, 1.76), (.40, 1.86), (.20, 1.98), (.12, 2.02)], 6, 'piedra', '#868a80', False)
    for k in range(6): a = k * math.pi / 3; q = [(.44, 1.84), (.60, 1.77), (.69, 1.81), (.70, 1.89), (.64, 1.92)]; [p.tubo((math.sin(a) * r0, y0, math.cos(a) * r0), (math.sin(a) * r1, y1, math.cos(a) * r1), .045, 5, 'piedra', '#868a80', .035) for (r0, y0), (r1, y1) in zip(q, q[1:])]
    torno(p, [(.13, 2.00), (.17, 2.05), (.09, 2.10), (.15, 2.18), (.12, 2.28), (.01, 2.40)], 8, 'piedra', C); p.choque(0, 0, .7, .7, 0, 2); p.luz(0, 1.5, 0, '#ffaa58', 1.9, 9)
def chochin(p, x, y, z, r, h, color='#ffd9a4', banda=LACRE):
    """farol de papel con varillas; cuelga de (x, y, z)"""
    n = 7; perfil = [(r * (.55 + .45 * math.sin(math.pi * (.12 + .76 * k / n)) ** .7), y - h + h * k / n) for k in range(n + 1)]
    for k, ((r0, y0), (r1, y1)) in enumerate(zip(perfil, perfil[1:])): m = (y0 + y1) / 2; b = max(r0, r1) * 1.05; c = banda if k in (0, n - 1) else color; p.cil(x, y0, z, r0, b, m - y0, 12, 'luz', c, False); p.cil(x, m, z, b, r1, y1 - m, 12, 'luz', c, False)
    for a, b, q in ((y, y + .09, perfil[-1][0]), (y - h - .08, y - h, perfil[0][0])): p.cil(x, a, z, q * 1.05, q * 1.05, b - a, 10, 'liso', '#26201d')
    p.tubo((x, y - h - .08, z), (x, y - h - .42, z), .035, 5, 'paja', LACRE, .06)
@pieza('farol_colgante')
def _(p):                                                             # poste de laca con brazo y farol de papel
    p.caja(0, -.2, 0, .46, .42, .46, 'piedra', '#8f918a', bisel=.06); p.cil(0, .2, 0, .085, .075, 3.0, 8, 'madera', LACRE); p.cil(0, .22, 0, .12, .12, .3, 8, 'liso', '#26201d'); p.viga((-.25, 2.92, 0), (1.0, 2.92, 0), .09, .11, 'madera', LACRE); p.viga((.05, 2.35, 0), (.55, 2.9, 0), .06, .07, 'madera', LACRE)
    for s in (-1, 1): p.cara([(-.42, 3.16, s * .02), (1.14, 3.16, s * .02), (1.14, 3.0, s * .34), (-.42, 3.0, s * .34)][::s], 'teja', '#3a464c'); p.cara([(-.42, 3.15, s * .02), (1.14, 3.15, s * .02), (1.14, 2.99, s * .34), (-.42, 2.99, s * .34)][::-s], 'madera', '#4a3526', .5)
    p.tubo((.78, 2.9, 0), (.78, 2.62, 0), .02, 4, 'liso', '#26201d'); chochin(p, .78, 2.60, 0, .27, .66); p.luz(.78, 2.2, 0, '#ffb060', 2.2, 11); p.choque(0, 0, .5, .5, 0, 3)
farol_piedra(Pieza('farol_piedra'))

for n in ('gradas_1', 'gradas_2', 'buda_gigante'):                    # los cuencos que ya había, ahora con fuego de verdad
    p = PIEZAS[n]; p.i.pop('luz', None); [fuego(p, l[0], l[1] - (.35 if n != 'buda_gigante' else 1.0), l[2] - (0 if n != 'buda_gigante' else .4), 1.0 if n != 'buda_gigante' else 1.9) for l in p.luces]


# --- árboles: la copa son bolas de penachos que miran hacia fuera, cada una con su luz y su sombra
class Copa(Arbol):
    def penacho(self, p, m, k, tono, c, radios, hoja=None, color=None, cae=.20):
        """Lámina en tejado, tangente a la copa, con las hojas hacia arriba."""
        hoja = hoja or self.hoja; r = self.azar; q = int(r.integers(4)); cel = HOJAS.index(hoja); u0, v0 = (cel % 4) / 4 + (q % 2) / 8, (cel // 4) / 3 + (q // 2) / 6; m = m / np.linalg.norm(m); w = np.array([0, 1., 0]) - m * m[1]; w = w if np.linalg.norm(w) > .2 else np.array([math.sin(r.random() * 6.3), 0, math.cos(r.random() * 6.3)]); w = w - m * (w @ m); w /= np.linalg.norm(w); g = (r.random() - .5) * 1.5; o = np.cross(w, m); w, o = w * math.cos(g) + o * math.sin(g), o * math.cos(g) - w * math.sin(g)
        col = np.array(lineal(color) if isinstance(color, str) else color if color is not None else (.5, .5, .5)) * tono; P = {}
        for i in (-1, 0, 1):
            for j in (-1, 1):
                x = np.asarray(p) + (o * i + w * j) * k + m * (k * cae * (1 if i == 0 else -.6)); d = (x - c) / radios; t = (x - self.centro) / self.copa; n = d / (np.linalg.norm(d) + 1e-6) + t / (np.linalg.norm(t) + 1e-6) * .45 + [0, .30, 0]; P[i, j] = (x, n / np.linalg.norm(n), float(np.clip(.30 + .70 * suave(-.75, .55, d[1]) * (.55 + .45 * min(1, np.linalg.norm(d))), 0, 1)), (u0 + (i + 1) / 16, v0 + (1 - j) / 12))
        for i, i1 in (((-1, 1),) if self.ligero else ((-1, 0), (0, 1))): f = [P[i, -1], P[i1, -1], P[i1, 1], P[i, 1]]; self.cara([x[0] for x in f], 'h_' + hoja, tuple(col), [x[2] for x in f], [x[3] for x in f], [x[1] for x in f])

    def nube(self, c, radios, n, largo, sube=(0, .9), cae=.7, tonos=(.8, 1.15), color=None, hoja=None):
        r = self.azar; c, radios = np.array(c, float), np.array(radios, float); n = max(5, int(n * (.5 if self.ligero else 1.15))); k = largo * (.86 if self.ligero else .60)
        for q in range(n):
            y = 1 - 1.62 * (q + .5) / n; a = q * ORO + r.random() * .6; w = math.sqrt(max(0, 1 - y * y)); d = np.array([math.sin(a) * w, y, math.cos(a) * w]); m = d / radios * radios.mean() + r.normal(size=3) * .30; self.penacho(c + d * radios * (.66 + .30 * r.random()), m, k * (.78 + .44 * r.random()), tonos[0] + (tonos[1] - tonos[0]) * (r.random() * .45 + .30 + .25 * y), c, radios, hoja, color)


def siembra(nombre, hoja, corteza, crece, variantes=2):
    for v in range(1, variantes + 1):
        for ligero in (False, True):
            n = f'{nombre}_{v}' + ('_l' if ligero else ''); PIEZAS.pop(n, None); a = Copa(f'{nombre}_{v}', hoja, corteza, ligero); crece(a, a.azar, v)
            if a.tronco: a.choque(0, 0, a.tronco * 1.7, a.tronco * 1.7, 0, 5)
def conifera(alto, ancho, pisos, tronco, abajo, por_piso=9, cae=.62, curva=.8):
    """faldones de ramas que se solapan, más cerrados hacia la punta"""
    def f(a, r, v):
        H = alto + alto * .16 * (v - 1); a.tronco = tronco; a.centro = np.array([0, H * .5, 0]); a.copa = np.array([ancho, H * .5, ancho]); a.rama((0, -.4, 0), (.25, H, .1), tronco * 1.08, .05, .01, 6, 9)
        for k in range(6): g = k * 1.047 + v; a.rama((math.sin(g) * tronco * .5, tronco * 1.4, math.cos(g) * tronco * .5), (math.sin(g) * tronco * 2.5, -.25, math.cos(g) * tronco * 2.5), tronco * .5, .05, .06, 2, 5)
        n = pisos if not a.ligero else max(6, int(pisos * .62))
        for j in range(n):
            t = abajo + (.97 - abajo) * (j / (n - 1)) ** (.74 if a.ligero else 1); w = ancho * (1 - t) ** curva * 1.12 + (.62 if a.ligero else .42); m = max(4, round(por_piso * (.55 + .45 * (1 - t)))) if not a.ligero else 5; y = H * t + w * .34
            for q in range(m): g = j * 1.13 + q / m * 6.2832 + r.normal() * .10; l = w * (.86 + .26 * r.random()); a.ramillete((math.sin(g) * .10, y, math.cos(g) * .10), g, .02 - .30 * (1 - t), l, l * (1.16 if a.ligero else .92), cae, (r.random() - .5) * .35, .70 + .38 * t + .16 * r.random())
        for q in range(3): a.ramillete((.25, H - .9, .1), q * 2.09, 1.32, 1.3, .8, .15)
    return f


mundo_flora.ORO = ORO
siembra('haya', 'haya', '#6a5c50', ancha(10.5, 4.6, 132, 1.75, .6)); siembra('arce', 'arce', '#5a463c', ancha(6.6, 3.7, 112, 1.42, .35, tronco=.26)); siembra('ginkgo', 'ginkgo', '#6a5a4a', ancha(12, 3.2, 118, 1.60, .8, nudos=7)); siembra('cerezo', 'flor', '#54403c', ancha(6.7, 4.1, 128, 1.46, .35, tronco=.30))
siembra('pino', 'pino', '#66503f', pino); siembra('cedro', 'cedro', '#6a4e3f', conifera(15, 3.1, 19, .42, .16)); siembra('abeto', 'abeto', '#584a40', conifera(10.5, 3.5, 15, .30, .07, 10, .5, .92))
def viejo(a, r, v):                                                   # cedro de 34 m: ramas en repisa y faldones cerrados arriba
    H = 31 + 3 * v; a.tronco = 1.5; a.centro = np.array([0, H * .66, 0]); a.copa = np.array([6.5, H * .36, 6.5]); a.rama((0, -.6, 0), (.8, H, .4), 1.75, .16, .015, 8, 14)
    for k in range(9): g = k * .698 + v; a.rama((math.sin(g) * .9, 2.6 + r.random(), math.cos(g) * .9), (math.sin(g) * 3.7, -.6, math.cos(g) * 3.7), .75, .16, .10, 3, 7)
    n = 30 if not a.ligero else 17
    for f in range(n):
        t = .34 + .64 * f / (n - 1); y = H * t; w = 6.6 * (1 - t) ** .60 + .9; m = (9 if t < .75 else 6) if not a.ligero else 5
        for q in range(m):
            g = f * 1.1 + q / m * 6.283 + r.random() * .35; l = w * (.78 + .40 * r.random()); p0 = (math.sin(g) * .5, y, math.cos(g) * .5)
            if f % 3 == 0 and not a.ligero: a.rama(p0, (math.sin(g) * l * .7, y - l * .10, math.cos(g) * l * .7), .16, .04, .05, 2, 4)
            a.ramillete(p0, g, .12 - .30 * (1 - t), l, l * (1.2 if a.ligero else .95), .8, (r.random() - .5) * .5, .72 + .36 * t + .16 * r.random())
siembra('viejo', 'cedro', '#7a5c4a', viejo); siembra('milenario', 'flor', '#54423e', cerezo_viejo, 1); siembra('madre', 'haya', '#6b5d4c', madre, 1); siembra('glicina', 'haya', '#66544a', glicina, 1)


# --- arbustos y flores
def arbusto(nombre, hoja, crece):
    for ligero in (False, True): PIEZAS.pop(nombre + ('_l' if ligero else ''), None); a = Copa(nombre, hoja, '#5a463a', ligero); a.tronco = 0; a.centro = np.array([0, .1, 0]); a.copa = np.array([.9, .8, .9]); crece(a, a.azar)
def briznas(a, n, largo, ancho_, sube, color, hoja='sauce'):
    for k in range(n if not a.ligero else max(3, n // 2)): g = k * ORO; a.ramillete((math.sin(g) * .12, -.05, math.cos(g) * .12), g, sube, largo * (.8 + .4 * a.azar.random()), ancho_, .9, 0, .85 + .3 * a.azar.random(), hoja, color)
V1, V2 = (.36, .44, .30), (.42, .50, .30)
arbusto('mata', 'hoja', lambda a, r: (a.nube((0, .36, 0), (.66, .46, .60), 13, .66, color=V1), a.nube((.52, .22, .20), (.38, .30, .38), 6, .5, color=V2), briznas(a, 4, .8, .5, .7, V2)))
arbusto('azalea', 'hoja', lambda a, r: (a.nube((0, .40, 0), (.74, .50, .70), 14, .66, color=(.32, .42, .30)), a.nube((0, .47, 0), (.80, .52, .76), 11, .52, color=(.86, .24, .46), hoja='flor', tonos=(.85, 1.2)), a.nube((-.56, .24, .30), (.36, .30, .36), 6, .44, color=(.95, .42, .58), hoja='flor')))
def hortensia(a, r):
    a.nube((0, .36, 0), (.76, .44, .72), 14, .68, color=(.34, .50, .30))
    for k in range(9 if not a.ligero else 5): g = k * ORO; d = .62 * math.sqrt((k + .4) / 9); c = np.array([math.sin(g) * d, .62 - d * .34 + .08 * r.random(), math.cos(g) * d]); a.nube(c, (.21, .18, .21), 4, .36, color=[(.34, .40, .98), (.60, .36, .92), (.46, .62, 1.0), (.86, .44, .84)][int(r.integers(4))], hoja='flor', tonos=(.85, 1.15))
arbusto('hortensia', 'hoja', hortensia)
def susuki(a, r):
    briznas(a, 9, 1.35, .62, 1.05, (.60, .52, .30))
    for k in range(11 if not a.ligero else 5): g = k * ORO; d = .16 + .12 * r.random(); a.ramillete((math.sin(g) * d, .60, math.cos(g) * d), g, 1.24 + .16 * r.random(), 1.0 + .45 * r.random(), .17 if not a.ligero else .22, 1.15, 0, .80 + .2 * r.random(), 'glicina', (.74, 1.0, .42))      # la lámina de glicina, llevada a crema
arbusto('susuki', 'sauce', susuki)
arbusto('zarza', 'haya', lambda a, r: (a.nube((0, .55, 0), (.95, .66, .85), 15, .86, color=(.40, .44, .40)), a.nube((-.7, .32, .3), (.5, .4, .5), 7, .66, color=(.44, .48, .40))))
arbusto('brezo', 'hoja', lambda a, r: (a.nube((0, .20, 0), (.66, .26, .60), 11, .50, color=(.30, .40, .28)), a.nube((0, .30, 0), (.66, .30, .60), 13, .36, color=(.58, .36, .78), hoja='flor', tonos=(.75, 1.25)), a.nube((.52, .18, -.22), (.34, .20, .34), 6, .32, color=(.80, .46, .74), hoja='flor')))      # mata baja de espigas menudas
def corro(nombre, color, alto, n, talla):                             # flores altas sobre su mata
    def f(a, r):
        briznas(a, 6, alto * .95, alto * .55, 1.0, (.34, .46, .26), 'sauce')
        for k in range(n if not a.ligero else n // 2): g = k * ORO; d = .46 * math.sqrt((k + .5) / n); c = np.array([math.sin(g) * d, alto * (.80 + .3 * r.random()) - d * .3, math.cos(g) * d]); m = np.array([math.sin(g) * .5, 1, math.cos(g) * .5]); a.penacho(c, m, talla * (.8 + .4 * r.random()), .9 + .3 * r.random(), c - [0, .2, 0], np.array([.3, .3, .3]), 'flor', color, .35)
    arbusto(nombre, 'flor', f)
corro('lirio', (.95, .13, .10), .72, 7, .27); corro('campanilla', (.40, .48, .98), .58, 8, .22); corro('margarita', (1.0, .93, .66), .54, 8, .21)


# --- cantos rodados que bordean los caminos
def canto(nombre, sem, n):
    p = Pieza(nombre, 'roca', sombra=False); r = np.random.default_rng(sem)
    for k in range(n): x, z, a = (k - (n - 1) / 2) * .62 + r.normal() * .08, r.normal() * .13, .20 + .17 * r.random(); bulto(p, x, a * .12, z, a * 1.15, a * (.62 + .25 * r.random()), a * .9, 'piedra', ['#b3afa2', '#9d9b91', '#c0b9a8', '#94978f'][int(r.integers(4))], 8, 4, -.45, r.random() * 3, (r.random() - .5) * .5, .5)
canto('canto_1', 3, 4); canto('canto_2', 7, 3); canto('canto_3', 11, 2)


# --- cuerdas, papeles y letras en los monumentos
def torii_senda(p):
    """el arco de los mil: zócalo de piedra, zuncho negro, cuñas, dintel curvo y la dedicatoria escrita en las columnas"""
    r = p.azar; N = '#26221f'
    for x in (-3.6, 3.6):
        torno(p, [(.62, -.4), (.62, .16), (.52, .26), (.3, .26)], 10, 'piedra', '#9c9a90', x=x); p.cil(x, .2, 0, .36, .345, .72, 12, 'liso', N); p.cil(x, .92, 0, .355, .355, .06, 12, 'liso', ORO_); p.cil(x, .98, 0, .305, .265, 5.1, 12, 'liso', LACRE, False, choca=True); p.cil(x, 5.96, 0, .40, .44, .14, 12, 'liso', N)
        for q in range(7):                                            # trazos a pincel, de arriba abajo
            y = 4.35 - q * .44
            for a, b, w, h in ((-.10, .13, .24, .045), (-.02, .02, .05, .30), (-.11, -.06, .20, .04), (.07, -.10, .045, .20), (-.08, .03, .045, .16))[:3 + int(r.integers(3))]: p.caja(x + a, y + b, .297 - .004 * (4.35 - y) * -1, w, h, .02, 'liso', '#1d1a19', 'dlrub')
    p.caja(0, 4.72, 0, 8.7, .38, .30, 'liso', LACRE)
    for x in (-3.6, 3.6): p.caja(x - .42, 5.10, 0, .30, .12, .36, 'liso', N); p.caja(x + .42, 5.10, 0, .30, .12, .36, 'liso', N)
    p.caja(0, 5.08, 0, .74, 1.12, .24, 'liso', N); p.caja(0, 5.14, .13, .60, 1.0, .03, 'liso', ORO_); p.caja(0, 5.20, .15, .46, .88, .03, 'madera', '#2b3f47')
    for s in (-1, 1):
        P = [(0, 6.28), (s * 2.0, 6.30), (s * 3.9, 6.42), (s * 5.3, 6.72)]
        for a, b in zip(P, P[1:]): p.viga((a[0], a[1], 0), (b[0], b[1], 0), .44, .34, 'liso', LACRE); p.viga((a[0], a[1] + .26, 0), (b[0] * 1.015, b[1] + .27, 0), .70, .20, 'liso', N)
        p.caja(s * 5.36, 6.56, 0, .06, .36, .46, 'liso', ORO_)
torii_senda(Pieza('torii_senda'))
if 'torii_grande' in PIEZAS:
    p = PIEZAS['torii_grande']; v = np.vstack(p.v); W, H = float(np.abs(v[:, 0]).max()), float(v[:, 1].max()); x0 = W * .62; y0 = H * .70; q = [(-x0 + 2 * x0 * t, y0 - W * .13 * math.sin(math.pi * t), .30) for t in np.linspace(0, 1, 17)]
    for a, b, t in zip(q, q[1:], np.linspace(0, 1, 16)): p.tubo(a, b, .10 + .17 * math.sin(math.pi * t), 8, 'paja', SOGA)
    for k in (3, 6, 10, 13): rayo(p, q[k][0], q[k][1] - .2, .42, .46)
    for k in (4, 8, 12): p.tubo(q[k], (q[k][0], q[k][1] - 1.0, .3), .06, 5, 'paja', '#e8d5a4', .16)
cine('monolito', 5.6, .20, 7, .62); cine('jizo_1', .62, .035, 0) if False else None
p = PIEZAS['nio']; lazo(p, [(-4.0 + 8.0 * t, 1.55 - .5 * abs(math.sin(math.pi * t * 3)), 4.62) for t in np.linspace(0, 1, 19)], .13); [rayo(p, x, 1.45, 4.74, .5) for x in (-2.67, 0, 2.67)]
for x in (-4.1, 4.1): p.caja(x, 1.05, 4.15, .5, .5, .5, 'liso', ORO_, bisel=.08)
p = PIEZAS['descanso']; lazo(p, [(-.95 + 1.9 * t, 2.62 - .16 * math.sin(math.pi * t), .92) for t in np.linspace(0, 1, 9)], .07); [rayo(p, x, 2.5, .98, .17) for x in (-.5, 0, .5)]; torno(p, [(.20, .4), (.14, .48), (.24, .62), (.27, .72), (.2, .72)], 9, 'liso', '#6d4a22', x=0, z=1.05); fuego(p, 0, .70, 1.05, .42)
