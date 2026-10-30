'use strict';
// All numerical processing is serial. No raw Eye input is accepted by this worker.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const P=__dirname,M=path.join(P,'generated/mirror'),F=path.join(M,'results/repeat_erased_total_coverage_calibration_20261030');
const D=require('./detector.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function exportPacket(p){
 if(p.S.length!==9||!same(p.S.map(s=>s.length),[98,102,117,101,136,123,118,119,113]))throw Error('lengths');
 if(p.S.some(s=>s.some(x=>!Number.isInteger(x)||x<0||x>=83)))throw Error('labels');
 return {id:p.id,S:p.S};
}
function physical(k,pt,S){
 const N=k.deck.length,A=k.read.length,inv=k.actions.map(u=>{const v=[];u.forEach((x,i)=>v[x]=i);if(new Set(u).size!==N)throw Error('action');return v;});let chars=0,guards=0;
 for(let i=0;i<9;i++){
  let pos=[];k.deck.forEach((x,j)=>pos[x]=j);let h=[],last=-1;
  for(let t=0;t<pt[i].length;t++){
   const g=h.reduce((s,x)=>s+x,0),sites=Array.from({length:A},(_,a)=>k.read[k.id==='K0'?a:(g-a+A*4)%A]);
   const faces=sites.map(s=>pos.indexOf(s)),j=faces.indexOf(last),spare=Array.from({length:N},(_,x)=>x).find(x=>!k.read.includes(x));
   if(j>=0){faces[j]=pos.indexOf(spare);guards++;}
   const a=faces.indexOf(S[i][t]);if(a!==pt[i][t]||faces[pt[i][t]]!==S[i][t]||S[i][t]===last)throw Error('physical');
   last=S[i][t];pos=pos.map(s=>inv[a][s]);if(k.H)h=h.concat(a).slice(-k.H);chars++;
  }
 }
 return {chars,guards};
}
function make(job){
 const T=require(path.join(F,'source.cjs')),K=require(path.join(F,'k0.cjs')),C=require(path.join(F,'core.cjs')),W=require(path.join(F,'worker489.cjs')),L=require('./lf4_tc6.cjs');
 const b=T.packet({id:'TB3',trial:job.trial,source_trial:job.trial,key_trial:job.trial,m:16,level:3,c:.015673386,stage:'489'}),core=C.key('RA12',b.key,job.trial);
 const k=job.law==='K0'?K.key('K0',core,job.trial):L.key('TC6',core,job.trial);
 let base=b.pt,events=[],edits=[];
 if(job.erased){const e=W.erase(base,k.read.length,job.trial);base=e.pt;edits=e.edits;}
 let pt=base;
 if(job.level){const z=W.plant(base,job.level,job.trial);pt=z.pt;events=z.events;}
 const S=pt.map(s=>(job.law==='K0'?K:L).codec(k,s).out),phy=physical(k,pt,S);
 return {...job,book:b.book,language:b.language,key:k,base,pt,events,S,physical:phy,true_repeat:W.repeatCoverage(pt),base_repeat:W.repeatCoverage(base),erasure_edits:edits,source_hash:b.source_hash,baseline_events:b.baseline_events,edits:b.edits};
}
function rng(tag){let s=crypto.createHash('sha256').update(JSON.stringify([532000000,tag])).digest().readUInt32LE(0);return n=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);};}
function shuffle(S,trial){
 const r=rng(['protected-null',trial]),O=[24,24,24,5,9,5,20,20,20];return S.map((s,i)=>{for(let attempt=0;attempt<10000;attempt++){let a=s.slice();for(let t=a.length-1;t>O[i]+1;t--){const j=O[i]+1+r(t-O[i]);[a[t],a[j]]=[a[j],a[t]];}if(a.every((x,t)=>!t||x!==a[t-1]))return a;}throw Error('null rejection cap');});
}
const [mode,src,dst,deadline]=process.argv.slice(2);
if(mode==='generate'){
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(const j of jobs){if(Date.now()/1000>+deadline)throw Error('deadline');const p=make(j);fs.writeSync(fd,JSON.stringify(p)+'\n');}fs.closeSync(fd);
}else if(mode==='detect'){
 const ps=JSON.parse(fs.readFileSync(src)),out=ps.map(p=>{const e=exportPacket(p),d=D.detect(e.S);return {id:e.id,export_sha256:hash(e),...d};});fs.writeFileSync(dst,JSON.stringify(out));
}else if(mode==='null'){
 const S=JSON.parse(fs.readFileSync(src)),ps=[];for(let t=0;t<200;t++)ps.push({id:'null-'+t,S:shuffle(S,t)});fs.writeFileSync(dst,JSON.stringify(ps));
}else throw Error('mode');
