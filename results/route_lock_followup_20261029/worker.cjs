'use strict';
// Task-owned orchestration. Imported production sampler/codecs/detector are unchanged.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),SCRIPTS=ROOT+'/scripts/';
const W=require(SCRIPTS+'marathon8b_sampler_20261029.cjs');
const E=require(SCRIPTS+'marathon8b_encoders_20261029.cjs');
const K=require(SCRIPTS+'marathon8b_deckkeys_20261029.cjs');
const D=require(SCRIPTS+'marathon8b_detector_20261029.cjs');
const Deck=require(SCRIPTS+'card_redteam_20261029.cjs');
const R=require(SCRIPTS+'related_text_models_20261025.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],ids=()=>Array.from({length:83},(_,i)=>i);
const mod=x=>(x%83+83)%83,sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function source(trial,arm){
 const p=W.totalEye(trial,arm==='D1'?1.2:.6);
 if(arm!=='D2')return {...p,arm};
 const r=R.A.rng(202610298902+trial*163),pt=p.pt.map(s=>s.slice()),doses=[];
 for(let i=0;i<9;i++){
  const length=25+r.below(6),lag=28+r.below(8),at=OPEN[i]+1+r.below(pt[i].length-OPEN[i]-length-lag);
  doses.push({body:i,at,length,lag,destination:at+lag});
 }
 // Forward causal copy also makes an exact repeat when length > lag (overlap <=2).
 for(const e of doses){for(let t=0;t<e.length;t++)pt[e.body][e.destination+t]=pt[e.body][e.at+t];
  R.eq(pt[e.body].slice(e.at,e.at+e.length),pt[e.body].slice(e.destination,e.destination+e.length));}
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {...p,pt,arm,doses};
}
function trace(k,pt){
 const inv=[];k.L.forEach((x,i)=>inv[x]=i);const pr=[];k.P.forEach((x,i)=>pr[x]=i);
 let h=k.h,prev=-1,queue=[],locks=0,token=0;const out=[],states=[];
 for(const a of pt){
  const order=ids();
  if(k.id==='S01')order.sort((x,y)=>Number(!!(locks&(1<<(x%8))))-Number(!!(locks&(1<<(y%8))))||pr[x]-pr[y]);
  else order.sort((x,y)=>mod(x-token)-mod(y-token));
  const z=k.id==='S02'?mod(h+token):h;
  states.push({h,z,prev,previous_normalized:prev<0?-1:mod(inv[prev]-z),locks,queue:[...Array(3-queue.length).fill(-1),...queue],token,
   // Full alphabet bank before labels, in phase-normalized coordinates.
   bank:order.map(x=>mod(x+h-z)).filter(x=>prev<0||x!==mod(inv[prev]-z)).slice(0,k.A)});
  const bank=order.map(x=>k.L[mod(x+h)]).filter(x=>x!==prev),y=bank[a];out.push(y);
  if(k.id==='S01'){
   const route=a%8;queue.push((locks&(1<<route))?-1:route);if(queue.length>3)queue.shift();locks=0;
   for(const q of queue)if(q>=0)locks|=(1<<q)|(1<<((q+1)%8))|(1<<((q+7)%8));
  }else token=mod(token+(a===k.A-1?-1:1)*(a+1));
  h=mod(h+k.step[a]);prev=y;
 }
 return {out,states};
}
function mechanism(k,p,S,H){
 const tr=p.pt.map(s=>trace(k,s));tr.forEach((q,i)=>R.eq(q.out,S[i]));
 const inv=[];k.L.forEach((x,i)=>inv[x]=i);
 const rows=[],runs=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function conditions(i,u,j,v){const a=tr[i].states[u],b=tr[j].states[v];return (k.id==='S02'||eq(a.queue,b.queue))&&eq(a.bank,b.bank);}
 function sigma(i,u,j,v,x){const delta=mod(tr[j].states[v].z-tr[i].states[u].z);return k.L[mod(inv[x]+delta)];}
 for(const h of H){
  const same=p.pt[h.i].slice(h.start,h.end).every((a,t)=>a===p.pt[h.j][h.other_start+t]);
  const law=same&&conditions(h.i,h.start,h.j,h.other_start);
  const cyclic=h.arrows.every(([a,b])=>sigma(h.i,h.start,h.j,h.other_start,a)===b);
  if(law)R.assert(cyclic,'proved law contradicted');
  // Same plaintext tails of a canonical maximal detected window are separate.
  let common=0;for(let n=h.length-1;n>=0&&p.pt[h.i][h.start+n]===p.pt[h.j][h.other_start+n];n--)common++;
  let tail=null;
  if(common){const u=h.end-common,v=h.other_end-common;
   for(let n=0;n<common;n++)if(conditions(h.i,u+n,h.j,v+n)){
    R.assert(S[h.i].slice(u+n,h.end).every((a,t)=>sigma(h.i,u+n,h.j,v+n,a)===S[h.j][v+n+t]),'tail law');
    tail={common_length:common,onset:n,remaining:common-n};break;
   }
  }
  rows.push({i:h.i,j:h.j,start:h.start,other_start:h.other_start,length:h.length,exact_plaintext:same,law,cyclic,tail});
 }
 // Every maximal same-plaintext run across body pairs, >=8; all offsets, no selection by output.
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let off=1-p.pt[i].length;off<p.pt[j].length;off++){
  let start=null;const lo=Math.max(OPEN[i]+1,OPEN[j]+1-off,0,-off),hi=Math.min(p.pt[i].length,p.pt[j].length-off);
  for(let t=lo;t<=hi;t++){
   const same=t<hi&&p.pt[i][t]===p.pt[j][t+off];if(same&&start===null)start=t;
   if(!same&&start!==null){const length=t-start;if(length>=8){let onset=null;for(let n=0;n<length;n++)if(conditions(i,start+n,j,start+off+n)){onset=n;break;}
    if(onset!==null)R.assert(S[i].slice(start+onset,t).every((a,v)=>sigma(i,start+onset,j,start+off+onset,a)===S[j][start+off+onset+v]),'shared run law');
    runs.push({i,j,start,other_start:start+off,length,onset,remaining:onset===null?0:length-onset});}start=null;}
  }
 }
 return {rows,runs,trace_characters:1027};
}
function packet(q){
 if(q.historical)return require(SCRIPTS+'marathon8b_worker_20261029.cjs').packet({id:q.id,trial:q.trial,source:'default'});
 const p=source(q.trial,q.arm||'default'),A=p.alphabet.length;
 const key=['m8','full'].includes(q.id)?K.makeKey(q.id==='m8'?8:'full',A,q.trial):E.key(q.id,A,q.trial);
 const codec=['m8','full'].includes(q.id)?Deck.deckCodec:E.codec;
 const S=p.pt.map(s=>codec(key,s));S.forEach((s,i)=>R.eq(codec(key,s,true),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,j)=>!j||x!==s[j-1])),'double');
 const H=D.detect(S).canonical;
 const out={...q,S,H,key_hash:sha(key),source_sha:sha(p.pt),roundtrip_characters:1027,language:q.trial%9<3?'en':'fi',book:p.book,
  source_events:p.events.map(e=>({body:e.body,at:e.at,length:e.tokens.length})),dose_events:p.doses?.map(({tokens,...e})=>e)||[],optional_count:p.optional_count};
 if(q.mechanism)out.mechanism=mechanism(key,p,S,H);
 return out;
}
if(require.main===module){const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if(i%64===0)process.stderr.write(JSON.stringify({done:i,total:jobs.length})+'\n');}fs.closeSync(fd);}
module.exports={source,trace,mechanism,packet};
