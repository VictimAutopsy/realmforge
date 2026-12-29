// What can be set, in words and numbers. No page and no picture in here: js/main.js shows it, `live` there makes it true. A new setting needs one line in PAGES and its first value in FIRST.
import { DIFF } from '../sim/data.js'; import { DEF, PAD, NAMES, label, padLabel } from './input.js';
export const FIRST = {
  first: false, hints: 1, next: 1, goal: 1, bars: 1, fps: 0,
  quality: 'medium', skin: 'old', sharp: 0, cap: 0, full: true, bright: 1, fov: 62,
  vol: .7, volFx: 1, volWarn: 1, volMus: 1, volAmb: 1, away: 0,
  sensP: 1, padY: 1, aim: .6, invP: false, dead: .16, swap: 0, sprintP: 'once', rumble: 1, prompts: 'auto',
  sensM: 1, invM: false, sprintK: 'hold',
  text: 1, mark: 'orange', shake: 1, flash: 1, block: 'hold'
};
export const MARKS = { orange: 0xff6a2a, blue: 0x3f9dff, violet: 0xc050ff, white: 0xf4f4f4 };
const near = (v, a) => a.reduce((x, y) => Math.abs(y - v) < Math.abs(x - v) ? y : x), pct = v => Math.round(v * 100) + '%', off = v => v ? pct(v) : 'Off', yes = [[0, 'Off'], [1, 'On']], seen = [[1, 'Shown'], [0, 'Hidden']], turned = [[false, 'Normal'], [true, 'Turned round']], how = [['hold', 'Hold'], ['once', 'Press once']];
const bind = (dev, a, d) => ({ k: dev + ':' + a, n: NAMES[a], d, bind: dev });
export const PAGES = [
  { id: 'game', n: 'Game', rows: [
    { k: 'diff', n: 'How hard it is', d: 'Can be changed on the road too. Blows change at once, enemies already standing there keep their strength.', o: Object.entries(DIFF).map(([k, d]) => [k, d.name]) },
    { k: 'first', n: 'How you see', d: 'Over the shoulder, or through your own eyes. One button changes it while you play.', o: [[false, 'Over the shoulder'], [true, 'First person']] },
    { k: 'next', n: 'When the one you watch falls', d: 'With lock on: look to the next enemy by itself, or let go.', o: [[1, 'Look to the next'], [0, 'Let go']] },
    { k: 'hints', n: 'Hints', d: 'Short lines that explain what an enemy does, the first time in each adventure.', o: seen },
    { k: 'goal', n: 'Goal and compass', d: 'Hidden, you find the way by the road and by what people say.', o: seen },
    { k: 'bars', n: 'Strength of enemies', d: 'The small bars over their heads. The guardian keeps its own.', o: seen },
    { k: 'fps', n: 'Frames a second', d: 'A small line at the foot of the screen, with how sharp the picture is.', o: [[0, 'Hidden'], [1, 'Shown']] }] },
  { id: 'picture', n: 'Picture', rows: [
    { k: 'skin', n: 'Skin and eyes (test)', d: 'New skin and new eyes, tried out on Rhea. Put it back and she is as she was.', o: [['old', 'As it was'], ['new', 'New']], slow: true },
    { k: 'quality', n: 'Quality', d: 'Shadows, grass and smooth edges. The forest is grown again for it, which takes a few seconds.', o: [['low', 'Low'], ['medium', 'Medium'], ['high', 'High']], slow: true },
    { k: 'sharp', n: 'Sharpness', d: 'Automatic draws fewer dots when the picture gets slow. Lower is faster and softer.', o: [[0, 'Automatic'], [1, '100%'], [.85, '85%'], [.7, '70%'], [.55, '55%']] },
    { k: 'cap', n: 'Frame limit', d: '30 saves a lot of battery. Without a limit the game goes as fast as the screen.', o: [[0, 'None'], [60, '60'], [30, '30']] },
    { k: 'full', n: 'Full screen', d: 'In Gaming Mode the game always fills the screen.', o: [[true, 'On'], [false, 'Off']] },
    { k: 'bright', n: 'Brightness', d: 'Set it so that you can still make out the trunks at the back of the forest.', r: [.6, 1.6, .05], f: pct },
    { k: 'fov', n: 'How wide you see', d: 'Wider shows more around you and makes everything smaller.', r: [50, 90, 2], f: v => v + '°' }] },
  { id: 'sound', n: 'Sound', rows: [
    { k: 'vol', n: 'Everything', d: 'All sounds together.', r: [0, 1, .05], f: off },
    { k: 'volWarn', n: 'Warnings', d: 'What an enemy sounds like just before it strikes, also from behind you. Louder makes fights easier to read.', r: [0, 2, .1], f: off },
    { k: 'volFx', n: 'Blows and steps', d: 'Weapons, hits, steps and menus.', r: [0, 1, .05], f: off },
    { k: 'volMus', n: 'Music', d: 'The drums in a fight, and the band at the festival.', r: [0, 1, .05], f: off },
    { k: 'volAmb', n: 'Surroundings', d: 'The wind in the trees, and everything one hears in the town.', r: [0, 1, .05], f: off },
    { k: 'away', n: 'When another window is in front', d: 'Whether the game can still be heard.', o: [[0, 'Quiet'], [1, 'Goes on']] }] },
  { id: 'pad', n: 'Controller', rows: [
    { k: 'sensP', n: 'Look speed', d: 'How fast the right stick turns you.', r: [.3, 2.5, .1], f: pct },
    { k: 'padY', n: 'Up and down', d: 'How fast you look up and down, against the look speed.', r: [.4, 1.6, .1], f: pct },
    { k: 'aim', n: 'While aiming the bow', d: 'Look speed while drawing or aiming. Slower is steadier. The mouse uses it too.', r: [.2, 1, .05], f: pct },
    { k: 'invP', n: 'Look up and down', d: 'Turned round: push the stick up to look down.', o: turned },
    { k: 'dead', n: 'Dead zone', d: 'How far a stick moves before it counts. Raise it if you turn or walk by yourself.', r: [.04, .4, .02], f: pct },
    { k: 'swap', n: 'Sticks', d: 'Which one walks and which one looks.', o: [[0, 'Left walks'], [1, 'Right walks']] },
    { k: 'sprintP', n: 'Sprint', d: 'Press once to run until you stop, or hold it.', o: how },
    { k: 'rumble', n: 'Controller shake', d: 'You feel blows, and a sharp one when you turn one aside.', r: [0, 1, .25], f: off },
    { k: 'prompts', n: 'Button names', d: 'What buttons are called on screen.', o: [['auto', 'Automatic'], ['deck', 'Steam Deck'], ['xbox', 'Xbox'], ['ps', 'PlayStation']] },
    { h: 'Buttons' }, ...Object.keys(PAD).map(a => bind('pad', a, a === 'light' || a === 'heavy' ? 'With the bow these two change places: the heavy one draws, the light one kicks.' : 'Choose it, then press the button you want. If it was taken, the two change places.'))] },
  { id: 'keys', n: 'Keys and mouse', rows: [
    { k: 'sensM', n: 'Mouse speed', d: 'How fast the mouse turns you.', r: [.2, 3, .1], f: pct },
    { k: 'invM', n: 'Look up and down', d: 'Turned round: move the mouse up to look down.', o: turned },
    { k: 'sprintK', n: 'Sprint', d: 'Hold the key, or press once to run until you stop.', o: how },
    { h: 'Keys' }, ...Object.keys(DEF).map(a => bind('key', a, 'Choose it, then press the key or mouse button you want. If it was taken, the two change places.'))] },
  { id: 'comfort', n: 'Comfort', rows: [
    { k: 'text', n: 'Size of words', d: 'Everything written, in menus and while you play.', o: [[.88, 'Small'], [1, 'Normal'], [1.18, 'Large'], [1.36, 'Very large']] },
    { k: 'mark', n: 'Colour of warnings', d: 'The marks on the ground where a blow will land. Yours stay yellow.', o: [['orange', 'Orange'], ['blue', 'Blue'], ['violet', 'Violet'], ['white', 'White']] },
    { k: 'block', n: 'Block and aim', d: 'Hold the button, or press once to start and once more to stop.', o: how },
    { k: 'shake', n: 'Camera shake', d: 'When something heavy lands near you.', r: [0, 1, .25], f: off },
    { k: 'flash', n: 'Red edge when hit', d: 'Off keeps a faint one, so you still know.', o: yes }] }];
