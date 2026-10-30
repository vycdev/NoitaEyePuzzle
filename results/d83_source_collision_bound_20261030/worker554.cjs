'use strict';
// Only exact historical closure files and this task directory may be read.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OLD=ROOT+'/results/prime_degree_group_registers_20261030';
const read=fs.readFileSync,seen=new Set(),closure=JSON.parse(read(OLD+'/PIPELINE_INPUT_CLOSURE.json'));
const allow=new Set([...closure.files.map(x=>path.resolve(ROOT,x.path)),...['source.cjs','tc109.cjs','core.cjs','k0.cjs','encoders.cjs','detector.cjs','CELLS.json','PIPELINE_INPUT_CLOSURE.json'].map(x=>OLD+'/'+x)]);
fs.readFileSync=function(p,...args){if(typeof p==='string'){let s=path.resolve(p);if(!s.startsWith(__dirname+'/')&&!allow.has(s))throw Error('outside554 closure '+s);seen.add(s);}return read.call(fs,p,...args);};
const T=require(OLD+'/source.cjs'),Core=require(OLD+'/core.cjs'),K=require(OLD+'/k0.cjs'),E=require(OLD+'/encoders.cjs');
const Det=require(OLD+'/detector.cjs'),Other=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
function canon(x){if(Array.isArray(x))return '['+x.map(canon).join(',')+']';if(x&&typeof x==='object')return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canon(x[k])).join(',')+'}';return JSON.stringify(x);}
function equal(a,b){if(canon(a)!==canon(b))throw Error('canonical mismatch');}
const mod=x=>(x%83+83)%83,ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){return E.prng(crypto.createHash('sha256').update(canon([554000000,...tags])).digest().readUInt32LE(0));}
function source(trial){return T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'554'});}
function nc(k){let n=0;for(let a=0;a<k.A;a++)for(let b=0;b<a;b++)if(k.alpha[a]*k.alpha[b]!==k.alpha[b]*k.alpha[a]||mod(k.beta[a]+k.alpha[a]*k.beta[b])!==mod(k.beta[b]+k.alpha[b]*k.beta[a]))n++;return n;}
function generated(k){const seen=new Set(['1,0']),todo=[[1,0]];for(let i=0;i<todo.length;i++){let [u,v]=todo[i];for(let a=0;a<k.A;a++){let h=[u*k.alpha[a],mod(v+u*k.beta[a])],s=h.join(',');if(!seen.has(s)){seen.add(s);todo.push(h);}}}return seen.size;}
function cells(){let out=[];for(let A of [27,30])for(let split=0;split<16;split++)for(let seed=0;seed<4;seed++){
 const id='D83_s'+String(split).padStart(2,'0')+'_v'+seed,r=rng('cell',A,split,seed),nrot=Math.round(split*A/15),rot=new Set(E.shuffle(ids(A),r).slice(0,nrot)),k={id,A,read:ids(A),alpha:ids(A).map(a=>rot.has(a)?1:-1),beta:[]},used=new Set();
 for(let a=0;a<A;a++){const candidates=ids(83).filter(b=>!used.has(k.alpha[a]+','+b)&&k.read.every(x=>mod(k.alpha[a]*x+b)!==a));if(!candidates.length)throw Error('legal update pool');let b=candidates[r.below(candidates.length)];k.beta.push(b);used.add(k.alpha[a]+','+b);}
 k.N_update=nc(k);k.generated_order=generated(k);out.push(k);
 }const old=JSON.parse(fs.readFileSync(OLD+'/CELLS.json')).cells;for(let A of [27,30]){let c=old.find(k=>k.id==='D83_majority'&&k.A===A);out.push({...c,alpha:ids(A).map(()=>-1),N_update:(A-1),generated_order:166});}return out;}
// Full ordered paired-source functional; no ciphertext is used here.
function formula(k,pt){let counts=Array(64).fill(0),B=0,C=0,forks=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let x=pt[i],y=pt[j],f=0;while(f<Math.min(x.length,y.length)&&x[f]===y[f])f++;
  let s=1,t=0,collide=k.alpha[x[f]]===k.alpha[y[f]]&&k.beta[x[f]]===k.beta[y[f]],common=true;C+=collide;forks.push([x[f],y[f]]);
  for(let lag=0;lag<=64&&f+lag<Math.min(x.length,y.length);lag++){
   let a=x[f+lag],b=y[f+lag];if(lag){const hit=k.read[a]===mod(s*k.read[b]+t);counts[lag-1]+=hit;common=common&&a===b;if(lag<=32)B+=collide&&common;}
   t=mod(k.alpha[a]*(t-k.beta[a]+s*k.beta[b]));s=k.alpha[a]*s*k.alpha[b];
  }
 }return {S2:counts.slice(0,32).reduce((a,b)=>a+b,0),lag_counts:counts,collision_forks:C,collision_lower_bound:B,fork_pairs:forks};}
