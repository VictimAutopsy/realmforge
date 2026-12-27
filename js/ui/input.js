// Keyboard and mouse, or a controller. Whichever was touched last decides what the prompts on screen say.
import { B } from '../sim/data.js'; import { pick, named } from './pads.js';
export const DEF = { light: 'Mouse0', heavy: 'KeyF', block: 'Mouse2', dodge: 'Space', sprint: 'ShiftLeft', skill: 'KeyQ', drink: 'KeyR', use: 'KeyE', lock: 'KeyT', view: 'KeyV' };
export const NAMES = { light: 'Light attack / draw', heavy: 'Heavy attack (hold) / kick', block: 'Block, parry / aim', dodge: 'Dodge', sprint: 'Sprint', skill: 'Skill', drink: 'Drink a draught', use: 'Use, help up', lock: 'Lock on', view: 'First or third person' };
const BIT = { light: B.LIGHT, heavy: B.HEAVY, block: B.BLOCK, dodge: B.DODGE, sprint: B.SPRINT, skill: B.SKILL, drink: B.DRINK, use: B.USE };
const PADN = { light: 'RB', heavy: 'RT', block: 'LB', dodge: 'B', sprint: 'L3', skill: 'Y', drink: 'X', use: 'A', lock: 'R3', view: 'D-pad ▲' };
export const label = c => c === 'Mouse0' ? 'LMB' : c === 'Mouse1' ? 'MMB' : c === 'Mouse2' ? 'RMB' : c.startsWith('Mouse') ? 'M' + (+c.slice(5) + 1) : c.replace(/^Key|^Digit/, '').replace('ShiftLeft', 'Shift').replace('ControlLeft', 'Ctrl').replace('AltLeft', 'Alt').replace('Arrow', '');
export class Input {
  constructor(el, set) {
    this.el = el; this.set = set; this.keys = new Set(); this.taps = new Set(); this.dx = 0; this.dy = 0; this.pad = false; this.p = []; this.stick = [0, 0, 0, 0]; this.active = false; this.free = false; this.drag = false; this.sprintOn = false;
    addEventListener('keydown', e => { this.pad = false; if (this.catch) { e.preventDefault(); this.catch(e.code); return; } if (e.repeat) return; this.keys.add(e.code); this.taps.add(e.code); if (this.active && (['Space', 'Tab', 'ArrowUp', 'ArrowDown'].includes(e.code) || e.altKey)) e.preventDefault(); }); addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => this.keys.clear());
    el.addEventListener('mousedown', e => { this.pad = false; if (!this.active) return; if (!this.locked && !this.free) { this.grab(); return; } this.keys.add('Mouse' + e.button); this.taps.add('Mouse' + e.button); e.preventDefault(); }); addEventListener('mouseup', e => this.keys.delete('Mouse' + e.button)); addEventListener('mousedown', e => { if (this.catch && !e.target.closest('.keep')) { e.preventDefault(); this.catch('Mouse' + e.button); } }); el.addEventListener('contextmenu', e => e.preventDefault());
    addEventListener('mousemove', e => { if (this.locked || (this.free && this.active)) { const k = Math.abs(e.movementX) > 300 || Math.abs(e.movementY) > 300 ? 0 : 1; this.dx += e.movementX * k; this.dy += e.movementY * k; } });
    document.addEventListener('pointerlockchange', () => { const was = this.locked; this.locked = document.pointerLockElement === el; if (was && !this.locked && this.active && performance.now() - (this.own || -1e9) > 1500) this.lost?.(); });
  }
  /** take the mouse. Where the page may not, the mouse steers without being held. */
  grab() { try { const p = this.el.requestPointerLock(); p?.catch?.(() => { this.free = true; }); } catch { this.free = true; } }
  drop() { this.keys.clear(); if (document.pointerLockElement) { this.own = performance.now(); document.exitPointerLock(); } }
  poll() {
    const g = pick(); this.was = this.p; if (!g) { this.found = false; this.p = []; this.stick = [0, 0, 0, 0]; return; }
    const d = v => Math.abs(v) < .16 ? 0 : (v - Math.sign(v) * .16) / .84; this.id = g.id; this.found = true; this.stick = g.axes.map(d); this.p = g.buttons.map(v => v > .4); if (g.fresh) this.was = this.p; if (this.p.some(Boolean) || this.stick.some(v => Math.abs(v) > .3)) this.pad = true;
  }
  hit(i) { return this.p[i] && !this.was[i]; }
  tap(c) { return this.taps.has(c); }
  bits(cls) {
    let b = 0; const k = this.set.keys; for (const a in BIT) if (this.keys.has(k[a]) || this.taps.has(k[a])) b |= BIT[a]; const p = this.p; if (p.length) { const bow = cls === 'way'; if (p[bow ? 7 : 5]) b |= B.LIGHT; if (p[bow ? 5 : 7]) b |= B.HEAVY; if (p[4] || p[6]) b |= B.BLOCK; if (p[1]) b |= B.DODGE; if (p[3]) b |= B.SKILL; if (p[2]) b |= B.DRINK; if (p[0]) b |= B.USE; if (this.hit(10)) this.sprintOn = !this.sprintOn; if (Math.hypot(this.stick[0], this.stick[1]) < .5) this.sprintOn = false; if (this.sprintOn) b |= B.SPRINT; } return b;
  }
  move() { const k = this.keys, x = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0), y = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0); if (x || y) { const l = Math.hypot(x, y); return [x / l, y / l]; } return [this.stick[0], -this.stick[1]]; }
  name(a, cls) { if (!this.pad) return label(this.set.keys[a]); if (cls === 'way' && (a === 'light' || a === 'heavy')) return named(a === 'light' ? 'RT' : 'RB', this.id); return named(PADN[a], this.id); }
  end() { this.taps.clear(); this.dx = this.dy = 0; }
}
