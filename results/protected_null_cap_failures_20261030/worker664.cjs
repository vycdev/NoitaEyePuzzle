'use strict';
// Source/key and canonical discovery are shared with the authenticated 646 worker.
const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../..');
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const N=require('./null664.cjs');
const W=require('../dice24_corner_forward_replication_v2_20261030/worker523.cjs');
const T=require('../dice24_corner_forward_replication_v2_20261030/source.cjs');
const Core=require('../dice24_corner_forward_replication_v2_20261030/core.cjs');
const out=fs.openSync(process.argv[3],'wx');const deadline=Number(process.argv[4]);
for(const j of jobs){
 if(Date.now()/1000>=deadline)throw Error('budget');
 const base=T.packet({id:'TB3',trial:j.trial,source_trial:j.source_trial,key_trial:j.key_trial,m:16,level:3,c:.015673386,stage:j.stage});
 const core=Core.key('RA12',base.key,j.trial);
 for(const id of ['DICE24','K0']){
  const q={id,trial:j.trial,source_trial:j.source_trial,key_trial:j.key_trial,stage:j.stage,original_book:j.original_book,rotated_book:j.rotated_book};
  const p=W.packet(q,base,core);
  fs.writeSync(out,JSON.stringify(p)+'\n');
  let n;
  try{const x=N.draw(p);n={...q,id:id+'_NULL',parent_id:id,control:true,S:x.S,H:W.canonical(x.S),null_receipt:x.null_receipt,instrument:x.instrument,source_hash:p.source_hash,book:p.book,language:p.language};}
  catch(e){if(e.message!=='block-null rejection cap')throw e;n={...q,id:id+'_NULL',parent_id:id,control:true,FAIL:true,reason:e.message,null_receipt:e.receipt,instrument:e.instrument,source_hash:p.source_hash,book:p.book,language:p.language};}
  fs.writeSync(out,JSON.stringify(n)+'\n');
 }
 process.stderr.write(j.trial+'\n');
}
fs.closeSync(out);
