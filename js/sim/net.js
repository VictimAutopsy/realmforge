// Two or more machines, one world. The host's world is the truth. A guest runs the same world a little ahead with its own presses, so its own
// moves answer at once, and every time the truth arrives it goes back to it and plays its last presses again on top.
// Nothing in here knows how messages travel: js/net/ does that. What comes from another machine is looked at before it is used.
import { step, restore } from './sim.js';

// ---- a world as plain data, small enough to send: five digits behind the point, and only what is not the same as in a world the other one has already
const round = v => typeof v === 'number' ? Number.isInteger(v) ? v : Math.round(v * 1e5) / 1e5 : Array.isArray(v) ? v.map(round) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, round(x)])) : v;
export const plain = w => round(JSON.parse(JSON.stringify({ ...w, ev: [] })));
/** [value]: something new. { key: difference, '#': how long a list is now, '-': [keys that are gone] }. Nothing: no difference */
export function diff(a, b) {
  if (a === b) return; if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return [b];
  const o = {}; let n = 0; if (Array.isArray(b)) { if (a.length !== b.length) { o['#'] = b.length; n++; } } else { const gone = Object.keys(a).filter(k => !(k in b)); if (gone.length) { o['-'] = gone; n++; } }
  for (const k in b) { const d = diff(a[k], b[k]); if (d !== undefined) { o[k] = d; n++; } } return n ? o : undefined;
}
export function patch(a, d) {
  if (d === undefined) return a; if (Array.isArray(d)) return d[0]; if (!a || typeof a !== 'object') throw new Error('a difference to nothing');
  const o = Array.isArray(a) ? a.slice(0, d['#'] ?? a.length) : { ...a }; for (const k of d['-'] || []) delete o[k]; for (const k of Object.keys(d)) if (k !== '#' && k !== '-' && k !== '__proto__') o[k] = patch(o[k], d[k]); return o;
}
// ---- what somebody pressed, as a short list
const num = (v, a) => Number.isFinite(v) ? Math.max(-a, Math.min(a, v)) : 0;
const put = i => [round(i.mx), round(i.mz), round(i.yaw), round(i.pitch || 0), i.b, i.lock || 0, i.choice || 0];
const got = l => ({ mx: num(l[0], 1), mz: num(l[1], 1), yaw: num(l[2], 1e3), pitch: num(l[3], 2), b: num(l[4], 65535) | 0, lock: num(l[5], 1e9) | 0, choice: num(l[6], 2000) | 0 });
const again = i => i && { ...i, choice: 0 };

export class Host {
  constructor(w, every = 3) { this.w = w; this.every = every; this.seats = []; this.past = new Map(); }
  seat(i) { return this.seats[i] ||= { q: new Map(), last: null, ack: 0, early: [], owed: 0, still: 0 }; }
  /** somebody new sits there, or nobody: nothing from before counts */
  clear(i) { this.seats[i] = null; }
  /** a guest's presses: a few at a time, so that one lost message loses nothing */
  hear(i, msg) {
    if (!Array.isArray(msg?.i)) return; const s = this.seat(i), now = this.w.tick; if (Number.isInteger(msg.a) && this.past.has(msg.a)) s.ack = Math.max(s.ack, msg.a); let top = 0;
    for (const e of msg.i.slice(-24)) { if (!Array.isArray(e) || !Array.isArray(e[1]) || !Number.isInteger(e[0]) || e[0] > now + 240) continue; const [t, l] = e; top = Math.max(top, t); if (t > now) { if (!s.q.has(t)) s.q.set(t, got(l)); } else if (l[6] && t > s.owedT) { s.owed = got(l).choice; s.owedT = t; } else if (l[6] && s.owedT === undefined) { s.owed = got(l).choice; s.owedT = t; } }
    if (top) { s.early.push(top - now); if (s.early.length > 24) s.early.shift(); }
  }
  /** one step. own: { number of a player: what was pressed here } */
  tick(own = {}) {
    const t = this.w.tick + 1, inp = this.w.players.map((p, i) => {
      if (own[i]) return (this.seat(i).last = own[i]); if (p.bot) return null; const s = this.seat(i), v = s.q.get(t); for (const k of s.q.keys()) if (k <= t) s.q.delete(k);
      if (v) { if (v.choice) s.owedT = t; s.still = 0; s.last = v; return v; } if (++s.still > 30 && s.last) s.last = { ...s.last, mx: 0, mz: 0, b: 0 };   // for half a second: then they stand
      const o = again(s.last); if (o && s.owed) o.choice = s.owed; s.owed = 0; return s.last = o;   // nothing came: they go on doing what they did
    });
    const ev = step(this.w, inp); let due = false; if (this.w.tick % this.every === 0) { due = true; this.past.set(this.w.tick, plain(this.w)); for (const k of this.past.keys()) if (k < this.w.tick - 150) this.past.delete(k); } return { ev, due };
  }
  /** what everybody was last seen pressing */
  hands() { return this.w.players.map((p, i) => p.bot || !this.seats[i]?.last ? 0 : put(again(this.seats[i].last))); }
  /** everything, for somebody who has just come */
  whole() { return { w: plain(this.w), o: this.hands() }; }
  /** the newest state for one guest, as the difference to the last one they said they have. m: how many steps too early their presses come, at the worst */
  pack(i) { const s = this.seat(i), t = Math.max(...this.past.keys()), now = this.past.get(t), base = this.past.get(s.ack); return { t, b: base ? s.ack : 0, d: base ? diff(base, now) || {} : now, o: this.hands(), m: s.early.length ? Math.min(...s.early) : 0 }; }
}

