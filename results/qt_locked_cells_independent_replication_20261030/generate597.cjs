'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'../..');
const source=require('./source597.cjs');
const core=require(root+'/results/marathon31_delayed_commit_20261030/core.cjs');
const keygen=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs').key;
const detector=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const machine=require('./encoder597.cjs');
const ids=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function make(id,base,trial){
 const c=core.key('RA12',base.key,trial),kind=id==='K0'?'K0':id==='LF4_TC6'?'LF4':'QT';
 const tape=kind==='K0'?'K0':kind==='LF4'?'TC6':id.split('_')[1];
 const key=keygen(tape,c,trial);Object.assign(key,{id,kind,tape,d:kind==='QT'?+id.split('_')[2]:0,guard:true,spare:Array.from({length:83},(_,i)=>i).find(p=>!key.read.includes(p))});return key;
}
function run(trials,stage,out){let fd=fs.openSync(out,'wx');for(const trial of trials){
 let b=source.sourceKey({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage});
 for(const id of ids){let k=make(id,b,trial), enc=b.pt.map(p=>machine.run(k,p)), S=enc.map(x=>x.out);
 for(let i=0;i<9;i++)if(JSON.stringify(machine.run(k,S[i],true).out)!==JSON.stringify(b.pt[i]))throw Error('decode');
 let q={id,trial,stage,control:false,key:k,pt:b.pt,S,H:detector.detect(S).H,source_hash:sha(b.pt),key_hash:sha(k),book:b.book,source_rejections:b.rejections,source_attempts:b.structural_attempts,key_attempts:b.key.attempts,core_attempts:k.core_attempts,language:trial%9<3?'en':'fi',guards:enc.flatMap(x=>x.trace).filter(x=>x[2]).length,selected_guards:enc.flatMap(x=>x.trace).filter(x=>x[3]).length};
 fs.writeSync(fd,JSON.stringify(q)+'\n');
 }
 }fs.closeSync(fd);
}
if(require.main===module){let a=JSON.parse(fs.readFileSync(process.argv[2]));run(a.trials,a.stage,process.argv[3]);}
module.exports={make,run};
