// The whole story as text: the page one reads and chooses on. What happens is decided in js/tale/, this only shows it.
import { TALE, begin, replay, view, choose, mind } from '../tale/weaver.js'; import { PEOPLE, HEROES, PIECES, has } from '../tale/cast.js'; import { ENDINGS, cloth } from '../tale/end.js'; import { opinion } from '../tale/mind.js'; import { line, title, aim, named, WORDS } from '../tale/known.js';
const ACT = ['', 'Act I', 'Act II', 'Act III', 'Act IV'];
export class Tale {
  /** io: menu(html), op(action, words, small, value, class), esc, store, ver, home() the title, snd */
  constructor(io) { Object.assign(this, io); const s = this.store.get('tale'); this.t = s && s.t?.v === TALE ? s.t : null; this.ver0 = s?.ver; this.open = !!s?.open; /* how much has been read since the last choice: 0 what came of it, 1 the page before a chapter, 2 where one is now */ this.st = s?.st ?? 2; this.old = !!s && !this.t; this.sure = false; }
  keep() { this.store.set('tale', this.t ? { ver: this.ver0, open: this.open, st: this.st, t: this.t } : null); }
  start() { if (this.t) return this.page(); this.heroes(); }
  heroes() {
    const { menu, op, esc } = this; this.at = 'heroes';
    menu(`<div class="sheet tale" id="tale"><h2>The whole story, as text</h2>${this.old ? '<p class="was">The story you’d begun is from an older version, and it can’t go on in this one.</p>' : ''}<p>Four acts, from the festival to the last thread. It works like one of those books where you choose what happens. Every page tells you where you are and what’s going on, and after every choice you’ll see what came of it. Fights are only told: you say whether you managed it, so that you can see both.</p><p>It takes about three hours. It’s saved after every choice, so you can stop whenever you like.</p><div class="lab">Who are you?</div><div class="two">${HEROES.map(h => op('tale-hero', `${esc(PEOPLE[h].n)}`, `${PEOPLE[h].hero}. ${esc(PEOPLE[h].d)}`, h)).join('')}</div><div class="row foot">${op('back', 'Back')}</div></div>`);
  }
  act(a, v) {
    if (!a.startsWith('tale')) return false; if (a !== 'tale-new') this.sure = false;
    if (a === 'tale') this.start(); else if (a === 'tale-hero') { this.t = begin((Math.random() * 2 ** 31) | 0, v); this.ver0 = this.ver; this.old = false; this.st = 0; this.keep(); this.page(); }
    else if (a === 'tale-pick') { choose(this.t, +v); this.st = 0; this.keep(); this.page(); }
    else if (a === 'tale-on') { this.st = this.stage() + 1; this.keep(); this.page(); }
    else if (a === 'tale-step') { const t = this.t; if (t.picks.length && this.ver0 === this.ver) { this.t = replay(t.seed, t.hero, t.picks.slice(0, -1)); this.st = 2; this.keep(); } this.page(); }
    else if (a === 'tale-mind') { this.open = !this.open; this.keep(); this.page('tale-mind'); }
    else if (a === 'tale-journal') this.journal(); else if (a === 'tale-who') this.whos(); else if (a === 'tale-page') this.page();
    else if (a === 'tale-new') { if (!this.t?.end && !this.sure) { this.sure = true; if (this.at === 'journal') this.journal(); else this.page('tale-new'); } else { this.sure = false; this.t = null; this.keep(); this.heroes(); } } return true;
  }
  /** what the button for Back does here. Gives false where there is nothing to go back to but the title */
  back() { if (this.at === 'journal' || this.at === 'who') { this.page(); return true; } return false; }
  /** only things to read, and more than fits: up and down move the page, not the choice */
  get long() { return this.at === 'end' || this.at === 'journal' || this.at === 'who'; }
  words(s, c = '') { return String(s || '').split('\n').filter(Boolean).map(p => `<p${c ? ` class="${c}"` : ''}>${this.esc(p)}</p>`).join(''); }
  notes() { const { t, esc } = this, l = t.log.filter(e => e.n >= t.n - 1).slice(-7); return `<aside><h3>What the Weaver thinks</h3>${mind(t).map(s => `<p>${esc(s)}</p>`).join('')}<h3>What it has just decided</h3>${l.map(e => `<p><b>${esc(e.by)}</b> ${esc(e.s)}</p>`).join('') || '<p>Nothing.</p>'}</aside>`; }
  /** beside the page: what one is trying to do, and who and what is named on it. Whoever is new comes first */
  beside(v) {
    const { t, esc } = this, n = t.picks.length, fresh = id => (t.known?.[id] ?? 0) === n, who = named(t, v.words), l = [...who.filter(fresh), ...who.filter(id => !fresh(id))].slice(0, 7), w = l.length < 4 && t.seen['fair.asking'] ? HEROES.filter(h => h !== t.hero && has(t, h) && !l.includes(h)) : [];
    return `<aside class="who"><h3>What you’re doing</h3><p>${esc(aim(t, v.spot))}</p>${l.length ? '<h3>On this page</h3>' : ''}${l.map(id => `<p><b>${esc(title(id))}</b>${fresh(id) ? '<i>new</i>' : ''} ${esc(line(t, id))}</p>`).join('')}${w.length ? '<h3>With you</h3>' + w.map(id => `<p><b>${esc(title(id))}</b> ${esc(line(t, id))}</p>`).join('') : ''}</aside>`;
  }
  whos() {
    const { t, menu, op, esc } = this, k = Object.keys(t.known || {}), l = (h, x) => x.length ? `<h2>${h}</h2>` + x.map(id => `<p><b>${esc(title(id))}</b> ${esc(line(t, id))}</p>`).join('') : ''; this.at = 'who';
    menu(`<div class="sheet tale" id="tale"><div class="read whos">${l('Who’s who', k.filter(id => PEOPLE[id]))}${l('What’s what', k.filter(id => WORDS[id]))}${k.length ? '' : '<p>You haven’t met anybody yet.</p>'}<div class="row foot">${op('tale-page', 'Go on').replace('<button', '<button data-first')}</div></div></div>`); const s = document.querySelector('#tale .read'); if (s) s.scrollTop = 0;
  }
  /** which page it is now: what came of the last choice, the one before a chapter, or the scene itself */
  stage() { const t = this.t; return this.st < 1 && t.out ? 0 : this.st < 2 && t.now?.far && t.now.k !== 'try' ? 1 : 2; }
  page(first) {
    const { t, op, esc } = this, v = view(t), st = this.stage(); this.at = 'page'; if (v.end && st) return this.ending(v);
    const on = (s = 'Go on') => op('tale-on', s), out = t.out, far = t.now?.far, place = [ACT[v.act], v.piece === 'Between' ? '' : v.piece, v.spot || v.land].filter(Boolean).join(' · '); let body, lab = place;
    if (st === 0) {
      lab = 'What came of it'; v.words = [out.said, out.late].join('\n'); v.spot = '';
      body = `${out.n ? `<h2>${esc(out.n)}</h2>` : ''}<p class="did"><b>You chose</b> ${esc(out.s)}${out.tried ? out.tried === '+' ? ' <i>and you managed it</i>' : ' <i>and it went wrong</i>' : ''}</p>${this.words(out.said)}${out.fx.length ? `<h3>What it’s changed</h3><ul class="fx">${out.fx.map(([k, s]) => `<li class="${k}">${esc(s)}</li>`).join('')}</ul>` : ''}${out.late ? `<h3>In the meantime</h3>${this.words(out.late)}` : ''}<div class="opts">${on()}</div>`;
    } else if (st === 1) {
      lab = [ACT[v.act] || 'Prologue', 'A new chapter'].join(' · '); v.words = [far.was, ...far.now, ...far.know].join('\n');
      body = `<h2>${esc(v.piece)}</h2>${v.q ? `<p class="ask">${esc(v.q)}</p>` : ''}${far.was ? `<h3>The story so far</h3>${this.words(far.was)}<h3>What’s next</h3>` : ''}${far.now.map(s => this.words(s)).join('')}${far.know.length ? `<h3>What you know by now</h3><ul class="fx">${far.know.map(s => `<li>${esc(s)}</li>`).join('')}</ul>` : ''}<div class="opts">${on(far.was ? 'Go on' : 'Begin')}</div>`;
    } else {
      v.words = [v.lead, v.text, v.ask, v.task, ...v.o.map(o => o.s)].filter(Boolean).join('\n');
      body = `${v.did ? '' : out ? '' : this.words(v.said, 'was')}${v.n ? `<h2>${esc(v.n)}</h2>` : ''}${v.did ? `<p class="did"><b>You chose</b> ${esc(v.did)}</p>` : ''}${this.words(v.lead, 'lead')}${this.words(v.text)}${v.task ? `<p class="task"><b>In the game you’d play this now</b> ${esc(v.task)}</p>` : ''}${this.words(v.ask, 'stake')}<div class="opts">${v.o.map(o => op('tale-pick', esc(o.s), esc(o.h || ''), o.i, o.game ? 'game' : '')).join('')}</div>`;
    }
    this.sheet(lab, body, v, first);
  }
  sheet(lab, body, v, first) {
    const { t, menu, op, esc } = this, step = t.picks.length && this.ver0 === this.ver, foot = [op('tale-who', 'Who’s who'), op('tale-journal', 'Journal'), step ? op('tale-step', 'One step back') : '', op('tale-new', this.sure ? 'Press again to start over' : 'Start over'), op('tale-mind', this.open ? 'Hide the Weaver' : 'Watch the Weaver'), op('title', 'Leave')].join('');
    menu(`<div class="sheet tale open" id="tale"><div class="read"><div class="lab">${esc(lab)}</div>${first ? body : body.replace('<button', '<button data-first')}<div class="row foot">${foot}</div></div>${this.open ? this.notes() : this.beside(v)}</div>`);
    const s = document.querySelector('#tale .read'); if (s) { if (s.scrollHeight > s.clientHeight + 1) s.classList.add('tight'); if (s.scrollHeight > s.clientHeight + 1) s.classList.add('full'); }   // a full page is set closer, so that it fits on a Deck
    if (first) { const b = document.querySelector(`#tale [data-a=${first}]`); if (b) this.mark(b); } else if (s) s.scrollTop = 0;
  }
  journal() {
    const { t, menu, op, esc } = this; this.at = 'journal'; let was = '';
    menu(`<div class="sheet tale" id="tale"><div class="read"><h2>Journal</h2>${t.jr.map(e => { const h = e.piece !== was && PIECES[e.piece] ? `<div class="lab">${esc(PIECES[e.piece].n)}</div>` : ''; was = e.piece; return `${h}<p>${esc(e.s)}</p>`; }).join('') || '<p>Nothing worth writing down yet.</p>'}<div class="row foot">${op('tale-page', 'Go on').replace('<button', '<button data-first')}${op('tale-new', this.sure ? 'Press again: this one is lost' : 'Begin another story')}</div></div></div>`);
    if (this.sure) this.mark(document.querySelector('#tale [data-a=tale-new]')); else { const s = document.querySelector('#tale .read'); if (s) s.scrollTop = 1e6; }
  }
  ending(v) {
    const { t, menu, op, esc } = this, E = ENDINGS[t.end.id], C = cloth(t), o = opinion(t.mind, 5); this.at = 'end';
    menu(`<div class="sheet tale" id="tale"><div class="read"><div class="lab">The end</div><h2>${esc(E.n)}</h2>${t.end.lines.map(s => this.words(s)).join('')}<h2>The Tapestry of Fate</h2><div class="cloth">${C.rows.map(r => `<p><b>${esc(r.n)}</b><span>${esc(r.w)}</span></p>`).join('')}</div>${C.blank ? `<p class="was">There are ${C.blank} more threads in the cloth. They’re blank. Other people would have pulled those.</p>` : ''}<h2>What the Weaver made of you</h2><p>${esc(o.length ? 'Somebody who ' + o.map(s => s.replace(/ \(.*\)/, '')).join(', who ') + '.' : 'It never found out who you are.')} It guessed ${t.mind.hit} of your ${t.mind.n} choices.</p><div class="row foot">${op('tale-new', 'Another story').replace('<button', '<button data-first')}${op('tale-step', 'One step back')}${op('title', 'Leave')}</div></div></div>`); const s = document.querySelector('#tale .read'); if (s) s.scrollTop = 0;
  }
}
