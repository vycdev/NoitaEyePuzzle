'use strict';
// Preloaded into the single-thread key factory. Fail before any prohibited read.
const fs=require('fs'),path=require('path'),orig=fs.readFileSync,reads=new Set();
fs.readFileSync=function(p,...args){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(/\/(scratch|raw|truth)\/|\/data\/derived\/|finnish_language_fixture_private|\/marathon56_20261102\/|\/order_opening_priors_20261102\//.test(s))throw Error('Step914 forbidden read: '+s);
  reads.add(s);
 }
 return orig.call(this,p,...args);
};
process.on('exit',()=>{if(process.env.STEP914_READ_LOG)fs.writeFileSync(process.env.STEP914_READ_LOG,JSON.stringify([...reads].sort())+'\n');});
