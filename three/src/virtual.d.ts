/** Los personajes del creador que tienen copia ligera (vite.config.ts lee salida/web). */
declare module 'virtual:creados' { const creados: Record<string, { url: string; ficha: any }>; export default creados; }
