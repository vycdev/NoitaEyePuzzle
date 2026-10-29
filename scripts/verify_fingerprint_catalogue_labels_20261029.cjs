// Synthetic common-label conjugacy audit, without repeating dense groupoid scans.
'use strict';
const fs=require('fs'),path=require('path');
const R=require('./related_text_models_20261025.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const M=require('./idea_marathon_5_20261028.cjs'),C=require('./selection_matched_families_plants_20261028.cjs'),P=require('./fingerprint_catalogue_20261029.cjs');
const OUT=path.join(R.ROOT,'results/fingerprint_catalogue_20261029'),GEN=path.join(OUT,'generated');
if(!fs.existsSync(path.join(OUT,'PILOT.json')))throw Error('Wait for pilot children to finish');
const files=fs.readdirSync(GEN).filter(n=>/^pilot_.*_AUDIT\.json$/.test(n));let arrows=0;
for(let [j,file]of files.entries()){
 const z=JSON.parse(fs.readFileSync(path.join(GEN,file))),g=R.shuffle(R.ids(83),R.A.rng(202610292314+700000000+j*127));
 const T=z.S.map(s=>s.map(x=>g[x])),renamed=D.detect(T).canonical;
 const expected=z.H.map(h=>({...h,arrows:h.arrows.map(([x,y])=>[g[x],g[y]]).sort((a,b)=>a[0]-b[0])}));
 R.eq(renamed,expected);R.eq(M.stage1stats(renamed),M.stage1stats(z.H));
 R.eq(M.rapid(T,renamed),M.rapid(z.S,z.H));R.eq(P.union(renamed),P.union(z.H));R.eq(P.gapProfile(T,renamed),P.gapProfile(z.S,z.H));
 const pair=P.largestPair(z.H),subset=h=>h.i+','+h.j===pair;
 R.eq(C.rotation(renamed.filter(subset))[3],C.rotation(z.H.filter(subset))[3]);arrows+=z.H.reduce((s,h)=>s+h.arrows.length,0);
}
const result={status:'PASS',packets:files.length,conjugated_arrows:arrows,detector_windows_and_arrows_match:true,fast_features_match:true,
 groupoid_invariance_proof:'Renaming preserves every detector window, endpoint, offset and interval, so it preserves the elementary-cycle list and F4 without enumerating it again. Every composed partial map is conjugated by the same bijection; equality, definedness and timed-label membership are preserved, hence F6 is unchanged.',
 affine_invariance_proof:'Conjugacy preserves fixed and moved points of every word, so the length4 certificate hypergraph and its maximum F9 are invariant. F9 is not computed or credited in this failed pilot.',
 scope:'Only task-owned synthetic audit packets; no new plants or Eye lookup. No repeated expensive groupoid scan.'};
fs.writeFileSync(path.join(OUT,'LABEL_INVARIANCE.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));
