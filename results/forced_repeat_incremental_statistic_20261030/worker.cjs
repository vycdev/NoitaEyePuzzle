'use strict';
// Exact pinned source/key factory; requested copy plant; independent physics.
const fs=require('fs'),path=require('path');
const P=__dirname,M=path.join(P,'generated/mirror'),F=path.join(M,'results/repeat_erased_total_coverage_calibration_20261030');
const T=require(F+'/source.cjs'),C=require(F+'/core.cjs'),K=require(F+'/k0.cjs'),W=require(F+'/worker489.cjs'),L=require('./lf4_tc6.cjs');
const D=require('./statistic.cjs'),R=require(M+'/scripts/related_text_models_20261025.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ids=n=>Array.from({length:n},(_,i)=>i);
function plant(base,level,trial){
 const target={0:0,5:52,10:104,20:206,30:308}[level],r=W.rng('plant',trial,level),pt=base.map(s=>s.slice()),used=base.map(s=>s.map(()=>false)),events=[],lengths=[];
 let half=target/2;while(half){const f=ids(17).map(x=>x+24).filter(n=>half===n||(half-n>=24&&!(half-n>=41&&half-n<=47)));if(!f.length)throw Error('partition');const n=f[r.below(f.length)];lengths.push(n);half-=n;}
 for(const n of lengths){
  const f=[];for(let i=0;i<9;i++)for(let a=D.OPEN[i]+1;a+n<=pt[i].length;a++)if(used[i].slice(a,a+n).every(x=>!x))f.push([i,a]);
  const sourceOptions=f.filter(x=>f.some(y=>y[0]>x[0]));if(!sourceOptions.length)throw Error('packing');
  const src=sourceOptions[r.below(sourceOptions.length)],targets=f.filter(y=>y[0]>src[0]),dst=targets[r.below(targets.length)],tokens=pt[src[0]].slice(src[1],src[1]+n);
  pt[dst[0]].splice(dst[1],n,...tokens);
  for(const [body,at]of [src,dst])for(let u=at;u<at+n;u++)used[body][u]=true;
  events.push({source:src,target:dst,length:n,tokens});
 }
 for(const e of events)for(const [i,a]of [e.source,e.target])if(!same(pt[i].slice(a,a+e.length),e.tokens))throw Error('copy overwritten');
 if(used.flat().filter(Boolean).length!==target)throw Error('endpoint count');
 return {pt,events,endpoints:target};
}
function physical(k,pt,S){
 const N=k.deck.length,A=k.read.length,inv=k.actions.map(u=>{const v=[];u.forEach((x,i)=>v[x]=i);if(new Set(u).size!==N)throw Error('action');return v;});let chars=0,guards=0;
 for(let i=0;i<9;i++){
  let pos=[];k.deck.forEach((x,j)=>pos[x]=j);let h=[],last=-1;
  for(let t=0;t<pt[i].length;t++){
   const g=h.reduce((s,x)=>s+x,0),sites=ids(A).map(a=>k.read[k.id==='K0'?a:(g-a+A*4)%A]);
   const faces=sites.map(s=>pos.indexOf(s)),j=faces.indexOf(last),spare=ids(N).find(x=>!k.read.includes(x));if(j>=0){faces[j]=pos.indexOf(spare);guards++;}
   const a=faces.indexOf(S[i][t]);if(a!==pt[i][t]||faces[pt[i][t]]!==S[i][t]||S[i][t]===last)throw Error('physical');
   last=S[i][t];pos=pos.map(s=>inv[a][s]);if(k.H)h=h.concat(a).slice(-k.H);chars++;
  }
 }
 return {chars,guards};
}
function make(job){
 const b=T.packet({id:'TB3',trial:job.trial,source_trial:job.trial,key_trial:job.trial,m:16,level:3,c:.015673386,stage:'489'}),core=C.key('RA12',b.key,job.trial),k=job.law==='K0'?K.key('K0',core,job.trial):L.key('TC6',core,job.trial),z=plant(b.pt,job.level,job.trial);
 const S=z.pt.map(s=>(job.law==='K0'?K:L).codec(k,s).out),phy=physical(k,z.pt,S);
 const tree=p=>p.flatMap((s,i)=>p.slice(i+1).map(t=>R.lcp(s,t)));
 if(!same(tree(S),R.PREFIX)||!same(tree(z.pt),R.PREFIX))throw Error('tree');
 if(z.pt.some((s,i)=>!same(s.slice(0,D.OPEN[i]+1),b.pt[i].slice(0,D.OPEN[i]+1))))throw Error('protected');
 D.exportPacket({id:job.id,S});
 return {...job,book:b.book,language:b.language,source_hash:b.source_hash,key:k,base:b.pt,...z,S,physical:phy};
}
if(require.main===module){const [src,dst,deadline]=process.argv.slice(2),js=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let n=0;for(const j of js){if(Date.now()/1000>+deadline)throw Error('DEADLINE');fs.writeSync(fd,JSON.stringify(make(j))+'\n');if(++n%8===0)process.stderr.write(JSON.stringify({generated:n,total:js.length})+'\n');}fs.closeSync(fd);}
module.exports={make,plant,physical};
