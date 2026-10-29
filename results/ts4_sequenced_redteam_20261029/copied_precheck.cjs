'use strict';
const fs=require('fs'),assert=require('assert'), W=require('./worker.cjs');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/';
const read=f=>fs.readFileSync(f,'utf8').trim().split('\n').map(JSON.parse);
for(const [stage,n] of [['pilot',4],['confirm',8]]){
 const qs=read(root+'marathon13_20261029/generated/'+stage+'_packets.jsonl').filter(x=>x.id==='TS4'&&!x.control).slice(0,n);
 for(const q of qs){let p=W.packet(q.trial,'TS4',false);for(const key of ['S','pt','key','values','H','trace','book','language','edits','structural_attempts'])assert.deepStrictEqual(p[key],q[key],key);}
}
for(const q of read(root+'tc_late_onset_20261029/generated/confirm_packets.jsonl').filter(x=>x.id==='TB3').slice(0,8)){
 const p=W.packet(q.trial,'TB3',false);for(const key of ['S','pt','key','values','H','trace','book','language'])assert.deepStrictEqual(p[key],q[key],key);
}
fs.writeFileSync(process.argv[2],JSON.stringify({status:'PASS',copied_runtime_TS4:12,copied_runtime_TB3:8,modules:Object.keys(require.cache).sort()},null,2)+'\n');
