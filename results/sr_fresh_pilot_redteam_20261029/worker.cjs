'use strict';
// The pinned public source/base-key factory and pinned descriptive measurement.
const fs=require('fs');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const T=require(root+'/results/tc_late_onset_20261029/worker.cjs');
const D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const Q=require(root+'/scripts/s2_robust_null_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const Books=require(root+'/scripts/repetition_structure_20261029.cjs');
let mode=process.argv[2], input=fs.readFileSync(0,'utf8').trim().split('\n');
for(const line of input){if(!line)continue;let x=JSON.parse(line), out;
 if(mode==='source') {out=T.packet({id:'TB3',trial:x.trial,m:16,level:3,c:.015673386,stage:'step218'});out.original_pt=Q.source(x.trial,'A').pt;const book=Books.load()[x.trial%9];out.edit_source_match=out.edits.every(e=>JSON.stringify(Array.from(book.text.slice(e.start,e.start+e.L),c=>book.alphabet.indexOf(c)))===JSON.stringify(e.tokens));}
 else if(mode==='score') out={H:D.detect(x.S).canonical, values:{...Q.measure(x.S),...B.measure(x.S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])}};
 else throw Error('bad mode');
 process.stdout.write(JSON.stringify(out)+'\n');
}
