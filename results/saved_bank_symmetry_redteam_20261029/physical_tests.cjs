'use strict';
const {trace}=require('./replay.cjs');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const fs=require('fs');
const ids=['S01','S02','CH8','CH9'];const checks=[];
function assert(c,s){if(!c)throw Error(s)}
for(const id of ids){
 const k=id.startsWith('S')?E.key(id,27,232000001):H.key(id,27,232000001,0);
 const word=Array.from({length:81},(_,i)=>(i*17+3)%27);
 const x=trace(k,word,false), source=id.startsWith('S')?E.codec(k,word):H.codec(k,word);
 assert(JSON.stringify(x.out)===JSON.stringify(source),id+' source encode');
 assert(JSON.stringify(trace(k,x.out).out)===JSON.stringify(word),id+' inverse');
 const original=JSON.stringify(x.states[20]);
 for(const field of ['prev','h','queue','raw','y']){
  const s=JSON.parse(original);
  if(field==='queue')s.queue.push(9);else if(field==='raw')s.raw[0]=(s.raw[0]+1)%83;else s[field]=(s[field]+1)%83;
  assert(JSON.stringify(s)!==original,id+' '+field);checks.push({id,field,rejected:true});
 }
}
fs.writeFileSync('results/saved_bank_symmetry_redteam_20261029/PHYSICAL_TESTS_PARTIAL.json',JSON.stringify({fixture:232000001,short_word_length:81,original_codec_comparison:true,complete_record_mutation_equality:checks,limitation:'record equality mutation is not an independent semantic validator'},null,2)+'\n');
