// Original source consulted only after independent result: audit small dense subgraphs.
'use strict';const fs=require('fs'),path=require('path');
const M=require('./idea_marathon_5_20261028.cjs');const root=path.resolve(__dirname,'..'),out=process.env.NOITA_REDTEAM_OUT||path.join(root,'results/red_team_replication_20261029');
let state=20261029;function below(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return state%n;}
const fd=fs.openSync(path.join(out,'generated/ORIGINAL_SUBGRAPH.jsonl'),'w');
for(const cell of ['pure_rotation_D2','cycle83_anchor_site_D2']){
 const packet=JSON.parse(fs.readFileSync(path.join(out,'generated/packets_'+cell+'.jsonl'),'utf8').trim().split('\n')[0]);
 for(let trial=0;trial<48;trial++){
  const ids=Array.from({length:packet.H.length},(_,i)=>i);for(let j=ids.length-1;j>0;j--){const k=below(j+1);[ids[j],ids[k]]=[ids[k],ids[j]];}
  const H=ids.slice(0,3+trial%18).map(i=>packet.H[i]);const g=M.groupoid(packet.S,H).counts,r=M.rapid(packet.S,H);
  fs.writeSync(fd,JSON.stringify({cell,trial,S:packet.S,H,expected:[g.timed_closures,r.R4,g.off_time_agreements,g.off_time_failures]})+'\n');
 }
}
const S=Array.from({length:9},()=>[0]),H=Array.from({length:8},(_,i)=>({i,j:i+1,start:0,end:1,other_start:0,other_end:1,offset:0,length:1,strength:0,arrows:[[0,0]]}));H.push({...H[0],i:0,j:8});
fs.writeFileSync(path.join(out,'ORIGINAL_NINE_RING.json'),JSON.stringify(M.groupoid(S,H).counts,null,2)+'\n');fs.closeSync(fd);
