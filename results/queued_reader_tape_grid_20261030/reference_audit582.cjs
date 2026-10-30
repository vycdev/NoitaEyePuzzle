'use strict';
// Compare new driver reference implementations with the exact inherited codec.
const fs=require('fs'),path=require('path'),root=path.resolve(__dirname,'../..');
const M=require('./machines582.cjs'),K=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);let groups=0,characters=0;
for(const stage of ['physical','pilot','main'])for(const line of fs.readFileSync(__dirname+'/generated/'+stage+'/packets.jsonl','utf8').trim().split('\n')){
 const q=JSON.parse(line);if(q.control||!['K0','LF4_TC6'].includes(q.id))continue;
 const k={...q.key,id:q.id==='K0'?'K0':'TC6',H:q.id==='K0'?0:3};
 for(let i=0;i<9;i++){
  const a=K.codec(k,q.pt[i]),b=M.codec(q.key,q.pt[i]);
  if(!same(a.out,q.S[i])||!same(a.out,b.out)||a.guards!==b.guards||!same(K.codec(k,q.S[i],true).out,q.pt[i]))throw Error('reference disagreement');
  characters+=q.pt[i].length;
 }groups++;
}
fs.writeFileSync(__dirname+'/REFERENCE_AUDIT.json',JSON.stringify({status:'PASS',groups,characters,method:'Exact inherited k0/LF4 codec compared to new reference driver on all supplied-key originals; no new groups.'},null,2)+'\n');
