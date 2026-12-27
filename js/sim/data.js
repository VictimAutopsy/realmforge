// Every number that decides how a fight feels. Times are in ticks, 60 to a second.
// su = startup (the wind-up you can see), ac = active (it can hit), rc = recovery (you pay for it).
export const TPS = 60;
export const B = { LIGHT: 1, HEAVY: 2, BLOCK: 4, DODGE: 8, SPRINT: 16, SKILL: 32, DRINK: 64, USE: 128, STRAFE: 256 };

export const RULES = {
  buffer: 12,          // a press is remembered this long; a newer press replaces it
  dodgeBuffer: 26,     // a dodge is remembered longer: nobody presses it by accident, and losing one feels like the game's fault
  commit: .55,         // a swing can still be called off by a dodge or a block in this part of its startup
  parryGap: 22,        // block must have been down this long before a new press can parry again
  hurtSafe: 24,        // after being hit nothing else can hit you for this long
  bleed: 1800,         // how long a fallen friend can wait
  reviveT: 130, reviveHp: .4,
  stamMax: 100, stamRegen: .5, stamDelay: 34, sprintCost: .17,
  drinkT: 58, drinkHeal: .5, flasks: 3,
};

export const DIFF = {
  story:      { name: 'Story',      dmg: .55, hp: .8,  parry: 15, tokens: 0, gap: 50 },
  adventurer: { name: 'Adventurer', dmg: 1,   hp: 1,   parry: 11, tokens: 0, gap: 32 },
  veteran:    { name: 'Veteran',    dmg: 1.4, hp: 1.2, parry: 8,  tokens: 1, gap: 18 },
};

// cd: from this many ticks after the active part, a dodge or block may cut the recovery; cn: the next swing may
export const CLASSES = {
  rift: {
    name: 'Rhea Kestrel', role: 'Riftbreaker', hp: 130, r: .42, h: 1.86, speed: 4.3, sprint: 6.7, guardSpeed: 2.1,
    dodge: { t: 27, i0: 2, i1: 16, dist: 4.1, stam: 22 }, canBlock: true, guard: .85, light: 'l1', heavy: 'h', skill: 'rift', skillCd: 540,
    blurb: 'Heavy blade. Blocks, parries, breaks a stance.',
  },
  way: {
    name: 'Idris Vale', role: 'Wayfarer', hp: 95, r: .38, h: 1.8, speed: 4.7, sprint: 7.1, guardSpeed: 2.6,
    dodge: { t: 24, i0: 2, i1: 15, dist: 4.7, stam: 17 }, canBlock: false, light: 'draw', heavy: 'kick', skill: 'pin', skillCd: 480,
    blurb: 'Folding bow. Keeps his distance, pins what runs at him.',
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
  // Fracture Hound
  bite:   { su: 27, ac: 4, rc: 32, reach: 1.5, arc: 80, dmg: 12, guard: 12, turn: .09, lock: 8, lunge: 1.0, w: 'light', cool: 80, from: 0, to: 2.0 },
  pounce: { su: 42, ac: 14, rc: 46, reach: 1.0, arc: 160, dmg: 20, guard: 22, turn: .1, lock: 9, lunge: 6.4, w: 'heavy', cool: 170, from: 3.2, to: 6.8, contact: true },
  // Crown Enforcer
  mace:  { su: 40, ac: 5, rc: 42, reach: 2.1, arc: 80, dmg: 26, guard: 30, turn: .06, lock: 12, lunge: .9, w: 'heavy', cool: 100, from: 0, to: 2.6 },
  bash:  { su: 28, ac: 5, rc: 32, reach: 1.7, arc: 100, dmg: 11, guard: 24, turn: .08, lock: 8, lunge: 1.1, w: 'light', cool: 80, from: 0, to: 2.2, then: 'mace', thenP: .4 },
  // Crown Marksman
  bolt: { su: 70, ac: 1, rc: 96, dmg: 21, guard: 18, turn: .1, lock: 14, w: 'light', cool: 60, from: 4.5, to: 24, shot: 33, ranged: true },
  butt: { su: 26, ac: 4, rc: 36, reach: 1.6, arc: 90, dmg: 8, guard: 10, turn: .08, lock: 8, lunge: .5, w: 'light', cool: 120, from: 0, to: 2 },
  // Rootbound
  limb:  { su: 46, ac: 8, rc: 50, reach: 2.9, arc: 170, dmg: 24, guard: 34, turn: .05, lock: 14, lunge: .5, w: 'heavy', cool: 110, from: 0, to: 3.2 },
  snare: { su: 60, ac: 2, rc: 58, dmg: 9, turn: .07, lock: 60, w: 'light', cool: 230, from: 3, to: 12, zone: { kind: 'lane', len: 11, w: 1.15, root: 66 }, ranged: true },
  // The First Guardian
  sweep:  { su: 52, ac: 10, rc: 50, reach: 5.4, arc: 210, dmg: 28, guard: 40, turn: .03, lock: 16, lunge: 1.4, w: 'heavy', cool: 46, from: 0, to: 6.2, hard: true },
  hammer: { su: 62, ac: 3, rc: 54, dmg: 34, turn: .035, lock: 62, w: 'heavy', cool: 50, from: 0, to: 16, hard: true, zone: { kind: 'circle', r: 3.1, at: 'target' } },
  sector: { su: 96, ac: 3, rc: 66, dmg: 30, turn: 0, lock: 96, w: 'heavy', cool: 70, from: 0, to: 40, hard: true, zone: { kind: 'sectors' } },
};

export const FOES = {
  hound:    { name: 'Fracture Hound', hp: 88, r: .5, h: 1.05, poise: 26, speed: 3.3, run: 6.2, ring: 4.8, moves: ['pounce', 'bite'], stagger: 46 },
  enforcer: { name: 'Crown Enforcer', hp: 175, r: .48, h: 1.92, poise: 52, speed: 2.1, run: 3.5, ring: 3.6, moves: ['mace', 'bash'], stagger: 70, guard: 62, yields: true },
  marksman: { name: 'Crown Marksman', hp: 90, r: .4, h: 1.8, poise: 24, speed: 2.5, run: 3.9, ring: 11, moves: ['bolt', 'butt'], stagger: 56, yields: true, ranged: true },
  rootbound:{ name: 'Rootbound', hp: 250, r: .68, h: 2.15, poise: 70, speed: 1.6, run: 2.3, ring: 4.4, moves: ['snare', 'limb'], stagger: 78 },
  guardian: { name: 'The First Guardian', hp: 2100, r: 1.35, h: 5.2, poise: 380, speed: 1.5, run: 2.4, ring: 3.5, moves: ['sweep', 'hammer', 'sector'], stagger: 250, boss: true },
};
