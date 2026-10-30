'use strict';
// The producer null body is byte-pinned. Only rng.below is wrapped in production.
// Tiny fixtures substitute explicitly recorded constants, never production data.
const fs=require('fs'),vm=require('vm'),path=require('path');
const E=require('./encoders.cjs');
const source=fs.readFileSync(path.join(__dirname,'block_null.cjs'),'utf8');
function run(job){
 const trace=[],r0=E.rng;
 const wrapped={rng(...tags){const r=r0(...tags);return {below(n){const v=r.below(n);trace.push([n,v]);return v;}};}};
 let s=source;
 if(job.config){
  const c=job.config;
  s=s.replace('OPEN=[24,24,24,5,9,5,20,20,20]',`OPEN=${JSON.stringify(c.OPEN)}`)
     .replaceAll('Array(83)',`Array(${c.N})`).replaceAll('ids(83)',`ids(${c.N})`)
     .replaceAll('r.below(83)',`r.below(${c.N})`).replaceAll('i<9','i<S.length')
     .replaceAll('2048',String(c.steps)).replaceAll('100000',String(c.cap));
  if(c.initialP)s=s.replace(`let P=ids(${c.N})`,`let P=${JSON.stringify(c.initialP)}`);
 }
 const m={exports:{}};
 vm.runInNewContext(s,{module:m,require(name){if(name!=='./encoders.cjs')throw Error(name);return wrapped;}});
 let result=null,error=null;
 try{result=m.exports.draw(job.packet);}catch(e){error=e.message;}
 return {identity:{trial:job.packet.trial,id:job.packet.id},config:job.config||null,trace,result,error};
}
const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
fs.writeFileSync(process.argv[3],jobs.map(j=>JSON.stringify(run(j))).join('\n')+'\n');
