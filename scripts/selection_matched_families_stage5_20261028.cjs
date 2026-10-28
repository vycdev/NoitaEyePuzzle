// Descriptive source repetition and richest-pair offsets; never infer Eye text.
'use strict';
const fs=require('fs'),path=require('path');
const P=require('./selection_matched_families_plants_20261028.cjs'),N=require('./selection_matched_families_null_20261028.cjs');
const R=require('./related_text_models_20261025.cjs'),OUT=path.join(R.ROOT,'results/selection_matched_families_20261028'),GEN=path.join(OUT,'generated');
const OPEN=[24,24,24,5,9,5,20,20,20];
function repetition(pt){let agree=0,den=0,longest=0,occurrences=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  for(let t=Math.max(OPEN[i],OPEN[j])+1;t<Math.min(pt[i].length,pt[j].length);t++){den++;agree+=+(pt[i][t]===pt[j][t]);}
  let prev=new Int16Array(pt[j].length+1),curr=new Int16Array(pt[j].length+1);
  for(let a=OPEN[i]+1;a<pt[i].length;a++){curr.fill(0);for(let b=OPEN[j]+1;b<pt[j].length;b++)if(pt[i][a]===pt[j][b]){const L=prev[b]+1;curr[b+1]=L;if(L>longest){longest=L;occurrences=1;}else if(L===longest)occurrences++;}[prev,curr]=[curr,prev];}
 }return {post_opening_aligned_agreement:agree/den,longest_cross_message_repeat:longest,longest_repeat_occurrences:occurrences};
}
function summary(a){if(!a.length)return null;a.sort((x,y)=>x-y);const q=p=>a[Math.floor(p*(a.length-1))];return {n:a.length,min:a[0],q025:q(.025),median:q(.5),q975:q(.975),max:a.at(-1),mean:a.reduce((a,b)=>a+b)/a.length};}
function run(){const c=N.clock('stage5 before source/offset descriptions');if(c.remaining_s<2400){N.put(path.join(OUT,'STAGE5.json'),{status:'NOT_RUN',reason:'fewer than40minutes remain',clock:c});return;}
 const eye=N.read(path.join(OUT,'EYE_SCORES.json')),laws=eye.P2.filter(r=>r.descriptive_classification==='compatible').map(r=>r.law),memo=new Map(),rows=[];
 for(let law of laws){const trials=new Set(N.read(path.join(GEN,'P2_'+law+'_MATCHING.json')).trials),draws=fs.readFileSync(path.join(GEN,'P2_'+law+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse).filter(r=>trials.has(r.trial));const metrics=[],offsets={},counts=[];let four=0,exact=0;
  for(let r of draws){if(!memo.has(r.trial)){if(memo.size%256===0){N.clock('stage5 sources '+memo.size);console.log(JSON.stringify({law,sources:memo.size}));}memo.set(r.trial,repetition(P.source(r.trial).pt));}metrics.push(memo.get(r.trial));const key=JSON.stringify(r.richest.offsets);offsets[key]=(offsets[key]||0)+1;counts.push(r.richest.offsets.length);four+=r.richest.offsets.length>=4;exact+=key==='[-25,5,10,40]';}
  const hs=Object.entries(offsets).map(([s,n])=>({offsets:JSON.parse(s),count:n})).sort((a,b)=>b.count-a.count||JSON.stringify(a.offsets).localeCompare(JSON.stringify(b.offsets)));
  const equalCounts=draws.filter(r=>r.v[0]===18&&r.v[4]===69),equalMetrics=equalCounts.map(r=>memo.get(r.trial));
  rows.push({law,prior:'P2',matching_plants:draws.length,source_repetition:Object.fromEntries(['post_opening_aligned_agreement','longest_cross_message_repeat','longest_repeat_occurrences'].map(k=>[k,summary(metrics.map(x=>x[k]))])),
   exact_Eye_passage_closure_count_matches:equalCounts.length,exact_count_match_repetition:Object.fromEntries(['post_opening_aligned_agreement','longest_cross_message_repeat','longest_repeat_occurrences'].map(k=>[k,summary(equalMetrics.map(x=>x[k]))])),
   exact_count_match_offset_sets:equalCounts.map(r=>({trial:r.trial,richest:r.richest})),richest_offset_count:summary(counts),four_or_more_offsets:four,exact_W1E2_offset_set:exact,richest_offset_sets:hs});
 }
 N.put(path.join(GEN,'SOURCE_REPETITION.json'),[...memo].map(([trial,x])=>({trial,...x})));
 N.put(path.join(OUT,'STAGE5.json'),{status:'COMPLETE',P1:'UNAVAILABLE; no P1/P2 comparison can be estimated',P2:rows,
   matching_definition:'Frozen descriptive own-law primary corrected p>=.05; these are typical model plants, not plaintext estimates or proof that a plant matches every Eye endpoint. Exact Eye passage/closure matches are reported separately in EYE_SCORES.',
   repetition_definition:'Across distinct messages after each longest opening+fork: fraction of same-index characters equal, maximum exact common substring length at any two positions, and number of endpoint pairs attaining that global maximum.',
   Eye_richest_pair:'W1 to E2 offsets[-25,+5,+10,+40]',source_cases:memo.size,clock:N.clock('stage5 source/offset checkpoint')});
 console.log(JSON.stringify({status:'COMPLETE',laws:rows.length,source_cases:memo.size}));
}
if(require.main===module)run();
