"""Esculpe un rostro femenino de anime sobre la cabeza de un cuerpo de MPFB: frente redonda, cuencas suaves, pómulo que entra hacia una
barbilla fina, nariz corta y labios pequeños. Los vértices solo se mueven, así que pesos y caras siguen valiendo.

mide(V, F, cab)  -> alturas reales {menton, base, boca, nariz, ojos, corona}: salen de la malla, no de una tabla
moldea(V, F, cab, **op) -> (V nueva, caras que sobran, (V, F) de un parche limpio para el centro de la cara, donde MPFB guarda el interior de
nariz y boca).   op: fino (barbilla), pomulo, nariz, labios, cuenca, de 0 a 1,5; 1 es lo normal. ovalo: lo que le falta o le sobra al contorno para calcar el de una lámina; lo calcula calco_rostro.py. barbilla: {sube, ancho: [(alto sobre la punta, media anchura)]}, en metros: cuánto se acorta y qué contorno exacto lleva de la punta a la boca. mejilla: 0 enjuta, 1 llena y redonda, siempre arriba, bajo el ojo: nunca en la mandíbula
"""
import numpy as np
A = np.asarray
paso = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((A(x, float) - a) / (b - a), 0, 1))
G = lambda x, c, s: np.exp(-((A(x) - c) / s)**2)

def suave(h, tabla):
    """curva sin esquinas por [(alto sobre la base del mentón, cuánto se ensancha)]"""
    a, b = A(tabla, float).T; f = np.linspace(a[0] - .02, a[-1] + .02, 240); g = np.interp(f, np.r_[a[0] - .016, a, a[-1] + .016], np.r_[0, b, 0]); n = np.hanning(15); n /= n.sum(); return np.interp(h, f, np.convolve(np.pad(g, 7, 'edge'), n, 'valid'), 0, 0)

def mide(V, F, cab):
    """busca la punta de la nariz y, desde ella, labios y barbilla en el perfil"""
    H = V[cab]; eje = H[np.abs(H[:, 0]) < .004]; corona = float(H[:, 2].max()); zs = np.arange(H[:, 2].min(), corona, .001); alto = corona - H[:, 2].min()
    per = np.array([eje[np.abs(eje[:, 2] - z) < .0016][:, 1].min() if (np.abs(eje[:, 2] - z) < .0016).any() else np.nan for z in zs]); v = ~np.isnan(per); per = np.interp(zs, zs[v], per[v])
    medio = (zs > corona - .78 * alto) & (zs < corona - .35 * alto); nariz = float(zs[medio][np.argmin(per[medio])]); bajo = (zs < nariz - .012) & (zs > nariz - .075)
    frente = per[bajo].min(); base = float(zs[(zs < nariz) & (per < frente + .016)].min())                # donde el mentón se mete bajo la cara
    k = nariz - base; return dict(base=base, menton=base + .20 * k, boca=nariz - .345 * k, nariz=nariz, ojos=nariz + .71 * k, corona=corona, k=k)