function codec(k,seq,decode=false){let [u,v]=k.initial,last=-1,out=[];for(let z of seq){let b=k.read.map(x=>k.D[mod(u*x+v)]),a=decode?b.indexOf(z):z;if(a<0||a>=k.A)throw Error('decode');let c=b[a];if(c===last)throw Error('double');out.push(decode?a:c);v=mod(v+u*k.beta[a]);u=u*k.alpha[a];last=c;}return out;}
function trialAt(base,rep,book){return base+rep*9+(book-base%9+9)%9;}
function run(mode){
 if(mode==='prepare'){
  let cs=cells();fs.writeFileSync(__dirname+'/CELLS.json',JSON.stringify(cs,null,2)+'\n',{flag:'wx'});let fd=fs.openSync(__dirname+'/generated/calibration.jsonl','wx');
  for(let rep=0;rep<16;rep++)for(let book=0;book<9;book++){let trial=trialAt(554010000,rep,book),q=source(trial);fs.writeSync(fd,JSON.stringify({rep,book,trial,pt:q.pt,source_book:q.book})+'\n');}fs.closeSync(fd);
 }else if(mode==='rank'){
  let cs=JSON.parse(fs.readFileSync(__dirname+'/CELLS.json')),qs=fs.readFileSync(__dirname+'/generated/calibration.jsonl','utf8').trim().split('\n').map(JSON.parse),out=[];
  for(let id of [...new Set(cs.map(x=>x.id))]){
   let ks=cs.filter(x=>x.id===id);if(id!=='D83_majority'&&ks.some(k=>k.N_update<119||k.generated_order!==166))continue;
   let rows=qs.map(q=>{let k=ks.find(k=>k.A===(q.book<3?27:30));return {rep:q.rep,book:q.book,...formula(k,q.pt)};});
   out.push({id,mean:rows.reduce((a,r)=>a+r.S2,0)/rows.length,rows:rows.map(({fork_pairs,...r})=>r)});
  }out.sort((a,b)=>a.mean-b.mean||a.id.localeCompare(b.id));let selected=out.filter(x=>x.id!=='D83_majority').slice(0,3).map(x=>x.id);
  fs.writeFileSync(__dirname+'/RANKING.json',JSON.stringify({selected,predictions:out.map(({rows,...r})=>r),source_law:'finite empirical 16 calibration groups per book; equal nine-book weights'},null,2)+'\n',{flag:'wx'});
  fs.writeFileSync(__dirname+'/generated/ranking_rows.json',JSON.stringify(out)+'\n',{flag:'wx'});
 }else if(mode==='pilot'||mode==='main'){
  let cs=JSON.parse(fs.readFileSync(__dirname+'/CELLS.json')),rank=JSON.parse(fs.readFileSync(__dirname+'/RANKING.json')),arms=['K0',...rank.selected,'D83_majority'],fd=fs.openSync(__dirname+'/generated/'+mode+'_packets.jsonl','wx'),jobs=[];
  if(mode==='pilot'){for(let rep=0;rep<8;rep++)for(let book=0;book<9;book++)jobs.push({trial:trialAt(554100000,rep,book),rep,book});}
  else for(let rep=0;rep<32;rep++)jobs.push({trial:554200000+rep,rep,book:(554200000+rep)%9});
  for(let q of jobs){let base=source(q.trial),core=Core.key('RA12',base.key,q.trial);for(let id of arms){let k,fn;
    if(id==='K0'){k=K.key(id,core,q.trial);fn=(k,seq,dec)=>K.codec(k,seq,dec).out;}
    else{let c=cs.find(k=>k.id===id&&k.A===(q.book<3?27:30)),r=rng('key',id,q.trial);k={...c,D:E.shuffle(ids(83),r),initial:[r.below(2)?1:-1,r.below(83)]};fn=codec;}
    let S=base.pt.map(pt=>fn(k,pt));for(let i=0;i<9;i++)equal(fn(k,S[i],true),base.pt[i]);
    const H=Det.detect(S).H;equal(H,Other.detect(S).canonical);
    let f=id==='K0'?null:formula(k,base.pt);
    fs.writeSync(fd,JSON.stringify({...q,id,stage:mode,key:k,pt:base.pt,S,H,formula:f,book_name:base.book})+'\n');
   }}fs.closeSync(fd);
 }else throw Error('mode');
 fs.writeFileSync(__dirname+'/generated/'+mode+'_IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={formula,codec,nc,generated,canon};if(require.main===module)run(process.argv[2]);
