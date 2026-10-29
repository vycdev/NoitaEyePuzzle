'use strict';
// Replay saved plants only; never draw replacement or new reference packets.
const fs=require('fs'),path=require('path');
const E=require('./marathon9_worker.cjs');
const ROOT=path.resolve(__dirname,'../..'),W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const target=JSON.parse(fs.readFileSync(__dirname+'/CALIBRATION.json')).mean;
const out=[],checks=[];
for(const label of ['pilot','main']){
 const lines=fs.readFileSync(__dirname+'/generated/'+label+'_packets.jsonl','utf8').trim().split('\n');
 const seen=new Set();
 for(const line of lines){
  const p=JSON.parse(line),tag=p.id+'/'+p.language;if(seen.has(tag))continue;seen.add(tag);
  const q={id:p.id,trial:p.trial,stage:p.stage},replay=E.packet(q,target);
  if(JSON.stringify(replay)!==line)throw Error('saved complete packet byte mismatch');
  const source=W.totalEye(p.trial,.6),key=E.key(p.id,source.alphabet.length,p.trial,target);
  out.push({packet:p,key,plaintext:source.pt});checks.push({id:p.id,trial:p.trial,stage:p.stage,language:p.language,complete_packet_byte_exact:true});
 }
}
fs.writeFileSync(__dirname+'/generated/validation_replays.json',JSON.stringify(out)+'\n',{flag:'wx'});
fs.writeFileSync(__dirname+'/SEED_REPLAY.json',JSON.stringify({n:checks.length,all_byte_exact:true,checks},null,2)+'\n',{flag:'wx'});
