"""Las formas de las armas que no son katanas. Las usa arma.py: sh taller.sh arma lanza | hacha | mandoble | gemela

Como en la katana, el origen es el centro del puño derecho, la hoja sube por +Z y el filo mira a -Y (en Three.js, +Y y +Z).
Cada función recibe `tubo` y `ovalo` de arma.py. Materiales: 0 acero, 1 filo, 2 latón, 3 cordón, 4 piel de raya, 5 madera lacada.
"""
import math

ACERO, FILO, LATON, CORDON, RAYA, MADERA = range(6)


def _suave(x):
    x = max(0., min(1., x)); return x * x * (3 - 2 * x)


def asta(tubo, ovalo, z0, z1, r, curva=0., n=16, pasos=18):
    """Un mango de sección ovalada, un poco más grueso por el centro."""
    tubo([ovalo(z0 + (z1 - z0) * i / pasos, r * (.94 + .06 * math.sin(math.pi * i / pasos)), r * 1.14 * (.94 + .06 * math.sin(math.pi * i / pasos)), n, curva * math.sin(math.pi * i / pasos)) for i in range(pasos + 1)], MADERA)


def anillo(tubo, ovalo, z, r, alto=.012, n=24):
    """Virola de latón con el canto redondeado."""
    tubo([ovalo(z - alto, r, r * 1.14, n), ovalo(z - alto * .6, r * 1.12, r * 1.27, n), ovalo(z + alto * .6, r * 1.12, r * 1.27, n), ovalo(z + alto, r, r * 1.14, n)], LATON)


def liado(tubo, z0, z1, rx, ry, vueltas, ancho=.0056, sale=.0022):
    """Cordón en espiral, apretado, sobre un mango."""
    pasos = max(24, int(vueltas * 14)); tira = []
    for i in range(pasos + 1):
        t = math.tau * vueltas * i / pasos; z = z0 + (z1 - z0) * i / pasos; c, s = math.cos(t), math.sin(t); a, b = rx + sale, ry + sale
        tira.append([(rx * c, ry * s, z - ancho), (a * c, b * s, z - ancho * .5), (a * c, b * s, z + ancho * .5), (rx * c, ry * s, z + ancho)])
    tubo(tira, CORDON, False)


def rombo(tubo, perfil, filo=.72):
    """Hoja de dos filos. `perfil`: [(z, medio ancho, medio grueso)]. `filo`: a qué parte del ancho empieza el bisel."""
    tubo([[(0, w, z), (-g * .55, w * filo, z), (-g, 0, z), (-g * .55, -w * filo, z), (0, -w, z), (g * .55, -w * filo, z), (g, 0, z), (g * .55, w * filo, z)] for z, w, g in perfil], lambda j: FILO if j in (0, 3, 4, 7) else ACERO)


def lanza(tubo, ovalo, a):
    """Lanza de 2,2 m: asta lacada, moharra larga de cuatro mesas con dos aletas y regatón de acero. El puño derecho agarra a 62 cm del extremo."""
    pie, cuello, hoja, r = -.60, 1.18, .36, .0150
    asta(tubo, ovalo, pie, cuello, r)
    tubo([ovalo(pie - .105, .0015, .0015), ovalo(pie - .06, .0090, .0100), ovalo(pie - .012, .0165, .0186), ovalo(pie + .05, .0168, .0190)], ACERO); anillo(tubo, ovalo, pie + .055, .0165)
    for z in (-.20, .42, cuello - .20): anillo(tubo, ovalo, z, .0158, .008)
    liado(tubo, -.185, .13, .0150, .0171, 26); liado(tubo, .435, .72, .0150, .0171, 24); liado(tubo, cuello - .185, cuello - .05, .0150, .0171, 12)
    tubo([ovalo(cuello - .045, .0172, .0196), ovalo(cuello - .02, .0195, .0220), ovalo(cuello + .02, .0150, .0172), ovalo(cuello + .055, .0105, .0125)], LATON)
    z0 = cuello + .045; rombo(tubo, [(z0, .0095, .0085), (z0 + .03, .0125, .0088), (z0 + .055, .0205, .0086), (z0 + .10, .0265, .0082), (z0 + .17, .0250, .0074), (z0 + .25, .0205, .0062), (z0 + .32, .0140, .0046), (z0 + hoja - .012, .0052, .0024), (z0 + hoja, .0004, .0004)])
    for s in (1, -1):                                         # aletas: salen de la base de la hoja y se curvan hacia delante
        tira = []
        for i in range(11):
            t = i / 10; y, z = s * (.010 + .078 * math.sin(t * 1.35)), z0 + .038 + .066 * t ** 2.1; g, w = .0062 * (1 - .86 * t), .0150 * (1 - .90 * t ** 1.4)
            tira.append([(0, y, z + w), (-g, y, z + w * .1), (0, y, z - w), (g, y, z + w * .1)])
        tubo(tira, lambda j: FILO if j in (1, 2) else ACERO)
    return cuello + .045 + hoja


