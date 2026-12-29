// Teclado, ratón y mando. La Ñ ocupa la tecla Semicolon en los teclados en español; en otros se reconoce por la letra. El reparto es el de SoloWarriors: J, K y L, el arma; M, coma y punto (M ; :), puño y pie; O y P, los ataques especiales. V también coincide.
import type { Boton, Orden } from './reglas';
const PULSO: Record<string, Boton | 'saltar' | 'esquivar' | 'fijar' | 'guardia' | 'especial'> = { Semicolon: 'especial', KeyO: 'especial', KeyP: 'especial', KeyE: 'guardia', KeyJ: 'arma', KeyK: 'ligero', KeyL: 'fuerte', KeyM: 'puno', Comma: 'pie', Period: 'tecnica', KeyF: 'saltar', KeyV: 'esquivar', Space: 'esquivar', Tab: 'fijar' };
export class Mando {
  giraX = 0; giraY = 0; activo = false; private abajo = new Set<string>(); private pulsos = new Set<string>(); private antes: boolean[] = [];
  constructor(lienzo: HTMLElement) {
    addEventListener('keydown', e => { if (!this.activo) return; if (PULSO[e.code] || e.code.startsWith('Arrow')) e.preventDefault(); if (e.repeat) return; this.abajo.add(e.code); if (PULSO[e.code]) this.pulsos.add(PULSO[e.code]); else if (e.key === 'ñ' || e.key === 'Ñ') this.pulsos.add('especial'); });
    addEventListener('keyup', e => this.abajo.delete(e.code)); addEventListener('blur', () => this.limpia()); addEventListener('contextmenu', e => { if (e.target === lienzo) e.preventDefault(); });
    lienzo.addEventListener('mousedown', e => { if (!this.activo) return; if (document.pointerLockElement !== lienzo) { void Promise.resolve(lienzo.requestPointerLock()).catch(() => {}); } if (e.button === 0) this.pulsos.add('ligero'); if (e.button === 2) this.pulsos.add('fuerte'); if (e.button === 1) { e.preventDefault(); this.pulsos.add('fijar'); } });
    addEventListener('mousemove', e => { if (this.activo && document.pointerLockElement === lienzo) { this.giraX -= e.movementX * .0026; this.giraY += e.movementY * .0022; } });
  }
  limpia() { this.abajo.clear(); this.pulsos.clear(); }
  /** `camara`: hacia dónde mira, para que «adelante» sea alejarse de quien juega */
  lee(camara: number, dt: number): Orden {
    const k = (...c: string[]) => c.some(x => this.abajo.has(x)) ? 1 : 0; let x = k('KeyD') - k('KeyA'), y = k('KeyW') - k('KeyS'); this.giraX += (k('ArrowLeft') - k('ArrowRight')) * dt * 2.4; this.giraY += (k('ArrowDown') - k('ArrowUp')) * dt * 1.4;
    let correr = !!k('ShiftLeft', 'ShiftRight'), guardia = !!k('KeyE'); const g = navigator.getGamepads?.().find(p => p?.connected);
    if (g && this.activo) { const m = (v: number) => Math.abs(v) < .18 ? 0 : v; x += m(g.axes[0]); y -= m(g.axes[1]); this.giraX -= m(g.axes[2]) * dt * 3; this.giraY += m(g.axes[3]) * dt * 1.8; const b = g.buttons.map(q => q.pressed), n = (i: number) => b[i] && !this.antes[i]; if (n(2) || n(5)) this.pulsos.add('ligero'); if (n(3) || n(7)) this.pulsos.add('fuerte'); if (n(0) || n(1)) this.pulsos.add('esquivar'); if (n(11)) this.pulsos.add('fijar'); if (n(14)) this.pulsos.add('puno'); if (n(12) || n(13)) this.pulsos.add('pie'); if (n(15)) this.pulsos.add('tecnica'); if (n(8)) this.pulsos.add('especial'); correr ||= b[10] || b[6]; guardia ||= b[4]; this.antes = b; }
    const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } const s = Math.sin(camara), c = Math.cos(camara), p = this.pulsos, o: Orden = { mx: s * y - c * x, mz: c * y + s * x, correr, guardia: guardia || p.has('guardia'), ligero: p.has('ligero'), fuerte: p.has('fuerte'), arma: p.has('arma'), puno: p.has('puno'), pie: p.has('pie'), tecnica: p.has('tecnica'), saltar: p.has('saltar'), esquivar: p.has('esquivar'), fijar: p.has('fijar'), especial: p.has('especial') }; p.clear(); return o;
  }
}
