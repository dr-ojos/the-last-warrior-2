// Solo para desarrollo: hojas de contactos para juzgar posturas y movimientos. Se usa desde la consola: (await combate.estudio()).poses(...)
import * as THREE from 'three';
import type { Orden } from './reglas';
/* eslint-disable @typescript-eslint/no-explicit-any */
export function estudio(c: any) {
  const quieto = (): Orden => ({ mx: 0, mz: 0, correr: false, guardia: false });
  const hoja = (cols: number, filas: number) => { document.getElementById('hoja')?.remove(); const s = document.createElement('canvas'), W = 1600, H = 1200; s.width = W; s.height = H; s.id = 'hoja'; s.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:99'; const x = s.getContext('2d')!, w = W / cols, h = H / filas; document.body.append(s);
    return (k: number, texto: string, zoom: number) => { const g = c.mundo.pintor.domElement, r = Math.min(g.width / w, g.height / h) * zoom, sw = w * r, sh = h * r, X = k % cols * w, Y = Math.floor(k / cols) * h; x.drawImage(g, (g.width - sw) / 2, (g.height - sh) / 2, sw, sh, X, Y, w, h); x.fillStyle = '#fff'; x.font = '15px sans-serif'; x.fillText(texto, X + 6, Y + 18); }; };
  const mira = (o: number[], a: number[]) => { const k = c.mundo.camara; k.position.set(o[0], o[1], o[2]); k.lookAt(a[0], a[1], a[2]); k.updateMatrixWorld(); c.mundo.pinta(); };
  return {
    /** posturas sueltas: [clip, segundo, cámara, punto al que mira] */
    poses(lista: [string, number, number[]?, number[]?][], cols: number, zoom = .8) {
      const pon = hoja(cols, Math.ceil(lista.length / cols)); c.manual(true); c.empieza(); for (let i = 0; i < 10; i++) c.avanza(1 / 60, quieto()); const l = c.p.yo; l.x = l.z = 0; const f = c.figuras.get(l.id);
      lista.forEach(([clip, t, o = [0, 1.3, 4.6], a = [0, .9, 0]], k) => { f.cuerpo.olvida(); for (let i = 0; i < 3; i++) f.sigue({ ...l, clip, tClip: t, giro: 0, serie: k + 100, estado: 'esquiva', t: 0, ritmo: 0, v: 0 }, 1 / 60 + (i ? 0 : 1), false); c.mundo.escena.updateMatrixWorld(); mira(o, a); pon(k, `${clip} ${t.toFixed(2)}`, zoom); });
    },
    /** un clip sobre fondo claro, con un rival quieto a `d` metros: una fila por cámara */
    ficha(clip: string, tiempos: number[], camaras: number[][] = [[3.4, 1.3, .9], [-2.2, 1.6, 3.4]], d = 1.15, quien = 'recluta', /** `true`: como en pleno golpe, con el arma cogida como al pelear */ pelea = false, zoom = .62, alto = .95) {
      c.manual(true); const pinta = c.mundo.pintor, e = new THREE.Scene(); e.background = new THREE.Color('#aab0bd'); e.add(new THREE.HemisphereLight('#ffffff', '#8890a0', 2.2)); const sol = new THREE.DirectionalLight('#ffffff', 2.6); sol.position.set(3, 5, 3); e.add(sol, new THREE.GridHelper(6, 12, '#555', '#888'));
      const f = c.taller.crea(quien), r = d ? c.taller.crea('veterano') : undefined, l = { ...c.p.yo, x: 0, z: 0, y: 0, giro: 0, clip, estado: pelea ? 'ataque' : 'esquiva', t: 0, ritmo: 0, v: 0, tipo: quien, ataque: pelea ? Object.values(c.ATAQUES).find((a: any) => a.clip === clip) : undefined }; e.add(f.raiz); if (r) { e.add(r.raiz); r.sigue({ ...l, z: d, giro: Math.PI, clip: 'Sword_Idle', tClip: .2 }, 1, false); }
      const pon = hoja(tiempos.length, camaras.length), k = new THREE.PerspectiveCamera(32, pinta.domElement.width / pinta.domElement.height, .1, 50);
      camaras.forEach((o, j) => tiempos.forEach((t, i) => { f.cuerpo.olvida(); for (let n = 0; n < 3; n++) f.sigue({ ...l, tClip: t, serie: j * 100 + i }, n ? 1 / 60 : 1, false); k.position.set(o[0], o[1], o[2]); k.lookAt(0, alto, .35); pinta.render(e, k); pon(j * tiempos.length + i, `${clip} ${t.toFixed(2)}`, zoom); })); f.suelta(); r?.suelta();
    },
    /** Recorre los golpes que empiezan por `prefijo` y dice cuánto baja el arma del suelo (metros@segundo) y qué partes del cuerpo toca (puntos en contacto, el peor segundo, y desde cuándo hasta cuándo). */
    roce(quien: string, prefijo: string) {
      c.manual(true); const f = c.taller.crea(quien), V = THREE.Vector3, casilla = (w: THREE.Vector3) => `${Math.floor(w.x / .04)},${Math.floor(w.y / .04)},${Math.floor(w.z / .04)}`, arma: THREE.Vector3[] = [], rig: Record<string, { b: THREE.Bone; p: THREE.Vector3[] }> = {}; f.espada.updateWorldMatrix(true, true); const inv = f.espada.matrixWorld.clone().invert();
      f.espada.traverse((o: any) => { if (!o.isMesh || o.material.name?.startsWith('neon')) return; const p = o.geometry.attributes.position, m = inv.clone().multiply(o.matrixWorld); for (let i = 0; i < p.count; i += 3) arma.push(new V().fromBufferAttribute(p, i).applyMatrix4(m)); });
      f.raiz.traverse((o: any) => { if (!o.isSkinnedMesh) return; const { position: p, skinIndex: si, skinWeight: sw } = o.geometry.attributes; for (let i = 0; i < p.count; i += 6) { const b = o.skeleton.bones[si.getX(i)]; if (sw.getX(i) < .95 || !/head|clavicle|upperarm|thigh|spine_0[23]|calf/.test(b.name)) continue; (rig[b.name] ??= { b, p: [] }).p.push(new V().fromBufferAttribute(p, i).applyMatrix4(o.bindMatrix).applyMatrix4(o.skeleton.boneInverses[si.getX(i)])); } });
      const sale = Object.entries(c.ATAQUES as Record<string, any>).filter(([n]) => n.startsWith(prefijo)).map(([n, a]) => { let hondo = [9, 0]; const r: Record<string, number[]> = {}, pisa: string[] = [];
        for (let t = 0; t <= a.fin; t += .03) { f.cuerpo.olvida(); for (let k = 0; k < 3; k++) f.sigue({ ...c.p.yo, x: 0, z: 0, y: 0, giro: 0, estado: 'ataque', t: 0, ritmo: 0, v: 0, tipo: quien, ataque: a, nombreAtaque: n, clip: a.clip, tClip: t, serie: 1000 + Math.round(t * 100) }, k ? 1 / 60 : 1, false); f.raiz.updateMatrixWorld(true);
          const toca = new Set<string>(); let bajo = 9; for (const p of arma) { const w = p.clone().applyMatrix4(f.espada.matrixWorld); bajo = Math.min(bajo, w.y); toca.add(casilla(w)); } if (bajo < hondo[0]) hondo = [bajo, t]; if ([a.suelo, ...a.suelos ?? []].some(x => x && Math.abs(x[0] - t) < .016)) pisa.push(`${bajo.toFixed(2)}@${t.toFixed(2)}`);
          for (const h in rig) { const q = rig[h].p.filter(p => toca.has(casilla(p.clone().applyMatrix4(rig[h].b.matrixWorld)))).length; if (q > 4) { const e = r[h] ??= [0, 0, +t.toFixed(2), 0]; if (q > e[0]) { e[0] = q; e[1] = +t.toFixed(2); } e[3] = +t.toFixed(2); } } }
        return `${n}: baja a ${hondo[0].toFixed(2)}@${hondo[1].toFixed(2)}${pisa.length ? `, al clavarse ${pisa.join(' ')}` : ''} ${JSON.stringify(r)}`; }); f.suelta(); return sale.join('\n');
    },
    /** el juego real, cuadro a cuadro */
    tira(cols: number, filas: number, cada: number, prepara: (c: any) => void, orden: (n: number, c: any) => Partial<Orden>, camara?: (c: any) => [number[], number[]], zoom = .8, dt = 1 / 60) {
      const pon = hoja(cols, filas); c.manual(true); prepara(c); let n = 0; for (let k = 0; k < cols * filas; k++) { for (let i = 0; i < cada; i++) c.avanza(dt, { ...quieto(), ...orden(n++, c) }); if (camara) mira(...camara(c)); const l = c.p.yo, r = c.p.rivales[0]; pon(k, `${l.nombreAtaque ?? l.estado} ${l.tClip.toFixed(2)} / ${r?.nombreAtaque ?? r?.estado ?? ''}`, zoom); }
    },
    /** comprueba el movimiento en el juego real: pies que patinan o se hunden, y tirones de una articulación entre dos fotogramas */
    mide(...cuales: string[]) {
      const una = (nombre: string, d: number, orden: (i: number) => Partial<Orden>, n: number) => {
        if (cuales.length && !cuales.includes(nombre)) return '';
        c.manual(true); this.duelo(c, d); if (d > 4) Object.assign(c.p.yo, { x: 0, z: -5 }); const f = c.figuras.get(c.p.yo.id), h = (x: string) => f.raiz.getObjectByName(x), V = c.mundo.camara.position.constructor, patina: number[] = [], giros: Record<string, any[]> = {}; let hondo = 0, tiron = 0, donde = '', antes: any[] = [], fijo = [false, false];
        for (let i = 0; i < n; i++) {
          c.avanza(1 / 60, { ...quieto(), ...orden(i) }); f.raiz.updateMatrixWorld(true); const helado = c.p.pausa > 0, p = ['ball_l', 'ball_r'].map(x => h(x).getWorldPosition(new V()));
          p.forEach((x, k) => { hondo = Math.min(hondo, x.y - .009); const q = f.cuerpo.pies[k], si = q.clavado && q.paso < 0; if (si && fijo[k]) patina.push(Math.hypot(x.x - antes[k].x, x.z - antes[k].z) * 60); fijo[k] = si; }); antes = p;
          for (const x of ['thigh_l', 'calf_l', 'thigh_r', 'calf_r', 'upperarm_r', 'lowerarm_r', 'spine_02', 'pelvis', 'head']) { const q = h(x).quaternion.clone(), g = giros[x] ??= []; g.push(helado ? null : q); const [a, b] = g.slice(-3); if (g.length > 2 && a && b && !helado) { const s = Math.abs(b.angleTo(q) - a.angleTo(b)) * 57.3; if (s > tiron) { tiron = s; donde = `${x} ${i} ${c.p.yo.nombreAtaque ?? c.p.yo.estado} ${c.p.yo.tClip.toFixed(2)}`; } } }
        }
        patina.sort((a, b) => a - b); return `${nombre}: patina ${(patina[patina.length >> 1] ?? 0).toFixed(3)} (p95 ${(patina[Math.floor(patina.length * .95)] ?? 0).toFixed(2)}) m/s, se hunde ${(-hondo * 100).toFixed(1)} cm, tirón ${tiron.toFixed(0)}° en ${donde}`;
      };
      const gira = (r: number) => (i: number) => ({ mx: Math.sin(i / r), mz: Math.cos(i / r) });
      return [una('andar', 6, () => ({ mz: .3 }), 200), una('trotar', 6, gira(60), 240), una('correr', 6, i => ({ ...gira(45)(i), correr: true }), 240), una('quieto', 6, () => ({}), 200), una('arrancar y parar', 6, i => i % 60 < 30 ? { mz: i % 120 < 60 ? 1 : -1 } : {}, 360), una('ligeros', 1.6, i => ({ ligero: i % 10 === 0 }), 240), una('fuertes', 1.6, i => ({ fuerte: i % 10 === 0 }), 300), una('puños', 1.6, i => ({ puno: i % 10 === 0 }), 240), una('patadas', 1.6, i => ({ pie: i % 10 === 0 }), 300), una('técnicas', 1.6, i => ({ tecnica: i % 100 === 0 }), 300), una('guardia y voltereta', 3, i => ({ guardia: i % 120 < 40, esquivar: i % 120 === 60, mx: 1 }), 240)].filter(Boolean).join('\n');
    },
    /** un rival quieto delante, para mirar golpes */
    duelo(c: any, d = 1.5, vida = 900) { c.empieza(); for (let i = 0; i < 100; i++) c.avanza(1 / 60, quieto()); const p = c.p, r = p.rivales[0]; Object.assign(p.yo, { x: 0, z: 0, giro: Math.PI / 2 }); c.mundo.giro = Math.PI * .95; c.mundo.alto = .16; for (let i = 0; i < 30; i++) { Object.assign(r, { x: d, z: 0, giro: -Math.PI / 2, espera: 99, vida, vidaMax: vida, puesto: Math.PI / 2, v: 0 }); c.avanza(1 / 60, quieto()); } }
  };
}
