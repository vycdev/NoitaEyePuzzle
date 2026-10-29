'use strict';
// Descriptive replay of the existing 64 mechanism plants, no new plant cohort.
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname;
const W=require(ROOT+'/scripts/marathon8b_sampler_20261029.cjs');
const E=require(ROOT+'/scripts/marathon8b_encoders_20261029.cjs');
const X=require('./worker.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const mod=x=>(x%83+83)%83,hist=xs=>{const o={};for(const x of xs)o[x]=(o[x]||0)+1;return o;};
const groups={};
for(const line of fs.readFileSync(OUT+'/generated/mechanism_packets.jsonl','utf8').trim().split('\n')){
 const q=JSON.parse(line),p=W.totalEye(q.trial,.6),k=E.key(q.id,p.alphabet.length,q.trial),tr=p.pt.map(s=>X.trace(k,s));
 tr.forEach((x,i)=>R.eq(x.out,q.S[i]));const inv=[];k.L.forEach((x,i)=>inv[x]=i);
 if(!groups[q.id])groups[q.id]={runs:0,observed_sigma_onsets:[],observed_arbitrary_bijection_onsets:[],strict_law_onsets:[],sigma_censored:0,bijection_censored:0,strict_censored_ge8:0};
 const g=groups[q.id];
 for(const run of q.mechanism.runs){
  const {i,j,start,other_start,length}=run;g.runs++;
  const delta=mod(tr[j].states[other_start].z-tr[i].states[start].z);
  let lastMismatch=-1;
  for(let n=0;n<length;n++){
   R.assert(mod(tr[j].states[other_start+n].z-tr[i].states[start+n].z)===delta,'common-run phase not constant');
   if(k.L[mod(inv[q.S[i][start+n]]+delta)]!==q.S[j][other_start+n])lastMismatch=n;
  }
  const onset=lastMismatch+1;
  if(length-onset>=8)g.observed_sigma_onsets.push(onset);else g.sigma_censored++;
  if(run.onset!==null&&run.remaining>=8)g.strict_law_onsets.push(run.onset);else g.strict_censored_ge8++;
  let arbitrary=null;
  for(let at=0;at<=length-8;at++){
   const f=new Map(),rev=new Map();let ok=true;
   for(let n=at;n<length;n++){const a=q.S[i][start+n],b=q.S[j][other_start+n];
    if((f.has(a)&&f.get(a)!==b)||(rev.has(b)&&rev.get(b)!==a)){ok=false;break;}f.set(a,b);rev.set(b,a);}
   if(ok){arbitrary=at;break;}
  }
  if(arbitrary===null)g.bijection_censored++;else g.observed_arbitrary_bijection_onsets.push(arbitrary);
 }
}
for(const g of Object.values(groups))for(const name of ['observed_sigma_onsets','observed_arbitrary_bijection_onsets','strict_law_onsets']){
 const xs=g[name].sort((a,b)=>a-b);g[name]={n:xs.length,histogram:hist(xs),median:xs[Math.ceil(xs.length*.5)-1]??null};
}
fs.writeFileSync(OUT+'/ONSET_SUPPLEMENT.json',JSON.stringify({descriptive_only:true,definition:'Earliest suffix in each pre-existing maximal shared-plaintext run >=8, requiring at least8 remaining emissions. Observed sigma uses the predicted phase map; arbitrary-bijection suffix is finite empirical isomorphism and may be accidental. Strict law requires queue/alphabet-bank entry condition and guarantees all future common continuation. All three are distinct; no frozen metric changed.',encoders:groups},null,2)+'\n',{flag:'wx'});
