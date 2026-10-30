'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),P=require('./physical704.cjs');
const ROOT=__dirname,V=ROOT+'/generated/mirror/reused611/vendor',old=V+'/results/marathon31_delayed_commit_20261030';
const read=fs.readFileSync,seen=new Set();
fs.readFileSync=function(p,...args){if(typeof p==='string'){let s=path.resolve(p);if(!s.startsWith(ROOT+'/')||s.includes('/scratch/'))throw Error('read outside704 '+s);seen.add(s);}return read.call(fs,p,...args);};
const T=require(old+'/source.cjs'),Core=require(old+'/core.cjs'),K=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),Null=require(old+'/block_null.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function makeBase(trial,stage){const base=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage});return {base,core:Core.key('RA12',base.key,trial)};}
function makePacket(trial,id,stage,b,core){
 const A=b.key.read.length;
 const key=id==='K0'?{...K.key('K0',core,trial),id,kind:'K0',tape:'K0',d:0,guard:true,spare:P.ids(83).find(x=>!core.read.includes(x))}:{id,n:83,A,trial,deck:core.deck.slice(),read:P.ids(A),kind:'EDGE',q0:0,h0:0,guard:false};
 const z=b.pt.map(w=>P.codec(key,w)),S=z.map(x=>x.out);
 for(let i=0;i<9;i++)if(!P.same(P.codec(key,S[i],true).out,b.pt[i]))throw Error('roundtrip');
 const H=P.discover(S);
 return {trial,id,stage,control:false,status:'SUCCESS',key,pt:b.pt,S,H,book:b.book,language:trial%9<3?'en':'fi',source_hash:sha(b.pt),key_hash:sha(key),output_class_F:id==='K0'?key.regionF.map(x=>key.deck[x]):key.deck.slice(0,41),guards:z.reduce((s,x)=>s+x.guards,0),selected_guards:z.reduce((s,x)=>s+x.selected_guards,0)};
}
function run(src,dst,deadline){
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx'),timing={source:0,original:0,discovery:0,null:0,blocks:jobs.length,originals:0,null_attempts:0,successes:0,caps:0};let sharing=[];
 for(const job of jobs){
  if(Date.now()/1000>+deadline)throw Error('deadline');let tick=performance.now();const {base,core}=makeBase(job.trial,job.stage);timing.source+=(performance.now()-tick)/1000;
  let ds=[];
  for(const id of ['EDGE_SUM','EDGE_FOLD','K0']){
   tick=performance.now();const p=makePacket(job.trial,id,job.stage,base,core);timing.original+=(performance.now()-tick)/1000;timing.originals++;ds.push(p.key.deck);fs.writeSync(fd,JSON.stringify(p)+'\n');
   if(job.null){
    tick=performance.now();timing.null_attempts++;
    try{const z=Null.draw(p),H=P.discover(z.S);const q={trial:job.trial,id:id+'_NULL',parent_id:id,stage:job.stage,control:true,status:'SUCCESS',S:z.S,H,book:p.book,language:p.language,source_hash:p.source_hash,output_class_F:p.output_class_F,null_receipt:z.null_receipt};fs.writeSync(fd,JSON.stringify(q)+'\n');timing.successes++;}
    catch(e){if(!String(e).includes('block-null rejection cap'))throw e;fs.writeSync(fd,JSON.stringify({trial:job.trial,id:id+'_NULL',parent_id:id,stage:job.stage,control:true,status:'CAP',language:p.language,book:p.book,source_hash:p.source_hash,error:String(e),proposals:2048,per_body_cap:100000})+'\n');timing.caps++;}
    timing.null+=(performance.now()-tick)/1000;
   }
  }
  sharing.push({trial:job.trial,all_decks_identical:ds.every(d=>P.same(d,ds[0])),deck_sha256:sha(ds[0])});
  if(timing.originals%48===0)process.stderr.write(JSON.stringify({blocks:sharing.length,total:jobs.length,utc:new Date().toISOString()})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.TIMING.json',JSON.stringify({...timing,sharing},null,2)+'\n');fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={makeBase,makePacket,run};if(require.main===module)run(...process.argv.slice(2));
