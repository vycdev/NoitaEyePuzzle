'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'../..');
const source=require(root+'/results/qt_locked_cells_independent_replication_20261030/source597.cjs');
const core=require(root+'/results/marathon31_delayed_commit_20261030/core.cjs');
const keygen=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs').key;
const detector=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const machine=require('./physical627.cjs');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function packet(trial,stage){
 let b=source.sourceKey({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage});
 let c=core.key('RA12',b.key,trial),k=keygen('TC6',c,trial);
 Object.assign(k,{kind:'LF4',d:0,spare:Array.from({length:83},(_,i)=>i).find(p=>!k.read.includes(p))});
 return [false,true].map(guard=>{
  let runs=b.pt.map(p=>machine.run(k,p,guard)), S=runs.map(r=>r.out);
  return {trial,stage,arm:guard?'guard':'NG',key:k,pt:b.pt,S,H:detector.detect(S).H,book:b.book,language:trial%9<3?'en':'fi',source_hash:hash(b.pt),key_hash:hash(k),source_rejections:b.rejections,rejected_plans:b.rejected_plans,source_attempts:b.structural_attempts,key_attempts:b.key.attempts,core_attempts:k.core_attempts,guards:runs.flatMap(r=>r.trace).filter(t=>t.guard).length,selected_guards:runs.flatMap(r=>r.trace).filter(t=>t.selected).length};
 });
}
if(require.main===module){let job=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');for(let id of job.trials)for(let p of packet(id,job.stage))fs.writeSync(fd,JSON.stringify(p)+'\n');fs.closeSync(fd)}
module.exports={packet};
