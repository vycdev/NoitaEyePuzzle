'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),read=fs.readFileSync,seen=new Set();
const closure=JSON.parse(read.call(fs,__dirname+'/PIPELINE_INPUT_CLOSURE.json')),allow=new Set(closure.files.map(q=>path.resolve(ROOT,q.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(x.includes('/scratch/')||(!x.startsWith(__dirname+'/')&&!allow.has(x)))throw Error('outside523 input closure '+x);seen.add(x);}return read.call(fs,p,...args);};
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),N=require('./block_null.cjs'),M=require('./machines523.cjs');
const C=require('./detector.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const prototypes=JSON.parse(fs.readFileSync(__dirname+'/PROTOTYPES.json')).prototypes;
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function canonical(S){const h=C.detect(S).H;if(!same(h,D.detect(S).canonical))throw Error('independent detector mismatch');return h;}
function key(id,A,trial){const p=prototypes.find(p=>p.id===id&&p.A===A);if(!p)throw Error(id);
 const seed=crypto.createHash('sha256').update(JSON.stringify([523000000,'key',id,trial])).digest().readUInt32LE(0);
 return {...p,trial,D:E.shuffle(Array.from({length:83},(_,i)=>i),E.prng(seed)),D_seed:seed};}
function packet(q,base,core){
 const k=q.id==='K0'?K.key('K0',core,q.trial):key(q.id,base.key.read.length,q.trial),fn=q.id==='K0'?K.codec:M.codec,S=base.pt.map(pt=>fn(k,pt).out);
 for(let i=0;i<9;i++)if(!same(fn(k,S[i],true).out,base.pt[i]))throw Error('roundtrip');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');
 return {...q,control:false,key:k,S,H:canonical(S),pt:base.pt,source_hash:sha(base.pt),key_hash:sha(k),book:base.book,language:q.trial%9<3?'en':'fi'};
}
function run(src,dst,deadline){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=-1,base,core;
 for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==last){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.source_trial,key_trial:q.key_trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',base.key,q.trial);last=q.trial;}
  const p=packet(q,base,core);fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(q.id==='K0') continue;
  try { const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language})+'\n'); } catch(e) { if(e.message!=='block-null rejection cap') throw e; fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,FAIL:true,reason:e.message,null_receipt:e.receipt,source_hash:p.source_hash,book:p.book,language:p.language})+'\n'); }
  process.stderr.write(JSON.stringify({stage:q.stage,trial:q.trial,id:q.id,done:true})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={key,canonical,packet};if(require.main===module)run(...process.argv.slice(2));
