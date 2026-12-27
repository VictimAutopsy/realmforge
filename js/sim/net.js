// Two or more machines, one world. The host's world is the truth. A guest runs the same world a little ahead with its own presses, so its own
// moves answer at once, and every time the truth arrives it goes back to it and plays its last presses again on top.
// Nothing in here knows how messages travel: give it any send function.
import { step, snapshot, restore } from './sim.js';

export class Host {
  constructor(w, every = 3) { this.w = w; this.every = every; this.q = w.players.map(() => new Map()); this.last = w.players.map(() => null); this.late = 0; }
  /** a guest's presses: a few at a time, so that one lost message loses nothing */
  hear(i, msg) { for (const [t, inp] of msg.inputs) if (t > this.w.tick) this.q[i].set(t, inp); else if (t > (this.seen?.[i] || 0) && !this.used?.has(i + ':' + t)) this.late++; }
  tick(own = {}) {
    const t = this.w.tick + 1, inp = this.w.players.map((p, i) => {
      if (own[i]) return this.last[i] = own[i]; if (p.bot) return null;
      const got = this.q[i].get(t); this.q[i].delete(t); if (got) return this.last[i] = got;
      return this.last[i] ? { ...this.last[i], choice: 0 } : null;                             // nothing came: he goes on doing what he did
    });
    const ev = step(this.w, inp); return { ev, msg: this.w.tick % this.every === 0 ? { world: snapshot(this.w), inputs: this.last } : null };
  }
}
export class Guest {
  constructor(msg, me, lead) { this.w = restore(msg.world); this.me = me; this.lead = lead; this.mine = new Map(); this.others = msg.inputs; this.fix = 0; this.fixes = []; for (let i = 0; i < lead; i++) step(this.w, this.at(this.w.tick + 1)); }
  at(t) { return this.w.players.map((p, i) => i === this.me ? this.mine.get(t) || this.lastMine : p.bot ? null : this.others[i]); }
  tick(inp) { const t = this.w.tick + 1; this.mine.set(t, inp); this.lastMine = { ...inp, choice: 0 }; const ev = step(this.w, this.at(t)); const out = []; for (let k = Math.max(1, t - 8); k <= t; k++) if (this.mine.has(k)) out.push([k, this.mine.get(k)]); return { ev, msg: { inputs: out } }; }
  hear(msg) {
    const now = this.w.tick, w = restore(msg.world); if (w.tick <= (this.truth || 0)) return; this.truth = w.tick; this.others = msg.inputs;
    const p = this.w.players[this.me], x = p.x, z = p.z; this.w = w; while (this.w.tick < now) step(this.w, this.at(this.w.tick + 1));
    for (const k of this.mine.keys()) if (k <= this.truth) this.mine.delete(k);
    const q = this.w.players[this.me]; this.fix = Math.hypot(q.x - x, q.z - z); this.fixes.push(this.fix);
  }
}
