'use strict';
const root='/Users/vycdev/code/NoitaEyePuzzle';
const W=require(root+'/scripts/mixing_dial_confirmation_20261029.cjs');
const R=require(root+'/scripts/related_text_models_20261025.cjs');
const K=require(root+'/scripts/mixing_dial_flatness_20261029.cjs');
const C=require(root+'/scripts/card_redteam_20261029.cjs');
const E=require(root+'/scripts/marathon7_encoders_20261029.cjs');
const T=require(root+'/scripts/t01_tracker_followup_20261029.cjs');
const BE=require(root+'/results/return_onset_20261029/worker.cjs');
const fs=require('fs');
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));let fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){
 let p=W.totalEye(q.trial,.6), b=q.source==='BE3'?BE.blockEdit({trial:q.trial,m:8,L:3}):null;
 let pt=b?b.pt:p.pt, A=p.alphabet.length;
 if(!eq(tree(pt),R.PREFIX)) throw Error('source tree');
 for(const law of ['T_v2','m8','m16']){
  let key=law==='T_v2'?E.makeKey('T01',A,q.trial):K.makeKey(+law.slice(1),A,q.trial);
  let codec=law==='T_v2'?(s,d)=>T.tracker(key,s,'T_v2',d):(s,d)=>C.deckCodec(key,s,d);
  let S=pt.map(s=>codec(s,false));
  if(!eq(tree(S),R.PREFIX)||!eq(S.map(s=>s.length),R.LENGTHS)||S.some(s=>s.some((v,i)=>i&&v===s[i-1]))||S.some((s,i)=>!eq(codec(s,true),pt[i])))throw Error('construction');
  fs.writeSync(fd,JSON.stringify({source:q.source,trial:q.trial,law,language:q.trial%9<3?'EN':'FI',book:p.book,pt,key,S,attempts:b?b.structural_attempts:1,rejections:b?b.rejections:null})+'\n');
 }
}
fs.closeSync(fd);
