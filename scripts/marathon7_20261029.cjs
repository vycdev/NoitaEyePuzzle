// Synthetic-only worker. Frozen step76 total sampler and iteration58 detector.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const W=require('./mixing_dial_confirmation_20261029.cjs');
const R=require('./related_text_models_20261025.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
function packet(q){
 const p=W.totalEye(q.trial);let z;
 if(q.id==='full'||q.id==='m8'||q.id==='shuffled'){
  z=W.cipher(p,q.id==='m8'?8:'full',q.trial);
  if(q.id==='shuffled'){const r=R.A.rng(202610297003+q.trial*173);z.S=z.S.map(s=>R.shuffle(s,r));}
 }else z=require('./marathon7_encoders_20261029.cjs').encode(q.id,p,q.trial);
 const H=D.detect(z.S).canonical;
 return {...q,book:p.book,S:z.S,H,roundtrip:q.id==='shuffled'?null:true,key_hash:z.key_hash};
}
function run(){const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx'),deadline=+process.argv[4];
 for(let i=0;i<jobs.length;i++){if(Date.now()/1000>=deadline)throw Error('stage cap');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if(i%64===0)process.stderr.write(JSON.stringify({done:i,total:jobs.length})+'\n');}fs.closeSync(fd);
}
module.exports={packet};if(require.main===module)run();
