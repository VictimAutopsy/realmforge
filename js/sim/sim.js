// The game itself, without a picture. One world, plain data only, 60 steps a second.
// It is what a host runs: players hand in what they pressed, the world answers with what happened (w.ev).
// The same seed and the same presses always give the same fight, which is what makes it testable, savable and shareable.
import { B, RULES as R, DIFF, CLASSES, MOVES, FOES } from './data.js';
import { hyp, clamp, wrap, turnTo, resolve, sight, solids, standY, PLACES, RIVER, chart } from './geo.js';
import { stepFoe, foeHit, interrupt } from './ai.js';
import { botInput } from './bot.js';
import * as story from './story.js';
import * as K from './kit.js'; import { has, moveOf } from './kit.js';

export const VERSION = 1;
/** a choice from here on says what somebody wants to wear: this, and the number from kit.js */
export const WEAR = 1000;
export function rnd(w) { w.rs = (w.rs + 0x6D2B79F5) | 0; let t = Math.imul(w.rs ^ w.rs >>> 15, 1 | w.rs); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
export const emit = (w, k, o) => { w.ev.push({ k, ...o }); };
export const alive = p => p.st !== 'down' && p.st !== 'dead';
export const byId = (w, id) => w.players.find(p => p.id === id) || w.foes.find(e => e.id === id);

export function makePlayer(w, cls, name, bot, i, code = 0) {
  const c = CLASSES[cls], q = { cls, kit: K.sound(code) ? code : 0 }, hp = K.hpOf(q);
  return { id: w.nid++, team: 'p', cls, name: name || c.name, bot: bot || null, x: (i % 2 ? 1 : -1) * (1 + i * .6), z: 6 + i * .5, yaw: 0, pitch: 0, vx: 0, vz: 0, r: c.r, h: c.h,
    kit: q.kit, hp, maxHp: hp, stam: R.stamMax, stamW: 0, winded: false, st: 'free', t: 0, mv: null, hit: [], stop: 0, prev: 0, buf: null, chargeT: 0, block: false, blockT: 0, blockGap: 99, parryOk: false,
    safe: 0, root: 0, cd: 0, flasks: K.flasksOf(q), wind: 1, bleed: 0, use: null, near: null, lock: 0, rip: 0, well: 0, dx: 0, dz: 0, draw: 0, ai: null, stats: { dealt: 0, taken: 0, parry: 0, dodge: 0, down: 0, kills: 0, revive: 0 } };
}
export function newWorld({ seed = 1, diff = 'adventurer', party = [{ cls: 'rift' }], mode = 'run', map = '', hero = '' } = {}) {
  const w = { v: VERSION, tick: 0, seed, rs: seed | 0, nid: 1, diff, mode, players: [], foes: [], shots: [], zones: [], encs: [], npcs: [], mod: { bridge: 'whole' }, talk: null, stress: 0, lastAtk: -999, run: null, ev: [] }; if (map) w.mod.map = map; if (hero) w.hero = hero; chart(map);
  party.forEach((p, i) => w.players.push(makePlayer(w, p.cls, p.name, p.bot, i, p.kit)));
  story.begin(w);
  return w;
}
export const snapshot = w => JSON.stringify({ ...w, ev: [] });
export const restore = s => { const w = JSON.parse(s); w.ev = []; return w; };

/** inputs[i] = { mx, mz, yaw, pitch, b, choice } in the world's own directions; a player without one is played by the companion mind */
export function step(w, inputs = []) {
  w.ev = []; w.tick++; chart(w.mod.map);
  w.players.forEach((p, i) => stepPlayer(w, p, inputs[i] || (p.bot ? botInput(w, p) : NONE)));
  for (const e of w.foes) stepFoe(w, e);
  separate(w);
  stepShots(w); stepZones(w);
  w.foes = w.foes.filter(e => !(e.st === 'dead' && e.t > 260) && e.st !== 'gone');
  w.stress = Math.max(0, w.stress - .0003);
  story.tick(w);
  return w.ev;
}
const NONE = { mx: 0, mz: 0, yaw: 0, pitch: 0, b: 0 };
/** something done well: it counts when this fight is won */
export const well = (w, p, n) => { if (p?.stats && w.encs.some(e => e.st === 'live')) p.well = (p.well || 0) + n; };
/** puts on what was asked for. Never in the middle of a fight: it waits until the fight is over */
function wear(w, p) { const f = p.hp / p.maxHp, one = has(p, 'strap'); p.kit = p.want; p.maxHp = K.hpOf(p); p.hp = Math.max(1, Math.round(p.maxHp * f)); if (!one && has(p, 'strap')) p.flasks = Math.max(0, p.flasks - 1); p.cd = Math.min(p.cd, K.cdOf(p)); emit(w, 'wear', { id: p.id }); }
const PRESS = [['dodge', B.DODGE], ['skill', B.SKILL], ['heavy', B.HEAVY], ['light', B.LIGHT], ['drink', B.DRINK]];

function go(p, st) { p.st = st; p.t = 0; }
function spend(p, n) { p.stam = Math.max(0, p.stam - n); p.stamW = R.stamDelay; if (p.stam <= 0) p.winded = true; }
export function moveBy(w, a, dx, dz) { a.x += dx; a.z += dz; resolve(w.mod, a); }

function stepPlayer(w, p, inp) {
  const c = CLASSES[p.cls], edge = inp.b & ~p.prev, held = inp.b; p.prev = inp.b;
  for (const [a, bit] of PRESS) if (edge & bit) { p.buf = { a, t: a === 'dodge' ? R.dodgeBuffer : R.buffer }; break; }
  if (inp.choice >= WEAR) { if (K.sound(inp.choice - WEAR)) p.want = inp.choice - WEAR; } else if (inp.choice) story.choose(w, p, inp.choice);
  if (p.want !== undefined && p.want !== (p.kit || 0) && p.st === 'free' && !w.encs.some(e => e.st === 'live')) wear(w, p);
  if (p.safe > 0) p.safe--; if (p.cd > 0) p.cd--; if (p.rip > 0) p.rip--; if (p.swift > 0) p.swift--;
  if (p.stop > 0) { p.stop--; return; }                       // the blow is felt: both stand still for an instant
  p.t++;
  p.lock = inp.lock || 0; p.pitch = clamp(inp.pitch || 0, -1.35, 1.35);
  if (p.stamW > 0) p.stamW--; else if (p.stam < R.stamMax) p.stam = Math.min(R.stamMax, p.stam + R.stamRegen * (has(p, 'moth') ? .85 : 1) * (p.block ? .35 : p.winded ? .7 : 1));
  if (p.winded && p.stam > 28) p.winded = false;
  const ml = hyp(inp.mx, inp.mz), mx = ml > 1 ? inp.mx / ml : inp.mx, mz = ml > 1 ? inp.mz / ml : inp.mz, mag = Math.min(1, ml);
  if (p.root > 0) p.root--;

  // block: held, only while the hands are free or a swing may still be called off
  const wantB = c.canBlock && !!(held & B.BLOCK) && !p.winded;
  if (wantB && !p.block && (p.st === 'free' || (p.st === 'atk' && canCut(p)))) {
    if (p.st === 'atk' || p.st === 'charge') { go(p, 'free'); p.mv = null; }
    p.block = true; p.blockT = 0; p.parryOk = !!(edge & B.BLOCK) && p.blockGap > R.parryGap; emit(w, 'guard', { id: p.id });
  } else if (p.block && (!wantB || p.st !== 'free')) { p.block = false; p.blockGap = 0; }
  if (p.block) p.blockT++; else p.blockGap++;

  switch (p.st) {
    case 'free': {
      if (begin(w, p, c, inp, held)) break;
      const aim = !c.canBlock && (held & B.BLOCK), sprint = (held & B.SPRINT) && mag > .5 && !p.block && !aim && !p.winded && !p.root;
      let sp = aim && has(p, 'stride') ? c.speed * .92 : p.block || aim ? c.guardSpeed : sprint ? c.sprint : c.speed; if (p.root) sp = 0;
      if (sprint) { p.stam = Math.max(0, p.stam - R.sprintCost); p.stamW = Math.max(p.stamW, 6); if (p.stam <= 0) p.winded = true; }
      p.sprint = !!sprint; walk(w, p, mx * sp, mz * sp, .2);
      if (inp.b & B.STRAFE || p.block || aim || p.lock) p.yaw = turnTo(p.yaw, inp.yaw, .28); else if (mag > .1) p.yaw = turnTo(p.yaw, Math.atan2(mx, mz), .2);
      // using things: a talk, a fire, a friend on the ground
      p.near = story.nearest(w, p);
      if ((held & B.USE) && p.near && !w.talk) { p.use = { id: p.near.id, t: 0, need: p.near.t || 1 }; go(p, 'use'); }
      break;
    }
    case 'use': {
      const n = story.nearest(w, p); walk(w, p, 0, 0, .3); p.near = n;
      if (!(held & B.USE) && p.use.need > 1 || !n || n.id !== p.use.id || (edge & (B.DODGE | B.LIGHT))) { p.use = null; go(p, 'free'); break; }
      p.yaw = turnTo(p.yaw, Math.atan2(n.x - p.x, n.z - p.z), .15);
      if (++p.use.t >= p.use.need) { const id = p.use.id; p.use = null; go(p, 'usedone'); story.used(w, p, id); }
      break;
    }
    case 'usedone': if (!(held & B.USE)) go(p, 'free'); walk(w, p, 0, 0, .3); break;
    case 'charge': {
      const m = moveOf(p, 'h'); aimBody(w, p, inp, m.turn * .8); walk(w, p, mx * .9, mz * .9, .2);
      p.chargeT++;
      if (p.buf?.a === 'dodge' && dodge(w, p, c, mx, mz)) break;
      if (p.chargeT === m.charge) emit(w, 'charged', { id: p.id });
      if (!(held & B.HEAVY) || p.chargeT > m.charge + 50) attack(w, p, p.chargeT >= m.charge ? 'hc' : 'h', inp, p.chargeT >= m.charge ? 0 : Math.min(m.su - 7, p.chargeT)), p.chargeT >= m.charge && has(p, 'oath') && (p.hp = Math.max(1, p.hp - 6));
      break;
    }
    case 'draw': {
      const full = K.drawOf(p), was = p.draw; aimBody(w, p, inp, .3); p.draw = Math.min(full, p.draw + 1); if (p.draw === full && was < full) emit(w, 'drawn', { id: p.id });
      if (has(p, 'breath')) { p.held = p.draw === full ? (p.held || 0) + 1 : 0; if (p.held === BREATH) emit(w, 'charged', { id: p.id }); }
      const sp = p.root ? 0 : has(p, 'stride') ? c.speed * .92 : c.guardSpeed; walk(w, p, mx * sp, mz * sp, .2);
      if (p.buf?.a === 'dodge' && dodge(w, p, c, mx, mz)) break;
      if (p.buf?.a === 'heavy' && begin(w, p, c, inp, held)) break;
      if (!(held & B.LIGHT) && p.t > 9) { loose(w, p, inp, p.draw / full); p.buf = null; go(p, 'loosed'); }
      break;
    }
    case 'loosed': { aimBody(w, p, inp, .2); walk(w, p, mx * c.guardSpeed, mz * c.guardSpeed, .2); if (p.t > 5 && p.buf && begin(w, p, c, inp, held)) break; if (p.t > 13) go(p, 'free'); break; }
    case 'atk': swing(w, p, c, inp, held, mx, mz); break;
    case 'dodge': {
      const d = c.dodge, k = p.t / d.t, v = d.dist * 1.9 / d.t * 60 * Math.max(0, 1 - k) ** .9;
      p.vx = p.dx * v; p.vz = p.dz * v; moveBy(w, p, p.vx / 60, p.vz / 60);
      if (p.t >= d.t - 7 && p.buf && p.buf.a !== 'dodge' && begin(w, p, c, inp, held)) break;
      if (p.t >= d.t) go(p, 'free'); break;
    }
    case 'drink': walk(w, p, mx * 1.3, mz * 1.3, .2);
      if (p.buf?.a === 'dodge' && dodge(w, p, c, mx, mz)) break;
      if (p.t === K.drinkOf(p) - 18) { p.flasks--; p.hp = Math.min(p.maxHp, p.hp + p.maxHp * K.healOf(p)); emit(w, 'heal', { id: p.id }); }
      if (p.t >= K.drinkOf(p)) go(p, 'free'); break;
    case 'hurt': case 'broken': walk(w, p, 0, 0, .12); if (p.st === 'hurt' && p.t > p.dur * .6 && p.buf?.a === 'dodge' && dodge(w, p, c, mx, mz)) break; if (p.t >= p.dur) go(p, 'free'); break;
    case 'down': {
      p.near = null; p.bleed--;
      // alone, a fallen player gets up once by his own strength; with friends they have to come
      if (w.players.length === 1 && p.wind > 0 && p.t > 150) { p.wind--; stand(w, p, .35); emit(w, 'wind', { id: p.id }); }
      break;
    }
    case 'rise': if (p.t > 34) go(p, 'free'); break;
  }
  if (p.buf && --p.buf.t <= 0) p.buf = null;
}
export function stand(w, p, f) { p.hp = Math.max(p.hp, Math.round(p.maxHp * f)); p.safe = 70; p.stam = R.stamMax; p.winded = false; p.root = 0; go(p, 'rise'); emit(w, 'rise', { id: p.id }); }

function walk(w, p, vx, vz, k) { p.vx += (vx - p.vx) * k; p.vz += (vz - p.vz) * k; if (hyp(p.vx, p.vz) > .02) moveBy(w, p, p.vx / 60, p.vz / 60); }
function aimBody(w, p, inp, k) { p.yaw = turnTo(p.yaw, p.aim ?? inp.yaw, k); }
const canCut = p => { if (p.st !== 'atk') return false; const m = moveOf(p, p.mv); return p.t < m.su * R.commit || p.t >= m.su + m.ac + m.cd; };

/** start what was pressed, if it may start now. The newest press wins. */
function begin(w, p, c, inp, held) {
  const a = p.buf?.a; if (!a) return false;
  const ml = hyp(inp.mx, inp.mz);
  if (a === 'dodge') return dodge(w, p, c, ml ? inp.mx / ml : 0, ml ? inp.mz / ml : 0);
  if (a === 'drink') { if (p.flasks < 1 || p.hp >= p.maxHp) { p.buf = null; emit(w, 'no', { id: p.id, why: p.flasks < 1 ? 'flask' : 'full' }); return false; } p.buf = null; go(p, 'drink'); emit(w, 'drink', { id: p.id }); return true; }
  if (a === 'skill') { if (p.cd > 0) { p.buf = null; emit(w, 'no', { id: p.id, why: 'skill' }); return false; } p.cd = K.cdOf(p); if (c.skill === 'pin') { p.buf = null; aimNow(w, p, inp); p.yaw = inp.yaw; loose(w, p, inp, 1, true); go(p, 'loosed'); return true; } attack(w, p, c.skill, inp); return true; }
  if (p.winded || p.stam <= 0) { if (p.buf.t === 1) emit(w, 'no', { id: p.id, why: 'breath' }); return false; }
  if (a === 'light') {
    if (c.light === 'draw') { p.buf = null; p.draw = p.swift > 0 ? K.drawOf(p) - 3 : 0; p.swift = 0; p.held = 0; p.aim = undefined; go(p, 'draw'); emit(w, 'draw', { id: p.id }); return true; }
    if (c.light === 'c1') { attack(w, p, 'c1', inp); return true; }
    if (p.rip > 0) { p.rip = 0; attack(w, p, 'riposte', inp); return true; }
    attack(w, p, p.st === 'free' && p.sprint && hyp(p.vx, p.vz) > 5 ? 'run' : 'l1', inp); return true;
  }
  if (a === 'heavy') {
    if (c.heavy === 'pull') { if (!w.foes.some(e => foeOk(e) && e.th > 0 && hyp(e.x - p.x, e.z - p.z) < MOVES.pull.reach)) { p.buf = null; emit(w, 'no', { id: p.id, why: 'thread' }); return false; } attack(w, p, 'pull', inp); return true; }
    if (c.heavy === 'kick') { attack(w, p, 'kick', inp); return true; }
    p.buf = null; aimNow(w, p, inp); p.chargeT = 0; p.mv = 'h'; go(p, 'charge'); emit(w, 'swing', { id: p.id, mv: 'charge' }); return true;
  }
  return false;
}
/** a little help with the direction of a blow: only towards something already nearly in front. The same in every camera. */
function aimNow(w, p, inp, far) {
  let best = null, bd = 1e9; if (far) return aimFar(w, p, inp, far); const lock = p.lock && w.foes.find(e => e.id === p.lock && foeOk(e));
  if (lock) best = lock; else for (const e of w.foes) { if (!foeOk(e) || e.st === 'stand') continue; const d = hyp(e.x - p.x, e.z - p.z) - e.r; if (d > 4.2) continue; const off = Math.abs(wrap(Math.atan2(e.x - p.x, e.z - p.z) - inp.yaw)); if (off > .75) continue; const s = d + off * 3; if (s < bd) { bd = s; best = e; } }
  p.aimId = best ? best.id : 0; p.aim = best ? Math.atan2(best.x - p.x, best.z - p.z) : inp.yaw;
}
/** for what flies: whoever is nearest to the middle of the view, and to be seen from here */
function aimFar(w, p, inp, far) {
  let best = null, bd = 1e9; for (const e of w.foes) { if (!foeOk(e)) continue; const d = hyp(e.x - p.x, e.z - p.z); if (d - e.r > far) continue; const off = Math.abs(wrap(Math.atan2(e.x - p.x, e.z - p.z) - inp.yaw)); if (e.id !== p.lock && (off > .3 + Math.atan(e.r / Math.max(d, .5)) || e.st === 'stand' && off > .12)) continue; if (!sight(p.x, p.z, e.x, e.z, 1.4)) continue; const s = e.id === p.lock ? -1 : off * 6 + d * .06; if (s < bd) { bd = s; best = e; } }
  p.aimId = best ? best.id : 0; p.aim = best ? Math.atan2(best.x - p.x, best.z - p.z) : inp.yaw;
}
export const foeOk = e => e.st !== 'dead' && e.st !== 'yield' && e.st !== 'leave' && e.st !== 'gone';
function attack(w, p, mv, inp, skip = 0) {
  const m = moveOf(p, mv); p.buf = null; aimNow(w, p, inp, m.cast ? m.cast === 'knot' ? m.reach : 15 : 0); p.mv = mv; p.hit = []; p.block = false; spend(p, m.stam); go(p, 'atk'); p.t = skip; emit(w, 'swing', { id: p.id, mv });
}
function swing(w, p, c, inp, held, mx, mz) {
  const m = moveOf(p, p.mv), end = m.su + m.ac; if (m.arc === 360 && p.t === m.su + 1) emit(w, 'whirl', { id: p.id, r: m.reach });
  if (p.t <= m.su) { const e = p.aimId && w.foes.find(o => o.id === p.aimId); if (e && foeOk(e)) p.aim = Math.atan2(e.x - p.x, e.z - p.z); p.yaw = turnTo(p.yaw, p.aim, m.turn); }
  if (m.cast) { if (!p.aimId && p.t <= m.su) p.aim = inp.yaw; const sp = p.root > 0 ? 0 : c.guardSpeed; walk(w, p, mx * sp, mz * sp, .2); if (p.t === m.su + 1) cast(w, p, m, inp); if (m.cast === 'needle' && !p.buf && held & B.LIGHT && p.t >= end + m.cn && !p.winded) { attack(w, p, m.next, inp); return; } }
  // the step into the blow; it stops where the enemy stands
  else if (p.t <= end && p.root <= 0) {
    let v = m.lunge / end; const fx = Math.sin(p.yaw), fz = Math.cos(p.yaw);
    for (const e of w.foes) if (foeOk(e)) { const ex = e.x - p.x, ez = e.z - p.z, f = ex * fx + ez * fz; if (f > 0 && Math.abs(ex * fz - ez * fx) < e.r + .3 && f < e.r + p.r + .45) v = 0; }
    p.vx = fx * v * 60; p.vz = fz * v * 60; moveBy(w, p, fx * v, fz * v);
  } else walk(w, p, 0, 0, .2);
  if (!m.cast && p.t > m.su && p.t <= end) {
    for (const e of w.foes) if (foeOk(e) && !p.hit.includes(e.id) && inArc(p, e, m)) {
      p.hit.push(e.id); const back = e.st === 'move' || e.st === 'stagger';
      foeHit(w, p, e, m.dmg, m.poise, { heavy: !!m.heavy, push: m.push, stop: m.stop, dir: Math.atan2(e.x - p.x, e.z - p.z) }); p.stop = Math.max(p.stop, m.stop); if (p.mv === 'riposte' || p.mv === 'hc') well(w, p, 2);
    }
    if (m.wave && p.t === m.su + 1) addZone(w, { ...(has(p, 'round') ? { kind: 'circle', x: p.x, z: p.z, r: 4.3 } : { kind: 'lane', x: p.x, z: p.z, yaw: p.yaw, ...(has(p, 'long') ? { len: 15, w: .9 } : { len: 9, w: 1.1 }) }), at: 9, dmg: 42, poise: 80, team: 'p', src: p.id });
    if (p.t === end && p.mv === 'kick' && p.hit.length && has(p, 'vault')) { p.dx = -Math.sin(p.yaw); p.dz = -Math.cos(p.yaw); p.buf = null; p.mv = null; p.neat = 0; go(p, 'dodge'); emit(w, 'dodge', { id: p.id }); return; }
  }
  if (p.buf) {
    if (p.buf.a === 'dodge' && canCut(p)) { dodge(w, p, c, mx, mz); return; }
    if (p.t >= end + m.cn && p.buf.a !== 'dodge') { if (p.buf.a === 'light' && m.next && c.light !== 'draw' && !p.winded) { attack(w, p, m.next, inp); return; } if (begin(w, p, c, inp, held)) return; }
  }
  if (p.t >= end + m.cn && hyp(mx, mz) > .3 && p.t >= end + m.rc * .7) { go(p, 'free'); return; }   // walking away ends the last of a recovery
  if (p.t >= end + m.rc) go(p, 'free');
}
/** the one test for every blow, near or far, first person or third */
export function inArc(a, b, m) {
  const dx = b.x - a.x, dz = b.z - a.z, d = hyp(dx, dz); if (d - b.r > m.reach) return false;
  if (d < a.r + b.r + .15) return Math.abs(wrap(Math.atan2(dx, dz) - a.yaw)) < 2;
  const pad = Math.asin(Math.min(.95, b.r / d)); if (Math.abs(wrap(Math.atan2(dx, dz) - a.yaw)) > m.arc * Math.PI / 360 + pad) return false;
  return sight(a.x, a.z, b.x, b.z, 1.4);
}
function dodge(w, p, c, dx, dz) {
  if (p.winded || p.stam <= 0 || p.root > 0) { if (p.buf) p.buf.t = Math.min(p.buf.t, 2); return false; }
  p.buf = null; if (!dx && !dz) { dx = -Math.sin(p.yaw); dz = -Math.cos(p.yaw); } const l = hyp(dx, dz) || 1; p.dx = dx / l; p.dz = dz / l;
  spend(p, c.dodge.stam * (has(p, 'strap') ? .67 : 1)); p.block = false; p.mv = null; p.neat = 0; if (has(p, 'swallow')) p.swift = c.dodge.t + 30; go(p, 'dodge'); emit(w, 'dodge', { id: p.id }); return true;
}
/** what the Threadbinder does with her hands, at the moment it leaves them */
function cast(w, p, m, inp) {
  const e = p.aimId && w.foes.find(o => o.id === p.aimId && foeOk(o));
  if (m.cast === 'needle') {
    const d = e ? hyp(e.x - p.x, e.z - p.z) : 9, yaw = p.yaw + m.side * .3 * Math.min(1, d / 8), y = standY(w.mod, p.x, p.z) + 1.3, sp = 23 / 60, pt = e ? Math.atan2(standY(w.mod, e.x, e.z) + e.h * .55 - y, d) : p.pitch;
    w.shots.push({ id: w.nid++, kind: 'needle', team: 'p', src: p.id, tgt: e ? e.id : 0, x: p.x + Math.sin(yaw) * .45, y, z: p.z + Math.cos(yaw) * .45, vx: Math.sin(yaw) * Math.cos(pt) * sp, vy: Math.sin(pt) * sp, vz: Math.cos(yaw) * Math.cos(pt) * sp, dmg: m.dmg, poise: m.poise, firm: !!m.firm, life: 42 });
  } else if (m.cast === 'pull') {
    if (has(p, 'ravel')) p.cd = Math.max(0, p.cd - 15 * w.foes.reduce((n, o) => n + (foeOk(o) && o.th > 0 && hyp(o.x - p.x, o.z - p.z) < m.reach ? o.th : 0), 0)); const all = w.foes.filter(o => foeOk(o) && o.th > 0 && hyp(o.x - p.x, o.z - p.z) < m.reach); if (!all.length) return;
    // one alone comes towards her, several are thrown together
    const one = all.length < 2, cx = one ? p.x : all.reduce((s, o) => s + o.x, 0) / all.length, cz = one ? p.z : all.reduce((s, o) => s + o.z, 0) / all.length;
    for (const o of all) { const n = o.th; o.th = 0; emit(w, 'taut', { id: o.id, by: p.id, n }); foeHit(w, p, o, m.dmg * n, m.poise * n, { heavy: true, threads: true, shot: true, stop: 3 + n, dir: Math.atan2(cx - o.x, cz - o.z) }); drag(o, cx, cz, one ? 2.6 : 1.1, .7 * n); if (n > 2) well(w, p, 2);
      if (foeOk(o)) { if (has(p, 'thimble')) bind(w, o, 1); if (n > 3 && has(p, 'cold') && !FOES[o.kind].boss) o.pin = Math.max(o.pin, 100); } else if (has(p, 'scatter')) for (const q of nearest(w, o, 6, 2)) { bind(w, q, 2); emit(w, 'leap', { id: q.id, from: o.id }); } }
  } else if (m.cast === 'knot') {
    const d = has(p, 'feet') ? 0 : e ? Math.min(m.reach, hyp(e.x - p.x, e.z - p.z)) : 7; addZone(w, { kind: 'circle', knot: true, team: 'p', src: p.id, x: p.x + Math.sin(p.yaw) * d, z: p.z + Math.cos(p.yaw) * d, r: m.r, at: m.at, yaw: p.yaw });
  }
}
/** those who stand nearest to an enemy, not further than r */
const nearest = (w, e, r, n) => w.foes.filter(o => o !== e && foeOk(o) && o.st !== 'stand' && hyp(o.x - e.x, o.z - e.z) < r).sort((a, b) => hyp(a.x - e.x, a.z - e.z) - hyp(b.x - e.x, b.z - e.z)).slice(0, n);
/** pulled towards a point, but no nearer than gap and no further than far. What is too big stays where it is */
function drag(e, x, z, gap, far) { if (FOES[e.kind].boss || !foeOk(e)) return; const dx = x - e.x, dz = z - e.z, d = hyp(dx, dz), n = clamp(d - gap, 0, far) * 8.4; if (d > .01) { e.vx += dx / d * n; e.vz += dz / d * n; } }
export function bind(w, e, n) { if (!foeOk(e)) return; e.th = Math.min(R.threads, (e.th || 0) + n); e.thT = R.threadT; emit(w, 'thread', { id: e.id, n: e.th }); }
/** a needle turns towards what it was meant for, as far as a thing that fast can */
function steer(w, s) {
  const e = s.tgt && (s.team === 'p' ? w.foes.find(o => o.id === s.tgt && foeOk(o)) : null); if (!e) return;
  const v = Math.hypot(s.vx, s.vy, s.vz), dx = e.x - s.x, dz = e.z - s.z, d = hyp(dx, dz), y = standY(w.mod, e.x, e.z) + e.h * .55 - s.y, a = turnTo(Math.atan2(s.vx, s.vz), Math.atan2(dx, dz), .11), pt = Math.atan2(y, d);
  s.vx = Math.sin(a) * Math.cos(pt) * v; s.vz = Math.cos(a) * Math.cos(pt) * v; s.vy = Math.sin(pt) * v;
}
const BREATH = 30;
function loose(w, p, inp, k, pin) {
  const pitch = p.pitch, yaw = p.yaw = pin ? inp.yaw : turnTo(p.yaw, inp.yaw, 9), sp = (26 + 26 * k) / 60, y = standY(w.mod, p.x, p.z) + 1.5;
  spend(p, pin ? 0 : 6 + 5 * k);
  const hard = pin ? 1 : (has(p, 'swallow') ? .87 : 1) * (p.held >= BREATH ? 1.5 : 1), three = !pin && k >= 1 && has(p, 'fork'), on = pin ? has(p, 'through') : k >= 1 && has(p, 'heart'); p.held = 0; const vol = three ? w.nid : 0;
  for (const a of three ? [0, -.11, .11] : [0]) { const s = Math.sin(yaw + a), z = Math.cos(yaw + a); w.shots.push({ id: w.nid++, kind: pin ? 'pin' : 'arrow', team: 'p', src: p.id, x: p.x + s * .5, y, z: p.z + z * .5, vx: s * Math.cos(pitch) * sp, vy: Math.sin(pitch) * sp, vz: z * Math.cos(pitch) * sp, dmg: pin ? 22 : (5 + 17 * k * k) * hard * (three ? .85 : 1), poise: pin ? 70 : (6 + 16 * k) * (three ? .85 : 1), life: 110, full: k >= 1, ...(three ? { vol, got: [] } : {}), ...(on ? { on: [] } : {}), ...(pin && has(p, 'net') ? { net: 3.4 } : {}) }); }
  emit(w, 'loose', { id: p.id, power: k, pin: !!pin });
}

/** everything that can hurt a player comes through here. a = { dmg, guard, w, zone, shot }. Returns what came of it. */
export function hurtPlayer(w, src, p, a, dir) {
  if (!alive(p) || p.safe > 0 || p.st === 'rise') return 'none';
  const c = CLASSES[p.cls], D = { ...DIFF[w.diff] };
  if (p.st === 'dodge' && p.t >= c.dodge.i0 && p.t <= c.dodge.i1) { if (!p.hit.includes('d' + p.t)) { p.stats.dodge++; p.stam = Math.min(R.stamMax, p.stam + 12); } if (!p.neat) { p.neat = 1; well(w, p, p.cls === 'way' ? 2 : 1); if (has(p, 'glass')) p.cd = Math.max(0, p.cd - 90); } p.safe = Math.max(p.safe, 6); emit(w, 'evade', { id: p.id, by: src?.id }); return 'evade'; }
  const from = src && !a.zone ? Math.atan2(src.x - p.x, src.z - p.z) : dir + Math.PI, front = Math.abs(wrap(from - p.yaw)) < 1.25;
  if (p.block && front && !a.zone) {
    if (p.parryOk && p.blockT <= D.parry) {
      p.stats.parry++; p.stam = Math.min(R.stamMax, p.stam + 30); p.winded = false; p.stop = 7; p.rip = c.melee ? has(p, 'judge') ? 42 : 70 : 0; p.safe = 14; p.blockT = 0; well(w, p, 3); if (has(p, 'glass')) p.cd = Math.max(0, p.cd - 90);
      emit(w, 'parry', { id: p.id, by: src?.id, x: p.x + Math.sin(p.yaw) * .8, z: p.z + Math.cos(p.yaw) * .8 });
      if (!a.shot && src) interrupt(w, src, FOES[src.kind].boss ? 0 : 1, FOES[src.kind].boss ? 60 : 999, p);
      if (has(p, 'bell')) addZone(w, { kind: 'circle', bell: true, x: p.x, z: p.z, r: 3.4, at: 3, dmg: 14, poise: 40, team: 'p', src: p.id });
      if (has(p, 'web')) for (const e of w.foes) if (e !== src && foeOk(e) && e.st !== 'stand' && hyp(e.x - p.x, e.z - p.z) < 5) bind(w, e, 2);
      if (c.ward && src?.id) { bind(w, src, 3); if (a.shot) { const d = hyp(src.x - p.x, src.z - p.z) || 1, v = 30 / 60; w.shots.push({ id: w.nid++, kind: 'needle', team: 'p', src: p.id, tgt: src.id, x: p.x + (src.x - p.x) / d * .8, y: standY(w.mod, p.x, p.z) + 1.3, z: p.z + (src.z - p.z) / d * .8, vx: (src.x - p.x) / d * v, vy: 0, vz: (src.z - p.z) / d * v, dmg: 26, poise: 30, firm: true, life: 60 }); } }
      return 'parry';
    }
    const cost = (a.guard ?? 20) * (has(p, 'bell') ? 1.5 : 1); if (has(p, 'snag') && src?.kind) bind(w, src, 1); p.hp -= a.dmg * D.dmg * (1 - c.guard); spend(p, cost); p.stop = 4; emit(w, 'blocked', { id: p.id, by: src?.id, x: p.x + Math.sin(p.yaw) * .7, z: p.z + Math.cos(p.yaw) * .7 });
    p.vx = -Math.sin(from) * 3; p.vz = -Math.cos(from) * 3;
    if (p.stam <= 0) { p.block = false; p.dur = 52; go(p, 'broken'); emit(w, 'guardbreak', { id: p.id }); }
    if (p.hp <= 0) fall(w, p); prick(w, p, src, a); return 'block';
  }
  const dmg = a.dmg * D.dmg; p.hp -= dmg; p.stats.taken += dmg; prick(w, p, src, a);
  if (p.st === 'charge' && has(p, 'steady') && p.hp > 0) { p.safe = R.hurtSafe; p.stop = 3; w.stress = Math.min(1, w.stress + dmg / p.maxHp * .5); emit(w, 'hurt', { id: p.id, by: src?.id, dmg, big: false, from }); return 'hit'; }
  p.safe = R.hurtSafe; p.block = false; p.buf = null; p.draw = 0;
  const big = a.w === 'heavy'; p.dur = big ? 36 : 18; p.safe = p.dur + R.hurtSafe; p.stop = big ? 8 : 5; if (a.root) p.root = a.root;
  const kb = big ? 7 : 3; p.vx = -Math.sin(from) * kb; p.vz = -Math.cos(from) * kb;
  w.stress = Math.min(1, w.stress + dmg / p.maxHp * .5);
  emit(w, 'hurt', { id: p.id, by: src?.id, dmg, big, from }); if (p.hp <= 0) fall(w, p); else { p.use = null; go(p, 'hurt'); }
  return 'hit';
}
/** the thorn clasp: whoever comes that close pays for it */
function prick(w, p, src, a) { if (src?.kind && !a.shot && !a.zone && foeOk(src) && has(p, 'thorn')) foeHit(w, p, src, 14, 16, { shot: true, soft: true, stop: 2, dir: Math.atan2(src.x - p.x, src.z - p.z) }); }
function fall(w, p) { p.hp = 0; p.bleed = R.bleed; p.use = null; p.block = false; p.stats.down++; w.stress = Math.min(1, w.stress + .35); go(p, 'down'); emit(w, 'down', { id: p.id }); }

export function addZone(w, z) { const o = { id: w.nid++, t: 0, ...z }; w.zones.push(o); emit(w, 'zone', { id: o.id, kind: o.kind, team: o.team }); return o; }
/** a wave through the floor: how far it has come */
export const waveR = z => 1.6 + Math.max(0, z.t - z.at) * z.v;
export function inZone(z, a) {
  const dx = a.x - z.x, dz = a.z - z.z, d = hyp(dx, dz);
  if (z.kind === 'circle') return d < z.r + a.r * .4;
  if (z.kind === 'wave') return z.t >= z.at && d < z.r && Math.abs(d - waveR(z)) < .42 + a.r * .4;
  if (z.kind === 'lane') { const s = Math.sin(z.yaw), c = Math.cos(z.yaw), f = dx * s + dz * c, q = Math.abs(dx * c - dz * s); return f > -.2 && f < z.len && q < z.w + a.r * .4; }
  if (d > z.r || d < 2.2) return false; const n = 6, i = Math.floor(((Math.atan2(dx, dz) + Math.PI * 2 + z.yaw) % (Math.PI * 2)) / (Math.PI * 2) * n) % n; return z.on.includes(i);
}
function stepZones(w) {
  for (const z of w.zones) {
    const src = byId(w, z.src);
    if (z.team === 'e' && z.t < z.at && (!src || src.st !== 'atk')) { z.cut = true; continue; }   // break the one who calls it and it never lands
    if (src && src.stop > 0 && z.t < z.at) continue;
    z.t++;
    if (z.kind === 'wave') { if (z.t === z.at) emit(w, 'burst', { id: z.id, kind: z.kind, x: z.x, z: z.z, team: z.team }); if (z.t >= z.at) for (const p of w.players) if (alive(p) && !(z.hits ||= []).includes(p.id) && inZone(z, p)) { const r = hurtPlayer(w, src, p, { dmg: z.dmg, w: z.w8, zone: true }, Math.atan2(p.x - z.x, p.z - z.z)); if (r !== 'none') z.hits.push(p.id); } continue; }
    if (z.t === z.at) {
      emit(w, 'burst', { id: z.id, kind: z.kind, x: z.x, z: z.z, team: z.team });
      if (z.team === 'e') { for (const p of w.players) if (inZone(z, p)) hurtPlayer(w, src, p, { dmg: z.dmg, w: z.w8 || 'light', root: z.root, zone: true }, Math.atan2(p.x - z.x, p.z - z.z)); }
      else if (z.knot) { const m = src ? moveOf(src, 'knot') : MOVES.knot; for (const e of w.foes) if (foeOk(e) && inZone(z, e)) { foeHit(w, src, e, m.dmg, m.poise, { heavy: true, threads: true, stop: 4, dir: Math.atan2(z.x - e.x, z.z - e.z) }); if (!foeOk(e)) continue; bind(w, e, m.threads); if (!FOES[e.kind].boss) e.pin = m.hold; well(w, src, 1); drag(e, z.x, z.z, .8, 3.2); } }
      else for (const e of w.foes) if (foeOk(e) && inZone(z, e)) { foeHit(w, src, e, z.dmg, z.poise, { heavy: !z.bell, soft: z.bell, push: .8, stop: z.bell ? 3 : 6, dir: z.yaw ?? Math.atan2(e.x - z.x, e.z - z.z) }); if (!z.bell) well(w, src, 1); }
    }
  }
  w.zones = w.zones.filter(z => !z.cut && z.t < z.at + (z.kind === 'wave' ? (z.r - 1.6) / z.v : 34));
}
function stepShots(w) {
  for (const s of w.shots) {
    if (--s.life <= 0) { s.dead = 1; continue; }
    const x0 = s.x, z0 = s.z, y0 = s.y; if (s.kind === 'needle') steer(w, s); else s.vy -= (s.team === 'p' ? .0021 : .0008); s.x += s.vx; s.y += s.vy; s.z += s.vz;
    const list = s.team === 'p' ? w.foes.filter(e => foeOk(e) && !s.on?.includes(e.id)) : w.players.filter(alive); let best = null, bt = 2;
    for (const a of list) { const dx = s.x - x0, dz = s.z - z0, l = dx * dx + dz * dz || 1e-9, t = clamp(((a.x - x0) * dx + (a.z - z0) * dz) / l, 0, 1), d = hyp(x0 + dx * t - a.x, z0 + dz * t - a.z), y = y0 + (s.y - y0) * t - standY(w.mod, a.x, a.z); if (d < a.r + .12 && y > -.1 && y < a.h + .1 && t < bt) { bt = t; best = a; s.hy = y; } }
    if (best) {
      s.dead = 1; if (s.vol) { if (s.got.includes(best.id)) { emit(w, 'stick', { x: s.x, y: s.y, z: s.z, vx: s.vx, vy: s.vy, vz: s.vz }); continue; } for (const q of w.shots) if (q.vol === s.vol) q.got.push(best.id); }   // one arrow of three counts on one enemy: it is for many, not for more
      if (s.kind === 'needle') { bind(w, best, 1); foeHit(w, byId(w, s.src), best, s.dmg, s.poise, { shot: true, threads: true, soft: !s.firm, push: s.firm ? .3 : 0, stop: 2, dir: Math.atan2(s.vx, s.vz), y: s.hy }); const p = byId(w, s.src); if (s.firm && p && has(p, 'spindle')) for (const q of nearest(w, best, 5, 1)) { bind(w, q, 1); emit(w, 'leap', { id: q.id, from: best.id }); } }
      else if (s.team === 'p') { if (s.on) { s.on.push(best.id); s.dead = 0; } const p = byId(w, s.src), hd = s.hy > best.h * .8 && !FOES[best.kind].boss; foeHit(w, p, best, s.dmg * (hd ? 1.6 : 1) * (s.net ? .6 : 1), s.poise * (hd ? 1.5 : 1), { shot: true, head: hd, push: .3, stop: 3, pin: s.kind === 'pin', heavy: s.kind === 'pin', dir: Math.atan2(s.vx, s.vz), y: s.hy }); if (s.kind === 'pin' || hd && s.full) well(w, p, 1);
        if (s.net) { emit(w, 'whirl', { id: best.id, r: s.net }); for (const q of nearest(w, best, s.net, 9)) foeHit(w, p, q, s.dmg * .5, s.poise * .6, { shot: true, pin: true, heavy: true, stop: 3, dir: Math.atan2(q.x - best.x, q.z - best.z) }); } }
      else { const r = hurtPlayer(w, byId(w, s.src) || { x: x0, z: z0, kind: 'marksman' }, best, { dmg: s.dmg, guard: s.guard, w: 'light', shot: true }, Math.atan2(s.vx, s.vz)); if (r === 'evade') s.dead = 0; }
      continue;
    }
    if (s.y < standY(w.mod, s.x, s.z) || !sight(x0, z0, s.x, s.z, s.y - standY(w.mod, s.x, s.z)) || solids().some(o => o.h > s.y && hyp(o.x - s.x, o.z - s.z) < (o.hx === undefined ? o.r : Math.min(o.hx, o.hz)))) { s.dead = 1; emit(w, s.kind === 'needle' ? 'fizz' : 'stick', { x: s.x, y: s.y, z: s.z, vx: s.vx, vy: s.vy, vz: s.vz }); }
  }
  w.shots = w.shots.filter(s => !s.dead);
}
function separate(w) {
  const all = [...w.players.filter(p => p.st !== 'dodge' && alive(p)), ...w.foes.filter(e => e.st !== 'dead' && e.st !== 'leave' && !(e.st === 'atk' && MOVES[e.mv].contact && e.t > MOVES[e.mv].su))];
  for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
    const a = all[i], b = all[j], dx = b.x - a.x, dz = b.z - a.z, d = hyp(dx, dz), m = a.r + b.r; if (d >= m) continue;
    const k = (m - d) * .5, ux = d > 1e-4 ? dx / d : 1, uz = d > 1e-4 ? dz / d : 0, hv = e => e.kind && (FOES[e.kind].boss || e.st === 'yield' || e.st === 'stand') ? 0 : 1, ha = hv(a), hb = hv(b), s = ha + hb || 1;
    if (ha) moveBy(w, a, -ux * k * 2 * ha / s, -uz * k * 2 * ha / s); if (hb) moveBy(w, b, ux * k * 2 * hb / s, uz * k * 2 * hb / s);
  }
}
