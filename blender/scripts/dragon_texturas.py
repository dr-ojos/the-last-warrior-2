"""Texturas de La Senda del Dragón, pintadas con numpy: el kit pasado por pincel, y hojas, flores y suelos dibujados a mano alzada.
Mismo orden de capas que el mundo abierto: 16 del kit, roca, corteza, 11 de hojas y 8 suelos. Sin recursos de fuera."""
import math
import numpy as np
from mundo_base import suave, mezcla
from mundo_texturas import CAPAS, T, U, V, capa, celdas, empaca, filas, niebla
HOJAS = ['cedro', 'abeto', 'haya', 'arce', 'sauce', 'ginkgo', 'helecho', 'hoja', 'flor', 'pino', 'glicina']
TONO = {'cesped': (.48, .48, .46), 'hojarasca': (.49, .42, .33), 'roca': (.475, .47, .465), 'tierra': (.60, .525, .43), 'arena': (.855, .785, .655), 'nieve': (.86, .89, .94), 'petalos': (.88, .77, .80), 'losa': (.535, .545, .50)}   # tono medio de cada suelo, contando su sombra
ALTO = {}   # suelos casi lisos: su altura pesa menos al mezclarse
SENDA = False   # dragon.py lo enciende: tierra, piedra tallada y penachos repintados solo para la senda; la capital conserva los suyos
SUELOS = ['cesped', 'hojarasca', 'roca', 'tierra', 'arena', 'nieve', 'petalos', 'losa']


def oleo(a, r=4):
    """Kuwahara: cada punto toma la media del cuadrante más liso. Deja manchas planas con borde, como un pincel."""
    h, w = a.shape[:2]; p = np.pad(a, ((2 * r + 1, 2 * r), (2 * r + 1, 2 * r), (0, 0)), 'wrap'); g = p[..., :3].mean(2); n = (r + 1) ** 2
    def suma(x): c = np.cumsum(np.cumsum(x, 0), 1); return c[r + 1:, r + 1:] - c[:-r - 1, r + 1:] - c[r + 1:, :-r - 1] + c[:-r - 1, :-r - 1]
    m, m1, m2 = suma(p) / n, suma(g) / n, suma(g * g) / n; var = m2 - m1 * m1; mejor = np.full((h, w), 1e9); s = np.zeros(a.shape)
    for dy in (0, r):
        for dx in (0, r): y, x = dy + r, dx + r; v = var[y:y + h, x:x + w]; q = v < mejor; mejor = np.where(q, v, mejor); s[q] = m[y:y + h, x:x + w][q]
    return s


def pinceladas(n, semilla, largo, ancho, tuerce=.5, giro=0.):
    """Campo de pinceladas que casa por los bordes: valor propio de cada una y su sombreado."""
    r = np.random.default_rng(semilla); val = np.full((T, T), .5); luz = np.zeros((T, T))
    for _ in range(n):
        x, y, g, v = r.random() * T, r.random() * T, giro + r.normal() * tuerce, r.random(); l, w = largo * (.6 + .8 * r.random()), ancho * (.6 + .8 * r.random()); q = int(l + w) + 2; ii = np.arange(int(x) - q, int(x) + q); jj = np.arange(int(y) - q, int(y) + q); dx, dy = np.meshgrid(ii - x, jj - y)
        a, b = dx * math.sin(g) + dy * math.cos(g), dx * math.cos(g) - dy * math.sin(g); t = np.clip(a / l * .5 + .5, 0, 1); m = np.abs(b) < w * np.sin(np.pi * np.clip(t, .02, .98)) ** .6 * (np.abs(a) < l); jm, im = np.meshgrid(jj % T, ii % T, indexing='ij'); val[jm[m], im[m]] = v; luz[jm[m], im[m]] = (b / w)[m]
    return val, luz


def matas(n, semilla, largo, ancho, tuerce, giro):
    """Briznas de atrás adelante: valor propio, 0 en la raíz y 1 en la punta, y su altura para el relieve."""
    r = np.random.default_rng(semilla); val, sube, alto = np.full((T, T), .4), np.zeros((T, T)), np.zeros((T, T))
    for k in range(n):
        x, y, g, v = r.random() * T, r.random() * T, giro + r.normal() * tuerce, r.random(); l, w = largo * (.6 + .8 * r.random()), ancho * (.7 + .6 * r.random()); q = int(l) + 3; ii, jj = np.arange(int(x) - q, int(x) + q), np.arange(int(y) - q, int(y) + q); dx, dy = np.meshgrid(ii - x, jj - y)
        a = dx * math.sin(g) - dy * math.cos(g); s = np.clip(a / l, 0, 1); b = dx * math.cos(g) + dy * math.sin(g) - s * s * l * .25 * (v - .5); m = (a > 0) & (a < l) & (np.abs(b) < w * (1 - s) ** .7); jm, im = np.meshgrid(jj % T, ii % T, indexing='ij'); val[jm[m], im[m]] = v; sube[jm[m], im[m]] = s[m]; alto[jm[m], im[m]] = .3 + .7 * s[m] * (.5 + .5 * k / n)
    return val, sube, alto


