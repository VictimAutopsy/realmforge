// Works out the town's sounds on a processor of its own, so that the picture never waits for it.
import { murmur, dance } from './folk.js';
for (const [k, f] of [['far', () => murmur(true)], ['near', () => murmur(false)], ['band', dance]]) { const g = f(); let s; do s = g.next(); while (!s.done); postMessage({ k, l: s.value }, s.value.map(x => x.buffer)); }
