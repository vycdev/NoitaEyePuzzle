'use strict';
// Small red-team supplement: recreate the local masks, without plants or Eye.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..');
const protocol=JSON.parse(fs.readFileSync(__dirname+'/PROTOCOL.json'));
function clock(stage){const now=new Date(),charged=(now-Date.parse(protocol.start_utc))/1000;if(charged>=12600)throw Error('3.5 hour cap');fs.appendFileSync(__dirname+'/CLOCK.jsonl',JSON.stringify({stage,utc:now.toISOString(),charged_seconds:charged})+'\n');}
clock('Stage4 before fresh local UR detector replay');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const input=ROOT+'/results/marathon10_20261029/generated/confirm_packets.jsonl';
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const receipts=[];
for(const line of fs.readFileSync(input,'utf8').trim().split('\n')){
 const q=JSON.parse(line);if(q.id!=='UR')continue;
 const h=D.detect(q.S).canonical;
 receipts.push({trial:q.trial,saved_detect_flag:q.detect,saved_hits:q.H.length,fresh_hits:h.length,byte_identical:sha(h)===sha(q.H)});
}
const output={packets:receipts.length,all_saved_masks_match_local_detector:receipts.every(x=>x.byte_identical),empty_masks:receipts.filter(x=>x.fresh_hits===0).length,receipts};
if(output.packets!==256)throw Error('UR cohort size');
fs.writeFileSync(__dirname+'/TB_DETECTOR.json',JSON.stringify(output,null,2)+'\n',{flag:'wx'});
clock('Stage4 local UR detector replay checkpoint');
