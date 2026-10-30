'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'../..'),source=require('./source625.cjs');
const core=require(root+'/results/marathon31_delayed_commit_20261030/core.cjs');
const keys=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
const detect=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const engine=require('./engine625.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function make(id,b,t){let c=core.key('RA12',b.key,t),k=keys.key(id==='core8'?'K0':id,c,t);Object.assign(k,{id,spare:Array.from({length:83},(_,i)=>i).find(i=>!k.read.includes(i))});return k;}
function run(trials,stage,file){const fd=fs.openSync(file,'wx');for(const trial of trials){
 const b=source.sourceKey({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage});
 for(const id of ['TC4','TC6','core8']){const k=make(id,b,trial),enc=b.pt.map(x=>engine.run(k,x)),S=enc.map(x=>x.out);
 if(id==='core8')for(let i=0;i<9;i++){let state=keys.initial({...k,id:'K0'});for(let j=0;j<b.pt[i].length;j++){const z=keys.tick({...k,id:'K0'},state,b.pt[i][j]);if(z.value!==enc[i].trace[j].c||JSON.stringify(z.state.D)!==JSON.stringify(enc[i].trace[j].deck))throw Error('K0 tick mismatch');state=z.state;}}
 const q={id,trial,stage,key:k,pt:b.pt,S,H:detect.detect(S).H,source_hash:sha(b.pt),book:b.book,source_rejections:b.rejections,source_attempts:b.structural_attempts,key_attempts:b.key.attempts,core_attempts:k.core_attempts,language:trial%9<3?'en':'fi',guards:enc.flatMap(x=>x.trace).filter(x=>x.guard).length,selected_guards:enc.flatMap(x=>x.trace).filter(x=>x.selected).length};fs.writeSync(fd,JSON.stringify(q)+'\n');}
 }fs.closeSync(fd);}
if(require.main===module){let j=JSON.parse(fs.readFileSync(process.argv[2]));run(j.trials,j.stage,process.argv[3]);}module.exports={run,make};
