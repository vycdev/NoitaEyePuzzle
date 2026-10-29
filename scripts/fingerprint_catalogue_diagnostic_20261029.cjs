// Only regenerate the identical two capped pilot attempts, never new cells or Eyes.
'use strict';
const fs=require('fs'),path=require('path');
const P=require('./fingerprint_catalogue_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
const F=require('./family_discrimination_20261027.cjs'),D=require('./isomorph_selection_matched_20261028.cjs'),M=require('./idea_marathon_5_20261028.cjs');
const OUT=path.join(R.ROOT,'results/fingerprint_catalogue_20261029'),GEN=path.join(OUT,'generated');
const protocol=JSON.parse(fs.readFileSync(path.join(OUT,'PROTOCOL.json'))),pilot=JSON.parse(fs.readFileSync(path.join(OUT,'PILOT.json')));
if(pilot.passed)throw Error('Not a post-failure diagnostic');
const rows=[];
for(let id of ['pure_rotation_D2','cycle83_anchor_site_D2']){
 const cell=protocol.cells.find(c=>c.id===id),p=P.source(0,2),k=P.makeKey(cell,p.c.alphabet.length,0),S=p.pt.map(s=>F.encode(k,s));
 S.forEach((s,i)=>R.eq(F.decode(k,s),p.pt[i]));
 let t=performance.now(),H=D.detect(S).canonical,detect_s=(performance.now()-t)/1000;
 t=performance.now();const s1=M.stage1stats(H),rapid=M.rapid(S,H),rapid_s=(performance.now()-t)/1000;
 const pairCounts={};for(let h of H){const q=h.i+','+h.j;pairCounts[q]=(pairCounts[q]||0)+1;}
 const row={cell:id,trial:0,identical_attempt_replay:true,detector_seconds:detect_s,rapid_seconds:rapid_s,
  F1:s1.total,F2:s1.extra,F3:s1.max_offsets,F4:null,F5:rapid.R4,F6:null,F7:P.union(H),F9:null,F10:P.gapProfile(S,H),
  passages_per_pair:pairCounts,interpretation:'The exact same already-attempted packet and key. Fast endpoints extracted after pilot stop; exhaustive groupoid is deliberately not rerun. Not a replacement power case, full catalogue, threshold change or Eye lookup.'};
 fs.writeFileSync(path.join(GEN,'DIAGNOSTIC_'+id+'.json'),JSON.stringify({p,k,S,H,row})+'\n',{flag:'wx'});rows.push(row);
}
fs.writeFileSync(path.join(OUT,'RUNTIME_DIAGNOSTIC.json'),JSON.stringify({status:'POST_STOP_SAME_ATTEMPT_DIAGNOSTIC',rows,no_new_plants:true,no_groupoid_rerun:true,no_eye_access:true},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(rows));
