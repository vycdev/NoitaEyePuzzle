'use strict';
// Audit a deterministic replay, not an additional statistical sample.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=ROOT+'/results/repeat_map_redteam_20261029',seen=new Set();
const original=fs.readFileSync;
fs.readFileSync=function(file,...args){
 if(typeof file==='string'){
  const full=path.resolve(file);if(full.endsWith('/data/derived/messages.json')||full.endsWith('/MAPS.json')||full.includes('EYE_INPUT')||full.includes('NULL_INPUT')||full.includes('/scratch/'))throw Error('Forbidden Eye/private path in synthetic replay: '+full);
  seen.add(full);
 }
 return original.call(fs,file,...args);
};
const T=require('./repeat_map_redteam_synthetic_20261029.cjs'),X=require('./repeat_map_20261029.cjs');
for(const [variant,trial] of [['multi',9260000],['eye',9270000],['control',9280000]]){
 const p=T.plant(trial,variant);T.measure(p,variant,3,trial);
}
fs.readFileSync=original;
const files=[...seen].sort().map(p=>({path:p.startsWith(ROOT+'/')?path.relative(ROOT,p):p,bytes:fs.statSync(p).size,sha256:crypto.createHash('sha256').update(original.call(fs,p)).digest('hex')}));
fs.writeFileSync(OUT+'/SYNTHETIC_IO_AUDIT.json',JSON.stringify({pass:true,scope:'post-production deterministic replay of one already-scored plant in each variant; source/key/detector computations unchanged; not claimed continuous production I/O tracing',eye_message_map_null_or_scratch_reads:0,replayed_cases:[9260000,9270000,9280000],read_files:files},null,2)+'\n');
console.log(JSON.stringify({pass:true,read_files:files.length,eye_message_map_null_or_scratch_reads:0}));
