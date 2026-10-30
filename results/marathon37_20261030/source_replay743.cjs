'use strict';
const fs=require('fs'),crypto=require('crypto'),S=require('./source743.cjs');
S.TC.codec=()=>{throw Error('source replay attempted cipher');};
const protocol=JSON.parse(fs.readFileSync(__dirname+'/PROTOCOL.json')),fd=fs.openSync(__dirname+'/generated/source_all_laws_eight_seed_replay.jsonl','wx');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
for(const trial of protocol.source_trials.slice(0,8)){const b=S.base(trial);for(const law of ['BASELINE',...S.LAWS]){const s=S.make(law,trial,b);fs.writeSync(fd,JSON.stringify({...s,curves:S.curves(s.pt),bits:S.bits(s),equality_graph_hash:sha(S.canonical(s.pt))})+'\n');}}
fs.closeSync(fd);
