// How messages travel between machines. Two friends first meet in a room (server/worker.js on the internet, desktop/near.js in the house), which hands
// their messages on. From there they try to reach each other directly, which is quicker. Where that fails, the room goes on carrying them.
// A Line is one friend. What is `sent` arrives, once and in order, whichever way it goes. What is `quick` arrives soon or not at all.
const TE = new TextEncoder(), TD = new TextDecoder(), MOST = 2e6, now = () => performance.now();
async function squeeze(b) { return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer()); }
async function spread(b) { const r = new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(), l = []; let n = 0; for (;;) { const { done, value } = await r.read(); if (done) break; if ((n += value.length) > MOST) { r.cancel(); throw new Error('too big'); } l.push(value); } const o = new Uint8Array(n); n = 0; for (const c of l) { o.set(c, n); n += c.length; } return o; }
const SURE = 1, QUICK = 2, WIRE = 3;

export class Line {
  /** carry(bytes): through the room; false when the room cannot be reached. first: does this side begin the talk about a direct way? */
  constructor(carry, { first = false, stun = [], direct = true } = {}) {
    this.carry = carry; this.out = 0; this.in = 0; this.kept = new Map(); this.held = new Map(); this.rtt = 0; this.heard = now(); this.born = now(); this.shut = false; this.on = () => { }; this.sentB = this.gotB = 0; this.wires = [];
    this.beat = setInterval(() => { this.quick({ k: 'ping', t: Math.round(now()) }); if (this.kept.size && now() - (this.stir || 0) > 1500) this.again(); }, 500);
    if (direct && globalThis.RTCPeerConnection) try { this.reach(first, stun); } catch (e) { this.pc = null; }
  }
  // ---- the direct way
  reach(first, stun) {
    const pc = this.pc = new RTCPeerConnection({ iceServers: stun.length ? [{ urls: stun }] : [] }); this.wait = [];
    const take = c => { c.binaryType = 'arraybuffer'; c.onmessage = e => this.take(new Uint8Array(e.data)); if (c.label === 's') this.cs = c; else this.cq = c; c.onclose = () => this.again(); };
    take(pc.createDataChannel('s', { negotiated: true, id: 1 })); take(pc.createDataChannel('q', { negotiated: true, id: 2, ordered: false, maxRetransmits: 0 }));
    pc.onicecandidate = e => { if (e.candidate) this.wire({ c: e.candidate.toJSON() }); }; pc.oniceconnectionstatechange = () => { const down = ['disconnected', 'failed', 'closed'].includes(pc.iceConnectionState); if (down && !this.down) { this.down = true; this.again(); } else if (!down) this.down = false; };
    if (first) pc.createOffer().then(o => pc.setLocalDescription(o)).then(() => this.wire({ d: pc.localDescription.toJSON() })).catch(() => 0);
  }
  wire(o) { if (!this.shut) this.carry(this.pack(WIRE, TE.encode(JSON.stringify(o)))); }
  async wired(o) { const pc = this.pc; if (!pc || !o) return; try { if (o.d) { await pc.setRemoteDescription(o.d); if (o.d.type === 'offer') { await pc.setLocalDescription(await pc.createAnswer()); this.wire({ d: pc.localDescription.toJSON() }); } for (const c of this.wait.splice(0)) await pc.addIceCandidate(c).catch(() => 0); } else if (o.c) { if (pc.remoteDescription) await pc.addIceCandidate(o.c); else if (this.wait.length < 60) this.wait.push(o.c); } } catch { /* then the room carries on */ } }
  get straight() { return !!this.cs && this.cs.readyState === 'open' && this.cq.readyState === 'open' && !this.down; }
  // ---- sending. [kind, squeezed?, number (4), how far I have heard (4), ...]
  pack(kind, b, n = 0, z = 0) { const o = new Uint8Array(b.length + 10), v = new DataView(o.buffer); o[0] = kind; o[1] = z; v.setUint32(2, n); v.setUint32(6, this.in); o.set(b, 10); return o; }
  go(kind, b) { if (this.shut) return; this.sentB += b.length; if (this.straight) try { (kind === QUICK ? this.cq : this.cs).send(b); return; } catch { /* the other way */ } this.carry(b); }
  async body(o) { const b = TE.encode(JSON.stringify(o)); return b.length < 400 ? [b, 0] : [await squeeze(b), 1]; }
  async send(o) { const n = ++this.out, p = this.body(o); this.kept.set(n, null); const [b, z] = await p; if (this.shut) return; this.kept.set(n, [b, z]); this.stir = now(); this.go(SURE, this.pack(SURE, b, n, z)); }
  async quick(o) { const [b, z] = await this.body(o); this.go(QUICK, this.pack(QUICK, b, 0, z)); }
  /** whatever the other one has not said they have, once more */
  again() { if (this.shut) return; this.stir = now(); for (const [n, l] of this.kept) if (l) this.go(SURE, this.pack(SURE, l[0], n, l[1])); }
  // ---- hearing
  async take(b) {
    if (this.shut || b.length < 10 || b.length > MOST) return; const v = new DataView(b.buffer, b.byteOffset, b.length), kind = b[0], z = b[1], n = v.getUint32(2), ack = v.getUint32(6), raw = b.slice(10); this.heard = now(); this.gotB += b.length; for (const k of this.kept.keys()) if (k <= ack) this.kept.delete(k);
    if (kind === SURE && (n <= this.in || this.held.has(n) || n > this.in + 5000)) return; let o; try { o = JSON.parse(TD.decode(z ? await spread(raw) : raw)); } catch { return; } if (this.shut || !o || typeof o !== 'object') return;
    if (kind === WIRE) return this.wired(o); if (kind === QUICK) { if (o.k === 'ping') return this.quick({ k: 'pong', t: o.t }); if (o.k === 'pong') { const r = now() - o.t; if (r >= 0 && r < 1e4) this.rtt = this.rtt ? this.rtt * .8 + r * .2 : r; return; } return this.on(o); }
    if (kind !== SURE) return; this.held.set(n, o); while (this.held.has(this.in + 1)) { const m = this.held.get(++this.in); this.held.delete(this.in); this.on(m); if (this.shut) return; }
  }
  /** how long nothing at all has come, in seconds */
  get silent() { return (now() - this.heard) / 1000; }
  end() { if (this.shut) return; this.shut = true; clearInterval(this.beat); try { this.pc?.close(); } catch { /* closed */ } this.kept.clear(); this.held.clear(); }
}

