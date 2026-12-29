import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import test from 'node:test';

const aqui = (r: string) => new URL(`../${r}`, import.meta.url), datos = readFileSync(aqui('src/inicio/datos.ts'), 'utf8'), pagina = readFileSync(aqui('combate.html'), 'utf8');
const publico = (r: string) => assert.ok(existsSync(aqui(`public/${r}`)), `falta three/public/${r}`);

test('cada personaje que se puede elegir tiene retrato', () => {
  const suyos = [...datos.slice(datos.indexOf('const HEROE'), datos.indexOf('const ICONO')).matchAll(/^ {2}(\w+): \{$/gm)].map(m => m[1] === 'errante' ? 'ronin' : m[1]); assert.ok(suyos.length >= 7);
  const creados = readdirSync(aqui('../salida/web')).filter(n => /^[a-z0-9_]+\.json$/.test(n)).map(n => n.slice(0, -5));
  for (const n of new Set([...suyos, ...creados])) publico(`retratos/${n}.jpg`);      // se hacen con npm run retratos
});
test('cada escenario tiene miniatura y cada especial su icono', () => {
  const modos = [...datos.matchAll(/\{ modo: '(\w+)'/g)].map(m => m[1]); assert.equal(modos.length, 7); for (const m of modos) publico(`inicio/${m}.jpg`);
  const estilos = datos.match(/const ICONO[^{]*\{([^}]*)\}/)![1]; for (const m of [...datos.matchAll(/icono: '(\w+)'/g), ...estilos.matchAll(/: '(\w+)'/g)]) publico(`habilidades/${m[1]}.webp`);
  for (const i of ['campana', 'viento', 'esquiva']) publico(`habilidades/${i}.webp`);
});
test('el juego se abre por la página de inicio y no carga el combate por su cuenta', () => {
  assert.match(pagina, /src="\/src\/inicio\/main\.ts"/); assert.doesNotMatch(pagina, /src="\/src\/combate\/main\.ts"/); assert.match(pagina, /<body class="en-inicio">/);
  assert.match(readFileSync(aqui('index.html'), 'utf8'), /location\.replace\('combate\.html' \+ location\.search/);
});
