'use strict';
// Post-discrepancy synthetic-only preparation. Never reads census outputs or packets.
const fs=require('fs'),crypto=require('crypto');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const {trace}=require('./replay.cjs');const {secondary,equal}=require('./census.cjs');
const mod=x=>(x%83+83)%83;
function cyclic(L,delta){let m=Array(83);for(let i=0;i<83;i++)m[L[i]]=L[mod(i+delta)];return m}
function phase(s,id){return mod(s.h+(id==='S02'?s.token:id==='CH9'?7*s.last+11*s.second:0))}
function context(s,id){return id==='S01'?JSON.stringify(s.queue):id==='S02'?s.token:id==='CH8'?s.last:JSON.stringify([s.last,s.second])}
function evaluate(a,b,k){
 let delta=mod(phase(b[0],k.id)-phase(a[0],k.id)),m=cyclic(k.L,delta);
 const rows=a.map((x,i)=>{const y=b[i];return {context:context(x,k.id)===context(y,k.id),phase:phase(x,k.id)===phase(y,k.id),raw:x.raw.every((f,j)=>m[f]===y.raw[j]),omission:m[x.prev]===y.prev,bank:x.bank.every((f,j)=>m[f]===y.bank[j])}});
 let first=rows.findIndex(x=>!x.bank);if(first<0)first=null;
 let newSuffix=null;for(let i=0;i<a.length;i++){const mm=cyclic(k.L,mod(phase(b[i],k.id)-phase(a[i],k.id)));if(a.slice(i).every((x,j)=>x.bank.every((v,z)=>mm[v]===b[i+j].bank[z]))){newSuffix=i;break}}
 let p={},q={},arrow=null;for(let i=0;i<a.length;i++){let x=a[i].y,y=b[i].y;if((x in p&&p[x]!==y)||(y in q&&q[y]!==x)){arrow=i;break}p[x]=y;q[y]=x}
 return {delta,first,newSuffix,arrow,rows};
}
let rng=232000000;function rnd(n){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng%n}
let witnesses={},mutations={},attempts={};
for(const id of ['S01','S02','CH8','CH9']){
 const k=id[0]==='S'?E.key(id,27,232000004):H.key(id,27,232000004,0);
 let found={};
 for(let attempt=0;attempt<700;attempt++){
  let h1=Array.from({length:20},()=>rnd(27)),h2=Array.from({length:20},()=>rnd(27)),suffix=Array.from({length:35},()=>rnd(27));
  if(attempt===0)h2=h1.slice();
  let p=h1.concat(suffix),q=h2.concat(suffix);let A=trace(k,p,false), B=trace(k,q,false),a=A.states.slice(20),b=B.states.slice(20),r=evaluate(a,b,k);
  if(!equal(A.states,secondary(k,p))||!equal(B.states,secondary(k,q)))throw Error('state mismatch '+id);
  if(!equal(trace(k,A.out).out,p)||!equal(trace(k,B.out).out,q))throw Error('physical mismatch '+id);
  const flags={preserving:r.first===null,breaking:r.first!==null,visited_only:r.arrow===null&&r.first!==null,context_without_covariance:r.rows.some(x=>x.context&&!x.raw),omission_obstruction:r.rows.some(x=>x.raw&&!x.omission),different_phase:r.rows.some(x=>!x.phase),incompatible_context:r.rows.some(x=>!x.context),new_map_suffix:r.first!==null&&r.newSuffix!==null,no_qualifying_suffix:r.newSuffix===null,different_queues:id==='S01'&&a.some((x,i)=>!equal(x.queue,b[i].queue))};
  for(const [f,on] of Object.entries(flags))if(on&&!found[f])found[f]={attempt,prefix_a:h1,prefix_b:h2,suffix,delta:r.delta,first_bank_failure:r.first,first_arrow_conflict:r.arrow,new_map_suffix:r.newSuffix,first_matching_tick:r.rows.findIndex(x=>f==='context_without_covariance'?x.context&&!x.raw:f==='omission_obstruction'?x.raw&&!x.omission:f==='different_phase'?!x.phase:f==='incompatible_context'?!x.context:false)};
  if(attempt===0){
   let correct=secondary(k,p),rejections={};for(const [field,t] of [['prev',20],['h',20],['raw',20],['y',20],...(id==='S01'?[['queue',20]]:[])]){
    let altered=JSON.parse(JSON.stringify(A.states)),v=altered[t];
    if(field==='queue')v.queue[0]=v.queue[0]===0?1:0;else if(field==='raw')v.raw[0]=mod(v.raw[0]+1);else v[field]=mod(v[field]+1);
    rejections[field]=!equal(correct,altered);if(!rejections[field])throw Error('mutation accepted '+id+'/'+field);
   }mutations[id]=rejections;
  }
 }
 witnesses[id]=found;attempts[id]=700;
}
let out={scope:'fresh synthetic controls only; not a saved-cohort regrade',seed_namespace:232000000,attempts,witnesses,mutations,limits:'Context, effective phase, omission and cyclic labels are kept separate. These finite witnesses are not a proof for future trajectories; the S01 queue mutation is checked against a complete independently reconstructed record.'};
fs.writeFileSync('results/saved_bank_symmetry_redteam_20261029/SYNTHETIC_FOLLOWUP_232.json',JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(Object.fromEntries(Object.entries(witnesses).map(([k,v])=>[k,Object.keys(v)]))));
