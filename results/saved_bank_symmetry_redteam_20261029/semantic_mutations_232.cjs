'use strict';
// Synthetic complete-record validator; recomputes the consumed state inputs.
const fs=require('fs'), {trace}=require('./replay.cjs');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs'),H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const mod=x=>(x%83+83)%83,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function banks(k,s){
 let order=Array.from({length:83},(_,i)=>i),locks=0;
 if(k.id==='S01'){
  for(const q of s.queue)if(q>=0)for(const d of [-1,0,1])locks|=1<<((q+d+8)%8);
  let pr=[];k.P.forEach((x,i)=>pr[x]=i);order.sort((x,y)=>((locks>>>(x%8))&1)-((locks>>>(y%8))&1)||pr[x]-pr[y]);
 }else if(k.id==='S02')order.sort((x,y)=>mod(x-s.token)-mod(y-s.token));
 else {order=k.order.slice();if(k.id==='CH8')order=order.map(x=>k.charts[s.last][x])}
 const offset=s.h+(k.id==='CH9'?7*s.last+11*s.second:0),raw=order.map(x=>k.L[mod(x+offset)]),bank=raw.filter(x=>x!==s.prev).slice(0,k.A);
 return {raw,bank,locks};
}
function valid(k,s,previous){let b=banks(k,s);return s.prev===previous.y&&eq(s.raw,b.raw)&&eq(s.bank,b.bank)&&s.y===b.bank[s.a]&&(k.id!=='S01'||s.locks===b.locks)}
const result={};
for(const id of ['S01','S02','CH8','CH9']){
 const k=id[0]==='S'?E.key(id,27,232000005):H.key(id,27,232000005,0);
 const word=Array.from({length:80},(_,i)=>(i*11+5)%27), states=trace(k,word,false).states;
 let i=20,s=states[i],previous=states[i-1];if(!valid(k,s,previous))throw Error('baseline '+id);
 let checks={};
 for(const field of ['prev','h','raw','y',...(id==='S01'?['queue']:[])]){
  let x=JSON.parse(JSON.stringify(s));
  if(field==='prev')x.prev=x.raw[0]===s.prev?x.raw[1]:x.raw[0];
  else if(field==='raw')x.raw[0]=mod(x.raw[0]+1);
  else if(field==='queue'){
   let candidate=null;for(let j=0;j<x.queue.length&&!candidate;j++)for(let q=-1;q<8;q++){let z=JSON.parse(JSON.stringify(x));z.queue[j]=q;if(!eq(banks(k,z).raw,s.raw)){candidate=z;break}}
   if(!candidate)throw Error('no consumed queue mutation');x=candidate;
  }else x[field]=mod(x[field]+1);
  checks[field]={rejected:!valid(k,x,previous),changed_recomputed_raw:!eq(banks(k,x).raw,s.raw),changed_recomputed_bank:!eq(banks(k,x).bank,s.bank)};
  if(!checks[field].rejected)throw Error('accepted mutation '+id+'/'+field);
 }
 result[id]=checks;
}
fs.writeFileSync('results/saved_bank_symmetry_redteam_20261029/SEMANTIC_MUTATIONS_232.json',JSON.stringify({status:'PASS',fixture:232000005,description:'Validator derives raw bank, puncture and emitted face from mutated consumed pre-state and checks previous output continuity. Queue mutation chosen to change raw bank.',result},null,2)+'\n');console.log(JSON.stringify(result));
