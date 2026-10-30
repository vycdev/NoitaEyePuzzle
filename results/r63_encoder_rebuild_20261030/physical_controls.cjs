'use strict';
const fs=require('fs'),P=require('./physical.cjs');
const W=require('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/worker621.cjs');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let rows=[];
for(const trial of [662900000,662900001,662900003,662900004]){
 let {base,core}=W.base(trial,'controls');
 for(const id of ['R_6_3','K0']){
  const p=W.packet({id,trial,stage:'controls'},base,core), enc=p.pt.map(s=>P.encode(p.key,s).out),dec=p.S.map(s=>P.decode(p.key,s));
  if(!eq(enc,p.S)||!eq(dec,p.pt))throw Error('physical discrepancy '+trial+' '+id);
  rows.push({trial,id,language:p.language,bodies:enc.length,characters:enc.flat().length,wrong_commit_detected:id==='R_6_3'&&!eq(p.S,p.pt.map(s=>P.encode(p.key,s,'commit').out)),wrong_reader_detected:!eq(p.S,p.pt.map(s=>P.encode(p.key,s,'reader').out))});
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify({status:'PASS',rows},null,2)+'\n');
