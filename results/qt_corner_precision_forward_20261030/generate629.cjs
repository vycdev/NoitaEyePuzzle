'use strict';
const fs=require('fs'),crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane7';
const source=require(root+'/results/qt_locked_cells_independent_replication_20261030/source597.cjs');
const core=require(root+'/results/marathon31_delayed_commit_20261030/core.cjs');
const keygen=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs').key;
const detector=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const {machine}=require('./machine629.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function make(id,b,trial){let c=core.key('RA12',b.key,trial),kind=id==='K0'?'K0':'QT',tape=id==='K0'?'K0':'TC6',k=keygen(tape,c,trial);return Object.assign(k,{id,kind,tape,d:kind==='QT'?3:0,guard:true,spare:Array.from({length:83},(_,i)=>i).find(p=>!k.read.includes(p))});}
function run(trials,stage,out){let fd=fs.openSync(out,'wx');for(const trial of trials){
 let b=source.sourceKey({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage});
 for(const id of ['K0','QT_TC6_3']){let k=make(id,b,trial),enc=b.pt.map(p=>machine(k,p)),S=enc.map(x=>x.out);
 for(let i=0;i<9;i++)if(JSON.stringify(machine(k,S[i],true).out)!==JSON.stringify(b.pt[i]))throw Error('decode');
 let q={id,trial,stage,key:k,pt:b.pt,S,H:detector.detect(S).H,source_hash:sha(b.pt),key_hash:sha(k),book:b.book,source_rejections:b.rejections,source_attempts:b.structural_attempts,key_attempts:b.key.attempts,core_attempts:k.core_attempts,language:trial%9<3?'en':'fi',guards:enc.flatMap(x=>x.trace).filter(x=>x[2]).length,selected_guards:enc.flatMap(x=>x.trace).filter(x=>x[3]).length};fs.writeSync(fd,JSON.stringify(q)+'\n');
 }}fs.closeSync(fd);}
if(require.main===module){let a=JSON.parse(fs.readFileSync(process.argv[2]));run(a.trials,a.stage,process.argv[3]);}
module.exports={make,run};
