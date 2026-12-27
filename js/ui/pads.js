// Every controller read into one shape: 17 buttons (A B X Y LB RB LT RT View Menu L3 R3, D-pad up down left right, home) and 4 stick axes.
// A Steam Deck can show two at once, a real and a virtual one, and Linux may hand over a raw one: the one being used is followed.
const press = b => !b ? 0 : typeof b === 'number' ? b : Math.max(b.value || 0, b.pressed ? 1 : 0), moved = {}; let cur = -1;
/** a trigger read as an axis rests at -1, but browsers say 0 until it first moves */
const trigger = (g, i) => { const v = g.axes[i]; if (v === undefined) return 0; const k = g.index + ':' + i; if (v < -.5) moved[k] = true; return moved[k] ? (v + 1) / 2 : v > .5 ? v : 0; };
const hat = (b, x, y) => { if (y < -.5) b[12] = 1; if (y > .5 && y <= 1.01) b[13] = 1; if (x < -.5) b[14] = 1; if (x > .5 && x <= 1.01) b[15] = 1; };
export function norm(g) {
  const B = Array(17).fill(0), n = g.buttons.length, ax = i => g.axes[i] || 0; for (let i = 0; i < 17; i++) B[i] = press(g.buttons[i]);
  if (g.mapping === 'standard') return { rank: 2, buttons: B, axes: [ax(0), ax(1), ax(2), ax(3)] };
  if (g.axes.length >= 6 && n < 16) { B.fill(0); [0, 1, 2, 3, 4, 5, 8, 9, 16, 10, 11, 12, 13, 14, 15].forEach((t, i) => { if (i < n) B[t] = press(g.buttons[i]); }); B[6] = trigger(g, 2); B[7] = trigger(g, 5); if (g.axes.length >= 8) hat(B, ax(6), ax(7)); return { rank: 1, buttons: B, axes: [ax(0), ax(1), ax(3), ax(4)] }; }
  if (g.axes.length >= 6) hat(B, ax(g.axes.length - 2), ax(g.axes.length - 1)); return { rank: 1, buttons: B, axes: [ax(0), ax(1), ax(2), ax(3)] };
}
const live = q => q.buttons.some(v => v > .4) || q.axes.some(v => Math.abs(v) > .35);
export function pick() {
  let l = []; try { l = [...(navigator.getGamepads?.() || [])].filter(p => p && p.connected && p.buttons.length > 3); } catch { return null; } const a = l.map(g => ({ g, q: norm(g) })).sort((x, y) => (live(y.q) - live(x.q)) * 4 + y.q.rank - x.q.rank); if (!a.length) return null;
  let o = a.find(x => x.g.index === cur), fresh = false; if (!o || (live(a[0].q) && !live(o.q))) { fresh = !o || a[0] !== o; o = a[0]; cur = o.g.index; } return { ...o.q, id: o.g.id || '', fresh };
}
let force = 'auto'; export const names = v => { force = v; };
export const style = id => force !== 'auto' ? force : /054c|playstation|dualsense|dualshock/i.test(id) ? 'ps' : /28de|steam|valve/i.test(id) || (/linux/i.test(navigator.userAgent) && Math.max(screen.width, screen.height) === 1280 && Math.min(screen.width, screen.height) === 800) ? 'deck' : 'xbox';
const N = { deck: { RT: 'R2', LT: 'L2', RB: 'R1', LB: 'L1' }, ps: { RT: 'R2', LT: 'L2', RB: 'R1', LB: 'L1', A: '✕', B: '○', X: '□', Y: '△', View: 'Create' }, xbox: {} };
export const named = (n, id) => N[style(id)][n] || n;
/** the controller shakes in one's hands: strong for weight, weak for a sharp edge (0 to 1). A stronger one is not cut off by a weaker. */
let shook = 0, power = 0;
export function rumble(strong, weak, ms) {
  const t = performance.now(), v = strong + weak * .5; if (t < shook && v < power) return; let g; try { g = [...(navigator.getGamepads?.() || [])].find(p => p && p.connected && p.index === cur); } catch { return; }
  const a = g?.vibrationActuator; if (!a?.playEffect) return; shook = t + ms; power = v; try { a.playEffect('dual-rumble', { startDelay: 0, duration: ms, strongMagnitude: Math.min(1, strong), weakMagnitude: Math.min(1, weak) })?.catch?.(() => 0); } catch { }
}
