// What Rhea's motions are cut from. cmu(take, from, to): recorded with a real person at Carnegie Mellon (free for any use); drawn(name, from, to): made by hand, Mesh2Motion (CC0). Seconds.
// loop: the best single stride between [shortest, longest] seconds is found and closed; path: how the ground she covers is taken out ('steady', or 'own': the middle of her hips, smoothed); level: degrees her head is lifted down (their T-stance looks up); hits: where the blade is fast, is found by itself
// Look at how often a foot comes down before trusting a take: subjects 106, 141 and 143 were recorded with 60 pictures a second but say 120, so they run twice as fast as anybody can (a stride of a running person takes .6 to .8 s)
const cmu = (take, a, b, o = {}) => ({ file: `cmu/${take}.bvh`, a, b, ...o }), drawn = (name, a, b, o = {}) => ({ file: `m2m/${name}.glb`, a, b, ...o });
export const CLIPS = {
  idle: cmu('77_02', .4, 7.6, { still: true, loop: [5.5, 7.0] }), stance: cmu('140_06', 8, 16, { still: true, loop: [5, 7.6] }),
  walk: cmu('16_15', .3, 3.6, { loop: [.85, 1.4], path: 'steady' }), jog: cmu('16_35', .05, 1.3, { loop: [.55, .85], path: 'steady' }), run: cmu('16_46', 0, 1.4, { loop: [.55, .8], path: 'steady' }), sprint: cmu('127_08', .0, 1.2, { loop: [.55, .75], path: 'steady' }),
  start: cmu('127_03', 1.15, 2.7, { path: 'own', level: 8 }), stop: cmu('127_17', 0, 1.35, { path: 'own', level: 10 }), halt: cmu('127_05', 0, 1.75, { path: 'own' }),
  roll: cmu('127_23', .05, 2.0, { path: 'own', level: 10 }), roll2: cmu('128_10', .1, 2.4, { path: 'own', level: 10 }), left: cmu('127_13', 0, 1.5, { path: 'own' }), right: cmu('127_14', 0, 1.2, { path: 'own' }),
  ready: drawn('two-handed-horizontal-swing', 0, .06), spin: drawn('sword-regular-c', 0, 1.6, { sword: true }), rise: drawn('sword-regular-a', 0, .4, { sword: true }), dash: drawn('sword-dash-rm', 0, 1.6, { sword: true, path: 'own' }),
  guard: drawn('weapon-block', 0, 1.8, { sword: true }), carry: drawn('polearm-run', 0, .8, { whole: true }), draw: drawn('weapon-draw', 0, 1.5, { sword: true }),
  hit: drawn('hit-chest', 0, .38), hithead: drawn('hit-head', 0, .5), thrown: drawn('hit-knockback-rm', 0, .63, { path: 'own' }), up: drawn('laytoidle', 0, 1.55), die: drawn('death-a', 0, 4.5), kick: drawn('kick-breach', 0, 2),
};
/* Blows: somebody who really swings a sword with both hands (02_07; left-handed, so it is turned over) and somebody who really chops wood. slow: kept twice as fine, because the game plays them faster than life.
   Where the blade points is read from the line between the two hands (top: which one is higher on the grip). An axe is held otherwise: there pitch says it (degrees: 0 up, 90 ahead, -90 behind her), and open how far the arms stretch into the blow, because an axe is chopped with bent ones */
Object.assign(CLIPS, { cutleft: cmu('02_07', 13.7, 15.05, { top: 'L', slow: 2, aim: 17 /* degrees lower than recorded: not every enemy is as tall as she is */ }), cutright: cmu('02_07', 12.4, 14.15, { top: 'L', slow: 2 }), cutdown: cmu('02_07', 8.4, 10.0, { top: 'L', slow: 2 }),
  chop: cmu('79_01', 2.1, 3.3, { slow: 2, pitch: [[2.1, 62], [2.36, 52], [2.56, -25], [2.72, -112], [2.8, -62], [2.87, 78], [2.94, 112], [3.3, 118]], open: [[2.1, 0], [2.74, 0], [2.86, 1], [3.0, 1], [3.3, .5]] }) });
export const NEED = Object.values(CLIPS).map(c => c.file);
