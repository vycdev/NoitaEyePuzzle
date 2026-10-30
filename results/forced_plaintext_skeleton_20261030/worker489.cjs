'use strict';
// Serial synthetic-only producer. Canonical detector and K0 helpers are copies.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|w1_e2_coset_global_completion_20261030|eye_size_unicity_k0_wf11_20261030/.test(s))throw Error('forbidden input '+s);
 seen.add(s);
}return original.call(this,p,...args);};
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),D=require('./detector.cjs');
const B=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([489000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function tree(p){return p.flatMap((s,i)=>p.slice(i+1).map(t=>R.lcp(s,t)));}
function base(trial){return T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'489'});}
function erase(p,A,trial){
 // All repeated 4-grams outside immutable opening+fork positions are removed.
 // Reserve immutable words first, so a free earlier body cannot duplicate one.
 const out=p.map(s=>s.slice()),reserved=new Set(),seen4=new Set(),r=rng('erase',trial);let edits=0;
 for(let i=0;i<9;i++)for(let t=3;t<=OPEN[i];t++)reserved.add(out[i].slice(t-3,t+1).join(','));
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<out[i].length;t++){
  let key=out[i].slice(t-3,t+1).join(',');
  if(reserved.has(key)||seen4.has(key)){
   const candidates=shuffle(ids(A).filter(a=>a!==out[i][t]),r);let found=false;
   for(const a of candidates){key=out[i].slice(t-3,t).concat(a).join(',');if(!reserved.has(key)&&!seen4.has(key)){out[i][t]=a;edits++;found=true;break;}}
   if(!found)throw Error('4gram erasure alphabet exhausted');
  }seen4.add(key);
 }
 const words=new Map();for(let i=0;i<9;i++)for(let t=3;t<out[i].length;t++){
  const k=out[i].slice(t-3,t+1).join(',');if(!words.has(k))words.set(k,[]);words.get(k).push([i,t]);
 }
 for(const v of words.values())if(v.length>1&&v.some(([i,t])=>t>OPEN[i]))throw Error('repeat erasure audit');
 if(!same(tree(out),R.PREFIX))throw Error('erasure opening tree');return {pt:out,edits};
}
function repeatCoverage(p,minLength=4){
 const mask=p.map(s=>s.map(()=>false));let spans=0;
 for(let i=0;i<9;i++)for(let j=i;j<9;j++)for(let d=(i===j?1:1-p[i].length);d<p[j].length;d++){
  let run=0;const lo=Math.max(0,-d),hi=Math.min(p[i].length,p[j].length-d);
  for(let t=lo;t<=hi;t++){
   if(t<hi&&p[i][t]===p[j][t+d])run++;
   else{if(run>=minLength){spans++;for(let u=t-run;u<t;u++){mask[i][u]=true;mask[j][u+d]=true;}}run=0;}
  }
 }return {all:mask.flat().filter(Boolean).length,post:mask.reduce((n,s,i)=>n+s.slice(OPEN[i]+1).filter(Boolean).length,0),spans};
}
function plant(p,level,trial){
 const target={0:0,5:52,10:104,20:206,40:410}[level],r=rng('plant',trial,level),book=B.load()[trial%9],pt=p.map(s=>s.slice()),used=p.map(s=>s.map(()=>false)),events=[];
 let half=target/2,lengths=[];
 while(half){const feasible=ids(17).map(x=>x+24).filter(L=>half===L||(half-L>=24&&!(half-L>=41&&half-L<=47)));if(!feasible.length)throw Error('length partition');const L=feasible[r.below(feasible.length)];lengths.push(L);half-=L;}
 for(let e=0;e<lengths.length;e++){
  const L=lengths[e],source=r.below(book.text.length-L),tokens=Array.from(book.text.slice(source,source+L),x=>book.alphabet.indexOf(x));
  const feasible=[];for(let i=0;i<9;i++)for(let at=OPEN[i]+1;at+L<=pt[i].length;at++)if(used[i].slice(at,at+L).every(x=>!x))feasible.push([i,at]);
  let pair=null;for(const x of shuffle(feasible,r)){const options=feasible.filter(y=>y[0]!==x[0]);if(options.length){pair=[x,options[r.below(options.length)]];break;}}
  if(!pair)throw Error('plant packing');
  for(const [body,at]of pair){pt[body].splice(at,L,...tokens);for(let t=at;t<at+L;t++)used[body][t]=true;events.push({motif:e,body,at,length:L,source,tokens});}
 }
 for(const e of events)if(!same(pt[e.body].slice(e.at,e.at+e.length),e.tokens))throw Error('plant overwritten');
 if(used.flat().filter(Boolean).length!==target||!same(tree(pt),R.PREFIX))throw Error('plant union/tree');
 return {pt,events,planted_all:target,planted_post:target,nominal:level};
}
function inverse(p){const q=[];for(let i=0;i<p.length;i++)q[p[i]]=i;if(q.length!==83||new Set(p).size!==83)throw Error('permutation');return q;}
function physical(k,pt,S){
 // Independent scatter implementation: maintain label -> site, rather than deck.
 const inv=k.actions.map(inverse);let chars=0;
 for(let i=0;i<9;i++){
  let pos=inverse(k.deck),last=-1;const reconstructed=[];
  for(let t=0;t<pt[i].length;t++){
   const a=pt[i][t],c=S[i][t];if(last>=0&&k.read.includes(pos[last]))throw Error('unexpected K0 guard');
   const readSite=k.read[a],label=pos.indexOf(readSite),decoded=k.read.indexOf(pos[c]);
   if(label!==c||decoded!==a||c===last)throw Error('physical forward/inverse');
   reconstructed.push(label);pos=pos.map(site=>inv[a][site]);last=c;chars++;
  }if(!same(reconstructed,S[i]))throw Error('physical reencrypt');
 }
 for(let a=0;a<k.read.length;a++)if(k.read.some(site=>k.actions[a][site]===k.read[a]))throw Error('universal double law');
 return chars;
}
function packet(job){
 const b=base(job.trial),k=K.key('K0',Core.key('RA12',b.key,job.trial),job.trial);let p,meta={};
 if(job.mode==='calibration'){const e=erase(b.pt,k.read.length,job.trial);p=e.pt;meta={erasure_edits:e.edits};}
 else {const z=plant(b.pt,job.level,job.trial);p=z.pt;meta={events:z.events,planted_all:z.planted_all,planted_post:z.planted_post,incidental:repeatCoverage(b.pt),actual_repeat:repeatCoverage(p)};}
 const S=p.map(s=>K.codec(k,s).out),H=D.detect(S).H,chars=physical(k,p,S);
 if(!same(tree(S),R.PREFIX))throw Error('cipher tree');
 return {...job,book:b.book,language:b.language,key:k,pt:p,S,H,...meta,physical_characters:chars,doubles:0};
}
function run(jobsFile,dst,deadline){const jobs=JSON.parse(fs.readFileSync(jobsFile)),fd=fs.openSync(dst,'wx');let n=0;
 for(const j of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');const p=packet(j);fs.writeSync(fd,JSON.stringify(p)+'\n');if(++n%128===0)process.stderr.write(JSON.stringify({done:n,total:jobs.length})+'\n');}
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={rng,erase,repeatCoverage,plant,physical,packet};if(require.main===module)run(...process.argv.slice(2));
