// Every number that decides how a fight feels. Times are in ticks, 60 to a second.
// su = startup (the wind-up you can see), ac = active (it can hit), rc = recovery (you pay for it).
export const TPS = 60;
export const B = { LIGHT: 1, HEAVY: 2, BLOCK: 4, DODGE: 8, SPRINT: 16, SKILL: 32, DRINK: 64, USE: 128, STRAFE: 256 };

export const RULES = {
  buffer: 12,          // a press is remembered this long; a newer press replaces it
  dodgeBuffer: 26,     // a dodge is remembered longer: nobody presses it by accident, and losing one feels like the game's fault
  commit: .55,         // a swing can still be called off by a dodge or a block in this part of its startup
  parryGap: 22,        // block must have been down this long before a new press can parry again
  hurtSafe: 20,        // from the moment you have your feet again after a hit, nothing else can hit you for this long
  bleed: 1800,         // how long a fallen friend can wait
  reviveT: 130, reviveHp: .4,
  stamMax: 100, stamRegen: .5, stamDelay: 34, sprintCost: .17,
  drinkT: 58, drinkHeal: .5, flasks: 3,
  threads: 5, threadT: 540,          // how many of the Threadbinder's threads one enemy can carry, and how long they hold
  snapDmg: 6, snapPoise: 9,          // what each adds when a heavy blow of somebody else breaks them
};

// gap: the least time between two attacks beginning; wait: how long one rests; tricks: how often they hold, feint and go on; glint: how long before a held blow it shows
export const DIFF = {
  story:      { name: 'Story',      dmg: .55, hp: .8,  parry: 15, tokens: 0, gap: 48, wait: 1.35, tricks: .35, glint: 30 },
  adventurer: { name: 'Adventurer', dmg: 1.1, hp: 1,   parry: 11, tokens: 0, gap: 24, wait: 1,    tricks: 1,   glint: 23 },
  veteran:    { name: 'Veteran',    dmg: 1.5, hp: 1.2, parry: 8,  tokens: 1, gap: 14, wait: .75,  tricks: 1.4, glint: 19 },
};

// cd: from this many ticks after the active part, a dodge or block may cut the recovery; cn: the next swing may
export const CLASSES = {
  rift: {
    name: 'Rhea Kestrel', role: 'Riftbreaker', hp: 130, r: .42, h: 1.86, speed: 4.3, sprint: 6.7, guardSpeed: 2.1,
    dodge: { t: 27, i0: 2, i1: 16, dist: 4.1, stam: 22 }, canBlock: true, melee: true, guard: .85, light: 'l1', heavy: 'h', skill: 'rift', skillCd: 540, skillName: 'Riftbreak',
    blurb: 'Heavy blade. Blocks, parries, breaks a stance.',
  },
  way: {
    name: 'Idris Vale', role: 'Wayfarer', hp: 95, r: .38, h: 1.8, speed: 4.7, sprint: 7.1, guardSpeed: 2.6,
    dodge: { t: 24, i0: 2, i1: 15, dist: 4.7, stam: 17 }, canBlock: false, light: 'draw', heavy: 'kick', skill: 'pin', skillCd: 480, skillName: 'Pinning shot',
    blurb: 'Folding bow. Keeps his distance, pins what runs at him.',
  },
  thread: {
    name: 'Lyra Sable', role: 'Threadbinder', hp: 85, r: .36, h: 1.68, speed: 4.5, sprint: 6.9, guardSpeed: 2.7,
    dodge: { t: 24, i0: 2, i1: 15, dist: 4.4, stam: 19 }, canBlock: true, ward: true, guard: .7, light: 'c1', heavy: 'pull', skill: 'knot', skillCd: 600, skillName: 'Binding knot',
    blurb: 'Threads. Ties enemies up, then pulls all of it tight.',
  },
};

