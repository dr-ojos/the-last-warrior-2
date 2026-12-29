import { mkdir, readdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { readdirSync } from 'node:fs';
import { defineConfig, type Plugin } from 'vite';

const SALIDA = resolve(import.meta.dirname, '../salida');
/** El visor lee los modelos de ../salida. Vite no vigila fuera de su carpeta, así que aquí se recarga al generar uno. */
const modelos: Plugin = {
  name: 'modelos-de-blender',
  configureServer(server) {
    let espera: ReturnType<typeof setTimeout>;
    server.watcher.add(SALIDA);
    server.watcher.on('all', (_, ruta) => {
      if (!ruta.startsWith(SALIDA) || !ruta.endsWith('.glb')) return;
      clearTimeout(espera); espera = setTimeout(() => { server.moduleGraph.invalidateAll(); server.ws.send({ type: 'full-reload' }); }, 400);
    });
  }
};
/** El creador de personajes guarda aquí sus fichas. Solo existe en el servidor local y solo atiende a sus propias páginas. */
const fichas: Plugin = {
  name: 'fichas-de-personajes',
  configureServer(server) {
    const carpeta = resolve(SALIDA, 'fichas');
    server.middlewares.use('/fichas', async (req, res) => {
      const di = (n: number, x: string, tipo = 'text/plain') => { res.statusCode = n; res.setHeader('content-type', `${tipo}; charset=utf-8`); res.end(x); };
      try {
        if ((req.headers['sec-fetch-site'] ?? 'same-origin') !== 'same-origin') return di(403, 'Solo desde el creador');
        const n = (req.url ?? '/').split('?')[0].slice(1);
        if (!n && req.method === 'GET') return di(200, JSON.stringify((await readdir(carpeta).catch(() => [])).filter(x => x.endsWith('.json')).map(x => x.slice(0, -5)).sort()), 'application/json');
        if (!/^[a-z0-9_]{1,40}$/.test(n)) return di(400, 'Nombre no válido');
        if (req.method === 'GET') return di(200, await readFile(resolve(carpeta, n + '.json'), 'utf8'), 'application/json');
        if (req.method !== 'POST' || !req.headers['content-type']?.startsWith('application/json')) return di(405, 'No permitido');
        let texto = ''; for await (const x of req) { texto += x; if (texto.length > 2e4) return di(413, 'Demasiado grande'); }
        if (!JSON.parse(texto).cuerpo) return di(400, 'No es una ficha'); await mkdir(carpeta, { recursive: true }); await writeFile(resolve(carpeta, n + '.json'), texto); di(200, 'ok');
      } catch (e) { di((e as NodeJS.ErrnoException).code === 'ENOENT' ? 404 : 500, 'No se ha podido'); }
    });
  }
};
/** Los personajes del creador que ya tienen copia para el juego: cada `salida/web/<nombre>.json` con su modelo. Basta con exportarlos para poder jugar con ellos. */
const creados: Plugin = {
  name: 'personajes-creados', resolveId: x => x === 'virtual:creados' ? '\0creados' : undefined,
  load(x) {
    if (x !== '\0creados') return; const carpeta = resolve(SALIDA, 'web'), hay = readdirSync(carpeta).filter(n => /^[a-z0-9_]+\.json$/.test(n)).map(n => n.slice(0, -5)).sort();
    return hay.map((n, i) => `import f${i} from ${JSON.stringify(resolve(carpeta, n + '.json'))}; import u${i} from ${JSON.stringify(resolve(carpeta, n + '.glb') + '?url')};`).join('\n') + `\nexport default { ${hay.map((n, i) => `${n}: { ficha: f${i}, url: u${i} }`).join(', ')} };`;
  }
};
export default defineConfig({ base: './', plugins: [modelos, fichas, creados], server: { host: '127.0.0.1', port: 5460, strictPort: true, fs: { allow: ['..'] } }, build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 1500, rolldownOptions: { input: { index: 'index.html', visor: 'visor.html', plaza: 'plaza.html', combate: 'combate.html', creador: 'creador.html' } } } });
