// Pone las animaciones del maniquí, una encima de otra mientras cambian. El tiempo de cada una se da a mano.
import * as THREE from 'three';
import type { Maniqui } from './cuerpo.ts';
export class Animador {
  private capas: { accion: THREE.AnimationAction; clip: string; peso: number }[] = []; private acciones = new Map<string, THREE.AnimationAction>(); clip = ''; t = 0; private cambio = .15;
  private yo: Maniqui; private clips: Map<string, THREE.AnimationClip>;
  constructor(yo: Maniqui, clips: Map<string, THREE.AnimationClip>) { this.yo = yo; this.clips = clips; }
  /** Otra manera de pelear: las mismas animaciones, hechas de otro modo. Sigue con la que estaba puesta. */
  cambia(clips: Map<string, THREE.AnimationClip>) {
    if (clips === this.clips) return; const { clip, t } = this; this.yo.mezclador.stopAllAction(); for (const c of this.clips.values()) this.yo.mezclador.uncacheClip(c); this.capas = []; this.acciones.clear(); this.clips = clips; this.clip = ''; this.pon(clips.has(clip) ? clip : 'Sword_Idle', 0, t);
  }
  dura(clip = this.clip) { return this.clips.get(clip)?.duration ?? 1; }
  pon(clip: string, cambio = .15, t = 0) {
    if (!this.clips.has(clip)) return; this.t = t; if (clip === this.clip) return; this.clip = clip; this.cambio = cambio;
    let a = this.acciones.get(clip); if (!a) { a = this.yo.mezclador.clipAction(this.clips.get(clip)!); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; this.acciones.set(clip, a); }
    const vieja = this.capas.findIndex(c => c.clip === clip), peso = vieja >= 0 ? this.capas.splice(vieja, 1)[0].peso : 0; a.reset(); a.play(); a.paused = true; this.capas.push({ accion: a, clip, peso: this.capas.length ? peso : 1 });
  }
  pinta(dt: number) {
    const u = this.capas.at(-1); if (!u) return; u.peso = this.cambio ? Math.min(1, u.peso + dt / this.cambio) : 1; if (u.peso >= 1) while (this.capas.length > 1) this.capas.shift()!.accion.stop();
    // la de arriba pesa `peso` y las de debajo se reparten lo que queda
    let queda = 1; for (let i = this.capas.length - 1; i >= 0; i--) { const c = this.capas[i], w = i ? queda * c.peso * c.peso * (3 - 2 * c.peso) : queda; c.accion.setEffectiveWeight(w); queda -= w; }
    u.accion.time = Math.max(0, Math.min(this.dura() - 1e-4, this.t)); this.yo.mezclador.update(0); this.yo.cadera();
  }
}