def cantos(n, semilla, junta=.03, bisel=.13, aparta=.85, u=U, v=V):
    """Piedras sueltas: máscara, bisel redondeado, identidad y luz que da por arriba a la izquierda."""
    d, i = celdas(n, semilla, None, aparta, u, v); m = suave(junta, junta + .03, d); h = suave(junta, junta + bisel, d); gx, gy = np.roll(h, -2, 1) - np.roll(h, 2, 1), np.roll(h, -2, 0) - np.roll(h, 2, 0)
    return m, h, i, np.clip((gx + gy) * 2.4, -1, 1)


def planos_(n, semilla, u=U, v=V, m=None):
    """Roca tallada por planos: cada cara se inclina hacia un lado y se aclara en su canto alto."""
    d, i = celdas(n, semilla, m, .9, u, v); a = i * 6.283 * 7; fase = np.cos(a) * u * n + np.sin(a) * v * n; return d, i, .5 + .5 * np.sin(fase * 1.7 + i * 40)


def guijarros(c, alt, n, semilla, chico, grande, claro=.56, vivo=.16, mancha=None):
    """Piedras medio enterradas, una a una: contorno irregular, cara de luz y cara de sombra con el canto limpio, y su sombra en la tierra."""
    r = np.random.default_rng(semilla)
    for _ in range(n):
        x, y, g, v, w_ = r.random() * T, r.random() * T, r.random() * 6.283, r.random(), r.random(); a = chico + (grande - chico) * r.random() ** 2.4; b = a * (.62 + .3 * r.random()); o1, o2 = r.random() * 6.3, r.random() * 6.3
        if mancha is not None and mancha[int(y), int(x)] < r.random(): continue
        q = int(a * 1.5) + 5; ii, jj = np.arange(int(x) - q, int(x) + q), np.arange(int(y) - q, int(y) + q); dx, dy = np.meshgrid(ii - x, jj - y); jm, im = np.meshgrid(jj % T, ii % T, indexing='ij')
        def dentro(dx, dy): u, w = dx * math.cos(g) + dy * math.sin(g), dy * math.cos(g) - dx * math.sin(g); an = np.arctan2(w / b, u / a); return np.hypot(u / a, w / b) / (1 + .10 * np.cos(an * 3 + o1) + .07 * np.cos(an * 5 + o2))
        s_ = np.clip(1.15 - dentro(dx - a * .16 - 1, dy - a * .20 - 1), 0, 1) * 3; s_ = np.clip(s_, 0, 1) * .46; c[jm, im] *= (1 - s_)[..., None]; d = dentro(dx, dy); m = d < 1; k = np.clip((1 - d) * a / 1.6, 0, 1)
        luz = -(dx + dy * 1.15) / a * .72 + (v - .5) * .3; tono = claro + vivo * (v - .5) + np.where(luz > .30, .115, 0) + np.where(luz > .72, .05, 0) - np.where(luz < -.42, .13, 0) - .10 * (d > .86) * (luz < .2); col = np.stack([tono * (1.05 + .05 * (w_ - .5)), tono * .985, tono * (.90 + .16 * (w_ - .3))], -1)
        jj_, ii_ = jm[m], im[m]; c[jj_, ii_] = c[jj_, ii_] * (1 - k[m])[..., None] + col[m] * k[m][..., None]; alt[jj_, ii_] = np.maximum(alt[jj_, ii_], .55 + .75 * np.sqrt(np.clip(1 - d[m] ** 2, 0, 1)) * min(1, a / 16))
    return c, alt


LUZ_COPA = (lambda s: np.stack([.74 + .42 * s, .80 + .34 * s, .92 + .10 * s], -1))(suave(.95, .10, np.broadcast_to((np.arange(256)[:, None] + .5) / 256, (256, 256)) + (niebla(5, 301, 3)[::2, ::2] - .5) * .5))   # tres cuartos de luz arriba, sombra fría abajo
# --- ramilletes: láminas de 256 px con el tallo abajo, en el centro
def hojitas(c, alt, n, semilla, largo, ancho, tonos, alza=.5, sombra=.74, racimo=1, donde=None):
    """hojas sueltas, tréboles o ramitas con su sombra; `racimo` las junta en abanico y `donde` dice en qué manchas caen"""
    r = np.random.default_rng(semilla); tonos = np.array(tonos)
    for q in range(n):
        x, y, g0, v = r.random() * T, r.random() * T, r.random() * 6.283, r.random(); tono = tonos[int(r.integers(len(tonos)))] * (.82 + .36 * v)
        if donde is not None and r.random() > donde[int(y) % T, int(x) % T]: continue
        for j in range(racimo):
            g = g0 + j * 6.283 / max(1, racimo) + r.normal() * .15; l, w = r.uniform(*largo), r.uniform(*ancho); d = l * 1.05 if racimo > 1 else 0; u, z = x + math.cos(g) * d, y + math.sin(g) * d; m_ = int(max(l, w) + 5); ii, jj = np.arange(int(u) - m_, int(u) + m_), np.arange(int(z) - m_, int(z) + m_); dx, dy = np.meshgrid(ii - u, jj - z); a, b = dx * math.cos(g) + dy * math.sin(g), dy * math.cos(g) - dx * math.sin(g); jm, im = np.meshgrid(jj % T, ii % T, indexing='ij')
            f = lambda a, b: 1 - (a / l) ** 2 - (b / w) ** 2; m, s = f(a, b) > 0, f(a - 1.6, b - 2.2) > 0; c[jm[s], im[s]] *= sombra; luz = np.where(b < 0, 1.10, .92) * np.where(np.abs(b) < .7, .90, 1) * (1 + .10 * np.clip(a / l, -1, 1)); c[jm[m], im[m]] = (luz[..., None] * tono)[m]; alt[jm[m], im[m]] = alza + .15 * v


