//   node herramientas/equilibrio.mjs [partidas] [número de luchador, de 0 a 11: permite medirlos a la vez en varios procesos]
// Juega muchas partidas con un luchador automático y dice cuántas gana según sus reflejos. Sirve para ajustar vida y daño en reglas.ts.
import { OLEADAS, Partida, cuando } from '../src/combate/reglas.ts';
const DT = 1 / 120, N = Number(process.argv[2] ?? 40);
const cual = process.argv[3];
for (const [nombre, reflejo, para, salta, teclas = ['ligero']] of [['machaca sin esquivar', 0], ['esquiva la mitad', .5], ['esquiva casi todo', .9], ['para la mitad', .5, true], ['para casi todo', .9, true], ['solo salta', 0, false, 'siempre'], ['esquiva casi todo y entra saltando', .9, false, 'a veces'], ['machaca puños', 0, false, '', ['puno']], ['machaca patadas', 0, false, '', ['pie']], ['machaca técnicas', 0, false, '', ['tecnica']], ['esquiva casi todo, a puños y patadas', .9, false, '', ['puno', 'puno', 'pie', 'pie', 'tecnica']], ['para casi todo y mezcla espada y cuerpo', .9, true, '', ['ligero', 'puno', 'pie', 'tecnica']]].filter((_, i) => cual === undefined || i === Number(cual))) {
  let gana = 0, tiempo = 0, vida = 0; const cae = Array(OLEADAS.length + 1).fill(0);
  for (let k = 1; k <= N; k++) {
    const p = new Partida(k * 77), visto = new Set(); let t = 0, i = 0, pega = .3, tecla = 0, alza = 0, salto = 0;
    for (; t < 600 && p.fase !== 'victoria' && p.fase !== 'derrota'; t += DT, i++) {
      const o = { mx: 0, mz: 0, correr: false, guardia: false }, r = p.vivos().sort((a, b) => Math.hypot(a.x - p.yo.x, a.z - p.yo.z) - Math.hypot(b.x - p.yo.x, b.z - p.yo.z))[0];
      if (r) {
        const dx = r.x - p.yo.x, dz = r.z - p.yo.z, d = Math.hypot(dx, dz); if (p.rendidoCerca()) o.fuerte = true; else if (alza > 0) { } else if (salta === 'siempre' && d < 6) o.saltar = true; else if (salta && d > 2.4 && d < 6 && p.aguante > 70 && t > salto) { o.saltar = true; salto = t + 8; } else if (d > (teclas[0] === 'ligero' ? 1.7 : 1.4)) { o.mx = dx / d; o.mz = dz / d; } else if (p.aguante > (reflejo ? 30 : 0) && (pega -= DT) < 0) { o[teclas[tecla++ % teclas.length]] = true; pega = .16 + p.azar() * .2; }
        for (const e of p.vivos()) e.ataque?.golpes.forEach((g, j) => { const q = `${e.id}:${e.serie}:${j}`; if (cuando(e.ataque.curva, g.desde) - e.t < .16 && g.desde > e.tClip && !visto.has(q)) { visto.add(q); if (p.azar() < reflejo) { if (para && !e.ataque.rojo) alza = .16; else o.esquivar = true; } } });
      }
      o.guardia = (alza -= DT) > 0; if (o.guardia) for (const x of teclas) o[x] = false; p.paso(DT, o); p.recoge();
    }
    if (p.fase === 'victoria') { gana++; tiempo += t; vida += p.yo.vida; } else cae[p.oleada]++;
  }
  console.log(`${nombre}: gana ${gana} de ${N}` + (gana ? `, en ${(tiempo / gana).toFixed(0)} s y con ${(vida / gana).toFixed(0)} de vida` : '') + `. Cae en las oleadas 1 a ${OLEADAS.length}: ${cae.slice(1).join(', ')}`);
}
