// Every check, side by side. node tests/all.mjs
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const at = f => fileURLToPath(new URL(f, import.meta.url)), jobs = [['rules.mjs'], ['net.mjs'], ...[0, 1, 2, 3].map(i => ['runs.mjs', i, 4])];
const seen = {}; let bad = 0; const one = a => new Promise(r => { const c = spawn(process.execPath, [at(a[0]), ...a.slice(1)]); let s = ''; c.stdout.on('data', d => s += d); c.stderr.on('data', d => s += d); c.on('close', k => { if (k) bad++; const m = s.match(/  seen (.*)/); if (m) { for (const [q, v] of Object.entries(JSON.parse(m[1]))) seen[q] = (seen[q] || 0) + v; s = s.replace(/  seen .*\n/, ''); } console.log('== ' + a.join(' ') + '\n' + s); r(); }); });
const q = [...jobs]; await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) await one(q.shift()); }));
const { STORYLETS } = await import('../js/sim/story.js'), want = [...STORYLETS.map(s => 's:' + s.id), 'wagon:fought', 'wagon:paid', 'wagon:aside', 'guardian:stilled', 'guardian:broken', 'bridge:fallen', 'bridge:whole', 'patrol:spared', 'patrol:killed'], miss = want.filter(k => !seen[k]);
console.log(miss.length ? '  FAIL never seen in any run: ' + miss : `  ok   all ${want.length} pieces of the story turn up`); if (miss.length) bad++; console.log(bad ? 'FAILED' : 'ALL GOOD'); process.exitCode = bad ? 1 : 0;
