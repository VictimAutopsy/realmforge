// Playing together: who is there, who plays whom, and what is said between the one whose world it is (the host) and the others (guests).
// Knows nothing of pages or pictures, so that tests can run it as it is. The world itself is kept in step by js/sim/net.js.
import { makePlayer } from '../sim/sim.js'; import { CLASSES } from '../sim/data.js'; import { Host, Guest } from '../sim/net.js';
export const HEROES = Object.keys(CLASSES), MOST = Math.min(4, HEROES.length), HELPER = { skill: .62 };
/** nobody is there twice (the owner's word): the hero somebody would like, or the first that is still free */
export const free = (want, taken) => CLASSES[want] && !taken.includes(want) ? want : HEROES.find(c => !taken.includes(c));
/** who sets out: the ones who are here, and companions until there are as many as asked for */
export function gather(own, guests, mates) { const o = [], add = (cls, bot) => o.push({ cls, name: CLASSES[cls].name, ...(bot ? { bot: { ...HELPER } } : {}) }); add(own); const has = () => o.map(p => p.cls); for (const c of guests) { const h = free(c, has()); if (h) add(h); } while (o.length < Math.min(MOST, mates + 1)) add(free(null, has()), true); return o; }

export class Hosting {
  /** v: the version of the game; both must have the same. said(kind, person): somebody came, left, or changed */
  constructor({ v, rules, said = () => { } }) { Object.assign(this, { v, rules, said }); this.people = []; this.w = null; this.H = null; this.own = 'rift'; this.info = {}; this.chairs = new Map(); }
  met(line) {
    const q = { line, id: null, cls: 'rift', seat: -1 }; line.left = () => this.lose(q); line.on = m => {
      if (m.k === 'hi') {
        if (q.id) return; if (m.v !== this.v) { line.send({ k: 'no', why: 'version', v: this.v }); return; } q.id = String(m.id).slice(0, 40); const was = this.people.find(p => p.id === q.id); if (was) this.lose(was, true); q.cls = free(m.cls, this.taken()); if (this.people.length >= MOST - 1 || !q.cls) { q.id = null; line.send({ k: 'no', why: 'full' }); return; }
        this.people.push(q); if (this.w) this.sit(q); this.said('came', q, !!was); this.tell(); return;
      } if (!q.id || !this.people.includes(q)) return;
      if (m.k === 'cls' && CLASSES[m.cls] && q.seat < 0) { if (this.taken(q).includes(m.cls)) { this.tell(); return; } q.cls = m.cls; this.said('changed', q); this.tell(); } else if (m.k === 'i') { if (q.seat >= 0) this.H?.hear(q.seat, m); } else if (m.k === 'world') { if (this.w && q.seat >= 0) this.whole(q); } else if (m.k === 'bye') this.lose(q);
    };
  }
  /** the heroes people have, one person left out */
  taken(but) { return [this.own, ...this.people.filter(p => p !== but).map(p => p.cls)]; }
  /** the host changes: if a friend has that one, the two change places */
  choose(cls) { const q = this.people.find(p => p.cls === cls); if (q) q.cls = this.own; this.own = cls; this.tell(); }
  list() { return [{ cls: this.own, host: true }, ...this.people.map(p => ({ cls: p.cls }))]; }
  /** where things stand, to everybody */
  tell(info) { if (info) this.info = info; const l = this.list(); this.people.forEach((p, i) => p.line.send({ k: 'room', list: l, you: i + 1, st: this.w ? 'play' : 'lobby', ...this.info })); }
  /** a world begins, or goes on. Whoever is here gets a place in it */
  begin(w, me = 0) { this.w = w; this.me = me; if (this.own !== w.players[me].cls) this.choose(w.players[me].cls); this.H = new Host(w); for (const p of w.players) if (p !== w.players[me] && !p.bot) p.bot = { ...HELPER }; for (const q of this.people) { q.seat = -1; this.sit(q); } this.tell(); }
  stop() { this.w = this.H = null; for (const q of this.people) q.seat = -1; this.tell(); }
  whole(q) { q.line.send({ k: 'world', me: q.seat, ...this.H.whole() }); }
  /** somebody takes the place of a companion, or a new one. Their hero is the one they chose */
  sit(q) {
    const w = this.w, free = w.players.map((p, i) => i).filter(i => i !== this.me && w.players[i].bot); let i = free.find(i => w.players[i].id === this.chairs.get(q.id)); if (i === undefined) i = free.find(i => w.players[i].cls === q.cls); if (i === undefined) i = free[0];
    if (i === undefined) { if (w.players.length >= MOST) return; i = w.players.length; } const old = w.players[i];
    if (!old || old.cls !== q.cls) { const p = makePlayer(w, q.cls, CLASSES[q.cls].name, null, i), by = old || w.players[this.me]; Object.assign(p, { x: by.x + (old ? 0 : .9), z: by.z + (old ? 0 : .5), yaw: by.yaw }); if (old) { p.flasks = old.flasks; p.hp = Math.max(1, Math.round(p.maxHp * old.hp / old.maxHp)); if (old.st === 'down') { p.st = 'down'; p.t = old.t; p.bleed = old.bleed; p.hp = 0; } p.stats = old.stats; } w.players[i] = p; }
    const p = w.players[i]; p.bot = null; p.ai = null; q.seat = i; q.who = p.name; this.chairs.set(q.id, p.id); this.H.clear(i); this.whole(q);
  }
  lose(q, silent) { const i = this.people.indexOf(q); q.line.end(); if (i < 0) return; this.people.splice(i, 1); const p = this.w && q.seat >= 0 ? this.w.players[q.seat] : null; if (p) { p.bot = { ...HELPER }; p.ai = null; this.H.clear(q.seat); if (this.w.talk) delete this.w.talk.votes[p.id]; } if (!silent) this.said('left', q); this.tell(); }
  get busy() { return this.people.some(p => p.seat >= 0); }
  /** one step of the world, and what the others need to know of it. mine: what is pressed here */
  step(mine) { const { ev, due } = this.H.tick({ [this.me]: mine }), t = this.w.tick; for (const q of this.people) if (q.seat >= 0) { if (ev.length) q.line.send({ k: 'ev', t, ev }); if (due) q.line.quick({ k: 's', ...this.H.pack(q.seat) }); } return ev; }
  /** once a second or so: whoever has not been heard for long has gone */
  watch() { for (const q of [...this.people]) if (q.line.silent > 12) this.lose(q); }
  end() { for (const q of this.people) q.line.send({ k: 'bye' }); const l = this.people.map(q => q.line); this.people = []; setTimeout(() => l.forEach(q => q.end()), 400); }
}

