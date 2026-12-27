import { resolve } from 'node:path';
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
export default defineConfig({ base: './', plugins: [modelos], server: { host: '127.0.0.1', port: 5460, strictPort: true, fs: { allow: ['..'] } }, build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 1500, rolldownOptions: { input: { visor: 'index.html', plaza: 'plaza.html', combate: 'combate.html' } } } });
