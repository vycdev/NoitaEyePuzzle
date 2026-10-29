'use strict';
// Step92 orchestration only: unchanged production source, keys, codecs,
// detector and S2 are imported. No Eye adapter or historical CLI is invoked.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')||s.endsWith('/Eye.json')||s.includes('/s2_redteam_20261029/'))throw Error('forbidden input '+s);
  seen.add(s);
 }
 return read.call(this,p,...args);
};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const ROUTE=require(ROOT+'/results/route_lock_followup_20261029/worker.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function packet(q,detect=true){
 if(q.law==='S01'||q.law==='S02'){
  const p=ROUTE.packet({id:q.law,trial:q.trial,arm:'default'});
  return {...q,S:p.S,H:p.H,values:Q.measure(p.S),key_hash:p.key_hash,source_hash:p.source_sha,book:p.book,language:p.language,roundtrip_characters:p.roundtrip_characters,doubles:0};
 }
 const p=Q.packet(q);
 return detect?{...p,H:D.detect(p.S).canonical}:p;
}
function oracles(spec){
 const old=fs.readFileSync(spec.step90,'utf8').trim().split('\n'),checks=[];
 for(const law of ['m16','m32']){
  const selected=old.map((line,index)=>({line,index,p:JSON.parse(line)})).filter(x=>x.p.law===law).slice(0,4);
  R.assert(selected.length===4,'missing step90 oracle');
  for(const {line,index,p} of selected){
   const z=Q.packet({law:p.law,trial:p.trial,key_trial:p.key_trial,arm:p.arm,stage:p.stage});
   R.assert(JSON.stringify(z)===line,'step90 complete packet byte mismatch');
   R.eq(Q.measure(p.S),p.values);
   R.eq(Q.source(p.trial,'A').pt,W.totalEye(p.trial,.6).pt);
   R.eq(Q.source(p.trial,'A').pt,require(ROOT+'/scripts/marathon8b_sampler_20261029.cjs').totalEye(p.trial,.6).pt);
   checks.push({law,trial:p.trial,line:index+1,S2:z.values.S2,drop_E1W1:z.values.drop_E1W1,complete_packet_line_byte_exact:true,all_S2_fields_exact:true,source_A_equals_both_default_samplers:true});
  }
 }
 const old89=fs.readFileSync(spec.step89,'utf8').trim().split('\n').map(JSON.parse).filter(p=>p.id==='m8'&&p.arm==='default').slice(0,4),pilot=[];
 R.assert(old89.length===4,'missing step89 oracle');
 for(const p of old89){
  const z=ROUTE.packet({id:p.id,trial:p.trial,arm:p.arm});
  R.eq(z,p);
  const source=W.totalEye(p.trial,.6),key=K.makeKey(8,source.alphabet.length,p.trial);
  R.eq(sha(key),p.key_hash);R.eq(source.pt.map(s=>C.deckCodec(key,s)),p.S);
  pilot.push({trial:p.trial,packet_fields_exact:true,step90_key_and_ciphertext_exact:true});
 }
 return {pass:true,step90:checks,step89:pilot};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='oracles'){
  fs.writeFileSync(dst,JSON.stringify(oracles(JSON.parse(fs.readFileSync(src))),null,2)+'\n',{flag:'wx'});
 }else{
  R.assert(mode==='batch'||mode==='secondary','mode');
  const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
  for(let i=0;i<jobs.length;i++){
   R.assert(Date.now()/1000<+deadline,'deadline');
   fs.writeSync(fd,JSON.stringify(packet(jobs[i],mode==='batch'))+'\n');
   if((i+1)%64===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
  }
  fs.closeSync(fd);
 }
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
if(require.main===module)main();
