'use strict';
const fs=require('fs'),D=require('./isomorph_selection_matched_20261028.cjs'),R=require('./repeat_map_20261029.cjs');
let x=fs.readFileSync('results/self_window_encoder_screen_20261029/generated/selected.jsonl','utf8').trim().split('\n').map(JSON.parse);
let indices=[0,1,2,128,129,130,256,257,258,384,385,386,512,513,640,641];
let out=indices.map(i=>{let b=x[i].packet.S,h=D.detect(b).canonical,g=R.graph(b.map(z=>z.length),h);return {i,windows:R.selfDetect(b).map(w=>[w.i,w.offset,w.start,w.other_start,w.length,w.strength,w.literal_equalities,Array.from({length:w.length},(_,k)=>g.same(w.i,w.start+k,w.i,w.other_start+k)?1:0).reduce((a,b)=>a+b,0)]).sort((a,b)=>{for(let k=0;k<a.length;k++)if(a[k]!==b[k])return a[k]-b[k];return 0})};});
fs.writeFileSync('results/self_window_complete_screen_20261029/generated/historical16.json',JSON.stringify(out));
