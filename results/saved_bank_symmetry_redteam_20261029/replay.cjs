'use strict';
// Step 232 independent physical replay. Only pure key factories are shared.
const fs=require('fs'), crypto=require('crypto');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mod=x=>(x%83+83)%83;
function trace(k,input,dec=true){
 let prev=-1,h=k.h,queue=[],token=0,last=0,second=0,out=[],states=[];
 const pr=[]; if(k.P)k.P.forEach((v,i)=>pr[v]=i);
 for(const v of input){
  let order=Array.from({length:83},(_,i)=>i), locks=0;
  for(const q of queue) if(q>=0) for(const z of [q,(q+1)%8,(q+7)%8]) locks|=1<<z;
  if(k.id==='S01') order.sort((x,y)=>Number(!!(locks&(1<<(x%8))))-Number(!!(locks&(1<<(y%8))))||pr[x]-pr[y]);
  else if(k.id==='S02')order.sort((x,y)=>mod(x-token)-mod(y-token));
  else {order=k.order.slice(); if(k.id==='CH8') order=order.map(x=>k.charts[last][x]);}
  let shift=h+(k.id==='CH9'?7*last+11*second:0);
  const raw=order.map(x=>k.L[mod(x+shift)]),bank=raw.filter(x=>x!==prev).slice(0,k.A);
  const a=dec?bank.indexOf(v):v; if(a<0||a>=k.A)throw Error('illegal bank '+k.id);
  const y=bank[a]; states.push({raw,bank,prev,h,queue:queue.slice(),locks,token,last,second,a,y}); out.push(dec?a:y);
  if(k.id==='S01'){let route=a%8;queue.push(locks&(1<<route)?-1:route);if(queue.length>3)queue.shift();}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-1:1)*(a+1));
  h=mod(h+(k.step||k.weights)[a]); second=last;last=a;prev=y;
 }
 return {out,states};
}
function main(){
 const dir='results/saved_bank_symmetry_redteam_20261029/';
 const sel=JSON.parse(fs.readFileSync('results/saved_bank_symmetry_census_20261029/SELECTOR.json'));
 const paths=['/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon8b_20261029/generated/b_main_packets.jsonl','/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/generated/main_packets.jsonl','/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/generated/pilot_packets.jsonl'];
 const pins=JSON.parse(fs.readFileSync('results/saved_bank_symmetry_census_20261029/INPUTS.json'));
 const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
 for(let i=0;i<3;i++){const b=fs.readFileSync(paths[i]);if(b.length!==pins[i].bytes||digest(b)!==pins[i].sha256)throw Error('input pin '+paths[i]);}
 const all=paths.map(p=>fs.readFileSync(p,'utf8').trim().split('\n').map(JSON.parse));
 let count=0, chars=0, receipts=[];
 for(const x of sel){
  const pool=x.id.startsWith('S')?all[0]:x.stage==='main'?all[1]:all[2];
  const found=pool.filter(z=>z.id===x.id&&z.trial===x.trial&&z.language===x.language);
  if(found.length!==1)throw Error('identity '+JSON.stringify(x));
  let p=found[0], A=x.language==='en'?27:30;
  const k=x.id.startsWith('S')?E.key(x.id,A,x.trial):H.key(x.id,A,x.trial,0);
  if(sha(k)!==x.key_hash||p.key_hash!==x.key_hash||(p.source_hash||p.source_sha)!==x.source_hash)throw Error('digest key/record '+JSON.stringify(x));
  let plain=p.S.map(s=>trace(k,s).out);
  if(sha(plain)!==x.source_hash)throw Error('source '+JSON.stringify(x));
  for(let i=0;i<p.S.length;i++)if(JSON.stringify(trace(k,plain[i],false).out)!==JSON.stringify(p.S[i]))throw Error('roundtrip '+JSON.stringify(x));
  chars+=plain.reduce((s,v)=>s+v.length,0);count++;receipts.push({id:x.id,language:x.language,trial:x.trial,characters:plain.reduce((s,v)=>s+v.length,0),key_hash:x.key_hash,source_hash:x.source_hash});
 }
 fs.writeFileSync(dir+'PHYSICAL_PARTIAL.json',JSON.stringify({status:'PASS',packets:count,characters:chars,records:receipts},null,2)+'\n');
 console.log(JSON.stringify({packets:count,characters:chars}));
}
if(require.main===module)main();module.exports={trace,sha};