export class Joining {
  /** said: room (where things stand), world (it begins), no (why not), bye */
  constructor({ v, id, cls, said }) { Object.assign(this, { v, id, cls, said }); this.line = null; this.G = null; this.room = null; }
  met(line) { this.line?.end(); this.line = line; line.left = () => { this.away = true; }; this.away = false; line.on = m => this.hear(m); line.send({ k: 'hi', v: this.v, id: this.id, cls: this.cls }); }
  hear(m) {
    if (m.k === 'room' && Array.isArray(m.list)) { if (CLASSES[m.list[m.you]?.cls]) this.cls = m.list[m.you].cls; this.room = { ...m, list: m.list.slice(0, MOST).filter(p => CLASSES[p?.cls]) }; if (m.st !== 'play') this.G = null; this.said('room'); }
    else if (m.k === 'no') this.said('no', m.why, m.v); else if (m.k === 'bye') this.said('bye');
    else if (m.k === 'world') { try { this.G = new Guest(m, m.me, (this.line.rtt || 80) * .06 + 3); this.asked = false; this.said('world'); } catch { this.said('no', 'broken'); } }
    else if (this.G && m.k === 'ev') this.G.heard(m.t, m.ev); else if (this.G && m.k === 's') { let ok = false; try { ok = this.G.hear(m); } catch { /* ask for all of it */ } if (!ok && !this.asked) { this.asked = true; this.line.send({ k: 'world' }); } }
  }
  choose(cls) { this.cls = cls; this.line?.send({ k: 'cls', cls }); }
  step(mine) { const { ev, msg } = this.G.tick(mine); this.line.quick({ k: 'i', ...msg }); return ev; }
  end() { this.line?.send({ k: 'bye' }); const l = this.line; this.line = null; setTimeout(() => l?.end(), 300); }
}
