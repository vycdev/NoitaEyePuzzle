'use strict';
// Step96 wrappers only. Historical sampler, key factories, codecs and scores are unedited.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname,seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')||s.endsWith('/Eye.json')||s.includes('/finite_m_refine_20261029/')||s.includes('/marathon9_20261029/'))throw Error('forbidden input '+s);
 seen.add(s);
}return read.call(this,p,...args);};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
const B=require(ROOT+'/scripts/b_decomposition_20261029.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const P=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json'));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
const noDouble=S=>S.every(s=>s.every((x,t)=>!t||x!==s[t-1]));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function measure(S){return {...B.measure(S,P,['C6']),S2:Q.measure(S).S2,S2_opportunities:Q.measure(S).opportunities32};}
function independentContinuation(source,trial){
 const b=Books.load()[trial%9],r=R.A.rng(202610299602+trial*173),used=new Set([source.book.start]),offsets=[],pt=source.pt.map(s=>s.slice());
 for(let i=0;i<9;i++){
  const at=P.open[i]+1,n=pt[i].length-at;let start;
  do{start=r.below(b.text.length-n);}while(used.has(start));used.add(start);offsets.push(start);
  const tokens=Array.from(b.text.slice(start,start+n),x=>b.alphabet.indexOf(x));
  for(let t=0;t<n;t++)if(r.below(100)<12){let a=r.below(b.alphabet.length-1);if(a>=tokens[t])a++;tokens[t]=a;}
  pt[i].splice(at,n,...tokens);
 }
 R.eq(tree(pt),R.PREFIX);
 return {pt,offsets};
}
function resetCodec(key,input,deck,at,decode=false){
 // Concatenate two calls to the exact frozen codec; suffix starts in the recorded deck.
 return C.deckCodec(key,input.slice(0,at),decode).concat(C.deckCodec({...key,deck},input.slice(at),decode));
}
function packet(q){
 const source=W.totalEye(q.trial,.6),A=source.alphabet.length;
 let pt=source.pt,offsets=null,reset_decks=null,reset_attempts=0,keys,key_trials;
 if(q.arm==='A2'){const z=independentContinuation(source,q.trial);pt=z.pt;offsets=z.offsets;}
 if(q.arm==='A1'){
  key_trials=R.ids(9).map(i=>q.independent_key_base+q.index*9+i);
  keys=key_trials.map(t=>K.makeKey(q.m,A,t));
 }else{key_trials=[q.trial];keys=[K.makeKey(q.m,A,q.trial)];}
 let S;
 if(q.arm==='A3'){
  const r=R.A.rng(202610299603+q.trial*179);
  // Independent uniform deck proposals, conditioned ONLY on the required tree and no doubles.
  do{
   if(++reset_attempts>10000)throw Error('reset structural rejection cap');
   reset_decks=R.ids(9).map(()=>R.shuffle(R.ids(83),r));
   S=pt.map((s,i)=>resetCodec(keys[0],s,reset_decks[i],P.open[i]));
  }while(!noDouble(S)||!same(tree(S),R.PREFIX));
 }else S=pt.map((s,i)=>C.deckCodec(keys[q.arm==='A1'?i:0],s));
 for(let i=0;i<9;i++)R.eq(q.arm==='A3'?resetCodec(keys[0],S[i],reset_decks[i],P.open[i],true):C.deckCodec(keys[q.arm==='A1'?i:0],S[i],true),pt[i]);
 R.eq(S.map(s=>s.length),R.LENGTHS);R.assert(noDouble(S),'adjacent double');
 R.eq(tree(pt),R.PREFIX);if(q.arm!=='A1')R.eq(tree(S),R.PREFIX);
 return {...q,S,values:measure(S),pt,keys,key_trials,reset_decks,reset_attempts,independent_offsets:offsets,
  key_hashes:keys.map(sha),source_hash:sha(pt),baseline_source_hash:sha(source.pt),book:source.book,
  language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0,opening_tree_exact:same(tree(S),R.PREFIX)};
}
function historical(q,replay=false){
 const values=measure(q.S);
 if(q.stored_C6!==undefined)R.eq(values.C6,q.stored_C6);
 if(q.stored_S2!==undefined)R.eq(values.S2,q.stored_S2);
 let verified=false;
 if(replay){
  const source=Q.source(q.trial,'A'),same_source=W.totalEye(q.trial,.6);R.eq(source.pt,same_source.pt);
  const key=K.makeKey(q.m,source.alphabet.length,q.key_trial??q.trial);
  R.eq(sha(key),q.key_hash);R.eq(sha(source.pt),q.source_hash);
  source.pt.forEach((s,i)=>{R.eq(C.deckCodec(key,s),q.S[i]);R.eq(C.deckCodec(key,q.S[i],true),s);});
  verified=true;
 }
 R.eq(q.S.map(s=>s.length),R.LENGTHS);R.assert(noDouble(q.S),'historical doubles');R.eq(tree(q.S),R.PREFIX);
 return {id:q.id,trial:q.trial,m:q.m,book:q.book,language:q.language,values,stored_C6:q.stored_C6,stored_S2:q.stored_S2,exact:true,source_A_equals_step93:verified,roundtrip_characters:verified?1027:null};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'deadline');
  const z=mode==='batch'?packet(jobs[i]):historical(jobs[i],mode==='reference');
  fs.writeSync(fd,JSON.stringify(z)+'\n');
  if((i+1)%64===0)process.stderr.write(JSON.stringify({mode,done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),packets:jobs.length,synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
module.exports={packet,measure};if(require.main===module)main();
