// The room server: where games meet over the internet. It knows nothing about the game. A host opens a room under six digits, up to three
// others come in by them, and it hands messages on until the machines reach each other directly (and goes on doing it where they cannot).
// It keeps nothing: no names, no log, no list. When the last one leaves, the room is gone. Runs on Cloudflare's free plan, see README.md here.
//
// GET /r/482913?host=1 (a WebSocket): the host. Without host=1: a guest.
// Bytes from a guest go to the host with the guest's number put in front. Bytes from the host begin with the number of the one they are for.
// Words from the server are text: {"k":"you","n":2}, {"k":"in","n":2}, {"k":"out","n":2}, and {"k":"put out"} to one who is sent away. A "." is answered with a ".". The host may say {"k":"put out","n":2}.
import { DurableObject } from 'cloudflare:workers';
const MOST = 3, BIG = 256 * 1024, FAST = 300, say = (s, o) => { try { s.send(JSON.stringify(o)); } catch { /* gone */ } };
const no = (code, why) => { const [a, b] = Object.values(new WebSocketPair()); b.accept(); b.close(code, why); return new Response(null, { status: 101, webSocket: a }); };   // so that the game can read the reason
export class Room extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.pace = new Map(); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('.', '.')); }
  here() { return this.ctx.getWebSockets().filter(s => s.readyState === 1); } at(n) { return this.ctx.getWebSockets('' + n).find(s => s.readyState === 1); } num(s) { return +this.ctx.getTags(s)[0]; }
  fetch(q) {
    const host = new URL(q.url).searchParams.get('host') === '1', all = this.here(); if (host ? this.at(0) : !this.at(0)) return host ? no(4009, 'taken') : no(4004, 'no such room');
    let n = 0; if (!host) { n = 1; while (n < 256 && this.at(n)) n++; if (all.length > MOST) return no(4010, 'full'); }
    const [a, b] = Object.values(new WebSocketPair()); this.ctx.acceptWebSocket(b, ['' + n]); say(b, { k: 'you', n });
    if (host) for (const s of all) { say(b, { k: 'in', n: this.num(s) }); say(s, { k: 'in', n: 0 }); } else { say(this.at(0), { k: 'in', n }); say(b, { k: 'in', n: 0 }); } return new Response(null, { status: 101, webSocket: a });
  }
  webSocketMessage(s, m) {
    if (s.told) return; const n = this.num(s), now = Date.now(), p = this.pace.get(n) || { t: now, c: 0 }; if (now - p.t > 1000) { p.t = now; p.c = 0; } if (++p.c > FAST) return s.close(4008, 'too much'); this.pace.set(n, p);
    if (typeof m === 'string') { if (n === 0) try { const o = JSON.parse(m); if (o.k === 'put out' && o.n > 0) { const g = this.at(o.n); if (g) { say(g, { k: 'put out' }); this.out(g); g.close(4001, 'put out'); } } } catch { /* nonsense */ } return; }
    if (!m.byteLength || m.byteLength > BIG) return; const b = new Uint8Array(m), to = n ? 0 : b[0], g = to === n ? null : this.at(to); if (!g) return; const o = new Uint8Array(m.slice(0)); o[0] = n; try { g.send(o); } catch { /* gone */ }
  }
  out(s) { const n = this.num(s); if (s.told) return; s.told = true; this.pace.delete(n); if (n) { const h = this.at(0); if (h && h !== s) say(h, { k: 'out', n }); } else for (const g of this.here()) if (g !== s) say(g, { k: 'out', n: 0 }); }
  webSocketClose(s, code) { try { s.close(code === 1005 || code === 1006 ? 1000 : code); } catch { /* closed */ } this.out(s); } webSocketError(s) { this.out(s); }
}
export default {
  async fetch(q, env) {
    const m = new URL(q.url).pathname.match(/^\/r\/(\d{6})$/); if (!m) return new Response('Realmforge rooms. Nothing to see here.\n', { headers: { 'access-control-allow-origin': '*' } });
    if (q.headers.get('upgrade') !== 'websocket') return new Response('A room is not a page.\n', { status: 426 });
    if (env.KNOCKS) { const { success } = await env.KNOCKS.limit({ key: q.headers.get('cf-connecting-ip') || '' }); if (!success) return no(4029, 'too many tries'); }   // so that nobody tries every number
    return env.ROOMS.get(env.ROOMS.idFromName(m[1])).fetch(q);
  },
};
