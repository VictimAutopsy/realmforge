// Keyboard and mouse, or a controller. Whichever was touched last decides what the prompts on screen say.
import { B } from '../sim/data.js'; import { pick, named } from './pads.js';
export const DEF = { light: 'Mouse0', heavy: 'KeyF', block: 'Mouse2', dodge: 'Space', sprint: 'ShiftLeft', skill: 'KeyQ', drink: 'KeyR', use: 'KeyE', lock: 'KeyT', view: 'KeyV', fwd: 'KeyW', back: 'KeyS', left: 'KeyA', right: 'KeyD' };
export const PAD = { light: 5, heavy: 7, block: 4, dodge: 1, sprint: 10, skill: 3, drink: 2, use: 0, lock: 11, view: 12 };   // Menu (9) always pauses
export const NAMES = { light: 'Light attack / draw / needle', heavy: 'Heavy attack (hold) / kick / pull', block: 'Block, parry / aim / ward', dodge: 'Dodge', sprint: 'Sprint', skill: 'Skill', drink: 'Drink a draught', use: 'Use, help up', lock: 'Lock on', view: 'First or third person', fwd: 'Walk forward', back: 'Walk back', left: 'Walk left', right: 'Walk right' };
/** those who aim have it on the trigger, and the other one on the bumper */
const AIMS = new Set(['way', 'thread']);
const BIT = { light: B.LIGHT, heavy: B.HEAVY, block: B.BLOCK, dodge: B.DODGE, sprint: B.SPRINT, skill: B.SKILL, drink: B.DRINK, use: B.USE };
const BN = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'L3', 'R3', 'D-pad ▲', 'D-pad ▼', 'D-pad ◀', 'D-pad ▶']; let idNow = ''; export const padLabel = i => named(BN[i], idNow);
export const label = c => c === 'Mouse0' ? 'LMB' : c === 'Mouse1' ? 'MMB' : c === 'Mouse2' ? 'RMB' : c.startsWith('Mouse') ? 'M' + (+c.slice(5) + 1) : c.replace(/^Key|^Digit/, '').replace('ShiftLeft', 'Shift').replace('ControlLeft', 'Ctrl').replace('AltLeft', 'Alt').replace('Arrow', '');
export class Input {
  constructor(el, set) {
    this.el = el; this.set = set; this.keys = new Set(); this.taps = new Set(); this.dx = 0; this.dy = 0; this.pad = false; this.p = []; this.stick = [0, 0, 0, 0]; this.active = false; this.free = false; this.drag = false; this.sprintOn = this.runK = this.blockOn = false;
    addEventListener('keydown', e => { this.pad = false; if (this.catchPad) { e.preventDefault(); this.catchPad(-1); return; } if (this.catch) { e.preventDefault(); this.catch(e.code); return; } if (['Enter', 'Space', 'Tab', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) e.preventDefault(); if (e.repeat) return; this.once(e.code); this.keys.add(e.code); this.taps.add(e.code); if (this.active && e.altKey) e.preventDefault(); }); addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => this.keys.clear());
    this.attach(el); addEventListener('mouseup', e => this.keys.delete('Mouse' + e.button)); addEventListener('mousedown', e => { if (this.catch && !e.target.closest('.keep')) { e.preventDefault(); this.catch('Mouse' + e.button); } });
    addEventListener('mousemove', e => { if (this.locked || (this.free && this.active)) { const k = Math.abs(e.movementX) > 300 || Math.abs(e.movementY) > 300 ? 0 : 1; this.dx += e.movementX * k; this.dy += e.movementY * k; } });
    document.addEventListener('pointerlockchange', () => { const was = this.locked; this.locked = document.pointerLockElement === this.el; if (was && !this.locked && this.active && performance.now() - (this.own || -1e9) > 1500) this.lost?.(); });
  }
  /** the canvas is a new one when the quality of the picture changes */
  attach(el) { this.el = el; el.addEventListener('mousedown', e => { this.pad = false; if (!this.active) return; if (!this.locked && !this.free) { this.grab(); return; } this.once('Mouse' + e.button); this.keys.add('Mouse' + e.button); this.taps.add('Mouse' + e.button); e.preventDefault(); }); el.addEventListener('contextmenu', e => e.preventDefault()); }
  /** what is pressed once and stays: running, and blocking or aiming */
  once(c) { if (!this.active) return; const s = this.set; if (c === s.keys.sprint) this.runK = !this.runK; if (c === s.keys.block) this.blockOn = !this.blockOn; }
  /** take the mouse. Where the page may not, the mouse steers without being held. */
  grab() { try { const p = this.el.requestPointerLock(); p?.catch?.(() => { this.free = true; }); } catch { this.free = true; } }
  drop() { this.keys.clear(); this.runK = this.sprintOn = this.blockOn = false; if (document.pointerLockElement) { this.own = performance.now(); document.exitPointerLock(); } }
  poll() {
    const g = pick(); this.was = this.p; if (!g) { this.found = false; this.p = []; this.stick = [0, 0, 0, 0]; return; }
    const z = this.set.dead, d = v => Math.abs(v) < z ? 0 : (v - Math.sign(v) * z) / (1 - z); this.id = idNow = g.id; this.found = true; const a = g.axes.map(d); this.stick = this.set.swap ? [a[2], a[3], a[0], a[1]] : a; this.p = g.buttons.map(v => v > .4); if (g.fresh) this.was = this.p; if (this.p.some(Boolean) || this.stick.some(v => Math.abs(v) > .3)) this.pad = true;
    if (this.active && this.hit(this.set.pad.block)) this.blockOn = !this.blockOn; if (this.catchPad || this.catch) { const i = this.p.findIndex((v, i) => v && !this.was[i]); if (i >= 0) { this.was = this.p; if (this.catchPad) this.catchPad(i); else this.catch('Escape'); } }
  }
  hit(i) { return this.p[i] && !this.was[i]; }
  tap(c) { return this.taps.has(c); }
  bits(cls) {
    let b = 0; const s = this.set, k = s.keys, q = s.pad, still = !this.move().some(Boolean); for (const a in BIT) if (!(a === 'sprint' && s.sprintK === 'once') && !(a === 'block' && s.block === 'once')) if (this.keys.has(k[a]) || this.taps.has(k[a])) b |= BIT[a]; const p = this.p; if (still) this.runK = false; if (this.runK && s.sprintK === 'once') b |= B.SPRINT; if (this.blockOn && s.block === 'once') b |= B.BLOCK;
    if (p.length) { const bow = AIMS.has(cls), free = !Object.values(q).includes(6); if (p[bow ? q.heavy : q.light]) b |= B.LIGHT; if (p[bow ? q.light : q.heavy]) b |= B.HEAVY; if ((p[q.block] && s.block !== 'once') || (free && p[6])) b |= B.BLOCK; for (const a of ['dodge', 'skill', 'drink', 'use']) if (p[q[a]]) b |= BIT[a]; if (this.hit(q.sprint)) this.sprintOn = !this.sprintOn; if (Math.hypot(this.stick[0], this.stick[1]) < .5) this.sprintOn = false; if (s.sprintP === 'hold' ? p[q.sprint] : this.sprintOn) b |= B.SPRINT; } return b;
  }
  move() { const k = this.keys, q = this.set.keys, own = Object.values(q), h = (a, w) => k.has(q[a]) || (k.has(w) && !own.includes(w)) ? 1 : 0, x = h('right', 'ArrowRight') - h('left', 'ArrowLeft'), y = h('fwd', 'ArrowUp') - h('back', 'ArrowDown'); if (x || y) { const l = Math.hypot(x, y); return [x / l, y / l]; } return [this.stick[0], -this.stick[1]]; }
  name(a, cls) { if (!this.pad) return label(this.set.keys[a]); return named(BN[this.set.pad[AIMS.has(cls) && a === 'light' ? 'heavy' : AIMS.has(cls) && a === 'heavy' ? 'light' : a]], this.id); }
  end() { this.taps.clear(); this.dx = this.dy = 0; }
}
