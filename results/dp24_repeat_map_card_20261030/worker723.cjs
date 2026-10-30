'use strict';
// Source/codec reuse only. No historical statistic or controller is called.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const reads=new Set(),readFile=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const f=path.resolve(p);if(f.includes('/scratch/')||f.endsWith('/data/derived/messages.json')||f.includes('EYE_INPUT')||f.includes('EYE_REPEAT_MAP')||f.endsWith('/MAPS.json'))throw Error('forbidden input '+f);if(!f.startsWith(__dirname+'/'))throw Error('outside step723 read '+f);reads.add(f);}return readFile.call(this,p,...args);};
const V=path.join(__dirname,'generated/runtime/results/dice_parity_lock_20261030');
const T=require(V+'/source.cjs'),TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs'),K=require(V+'/k0.cjs'),E=require(V+'/encoders.cjs'),N=require(V+'/block_null.cjs'),M=require(V+'/machines523.cjs'),C=require(V+'/detector.cjs');
const prototypes=JSON.parse(fs.readFileSync(V+'/PROTOTYPES.json')).prototypes;
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){return E.prng(crypto.createHash('sha256').update(JSON.stringify([723000000,...tags])).digest().readUInt32LE(0));}
function generate(q){
 let source;
 try{source=T.editedSource({id:'TB3',trial:q.trial,source_trial:q.source_trial});}
 catch(e){if(e.message!=='source structural cap')throw e;return ['DP24','K0',...(q.null?['DP24_NULL','K0_NULL']:[])].map(id=>({...q,id,FAIL:true,reason:'source structural cap; allocated block retained without replacement'}));}
 const base=TC.makeKey({trial:q.trial,m:16,level:3,c:.015673386},source.alphabet.length),core=Core.key('RA12',base,q.trial);
 const proto=prototypes.find(p=>p.id==='DP24'&&p.A===source.alphabet.length&&p.replica===q.replica);
 if(!proto)throw Error('prototype');
 const keys={DP24:{...proto,trial:q.trial,D:E.shuffle(Array.from({length:83},(_,i)=>i),rng('output','DP24',q.trial))},K0:K.key('K0',core,q.trial)};
 const out=[];
 for(const id of ['DP24','K0']){
  const key=keys[id],S=source.pt.map(s=>(id==='DP24'?M:K).codec(key,s).out),H=C.detect(S).H;
  const p={...q,id,pt:source.pt,key,S,H,source_hash:sha(source.pt),key_hash:sha(key),prototype_hash:id==='DP24'?sha(proto):null,book:source.book,source_receipt:source};
  out.push(p);
  if(q.null){
   try{const n=N.draw(p);out.push({...q,id:id+'_NULL',parent_id:id,control:true,S:n.S,H:C.detect(n.S).H,null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book});}
   catch(e){if(e.message!=='block-null rejection cap')throw e;out.push({...q,id:id+'_NULL',parent_id:id,FAIL:true,reason:e.message,null_receipt:e.receipt,source_hash:p.source_hash,book:p.book});}
  }
 }
 return out.sort((a,b)=>['DP24','K0','DP24_NULL','K0_NULL'].indexOf(a.id)-['DP24','K0','DP24_NULL','K0_NULL'].indexOf(b.id));
}
function main(){
 const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=Number(deadline))throw Error('step723 deadline');
  for(const p of generate(jobs[i]))fs.writeSync(fd,JSON.stringify(p)+'\n');
  if((i+1)%32===0)process.stderr.write(JSON.stringify({blocks:i+1,total:jobs.length,utc:new Date().toISOString()})+'\n');
 }
 fs.closeSync(fd);
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...reads].sort(),synthetic_only:true})+'\n');
}
module.exports={generate};if(require.main===module)main();
