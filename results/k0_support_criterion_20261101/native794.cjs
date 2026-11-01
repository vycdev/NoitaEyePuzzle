'use strict';
process.stderr.write('794_NATIVE_CONTROL_ENTRY\n');
const fs=require('fs'),P='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030',
 C=require(P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030/core.cjs'),
 E=require(P+'/generated/closure/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),out=[];
for(const q of jobs){
 if(q.kind==='replay'){
  const T=E.pull(q.S.length,q.tape),U=T.map(p=>q.S[p]);
  out.push({id:q.id,T,U,accepted:q.read.every(p=>U[p]!==q.read[q.letter])});
 }else if(q.kind==='supplied_base'){
  // One supplied synthetic base, no TC109 source draw or rejection campaign.
  const core=C.key('RA12',q.base,q.trial),k=E.key('K0',core,q.trial);
  out.push({id:q.id,read:k.read,S:k.S,actions:k.actions,tapes:k.tapes,
            attempts:k.core_attempts,H:k.H});
 }else throw Error('unknown native control kind');
}
fs.writeFileSync(process.argv[3],JSON.stringify(out)+'\n');