def ramo(tipo, semilla):
    K = 2; L = 256 * K; r = np.random.default_rng(semilla); c = np.zeros((L, L, 4)); prof = np.zeros((L, L))
    def hoja(x, y, g, l, w, col, forma='hoja', p=1.0):
        """una hoja plana de dos tonos; x, y en 0-1 con el tallo abajo; g = 0 hacia arriba"""
        x, y, l, w = x * L, (1 - y) * L, l * L, w * L; q = int(max(l, w) + 3); i0, i1, j0, j1 = max(0, int(x) - q), min(L, int(x) + q), max(0, int(y) - q), min(L, int(y) + q)
        if i1 <= i0 or j1 <= j0: return
        dx, dy = np.meshgrid(np.arange(i0, i1) + .5 - x, np.arange(j0, j1) + .5 - y); a, b = dx * math.sin(g) - dy * math.cos(g), dx * math.cos(g) + dy * math.sin(g); t = a / l; n = b / w
        if forma == 'hoja': m = (t > 0) & (t < 1) & (np.abs(n) < np.sin(np.pi * np.clip(t, 0, 1) ** .8) ** .9)
        elif forma == 'aguja': m = (t > 0) & (t < 1) & (np.abs(n) < 1 - t * .7)
        elif forma == 'petalo': m = (t > 0) & (t < 1) & (np.abs(n) < np.sin(np.pi * np.clip(t, 0, 1) ** 1.5 * .93) ** .75) & (t < .93 + .12 * np.abs(n))
        elif forma == 'abanico': an, ra = np.arctan2(b, a), np.hypot(a, b) / l; m = (np.abs(an) < .95) & (ra < 1 - .10 * np.abs(np.sin(an * 9)) - .22 * (np.abs(an) < .06)); t = ra; n = an
        elif forma == 'estrella': an, ra = np.arctan2(b, a), np.hypot(a, b) / l; k = np.abs((an / .78 + .5) % 1 - .5) * 2; m = (np.abs(an) < 2.2) & (ra < (.32 + .68 * (1 - k) ** 1.5) * (1 - .22 * np.abs(an) / 2.2)); t = ra; n = b / l
        lado = np.where(n > 0, 1.12, .90) * (.80 + .28 * np.clip(t, 0, 1)); nerv = 1 - .10 * (np.abs(n) < .09) * (forma in ('hoja', 'estrella')); s = np.clip(np.array(col)[None, None] * (lado * nerv)[..., None], 0, 1); z = c[j0:j1, i0:i1]; z[m, :3] = s[m]; z[m, 3] = 1; prof[j0:j1, i0:i1][m] = p
    tono = lambda a, b, v=.10: np.clip(mezcla(np.array(a), np.array(b), r.random()) * (1 + r.uniform(-v, v)), 0, 1); tallo = (.36, .27, .22)
    def nube(n, f, cx=.5, cy=.54, rx=.42, ry=.43):
        """n sitios repartidos de atrás adelante; los del borde, más claros"""
        for k in range(n):
            t = k / n; a = r.random() * 6.283; d = math.sqrt(r.random()) * (1.02 - .38 * t); f(cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry, math.atan2(math.cos(a), math.sin(a) + .55) + r.normal() * .5, .45 + .55 * t)
    if SENDA:                                                         # el penacho cubre toda la lámina, por capas, y las hojas se agrupan en manchas de luz
        f1, f2 = r.random() * 6.3, r.random() * 6.3; grupo = lambda x, y: 1 + .13 * math.sin(x * 11 + f1 + math.sin(y * 7) * 1.4) * math.sin(y * 10 + f2)
        def nube(n, f, cx=.5, cy=.5, rx=.40, ry=.40, capas_=4):
            m = n // capas_
            for q in range(capas_):
                z = q / (capas_ - 1); giro = r.random() * 6.3
                for k in range(m): d = math.sqrt((k + .5) / m) * (1.04 - .30 * z); a = k * 2.39996 + giro + r.normal() * .2; x, y = cx + math.cos(a) * d * rx - .03 * z, cy + math.sin(a) * d * ry + .04 * z; f(x, y, math.atan2(math.cos(a), math.sin(a) + .30) + r.normal() * .55, (.38 + .62 * z) * grupo(x, y) * (1.04 - .16 * d))
    if tipo in ('haya', 'hoja'):
        a, b, k = ((.36, .56, .20), (.66, .80, .30), .105) if tipo == 'haya' else ((.22, .46, .24), (.44, .68, .32), .13); nube((250 if SENDA else 150) if tipo == 'haya' else 150 if SENDA else 64, lambda x, y, g, p: hoja(x - math.sin(g) * k / 2, y - math.cos(g) * k / 2, g, k * r.uniform(.9, 1.4), k * .36, tono(a, b) * (.62 + .42 * p), p=p))
    elif tipo == 'arce': nube(210 if SENDA else 105, lambda x, y, g, p: hoja(x, y, g, .084 * r.uniform(.8, 1.35), .05, tono((.80, .16, .10), (.98, .50, .14)) * (.66 + .38 * p), 'estrella', p))
    elif tipo == 'ginkgo': nube(210 if SENDA else 120, lambda x, y, g, p: hoja(x, y, g, .088 * r.uniform(.8, 1.3), .05, tono((.90, .66, .12), (1., .86, .30)) * (.68 + .34 * p), 'abanico', p))
    elif tipo == 'flor':
        def flor(x, y, g, p):
            col = tono((.99, .74, .82), (1., .91, .94), .02) * ((.70 + .32 * p) if SENDA else .80 + .22 * p); k = r.uniform(.036, .050) * (1.22 if SENDA else 1); f = r.random() * 1.2
            for q in range(5): hoja(x, y, f + q * 1.2566, k, k * .60, col * (1 if q % 2 else .965), 'petalo', p)
            hoja(x, y - k * .2, 0, k * .42, k * .22, (.90, .38, .52), 'petalo', p)
        nube(26, lambda x, y, g, p: hoja(x, y, g, .07, .025, (.62, .40, .34), p=.4)); nube(190 if SENDA else 168, flor)
    elif tipo in ('pino', 'cedro', 'abeto', 'sauce', 'helecho', 'glicina'):
        if tipo == 'pino':
            for k in range(46 if SENDA else 0): d = math.sqrt((k % 23 + .5) / 23) * (1 - .3 * (k // 23)); a = k * 2.39996; x, y = .5 + math.cos(a) * d * .37, .49 + math.sin(a) * d * .37; p = (.42 + .5 * (k // 23)) * (1 + .12 * math.sin(x * 12) * math.sin(y * 11)); [hoja(x, y, (q / 30 - .5) * 5.2 + r.normal() * .1, .125 * r.uniform(.8, 1.15), .0062, tono((.17, .42, .29), (.44, .68, .36)) * (.60 + .50 * p), 'aguja', p) for q in range(30)]
            for k in range(0 if SENDA else 30):
                a = r.random() * 6.283; d = math.sqrt(r.random()) * (1 - .4 * k / 30); x, y = .5 + math.cos(a) * d * .30, .48 + math.sin(a) * d * .30; p = .5 + .5 * k / 30
                for q in range(34): g = (q / 34 - .5) * 4.4 + r.normal() * .08; hoja(x, y, g, .15 * r.uniform(.8, 1.15), .0052, tono((.16, .40, .27), (.42, .66, .34)) * (.62 + .45 * p), 'aguja', p)
        else:
            filas_ = {'cedro': 9, 'abeto': 9, 'sauce': 13, 'helecho': 3, 'glicina': 5}[tipo]
            for k in range(filas_):
                f = (k / (filas_ - 1) - .5) * 2; f = f if k % 2 else -f; g0 = f * {'cedro': .85, 'abeto': .75, 'sauce': .20, 'helecho': .55, 'glicina': .10}[tipo]; l = {'cedro': .84, 'abeto': .86, 'sauce': .93, 'helecho': .93, 'glicina': .90}[tipo] * (1 - .22 * abs(f)) * r.uniform(.9, 1.02); x0 = .5 + f * {'sauce': .32, 'glicina': .30}.get(tipo, .04); p = .55 + .45 * (1 - abs(f)); m = {'cedro': 26, 'abeto': 30, 'sauce': 24, 'helecho': 22, 'glicina': 26}[tipo]
                for q in range(m):
                    t = (q + .5) / m; g = g0 * (1 + .5 * t); x, y = x0 + math.sin(g) * l * t, .03 + math.cos(g) * l * t
                    if q % 2 == 0: hoja(x, y, g, l / m * 2.3, .006, tallo, 'aguja', .3)
                    for s in (-1, 1):
                        if tipo in ('cedro', 'abeto'): hoja(x, y, g + s * (.95 - .3 * t), .125 * (1 - .55 * t) * r.uniform(.8, 1.1), .013, tono((.12, .34, .26), (.34, .58, .34)) * (.62 + .45 * p * (.7 + .4 * t)), 'hoja', p)
                        elif tipo == 'sauce': hoja(x, y, g + s * .42, .085, .0085, tono((.38, .60, .22), (.66, .80, .34)) * (.72 + .32 * p), 'hoja', p)
                        elif tipo == 'helecho': hoja(x, y, g + s * 1.15, .20 * math.sin(math.pi * min(1, t * .9 + .12)) + .02, .017, tono((.20, .50, .24), (.46, .74, .32)) * (.70 + .34 * p), 'hoja', p)
                        else: hoja(x + s * .02, y, s * (1.3 - .5 * t), .055 * (1.15 - .7 * t), .02, tono((.56, .42, .86), (.84, .74, .99)) * (.78 + .24 * p), 'petalo', p)
    c = c.reshape(256, K, 256, K, 4); al = c[..., 3:].sum((1, 3)); col = (c[..., :3] * c[..., 3:]).sum((1, 3)) / np.maximum(al, 1e-6); a = al[..., 0] / K / K; med = col[a > .5].mean(0); col = np.where(a[..., None] > .02, col, med); return np.dstack([np.clip(col * (LUZ_COPA if tipo not in ('sauce', 'glicina', 'helecho') else 1), 0, 1), a]), prof[::K, ::K]


def hojas(tipo):
    C, P = np.zeros((T, T, 4)), np.zeros((T, T))
    for k in range(4): j, i = k // 2 * 256, k % 2 * 256; C[j:j + 256, i:i + 256], P[j:j + 256, i:i + 256] = ramo(tipo, sum(map(ord, tipo)) * 7 + k)
    return C, np.dstack([.5 + 0 * P, .5 + 0 * P, .45 + .55 * P])


def suelo(nombre):
    f, g, m = niebla(5, 101, 5), niebla(40, 102, 3), niebla(3, 107, 4); ao = 1 + 0 * U; rug = .92 + 0 * U; k = lambda c, *t: np.stack([c * q for q in t], -1)
    if nombre == 'cesped' and SENDA:                                  # prado: manchas de pincel, briznas y corros de trébol
        v, s, h = matas(5200, 5, 30, 2.7, .55, .35); p1, l1 = pinceladas(420, 61, 70, 20, .7, .5); mata = suave(.40, .54, niebla(7, 103, 3)); luz = .29 + .30 * s ** 1.3 + .13 * (v - .5) + .14 * (mata - .5) + .08 * (p1 - .5); c = np.stack([luz * (.98 + .12 * s + .05 * (p1 - .5)), luz * (1 + .03 * v), luz * (1.06 - .24 * s)], -1); alt = h * .8 + mata * .3
        hojitas(c, alt, 620, 63, (5.5, 8), (4.2, 5.6), [(.44, .50, .40), (.52, .56, .40), (.38, .46, .42)], .55, .70, 3, suave(.46, .60, niebla(5, 65, 3))); ao = .55 + .45 * suave(.0, .5, h)
    elif nombre == 'hojarasca' and SENDA:                             # hojas de todos los otoños, ramitas y claros de tierra húmeda
        claro = suave(.40, .60, niebla(4, 71, 3)); c = k(.24 + .07 * (f - .5) + .03 * claro, 1.05, .95, .82); alt = np.zeros((T, T)); hojitas(c, alt, 900, 9, (8, 15), (4.5, 8), [(.50, .40, .27), (.42, .33, .24), (.56, .47, .28)], .3, .72); hojitas(c, alt, 850, 73, (7, 13), (4, 7), [(.62, .46, .28), (.56, .36, .24), (.50, .47, .29), (.66, .54, .33)], .5, .70); hojitas(c, alt, 90, 75, (22, 46), (1.3, 2.3), [(.36, .28, .23), (.45, .36, .29)], .7, .66)
    elif nombre == 'nieve' and SENDA:                                 # nieve labrada por el viento: crestas de canto limpio con el lado frío
        o = niebla(4, 133, 4, 7); w = niebla(3, 81, 3); onda = (V * 7 + (o - .5) * 3.4 + (f - .5) * .8) % 1; cresta = suave(0, .72, onda) * suave(1, .90, onda) * suave(.36, .60, w); v, l = pinceladas(300, 23, 60, 12, .3, 1.2); falda = suave(-.45, .45, np.clip((np.roll(o, -5, 0) - np.roll(o, 5, 0)) * 5, -1, 1)) * 2 - 1; frio = suave(.86, .97, onda) * suave(.40, .60, w)
        luz = .89 + .035 * falda + .03 * (v - .5) + .05 * cresta - .08 * frio; c = np.stack([luz * (.955 + .045 * falda - .05 * frio), luz * (.99 - .015 * frio), luz * 1.06], -1); alt = o * .5 + cresta * .30; ALTO.update(nieve=.35)
    elif nombre == 'arena' and SENDA:                                 # rizos anchos con otros finos encima, y conchas
        o = np.sin((V * 9 + (f - .5) * 2.6 + (g - .5) * .3) * 2 * np.pi); o2 = np.sin((V * 31 + (f - .5) * 7 + (g - .5) * 1.2) * 2 * np.pi) * suave(.38, .62, niebla(4, 83, 3)); luz = np.roll(o, -5, 0); c = k(.74 + .06 * suave(-.2, .9, o) - .06 * suave(.3, .95, luz) + .035 * o2 + .08 * (f - .5) + .05 * (niebla(170, 131, 2) - .5), 1.06, .97, .82); alt = o * .10 + o2 * .05 + f * .10 + (g - .5) * .06; ALTO.update(arena=.18)
        hojitas(c, alt, 70, 85, (2.5, 5), (1.8, 3.6), [(.96, .90, .82), (.90, .74, .66), (.62, .56, .52)], .25, .80)
    elif nombre == 'cesped':
        v, s, h = matas(5200, 5, 30, 2.5, .55, .35); mata = suave(.35, .65, niebla(9, 103, 3)); luz = .30 + .30 * s ** 1.3 + .13 * (v - .5) + .10 * (mata - .5); c = np.stack([luz * (1.0 + .10 * s), luz * (1 + .03 * v), luz * (1.04 - .22 * s)], -1); alt = h * .8 + mata * .3; ao = .55 + .45 * suave(.0, .5, h)
    elif nombre == 'hojarasca':
        c = k(.26 + .06 * (f - .5), 1.05, .95, .85); alt = np.zeros((T, T)); r = np.random.default_rng(9)
        for q in range(1500):
            x, y, g, v = r.random() * T, r.random() * T, r.random() * 6.283, r.random(); l, w = 9 + 7 * r.random(), 5 + 3 * r.random(); n = 20; ii, jj = np.arange(int(x) - n, int(x) + n), np.arange(int(y) - n, int(y) + n); dx, dy = np.meshgrid(ii - x, jj - y); a, b = dx * math.cos(g) + dy * math.sin(g), dy * math.cos(g) - dx * math.sin(g)
            forma = 1 - np.abs(b) / w / np.maximum(.05, 1 - (a / l) ** 2); m = (np.abs(a) < l) & (forma > 0); jm, im = np.meshgrid(jj % T, ii % T, indexing='ij'); sombra = (np.abs(a - 2) < l) & (np.abs(b - 2.5) < w * np.maximum(0, 1 - ((a - 2) / l) ** 2)); c[jm[sombra], im[sombra]] *= .72
            tono = (.36 + .30 * v) * np.where(b < 0, 1.10, .90) * np.where(np.abs(b) < .8, .82, 1); c[jm[m], im[m]] = (tono[..., None] * np.array([1.12, .92 + .1 * v, .68]))[m]; alt[jm[m], im[m]] = (.4 + .5 * q / 1500 + .1 * forma)[m]
    elif nombre == 'petalos':
        c = k(.70 + .10 * (f - .5), 1.06, .92, .97); alt = f * .1; r = np.random.default_rng(13)
        for q in range(1900):
            x, y, g, v = r.random() * T, r.random() * T, r.random() * 6.283, r.random(); l = 6 + 4 * r.random(); n = 14; ii, jj = np.arange(int(x) - n, int(x) + n), np.arange(int(y) - n, int(y) + n); dx, dy = np.meshgrid(ii - x, jj - y); a, b = dx * math.cos(g) + dy * math.sin(g), dy * math.cos(g) - dx * math.sin(g)
            h = 1 - (a / l) ** 2 - (b / l / .62) ** 2; m = (h > 0) & ~((a > l * .72) & (np.abs(b) < l * .16)); s = 1 - ((a - 1.5) / l) ** 2 - ((b - 2) / l / .62) ** 2 > 0; jm, im = np.meshgrid(jj % T, ii % T, indexing='ij'); c[jm[s], im[s]] *= .87; tono = .84 + .14 * v + .05 * np.clip(-b / l, -1, 1) - .10 * np.clip(-a / l, 0, 1); c[jm[m], im[m]] = np.stack([tono * 1.05, tono * (.90 + .05 * v), tono * .965], -1)[m]; alt[jm[m], im[m]] = .5 + .3 * h[m]
    elif nombre == 'roca':
        uu, vv = (U + (niebla(4, 141, 3) - .5) * .09) % 1, (V + (niebla(4, 143, 3) - .5) * .09) % 1; d, i, cara = planos_(4, 145, uu, vv, 5); d2, i2, cara2 = planos_(11, 147, uu, vv, 15); v, l = pinceladas(900, 17, 30, 5, .30, .5); canto = suave(.10, .035, d) * suave(.012, .035, d)
        luz = .40 + .16 * (i - .5) + .15 * (cara - .5) + .10 * (i2 - .5) + .09 * (cara2 - .5) + .08 * (v - .5); luz = luz * (1 - .55 * suave(.035, .0, d)) * (1 - .22 * suave(.03, .0, d2)) + .13 * canto * cara; c = np.stack([luz * (1.03 + .05 * (i - .5)), luz, luz * (.98 + .10 * (i2 - .5))], -1); alt = suave(0, .10, d) * 1.2 + cara * .8 + cara2 * .3 + suave(0, .05, d2) * .25; ao = .45 + .55 * suave(0, .09, d)
    elif nombre == 'tierra' and SENDA:                                # tierra pisada: capas de pincel, vetas de barro seco y cantos medio enterrados
        v, l = pinceladas(1500, 19, 34, 7, .55, 1.45); v2, l2 = pinceladas(700, 21, 15, 4, .9, 1.2); capas_ = suave(.44, .50, f + .10 * (v - .5)) * .5 + suave(.56, .61, f + .12 * (v2 - .5)) * .5; base = .52 + .085 * (capas_ - .5) + .045 * (v - .5) + .035 * (v2 - .5) + .022 * l + .03 * (g - .5); c = np.stack([base * (1.13 + .03 * capas_), base * .95, base * (.75 - .03 * capas_)], -1); alt = f * .45 + v * .12 + capas_ * .15
        raja = suave(.016, .0, np.abs(niebla(5, 121, 4) - .5)) * suave(.48, .60, niebla(3, 123, 3)); c *= (1 - .34 * raja)[..., None]; c += (.05 * np.roll(raja, 2, 0) * (1 - raja))[..., None]; alt -= raja * .3; corro = suave(.42, .68, niebla(4, 125, 3))
        guijarros(c, alt, 1500, 41, 1.6, 4.0, .56, .22, corro * .8 + .12); guijarros(c, alt, 210, 43, 4.5, 10, .52, .18, corro * .7 + .22); guijarros(c, alt, 46, 47, 11, 23, .50, .13, corro * .6 + .3)
    elif nombre == 'tierra':
        uu, vv = (U + (niebla(7, 111, 3) - .5) * .05) % 1, (V + (niebla(7, 113, 3) - .5) * .05) % 1; v, l = pinceladas(1300, 19, 24, 6, .7, 1.4); base = .54 + .09 * (v - .5) + .06 * (suave(.38, .62, f) - .5) + .025 * l + .05 * (g - .5); c = k(base, 1.13, .96, .76); alt = f * .5 + v * .15
        for n, s, quita, claro in ((9, 115, .93, .545), (21, 117, .92, .53), (44, 119, .93, .56)):
            m, h, i, luz = cantos(n, s, .10 if n < 20 else .07, .20, .75, uu, vv); si = (i > quita) * suave(.35, .5, niebla(3, s + 9, 3) + .1); cerco = np.roll(m * si, (max(2, 40 // n), max(2, 40 // n)), (0, 1)) * (1 - m * si); c *= (1 - .26 * cerco)[..., None]; w = (m * si)[..., None]; gris = claro + .16 * (np.modf(i * 57)[0] - .5) + .13 * luz; c = c * (1 - w) + k(gris, 1.08, .97, .84) * w; alt = alt * (1 - w[..., 0]) + w[..., 0] * (.6 + .6 * h)
        c *= (1 - .30 * suave(.022, .0, np.abs(niebla(6, 121, 4) - .5)) * suave(.5, .62, niebla(3, 123, 3)))[..., None]
    elif nombre == 'arena': o = np.sin((V * 9 + (f - .5) * 2.6 + (g - .5) * .3) * 2 * np.pi); luz = np.roll(o, -5, 0); c = k(.74 + .07 * suave(-.2, .9, o) - .07 * suave(.3, .95, luz) + .08 * (f - .5) + .05 * (niebla(170, 131, 2) - .5), 1.06, .97, .82); alt = o * .10 + f * .10 + (g - .5) * .06; ALTO.update(arena=.18)
    elif nombre == 'nieve': o = niebla(4, 133, 4, 7); v, l = pinceladas(260, 23, 60, 12, .3, 1.2); falda = suave(-.45, .45, np.clip((np.roll(o, -5, 0) - np.roll(o, 5, 0)) * 5, -1, 1)) * 2 - 1; luz = .90 + .035 * falda + .03 * (v - .5); c = np.stack([luz * (.95 + .05 * falda), luz * .99, luz * 1.06], -1); alt = o * .7; ALTO.update(nieve=.35)
    else:
        uu, vv = (U + (niebla(5, 141, 3) - .5) * .06) % 1, (V + (niebla(5, 143, 3) - .5) * .06) % 1; m0, h, i, luz = cantos(6, 145, .035, .085, .7, uu, vv); mu = suave(.50, .62, m + .1 * g) * (1 - .8 * h); v, l = pinceladas(900, 29, 20, 6, .9); veta = suave(.03, .0, np.abs(niebla(7, 149, 4) - .5)) * (np.modf(i * 31)[0] > .55); mella = suave(.62, .70, niebla(26, 151, 3))
        gris = (.55 + .20 * (i - .5) + .10 * (v - .5) + .08 * (f - .5) + .17 * luz) * (1 - .30 * veta) * (1 - .16 * mella); fondo = .19 + .08 * g; c = k(gris * m0 + fondo * (1 - m0), 1.03, 1, .95) + mu[..., None] * np.array([-.12, .05, -.14]); alt = h * 1.5 + i * .35 - veta * .3 - mella * .2; ao = .45 + .55 * h; rug = .8 - .1 * f
    c = c * (np.array((.585, .53, .455) if SENDA and nombre == 'tierra' else TONO[nombre]) / (np.clip(c, 0, 1) * (.5 + .5 * np.clip(ao, 0, 1))[..., None]).mean((0, 1)))
    return empaca(np.clip(c, 0, 1), rug, alt, ao)


def tronco(nombre):
    if nombre == 'roca': return suelo('roca')
    f = niebla(5, 201, 4); uu = (U + (niebla(4, 203, 3, 3) - .5) * .10) % 1; d, i = celdas(15, 205, 3, .9, uu, V); h = suave(.03, .20, d); gx = np.clip((np.roll(h, -2, 1) - np.roll(h, 2, 1)) * 2.2, -1, 1); v, l = pinceladas(1100, 31, 46, 3, .10); luz = (.40 + .16 * (i - .5) + .12 * (v - .5) + .10 * (f - .5) + .17 * gx) * (.42 + .58 * h)
    return empaca(np.clip(np.stack([luz * 1.06, luz, luz * .92], -1), 0, 1), .9 + 0 * U, h * 1.5 + v * .4, .45 + .55 * h)


def labrada():
    """Piedra de cantero: granito con motas, golpes de cincel, desconchones y líquenes; junta fina cada metro y medio."""
    from mundo_texturas import filas as hiladas
    f, g, m = niebla(5, 401, 5), niebla(60, 402, 2), niebla(4, 407, 4); d, r_, a, b = hiladas(2, 2, 81, .5); d = d + (niebla(24, 82, 3) - .5) * 4; j = suave(.4, 3.4, d); v, l = pinceladas(2300, 411, 11, 2.6, .35, .7); mella = suave(.655, .70, niebla(13, 413, 4)); capas_ = suave(.45, .52, f) * .5 + suave(.57, .62, f) * .5; liquen = suave(.60, .64, niebla(11, 417, 4) + .10 * (m - .5)) * suave(.45, .6, m)
    c = (.485 + .10 * (r_ - .5) + .10 * (capas_ - .5) + .055 * (v - .5) + .03 * l + .06 * (g - .5) - .09 * mella + .07 * np.roll(mella, 3, 0) * (1 - mella)) * (.52 + .48 * j); q = np.stack([c * 1.02, c, c * .965], -1); q = q * (1 - liquen[..., None] * .42) + liquen[..., None] * .42 * np.array([.56, .58, .49]) * (.8 + .4 * f)[..., None]
    return np.clip(q, 0, 1), np.dstack([*empaca(q, .86 + 0 * U, j * 1.0 + f * .5 + v * .16 - mella * .7, .55 + .45 * j)[1][..., :3].transpose(2, 0, 1) / 255]), .82 + .1 * f


def forjado():
    """Hierro de fragua: huellas de martillo, óxido por corros y cardenillo que escurre. Sin planchas ni remaches."""
    f, g, m, e = niebla(5, 431, 5), niebla(60, 432, 2), niebla(4, 437, 4), niebla(26, 439, 3, m=2); v, l = pinceladas(1500, 441, 15, 11, .6, 1.4); oxido = suave(.50, .60, f + .16 * (v - .5)); verde = suave(.56, .66, m * .6 + e * .4 + .10 * (g - .5)) * (1 - oxido * .6)
    c = .40 + .11 * (v - .5) + .05 * l + .05 * (g - .5) + .06 * (f - .5); q = np.stack([c * 1.0, c * .99, c * .98], -1); q = q * (1 - .62 * oxido[..., None]) + .62 * oxido[..., None] * np.array([.50, .30, .17]) * (.75 + .5 * v)[..., None]; q = q * (1 - .5 * verde[..., None]) + .5 * verde[..., None] * np.array([.30, .47, .39]) * (.8 + .4 * f)[..., None]
    return np.clip(q, 0, 1), empaca(q, .5 + 0 * U, v * .30 + f * .35 + g * .05, 1 + 0 * U)[1][..., :3] / 255, .46 + .34 * oxido


def capas():
    """Color y relieve (normal XY y rugosidad) de las 37 capas, ya en orden."""
    C, R = [], []
    for n, _ in CAPAS:
        a, b = (q / 255 for q in capa(n)); ao = 1 if n == 'ventana' else .55 + .45 * b[..., 2:3]; q = a[..., :3] * ao
        if n not in ('ventana', 'luz', 'rotulo', 'liso'): q = oleo(q, 3); b = np.dstack([oleo(b[..., :3], 2), b[..., 3]])
        if SENDA and n in ('piedra', 'oxido'): q, b, rug = labrada() if n == 'piedra' else forjado(); C.append(np.dstack([q, np.ones((T, T))])); R.append(np.dstack([b[..., :2], rug])); continue
        C.append(np.dstack([q, np.ones((T, T))])); R.append(np.dstack([b[..., :2], a[..., 3]]))
    for n in ('roca', 'corteza'): a, b = (q / 255 for q in tronco(n)); C.append(np.dstack([a[..., :3] / a[..., :3].mean() * .47 * (.5 + .5 * b[..., 2:3]), np.ones((T, T))])); R.append(np.dstack([b[..., :2], a[..., 3]]))
    for n in HOJAS: c, r = hojas(n); C.append(c); R.append(r)
    for n in SUELOS: a, b = (q / 255 for q in suelo(n)); b = np.dstack([b[..., :2], .5 + (b[..., 3] - b[..., 3].mean()) * ALTO.get(n, 1)]); C.append(np.dstack([a[..., :3] * (.5 + .5 * b[..., 2:3]), np.ones((T, T))])); R.append(b)      # su altura: con ella se mezclan sin borrones
    return [np.clip(c, 0, 1) for c in C], [np.clip(c, 0, 1) for c in R]


if __name__ == '__main__':
    import sys, time
    from mundo_base import png
    SENDA = True; t = time.time(); C, R = capas(); print('texturas', time.time() - t); fondo = np.array([.55, .70, .82]); f = [np.where(c[..., 3:] > .4, c[..., :3], fondo) for c in C] + [np.zeros((T, T, 3))] * 3
    png(sys.argv[-1], (np.vstack([np.hstack([x[::2, ::2] for x in f[i:i + 8]]) for i in range(0, 40, 8)]) * 255).astype(np.uint8))
