// How the enemies think. Three rules keep a crowd fair:
// 1. only so many may attack at once, and never two starting at the same moment (turns);
// 2. those who wait keep their distance and spread out, so the danger can be read;
// 3. a blow from behind somebody's back is announced for longer, and every blow locks its direction before it lands.
import { MOVES, FOES, DIFF, RULES as R } from './data.js';
import { hyp, wrap, turnTo, clamp, nav, sight } from './geo.js';
import { rnd, emit, alive, moveBy, inArc, hurtPlayer, addZone, foeOk } from './sim.js';

import { has, REST as LENS, WORTH } from './kit.js';

export function makeFoe(w, kind, x, z, enc, o = {}) {
  const f = FOES[kind], n = w.players.length, hp = Math.round(f.hp * DIFF[w.diff].hp * (f.boss ? n * 1.08 - .08 : 1 + (n - 1) * .6));
  const e = { id: w.nid++, team: 'e', kind, x, z, hx: x, hz: z, yaw: o.yaw ?? Math.PI, vx: 0, vz: 0, r: f.r, h: f.h, hp, maxHp: hp, poise: f.poise, poiseW: 0, gp: f.guard || 0, st: o.st || 'idle', t: 0, mv: null, hit: [], stop: 0, cd: 40 + Math.floor(rnd(w) * 60), tgt: 0, side: rnd(w) < .5 ? 1 : -1, enc, extra: 0, n: 0, pin: 0, th: 0, thT: 0, phase: 1, dur: 0, open: 0, count: 0 };
  w.foes.push(e); return e;
}
/** what a fight was worth grows with everyone who is beaten in it */
const worth = (w, e) => { const E = w.encs.find(q => q.id === e.enc); if (E) E.worth = (E.worth || 0) + WORTH[e.kind]; };
const set = (e, st) => { e.st = st; e.t = 0; };
export const mates = (w, e) => w.foes.filter(o => o.enc === e.enc && o !== e && foeOk(o));

/** a blow that arrives at an enemy */
export function foeHit(w, p, e, dmg, poise, o) {
  const f = FOES[e.kind]; if (e.st === 'stand') { emit(w, 'provoke', { id: e.id, enc: e.enc }); for (const x of w.foes) if (x.enc === e.enc && x.st === 'stand') set(x, 'move'); }
  const facing = p ? Math.abs(wrap(Math.atan2(p.x - e.x, p.z - e.z) - e.yaw)) < 1.05 : false; if (w.tick > (e.stopW || 0)) { e.stop = f.boss ? Math.min(3, o.stop || 0) : o.stop || 0; e.stopW = w.tick + e.stop + 16; }   // many hands must not hold one enemy still
  if (p && e.st !== 'atk') e.tgt = p.id;
  if (o.heavy && !o.threads && e.th > 0) { const n = e.th; e.th = 0; dmg += R.snapDmg * n; poise += R.snapPoise * n; emit(w, 'taut', { id: e.id, by: p?.id, n }); }   // a heavy blow of anybody breaks the threads, and that hurts
  if (f.guard && e.st === 'move' && facing && e.gp > 0 && !e.pin) {        // his shield is up: light blows wear it, heavy ones break it
    e.gp -= poise * (o.heavy ? 2 : .8); dmg *= o.heavy ? .45 : .12; emit(w, 'clank', { id: e.id, by: p?.id }); if (!o.shot && !o.heavy && p && e.gp > 0 && (e.clk = (e.clk || 0) + 1) >= 3 && w.diff !== 'story' && room(w, e)) { e.clk = 0; e.gp = Math.max(e.gp, 12); begin(w, e, 'bash', p); }   // he answers whoever only knows the light blow
   
    if (e.gp <= 0) { e.gp = f.guard; emit(w, 'shieldbreak', { id: e.id }); set(e, 'stagger'); e.dur = f.stagger + 10; }
  } else {
    if (e.open > 0) dmg *= 1.75; else if (f.boss) { dmg *= e.phase > 2 ? .85 : .7; }
    else if (e.st === 'stagger') dmg *= 1.25;
    const wind = e.st === 'atk' && e.t < MOVES[e.mv].su + e.extra; e.poise -= poise * (wind && o.heavy ? 1.5 : 1); e.poiseW = 200;
    if (e.poise <= 0 && e.st !== 'stagger') { if (f.boss) { if (e.open <= 0) reset(w, e); } else { if (wind) emit(w, 'cut', { id: e.id }); set(e, 'stagger'); e.dur = f.stagger; e.poise = f.poise; } }
    else if (!f.boss && !wind && !o.soft && e.st === 'move' && !f.guard) { set(e, 'flinch'); }
  }
  if (p?.kit && has(p, 'lens')) dmg *= e.st === 'stagger' || e.pin > 0 || e.open > 0 ? LENS.spot : LENS.knock;
  if (o.pin && !f.boss) { e.pin = 170; }
  if (!f.boss && o.push) { e.vx += Math.sin(o.dir) * o.push * 3.4; e.vz += Math.cos(o.dir) * o.push * 3.4; }
  e.hp -= dmg; if (p?.stats) p.stats.dealt += dmg;
  emit(w, 'hit', { id: e.id, by: p?.id, dmg, heavy: o.heavy, shot: o.shot, head: o.head, dir: o.dir, y: o.y, open: e.open > 0 });
  if (e.hp <= 0) { e.hp = 0; if (p?.stats) p.stats.kills++; if (p?.kit && has(p, 'moth') && alive(p)) p.hp = Math.min(p.maxHp, p.hp + 6); worth(w, e); set(e, 'dead'); emit(w, 'kill', { id: e.id, by: p?.id, kind: e.kind }); return; }
  if (f.yields && e.hp < e.maxHp * .28 && mates(w, e).length === 0 && e.st !== 'yield') { worth(w, e); set(e, 'yield'); emit(w, 'yield', { id: e.id }); }
}
/** stop what an enemy is doing */
export function interrupt(w, e, hard, poise) {
  const f = FOES[e.kind]; if (!foeOk(e)) return;
  if (hard) { set(e, 'stagger'); e.dur = Math.round(f.stagger * 1.25); e.poise = f.poise; } else { e.poise -= poise; if (e.poise <= 0 && e.open <= 0) reset(w, e); }
}

