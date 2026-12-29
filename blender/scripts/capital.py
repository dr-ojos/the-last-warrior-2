"""Ryūkyō, la Capital del Dragón: de la montaña de la senda a una ciudad como Tokio, de la tarde a la noche de neón.
Uso: sh taller.sh capital [datos|texturas|modelos]...   (sin nada, las tres partes)
Mismo formato que La Senda del Dragón, en three/public/capital y salida/entornos/capital.*"""
import json, math, os, pickle, hashlib, subprocess, sys, tempfile
import bpy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
partes = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])] or ['datos', 'texturas', 'modelos']; sys.argv = [*sys.argv[:1], '--', 'nada']
if not os.path.exists(f'{RAIZ}/salida/entornos/dragon_estatuas.npz'): subprocess.run([bpy.app.binary_path, '-b', '--python-exit-code', '1', '-P', f'{AQUI}/dragon_estatuas.py'], check=True, stdout=subprocess.DEVNULL)
import dragon_base as B
B.NOMBRE = 'capital'; B.WEB = f'{RAIZ}/three/public/capital'; os.makedirs(B.WEB, exist_ok=True)
import capital_kit, capital_relieve, capital_texturas, capital_trazado
B.CENTRO = capital_relieve.CENTRO; B.CAPAS_WEB = capital_texturas.PRIMERA + len(capital_texturas.NUEVAS)
from dragon_base import *
from mundo_base import *
from mundo_kit import CAPA, PIEZAS


def relieve():
    h = hashlib.sha1(b''.join(open(f'{AQUI}/{n}.py', 'rb').read() for n in ('mundo_base', 'capital_relieve'))).hexdigest()[:16]; ruta = f'{tempfile.gettempdir()}/capital-relieve-{h}.pkl'
    if os.path.exists(ruta): return pickle.load(open(ruta, 'rb'))
    m = capital_relieve.construye(); pickle.dump(m, open(ruta, 'wb'), 4); return m


def usadas(t):
    """solo viajan las piezas que aparecen, con sus copias ligeras"""
    n = list(PIEZAS); q = {n[f[0]] for f in t.filas} | {'dragon', 'tren', 'zepelin'}
    for tipo, *_ in t.plantas: q |= {k for k in (tipo, f'{tipo}_1', f'{tipo}_2') if k in PIEZAS}
    q |= {k + '_l' for k in q if k + '_l' in PIEZAS}; return {k: p for k, p in PIEZAS.items() if k in q}


