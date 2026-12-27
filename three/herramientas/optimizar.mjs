// Aligera un .glb para la web: npm run optimizar -- ../salida/personajes/guerrero.glb   ->   ../salida/web/guerrero.glb
import { execFileSync } from 'node:child_process';
import { mkdirSync, statSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const aqui = dirname(fileURLToPath(import.meta.url)), destino = resolve(aqui, '../../salida/web'), archivos = process.argv.slice(2);
if (!archivos.length) { console.error('Uso: npm run optimizar -- <archivo.glb> [...]'); process.exit(1); }
mkdirSync(destino, { recursive: true });
for (const a of archivos) {
  const sale = join(destino, basename(a)), mb = f => (statSync(f).size / 1e6).toFixed(2) + ' MB';
  // sin simplificar, unir ni aplanar: conserva huesos, nombres y silueta
  execFileSync(resolve(aqui, '../node_modules/.bin/gltf-transform'), ['optimize', a, sale, '--compress', 'meshopt', '--texture-compress', 'webp', '--simplify', 'false', '--join', 'false', '--flatten', 'false', '--palette', 'false'], { stdio: ['ignore', 'ignore', 'inherit'] });
  console.log(`${basename(a)}: ${mb(a)} -> ${mb(sale)}`);
}
