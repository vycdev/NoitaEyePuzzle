'use strict';
const fs=require('fs'),crypto=require('crypto');
const W=require('./worker.cjs'),S=require('./source.cjs'),R=require('../../scripts/related_text_models_20261025.cjs');
const rows=[];
for(const trial of [462000100,462000102]){
 const base=S.editedSource({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386});
 for(const arm of ['NAT','M0','M1','M3','LATE','REFRAIN','AIM','PLANT']){
  const endpoint=W.surrogate(base,arm,trial);let last=-1;
  for(const d of [0,.001,.03125,.0625,.125,.25,.375,.5,.625,.75,.875,.99,1]){
   const z=W.dosed(base,endpoint,arm,trial,d);if(z.dose_receipt.applied<last)throw Error('not monotone');last=z.dose_receipt.applied;
   rows.push({trial,arm,d,bundles:z.dose_receipt.bundles,applied:last,touched:z.dose_receipt.touched,prefix_swaps:z.dose_receipt.prefix_bundle_swaps});
  }
 }
}
fs.writeFileSync(__dirname+'/DOSE_CONTROLS.json',JSON.stringify({status:'PASS',checked:rows.length,rows},null,2)+'\n',{flag:'wx'});
