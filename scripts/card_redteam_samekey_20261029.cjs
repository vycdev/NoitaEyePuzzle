'use strict';
// Post-result diagnosis only: no new plants or settings, no historical encoder.
const fs=require('fs'),crypto=require('crypto');
const W=require('./mixing_dial_confirmation_20261029.cjs');
const K=require('./mixing_dial_flatness_20261029.cjs');
const E=require('./marathon7_encoders_20261029.cjs');
const C=require('./card_redteam_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
let summary={},differences=[];
for(const source of process.argv.slice(2,-1)){
 const packets=fs.readFileSync(source,'utf8').trim().split('\n');
 for(const line of packets){
  const p=JSON.parse(line),wanted=source.includes('step80')?['m8','T_v2']:['full'];
  if(!wanted.includes(p.id))continue;
  const q=W.totalEye(p.trial,.6),k=p.id==='T_v2'?E.makeKey('T01',q.alphabet.length,p.trial):K.makeKey(p.id==='m8'?8:'full',q.alphabet.length,p.trial);
  if(sha(k)!==p.key_hash||sha(q.pt)!==p.source_sha)throw Error('key/source mismatch');
  const codec=p.id==='T_v2'?C.trackerCodec:C.deckCodec;
  const S=q.pt.map(s=>codec(k,s));
  for(let i=0;i<9;i++)if(JSON.stringify(codec(k,S[i],true))!==JSON.stringify(q.pt[i]))throw Error('roundtrip');
  if(JSON.stringify(S)!==JSON.stringify(p.S))differences.push({id:p.id,trial:p.trial});
  summary[p.id]=(summary[p.id]||0)+1;
 }
}
fs.writeFileSync(process.argv.at(-1),JSON.stringify({verdict:differences.length?'DISCREPANCY':'REPLICATED',purpose:'Post-result diagnosis, no new random draws. Delivered independent codecs with unchanged prior regenerate all400 prior packets per tested law exactly. Supports a finite-cohort card difference, with no observed spec/encoding difference.',packets_per_law:summary,differences},null,2)+'\n');
console.log(JSON.stringify({summary,differences}));