def datos():
    m = relieve(); dice('relieve'); t = capital_trazado.compone(m, PIEZAS); h = m['h']; dice('trazado', len(t.filas), 'piezas', len(t.plantas), 'plantas'); todas = list(PIEZAS); kit = usadas(t); cat = catalogo(kit); nombres = {n: i for i, n in enumerate(kit)}
    guarda('alturas', delta(np.clip(np.round((h + 100) * 100), 0, 65535))); guarda('nivel', delta(np.clip(np.round((m['nivel'] + 100) * 100), 0, 65535))); sdf = lambda d, k=16: np.clip(np.round(128 + d * k), 0, 255).astype(np.uint8)
    guarda('trazos', np.stack([sdf(t.urbana), sdf(m['camino']), sdf(t.losa), sdf(t.plaza_)], 0)); guarda('suelos', np.stack([(t.sombra * 255).astype(np.uint8), (t.campo.astype(np.float32) * 255).astype(np.uint8), np.clip(m['cap'] / 7 * 255, 0, 255).astype(np.uint8), sdf(m['agua'], 8)], 0))
    f = np.clip(np.round(m['flujo'] * 100 + 128), 0, 255).astype(np.uint8); guarda('flujo', f[:, ::2, ::2]); L = t.luces() * .34; guarda('luces', np.moveaxis((np.sqrt(np.clip(difumina(L, 1) / 4, 0, 1)) * 255).astype(np.uint8), 2, 0)); dice('luces', t.n_luces)
    A = lambda e, s: tuple(capital_relieve.a_juego(e, s)); a = np.array(t.filas, np.float64); x, z = A(a[:, 1], a[:, 2]); P = np.column_stack([[nombres[todas[int(k)]] for k in a[:, 0]], x, a[:, 3], z, a[:, 4], a[:, 5], a[:, 6], a[:, 7], a[:, 8]]).astype('<f4'); guarda('piezas', P)
    r = np.random.default_rng(77); B = np.zeros(len(t.plantas), np.dtype([('t', 'u1'), ('g', 'u1'), ('k', 'u1'), ('q', 'u1'), ('x', '<u2'), ('z', '<u2')])); especies = []; indice = {}
    for j, (tipo, e, s, k, az) in enumerate(t.plantas):
        n = str(tipo); n = n if n in nombres else f'{n}_{1 + int(az * 2)}' if f'{n}_2' in nombres else f'{n}_1'
        if n not in indice: indice[n] = len(especies); especies.append([nombres[n], nombres.get(n + '_l', nombres[n])])
        B[j] = (indice[n], int(r.integers(256)), min(255, int(k * 128)), int(r.integers(256)), int((s + LADO / 2) * 16), int((LADO / 2 - e) * 16))
    celda = (B['z'] >> 10).astype(int) * 64 + (B['x'] >> 10); guarda('naturaleza', np.bincount(celda, minlength=4096).astype('<u4').tobytes() + B[np.argsort(celda, kind='stable')].tobytes())
    q = np.array(t.perfil); x, z = A(q[:, 0], q[:, 1]); guarda('perfil', np.column_stack([x, q[:, 2], z, q[:, 3:]]).astype('<f4').tobytes())      # los edificios altos, para dibujar la ciudad a lo lejos
    c1 = lambda v: round(float(v), 2); aqui = lambda e, s: [c1(v) for v in A(e, s)]; R = m['ruta']
    zonas = [dict(id=k, nombre=n, x=aqui(p[0][0], p[0][1])[0], z=aqui(p[0][0], p[0][1])[1], r=160, y=c1(t.alto(*p[0][:2]))) for k, n, _, p in capital_relieve.CAPITULOS]
    batallas = [dict(nombre=n, x=aqui(e, s)[0], z=aqui(e, s)[1], r=c1(r_), rivales=v, y=c1(t.alto(e, s) if y is None else y)) for n, e, s, r_, v, y in t.batallas]
    caminos = [dict(nombre=n, r=l['radio'], p=[aqui(*q[:2]) for q in l['puntos'][::3]] + [aqui(*l['puntos'][-1][:2])]) for n, l in m['lineas'].items()]
    X = t.extra; tri = lambda p: [*aqui(p[0], p[1]), c1(p[2])]
    senda = dict(ruta=[[*aqui(R['e'][i], R['s'][i]), c1(R['y'][i]), round(float(R['cap'][i]), 3)] for i in range(0, len(R['e']), 3)], largo=c1(R['d'][-1]), capitulos=[dict(id=k, nombre=n) for k, n, _, _ in capital_relieve.CAPITULOS], descansos=[dict(nombre=q[0], x=aqui(q[1], q[2])[0], z=aqui(q[1], q[2])[1], y=c1(q[3])) for q in X['descansos']], sellos=[dict(nombre=q[0], x=aqui(q[1], q[2])[0], z=aqui(q[1], q[2])[1], y=c1(q[3])) for q in X['sellos']],
                 vientos=[dict(de=tri(q['de']), a=tri(q['a']), alto=q['alto']) for q in X['vientos']], amuletos=[tri(q) for q in X['amuletos']], puerta=[*aqui(*X['puerta'][:2]), X['puerta'][2], c1(X['puerta'][3])], explanadas=[c[0] for c in capital_relieve.COMBATES], cascadas=[dict(a=tri(c['a']), b=tri(c['b']), ancho=c1(c['a'][3])) for c in m['cascadas']], cumbre=capital_relieve.CUMBRE[2], paisaje='capital')
    with open(f'{WEB}/mundo.json', 'w') as f: json.dump(dict(lado=LADO, paso=PASO, n=N, centro=list(capital_relieve.CENTRO), mar=0, viejo=[9000, 9001, 9000, 9001], bocas=[], capas=dict(total=CAPAS_WEB, hojas=PRIMERA_HOJA, suelos=PRIMER_SUELO, lado=LADO_CAPA), piezas=cat, especies=especies, zonas=zonas, batallas=batallas, caminos=caminos, senda=senda), f, ensure_ascii=False, separators=(',', ':'))
    with open(f'{SALIDA}/capital_colocacion.json', 'w') as f: json.dump(dict(ejes='metros, Y arriba; giro en radianes alrededor de Y', piezas=[[cat[int(q[0])]['n'], *(round(float(v), 3) for v in q[1:8])] for q in P]), f, separators=(',', ':'))
    png(f'{SALIDA}/capital_alturas.png', np.clip(np.round((h + 100) * 100), 0, 65535).astype(np.uint16)); mapa(m, t); pickle.dump((h[::4, ::4], m['camino'][::4, ::4], m['cap'][::4, ::4], kit.keys() and list(kit)), open(f'{tempfile.gettempdir()}/capital-terreno.pkl', 'wb'), 4)
    print(f'ARENA capital: ruta de {R["d"][-1]:.0f} m, {len(P)} piezas, {len(B)} plantas y rocas, {len(batallas)} combates, {len(capital_relieve.COMBATES)} en explanadas, {len(X["sellos"])} sellos, {len(X["descansos"])} descansos')


