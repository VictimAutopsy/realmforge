// tools/story/print.mjs : one whole campaign, just as the player reads it. node tools/story/print.mjs <seed> <rhea|idris|lyra|bram> > somewhere.txt (some 3,000 lines)
import * as W from '../../js/tale/weaver.js';
const seed=+process.argv[2]; let t=W.begin(seed,process.argv[3]),r=seed*77+5,n=0;const R=()=>{r=(Math.imul(r,1103515245)+12345)&0x7fffffff;return r/0x7fffffff};let o='';
while(!t.end||t.now){const v=W.view(t);
if(t.now.far){const f=t.now.far;o+=`\n\n======== NEW CHAPTER: ${v.piece} — ${v.q||''}\n[the story so far] ${f.was}\n[now] ${f.now.join('\n')}\n${f.know.length?'[what you know]\n'+f.know.map(x=>' - '+(typeof x==='string'?x:JSON.stringify(x))).join('\n'):''}\n`}
if(v.task)o+=`\n(You chose: ${v.did}) ${v.text}\nTO MANAGE: ${v.task}\n`;else o+=`\n---- PAGE ${++n} {${t.now.id||t.now.k}} place: ${v.land}${v.spot?' · '+v.spot:''} — title: ${v.n||''}\n${v.lead||''}\n${v.text}\n${v.ask||''}\n${v.o.map(x=>`   ( ) ${x.s}${x.h?` — ${x.h}`:''}`).join('\n')}\n`;
const c=v.o[v.task?(R()<.35?1:0):Math.floor(R()*v.o.length)];o+=`>>> ${c.s}\n`;W.choose(t,c.i);
if(t.out)o+=`[WHAT CAME OF IT]\n${t.out.said}\n${t.out.fx.map(x=>'   * '+x[1]).join('\n')}${t.out.late?'\n   [In the meantime] '+t.out.late:''}\n`}
o+=`\nTHE END: ${JSON.stringify(t.end).slice(0,3000)}\n`; process.stdout.write(o);
