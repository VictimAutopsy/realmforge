// tools/story/old.mjs [commit] : do stories begun in an older version still go on to an end in this one? Without a commit: the version that was sent last.
// 160 stories are begun with the old code, stopped at different places, and carried on with the code that is here now. "broken" has to be 0, or TALE in js/tale/weaver.js goes up.
import { execSync } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), at = process.argv[2] || JSON.parse(fs.readFileSync(root + '/update/latest.json', 'utf8')).at || 'HEAD', dir = fs.mkdtempSync(os.tmpdir() + '/rf-old-');
execSync(`git archive ${at} js package.json | tar -x -C "${dir}"`, { cwd: root });
const O = await import(pathToFileURL(dir + '/js/tale/weaver.js')), N = await import('../../js/tale/weaver.js'), { HEROES } = await import('../../js/tale/cast.js'), { aim, line } = await import('../../js/tale/known.js');
let ok = 0, bad = 0;
for (let i = 0; i < 160; i++) {
  let t = O.begin(i + 1, HEROES[i % 4]), r = i * 77 + 5, n = 0, k = 0; const R = () => (r = (Math.imul(r, 1103515245) + 12345) & 0x7fffffff) / 0x7fffffff, stop = 3 + i;
  try {
    while ((!t.end || t.now) && n++ < stop) { const v = O.view(t); O.choose(t, v.o[Math.floor(R() * v.o.length)].i); }
    if (t.end) continue; t = JSON.parse(JSON.stringify(t));
    while ((!t.end || t.now) && k++ < 600) { const v = N.view(t); if (/undefined|\[object/.test(v.text + v.said)) throw Error('odd words in ' + t.now.id); aim(t, v.spot); v.who.forEach(x => { if (!line(t, x)) throw Error('no line about ' + x); }); N.choose(t, v.o[Math.floor(R() * v.o.length)].i); }
    if (!t.end) throw Error('no end'); ok++;
  } catch (e) { bad++; if (bad < 6) console.log(i, e.message, e.stack.split('\n')[1]); }
}
fs.rmSync(dir, { recursive: true, force: true }); console.log(`from ${at.slice(0, 7)}: ${ok} go on to an end, broken: ${bad}`); process.exit(bad ? 1 : 0);
