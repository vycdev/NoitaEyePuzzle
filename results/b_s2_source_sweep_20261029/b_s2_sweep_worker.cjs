'use strict';
// Step97 wrapper only. Production source, factory, physical codec, detector and
// S2 implementation remain unmodified. No historical research CLI is invoked.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')||s.endsWith('/Eye.json')||s.endsWith('/eye_packets.jsonl')||s.includes('/c6_cause_20261029/')||s.includes('/marathon9_20261029/'))throw Error('forbidden input '+s);
  seen.add(s);
 }
 return read.call(this,p,...args);
};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
function packet(q,detect=true){
 const p=Q.packet(q);
 return detect?{...p,H:D.detect(p.S).canonical}:p;
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='oracles'){
  const spec=JSON.parse(fs.readFileSync(src)),checks=[],fd=fs.openSync(dst+'.packets.jsonl','wx');
  for(const item of spec){
   const lines=fs.readFileSync(item.path,'utf8').trim().split('\n');
   const line=lines[item.line-1],p=JSON.parse(line);
   const q=Object.fromEntries(['law','trial','key_trial','arm','stage'].map(k=>[k,p[k]]));
   const z=packet(q,item.detect);
   R.assert(JSON.stringify(z)===line,'complete packet byte mismatch '+item.path+':'+item.line);
   R.eq(Q.measure(p.S),p.values);
   fs.writeSync(fd,JSON.stringify({...z,H:D.detect(z.S).canonical})+'\n');
   checks.push({...item,law:p.law,arm:p.arm,trial:p.trial,S2:p.values.S2,byte_exact:true,S2_all_fields_exact:true,line_sha256:sha(line+'\n')});
  }
  fs.closeSync(fd);
  fs.writeFileSync(dst,JSON.stringify({pass:true,checks},null,2)+'\n',{flag:'wx'});
 }else{
  R.assert(mode==='batch','mode');const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
  for(let i=0;i<jobs.length;i++){
   R.assert(Date.now()/1000<+deadline,'deadline');
   fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
   if((i+1)%64===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
  }
  fs.closeSync(fd);
 }
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
if(require.main===module)main();
