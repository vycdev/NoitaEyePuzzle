'use strict';
const fs=require('fs'),assert=require('assert');
const rows=fs.readFileSync('results/self_window_encoder_screen_20261029/generated/selected.jsonl','utf8').trim().split('\n').map(JSON.parse);
const tb=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs');
const o=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/worker.cjs');
const q=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/encoders.cjs');
let result=[];
const selection=process.argv[2]==='final'?JSON.parse(fs.readFileSync('results/self_window_complete_screen_20261029/generated/validation_selection.json')).codec:[0,1,128,129,256,257,384,385,512,513,640,641];
for(const i of selection){
 if(rows[i].cohort==='141') continue;
 let row=rows[i],p=row.packet,codec=row.cohort==='TB3'||row.cohort==='TB6'?tb.codec:row.cohort==='O3'?o.codec:q.codec;
 for(let j=0;j<9;j++){let z=codec(p.key,p.pt[j]);let out=Array.isArray(z)?z:z.out;assert.deepStrictEqual(out,p.S[j]);let back=codec(p.key,out,true);assert.deepStrictEqual(Array.isArray(back)?back:back.out,p.pt[j]);}
 result.push({index:i,cohort:row.cohort,characters:p.S.flat().length,pass:true});
}
fs.writeFileSync('results/self_window_complete_screen_20261029/generated/producer_roundtrip.json',JSON.stringify(result));
