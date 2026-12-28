// The story as a book one can only read. In the finished game one sees where one is and what comes of something; here it has to be said. This puts the words for that round every scene.
// { scene: [lead, ask, hints, after] }, in pages/: lead is where one is and how one got there, ask is what is going on and what there is to decide, hints say what each choice would mean,
// and after is what comes of it, by choice: '1' whatever happens, '1+' if it was managed, '1-' if not. lead and ask can be functions of (t, cast); lead can be { walk, home } for scenes that can come in both.
import festival from './pages/festival.js'; import road from './pages/road.js'; import forest from './pages/forest.js'; import city from './pages/city.js'; import peak from './pages/peak.js'; import tide from './pages/tide.js'; import ash from './pages/ash.js';
import middle from './pages/middle.js'; import siege from './pages/siege.js'; import hollow from './pages/hollow.js'; import between from './pages/between.js'; import hearts from './pages/hearts.js';
import { LANDS, PIECES } from './cast.js';
export const PAGES = Object.assign({}, festival, road, forest, city, peak, tide, ash, middle, siege, hollow, between, hearts);
const val = (x, ...a) => typeof x === 'function' ? x(...a) : x;
/** what is put in front of scenes that can come anywhere: how one got here from the page before. was: the slot of the scene before this one */
const LINK = {
  back: ['You’re back at the refuge.', 'So you’re home again, at the refuge.', 'You’ve been back at the refuge since yesterday.'],
  later: ['It’s a day or two later, and you’re still at the refuge.', 'It’s the next day, at the refuge.', 'A few days go by at the refuge.'],
  road: ['It’s an hour or two later, and you’re on your way to the next place.', 'You’ve left that behind you, and you’re walking again.', 'You’re on your way again, the next day.'],
};
/** where one is walking, in chapters in which that is not plain */
const WALK = {
  city: ['There are too many guards about just now. So you’ve gone out by a side gate for a few hours, and you’re walking about in the country until they’ve gone.', 'You’ve left the city again until it’s quieter, and you’re out on the road.'],
  peak: ['You can’t do anything up on the mountain for the moment, so you’ve gone down into the valley for some wood and some food.', 'You’re on the path in the valley, below Frostpeak. It’s green down here.'],
  tide: ['You’ve gone inland for a few hours, behind Blackwater, to find some water that isn’t salty.', 'You’re walking back towards Blackwater, over the hills.'],
  ash: ['You’ve gone a few miles back from the front, to where things still grow, to fetch some water.', 'You’re walking behind the lines, a long way from the trenches. It’s almost quiet.'],
  column: ['The wagons have stopped to mend a wheel. You four have walked on ahead a bit.'], ashroad: ['The wounded are hidden in a barn, asleep. You four have gone out to look for something to eat.'],
};
/** on the way there, and on the way back */
const THERE = [x => `You’re on your way to ${x}. It’s still a good way off.`, x => `You’ve been walking since early this morning. You’re on your way to ${x}.`], BACK = [x => `You’re on your way home from ${x}.`, x => `You’ve left ${x} behind you, and you’re walking back to the refuge.`];
const AWAY = ['after', 'decide', 'climax'];
const link = (t, s, where, was) => { const to = t.piece === 'forest' ? 'the deep wood' : t.piece === 'road' ? 'the north road' : LANDS[PIECES[t.piece]?.land]; if (where === 'road' && ['arrive', 'home'].includes(t.q[0])) { const l = t.q[0] === 'home' ? BACK : THERE; return l[(t.n + s.id.length) % l.length](to); } if (where === 'home' && t.homing) { t.homing = false; was = 'after'; } if (where === 'walk') return ['road', 'cost'].includes(t.piece) ? '' : `You’re on your way to ${t.piece === 'forest' ? 'the deep wood' : LANDS[PIECES[t.piece].land]}.`; const k = where === 'home' ? (AWAY.includes(was) ? 'back' : 'later') : where === 'road' ? 'road' : '', l = k === 'road' && WALK[t.piece] || LINK[k]; return l ? l[(t.n + s.id.length) % l.length] : ''; };
/** where a scene without a chapter of its own is played: home, road, or '' if its lead says so itself */
export const placed = s => s.slot === 'talk' ? 'home' : s.slot === 'visit' ? (/^riv\.|^vis\.(tovin|debt)$/.test(s.id) ? 'road' : s.id === 'late.before' ? '' : 'home') : ['calm', 'trouble'].includes(s.slot) ? 'road' : '';
export function lead(t, s, c, where, was) { const p = PAGES[s.id], l = val(p?.[0], t, c), x = l && typeof l === 'object' ? l[where] || l.home : l || ''; return [link(t, s, where === 'walk' ? where : placed(s), was), x].filter(Boolean).join(' '); }
export const ask = (t, s, c) => val(PAGES[s.id]?.[1], t, c) || '';
export const hint = (s, i) => PAGES[s.id]?.[2]?.[i] || '';
/** what comes of choice i. how: '' chosen, '+' managed, '-' not */
export const after = (t, s, c, i, how) => { const a = PAGES[s.id]?.[3] || {}; return val(a[i + how] ?? (how ? '' : a[i]), t, c) || (how ? val(a[i], t, c) : '') || ''; };
