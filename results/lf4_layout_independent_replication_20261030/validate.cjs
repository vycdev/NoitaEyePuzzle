'use strict';
const fs=require('fs'),F=require('./factory.cjs'),w=require('./worker.cjs'),D=require('./detector.cjs');
const {eq,sha,E,baseKey}=F;const N=require('./block_null.cjs');
function validate(rows,n,ns){
 if(rows.length!==16*n)throw Error('row count');const indexed=new Map();
 for(const row of rows){const k=[row.index,row.cell,row.truth,row.null].join('/');if(indexed.has(k))throw Error('duplicate');indexed.set(k,row);}
 let originals=0,nulls=0,characters=0;
 for(let i=0;i<n;i++){
  const trial=ns+i,draw=w.layout(ns,i),base=baseKey({m:16,level:3,c:.015673386,trial},i%2?30:27);
  for(const [cell,lens,dep] of [['baseline',w.lengths,[2,5,9,20,24]],['length',draw.perm,[2,5,9,20,24]],['depth',w.lengths,draw.depths],['both',draw.perm,draw.depths]]){
   const source=w.source(ns,i,dep,lens),expected=w.targets(dep);let shared;
   for(const id of ['LF4','K0']){
    let o=indexed.get([i,cell,id,false].join('/')),z=indexed.get([i,cell,id,true].join('/'));if(!o||!z)throw Error('missing');
    for(const x of [o,z]){eq([x.trial,x.namespace,x.language,x.book,x.cell,x.truth,x.lengths,x.depths,x.draw],[trial,ns,source.language,source.book,cell,id,lens,dep,draw]);eq(x.S.map(s=>s.length),lens);eq(w.tree(x.S),expected);if(x.S.some(s=>s.some((a,t)=>t&&a===s[t-1])))throw Error('double');}
    eq(o.pt,source.pt);eq(o.plans,source.plans);eq(o.root_start,source.root_start);eq(o.source_hash,sha(o.pt));eq(o.key_hash,sha(o.key));eq(o.key,E.key(id,base,trial));
    const common=[o.key.deck,o.key.read,o.key.actions];if(shared)eq(shared,common);else shared=common;
    for(let j=0;j<9;j++){eq(w.physical(o.key,o.pt[j]),o.S[j]);eq(w.physical(o.key,o.S[j],true),o.pt[j]);characters+=o.S[j].length;}
    eq(o.H,D.detect(o.S).canonical);eq(z.parent_hash,sha(o.S));w.nullAudit(o.S,z.S,o.H,z.null_receipt.P,lens,expected);
    eq(z.null_receipt.P.slice().sort((a,b)=>a-b),Array.from({length:83},(_,j)=>j));eq(z.null_receipt.proposals,2048);const replay=N.draw({S:o.S,H:o.H,trial,id,namespace:ns,OPEN:w.opens(o.S)});eq(z.S,replay.S);eq(z.null_receipt,replay.null_receipt);originals++;nulls++;
   }
  }
 }
 return {originals,nulls,characters,rows:rows.length};
}
module.exports={validate};
if(require.main===module){const [file,n,ns]=process.argv.slice(2);const rows=fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse);console.log(JSON.stringify(validate(rows,+n,+ns)));}
