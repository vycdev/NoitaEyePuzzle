'use strict';
const fs=require('fs');
const fixed=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs');
const o3=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/worker.cjs');
const special=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/encoders.cjs');
for(const line of fs.readFileSync(0,'utf8').trim().split('\n')){
 const p=JSON.parse(line),fn=p._cohort==='O3'?o3.codec:p._cohort==='Q4'||p._cohort==='TS4'?special.codec:fixed.codec;
 const out=p.pt.map(x=>{const z=fn(p.key,x);return z.out||z});
 const back=p.S.map(x=>{const z=fn(p.key,x,true);return z.out||z});
 if(JSON.stringify(out)!==JSON.stringify(p.S)||JSON.stringify(back)!==JSON.stringify(p.pt))throw Error('codec mismatch');
 process.stdout.write(JSON.stringify({cohort:p._cohort,trial:p.trial,characters:p.pt.flat().length})+'\n');
}