export const MOVES = {
  // Riftbreaker
  l1: { su: 13, ac: 5, rc: 19, cd: 5, cn: 6, reach: 2.35, arc: 130, dmg: 17, poise: 16, stam: 11, lunge: 1.0, turn: .16, stop: 5, push: .5, next: 'l2' },
  l2: { su: 12, ac: 5, rc: 20, cd: 5, cn: 7, reach: 2.35, arc: 130, dmg: 18, poise: 16, stam: 11, lunge: .9, turn: .14, stop: 5, push: .5, next: 'l3' },
  l3: { su: 19, ac: 6, rc: 27, cd: 10, cn: 17, reach: 2.6, arc: 100, dmg: 30, poise: 32, stam: 15, lunge: 1.3, turn: .1, stop: 8, push: 1.3, next: 'l1' },
  h:  { su: 25, ac: 6, rc: 30, cd: 12, cn: 20, reach: 2.7, arc: 110, dmg: 38, poise: 48, stam: 22, lunge: 1.2, turn: .1, stop: 9, push: 1.6, heavy: true, charge: 46 },
  hc: { su: 9,  ac: 8, rc: 34, cd: 14, cn: 24, reach: 3.7, arc: 230, dmg: 66, poise: 90, stam: 12, lunge: 1.5, turn: .05, stop: 13, push: 2.6, heavy: true },
  run: { su: 11, ac: 6, rc: 25, cd: 9, cn: 14, reach: 2.6, arc: 100, dmg: 26, poise: 30, stam: 15, lunge: 2.6, turn: .06, stop: 7, push: 1.2, next: 'l2' },
  riposte: { su: 8, ac: 5, rc: 24, cd: 8, cn: 12, reach: 2.7, arc: 80, dmg: 62, poise: 60, stam: 6, lunge: 1.8, turn: .3, stop: 14, push: 1.8, heavy: true, next: 'l1' },
  rift: { su: 24, ac: 4, rc: 32, cd: 16, cn: 24, reach: 2.6, arc: 120, dmg: 34, poise: 60, stam: 0, lunge: 1.4, turn: .08, stop: 10, push: 1.6, heavy: true, wave: true },
  // Wayfarer
  kick: { su: 10, ac: 4, rc: 20, cd: 6, cn: 12, reach: 1.7, arc: 90, dmg: 9, poise: 46, stam: 16, lunge: .7, turn: .2, stop: 7, push: 3.2, heavy: true },
  // Threadbinder. cast: what leaves her hands. A needle finds its way and leaves a thread behind; `pull` tightens every thread there is, `knot` ties a whole group together
  c1: { su: 10, ac: 1, rc: 17, cd: 2, cn: 6, dmg: 7, poise: 5, stam: 6, turn: .3, cast: 'needle', side: -1, next: 'c2' },
  c2: { su: 9, ac: 1, rc: 17, cd: 2, cn: 6, dmg: 7, poise: 5, stam: 6, turn: .3, cast: 'needle', side: 1, next: 'c3' },
  c3: { su: 15, ac: 1, rc: 22, cd: 5, cn: 13, dmg: 11, poise: 14, stam: 9, turn: .25, cast: 'needle', side: 0, next: 'c1', firm: true },
  pull: { su: 17, ac: 1, rc: 27, cd: 8, cn: 14, dmg: 10, poise: 13, stam: 15, turn: .2, cast: 'pull', reach: 20, heavy: true },
  knot: { su: 18, ac: 1, rc: 22, cd: 6, cn: 10, dmg: 10, poise: 24, stam: 0, turn: .25, cast: 'knot', reach: 12, r: 4.2, at: 26, hold: 130, threads: 2, heavy: true },
  // ---- the enemies. then: what may follow at once, [move, chance]; hold: it may wait up to this many ticks at the top of the wind-up, and a
  // glint shows when it lets go; w8: how often it is chosen; step: how fast it follows while winding up; hop: springs away afterwards; stage: from which stage of a boss on.
  // A first blow gives at least .4 s of warning, one that follows another at least .26 s: by then you are watching.
  // Fracture Hound
  bite:   { su: 27, step: 2.2, ac: 4, rc: 28, reach: 1.5, arc: 80, dmg: 12, guard: 12, turn: .09, lock: 8, lunge: 1.0, w: 'light', cool: 56, from: 0, to: 2.0, then: [['snap', .5]], hop: 13 },
  snap:   { su: 17, step: 2.6, ac: 4, rc: 32, reach: 1.6, arc: 100, dmg: 13, guard: 14, turn: .12, lock: 6, lunge: 1.3, w: 'light', cool: 80, hop: 13, link: true },
  rake:   { su: 30, ac: 13, rc: 30, reach: .9, arc: 220, dmg: 14, guard: 16, turn: .1, lock: 8, lunge: 5.0, w: 'light', cool: 80, from: 1.6, to: 4.4, contact: true, then: [['bite', .35]] },
  pounce: { su: 42, ac: 14, rc: 42, reach: 1.0, arc: 160, dmg: 20, guard: 22, turn: .1, lock: 9, lunge: 6.4, w: 'heavy', cool: 110, from: 3.2, to: 6.8, contact: true, hold: 26 },
  feint:  { su: 25, ac: 0, rc: 0, turn: .1, lock: 0, cool: 0, from: 2.4, to: 5.4, fake: true, w8: .6, then: [['rake', .6], ['pounce', 1]] },
  // Crown Enforcer
  mace:  { su: 40, step: 2.0, ac: 5, rc: 40, reach: 2.1, arc: 80, dmg: 26, guard: 30, turn: .06, lock: 12, lunge: .9, w: 'heavy', cool: 70, from: 0, to: 2.6, hold: 24, then: [['back', .45]] },
  back:  { su: 21, step: 2.2, ac: 5, rc: 44, reach: 2.2, arc: 130, dmg: 20, guard: 24, turn: .07, lock: 7, lunge: 1.1, w: 'heavy', cool: 90, link: true },
  bash:  { su: 28, step: 1.8, ac: 5, rc: 30, reach: 1.7, arc: 100, dmg: 11, guard: 24, turn: .08, lock: 8, lunge: 1.1, w: 'light', cool: 60, from: 0, to: 2.2, then: [['mace', .35], ['back', .5]] },
  ram:   { su: 38, ac: 24, rc: 44, reach: .9, arc: 120, dmg: 19, guard: 36, turn: .08, lock: 9, lunge: 7.2, w: 'heavy', cool: 110, from: 3.4, to: 8, contact: true, then: [['back', .3]] },
  // Crown Marksman
  bolt: { su: 66, ac: 1, rc: 74, dmg: 21, guard: 18, turn: .1, lock: 14, w: 'light', cool: 50, from: 4.5, to: 24, shot: 33, ranged: true, then: [['quick', .5]] },
  quick:{ su: 24, ac: 1, rc: 80, dmg: 15, guard: 14, turn: .12, lock: 9, w: 'light', cool: 70, shot: 33, ranged: true, link: true },
  fan:  { su: 74, ac: 1, rc: 90, dmg: 15, guard: 14, turn: .08, lock: 20, w: 'light', cool: 70, from: 4, to: 14, shot: 25, spread: [-.24, 0, .24], ranged: true, w8: .7 },
  butt: { su: 26, step: 1.2, ac: 4, rc: 28, reach: 1.6, arc: 90, dmg: 8, guard: 10, turn: .08, lock: 8, lunge: .5, w: 'light', cool: 60, from: 0, to: 2, hop: 24 },
  // Rootbound
  limb:  { su: 46, step: 2.8, ac: 8, rc: 44, reach: 2.9, arc: 170, dmg: 24, guard: 34, turn: .05, lock: 14, lunge: .5, w: 'heavy', cool: 80, from: 0, to: 3.2, hold: 22, then: [['limb2', .5]] },
  limb2: { su: 27, step: 1.8, ac: 8, rc: 52, reach: 2.9, arc: 170, dmg: 20, guard: 30, turn: .05, lock: 10, lunge: .8, w: 'heavy', cool: 100, link: true },
  snare: { su: 58, ac: 2, rc: 54, dmg: 9, turn: .07, lock: 58, w: 'light', cool: 150, from: 3, to: 12, zone: { kind: 'lane', len: 11, w: 1.15, root: 66 }, ranged: true },
  thicket: { su: 72, ac: 2, rc: 62, dmg: 14, turn: .06, lock: 72, w: 'light', cool: 170, from: 3.4, to: 11, zone: { kind: 'lane', len: 11, w: .95, fan: [-.55, 0, .55], root: 50 }, ranged: true, w8: .6 },
  burst: { su: 46, ac: 2, rc: 52, dmg: 18, turn: 0, lock: 46, w: 'heavy', cool: 110, from: 0, to: 2.6, zone: { kind: 'circle', r: 3.7, at: 'self' }, w8: .7 },
  // The First Guardian. The watch (1): blows and strings. The floor (2): the ground itself. The heart (3): everything, faster, and its core half open.
  sweep:  { su: 52, step: 1.2, ac: 10, rc: 44, reach: 5.4, arc: 210, dmg: 28, guard: 40, turn: .03, lock: 16, lunge: 1.4, w: 'heavy', cool: 40, from: 0, to: 5.6, hard: true, hold: 26, then: [['sweep2', .5]] },
  sweep2: { su: 29, step: 1.5, ac: 10, rc: 50, reach: 5.4, arc: 210, dmg: 24, guard: 36, turn: .035, lock: 12, lunge: 1.6, w: 'heavy', cool: 46, hard: true, link: true, then: [['slam', .5]] },
  slam:   { su: 41, ac: 3, rc: 54, dmg: 30, turn: .035, lock: 38, w: 'heavy', cool: 50, hard: true, link: true, zone: { kind: 'circle', r: 2.8, at: 'target' }, stage: 2 },
  hammer: { su: 60, ac: 3, rc: 50, dmg: 34, turn: .035, lock: 60, w: 'heavy', cool: 44, from: 2.2, to: 16, hard: true, zone: { kind: 'circle', r: 3.1, at: 'target' } },
  stomp:  { su: 42, ac: 3, rc: 44, dmg: 22, turn: 0, lock: 42, w: 'heavy', cool: 40, from: 0, to: 2.4, hard: true, zone: { kind: 'circle', r: 4.5, at: 'self' }, then: [['sweep2', .4]] },
  drive:  { su: 54, ac: 3, rc: 50, dmg: 30, turn: 0, lock: 54, w: 'heavy', cool: 44, from: 3.5, to: 18, hard: true, zone: { kind: 'lane', len: 17, w: 1.5, stone: true } },
  wake:   { su: 58, ac: 3, rc: 70, dmg: 24, turn: 0, lock: 58, w: 'heavy', cool: 50, from: 0, to: 30, hard: true, stage: 2, zone: { kind: 'wave', r: 17, v: .14 } },
  sector: { su: 92, ac: 3, rc: 66, dmg: 30, turn: 0, lock: 92, w: 'heavy', cool: 60, from: 0, to: 40, hard: true, stage: 2, zone: { kind: 'sectors', again: 58 } },
  spin:   { su: 48, step: 1.6, ac: 20, rc: 56, reach: 5.8, arc: 360, dmg: 26, guard: 44, turn: .02, lock: 14, lunge: 3.6, w: 'heavy', cool: 40, from: 0, to: 6.4, hard: true, stage: 3 },
  rain:   { su: 146, ac: 2, rc: 58, dmg: 26, turn: .02, lock: 40, w: 'heavy', cool: 60, from: 0, to: 40, hard: true, stage: 3, drops: { n: 6, from: 12, every: 17, at: 46, r: 2.5 }, w8: .8 },
};

