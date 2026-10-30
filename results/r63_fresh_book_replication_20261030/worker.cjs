'use strict';
// The source/key/encoder/detector closure is shared. No measurement reducers used here.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const [mode,jobfile,dest,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobfile));
const bibliography=JSON.parse(fs.readFileSync(__dirname+'/BIBLIOGRAPHY.json'));
const factory=path.resolve(__dirname,'generated/factory');
process.env.NOITA_DATA_ROOT=factory+'/public';
const W=require(factory+'/worker621.cjs'),V=factory+'/reused611/vendor';
const T=require(V+'/results/marathon31_delayed_commit_20261030/source.cjs');
const TC=require(V+'/results/marathon31_delayed_commit_20261030/tc109.cjs');
const Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const normalized=require(V+'/scripts/repetition_structure_20261029.cjs').load().map((b,i)=>{
 const sha=crypto.createHash('sha256').update(b.text).digest('hex'),p=bibliography.candidates[i];
 if(b.book!==p.id||sha!==p.normalized_sha256||b.text.length!==p.normalized_characters)throw Error('normalization pin');
 return {id:b.book,language:b.language,characters:b.text.length,normalized_sha256:sha,alphabet:b.alphabet};
});
fs.writeFileSync(dest+'.normalization.json',JSON.stringify(normalized,null,2)+'\n');
function direct(q){
 const begin=process.hrtime.bigint();
 const spec={id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage};
 const source=T.editedSource(spec),middle=process.hrtime.bigint(),key=TC.makeKey({...spec,trial:spec.key_trial},source.alphabet.length);
 const core=Core.key('RA12',key,q.trial);
 return {base:{...source,key},core,source_seconds:Number(middle-begin)/1e9,key_core_seconds:Number(process.hrtime.bigint()-middle)/1e9};
}
const fd=fs.openSync(dest,'wx'),fail=fs.openSync(dest+'.attempts.jsonl','wx');
for(let index=0;index<jobs.length;index++){
 const q=jobs[index],started=Date.now();if(Date.now()/1000>=+deadline)throw Error('deadline');
 try{
  const {base:b,core,source_seconds,key_core_seconds}=direct(q);let discovery_recheck_seconds=0;
  if(mode==='equivalence'){
   const original=W.base(q.trial,q.stage);
   for(const name of ['pt','key','book','structural_attempts','rejections','baseline_events','rejected_plans'])if(!same(b[name],original.base[name]))throw Error('base adapter mismatch '+name);
   if(!same(core,original.core))throw Error('core adapter mismatch');
  }
  if(b.book.id!==q.book||b.book.language!==q.language)throw Error('book selector');
  for(const id of ['R_6_3','K0']){
   const core_hash=crypto.createHash('sha256').update(JSON.stringify(core)).digest('hex');
   const p=W.packet({...q,id,null:false,core_hash},b,core);
   if(p.language!==q.language)throw Error('language metadata');
   if(mode==='pilot'){
    const start=process.hrtime.bigint(),h=W.canonical(p.S);discovery_recheck_seconds+=Number(process.hrtime.bigint()-start)/1e9;
    if(!same(h,p.H))throw Error('discovery timing replay');
   }
   fs.writeSync(fd,JSON.stringify(p)+'\n');
  }
  fs.writeSync(fail,JSON.stringify({...q,status:'SUCCESS',structural_attempts:b.structural_attempts,source_rejections:b.rejections,rejected_plans:b.rejected_plans,key_attempts:b.key.attempts,core_attempts:core.core_attempts,source_seconds,key_core_seconds,discovery_recheck_seconds,seconds:(Date.now()-started)/1000})+'\n');
 }catch(error){fs.writeSync(fail,JSON.stringify({...q,status:'MISSING',error:String(error),stack:error.stack,seconds:(Date.now()-started)/1000})+'\n');if(mode==='equivalence')throw error;}
 if((index+1)%16===0)process.stderr.write(JSON.stringify({mode,blocks:index+1,total:jobs.length})+'\n');
}
fs.closeSync(fd);fs.closeSync(fail);
