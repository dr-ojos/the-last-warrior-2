// Hace los retratos de la página de inicio y del HUD con las figuras del juego: public/retratos/<personaje>.jpg.
//   npm run retratos                 todos
//   npm run retratos -- capitana     solo uno
// Necesita Google Chrome y el servidor de «sh taller.sh jugar» (o la dirección en SITIO).
import { spawn } from 'node:child_process';
import { mkdtemp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const SITIO = process.env.SITIO ?? 'http://127.0.0.1:5460', CHROME = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', DESTINO = resolve(import.meta.dirname, '../public/retratos'), solo = process.argv.slice(2);
const perfil = await mkdtemp(join(tmpdir(), 'tlw2-retratos-')), chrome = spawn(CHROME, ['--headless=new', '--use-angle=metal', '--no-first-run', '--hide-scrollbars', '--window-size=1280,800', '--remote-debugging-port=0', `--user-data-dir=${perfil}`, 'about:blank'], { stdio: 'ignore' });
try {
  let puerto; for (let i = 0; i < 100 && !puerto; i++) { await new Promise(r => setTimeout(r, 100)); puerto = (await readFile(join(perfil, 'DevToolsActivePort'), 'utf8').catch(() => '')).split('\n')[0]; }
  if (!puerto) throw new Error('Chrome no ha arrancado');
  const pestana = (await (await fetch(`http://127.0.0.1:${puerto}/json`)).json()).find(t => t.type === 'page'), ws = new WebSocket(pestana.webSocketDebuggerUrl); await new Promise((si, no) => { ws.onopen = si; ws.onerror = no; });
  let n = 0; const espera = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); espera.get(d.id)?.(d); espera.delete(d.id); };
  const manda = (method, params = {}) => new Promise(si => { espera.set(++n, si); ws.send(JSON.stringify({ id: n, method, params })); });
  const haz = async expression => { const { result } = await manda('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text); return result.result.value; };
  await manda('Page.navigate', { url: `${SITIO}/combate.html` });
  for (let i = 0; ; i++) { await new Promise(r => setTimeout(r, 250)); if (await haz('!!window.inicio?.vitrina').catch(() => false)) break; if (i > 240) throw new Error('La página de inicio no ha cargado'); }
  await mkdir(DESTINO, { recursive: true });
  for (const c of await haz('inicio.quienes.map(p => p.clave)')) { if (solo.length && !solo.includes(c)) continue; const url = await haz(`inicio.vitrina.retrata(inicio.quienes.find(p => p.clave === ${JSON.stringify(c)}))`); await writeFile(join(DESTINO, `${c}.jpg`), Buffer.from(url.split(',')[1], 'base64')); console.log(`${c}.jpg`); }
  ws.close();
} finally { chrome.kill(); await new Promise(r => { if (chrome.exitCode !== null || chrome.signalCode) r(); else chrome.once('exit', r); }); await rm(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); }
