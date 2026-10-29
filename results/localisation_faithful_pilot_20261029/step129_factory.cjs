'use strict';
// Step94: orchestration and a per-letter selector over the UNCHANGED factory.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')||s.endsWith('/Eye.json')||s.endsWith('/eye_packets.jsonl')||s.includes('/b_decomposition_20261029/')||s.includes('/sparse_action_solver_20261029/'))throw Error('forbidden input '+s);
  seen.add(s);
 }
 return read.call(this,p,...args);
};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const B=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
function perLetterKey(ms,A,trial){
 R.assert(ms.length===A&&ms.every(m=>Number.isInteger(m)&&m>0),'per-letter sizes');
 const sizes=[...new Set(ms)],keys=new Map(sizes.map(m=>[m,K.makeKey(m,A,trial)]));
 const base=keys.get(sizes[0]);
 for(const k of keys.values())for(const field of ['deck','S','read','family'])R.eq(k[field],base[field]);
 // Each letter takes its own action and rejection count from an intact factory
 // output. No factory source, PRNG, legality rejection or base-key draw changes.
 return {...base,declared_family:sizes.length===1?base.declared_family:'step94_per_letter_'+ms.join('_'),
  actions:ms.map((m,a)=>keys.get(m).actions[a]),attempts:ms.map((m,a)=>keys.get(m).attempts[a])};
}
function rankings(){
 const books=B.load(),out={};
 for(const language of ['en','fi']){
  const bs=books.filter(b=>b.language===language),alphabet=bs[0].alphabet;
  const counts=Array(alphabet.length).fill(0);
  for(const b of bs)for(const x of b.text){const a=alphabet.indexOf(x);R.assert(a>=0,'alphabet');counts[a]++;}
  const total=counts.reduce((a,b)=>a+b,0),indices=R.ids(alphabet.length).sort((a,b)=>counts[b]-counts[a]||a-b);
  const bylaw={N1:R.ids(alphabet.length).map(a=>indices.slice(0,8).includes(a)?8:24),N2:R.ids(alphabet.length).map(a=>indices.slice(0,8).includes(a)?24:8)};
  out[language]={alphabet,books:bs.map(b=>b.book),counts,total,ranking:indices.map(a=>({symbol:alphabet[a],index:a,count:counts[a],frequency:counts[a]/total})),
   sizes:bylaw,frequency_weighted_mean_m:Object.fromEntries(Object.entries(bylaw).map(([k,ms])=>[k,ms.reduce((sum,m,a)=>sum+m*counts[a],0)/total]))};
 }
 return out;
}
function packet(q){
 if(!['N1','N2'].includes(q.law)){
  const p=Q.packet(q);return {...p,H:D.detect(p.S).canonical};
 }
 const p=Q.source(q.trial,'A'),language=q.trial%9<3?'en':'fi';
 const protocol=JSON.parse(fs.readFileSync(__dirname+'/PROTOCOL.json'));
 const ms=protocol.frequency_rankings[language].sizes[q.law],key=perLetterKey(ms,p.alphabet.length,q.key_trial);
 const S=p.pt.map(s=>C.deckCodec(key,s));
 for(let i=0;i<9;i++){
  R.eq(C.deckCodec(key,S[i],true),p.pt[i]);
  R.assert(S[i].every((x,t)=>!t||x!==S[i][t-1]),'adjacent double');
 }
 R.eq(S.map(s=>s.length),R.LENGTHS);
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {...q,S,values:Q.measure(S),key_hash:sha(key),source_hash:sha(p.pt),book:p.book,language,
  roundtrip_characters:1027,doubles:0,armE_audited:false,H:D.detect(S).canonical};
}
function oracles(spec){
 const lines=fs.readFileSync(spec.packets,'utf8').trim().split('\n'),scores=fs.readFileSync(spec.scores,'utf8').trim().split('\n').map(JSON.parse),checks=[];
 for(const law of ['m16','m8']){
  const chosen=lines.map((line,i)=>({line,i,p:JSON.parse(line)})).filter(x=>x.p.law===law).slice(0,4);
  R.assert(chosen.length===4,'missing step92 packets');
  for(const {line,i,p} of chosen){
   const q=Object.fromEntries(['law','trial','key_trial','arm','stage'].map(k=>[k,p[k]])),z=packet(q);
   R.assert(JSON.stringify(z)===line,'step92 packet byte mismatch');
   R.eq(Q.measure(p.S),p.values);
   const s=scores.find(s=>s.law===law&&s.trial===p.trial);R.assert(s,'missing saved score');
   checks.push({law,trial:p.trial,line:i+1,line_sha256:sha(line+'\n'),S2:z.values.S2,drop_E1W1:z.values.drop_E1W1,complete_packet_line_byte_exact:true,all_S2_fields_exact:true});
  }
 }
 const wrapper=[];
 for(const trial of spec.wrapper_trials){
  const A=trial%9<3?27:30,k=K.makeKey(16,A,trial),w=perLetterKey(Array(A).fill(16),A,trial);
  R.eq(k,w);R.assert(JSON.stringify(k)===JSON.stringify(w),'wrapper key bytes');
  wrapper.push({trial,A,key_sha256:sha(k),all16_key_bytes_exact:true});
 }
 return {pass:true,step92:checks,all16_wrapper:wrapper};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='rankings')fs.writeFileSync(dst,JSON.stringify(rankings(),null,2)+'\n',{flag:'wx'});
 else if(mode==='oracles')fs.writeFileSync(dst,JSON.stringify(oracles(JSON.parse(fs.readFileSync(src))),null,2)+'\n',{flag:'wx'});
 else{
  R.assert(mode==='batch','mode');const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
  for(let i=0;i<jobs.length;i++){
   R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
   if((i+1)%64===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
  }
  fs.closeSync(fd);
 }
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
if(require.main===module)main();
module.exports={perLetterKey};
