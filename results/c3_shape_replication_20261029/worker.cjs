'use strict';
// Step100 orchestration only: all historical models/statistics are imported.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),LANE1='/Users/vycdev/code/NoitaEyePuzzle',seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...a){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||/EYE_REPEAT_MAP|EYE_INPUT|\/MAPS.json$|\/Eye.json$|\/eye_packets.jsonl$/.test(s))throw Error('forbidden input '+s);
 seen.add(s);
}return original.call(this,p,...a);};
const E=require(ROOT+'/results/marathon9_20261029/marathon9_worker.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require(LANE1+'/scripts/b_decomposition_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
const measure=S=>B.measure(S,{open:OPEN},['C6']);
const lines=f=>fs.readFileSync(f,'utf8').trim().split('\n');
function saved(spec){
 const raw=lines(spec.packets),ps=raw.map(JSON.parse),checks=[];
 for(const p of ps.filter(p=>p.id==='C3').slice(0,4)){
  const q={id:p.id,trial:p.trial,stage:p.stage},z=E.packet(q,spec.target),line=raw[ps.indexOf(p)];
  R.assert(JSON.stringify(z)===line,'C3 complete packet byte mismatch');R.eq(Q.measure(p.S),p.values);
  checks.push({trial:p.trial,line_sha256:sha(line+'\n'),complete_packet_byte_exact:true,S2_exact:true});
 }
 R.assert(checks.length===4,'4 C3 required');
 const ref=lines(spec.step92).map(JSON.parse).filter(p=>p.law==='m16').slice(0,2);
 const stored=lines(spec.c6_reference).map(JSON.parse),c6checks=[];
 for(const p of ref){const v=measure(p.S),s=stored.find(x=>x.trial===p.trial&&x.m===16);R.assert(s,'stored C6 absent');R.eq(v.C6,s.values.C6);c6checks.push({trial:p.trial,...v,stored_C6:s.values.C6,exact:true});}
 return {oracles:{pass:true,C3:checks,C6:c6checks},rows:ps.map(p=>({id:p.id,trial:p.trial,language:p.language,book:p.book,S2:p.values.S2,...measure(p.S)}))};
}
function calibration(spec){
 const raw=lines(spec.packets),ps=raw.map(JSON.parse).filter(p=>p.law==='m12'),values=[],checks=[];
 for(let j=0;j<ps.length;j++){
  const p=ps[j],src=W.totalEye(p.trial,.6),k=K.makeKey(12,src.alphabet.length,p.key_trial),inv=E.inverse(k.S);
  R.eq(sha(k),p.key_hash);R.eq(sha(src.pt),p.source_hash);
  const ds=k.actions.map(u=>u.map(x=>inv[x]).filter((x,i)=>x!==i).length);values.push(...ds);
  if(j<2){const q=Object.fromEntries(['law','trial','key_trial','arm','stage'].map(x=>[x,p[x]])),z=Q.packet(q),actual={...z,H:D.detect(z.S).canonical};
   R.assert(JSON.stringify(actual)===raw.find(x=>{const z=JSON.parse(x);return z.law===p.law&&z.trial===p.trial;}),'m12 byte replay');
   checks.push({trial:p.trial,complete_packet_byte_exact:true});}
 }
 R.assert(ps.length===256,'m12 saved256 required');
 const mean=values.reduce((a,b)=>a+b,0)/values.length;
 return {packets:ps.length,letters:values.length,sum:values.reduce((a,b)=>a+b,0),mean,minimum:Math.min(...values),maximum:Math.max(...values),replays:checks,all_key_and_source_hashes_exact:true,cycle_mixture:{lower:Math.floor(mean/3),upper:Math.ceil(mean/3),upper_probability:(mean/3)%1,probability_grid:1000000000},method:'All saved step94 main m12 key actions; T=S^-1 U displaced points. Unchanged step90 factory, no new reference plants.'};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),spec=JSON.parse(fs.readFileSync(src));
 if(mode==='saved'||mode==='calibration')fs.writeFileSync(dst,JSON.stringify(mode==='saved'?saved(spec):calibration(spec))+'\n',{flag:'wx'});
 else{
  const fd=fs.openSync(dst,'wx');let done=0;
  for(const q of spec.jobs){
   R.assert(Date.now()/1000<+deadline,'deadline');let z;
   if(mode==='batch'){
    const p=E.packet({id:'C3',trial:q.trial,stage:q.stage},spec.targets[q.arm]);
    z={...p,arm:q.arm,metrics:measure(p.S)};
   }else if(mode==='export'){
    const s=W.totalEye(q.trial,.6),k=E.key('C3',s.alphabet.length,q.trial,spec.targets[q.arm]);
    R.eq(sha(k),q.key_hash);R.eq(sha(s.pt),q.source_hash);z={arm:q.arm,trial:q.trial,key:k,plaintext:s.pt};
   }else throw Error(mode);
   fs.writeSync(fd,JSON.stringify(z)+'\n');if(++done%32===0)process.stderr.write(JSON.stringify({mode,done,total:spec.jobs.length})+'\n');
  }fs.closeSync(fd);
 }
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),synthetic_only:true})+'\n',{flag:'wx'});
}
if(require.main===module)main();
