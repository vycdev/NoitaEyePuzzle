'use strict';
const path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..');
const E=require('./encoders.cjs'),TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs'),T121=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function source(trial){const p=Q.source(trial,'A'),b=Books.load()[trial%9],r=E.rng('source','TB3',trial);
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=p.pt.map(s=>s.slice()),edits=[];
  for(const f of T121.forks()){const members=f.children[r.below(f.children.length)],at=f.fork+1,L=3,start=r.below(b.text.length-L+1),tokens=Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x));for(const i of members)pt[i].splice(at,L,...tokens);edits.push({...f,members,at,L,start,tokens});}
  if(JSON.stringify(tree(pt))===JSON.stringify(R.PREFIX))return {...p,pt,edits,attempts:attempt};
 }throw Error('source cap');}
function from(q,p,k){
 const S=[],trace=[];for(const input of p.pt){const z=q.id==='TB3'?TC.codec(k,input):E.codec(k,input);R.eq(q.id==='TB3'?TC.codec(k,z.out,true).out:E.codec(k,z.out,true).out,input);S.push(z.out);trace.push({guards:z.guards,handoffs:z.resets||0,restoration_swaps:z.restorationSwaps||0});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 return {...q,S,pt:p.pt,key:k,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},H:D.detect(S).canonical,trace,source_hash:sha(p.pt),key_hash:sha(k),book:p.book,language:q.trial%9<3?'en':'fi',edits:p.edits,structural_attempts:p.attempts,rejections:{opening_tree:p.attempts-1,doubles:0},roundtrip_characters:1027};
}
function group(q){const p=source(q.trial),base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},p.alphabet.length);
 return ['WH8','WH2','TB3'].map(id=>from({...q,id},p,id==='TB3'?{...base,id}:E.key(id,base,q.trial)));}
function savedGroup(q,s){const p={pt:s.pt,book:s.book,edits:s.edits,attempts:s.structural_attempts},k={...s.key};return ['WH8','WH2','TB3'].map(id=>{
 const z=id==='WH8'?{...k,id,restore_sites:k.guard_order.filter(p=>k.F.includes(p)).slice(0,8).sort((a,b)=>a-b)}:id==='WH2'?k:{...TC.makeKey({m:16,level:3,c:.015673386,trial:s.trial},s.key.read.length),id};return from({...q,id,trial:s.trial},p,z);});}
module.exports={group,source,savedGroup,from};