def moldea(V, F, cab, fino=1., pomulo=1., nariz=1., labios=1., cuenca=1., mejilla=0., barbilla=None, alturas=None, ovalo=None):
    V = V.copy(); m = alturas or mide(V, F, cab); k = m['k'] / .0555; no, bo, oj, ba, me = m['nariz'], m['boca'], m['ojos'], m['base'], m['menton']; ix = np.flatnonzero(cab); P = V[ix]; x, z = P[:, 0], P[:, 2]; ax = np.abs(x)
    # 1. plano limpio de la cara, sin nariz, párpados ni labios: una curva por altura, suavizada de arriba abajo
    zs = np.arange(ba - .004, m['corona'] - .045, .002); co = []
    for c in zs:
        s = (np.abs(z - c) < .005) & (P[:, 1] < -.055); s &= (ax > .017) | (c > oj + .016); X, Y = ax[s], P[s, 1]
        if s.sum() < 6: co.append([np.nan] * 3); continue
        borde = np.linspace(0, .056, 15); yy = [Y[(X >= a) & (X < b)].min() if ((X >= a) & (X < b)).any() else np.nan for a, b in zip(borde, borde[1:])]; cx = (borde[1:] + borde[:-1]) / 2; o = ~np.isnan(yy); M = np.stack([np.ones(o.sum()), cx[o]**2, cx[o]**4 * 100], 1); co.append(np.linalg.lstsq(np.vstack([M, np.eye(3) * [1e-6, 1e-5, 1e-4]]), np.r_[A(yy)[o], 0, 0, 0], rcond=None)[0])
    co = A(co); 
    for i in range(3): o = ~np.isnan(co[:, i]); co[:, i] = np.interp(zs, zs[o], co[o, i])
    n = 9; ker = np.hanning(2 * n + 3)[1:-1]; ker /= ker.sum(); co = np.stack([np.convolve(np.pad(co[:, i], n, 'edge'), ker, 'valid') for i in range(3)], 1)
    # 2. el perfil que se busca, en el eje: (altura, avance), con la punta de la nariz como cero
    yn = -.1540; H_ = [(oj + .034, .0170), (oj + .022, .0154), (oj + .010, .0162), (oj + .001, .0184), (no + .75 * (oj - no), .0180), (no + .42 * (oj - no), .0124), (no + .20 * (oj - no), .0060), (no + .0024 * k, .0006), (no - .0010 * k, 0.), (no - .0046 * k, .0026), (no - .0086 * k, .0072), (bo + .0100 * k, .0082), (bo + .0055 * k, .0062), (bo + .0025 * k, .0068), (bo, .0092), (bo - .0028 * k, .0078), (bo - .0062 * k, .0084), (bo - .0115 * k, .0126), (me + .0015 * k, .0124), (me - .0045 * k, .0146), (ba, .0218)]      # puente cóncavo, punta algo respingona, labio cerca de la nariz y mentón suave, como en el perfil que dio el usuario
    H_ = A(H_)[::-1]; c0 = np.linspace(H_[0, 0], H_[-1, 0], 400); per = np.interp(c0, H_[:, 0], H_[:, 1]); g = np.hanning(11); g /= g.sum(); per = np.convolve(np.pad(per, 5, 'edge'), g, 'valid')
    def fachada(x, z):
        ax = np.abs(x); a0, a1, a2 = (np.interp(z, zs, co[:, i]) for i in range(3)); dy = np.interp(z, c0, per) + yn - a0
        ancho = np.interp(z, [ba, me, bo - .011 * k, bo - .005 * k, bo + .004 * k, no - .009 * k, no - .004 * k, no, no + .010 * k, oj, oj + .012, oj + .034], [.016, .0135, .0120, .0112, .0118, .0085, .0070, .0062, .0050, .0068, .022, .036])
        nar_ = paso(z, no - .013 * k, no - .006 * k) * (1 - paso(z, oj, oj + .008)); y = a0 + a1 * ax**2 + a2 * 100 * ax**4 + dy * G(ax, 0, ancho) * (nar_ * nariz + (1 - nar_) * (1 + (labios - 1) * G(z, bo, .0085 * k)))
        y -= .0036 * nariz * G(ax, .0078 * k, .0036) * G(z, no - .0025 * k, .0044 * k)                     # aletas
        y += (cuenca - 1.8) * .0018 * G(ax, .0300, .0160) * G(z, oj + .0005, .0100 * k) - cuenca * .0007 * G(ax, .0310, .0170) * G(z, oj + .0170 * k, .0070 * k)      # cuenca y ceja
        y -= pomulo * .0024 * G(ax, .0370, .0150) * G(z, oj - .0190 * k, .0100 * k) + mejilla * (.0034 * G(ax, .0325, .0150) * G(z, no + .30 * (oj - no), .0115 * k) - .0010 * G(ax, .0360, .0120) * G(z, bo - .002 * k, .0090 * k)); return y + .0014 * G(ax, .0190 * k, .0050) * G(z, bo, .0060 * k)       # pómulo y comisuras
    # 4. silueta de frente: entra en los ojos, sale en el pómulo y cae recta hasta una barbilla fina
    def silueta(P):
        x, z = P[:, 0], P[:, 2]; va = np.interp(z, [ba - .02, ba, me, bo, no, oj - .020 * k, oj, oj + .016, oj + .04], [0, -.27 * fino, -.29 * fino, -.20 * fino, -.095 * fino + .012 * mejilla, .008 * pomulo + .024 * mejilla, -.018 * cuenca, .004, 0]); frente = paso(-P[:, 1], -.030, .046); e_ = 1 + va * frente
        if ovalo: h = z - ba; e_ = e_ + suave(h, ovalo['ancho']) * paso(-P[:, 1], -.030, .040); z = z + ovalo.get('sube', 0) * paso(np.abs(x), .004, .046) * G(h, 0, .026) * frente      # contorno calcado (calco_rostro.py)
        return np.stack([x * e_, P[:, 1], z + .0050 * fino * paso(np.abs(x), .010, .060) * G(P[:, 2], ba + .004, .016) * frente], 1)
    # 3. se aplica delante y se funde con la cabeza hacia las sienes
    ang = np.abs(np.degrees(np.arctan2(ax, -(P[:, 1] + .030)))); kf = (1 - paso(ang, 37, 52)) * paso(z, ba - .001, me + .001) * (1 - paso(z, oj + .024, oj + .046)) * (P[:, 1] < -.060); P[:, 1] = P[:, 1] * (1 - kf) + fachada(x, z) * kf
    V[ix] = silueta(P)
    # el centro se rehace con una malla limpia: ahí la original esconde el interior de nariz, boca y párpados
    lim, z0, z1 = .0400, me + .0015, oj + .013; centro = np.zeros(len(V), bool); tope = (lambda z: lim * (.42 + .58 * paso(z, z0 - .002, z0 + .017))) if barbilla else (lambda z: lim); centro[ix] = (ax < tope(z)) & (z > z0) & (z < z1) & (P[:, 1] < -.045); sobra = np.array([all(centro[i] for i in f_) for f_ in F])
    nx, nz = 45, 45; X, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(z0 - .0045, z1 + .0045, nz)); X = np.sign(X) * np.abs(X)**1.25 * (lim + .0040); Q = np.stack([X.ravel(), fachada(X.ravel(), Z.ravel()), Z.ravel()], 1); Q[:, 1] += .0003 * ((np.abs(Q[:, 0]) > lim + .003) | (Q[:, 2] < z0 - .003) | (Q[:, 2] > z1 + .003)); parche = silueta(Q), [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1) if not barbilla or abs(X[j, i] + X[j, i + 1]) / 2 < tope(Z[j, i]) + .0042]
    # 5. un alisado corto donde se une lo nuevo con lo viejo
    ed = np.unique(np.sort(np.concatenate([np.stack([A(f_), np.roll(f_, -1)], 1) for f_ in map(list, F)]), 1), axis=0); ed = ed[cab[ed[:, 0]] & cab[ed[:, 1]]]; q = np.zeros(len(V)); an = np.abs(np.degrees(np.arctan2(np.abs(V[:, 0]), -(V[:, 1] + .030)))); q[ix] = (G(an, 50, 12) * G(V[:, 2], (oj + ba) / 2, .055) * .6)[ix]
    for _ in range(24):
        s = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(s, ed[:, 0], V[ed[:, 1]]); np.add.at(s, ed[:, 1], V[ed[:, 0]]); np.add.at(c, ed[:, 0], 1); np.add.at(c, ed[:, 1], 1); V += (s / np.maximum(c, 1)[:, None] - V) * (q * (c > 0))[:, None]
    # 6. el contorno de la barbilla, de frente, con una sola curva: medida altura por altura y llevada a la anchura pedida
    if barbilla:
        hasta = bo - .007 * k; tm = lambda P: paso(-P[:, 1], .058, .088); sube = lambda P: P + np.stack([np.zeros(len(P)), np.zeros(len(P)), barbilla['sube'] * tm(P) * (1 - paso(P[:, 2], ba + .004, hasta))], 1)
        V[ix] = sube(V[ix]); pq = sube(parche[0]); T_ = np.vstack([V[ix], pq]); T_ = T_[T_[:, 1] < -.066]; punta = T_[(np.abs(T_[:, 0]) < .008) & (T_[:, 1] < -.125)][:, 2].min(); a, w = A(barbilla['ancho'], float).T; hs = np.arange(-.004, a[-1] + .012, .001)
        hay = np.array([np.abs(T_[np.abs(T_[:, 2] - punta - h) < .0022, 0]).max(initial=0) for h in hs]); v_ = hay > .004; hay = np.interp(hs, hs[v_], hay[v_]); hay = np.convolve(np.pad(hay, 2, 'edge'), np.ones(5) / 5, 'valid'); f2 = np.linspace(a[0], a[-1], 200); wl = np.interp(f2, a, w); wl = np.convolve(np.pad(wl, 10, 'reflect', reflect_type='odd'), np.hanning(23)[1:-1] / np.hanning(23).sum(), 'valid')
        es = np.interp(hs, f2, wl) / hay; es[hs < a[1]] = np.interp(a[1], hs, es); es = 1 + (es - 1) * (1 - paso(hs, a[-1] - .003, a[-1] + .010))
        cierra = lambda P: P * np.stack([1 + (np.interp(P[:, 2] - punta, hs, es, es[0], 1.) - 1) * tm(P), np.ones(len(P)), np.ones(len(P))], 1); V[ix] = cierra(V[ix]); parche = (cierra(pq), parche[1]); print('BARBILLA punta', round(float(punta), 4), 'boca', round(float(bo), 4), 'había', [round(float(np.interp(h, hs, hay)) * 1000, 1) for h in a])
    return V, sobra, parche