export function stepFoe(w, e) {
  if (e.stop > 0) { e.stop--; return; }
  e.t++; const f = FOES[e.kind];
  e.vx *= .86; e.vz *= .86; if (Math.abs(e.vx) + Math.abs(e.vz) > .05 && e.st !== 'dead') moveBy(w, e, e.vx / 60, e.vz / 60);
  if (e.cd > 0) e.cd--; if (e.pin > 0) e.pin--; if (e.thT > 0 && --e.thT === 0) e.th = 0;
  if (e.poiseW > 0) e.poiseW--; else e.poise = Math.min(f.poise, e.poise + .4); if (f.guard && e.st === 'move') e.gp = Math.min(f.guard, e.gp + .1);
  switch (e.st) {
    case 'move': think(w, e, f); break;
    case 'atk': act(w, e, f); break;
    case 'flinch': if (e.t > 11) set(e, 'move'); break;
    case 'stagger': if (e.t >= e.dur) { set(e, 'move'); e.cd = Math.max(e.cd, 24); } break;
    case 'open': e.open--; if (e.open <= 0) { e.open = 0; e.poise = f.poise; set(e, 'move'); e.cd = 30; emit(w, 'close', { id: e.id }); } break;
    case 'leave': { const a = nav(w.mod, e.x, e.z, 0, 112) || [0, 112]; walkTo(w, e, a[0], a[1], f.speed * 1.25); if (e.t > 620) e.st = 'gone'; break; }
  }
}
function walkTo(w, e, x, z, sp) { const dx = x - e.x, dz = z - e.z, d = hyp(dx, dz); if (d < .15) return true; const v = Math.min(sp / 60, d); e.yaw = turnTo(e.yaw, Math.atan2(dx, dz), .1); moveBy(w, e, dx / d * v, dz / d * v); e.mvS = sp; return false; }