/** what the story says is only ever said by the host: a guess could be wrong, and it cannot be taken back */
const TOLD = new Set(['say', 'found', 'chronicle', 'rest', 'clear', 'chose', 'end', 'phase', 'setback', 'still', 'bossend', 'talk', 'lost', 'howl', 'fight', 'bridge', 'gift', 'learn', 'kill', 'down', 'rise', 'open', 'tie']);
const same = e => e.k + '|' + (e.id ?? '') + '|' + (e.by ?? '') + '|' + (e.mv ?? '');
export class Guest {
  /** lead: how many steps ahead of the host's last word one runs */
  constructor(whole, me, lead) { this.me = me; this.lead = Math.max(3, Math.min(40, Math.round(lead))); this.mine = new Map(); this.others = []; this.fix = 0; this.fixes = []; this.past = new Map(); this.said = []; this.told = []; this.margin = null; this.quiet = 0; this.take(whole.w, whole.o); this.w = restore(JSON.stringify(whole.w)); this.next = null; for (let i = 0; i < this.lead; i++) step(this.w, this.at(this.w.tick + 1)); }
  take(state, hands) { if (!state || !Array.isArray(state.players) || !Array.isArray(state.foes) || !Number.isInteger(state.tick) || !state.players[this.me]) throw new Error('not a world'); this.past.set(state.tick, state); for (const k of this.past.keys()) if (k < state.tick - 200) this.past.delete(k); if (state.tick > (this.truth || 0)) { this.truth = state.tick; this.next = state; this.others = (hands || []).map(l => Array.isArray(l) ? got(l) : null); this.quiet = 0; } }
  at(t) { return this.w.players.map((p, i) => i === this.me ? this.mine.get(t) || this.lastMine : p.bot ? null : this.others[i]); }
  /** a step of one's own. Gives what happened in it, and the message for the host */
  tick(inp) {
    const t = this.w.tick + 1; this.quiet++; this.mine.set(t, inp); this.lastMine = again(inp); const ev = [];
    for (const e of step(this.w, this.at(t))) if (!TOLD.has(e.k)) { this.said.push([t, same(e)]); ev.push(e); } while (this.said.length && this.said[0][0] < t - 90) this.said.shift();
    const i = []; for (let k = Math.max(1, t - 11); k <= t; k++) if (this.mine.has(k)) i.push([k, put(this.mine.get(k))]); return { ev: [...this.told.splice(0), ...ev], msg: { a: this.truth, i } };
  }
  /** a state from the host. False: it builds on one that never arrived */
  hear(m) { if (!m || !Number.isInteger(m.t) || m.t <= this.truth) return true; const base = m.b ? this.past.get(m.b) : null; if (m.b && !base) return false; this.take(m.b ? patch(base, m.d) : m.d, m.o); if (Number.isFinite(m.m)) this.margin = m.m; return true; }
  /** what happened at the host. What one has already seen coming is not shown again */
  heard(t, list) { for (const e of Array.isArray(list) ? list : []) { if (!e || typeof e.k !== 'string') continue; if (!TOLD.has(e.k)) { if (e.k === 'no' || e.k === 'zone' || e.k === 'guard') continue; const s = same(e), i = this.said.findIndex(q => q[1] === s && Math.abs(q[0] - t) < 24); if (i >= 0) { this.said.splice(i, 1); continue; } } this.told.push(e); } }
  /** goes back to the newest truth and plays one's last presses again on top. Once a picture is enough. Gives the world as one had thought it was, or nothing */
  settle() {
    if (!this.next) return null; const was = this.w, w = restore(JSON.stringify(this.next)); this.next = null; let now = was.tick; if (now < w.tick + 1 || now > w.tick + 60) now = w.tick + this.lead;   // the clocks are far apart: start again from here
    this.w = w; while (w.tick < now) step(w, this.at(w.tick + 1)); for (const k of this.mine.keys()) if (k <= this.truth) this.mine.delete(k);
    const p = was.players[this.me], q = w.players[this.me]; this.fix = Math.hypot(q.x - p.x, q.z - p.z); this.fixes.push(this.fix); if (this.fixes.length > 4000) this.fixes.shift(); return was;
  }
  /** how fast one's own clock should go, so that presses reach the host just in time */
  pace() { const m = this.margin; return m === null ? 1 : m < 0 ? 1.1 : m < 2 ? 1.04 : m > 12 ? .92 : m > 5 ? .97 : 1; }
  /** nothing has come for a while: better to stand still than to dream on */
  get lost() { return this.quiet > 80; }
}