def hacha(tubo, ovalo, a):
    """Hacha de guerra a dos manos, de 1,16 m: hoja barbada, pico detrás y pletinas que protegen el asta. El puño derecho agarra a 52 cm del extremo."""
    pie, alto, r, h = -.50, .66, .0155, .50                    # h: a qué altura va el ojo de la hoja
    asta(tubo, ovalo, pie, alto, r)
    tubo([ovalo(pie - .030, .0100, .0120), ovalo(pie - .022, .0185, .0215), ovalo(pie + .012, .0190, .0220), ovalo(pie + .026, .0160, .0185)], LATON)
    for z in (-.40, -.13, .13): anillo(tubo, ovalo, z, .0162, .007)
    liado(tubo, -.385, -.145, .0155, .0177, 20); liado(tubo, -.115, .115, .0155, .0177, 19)
    for s in (1, -1):                                         # pletinas
        tubo([[(s * .0150, -.0075 * k, z), (s * .0195, -.0060 * k, z), (s * .0195, .0060 * k, z), (s * .0150, .0075 * k, z)] for z, k in ((.17, .25), (.19, 1), (.44, 1), (.46, .9))], ACERO)
        for z in (.22, .31, .40): tubo([[(s * .0190, .0036 * math.cos(math.tau * i / 8), z + .0036 * math.sin(math.tau * i / 8)) for i in range(8)], [(s * .0222, .0022 * math.cos(math.tau * i / 8), z + .0022 * math.sin(math.tau * i / 8)) for i in range(8)]], LATON)
    tubo([ovalo(h - .066, .0195, .0225, 20), ovalo(h - .058, .0245, .0285, 20), ovalo(h + .058, .0245, .0285, 20), ovalo(h + .066, .0195, .0225, 20)], ACERO)       # ojo
    # hoja: cada corte va del cuello al filo. El de abajo baja en barba, el de arriba acaba en punta.
    N, tira = 22, []
    for i in range(N + 1):
        s = i / N; u = 2 * s - 1; zi = h - .040 + .080 * s; ze = h - .165 + .300 * s; ye = -(.178 - .046 * u * u + .012 * u); borde = 1 - _suave((abs(u) - .90) / .10) * .55
        yi = -.022; k = .30 + .10 * abs(u); punto = lambda t, zz: (yi + (ye - yi) * t, zz)
        zc = zi + (ze - zi) * .52 - u * .034; zb = zi + (ze - zi) * .86 - u * .010
        pico = _suave((abs(u) - .72) / .28); y1, z1 = punto(.50 + .34 * pico, zc + (ze - zc) * .70 * pico); y2, z2 = punto(.80 + .17 * pico, zb + (ze - zb) * .85 * pico)
        tira.append([(0, ye, ze), (-.0036 * borde, y2, z2), (-.0070 * borde, y1, z1), (-.0125, yi, zi), (.0125, yi, zi), (.0070 * borde, y1, z1), (.0036 * borde, y2, z2)])
    tubo(tira, lambda j: FILO if j in (0, 6) else ACERO)
    tubo([[(-.0110 * k, y, z + .021 * k), (-.0110 * k, y, z - .021 * k), (.0110 * k, y, z - .021 * k), (.0110 * k, y, z + .021 * k)] for y, z, k in ((.020, h, 1.2), (.045, h, 1), (.080, h - .004, .74), (.112, h - .014, .42), (.138, h - .028, .06))], ACERO)      # pico
    rombo(tubo, [(alto - .004, .0150, .0130), (alto + .012, .0165, .0110), (alto + .060, .0090, .0062), (alto + .100, .0004, .0004)])
    return h + .135