/** the door to a room. It opens again by itself when it falls shut, for as long as one wants to be there */
export class Door {
  constructor(url, { host = false, line = {}, met, state = () => { } }) { Object.assign(this, { url, host, line, met, state }); this.lines = new Map(); this.tries = 0; this.open(); }
  open() {
    let s; try { s = this.s = new WebSocket(this.url + (this.host ? '?host=1' : '')); } catch { this.no('silent'); return; } s.binaryType = 'arraybuffer'; const late = setTimeout(() => s.close(), 9000);
    s.onmessage = e => {
      if (typeof e.data === 'string') { if (e.data === '.') return; let m; try { m = JSON.parse(e.data); } catch { return; } if (m.k === 'you') { clearTimeout(late); this.in = true; this.tries = 0; this.state('open'); } else if (m.k === 'put out') { this.shut = true; this.end(); this.state('put out'); } else if (m.k === 'in') this.come(m.n); else if (m.k === 'out') { const l = this.lines.get(m.n); if (l && !l.straight) { l.end(); this.lines.delete(m.n); l.left?.(); } } return; }
      const b = new Uint8Array(e.data); if (b.length > 1) this.lines.get(b[0])?.take(b.subarray(1));
    };
    s.onclose = e => { clearTimeout(late); if (this.s !== s || this.shut) return; this.in = false; const why = { 4001: 'put out', 4004: 'none', 4009: 'taken', 4010: 'full', 4029: 'often' }[e.code]; if (why && !(this.host && why === 'taken' && this.was)) return this.no(why); this.no(why || 'silent', this.was); }; this.pulse ||= setInterval(() => { if (this.in) try { this.s.send('.'); } catch { /* closing */ } }, 20000);
  }
  /** shut. again: one was in there before, so it is worth trying on */
  no(why, again) { if (again && ++this.tries < 30) { setTimeout(() => { if (!this.shut) this.open(); }, Math.min(5000, 400 * 1.6 ** this.tries)); return; } this.state(why); }
  come(n) { this.was = true; const old = this.lines.get(n); if (old) { if (old.straight) return; old.end(); old.left?.(); } const head = this.host ? n : 0, l = new Line(b => { if (!this.in || this.s.readyState !== 1 || this.s.bufferedAmount > 5e5) return false; const o = new Uint8Array(b.length + 1); o[0] = head; o.set(b, 1); this.s.send(o); return true; }, { first: !this.host, ...this.line }); this.lines.set(n, l); this.met(l, n); }
  putOut(l) { for (const [n, q] of this.lines) if (q === l) { l.end(); this.lines.delete(n); try { this.s.send(JSON.stringify({ k: 'put out', n })); } catch { /* gone */ } } }
  end() { this.shut = true; clearInterval(this.pulse); for (const l of this.lines.values()) l.end(); this.lines.clear(); try { this.s.close(1000); } catch { /* closed */ } }
}
/** six digits nobody can guess from the last ones */
export const digits = () => String(crypto.getRandomValues(new Uint32Array(1))[0] % 1000000).padStart(6, '0');
