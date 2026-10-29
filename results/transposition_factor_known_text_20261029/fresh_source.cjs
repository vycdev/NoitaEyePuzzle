'use strict';
// Only called after the power pilot admits the frozen development comparison.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const q=path.resolve(p);
 if(q.includes('/scratch/')||q.includes('/data/derived/')||/EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json$/.test(q))throw Error('forbidden source input '+q);
 seen.add(q);
}return read.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const trials=[344200000,344200001,344200005,344200006];
for(let i=0;i<4;i++){
 const p=Q.source(trials[i],'A');
 fs.writeFileSync(path.join(__dirname,'generated',`fresh_source_${i}.json`),JSON.stringify({trial:trials[i],book:p.book,alphabet:p.alphabet,pt:p.pt.slice(0,3)})+'\n',{flag:'wx'});
}
const pins=[...seen].sort().map(p=>({path:path.relative(ROOT,p),sha256:crypto.createHash('sha256').update(read.call(fs,p)).digest('hex'),bytes:fs.statSync(p).size}));
fs.writeFileSync(path.join(__dirname,'FRESH_SOURCE_PINS.json'),JSON.stringify({source:'same step123/288 Q.source(trial,A), first three bodies',trials,inputs:pins},null,2)+'\n');