def mandoble(tubo, ovalo, a):
    """Mandoble de 1,62 m: hoja ancha de dos filos con canal, dos dientes sobre la guarda y puño para dos manos. La derecha va pegada a la guarda."""
    g, hoja, mango = .085, 1.16, .30                          # g: del puño derecho a la guarda; mango: del puño derecho al pomo
    tubo([ovalo(z, .0128 + .0016 * math.sin((z + mango) * 24) ** 2 + .0012, .0158 + .0016 * math.sin((z + mango) * 24) ** 2) for z in [-mango + (g + mango) * i / 22 for i in range(23)]], RAYA)
    liado(tubo, -mango + .02, -.115, .0142, .0170, 13, .0050, .0016); liado(tubo, -.095, g - .012, .0142, .0170, 13, .0050, .0016); anillo(tubo, ovalo, -.105, .0150, .008)
    tubo([ovalo(-mango - .058, .0060, .0070, 20), ovalo(-mango - .050, .0170, .0195, 20), ovalo(-mango - .030, .0265, .0300, 20), ovalo(-mango - .010, .0215, .0245, 20), ovalo(-mango + .004, .0140, .0165, 20)], LATON)
    # guarda: dos gavilanes que se adelantan hacia la hoja y acaban en bola
    for s in (1, -1):
        cruz = lambda y, z, rx, rz: [(rx * math.cos(math.tau * i / 10), s * y, z + rz * math.sin(math.tau * i / 10)) for i in range(10)]
        tubo([cruz(0, g + .010, .0170, .0190), cruz(.028, g + .010, .0145, .0150), cruz(.070, g + .013, .0098, .0100), cruz(.110, g + .021, .0082, .0086), cruz(.138, g + .032, .0088, .0092), cruz(.146, g + .036, .0145, .0150), cruz(.158, g + .041, .0155, .0160), cruz(.170, g + .046, .0060, .0062)], LATON)
    z0, W, T = g + .020, .0275, .0058; R = .16                 # R: hasta dónde llega la parte sin filo
    def corte(z, w, t, canal):                                 # canal: cuánto se hunde el centro de la hoja, de 0 a 1
        c = t * (1 - .55 * canal); return [(0, w, z), (-t * .62, w * .62, z), (-t, w * .30, z), (-c, 0, z), (-t, -w * .30, z), (-t * .62, -w * .62, z), (0, -w, z), (t * .62, -w * .62, z), (t, -w * .30, z), (c, 0, z), (t, w * .30, z), (t * .62, w * .62, z)]
    perfil = [corte(z0, .0215, .0072, 0), corte(z0 + R, .0215, .0070, 0), corte(z0 + R + .012, .0290, .0064, .2)]
    for i in range(1, 17):
        t = i / 16; perfil.append(corte(z0 + R + .012 + (hoja - R - .10) * t, W * (1.05 - .26 * t), T * (1.05 - .40 * t), _suave(t * 6) * (1 - _suave((t - .62) / .16))))
    perfil += [corte(z0 + hoja - .050, .0172, .0030, 0), corte(z0 + hoja - .018, .0088, .0018, 0), corte(z0 + hoja, .0004, .0004, 0)]
    tubo(perfil, lambda j: FILO if j in (0, 5, 6, 11) else ACERO)
    for s in (1, -1):                                         # dientes que protegen la mano cuando sube a la parte sin filo
        tira = []
        for i in range(9):
            t = i / 8; y, z = s * (.017 + .050 * t), z0 + R - .034 + .040 * t ** 1.6; k = 1 - t ** 1.5 * .96
            tira.append([(0, y, z + .017 * k), (-.0052 * k, y, z), (0, y, z - .015 * k), (.0052 * k, y, z)])
        tubo(tira, ACERO)
    return z0 + hoja


FORMAS = {'lanza': lanza, 'hacha': hacha, 'mandoble': mandoble}
# Dónde coge la derecha: metros que se baja el puño hacia la contera. Con más mango detrás, el arma se clavaba en la barriga al dar el golpe.
PUNO = {'lanza': .20, 'hacha': .12}
