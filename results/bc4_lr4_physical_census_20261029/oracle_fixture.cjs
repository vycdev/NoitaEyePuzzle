'use strict';
// Development oracle only; no fresh draws.
const fs=require('fs'),E=require('../marathon17_20261029/encoders.cjs');
const p='/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029/generated/pilot_packets.jsonl';
const rows=fs.readFileSync(p,'utf8').trim().split('\n').map(JSON.parse);
const bases=['en','fi'].map(l=>rows.find(x=>x.id==='TB3-S0'&&x.language===l&&!x.control));
if(bases.some(x=>!x))throw Error('missing fixture');
const out=[];
for(const b of bases)for(const arm of ['TB3','BC4','LR4'])for(const control of [false,true]){
 let k=E.key(arm,b.key,b.trial);if(control)k=E.shuffled(k,b.trial);const e=E.engine(k);
 out.push({language:b.language,trial:b.trial,arm,control,base:b.key,pt:b.pt,key:k,trace:b.pt.map(x=>e.codec(x,false,true))});
}
fs.writeFileSync(__dirname+'/generated/oracle_saved.json',JSON.stringify(out),{flag:'wx'});
