'use strict';
// Read historical code/dependencies without writing another clone.
const fs=require('fs'),path=require('path'),Module=require('module'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),LANE='/Users/vycdev/code/NoitaEyePuzzle',resolve=Module._resolveFilename;
Module._resolveFilename=function(request,parent,...rest){
 if(typeof request==='string'&&request.startsWith(ROOT+'/results/eye_map_source_20261030/generated/'))request=LANE+request.slice(ROOT.length);
 return resolve.call(this,request,parent,...rest);
};
const V=LANE+'/results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030',TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs'),M=require(ROOT+'/results/eye_map_source_20261030/machine740.cjs'),K=require(ROOT+'/results/k0_arc_bridge_20261102/keys870.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function bases(q){
 const b=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),core=Core.key('RA12',b,q.trial),ir=M.key('IRREG_R6_3',core,q.A,q.trial);
 const rng=Core.rng('870-irreg-regions',q.trial),extra=ids(83).filter(p=>!ir.read.includes(p));
 for(let i=extra.length-1;i>0;i--){const j=rng.below(i+1);[extra[i],extra[j]]=[extra[j],extra[i]];}
 ir.regionF=ir.read.concat(extra.slice(0,41-q.A));ir.regionN=ids(83).filter(p=>!ir.regionF.includes(p));
 const out={...q,base:b,ir,seed:crypto.createHash('sha256').update(JSON.stringify([271000000,'core8',q.trial])).digest().readUInt32LE(0)};
 if(q.check){out.old000=K.build(b,q.trial,'K0P','FIXED',3);out.old111=K.build(ir,q.trial,'K0P','IRREG',3);
  const zero=K.build(ir,q.trial,'K0P','IRREG',0),seq=Array.from({length:1027},(_,i)=>(i*i+7*i+3)%q.A),r=M.codec(zero,seq);out.delay0={seq,out:r.out,back:M.codec(zero,r.out,true).out,final_queue:r.state.q};
 }
 return out;
}
if(require.main===module){const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');for(const q of jobs)fs.writeSync(fd,JSON.stringify(bases(q))+'\n');fs.closeSync(fd);}
