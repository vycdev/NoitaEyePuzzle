'use strict';
// Synthetic fitting only. The explicit eye mode performs the sole stage1 read.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=ROOT+'/results/mixing_dial_flatness_20261029';
const mode=process.argv[2],seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const v=path.resolve(p);if(v.includes('/scratch/'))throw Error('Forbidden scratch read');
 if(mode!=='eye'&&(v.endsWith('/data/derived/messages.json')||v.includes('EYE_REPEAT_MAP')||v.includes('EYE_INPUT')||v.endsWith('/MAPS.json')))throw Error('Forbidden synthetic target read '+v);
 seen.add(v);
}return original.call(this,p,...args);};
const R=require('./related_text_models_20261025.cjs'),F=require('./family_discrimination_20261027.cjs');
const B=require('./repetition_structure_20261029.cjs'),P=require('./fingerprint_catalogue_20261029.cjs');
const E=require('./repeat_map_redteam_synthetic_20261029.cjs'),M=require('./matched_dose_redteam_20261029.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
function makeKey(m,A,trial){
 if(m==='cycle3'||m==='full')return P.makeKey(B.cells[m==='cycle3'?3:4],A,trial+3000000);
 const r=R.A.rng(202610290543+400000000+trial*109),base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),actions=[],attempts=[];
 for(let a=0;a<A;a++){
  let T,n=0;do{
   R.assert(++n<=10000,'letter product rejection cap');T=R.ids(83);
   for(let j=0;j<m;j++){const x=r.below(83);let y=r.below(82);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];}
  }while(base.read.some(p=>base.S[T[p]]===base.read[a]));
  const U=T.map(p=>base.S[p]);R.eq(U.slice().sort((a,b)=>a-b),R.ids(83));actions.push(U);attempts.push(n);
 }
 return {...base,declared_family:'mixing_dial_'+m,actions,attempts};
}
module.exports={makeKey};
