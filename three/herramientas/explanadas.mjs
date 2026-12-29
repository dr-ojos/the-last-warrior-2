//   node herramientas/explanadas.mjs [partidas] [número de combate, de 0 a 8: permite medirlos a la vez] [héroe] [capital] [apartados: los combates de los caminos apartados de la senda]
// Un luchador automático pelea en cada explanada de La Senda del Dragón (o de la Capital, con «capital»), y en la cumbre, entrando con toda la vida. Dice cuántas gana según sus reflejos.
import { readFile } from 'node:fs/promises';
import { cargaMundo } from '../src/combate/mundo-datos.ts';
import { Dragon } from '../src/combate/dragon.ts';
import { RELATO_CAPITAL } from '../src/combate/capital.ts';
import { HEROES, cuando } from '../src/combate/reglas.ts';
const lugar = process.argv.includes('capital') ? 'capital' : 'dragon', relato = lugar === 'capital' ? RELATO_CAPITAL : undefined;
const t = await cargaMundo(async n => { const b = await readFile(new URL(`../public/${lugar}/${n}`, import.meta.url)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }), S = t.indice.senda;
const N = Number(process.argv[2] ?? 30), cual = /^\d+$/.test(process.argv[3] ?? '') ? process.argv[3] : undefined, heroe = process.argv.find(x => x in HEROES) ?? 'guerrero', DT = 1 / 120, sitios = process.argv.includes('apartados') ? t.indice.batallas.map(b => b.nombre).filter(n => ['Muelle de la Sal', 'Bambú de los Susurros', 'Pabellón de la Luna', 'Campana del Monasterio', 'Patio de la Grulla Negra', 'Guardia del Zorro', 'Isla de los Vientos', 'Campo de las Mil Espadas', 'Torre de las Estrellas'].includes(n)) : [...S.explanadas, 'Cumbre'], todas = t.indice.batallas.map(b => b.nombre);
for (const [n, sitio] of sitios.entries()) {
  if (cual !== undefined && Number(cual) !== n) continue; const sal = [];
  for (const [nombre, reflejo, para] of [['machaca', 0], ['esquiva la mitad', .5], ['esquiva casi todo', .9], ['para casi todo', .9, true]]) {
    let gana = 0, vida = 0, tiempo = 0;
    for (let k = 1; k <= N; k++) {
      const b = t.indice.batallas.find(q => q.nombre === sitio), p = new Dragon(k * 77, t, { descanso: 0, vistos: [0], vencidos: todas.filter(q => q !== sitio), sellos: S.sellos.map(s => s.nombre), amuletos: [] }, relato).encarna(heroe), visto = new Set(); let s = 0, i = 0, alza = 0;
      p.planta(p.yo, b ? { x: b.x, z: b.z, y: b.y } : { x: 4, z: 0, y: S.cumbre }); const fin = () => b ? p.vencidos.has(sitio) : p.fase === 'victoria';
      for (; s < 400 && !fin() && p.yo.estado !== 'muerto'; s += DT, i++) {
        const o = { mx: 0, mz: 0, correr: false, guardia: false }, r = p.vivos().sort((a, c) => Math.hypot(a.x - p.yo.x, a.z - p.yo.z) - Math.hypot(c.x - p.yo.x, c.z - p.yo.z))[0];
        if (r) { const dx = r.x - p.yo.x, dz = r.z - p.yo.z, d = Math.hypot(dx, dz); if (p.rendidoCerca()) o.fuerte = true; else if (alza > 0) { /* en guardia */ } else if (d > 1.7) { o.mx = dx / d; o.mz = dz / d; } else if (p.aguante > (reflejo ? 30 : 0) && i % 30 === 0) o.ligero = true;
          for (const e of p.vivos()) e.ataque?.golpes.forEach((g, j) => { const q = `${e.id}:${e.serie}:${j}`; if (cuando(e.ataque.curva, g.desde) - e.t < .16 && g.desde > e.tClip && !visto.has(q)) { visto.add(q); if (p.azar() < reflejo) { if (para && !e.ataque.rojo) alza = .16; else o.esquivar = true; } } }); }
        o.guardia = (alza -= DT) > 0; if (o.guardia) o.ligero = false; p.paso(DT, o); p.recoge(); p.recogeHechos();
      }
      if (fin()) { gana++; vida += p.yo.vida; tiempo += s; }
    }
    sal.push(`${nombre} ${gana}/${N}${gana ? ` (${(tiempo / gana).toFixed(0)} s, ${(vida / gana).toFixed(0)} de vida)` : ''}`);
  }
  console.log(`${sitio}: ${sal.join(' · ')}`);
}
