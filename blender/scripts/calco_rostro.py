"""Ajusta el óvalo de la cara al contorno de una lámina: proyecta la cabeza con la postura y la cámara calcadas y corrige sus anchuras hasta que los
dos bordes, el lejano y el de la mandíbula cercana, pasan por los píxeles anotados en `contorno` del .json. Guarda el resultado en `molde.ovalo`.
Uso: Blender -b -P calco_rostro.py -- <cuerpo.blend> <lamina.json>"""
import json, os, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import calco_lamina as cl, rostro
blend, datos = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=blend); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); c = next(o for o in bpy.data.objects if o.type == 'MESH' and 'head' in o.vertex_groups); me = c.data
H = {b.name: np.array(b.head_local) for b in rig.data.bones}; L = cl.Lamina(datos, H, {b.name: b.parent.name if b.parent else None for b in rig.data.bones}); d = json.load(open(datos)); con, molde = d['contorno'], d['molde']
V = np.array([v.co for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; h = c.vertex_groups['head'].index; cab = np.array([any(g.group == h and g.weight > .5 for g in v.groups) for v in me.vertices]); m = rostro.mide(V, F, cab); ba = m['base']
d.pop('cabeza', None); L.d = d; L.ajusta(); R0 = L.R['head'].copy(); ALT = np.array([0, .010, .022, .036, .054]); ESC = np.r_[np.full(3, 4.), np.full(len(ALT), .08), .010]      # cuánto vale una unidad de cada incógnita
def ve(P, R): Q = L.P['head'] + (P - L.H['head']) @ R.T - L.ojo; return np.stack([L.cx + L.f * Q[:, 0] / Q[:, 1], L.cy - L.f * Q[:, 2] / Q[:, 1]], 1), Q
def abre(x): x = x * ESC; return x[:3], dict(sube=round(float(x[-1]), 4), ancho=[[float(a), round(float(b), 4)] for a, b in zip(ALT, x[3:-1])])
def resto(x, dibuja=False):
    g, ov = abre(x); N, sob, (pv, pf) = rostro.moldea(V, F, cab, alturas=m, **{**molde, 'ovalo': ov}); R = R0 @ cl.rot(np.radians(g)); ix = np.flatnonzero(cab & (N[:, 2] > ba - .012) & (N[:, 1] < .012)); r = {a: i for i, a in enumerate(ix)}; caras = [[r[i] for i in f] for f, s in zip(F, sob) if not s and all(i in r for i in f)]
    P = np.vstack([N[ix], pv]); caras += [[i + len(ix) for i in f] for f in pf]; p, Q = ve(P, R)
    ar = {}                                                # el borde de la mandíbula: arriba mira a la cámara y abajo no
    for f in caras:
        a, b, c_ = Q[f[0]], Q[f[1]], Q[f[2]]; n = np.cross(b - a, c_ - a) @ a < 0; y = p[f, 1].mean()
        for i, j in zip(f, f[1:] + f[:1]): ar.setdefault((min(i, j), max(i, j)), []).append((n, y))
    bo = np.array([(p[i] + p[j]) / 2 for (i, j), v in ar.items() if len(v) == 2 and v[0][0] != v[1][0] and (v[0][1] < v[1][1]) == v[0][0]]); lejos, cerca = [], []
    def liso(u, v, x, s): w = np.exp(-((u - x) / s)**2); return (w @ v) / w.sum() if w.sum() > .3 else np.nan
    filas = np.arange(335, 402, 1.); mx = np.array([p[np.abs(p[:, 1] - y) < 1.5, 0].max(initial=300) for y in filas]); lejos = [np.interp(y, filas, mx) - x for x, y in con['lejos']]
    k = (bo[:, 0] < 492) & (bo[:, 1] > 345); cerca = [liso(bo[k, 0], bo[k, 1], x, 2.) - y for x, y in con['cerca']]
    ma = ve(np.array([[s * .0306, -.1330, m['ojos']] for s in (-1, 1)] + [[0, -.1450, m['boca']], [0, -.1520, m['nariz'] - .003]]), R)[0] - np.array(con['rasgos'])
    if dibuja: print('LEJOS', np.round(lejos, 1).tolist(), 'CERCA', np.round(cerca, 1).tolist(), 'RASGOS', ma.round(1).tolist())
    return np.concatenate([np.nan_to_num(lejos), np.clip(np.nan_to_num(cerca, nan=6.), -14, 14) * .8, ma.ravel() * .45, x * .9])
x = np.zeros(len(ESC)); r = resto(x, True); lam = .05
for vez in range(7):
    J = np.stack([(resto(x + e) - r) / .12 for e in np.eye(len(x)) * .12], 1)
    for _ in range(4):
        dx = np.linalg.solve(J.T @ J + lam * np.eye(len(x)), -J.T @ r); r2 = resto(x + dx)
        if r2 @ r2 < r @ r: x, r, lam = x + dx, r2, lam / 4; break
        lam *= 6
    else: break
    print('CALCO', vez, round(float(r @ r), 1))
g, ov = abre(x); resto(x, True); d['cabeza'] = [round(float(v), 2) for v in g]; d['molde']['ovalo'] = ov; json.dump(d, open(datos, 'w'), ensure_ascii=False, indent=1); print('OVALO', d['cabeza'], ov)
