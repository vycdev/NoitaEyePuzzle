'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..');
const accessed=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/|EYE_RECEIPT|EYE_INPUT|\/EYE\.json|\/MAPS\.json/.test(s))throw Error('forbidden '+s);accessed.add(s)}return read.call(this,p,...args)};
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),N=require('./block_null.cjs'),M=require('./machines523.cjs'),Rail=require('./rail662.cjs'),F=require('./constructions662.cjs'),C=require('./detector.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){return E.prng(crypto.createHash('sha256').update(JSON.stringify([698000000,...tags])).digest().readUInt32LE(0))}
function key(q,b,core,prototypes){
 if(q.id==='K0')return K.key('K0',core,q.trial);
 if(q.id==='R_6_3'){
  const k=F.make('SND',3,b.key.read.length,q.trial,83,core.deck.slice());
  const orders=k.tapes.map((ps,a)=>{const x=F.shuffle(ps.slice(0,20),rng('rail-order',q.trial,a,0)),y=F.shuffle(ps.slice(20),rng('rail-order',q.trial,a,1));let nx=0,ny=0;return ids(41).map(t=>Math.round(20*(t+1)/41)>Math.round(20*t/41)?x[nx++]:y[ny++]);});
  k.tapes=orders.map(ps=>ps.slice(0,6));k.actions=k.tapes.map(ps=>{let z=ids(83);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p])});return {...k,id:q.id,dose:6,pair_orders:orders};
 }
 return {...prototypes[q.prototype],trial:q.trial,D:E.shuffle(ids(83),rng('output',q.id,q.trial))};
}
function codec(k,s,back=false){return k.voices?M.codec(k,s,back):k.id==='K0'?K.codec(k,s,back):Rail.codec(k,s,back)}
function run(jobsfile,protofile,dest){
 const jobs=JSON.parse(fs.readFileSync(jobsfile)),prototypes=JSON.parse(fs.readFileSync(protofile)),fd=fs.openSync(dest,'wx');let old=-1,b,core;
 for(const q of jobs){
  if(Date.now()/1000>=+process.env.RESEARCH_DEADLINE)throw Error('deadline');
  if(old!==q.trial){b=T.packet({id:'TB3',trial:q.trial,source_trial:q.source_trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',b.key,q.trial);old=q.trial;}
  const k=key(q,b,core,prototypes),S=b.pt.map(s=>codec(k,s).out);
  for(let i=0;i<9;i++)if(!same(codec(k,S[i],true).out,b.pt[i]))throw Error('roundtrip');
  if(!S.every(s=>s.every((a,t)=>!t||a!==s[t-1])))throw Error('double');
  const p={...q,key:k,S,H:C.detect(S).H,pt:b.pt,source_hash:sha(b.pt),key_hash:sha(k),book:b.book};fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(q.id==='DP24'&&q.stage!=='lemma'){
   try{const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:'DP24_NULL',S:n.S,H:C.detect(n.S).H,null_receipt:n.null_receipt,book:b.book,source_hash:p.source_hash})+'\n')}
   catch(e){if(e.message!=='block-null rejection cap')throw e;fs.writeSync(fd,JSON.stringify({...q,id:'DP24_NULL',FAIL:true,reason:e.message,null_receipt:e.receipt,book:b.book,source_hash:p.source_hash})+'\n')}
  }
 }
 fs.closeSync(fd);fs.writeFileSync(dest+'.IO.json',JSON.stringify([...accessed].sort(),null,2)+'\n');
}
module.exports={codec};if(require.main===module)run(...process.argv.slice(2));
