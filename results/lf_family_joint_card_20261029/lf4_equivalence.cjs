'use strict';
// Post-seal equivalence check: the new LF4 implementation matches295 byte-for-byte.
const fs=require('fs'),path=require('path'),OLD=require('../marathon19_covariant_forgetting_20261029/encoders.cjs');
let packets=0,chars=0;
for(const name of ['development','calibration','main']){
 const lines=fs.readFileSync(path.join(__dirname,'generated',name+'_packets.jsonl'),'utf8').trim().split('\n');
 for(const line of lines){const q=JSON.parse(line);if(q.id!=='LF4'||q.control)continue;
  const k={...q.key,id:'LF4'},e=OLD.engine(k);
  for(let i=0;i<q.pt.length;i++){const z=e.codec(q.pt[i]);if(JSON.stringify(z.out)!==JSON.stringify(q.S[i])||z.guards!==q.trace[i].guards)throw Error('LF4 mismatch');chars+=q.pt[i].length;}
  packets++;
 }
}
fs.writeFileSync(path.join(__dirname,'LF4_EQUIVALENCE.json'),JSON.stringify({status:'PASS',packets,characters:chars,claim:'New generalized LF4 emission and guard match frozen295 LF4 on every LF4 packet; no independent replication claim.'},null,2)+'\n');
