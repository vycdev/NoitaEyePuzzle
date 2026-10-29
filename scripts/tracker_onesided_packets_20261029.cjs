// Fresh trials through the unchanged step80 worker. No target adapter/import.
'use strict';
const fs=require('fs'),path=require('path');
const seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string')seen.add(path.resolve(p));return read.call(this,p,...args);};
const T=require('./t01_tracker_followup_20261029.cjs');
const E=require('./marathon7_encoders_20261029.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),dest=process.argv[3];
const fd=fs.openSync(dest,'wx');
for(let j=0;j<jobs.length;j++){
 if(Date.now()/1000>=+process.argv[4])throw Error('stage deadline');
 const q=jobs[j],p=T.packet(q.id,q.trial);
 if(q.id.startsWith('T_'))p.cycle_lab=E.makeKey('T01',p.language==='en'?27:30,q.trial).lab;
 p.doubles=p.S.reduce((n,s)=>n+s.filter((v,t)=>t&&v===s[t-1]).length,0);
 if(!p.roundtrip||p.doubles)throw Error('roundtrip/doubles guard');
 fs.writeSync(fd,JSON.stringify(p)+'\n');
 if(j%32===0)process.stderr.write(JSON.stringify({done:j,total:jobs.length})+'\n');
}
fs.closeSync(fd);
fs.writeFileSync(dest+'.IO.json',JSON.stringify({files:[...seen].sort(),packets:jobs.length,Eye_reads:0},null,2)+'\n',{flag:'wx'});
