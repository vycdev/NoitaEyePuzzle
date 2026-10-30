'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),read=fs.readFileSync,seen=new Set();
const closure=JSON.parse(read.call(fs,__dirname+'/INPUT_CLOSURE.json')),allow=new Set(closure.files.map(q=>path.resolve(ROOT,q.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(x.includes('/scratch/')||(!x.startsWith(__dirname+'/')&&!allow.has(x)))throw Error('outside input closure '+x);seen.add(x);}return read.call(fs,p,...args);};
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),N=require('./block_null.cjs');
const C=require('./detector.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function canonical(S){const h=C.detect(S).H;if(!same(h,D.detect(S).canonical))throw Error('independent detector mismatch');return h;}
function perturb(p){const r=E.rng('kill',p.trial),OPEN=[24,24,24,5,9,5,20,20,20];
 const S=p.S.map((s,i)=>s.map((v,t)=>v));
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<S[i].length;t++){let c=r.below(82);if(c>=S[i][t-1])c++;S[i][t]=c;}
 return {...p,id:'K0_KILL',control:true,parent_id:'K0',key:undefined,pt:undefined,S,H:canonical(S),perturbation:'independent uniform no-double tails after protected opening and fork; copies beyond fork destroyed',origin_hash:sha(p.S)};
}
function packet(q,base,core){
 const k=q.id==='K0'?K.key('K0',core,q.trial):E.key(q.id,base.key.read.length,q.trial),fn=q.id==='K0'?K.codec:E.codec,S=base.pt.map(pt=>fn(k,pt).out);
 S.forEach((s,i)=>{if(!same(fn(k,s,true).out,base.pt[i]))throw Error('roundtrip');});
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('prefix');
 for(const s of S)for(const c of s){const t=E.trigram(c);if(t.some(d=>d<0||d>=5)||25*t[0]+5*t[1]+t[2]!==c)throw Error('trigram');}
 return {...q,control:false,key:k,S,H:canonical(S),pt:base.pt,source_hash:sha(base.pt),key_hash:sha(k),book:base.book,language:base.language};
}
function run(src,dst,deadline){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=-1,base,core;
 for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==last){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',base.key,q.trial);last=q.trial;}
  const p=packet(q,base,core);fs.writeSync(fd,JSON.stringify(p)+'\n');
  const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language})+'\n');
  if(q.kill&&q.id==='K0')fs.writeSync(fd,JSON.stringify(perturb(p))+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={packet,canonical,perturb};if(require.main===module)run(...process.argv.slice(2));
