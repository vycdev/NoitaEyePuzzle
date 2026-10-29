'use strict';
// Step90: unchanged step88 sources, codecs and S2; full-only binding gate.
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..'),seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/'))throw Error('forbidden scratch read');
 if(process.argv[2]!=='eye'&&(s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')))throw Error('forbidden target read');
 seen.add(s);
}return read.call(this,p,...args);};
const Q=require('./s2_robust_null_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
function historical25(S){
 let count=0,opportunities=0;
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const n=Math.min(S[i].length,S[j].length);let d=0;while(d<n&&S[i][d]===S[j][d])d++;
  if(d===n)continue;
  for(let t=d;t<Math.min(n,d+25);t++){count+=S[i][t]===S[j][t];opportunities++;}
 }
 return {count,opportunities};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='pilot_replay'){
  const old=fs.readFileSync(ROOT+'/results/s2_robust_null_20261029/generated/pilot_E_packets.jsonl','utf8').trim().split('\n').map(JSON.parse);
  const trials=[...new Set(old.map(p=>p.trial))].slice(0,8),checks=[];
  for(const trial of trials)for(const law of ['full','T_v2','m16']){
   const p=old.find(p=>p.trial===trial&&p.law===law);R.assert(p,'saved pilot packet');
   const z=Q.packet({law,trial,key_trial:p.key_trial,arm:'E',stage:'step88_replay'});
   for(const k of ['S','values','source_hash','key_hash'])R.eq(z[k],p[k]);
   checks.push({trial,law,S2:z.values.S2,ciphertext_source_key_all_values_exact:true});
  }
  fs.writeFileSync(dst,JSON.stringify({verdict:'PASS',distinct_trials:8,values:24,checks},null,2)+'\n',{flag:'wx'});return;
 }
 if(mode==='eye'){
  const gate=JSON.parse(fs.readFileSync(src));R.assert(gate.pass_gate===true,'full-only binding gate');
  const raw=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json'));
  const S=R.NAMES.map(n=>raw.messages[n].values.slice(1));
  // Reconcile FIRST. A failure never invokes S2 and never permits a rank.
  const reconciliation=historical25(S),pass=reconciliation.count===56&&reconciliation.opportunities===900;
  fs.writeFileSync(dst+'.RECONCILIATION.json',JSON.stringify({reconciliation,pass,computed_before_S2:true})+'\n',{flag:'wx'});
  const values=pass?Q.measure(S):null;
  fs.writeFileSync(dst,JSON.stringify({S,values,names:R.NAMES,Eye_reads:1,reconciliation,reconciliation_pass:pass})+'\n',{flag:'wx'});return;
 }
 R.assert(mode==='batch','mode');const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'stage deadline');fs.writeSync(fd,JSON.stringify(Q.packet(jobs[i]))+'\n');
  if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].map(x=>path.relative(ROOT,x)),packets:jobs.length},null,2)+'\n');
}
if(require.main===module)main();
