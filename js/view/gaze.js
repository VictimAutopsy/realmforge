// How eyes move and lids blink (docs/eyes.md). Sums only, no pictures: tests/gaze.mjs.
// Numbers: a jump takes 25 ms and 2.4 more for each degree; somebody who listens stays on one's face for eight seconds or so and looks away for less than half of one, ten degrees at most (Lee, Badler and Badler 2002, as SmartBody has it); a blink takes a third of a second (Trutoiu and others 2011).
const sat = x => Math.max(0, Math.min(1, x));
/** where she looks. Eyes do not glide, they jump: quickly there, then still for a while; first the eyes go, then the head comes after, and while it does the eyes stay on what they look at */
export class Gaze {
  constructor(die = Math.random) { this.die = die; this.side = this.up = this.lid = 0; this.cross = .0082 /* both on something four metres off */; this.at = [0, 0]; this.from = [0, 0]; this.to = [0, 0]; this.t = 1; this.T = .03; this.goal = [0, 0]; this.off = [0, 0]; this.still = .6; this.away = 4; this.next = 1.6; this.b = -1; this.b_ = this.sink = 0; this.jumps = this.blinks = 0; }
  jump(to) { this.from = [...this.at]; this.to = to; const far = Math.hypot(to[0] - this.at[0], to[1] - this.at[1]) * 180 / Math.PI; this.T = .025 + .0024 * far; this.t = 0; this.jumps++; if (far > 18 && this.b < 0 && this.die() < .6) this.shut(); }
  shut() { this.b = 0; this.blinks++; }
  /** goal: what she looks at, side and up, seen from her body (rad). head: how her head stands already. calm: nothing goes on */
  step(dt, goal, head, calm = true, closed = 0) {
    const die = this.die; this.away -= dt; /* a new thing to look at */ if (Math.hypot(goal[0] - this.goal[0], goal[1] - this.goal[1]) > .05) { this.goal = [...goal]; this.off = [0, 0]; this.jump(this.goal); this.still = .4 + die() * .8; }
    else if ((this.still -= dt) <= 0) { /* small jumps on the same thing: from one eye of whoever it is to the other, to the mouth, now and then past them */ const wide = calm && this.away <= 0, a = die() * 6.283, r = wide ? .07 + die() * .10 : .008 + die() * .030; this.off = !wide && Math.hypot(...this.off) > .03 ? [0, 0] : [Math.cos(a) * r, Math.sin(a) * r * .55]; this.jump([this.goal[0] + this.off[0], this.goal[1] + this.off[1]]); if (wide) this.away = 3 + die() * 9; this.still = wide ? .25 + die() * .4 : (calm ? .35 : .2) + die() * die() * 1.9; }
    if (this.t < this.T) { this.t += dt; const u = sat(this.t / this.T), k = u * u * (3 - 2 * u); this.at = [0, 1].map(i => this.from[i] + (this.to[i] - this.from[i]) * k); }
    this.side = Math.max(-.60, Math.min(.60, this.at[0] - head[0])); this.up = Math.max(-.42, Math.min(.34, this.at[1] - head[1]));
    /* shut in less than a tenth of a second, open again in two (Trutoiu 2011: quick down, slow up, and really shut) */ if (this.b < 0 && (this.next -= dt) <= 0) { this.shut(); this.next = die() < .12 ? .28 : 1.6 + die() * 5.2; } let b = 0; if (this.b >= 0) { this.b += dt; const t = this.b; b = t < .08 ? (t / .08) ** 1.6 : t < .11 ? 1 : Math.max(0, 1 - (t - .11) / .24) ** 1.9; if (t > .35) this.b = -1; }
    /* soft eyes: the upper lid goes where the eye goes, up as well, and the lower one sinks a little. A blink closes what is left of the way */ const u = this.up, low = u < 0 ? Math.min(.58, -u * 1.5) : -Math.min(.10, u * .4); b = Math.max(closed, b); this.b_ = b; this.sink = (1 - b) * .0021 * sat(-u / .38); this.lid = low + (1 - low) * b;
    /* and while they are shut the eyes themselves dip, down and towards the nose */ this.up -= b * .04; this.cross = .0082 + b * .025; return this;
  }
}
