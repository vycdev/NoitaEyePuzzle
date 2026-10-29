'use strict';
// Guard every ordinary file read made by the authenticated 121 factory.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle';
const pins=JSON.parse(fs.readFileSync(root+'/results/marathon16_20261029/MODULE_PINS.json')).pins;
const allowed=new Map(pins.map(x=>[path.resolve(x.path),x]));
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const original=fs.readFileSync, seen=new Map();
fs.readFileSync=function(f,...rest){
 if(typeof f!=='string') return original.call(fs,f,...rest);
 const p=path.resolve(f), expected=allowed.get(p);if(!expected)throw Error('unlisted read '+p);
 const bytes=original.call(fs,f,...rest),raw=Buffer.isBuffer(bytes)?bytes:Buffer.from(bytes);
 const h=crypto.createHash('sha256').update(raw).digest('hex');
 if(h!==expected.sha256||raw.length!==expected.bytes)throw Error('pin mismatch '+p);
 seen.set(p,{path:p,bytes:raw.length,sha256:h});return bytes;
};
const factory=require(root+'/results/tc_late_onset_20261029/worker.cjs');
const fd=fs.openSync(process.argv[3],'wx');
for(const job of jobs)fs.writeSync(fd,JSON.stringify(factory.packet(job))+'\n');
fs.closeSync(fd);
fs.writeFileSync(process.argv[3]+'.closure.json',JSON.stringify({reads:[...seen.values()].sort((a,b)=>a.path.localeCompare(b.path)),loaded_modules:Object.keys(require.cache).filter(p=>p.startsWith(root+'/')).sort()},null,2)+'\n',{flag:'wx'});
