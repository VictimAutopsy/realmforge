// How a party decides: everybody has one vote, and most votes win. When two or more answers have the same number, whoever first spoke for each of them plays rock, paper, scissors.
export const HANDS = ['Rock', 'Paper', 'Scissors'], WAIT = 1200, THROW = 600, LOOK = 150;
/** 1 rock, 2 paper, 3 scissors */
export const beats = (a, b) => (a - b + 3) % 3 === 1;
export function vote(T, id, n) { if (!T.votes[id]) (T.order ||= []).push(id); T.votes[id] = n; }
/** the answer that has won, or 0 and a game begins */
export function count(T) {
  const c = {}; for (const id in T.votes) c[T.votes[id]] = (c[T.votes[id]] || 0) + 1; const most = Math.max(...Object.values(c)), o = Object.keys(c).filter(k => c[k] === most).map(Number).sort((a, b) => a - b);
  if (o.length === 1) return o[0]; T.rps = { o, who: Object.fromEntries(o.map(k => [k, T.order.find(id => T.votes[id] === k)])), hand: {}, t: 0, n: 1, show: 0, left: o }; return 0;
}
/** a hand is only taken from somebody who plays, and a moment after the game has begun: the press that voted is not a throw */
export function hand(T, id, h) { const r = T.rps, k = r.o.find(k => r.who[k] === id); if (k && !r.show && r.t > 20 && h >= 1 && h <= 3) r.hand[k] = h; }
/** once a tick. gone(id): nobody is there any more to throw. Gives the answer that has won, or 0 */
export function play(T, dice, gone = () => false) {
  const r = T.rps; r.t++; if (r.show) { if (++r.show <= LOOK) return 0; if (r.left.length === 1) return r.left[0]; Object.assign(r, { o: r.left, hand: {}, t: 0, n: r.n + 1, show: 0 }); return 0; }
  for (const k of r.o) if (!r.hand[k] && (r.t > THROW || r.t > 60 && gone(r.who[k]))) r.hand[k] = 1 + Math.floor(dice() * 3);
  if (r.o.some(k => !r.hand[k])) return 0; const kinds = [...new Set(r.o.map(k => r.hand[k]))]; if (kinds.length === 2) { const w = beats(kinds[0], kinds[1]) ? kinds[0] : kinds[1]; r.left = r.o.filter(k => r.hand[k] === w); } else r.left = r.o; r.show = 1; return 0;
}
