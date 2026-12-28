// The companion's mind. It only gets to press the same buttons as a person, so whatever works for it works for a player on the other
// end of a line. It is also what plays the game in the tests, on purpose not very well (skill 0 to 1).
import { B, CLASSES, MOVES, FOES } from './data.js';
import { hyp, wrap, nav, sight, standY, clamp, RIVER, areaD } from './geo.js';
import { rnd, alive, inZone, foeOk } from './sim.js';
import { goal } from './story.js'; import { moveOf, drawOf } from './kit.js';
/** pressed against something: go along it for a while, and the other way next time */
function slide(w, p, o, a) { if (a.slip > 0) { a.slip--; const x = o.mx; o.mx = o.mz * a.sd + o.mx * .2; o.mz = -x * a.sd + o.mz * .2; } else if (a.jam > 18 && Math.abs(o.mx) + Math.abs(o.mz) > .3) { a.slip = 50; a.sd = -(a.sd || 1); a.jam = 0; } }

export function botInput(w, p) {
  const o = { mx: 0, mz: 0, yaw: p.yaw, pitch: 0, b: 0 }, a = p.ai || (p.ai = { dec: '', act: '', hold: 0, tap: 0, way: null, wt: 0, side: 1 }), skill = p.bot.skill ?? .6;
  if (!alive(p)) return o;
  const lead = p.bot.lead ? null : w.players.find(q => !q.bot && alive(q)) || w.players.find(q => q !== p && alive(q) && q.bot?.lead) || w.players.find(q => alive(q) && q !== p);
  const go = (x, z, near = .4, run) => { const d = hyp(x - p.x, z - p.z); if (d < near) return true; if (!a.way || --a.wt <= 0 || hyp(a.way[0] - p.x, a.way[1] - p.z) < .7) { a.way = nav(w.mod, p.x, p.z, x, z) || [x, z]; a.wt = 25; } const dx = a.way[0] - p.x, dz = a.way[1] - p.z, l = hyp(dx, dz) || 1; o.mx = dx / l; o.mz = dz / l; a.push = true; slide(w, p, o, a); if (run && p.stam > 30) o.b |= B.SPRINT; return false; };
  if (!a.push || p.st !== 'free' || a.px === undefined || hyp(a.px - p.x, a.pz - p.z) > .012) a.jam = 0; else a.jam = (a.jam || 0) + 1; a.push = false; a.px = p.x; a.pz = p.z;
  const tap = bit => { if (!(p.prev & bit)) o.b |= bit; };
  const foes = w.foes.filter(e => foeOk(e) && e.st !== 'idle' && e.st !== 'stand'), near = foes.map(e => [hyp(e.x - p.x, e.z - p.z), e]).sort((x, y) => x[0] - y[0]);

  const near0 = near;
  // 1. what is about to land on me?
  let threat = null, tt = 99;
  for (const [d, e] of near) if (e.st === 'atk') { const m = MOVES[e.mv], left = m.su + e.extra - e.t; if (left < -m.ac || m.zone || m.fake || m.drops || m.shot && e.tgt !== p.id) continue; const reach = m.shot ? 99 : m.reach + (m.lunge || 0) + p.r + .3, off = Math.abs(wrap(Math.atan2(p.x - e.x, p.z - e.z) - e.yaw)); const fly = m.shot ? d / (m.shot / 60) : m.contact ? clamp((d - 1.2) / (m.lunge / m.ac), 0, m.ac) : 0; if (d < reach && off < (m.arc || 20) * Math.PI / 360 + .3 && left + fly < tt) { tt = left + fly; threat = { k: e.id + ':' + e.n, e, m }; } }
  for (const z of w.zones) if (z.kind === 'wave' && !(z.hits || []).includes(p.id)) { const d = hyp(p.x - z.x, p.z - z.z), left = Math.max(0, z.at - z.t) + (d - 1.6 - Math.max(0, z.t - z.at) * z.v) / z.v; if (left > -4 && left < 26 && left < tt) { tt = left; threat = { k: 'z' + z.id, zone: z }; } }
  for (const z of w.zones) if (z.team === 'e' && z.kind !== 'wave' && z.t < z.at && inZone(z, { x: p.x, z: p.z, r: p.r + .5 })) { const left = z.at - z.t; if (left < tt + 40) { tt = left; threat = { k: 'z' + z.id, zone: z }; } }
  if (threat) {
    if (a.dec !== threat.k) { a.dec = threat.k; const c = CLASSES[p.cls], r = rnd(w); a.act = r > skill + .12 ? 'miss' : threat.zone ? 'leave' : c.canBlock && threat.m.w && r < (p.bot.parry ?? (threat.m.hard ? 0 : skill * .3)) ? 'parry' : c.canBlock && r < skill * .6 ? 'block' : 'dodge'; a.at = 4 + Math.floor(rnd(w) * 4); }
    if (threat.zone && threat.zone.kind === 'wave' && a.act === 'leave') { const z = threat.zone, l = hyp(p.x - z.x, p.z - z.z) || 1; o.mx = (z.x - p.x) / l; o.mz = (z.z - p.z) / l; if (tt < 14) tap(B.DODGE); else if (l < 4) o.mx = o.mz = 0; return o; }
    if (threat.zone && a.act === 'leave') {   // look round, and go where none of the marks will be
      const near = w.zones.filter(z => z.team === 'e' && z.kind !== 'wave' && z.t < z.at), v = (p.stam > 10 ? CLASSES[p.cls].sprint : CLASSES[p.cls].speed) / 60; let bs = 1e9;
      for (let i = 0; i < 16; i++) { const an = i * Math.PI / 8, sx = Math.sin(an), sz = Math.cos(an); let c = 0; for (const z of near) { const n = Math.min(6, v * Math.max(4, z.at - z.t)); if (inZone(z, { x: p.x + sx * n, z: p.z + sz * n, r: p.r + .4 })) c += 10 + 200 / (z.at - z.t + 4); } if (areaD(p.x + sx * 2.5, p.z + sz * 2.5) > 0) c += 30; for (const [d, e] of near0) if (d < 6 && hyp(p.x + sx * 2 - e.x, p.z + sz * 2 - e.z) < e.r + .6) c += 8; c += Math.abs(wrap(an - (a.an ?? an))) * 1.2; if (c < bs) { bs = c; a.go2 = an; } }
      a.an = a.go2; o.mx = Math.sin(a.an); o.mz = Math.cos(a.an); if (p.stam > 10) o.b |= B.SPRINT; if (tt < 14 && tt > 2 && p.st !== 'dodge' && inZone(threat.zone, { x: p.x + o.mx * v * tt, z: p.z + o.mz * v * tt, r: p.r + .2 })) tap(B.DODGE); return o; }
    if (threat.e) {
      const e = threat.e; o.yaw = Math.atan2(e.x - p.x, e.z - p.z); o.lock = e.id;
      if (a.act === 'dodge' && tt < 40) { if (tt <= a.at) { const s = a.side; o.mx = -Math.sin(o.yaw) * .5 + Math.cos(o.yaw) * s; o.mz = -Math.cos(o.yaw) * .5 - Math.sin(o.yaw) * s; tap(B.DODGE); a.side = -a.side || 1; return o; } if (tt < 24) return o; }
      if (a.act === 'block' && tt < 24) { o.b |= B.BLOCK; return o; }
      if (a.act === 'parry' && tt < 26) { if (tt <= 6) o.b |= B.BLOCK; return o; }
    }
  }
  // 2. a friend on the ground
  const low = w.players.find(q => q.st === 'down'), hot = near[0] && near[0][0] < 4 && near[0][1].st !== 'stagger';
  if (low && (!hot || low.bleed < 900 || p.st === 'use')) { if (go(low.x, low.z, 1.5, true)) { o.b |= B.USE; } return o; }
  // 3. drink
  if (p.hp < p.maxHp * .42 && p.flasks > 0) { if (!near[0] || near[0][0] > 3.6) { tap(B.DRINK); return o; } if (p.hp < p.maxHp * .3) { const e = near[0][1]; o.mx = (p.x - e.x) / near[0][0]; o.mz = (p.z - e.z) / near[0][0]; if (near[0][0] < 3) return o; o.b |= B.SPRINT; if (near[0][0] > 3.2) tap(B.DRINK); return o; } }
  // 4. fight
  const c = CLASSES[p.cls], home = lead || p, tgt = near.filter(([d, e]) => d < 26 && hyp(e.x - home.x, e.z - home.z) < 24 && !(e.z < RIVER.z0) === !(p.z < RIVER.z0)).sort((x, y) => (x[0] - (x[1].st === 'stagger' || x[1].open ? 3 : 0)) - (y[0] - (y[1].st === 'stagger' || y[1].open ? 3 : 0)))[0];
  if (tgt) {
    const [d, e] = tgt, to = Math.atan2(e.x - p.x, e.z - p.z), f = FOES[e.kind]; o.yaw = to; o.lock = e.id;
    if (w.run && f.boss && e.open > 0 && goal(w).still && p.bot.still && e.phase === 3) { if (go(e.x, e.z, e.r + 1.4)) o.b |= B.USE; return o; }
    if (c.melee) {
      const gap = d - e.r; if (gap > 2.1) { go(e.x, e.z, e.r + 1.8, gap > 6); if (gap > 2.4) return o; }
      if (p.stam < 26 && !e.open) { o.mx = -Math.sin(to); o.mz = -Math.cos(to); a.rest = 1; return o; } if (a.rest && p.stam < 60 && !e.open) { o.mx = Math.cos(to) * a.side * .7; o.mz = -Math.sin(to) * a.side * .7; return o; } a.rest = 0;
      if (p.st === 'charge') { if (p.chargeT < moveOf(p, 'h').charge + 1 && (e.st === 'stagger' || e.open)) o.b |= B.HEAVY; return o; }
      if (p.cd <= 0 && (f.boss || foes.length > 1 || f.guard)) { tap(B.SKILL); return o; }
      if ((f.guard && e.st === 'move') || ((e.st === 'stagger' || e.open) && e.dur - e.t > 50 && rnd(w) < .5)) { if (p.st !== 'atk') tap(B.HEAVY); return o; }
      if (p.st !== 'atk' || p.t > moveOf(p, p.mv).su + moveOf(p, p.mv).ac) if (w.tick % 5 === 0 || p.st === 'free') tap(B.LIGHT);
      return o;
    }
    // the bow, or threads: keep off, let fly
    const want = f.boss ? 9 : 7.5; if (d < 4) { o.mx = -Math.sin(to) + Math.cos(to) * a.side * .4; o.mz = -Math.cos(to) - Math.sin(to) * a.side * .4; } else if (d > want + 4 || !sight(p.x, p.z, e.x, e.z)) { if (go(e.x, e.z, d > want + 4 ? want : 1.6)) { o.mx = Math.cos(to) * a.side; o.mz = -Math.sin(to) * a.side; a.push = true; if (!sight(p.x, p.z, e.x, e.z)) slide(w, p, o, a); } if (!sight(p.x, p.z, e.x, e.z)) return o; } else { o.mx = Math.cos(to) * a.side * .5; o.mz = -Math.sin(to) * a.side * .5; if (w.tick % 200 === 0) a.side = -a.side || 1; }
    if (c.ward) {   // tie them up, and pull when it is worth it
      const y = standY(w.mod, p.x, p.z) + 1.3; o.pitch = Math.atan2(standY(w.mod, e.x, e.z) + e.h * .55 - y, d); if (p.st === 'atk' && p.t < moveOf(p, p.mv).su) return o;
      const th = foes.reduce((n, q) => n + (q.th || 0), 0), group = foes.filter(q => hyp(q.x - e.x, q.z - e.z) < 4).length; if (p.cd <= 0 && d < 11 && (group > 1 || f.boss || d < 5)) { tap(B.SKILL); return o; }
      if (p.stam > 15 && ((e.th || 0) >= 5 || th >= 8 || e.th * 10 >= e.hp || (e.st === 'atk' && e.th >= 3 && !f.boss && rnd(w) < skill * .1))) { tap(B.HEAVY); return o; } if (p.stam < 22 && !a.rest) a.rest = 1; if (a.rest && p.stam > 60) a.rest = 0; if (!a.rest && w.tick % 6 === 0) tap(B.LIGHT); return o; }
    if (d < 2.1 && p.stam > 20 && p.st !== 'draw') { tap(B.HEAVY); return o; }
    const y0 = standY(w.mod, p.x, p.z) + 1.5, y1 = standY(w.mod, e.x, e.z) + e.h * (f.boss ? .45 : .62), v = 52 / 60, n = d / v; o.pitch = Math.atan2(y1 - y0 + .00105 * n * n, d); o.yaw = Math.atan2(e.x + (e.mvS ? 0 : 0) - p.x, e.z - p.z) + (rnd(w) - .5) * (1 - skill) * .06;
    if (p.cd <= 0 && d < 12 && e.st !== 'dead') { tap(B.SKILL); return o; }
    if (p.st === 'draw') { if (p.draw < drawOf(p)) o.b |= B.LIGHT; } else if (p.stam > 22) tap(B.LIGHT);
    return o;
  }
  // 5. the road
  if (!lead) { const g = goal(w); if (w.talk) { if (w.tick % 60 === 0 && w.talk.rps) o.choice = 1 + (Math.floor(w.tick / 60) * (p.id + 1) + p.id) % 3; else if (w.tick % 60 === 0) { o.choice = p.bot.pick ? p.bot.pick(w) : 1; if (w.talk.o[o.choice - 1]?.[2] === false) o.choice = 3; } return o; } if (g && go(g.x, g.z, g.near || 1.2, true) && g.use) { if (p.st !== 'usedone') o.b |= B.USE; } return o; }
  const d = hyp(lead.x - p.x, lead.z - p.z), i = w.players.indexOf(p); if (d > 3.2 + i * .7 || a.go) { a.go = d > 2.2 + i * .5; go(lead.x, lead.z, 1.8 + i * .4, d > 5.5); }
  return o;
}
