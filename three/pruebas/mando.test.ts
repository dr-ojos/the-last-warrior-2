import assert from 'node:assert/strict';
import { test } from 'node:test';
test('las teclas de SoloWarriors: JKL el arma, M ; : puño y pie, O y P el especial', async () => {
  const oye: Record<string, ((e: unknown) => void)[]> = {}, g = globalThis as Record<string, unknown>; g.addEventListener = (n: string, f: (e: unknown) => void) => (oye[n] ??= []).push(f);
  const { Mando } = await import('../src/combate/mando.ts'), m = new Mando({ addEventListener() {} } as unknown as HTMLElement); m.activo = true;
  const pulsa = (code: string, key = '') => { for (const n of ['keydown', 'keyup']) for (const f of oye[n]) f({ code, key, repeat: false, preventDefault() {} }); const o = m.lee(0, 0) as unknown as Record<string, unknown>; return Object.keys(o).filter(k => o[k] === true); };
  for (const [tecla, que] of Object.entries({ KeyJ: 'arma', KeyK: 'ligero', KeyL: 'fuerte', KeyM: 'puno', Comma: 'pie', Period: 'tecnica', KeyO: 'especial', KeyP: 'especial', Semicolon: 'especial', KeyE: 'guardia' })) assert.deepEqual(pulsa(tecla), [que], tecla);
});