function target(w, e) {
  let t = w.players.find(p => p.id === e.tgt && alive(p));
  if (!t || (e.t % 90 === 0)) { let b = 1e9; for (const p of w.players) if (alive(p)) { const d = hyp(p.x - e.x, p.z - e.z) + (p.id === e.tgt ? -2.5 : 0); if (d < b) { b = d; t = p; } } }
  e.tgt = t ? t.id : 0; return t;
}
const busy = (w, e) => w.foes.filter(o => o !== e && o.st === 'atk' && o.t <= MOVES[o.mv].su + o.extra + MOVES[o.mv].ac + (MOVES[o.mv].then ? 7 : 0));   // one that may go on still has its turn
const room = (w, e) => busy(w, e).filter(o => !MOVES[o.mv].ranged).length < Math.ceil(w.players.filter(alive).length * .75) + DIFF[w.diff].tokens;
/** may this one begin an attack now? */
function turnFree(w, e, t, m) {
  const D = DIFF[w.diff], n = w.players.filter(alive).length, b = busy(w, e), far = b.filter(o => MOVES[o.mv].ranged).length, near = b.length - far;
  if (w.tick - w.lastAtk < D.gap / Math.sqrt(n || 1)) return false;
  if (m.ranged) return far < Math.max(1, Math.floor(n / 2)) + D.tokens;
  return near < Math.ceil(n * .75) + D.tokens && b.filter(o => o.tgt === t.id).length < 1 + D.tokens;
}
const recall = (e, k) => { e.last3 = e.last2; e.last2 = e.last; e.last = k; };
/** which attack: by distance, by weight, and seldom the same one twice running */
function choose(w, e, list, d, ok = () => true) {
  const can = []; let sum = 0; for (const k of list) { const m = MOVES[k]; if (d < m.from || d > m.to || (m.stage || 1) > e.phase || !ok(m, k)) continue; const v = (m.w8 || 1) * (e.last === k ? .2 : e.last2 === k ? .5 : e.last3 === k ? .8 : 1) * (m.stage && m.stage === e.phase ? 1.8 : 1) * (m.fake ? DIFF[w.diff].tricks : 1); can.push([k, v]); sum += v; }
  let r = rnd(w) * sum; for (const [k, v] of can) if ((r -= v) <= 0) return k; return null;
}
function think(w, e, f) {
  const t = target(w, e); e.mvS = 0; if (!t) { return; }
  const dx = t.x - e.x, dz = t.z - e.z, d = hyp(dx, dz) - t.r, to = Math.atan2(dx, dz);
  if (t.st === 'drink' && e.cd > 8 && w.diff !== 'story' && d < 7) e.cd = 8;                         // drinking in their faces is an invitation
  if (f.boss) return guardian(w, e, f, t, d, to);
  e.yaw = turnTo(e.yaw, to, .09); const off = Math.abs(wrap(to - e.yaw)), see = sight(e.x, e.z, t.x, t.z);
  if (e.cd <= 0 && off < .5 && see && !e.pin) { const k = choose(w, e, f.moves, d, m => turnFree(w, e, t, m)); if (k) { recall(e, k); begin(w, e, k, t); return; } }
  // where to stand: close in when it is its turn, else keep a ring and spread along it
  const wantIn = !f.ranged && e.cd <= 0 && busy(w, e).length < Math.ceil(w.players.length * .75), ring = wantIn ? (e.far ? 4.2 : 1.5) : f.ring;
  let sx = 0, sz = 0; const ux = dx / (d + t.r || 1), uz = dz / (d + t.r || 1), k = clamp((d - ring) / 1.2, -1, 1);
  sx += ux * k; sz += uz * k;
  if (Math.abs(k) < .8) { sx += uz * e.side * .75; sz -= ux * e.side * .75; if (e.t % 150 === 149 && rnd(w) < .5) e.side *= -1; }
  for (const o of w.foes) if (o !== e && foeOk(o)) { const ox = e.x - o.x, oz = e.z - o.z, l = hyp(ox, oz); if (l < 2.6 && l > .01) { sx += ox / l * (2.6 - l) * .6; sz += oz / l * (2.6 - l) * .6; } }
  if (!see || d > 9) { const n = nav(w.mod, e.x, e.z, t.x, t.z); if (n) { const nx = n[0] - e.x, nz = n[1] - e.z, l = hyp(nx, nz) || 1; if (d > ring) { sx = nx / l; sz = nz / l; } } }
  const l = hyp(sx, sz); if (l < .12 || e.pin) return; const run = d > ring + 2.5 || k < -.5 || wantIn, sp = (run ? f.run : f.speed) * Math.min(1, l);
  if (e.slip > 0) { e.slip--; const x = sx; sx = sz * e.side + sx * .2; sz = -x * e.side + sz * .2; }   // round whatever it was pressed against
  const x0 = e.x, z0 = e.z; e.mvS = sp; moveBy(w, e, sx / l * sp / 60, sz / l * sp / 60);
  if (!see && hyp(e.x - x0, e.z - z0) < sp / 60 * .35) { if ((e.jam = (e.jam || 0) + 1) > 14) { e.jam = 0; e.slip = 50; e.side *= -1; } } else e.jam = 0;
}
/** o.link: it follows another blow, so nothing is added to the warning */
export function begin(w, e, k, t, o = {}) {
  const m = MOVES[k], D = DIFF[w.diff]; e.mv = k; e.hit = []; e.n++; w.lastAtk = w.tick; set(e, 'atk'); e.glint = 0;
  // when the one it goes for is looking the other way, it takes longer
  const seen = Math.abs(wrap(Math.atan2(e.x - t.x, e.z - t.z) - t.yaw)) < 1.75; e.extra = seen || o.link ? 0 : Math.round(m.su * .4);
  if (m.hold && rnd(w) < .4 * D.tricks) { e.extra += Math.round(m.hold * (.45 + rnd(w) * .55)); e.glint = m.su + e.extra - D.glint; }
  if (m.zone) {
    const z = m.zone, at = m.su + e.extra, q = { at, dmg: m.dmg, w8: m.w, root: z.root, team: 'e', src: e.id }, ahead = 14 / 60;
    if (z.kind === 'lane') for (const a of z.fan || [0]) addZone(w, { kind: 'lane', x: e.x, z: e.z, yaw: Math.atan2(t.x - e.x, t.z - e.z) + a, len: z.len, w: z.w, stone: z.stone, ...q });
    else if (z.kind === 'circle') { if (z.at === 'self') addZone(w, { kind: 'circle', x: e.x, z: e.z, r: z.r, ...q }); else { addZone(w, { kind: 'circle', x: t.x + t.vx * ahead, z: t.z + t.vz * ahead, r: z.r, ...q }); for (const p of w.players) if (p !== t && alive(p)) addZone(w, { kind: 'circle', x: p.x, z: p.z, r: z.r * .8, ...q }); } }
    else if (z.kind === 'wave') { addZone(w, { kind: 'wave', x: e.x, z: e.z, r: z.r, v: z.v, ...q }); if (e.phase > 2) addZone(w, { kind: 'wave', x: e.x, z: e.z, r: z.r, v: z.v, ...q, at: at + 44 }); }
    else { const a = Math.floor(rnd(w) * 2), on = [a, a + 2, a + 4], yaw = rnd(w) * 1; addZone(w, { kind: 'sectors', x: e.hx, z: e.hz, r: 15.5, yaw, on, ...q }); if (e.phase > 2) addZone(w, { kind: 'sectors', x: e.hx, z: e.hz, r: 15.5, yaw, on: [1 - a, 3 - a, 5 - a], ...q, at: at + z.again }); }
  }
  emit(w, 'tell', { id: e.id, mv: k, tgt: t.id, extra: e.extra });
}
function act(w, e, f) {
  const m = MOVES[e.mv], su = m.su + e.extra, end = su + m.ac, t = w.players.find(p => p.id === e.tgt);
  if (e.glint && e.t === e.glint) emit(w, 'glint', { id: e.id });
  if (m.drops) { const q = m.drops, i = (e.t - q.from) / q.every, up = w.players.filter(alive); if (up.length && i >= 0 && i < q.n + up.length - 1 && i % 1 === 0) { const p = up[(i + e.n) % up.length]; addZone(w, { kind: 'circle', x: p.x + p.vx * .2, z: p.z + p.vz * .2, r: q.r, at: q.at, dmg: m.dmg, w8: m.w, team: 'e', src: e.id }); } }
  if (m.fake && e.t >= m.su) { const k = m.then.find(([, c]) => rnd(w) < c)?.[0]; if (k && t && alive(t)) begin(w, e, k, t, { link: true }); else set(e, 'move'); return; }
  if (e.t < su - m.lock && t && m.step && !e.pin) {   // it comes along while it winds up, faster when it is holding the blow back
    const dx = t.x - e.x, dz = t.z - e.z, d = hyp(dx, dz), v = m.step * (e.glint ? 1.9 : 1) / 60; if (d > e.r + t.r + .75) moveBy(w, e, dx / d * v, dz / d * v);
  }
  if (e.t <= su) { if (t && e.t < su - m.lock) e.yaw = turnTo(e.yaw, Math.atan2(t.x - e.x, t.z - e.z), m.turn); if (e.kind === 'hound' && e.mv === 'pounce' && e.t < su * .5) moveBy(w, e, -Math.sin(e.yaw) * .008, -Math.cos(e.yaw) * .008); return; }
  if (e.t <= end) {
    if (m.lunge) { const l = m.lunge / m.ac; let v = l; if (t && !m.contact) { const d = hyp(t.x - e.x, t.z - e.z); if (d < e.r + t.r + .3) v = 0; } moveBy(w, e, Math.sin(e.yaw) * v, Math.cos(e.yaw) * v); }
    if (m.shot && e.t === su + 1 && t) {
      const y = 1.45, d = hyp(t.x - e.x, t.z - e.z), v = m.shot / 60;
      for (const a of m.spread || [0]) { const s = Math.sin(e.yaw + a), c = Math.cos(e.yaw + a); w.shots.push({ id: w.nid++, kind: 'bolt', team: 'e', src: e.id, x: e.x + s * .6, y: y + .2, z: e.z + c * .6, vx: s * v, vy: (1.1 - y) / Math.max(4, d) * v + .0004 * d / v, vz: c * v, dmg: m.dmg, guard: m.guard, life: 90 }); } emit(w, 'loose', { id: e.id, power: 1 });
    }
    if (m.reach) for (const p of w.players) if (alive(p) && e.st === 'atk' && !e.hit.includes(p.id) && inArc(e, p, m)) { e.hit.push(p.id); const r = hurtPlayer(w, e, p, m, e.yaw); if (r === 'hit') e.stop = 4; if (r === 'parry') return; }
    if (e.t === su + 1) emit(w, 'strike', { id: e.id, mv: e.mv });
    return;
  }
  if (m.then && e.t === end + 6 && t && alive(t)) for (const [k, c] of m.then) {
    const q = MOVES[k]; if ((q.stage || 1) > e.phase || rnd(w) >= c * DIFF[w.diff].tricks * (f.boss ? .7 + e.phase * .3 : 1) || (q.reach && !q.contact && hyp(t.x - e.x, t.z - e.z) > q.reach + (q.lunge || 0) + 1.2)) continue;
    begin(w, e, k, t, { link: true }); return;
  }
  if (m.hop && e.t === end + 3) { const a = e.yaw + Math.PI + (rnd(w) - .5) * 1.7; e.vx += Math.sin(a) * m.hop; e.vz += Math.cos(a) * m.hop; }
  if (e.t >= end + m.rc / (f.boss ? 1 + (e.phase - 1) * .15 : 1)) { set(e, 'move'); e.cd = Math.round(m.cool * (.7 + rnd(w) * .7) * DIFF[w.diff].wait / (f.boss ? (.85 + e.phase * .2) * (1 + (w.players.filter(alive).length - 1) * .22) : 1)); e.far = e.kind === 'hound' && rnd(w) < .55; if (f.boss) again(w, e); }
}
/** a boss with several people round it does not stay with one of them */
function again(w, e) { const up = w.players.filter(alive); if (up.length > 1 && rnd(w) < .6) e.tgt = up[Math.floor(rnd(w) * up.length)].id; }

