/* Games in the same house. The one who opens a game keeps a small room server in this program and calls out on the home network that it is there;
   the others listen. The same words as the room server on the internet (server/worker.js). Only while a game is open to friends, and only to addresses inside a home. */
const http = require('http'), dgram = require('dgram'), os = require('os'), { WebSocketServer } = require('./lib/ws.cjs');
const PORT = 47610, MOST = 3, say = (s, o) => { if (s && s.readyState === 1) s.send(JSON.stringify(o)); };
const home = ip => /^(10\.|192\.168\.|127\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.)/.test(ip) && /^\d+(\.\d+){3}$/.test(ip), plain = ip => String(ip || '').replace(/^::ffff:/, '');

/* rooms: any number of them, by their six digits. at: where to listen ('0.0.0.0' for the whole house) */
function rooms(at = '0.0.0.0', port = 0) {
  const all = new Map(), srv = http.createServer((q, r) => { r.statusCode = 404; r.end(); }), wss = new WebSocketServer({ noServer: true, maxPayload: 256 * 1024 });
  srv.on('upgrade', (q, sock, head) => {
    const u = new URL(q.url, 'http://x'), m = u.pathname.match(/^\/r\/(\d{6})$/); if (!m || !home(plain(sock.remoteAddress))) return sock.destroy(); sock.setNoDelay(true);
    wss.handleUpgrade(q, sock, head, s => {
      const code = m[1], host = u.searchParams.get('host') === '1', R = all.get(code) || new Map(); s.on('error', () => s.terminate()); if (host ? R.has(0) : !R.has(0)) return host ? s.close(4009, 'taken') : s.close(4004, 'no such room');
      let n = 0; if (!host) { if (R.size > MOST) return s.close(4010, 'full'); n = 1; while (R.has(n)) n++; } const others = [...R]; R.set(n, s); all.set(code, R); say(s, { k: 'you', n });
      if (host) for (const [i, g] of others) { say(s, { k: 'in', n: i }); say(g, { k: 'in', n: 0 }); } else { say(R.get(0), { k: 'in', n }); say(s, { k: 'in', n: 0 }); }
      const out = () => { if (R.get(n) !== s) return; R.delete(n); if (!R.size) all.delete(code); if (n) say(R.get(0), { k: 'out', n }); else for (const g of R.values()) say(g, { k: 'out', n: 0 }); }; s.on('close', out); let t = 0, c = 0;
      s.on('message', (b, bin) => {
        const now = Date.now(); if (now - t > 1000) { t = now; c = 0; } if (++c > 300) return s.close(4008, 'too much');
        if (!bin) { if (b.length === 1) return s.send('.'); if (n === 0) try { const o = JSON.parse(b); if (o.k === 'put out' && o.n > 0) { say(R.get(o.n), { k: 'put out' }); R.get(o.n)?.close(4001, 'put out'); } } catch (e) { /* nonsense */ } return; }
        if (!b.length) return; const to = n ? 0 : b[0], g = to === n ? null : R.get(to); if (g && g.readyState === 1) { const o = Buffer.from(b); o[0] = n; g.send(o); }
      });
    });
  });
  return new Promise((yes, no) => { srv.on('error', no); srv.listen(port, at, () => yes({ port: srv.address().port, close: () => { for (const R of all.values()) for (const s of R.values()) s.terminate(); srv.close(); srv.closeAllConnections(); } })); });
}

/* found: called with the list of games in the house each time it changes */
module.exports = function near({ found, log = () => {}, at }) {
  let mine = null, sock = null, t = 0, ear = false, card = {}; const seen = new Map();
  const list = () => [...seen.values()].map(({ url, card }) => ({ url, ...card })), casts = () => ['255.255.255.255', '127.255.255.255', ...Object.values(os.networkInterfaces()).flat().filter(i => i && i.family === 'IPv4' && !i.internal && home(i.address)).map(i => { const a = i.address.split('.'), m = i.netmask.split('.'); return a.map((v, k) => (+v & +m[k]) | (~+m[k] & 255)).join('.'); })];
  const beat = () => { let gone = false; for (const [k, v] of seen) if (Date.now() - v.at > 5000) { seen.delete(k); gone = true; } if (gone) found(list()); if (!mine || !sock) return; const b = Buffer.from(JSON.stringify({ realmforge: 1, code: mine.code, port: mine.port, id: mine.id, card })); for (const to of new Set(casts())) sock.send(b, PORT, to, () => {}); };
  const hear = (b, from) => {
    const ip = plain(from.address); if (b.length > 1000 || !home(ip)) return; let m; try { m = JSON.parse(b); } catch (e) { return; } if (!m || m.realmforge !== 1 || !/^\d{6}$/.test(m.code) || !Number.isInteger(m.port) || m.port < 1024 || m.port > 65535 || (mine && m.id === mine.id)) return;
    const c = m.card || {}, k = String(m.id).slice(0, 40), was = seen.get(k); if (!was && seen.size > 20) return; const card = { v: +c.v || 0, n: Math.min(4, +c.n || 1), who: /^[a-z]{1,12}$/.test(c.who) ? c.who : '', st: c.st === 'play' ? 'play' : 'lobby' }, url = was && !was.url.includes('127.0.0.1') ? was.url : `ws://${ip}:${m.port}/r/${m.code}`;
    seen.set(k, { url, card, at: Date.now() }); if (!was || was.url !== url || JSON.stringify(was.card) !== JSON.stringify(card)) found(list());
  };
  const wire = () => { const want = ear || !!mine; if (want && !sock) { const s = sock = dgram.createSocket({ type: 'udp4', reuseAddr: true }); s.on('error', e => { log('the home network: ' + e.message); if (sock === s) sock = null; try { s.close(); } catch (e) { /* closed */ } }); s.on('message', hear); s.bind(PORT, () => { try { s.setBroadcast(true); } catch (e) { /* then only by address */ } beat(); }); t = setInterval(beat, 1500); } else if (!want && sock) { clearInterval(t); sock.close(); sock = null; seen.clear(); } };
  return {
    /* opens a room here. Gives its address for the game in this program */
    async open(code) { if (!/^\d{6}$/.test(code)) return null; this.close(); const r = await rooms(at); mine = { ...r, code, id: require('crypto').randomUUID() }; wire(); return `ws://127.0.0.1:${r.port}/r/${code}`; },
    close() { mine?.close(); mine = null; wire(); }, look(v) { ear = !!v; wire(); if (ear) found(list()); }, tell(c) { card = c && typeof c === 'object' ? c : {}; beat(); },
    /* may the game go there? only to its own room, or to one that was heard */
    may(url) { try { const u = new URL(url); return u.protocol === 'ws:' && ((u.hostname === '127.0.0.1' && mine && +u.port === mine.port) || [...seen.values()].some(s => new URL(s.url).host === u.host)); } catch (e) { return false; } },
  };
};
module.exports.rooms = rooms;
