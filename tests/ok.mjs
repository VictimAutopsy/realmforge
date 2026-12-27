let bad = 0, n = 0; export const ok = (s, v) => { n++; if (!v) bad++; console.log((v ? '  ok   ' : '  FAIL ') + s); };
export const done = () => { console.log(`${n - bad} of ${n}`); process.exitCode = bad ? 1 : 0; };
