'use strict';
const readline=require('readline'),fs=require('fs');
const {F,S}=require('../key_selected_return_20261031/factory754.cjs');
(async()=>{for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){if(!line)continue;const q=JSON.parse(line);if(q.mode==='close')break;let out;
if(q.mode==='keys')out=q.trials.map(trial=>({trial,key:F.build(q.arm||'K0',q.A,trial)}));
else if(q.mode==='sources')out=q.trials.map(trial=>({trial,source:S.make('BASELINE',trial)}));
else throw Error('mode');fs.writeSync(1,JSON.stringify(out)+'\n');}})().catch(e=>{console.error(e);process.exitCode=1;});