// The First Guardian. Three stages. The watch: blows, and strings of blows. The floor: the ground turns against you. The heart: all of it, faster, with its
// core half open. After some blows it has to kneel and set itself right, and the core stands open; breaking its stance opens it sooner.
// Between two stages it falters for a moment, then gets up with a wave through the floor.
export const STAGES = [0, .67, .34];
const COUNT = [0, 6, 7, 9], OPEN = [0, 210, 190, 180];
function reset(w, e, n = OPEN[e.phase]) { e.open = n; e.count = 0; set(e, 'open'); emit(w, 'open', { id: e.id }); }
function guardian(w, e, f, t, d, to) {
  const ph = e.hp < e.maxHp * STAGES[2] ? 3 : e.hp < e.maxHp * STAGES[1] ? 2 : 1;
  if (ph > e.phase) { e.phase = ph; e.wake = 1; emit(w, 'phase', { id: e.id, n: ph }); reset(w, e, 80); return; }
  const go = f.speed * [1, 1, 1.25, 1.6][e.phase]; e.yaw = turnTo(e.yaw, to, .03 + e.phase * .008);
  if (e.wake) { e.wake = 0; recall(e, 'wake'); begin(w, e, 'wake', t, { link: true }); return; }
  if (e.cd <= 0) {
    if (e.count >= COUNT[e.phase]) { reset(w, e); return; }
    const off = Math.abs(wrap(to - e.yaw)), k = choose(w, e, f.moves, d, m => !(m.reach && m.arc < 300 && off > .8)); if (k) { recall(e, k); e.count++; begin(w, e, k, t); return; }
  }
  if (d > 3.2) { e.mvS = go; moveBy(w, e, Math.sin(to) * go / 60, Math.cos(to) * go / 60); }
}
