'use strict';
const fs=require('fs'),C=require('./counters.cjs');
const [src,dst,ids]=process.argv.slice(2),which=JSON.parse(ids),fd=fs.openSync(dst,'wx');
for(const line of fs.readFileSync(src,'utf8').trim().split('\n')){const q=JSON.parse(line);fs.writeSync(fd,JSON.stringify({id:q.id,trial:q.trial,drops:Array.from({length:9},(_,i)=>C.count(q.S,which,i))})+'\n');}
fs.closeSync(fd);
