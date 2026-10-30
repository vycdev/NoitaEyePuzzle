'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),read=fs.readFileSync,seen=new Set();
const closure=JSON.parse(read.call(fs,__dirname+'/PIPELINE_INPUT_CLOSURE.json')),allow=new Set(closure.files.map(q=>path.resolve(ROOT,q.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(x.includes('/scratch/')||(!x.startsWith(__dirname+'/')&&!allow.has(x)))throw Error('outside511 input closure '+x);seen.add(x);}return read.call(fs,p,...args);};
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),N=require('./block_null.cjs');
const C=require('./detector.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const cells=JSON.parse(fs.readFileSync(__dirname+'/CELLS.json')).cells;
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),mod=x=>(x%83+83)%83;
function rng(...tags){return E.prng(crypto.createHash('sha256').update(JSON.stringify([511000000,...tags])).digest().readUInt32LE(0));}
function canonical(S){const h=C.detect(S).H;if(!same(h,D.detect(S).canonical))throw Error('independent detector mismatch');return h;}
function groupkey(id,A,trial){
 const c=cells.find(c=>c.id===id&&c.A===A);if(!c)throw Error('unknown cell');
 const r=rng('key',id,trial),powers=[];let u=1;do{powers.push(u);u=u*c.alpha%83;}while(u!==1);
 const k={...c,id,trial,kind:'GROUP',D:E.shuffle(Array.from({length:83},(_,i)=>i),r),initial:[powers[r.below(powers.length)],r.below(83)]};
 for(let a=0;a<A;a++)if(k.read.some(x=>mod(k.alpha*x+k.beta[a])===k.read[a]))throw Error('universal no double');return k;
}
function groupcodec(k,seq,decode=false){
 let [u,v]=k.initial,last=-1;const out=[];
 for(const z of seq){const bank=k.read.map(x=>k.D[mod(u*x+v)]),a=decode?bank.indexOf(z):z;if(a<0||a>=k.A||new Set(bank).size!==k.A)throw Error('bank');
  const c=bank[a];if(c===last)throw Error('double');out.push(decode?a:c);v=mod(v+u*k.beta[a]);u=mod(u*k.alpha);last=c;
 }return {out};
}
function packet(q,base,core){
 const k=q.id==='K0'?K.key('K0',core,q.trial):groupkey(q.id,base.key.read.length,q.trial),fn=q.id==='K0'?K.codec:groupcodec,S=base.pt.map(pt=>fn(k,pt).out);
 for(let i=0;i<9;i++)if(!same(fn(k,S[i],true).out,base.pt[i]))throw Error('roundtrip');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');
 return {...q,control:false,key:k,S,H:canonical(S),pt:base.pt,source_hash:sha(base.pt),key_hash:sha(k),book:base.book,language:q.trial%9<3?'en':'fi'};
}
function run(src,dst,deadline){
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=-1,base,core;
 for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==last){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',base.key,q.trial);last=q.trial;}
  const p=packet(q,base,core);fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(!q.positive){const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language})+'\n');}
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={groupcodec,groupkey,canonical,packet};if(require.main===module)run(...process.argv.slice(2));