export const FOES = {
  hound:    { name: 'Fracture Hound', hp: 88, r: .5, h: 1.05, poise: 26, speed: 3.3, run: 6.2, ring: 4.8, moves: ['pounce', 'bite', 'rake', 'feint'], stagger: 46 },
  enforcer: { name: 'Crown Enforcer', hp: 175, r: .48, h: 1.92, poise: 52, speed: 2.1, run: 3.5, ring: 3.6, moves: ['mace', 'bash', 'ram'], stagger: 70, guard: 62, yields: true },
  marksman: { name: 'Crown Marksman', hp: 90, r: .4, h: 1.8, poise: 24, speed: 2.5, run: 3.9, ring: 11, moves: ['bolt', 'fan', 'butt'], stagger: 56, yields: true, ranged: true },
  rootbound:{ name: 'Rootbound', hp: 250, r: .68, h: 2.15, poise: 70, speed: 1.6, run: 2.3, ring: 4.4, moves: ['snare', 'thicket', 'limb', 'burst'], stagger: 78 },
  guardian: { name: 'The First Guardian', hp: 2500, r: 1.35, h: 5.2, poise: 420, speed: 1.6, run: 2.6, ring: 3.5, moves: ['sweep', 'stomp', 'hammer', 'drive', 'wake', 'sector', 'spin', 'rain'], stagger: 210, boss: true },
};
