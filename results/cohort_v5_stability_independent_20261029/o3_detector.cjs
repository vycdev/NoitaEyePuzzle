'use strict';
const fs=require('fs');
const detector=require('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/detector.cjs');
const path='/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl';
const packets=fs.readFileSync(path,'utf8').trim().split('\n').map(JSON.parse).filter(p=>p.id==='O3'&&p.stage==='confirm');
const selected=['en','fi'].flatMap(lang=>packets.filter(p=>p.language===lang).sort((a,b)=>a.trial-b.trial).slice(0,2));
const checks=selected.map(p=>{const result=detector.detect(p.S);const normalize=h=>h.map(x=>[x.i,x.j,x.start,x.end,x.other_start,x.other_end,x.offset,x.length,x.strength,x.distinct,x.literal_equalities,JSON.stringify(x.arrows)].join('|')).sort();const a=normalize(result.H),b=normalize(p.H);return {trial:p.trial,language:p.language,detected:a.length,saved:b.length,equal:JSON.stringify(a)===JSON.stringify(b)};});
const result={utc:new Date().toISOString(),checks,all_match:checks.every(x=>x.equal),scope:'Pinned step172 detector; not independent detector implementation.'};
fs.writeFileSync('results/cohort_v5_stability_independent_20261029/O3_WINDOW_AUDIT.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
