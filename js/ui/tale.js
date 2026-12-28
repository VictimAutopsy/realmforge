// The whole story as text: the page one reads and chooses on. What happens is decided in js/tale/, this only shows it.
import { TALE, begin, replay, view, choose, mind } from '../tale/weaver.js'; import { PEOPLE, HEROES, PIECES } from '../tale/cast.js'; import { ENDINGS, cloth } from '../tale/end.js'; import { opinion } from '../tale/mind.js';
const ACT = ['', 'Act I', 'Act II', 'Act III', 'Act IV'];
export class Tale {
  /** io: menu(html), op(action, words, small, value, class), esc, store, ver, home() the title, snd */
  constructor(io) { Object.assign(this, io); const s = this.store.get('tale'); this.t = s && s.t?.v === TALE ? s.t : null; this.ver0 = s?.ver; this.open = !!s?.open; this.old = !!s && !this.t; this.sure = false; }
  keep() { this.store.set('tale', this.t ? { ver: this.ver0, open: this.open, t: this.t } : null); }
  start() { if (this.t) return this.page(); this.heroes(); }
  heroes() {
    const { menu, op, esc } = this; this.at = 'heroes';
    menu(`<div class="sheet tale" id="tale"><h2>The whole story, as text</h2>${this.old ? '<p class="was">The story you’d begun is from an older version, and it can’t go on in this one.</p>' : ''}<p>Four acts, from the festival to the last thread. You read, and you choose. Fights are only told: you say whether you managed it, so that you can see both.</p><p>It takes an hour or two. Every choice is saved.</p><div class="lab">Who are you?</div><div class="two">${HEROES.map(h => op('tale-hero', `${esc(PEOPLE[h].n)}`, `${PEOPLE[h].hero}. ${esc(PEOPLE[h].d)}`, h)).join('')}</div><div class="row foot">${op('back', 'Back')}</div></div>`);
  }
  act(a, v) {
    if (!a.startsWith('tale')) return false; if (a !== 'tale-new') this.sure = false;
    if (a === 'tale') this.start(); else if (a === 'tale-hero') { this.t = begin((Math.random() * 2 ** 31) | 0, v); this.ver0 = this.ver; this.old = false; this.keep(); this.page(); }
    else if (a === 'tale-pick') { choose(this.t, +v); this.keep(); this.page(); }
    else if (a === 'tale-step') { const t = this.t; if (t.picks.length && this.ver0 === this.ver) { this.t = replay(t.seed, t.hero, t.picks.slice(0, -1)); this.keep(); } this.page(); }
    else if (a === 'tale-mind') { this.open = !this.open; this.keep(); this.page('tale-mind'); }
    else if (a === 'tale-journal') this.journal(); else if (a === 'tale-page') this.page();
    else if (a === 'tale-new') { if (!this.t?.end && !this.sure) { this.sure = true; this.journal(); } else { this.sure = false; this.t = null; this.keep(); this.heroes(); } } return true;
  }
  /** what the button for Back does here. Gives false where there is nothing to go back to but the title */
  back() { if (this.at === 'journal') { this.page(); return true; } return false; }
  /** only things to read, and more than fits: up and down move the page, not the choice */
  get long() { return this.at === 'end' || this.at === 'journal'; }
  words(s, c = '') { return String(s || '').split('\n').filter(Boolean).map(p => `<p${c ? ` class="${c}"` : ''}>${this.esc(p)}</p>`).join(''); }
  notes() { const { t, esc } = this, l = t.log.filter(e => e.n >= t.n - 1).slice(-7); return `<aside><h3>What the Weaver thinks</h3>${mind(t).map(s => `<p>${esc(s)}</p>`).join('')}<h3>What it has just decided</h3>${l.map(e => `<p><b>${esc(e.by)}</b> ${esc(e.s)}</p>`).join('') || '<p>Nothing.</p>'}</aside>`; }
  page(first) {
    const { t, menu, op, esc } = this, v = view(t); this.at = 'page'; if (v.end) return this.ending(v);
    const step = t.picks.length && this.ver0 === this.ver, foot = [op('tale-journal', 'Journal'), step ? op('tale-step', 'One step back') : '', op('tale-mind', this.open ? 'Hide the Weaver' : 'Watch the Weaver'), op('title', 'Leave')].join('');
    menu(`<div class="sheet tale${this.open ? ' open' : ''}" id="tale"><div class="read"><div class="lab">${esc([ACT[v.act], v.piece, v.land].filter(Boolean).join(' · '))}</div>${v.q ? `<p class="ask">${esc(v.q)}</p>` : ''}${this.words(v.said, 'was')}${v.n ? `<h2>${esc(v.n)}</h2>` : ''}${this.words(v.text)}${v.task ? `<p class="task"><b>In the game</b> ${esc(v.task)}</p>` : ''}<div class="opts">${v.o.map((o, i) => op('tale-pick', esc(o.s), esc(o.h || ''), o.i, o.game ? 'game' : '').replace('<button', i || first ? '<button' : '<button data-first')).join('')}</div><div class="row foot">${foot}</div></div>${this.open ? this.notes() : ''}</div>`);
    if (first) { const b = document.querySelector(`#tale [data-a=${first}]`); if (b) this.mark(b); } const s = document.querySelector('#tale .read'); if (s) { if (s.scrollHeight > s.clientHeight + 1) s.classList.add('tight'); s.scrollTop = 0; }   // a full page is set a little closer, so that it fits on a Deck
  }
  journal() {
    const { t, menu, op, esc } = this; this.at = 'journal'; let was = '';
    menu(`<div class="sheet tale" id="tale"><div class="read"><h2>Journal</h2>${t.jr.map(e => { const h = e.piece !== was && PIECES[e.piece] ? `<div class="lab">${esc(PIECES[e.piece].n)}</div>` : ''; was = e.piece; return `${h}<p>${esc(e.s)}</p>`; }).join('') || '<p>Nothing worth writing down yet.</p>'}<div class="row foot">${op('tale-page', 'Go on').replace('<button', '<button data-first')}${op('tale-new', this.sure ? 'Press again: this one is lost' : 'Begin another story')}</div></div></div>`);
    if (this.sure) this.mark(document.querySelector('#tale [data-a=tale-new]')); else { const s = document.querySelector('#tale .read'); if (s) s.scrollTop = 1e6; }
  }
  ending(v) {
    const { t, menu, op, esc } = this, E = ENDINGS[t.end.id], C = cloth(t), o = opinion(t.mind, 5); this.at = 'end';
    menu(`<div class="sheet tale" id="tale"><div class="read"><div class="lab">The end</div>${this.words(v.said, 'was')}<h2>${esc(E.n)}</h2>${t.end.lines.map(s => this.words(s)).join('')}<h2>The Tapestry of Fate</h2><div class="cloth">${C.rows.map(r => `<p><b>${esc(r.n)}</b><span>${esc(r.w)}</span></p>`).join('')}</div>${C.blank ? `<p class="was">There are ${C.blank} more threads in the cloth. They’re blank. Other people would have pulled those.</p>` : ''}<h2>What the Weaver made of you</h2><p>${esc(o.length ? 'Somebody who ' + o.map(s => s.replace(/ \(.*\)/, '')).join(', who ') + '.' : 'It never found out who you are.')} It guessed ${t.mind.hit} of your ${t.mind.n} choices.</p><div class="row foot">${op('tale-new', 'Another story').replace('<button', '<button data-first')}${op('tale-step', 'One step back')}${op('title', 'Leave')}</div></div></div>`); const s = document.querySelector('#tale .read'); if (s) s.scrollTop = 0;
  }
}