# ------------------------------------------------------------------ orejas y cuello
def aplana_orejas(V, cab, y0=-.078, y1=-.004):
    """pliega contra el cráneo las orejas del cuerpo, para poner otras: entre su borde de delante y el de atrás, el ancho pasa a ser el del cráneo"""
    V = V.copy(); ix = np.flatnonzero(cab); P = V[ix]; ax = np.abs(P[:, 0]); zs = np.arange(P[:, 2].min(), P[:, 2].max(), .004)
    def lado(y): r = np.array([ax[(np.abs(P[:, 1] - y) < .010) & (np.abs(P[:, 2] - z) < .010)].max(initial=0) for z in zs]); si = r > .02; return np.interp(zs, zs[si], r[si])
    a, b = lado(y0), lado(y1); t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1); tope = np.interp(P[:, 2], zs, a) * (1 - t) + np.interp(P[:, 2], zs, b) * t + .0060 * np.sin(np.pi * t); s = (P[:, 1] > y0) & (P[:, 1] < y1) & (ax > tope); P[s, 0] = np.sign(P[s, 0]) * tope[s]; V[ix] = P; return V
CONTORNO = [(3, 24), (3, 34), (8, 43), (16, 48), (24, 48.5), (31, 43.5), (33, 34), (30, 23.5), (25, 13), (20, 4.5), (14, 0), (8, 2.5), (4.5, 12)]      # milímetros: hacia atrás y hacia arriba
def oreja(delante, detras, z0, alto, segs=48, anillos=15):
    """Oreja propia del lado izquierdo (+x). `delante` y `detras`: (x, y) de su borde pegado y de su borde suelto; z0 y alto, la base del lóbulo y la altura.
    Devuelve (V, F, hueco): `hueco`, de 0 a 1, es cuánto se pinta de rojo cada punto."""
    c = A(CONTORNO, float); c = np.vstack([c, c[:1]]); n = len(c) - 1; t = np.linspace(0, n, segs, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; p = lambda k: c[k % n]; bo = .5 * (2 * p(i) + (p(i + 1) - p(i - 1)) * f + (2 * p(i - 1) - 5 * p(i) + 4 * p(i + 1) - p(i + 2)) * f**2 + (3 * p(i) - p(i - 1) - 3 * p(i + 1) + p(i + 2)) * f**3)
    ce = A([16., 25.]); ro = np.linspace(0, 1, anillos)**.80; Q = np.concatenate([ce + (bo - ce) * r for r in ro[1:]] + [ce[None]])
    def dista(q, linea): l = A(linea, float); a, b = l[:-1], l[1:]; u = np.clip(((q[:, None] - a) * (b - a)).sum(-1) / ((b - a)**2).sum(-1), 0, 1); e = np.linalg.norm(q[:, None] - a - (b - a) * u[..., None], axis=-1); k = e.argmin(1); return e[np.arange(len(q)), k], (k + u[np.arange(len(q)), k]) / len(a)
    def alza(q):
        he, u = dista(q, [(9, 25), (6.5, 30), (8, 39), (15.5, 45), (23.5, 45.5), (28.5, 41.5), (30, 34), (27, 24), (22, 13.5)]); an, v = dista(q, [(17, 12), (21, 17), (22.5, 25), (20.5, 32), (16, 38)]); an2, _ = dista(q, [(20.5, 32), (13, 32.5)]); co = np.hypot((q[:, 0] - 13.8) / 7.4, (q[:, 1] - 20.5) / 10.0); G_ = lambda x, y, r: np.exp(-(((q[:, 0] - x)**2 + (q[:, 1] - y)**2) / r**2))
        h = 2.6 * np.exp(-(he / 2.3)**2) * (1 - .55 * paso(u, .75, 1)) + 2.4 * np.exp(-(an / 2.6)**2) + 1.3 * np.exp(-(an2 / 2.2)**2) - 4.2 * (1 - paso(co, .25, 1.05)) + 2.6 * G_(5.8, 19.5, 3.0) + 1.8 * G_(15.5, 10.5, 2.8) + 1.4 * G_(13, 5, 5)
        ro_ = .95 * (1 - paso(co, .55, 1.08)) + .80 * np.exp(-((he - 4.4) / 2.0)**2) * paso(q[:, 1], 22, 30) * (1 - paso(an, 6, 9)); return h, np.clip(ro_ * (1 - .8 * G_(5.8, 19.5, 3.2)), 0, 1)
    h, ro_ = alza(Q); k = alto / 48.5; d = A([detras[0] - delante[0], detras[1] - delante[1]]); la = np.hypot(*d); d = d / la; no = A([-d[1], d[0]]); no = no if no[0] > 0 else -no; ka = la / 33.
    def sitio(q, h): m = A(delante) + d * (q[:, :1] * ka) + no * (A(h)[:, None] * .001); return np.column_stack([m, z0 + q[:, 1] * k])
    V = [sitio(Q, h)]; m = segs; F = [(j * m + a, j * m + (a + 1) % m, (j + 1) * m + (a + 1) % m, (j + 1) * m + a) for j in range(anillos - 2) for a in range(m)] + [(a, (a + 1) % m, len(Q) - 1)[::-1] for a in range(m)]; hu = [ro_]
    nq = len(Q); rim = (anillos - 2) * m; hb = h[rim:rim + m]; dentro = A([[13., 24.]])            # la cara de atrás: del borde vuelve hacia el cráneo
    for w, baja in ((.03, 1.6), (.16, 3.2), (.42, 6.5), (.60, 14.)): q = bo + (dentro - bo) * w; P = sitio(q, hb - baja); V.append(P); hu.append(np.full(m, .30 * min(1, baja / 6)))
    for j in range(4): a0 = rim if j == 0 else nq + (j - 1) * m; b0 = nq + j * m; F += [(a0 + a, a0 + (a + 1) % m, b0 + (a + 1) % m, b0 + a) for a in range(m)]
    V, hu = np.concatenate(V), np.concatenate(hu); F = [tuple(f_) for f_ in F]; a, b, c_ = V[A([f_[:3] for f_ in F[:60]])].transpose(1, 0, 2); F = F if (np.cross(b - a, c_ - a) @ np.r_[no, 0]).mean() > 0 else [f_[::-1] for f_ in F]; return V, F, hu

# ------------------------------------------------------------------ mandíbula
def redondea(borde, veces=3):
    """[(y, z), ...] de la barbilla al lóbulo, con las esquinas suavizadas"""
    q = A(borde, float)
    for _ in range(veces): q = np.vstack([q[:1], np.stack([q[:-1] * .75 + q[1:] * .25, q[:-1] * .25 + q[1:] * .75], 1).reshape(-1, 2), q[-1:]])
    return q
def fuera_de(y, z, borde):
    """distancia, de perfil, al borde de la mandíbula: positiva por debajo y por detrás, negativa sobre la cara"""
    q = redondea(borde); p = np.stack([A(y, float), A(z, float)], 1); a, b = q[:-1], q[1:]; u = np.clip(((p[:, None] - a) * (b - a)).sum(-1) / ((b - a)**2).sum(-1), 0, 1); d = np.linalg.norm(p[:, None] - a - (b - a) * u[..., None], axis=-1).min(1)
    c = np.vstack([q, [(q[-1, 0], 2.2), (-1., 2.2), (-1., q[0, 1])]]); e = np.roll(c, -1, 0); cruza = (c[:, 1] > p[:, 1:]) != (e[:, 1] > p[:, 1:]); den = np.where(np.abs(e[:, 1] - c[:, 1]) < 1e-9, 1e-9, e[:, 1] - c[:, 1]); den_x = c[:, 0] + (p[:, 1:] - c[:, 1]) * (e[:, 0] - c[:, 0]) / den
    return np.where((cruza & (p[:, :1] < den_x)).sum(1) % 2 == 1, -d, d)
def afina(V, F, datos, elige):
    """parte en cuatro las caras que `elige(centros)` señale; las vecinas ganan el punto medio, así que no se abren grietas. `datos`: matrices por vértice (pesos, normales) que se promedian igual"""
    F = [tuple(f) for f in F]; si = elige(A([V[list(f)].mean(0) for f in F])); medio = {}; nuevos = []; n = len(V)
    for f, s_ in zip(F, si):
        if s_:
            for a, b in zip(f, f[1:] + f[:1]):
                k = (min(a, b), max(a, b))
                if k not in medio: medio[k] = n + len(nuevos); nuevos.append([a, b])
    if not nuevos: return V, F, datos
    centros = []; F2 = []; base = n + len(nuevos)
    for f, s_ in zip(F, si):
        m = [medio.get((min(a, b), max(a, b))) for a, b in zip(f, f[1:] + f[:1])]
        if s_: c = base + len(centros); centros.append(f); F2 += [(f[i], m[i], c, m[i - 1]) for i in range(len(f))]
        else: F2.append(tuple(x for a, b in zip(f, m) for x in ((a,) if b is None else (a, b))))
    nu = A(nuevos); crece = lambda X: np.concatenate([X, X[nu].mean(1), A([X[list(f)].mean(0) for f in centros])]); return crece(V), F2, [crece(X) for X in datos]
def mandibula(V, F, vale, borde, hunde=.0055, marca=.0010):
    """Da canto a la mandíbula: por fuera de `borde` la piel entra hacia el cuello y, detrás de la rama, deja el hueco que la separa de la oreja."""
    V = V.copy(); d = fuera_de(V[:, 1], V[:, 2], borde); lado = np.abs(V[:, 0]) > .018; q = A(borde, float); fr = paso(V[:, 1], q[0, 0] + .012, q[0, 0] + .034); sube = 1 - paso(V[:, 2], q[-1, 1], q[-1, 1] + .012); vale = vale & lado
    ed = np.unique(np.sort(np.concatenate([np.stack([A(f), np.roll(f, -1)], 1) for f in map(list, F)]), 1), axis=0); ed = ed[vale[ed[:, 0]] & vale[ed[:, 1]]]; k = np.where(vale, fr * sube * (1 - paso(np.abs(d), .012, .026)) * .55, 0); c = np.zeros(len(V)); np.add.at(c, ed[:, 0], 1); np.add.at(c, ed[:, 1], 1)
    for _ in range(14): s = np.zeros_like(V); np.add.at(s, ed[:, 0], V[ed[:, 1]]); np.add.at(s, ed[:, 1], V[ed[:, 0]]); V += (s / np.maximum(c, 1)[:, None] - V) * (k * (c > 2))[:, None]
    d = fuera_de(V[:, 1], V[:, 2], borde); m = fr * sube * vale; V[:, 0] += np.sign(V[:, 0]) * m * (marca * G(d, -.0035, .0045) - hunde * paso(d, -.0005, .0050) * (1 - paso(d, .013, .034))); return V
