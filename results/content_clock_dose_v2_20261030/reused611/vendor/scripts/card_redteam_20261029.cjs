'use strict';
// Notes-first independent emit/decode loops. Only approved detector/source/key
// priors are imported. The historical packet generator is lazy and stage2-only.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const D=require('./isomorph_selection_matched_20261028.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function detect(q){let z=D.detect(q.S);return {...q,H:z.canonical,cuts:z.cuts};}
// Deck is an array of labels at physical sites. Pull back each next slot through
// its letter permutation, using an explicit copied deck and independent inverse.
function deckCodec(k,input,decode=false){
 let deck=k.deck.slice(),result=[];
 for(const v of input){
  let a=v;
  if(decode){a=-1;for(let j=0;j<k.actions.length;j++){
   const site=k.family==='near_class'?k.read[j]:k.actions[j][0];
   if(deck[site]===v){if(a>=0)throw Error('ambiguous bank');a=j;}
  }if(a<0)throw Error('invalid deck symbol');}
  const perm=k.actions[a],symbol=k.family==='near_class'?deck[k.read[a]]:deck[perm[0]];
  result.push(decode?a:symbol);
  const next=[];for(let p=0;p<83;p++)next[p]=deck[perm[p]];deck=next;
 }
 return result;
}
function trackerCodec(k,input,decode=false){
 const rank=[];k.priority.forEach((label,i)=>rank[label]=i);
 let pitch=[k.notes[0],k.notes[1]],age=[0,1],amp=[1,1],phase=k.initial,previous=-1,tick=0,result=[];
 for(const value of input){
  let positions=Array.from({length:83},(_,x)=>x),energy=[];
  for(const x of positions){let sum=0;for(let i=0;i<2;i++){let dist=Math.abs(x-pitch[i]);dist=Math.min(dist,83-dist);sum+=(amp[i]+1)*(41-dist);}energy[x]=sum;}
  positions.sort((x,y)=>energy[y]-energy[x]||rank[x]-rank[y]);
  let bank=positions.map(x=>k.lab[(x+phase)%83]).filter(x=>x!==previous);
  let letter=decode?bank.slice(0,k.A).indexOf(value):value;
  if(letter<0||letter>=k.A)throw Error('invalid tracker symbol');
  const output=bank[letter];result.push(decode?letter:output);
  for(let i=0;i<2;i++)age[i]++;
  let selected=tick%2,release=letter===k.A-1;
  if(release)selected=age[1]>age[0]?1:0;
  pitch[selected]=k.notes[letter];amp[selected]=release?0:1+(letter%7);age[selected]=0;
  phase=(phase+k.steps[letter])%83;previous=output;tick++;
 }
 return result;
}
function fresh(q){
 const W=require('./mixing_dial_confirmation_20261029.cjs');
 const K=require('./mixing_dial_flatness_20261029.cjs');
 const E=require('./marathon7_encoders_20261029.cjs');
 const p=W.totalEye(q.trial,.6),key=q.id==='T_v2'?E.makeKey('T01',p.alphabet.length,q.key_trial):K.makeKey(q.id==='m8'?8:'full',p.alphabet.length,q.key_trial);
 const codec=q.id==='T_v2'?trackerCodec:deckCodec;
 const S=p.pt.map(s=>codec(key,s));let roundtrip=0;
 for(let i=0;i<S.length;i++){if(JSON.stringify(codec(key,S[i],true))!==JSON.stringify(p.pt[i]))throw Error('roundtrip');roundtrip+=S[i].length;}
 return detect({...q,S,key,pt:p.pt,book:p.book,language:q.trial%9<3?'en':'fi',key_hash:sha(key),source_sha:sha(p.pt),roundtrip_characters:roundtrip});
}
function main(){let [mode,src,dst]=process.argv.slice(2);
 if(mode==='detect'){fs.writeFileSync(dst,JSON.stringify(detect(JSON.parse(fs.readFileSync(src))))+'\n');return;}
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  let q=jobs[i],packet;
  if(mode==='historical')packet=require('./t01_tracker_followup_20261029.cjs').packet(q.id,q.trial);
  else if(mode==='fresh')packet=fresh(q);
  else throw Error('mode');
  fs.writeSync(fd,JSON.stringify(packet)+'\n');
  if(i%64===0)process.stderr.write(JSON.stringify({mode,done:i,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
}
module.exports={deckCodec,trackerCodec,detect,fresh};if(require.main===module)main();
