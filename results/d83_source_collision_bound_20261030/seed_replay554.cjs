'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const W=require('./worker554.cjs'),ROOT=path.resolve(__dirname,'../..'),OLD=ROOT+'/results/prime_degree_group_registers_20261030';
const T=require(OLD+'/source.cjs'),E=require(OLD+'/encoders.cjs');
const canon=W.canon,sha=x=>crypto.createHash('sha256').update(canon(x)).digest('hex');
const rng=(...tags)=>E.prng(crypto.createHash('sha256').update(canon([554000000,...tags])).digest().readUInt32LE(0));
let sources=[],keys=0;
for(let stage of ['pilot','main']){
 const qs=fs.readFileSync(__dirname+'/generated/'+stage+'_packets.jsonl','utf8').trim().split('\n').map(JSON.parse),books=new Set();
 for(let q of qs){
  if(q.id!=='K0'){
   let r=rng('key',q.id,q.trial),D=E.shuffle(Array.from({length:83},(_,i)=>i),r),initial=[r.below(2)?1:-1,r.below(83)];
   if(canon(D)!==canon(q.key.D)||canon(initial)!==canon(q.key.initial))throw Error('key replay');keys++;
  }
  if(books.has(q.book))continue;books.add(q.book);
  let b=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:'554'});
  if(canon(b.pt)!==canon(q.pt))throw Error('source replay');
  sources.push({stage,trial:q.trial,book:q.book,source_hash:sha(q.pt),characters:q.pt.flat().length});
 }
}
fs.writeFileSync(__dirname+'/SEED_REPLAY.json',JSON.stringify({status:'PASS',key_label_and_initial_replays:keys,source_replays:sources,canonical_comparisons:true},null,2)+'\n',{flag:'wx'});
