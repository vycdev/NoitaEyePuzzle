'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'../..');
const source=require(root+'/results/qt_locked_cells_independent_replication_20261030/source597.cjs');
const core=require(root+'/results/marathon31_delayed_commit_20261030/core.cjs');
const keygen=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs').key;
const detector=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function run(k,word,r,mutant='') {
 let deck=k.deck.slice(),previous=null,trace=[],out=[];
 for(const a of word){let site=k.read[a%r], guard=previous!==null && deck[site]===previous;
  let use=guard?k.spare:site;
  if(mutant==='one' && guard && a>=r)use=site;
  let c=deck[use];out.push(c);
  if(mutant==='persist' && guard)[deck[site],deck[k.spare]]=[deck[k.spare],deck[site]];
  let action=k.actions[mutant==='action'?a%r:a]; deck=action.map(i=>deck[i]);
  trace.push([c,site,guard,deck.slice()]);previous=c;
 }return {out,trace};
}
function main(jobs,out){let fd=fs.openSync(out,'wx');for(const trial of jobs.trials){
 const b=source.sourceKey({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:jobs.stage});
 const c=core.key('RA12',b.key,trial),k=keygen('K0',c,trial);Object.assign(k,{kind:'K0',id:'K0',d:0,guard:true,spare:Array.from({length:83},(_,i)=>i).find(p=>!k.read.includes(p))});
 for(const r of [k.read.length,10,21]){const enc=b.pt.map(x=>run(k,x,r)),S=enc.map(x=>x.out);
  const q={id:r===k.read.length?'K0':'R'+r,r,trial,stage:jobs.stage,key:k,pt:b.pt,S,H:detector.detect(S).H,trace:enc.map(x=>x.trace),source_hash:sha(b.pt),key_hash:sha(k),book:b.book,source_rejections:b.rejections,source_attempts:b.structural_attempts,key_attempts:b.key.attempts,core_attempts:k.core_attempts,language:trial%9<3?'en':'fi'};
  fs.writeSync(fd,JSON.stringify(q)+'\n');
 }}fs.closeSync(fd);}
if(require.main===module)main(JSON.parse(fs.readFileSync(process.argv[2])),process.argv[3]);
module.exports={run,main};
