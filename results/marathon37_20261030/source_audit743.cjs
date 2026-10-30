'use strict';
const fs=require('fs'),S=require('./source743.cjs');
S.TC.codec=()=>{throw Error('source-only audit attempted a cipher call');};
const crypto=require('crypto'),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const protocol=JSON.parse(fs.readFileSync(__dirname+'/PROTOCOL.json')),fd=fs.openSync(__dirname+'/generated/source_audit.jsonl','wx');
for(const trial of protocol.source_trials){const b=S.base(trial);for(const law of ['BASELINE',...S.LAWS]){const x=S.make(law,trial,b);fs.writeSync(fd,JSON.stringify({...x,curves:S.curves(x.pt),bits:S.bits(x),equality_graph_hash:sha(S.canonical(x.pt))})+'\n');}}
fs.closeSync(fd);