const ROW = new Map(PAGES.flatMap(p => p.rows.filter(r => r.k).map(r => [r.k, r]))); export const row = k => ROW.get(k);

/** what was kept, whatever version wrote it, made whole and sound */
export function load(o) {
  o = o && typeof o === 'object' ? { ...o } : {}; if (o.sens !== undefined) { o.sensP ??= o.sens; o.sensM ??= o.sens; } if (o.invert !== undefined) { o.invP ??= o.invert; o.invM ??= o.invert; }
  const s = { ...FIRST }; for (const k in FIRST) { const v = o[k], r = ROW.get(k); if (v === undefined || v === null) continue; if (r.o) { const c = r.o.find(q => q[0] === v || String(q[0]) === String(v)) || (typeof FIRST[k] !== 'string' && r.o.find(q => +q[0] === +v)); if (c) s[k] = c[0]; } else if (Number.isFinite(+v)) s[k] = tidy(r, +v); }
  const sound = (def, was, good) => { const m = { ...def }; for (const a in def) if (good(was?.[a])) m[a] = was[a]; return new Set(Object.values(m)).size === Object.keys(m).length ? m : { ...def }; };
  s.keys = sound(DEF, o.keys, v => typeof v === 'string' && !!v); s.pad = sound(PAD, o.pad, v => Number.isInteger(v) && v >= 0 && v < 16 && v !== 9); return s;
}
const tidy = (r, v) => { const [a, b, st] = r.r; return +Math.max(a, Math.min(b, Math.round((v - a) / st) * st + a)).toFixed(3); };
/** one step to the side. Choices go round only when asked (a press), a bar stops at its ends. */
export function moved(r, v, d, round) { if (r.r) return tidy(r, v + d * r.r[2]); const i = r.o.findIndex(q => q[0] === v), n = r.o.length; return r.o[round ? (i + d + n) % n : Math.max(0, Math.min(n - 1, i + d))][0]; }
export const at = (r, x) => tidy(r, r.r[0] + (r.r[1] - r.r[0]) * Math.max(0, Math.min(1, x)));
/** give an action another key or button; whoever had it gets the old one */
export function rebind(map, a, v) { const o = Object.keys(map).find(q => map[q] === v); if (o && o !== a) map[o] = map[a]; map[a] = v; return o && o !== a ? o : null; }
/** a whole page as it was at first */
export function reset(set, id) { for (const r of PAGES.find(p => p.id === id).rows) if (r.k in FIRST) set[r.k] = FIRST[r.k]; if (id === 'keys') set.keys = { ...DEF }; if (id === 'pad') set.pad = { ...PAD }; }
export function shown(r, v, set) {
  if (r.bind) { const a = r.k.split(':')[1]; return `<kbd>${r.bind === 'key' ? label(set.keys[a]).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])) : padLabel(set.pad[a])}</kbd>`; }
  if (r.r) { const [a, b] = r.r; return `<i class="ar${v <= a ? ' no' : ''}" data-d="-1">◀</i><span class="sl"><i style="width:${((v - a) / (b - a) * 100).toFixed(1)}%"></i></span><b>${r.f(v)}</b><i class="ar${v >= b ? ' no' : ''}" data-d="1">▶</i>`; }
  const i = r.o.findIndex(q => q[0] === v); return `<i class="ar${i <= 0 ? ' no' : ''}" data-d="-1">◀</i><span class="ch"><b>${r.o[i]?.[1] ?? ''}</b><span class="dots">${r.o.map((q, j) => `<i class="${i === j ? 'on' : ''}"></i>`).join('')}</span></span><i class="ar${i === r.o.length - 1 ? ' no' : ''}" data-d="1">▶</i>`;
}
