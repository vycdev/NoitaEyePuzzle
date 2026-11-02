'use strict';
// Read-only dependency audit of the already used committed key module.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'../..'),orig=fs.readFileSync,reads=new Set();
fs.readFileSync=function(p,...args){
 if(typeof p==='string'){
  const q=path.resolve(p);
  if(q.includes('/scratch/')||q.endsWith('/data/derived/messages.json')||/EYE_REPEAT_MAP|EYE_INPUT|PASSAGE_POSITIONS|\/INPUT\.json|\/SITES\.json/.test(q))throw Error('forbidden dependency read '+q);
  reads.add(q);
 }
 return orig.call(this,p,...args);
};
require(root+'/results/threaded_ancestry_20261102/keys879.cjs');
const rows=[...reads].sort().map(p=>({path:p.startsWith(root+'/')?p.slice(root.length+1):p,bytes:fs.statSync(p).size,sha256:crypto.createHash('sha256').update(orig(p)).digest('hex')}));
fs.writeFileSync(__dirname+'/KEY_DEPENDENCIES.json',JSON.stringify({read_only:true,forbidden_read_guard:true,files:rows},null,2)+'\n');