def mapa(m, t):
    """Plano nocturno: la sierra en tinta violeta y la ciudad con sus calles encendidas."""
    h = m['h']; gy, gx = np.gradient(difumina(h, 2), PASO); luz = np.clip((.62 - gx * .5 - gy * .5) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.15, .2, 1.25)[..., None]; k = np.clip(h / 260, 0, 1)[..., None]; c = (np.array([.16, .20, .30]) * (1 - k) + np.array([.50, .40, .56]) * k) * (.4 + .7 * luz); c = mezcla(c, np.array([.30, .22, .34]), (t.sombra * .6)[..., None])
    w = (m['nivel'] > h + .05)[..., None]; c = np.where(w, np.array([.07, .12, .24]), c); orilla = np.abs(difumina(w[..., 0].astype(np.float32), 2) - .5) < .22; c[orilla] = (.24, .60, .72); casas = np.zeros((N, N), np.float32)
    for f in t.filas:
        n = list(PIEZAS)[f[0]]
        if n in capital_kit.MEDIDAS: a, b, H = capital_kit.MEDIDAS[n]; q = t.cuadro(f[1], f[2], a - 1, b - 1, f[4]); casas[ventana(*q)] = .35 + min(.65, H / 150)
    b = t.campo[..., None]; c = np.where(b, np.array([.12, .13, .22]), c); c = np.where((casas > 0)[..., None], np.array([.22, .22, .38]) + casas[..., None] * np.array([.26, .16, .30]), c); c = np.where((t.urbana < 0)[..., None], np.array([.62, .44, .30]), c); c = np.where(((m['camino'] < 1.0) | (t.via < 5))[..., None], np.array([1., .74, .36]), c); c = np.where((t.plaza_ < 0)[..., None], np.array([.95, .34, .46]), c); a = np.clip(c[:2048, :2048], 0, 1); a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; imagen(f'{WEB}/mapa.webp', a, 86)


def texturas():
    C, R = capital_texturas.capas(); dice('capas', len(C)); filas = math.ceil(len(C) / 4); L = LADO_CAPA
    for nombre, H, q in (('color', C, 88), ('relieve', R, 90)):
        a = np.zeros((filas * L, 4 * L, H[0].shape[2]), np.float32); a[..., -1] = 1
        for k, c in enumerate(H): a[k // 4 * L:(k // 4 + 1) * L, k % 4 * L:(k % 4 + 1) * L] = c[..., :a.shape[2]]
        imagen(f'{WEB}/{nombre}.webp', a, q)


def modelos(): exporta(capital_texturas.capas(), PIEZAS, pickle.load(open(f'{tempfile.gettempdir()}/capital-terreno.pkl', 'rb')))


for p in partes: {'datos': datos, 'texturas': texturas, 'modelos': modelos}[p]()
