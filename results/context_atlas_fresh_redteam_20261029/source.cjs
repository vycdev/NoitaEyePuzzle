'use strict';
// Only the pure step 121 factory and its pinned transitive dependencies.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle', own=path.resolve(__dirname), pinfile=root+'/results/marathon16_20261029/MODULE_PINS.json';
const pins=JSON.parse(fs.readFileSync(pinfile)).pins;const allowed=new Map(pins.map(x=>[path.resolve(x.path),x]));
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
const original=fs.readFileSync,reads=new Map();
fs.readFileSync=function(f,...args){
 if(typeof f==='string'){
  const p=path.resolve(f);if(!allowed.has(p))throw Error('unlisted input: '+p);
  const data=original.call(fs,f,...args);const raw=Buffer.isBuffer(data)?data:Buffer.from(data);
  const rec={path:p,bytes:raw.length,sha256:crypto.createHash('sha256').update(raw).digest('hex')};const pin=allowed.get(p);
  if(rec.sha256!==pin.sha256||rec.bytes!==pin.bytes)throw Error('pin mismatch: '+p);
  reads.set(p,rec);return data;
 }
 return original.call(fs,f,...args);
};
const factory=require(root+'/results/tc_late_onset_20261029/worker.cjs');
const fd=fs.openSync(out,'wx');
for(const q of jobs){const z=factory.packet(q);fs.writeSync(fd,JSON.stringify(z)+'\n');}
fs.closeSync(fd);
fs.writeFileSync(out+'.closure.json',JSON.stringify({reads:[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)),loaded_modules:Object.keys(require.cache).filter(p=>p.startsWith(root+'/')).sort()},null,2)+'\n',{flag:'wx'});
