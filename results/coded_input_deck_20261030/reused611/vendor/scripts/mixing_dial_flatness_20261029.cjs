'use strict';
// Synthetic fitting only. The explicit eye mode performs the sole stage1 read.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=ROOT+'/results/mixing_dial_flatness_20261029';
const mode=process.argv[2],seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const v=path.resolve(p);if(v.includes('/scratch/'))throw Error('Forbidden scratch read');
 if(mode!=='eye'&&(v.endsWith('/data/derived/messages.json')||v.includes('EYE_REPEAT_MAP')||v.includes('EYE_INPUT')||v.endsWith('/MAPS.json')))throw Error('Forbidden synthetic target read '+v);
 seen.add(v);
}return original.call(this,p,...args);};
const R=require('./related_text_models_20261025.cjs'),F=require('./family_discrimination_20261027.cjs');
const B=require('./repetition_structure_20261029.cjs'),P=require('./fingerprint_catalogue_20261029.cjs');
const E=require('./repeat_map_redteam_synthetic_20261029.cjs'),M=require('./matched_dose_redteam_20261029.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
function makeKey(m,A,trial){
 if(m==='cycle3'||m==='full')return P.makeKey(B.cells[m==='cycle3'?3:4],A,trial+3000000);
 const r=R.A.rng(202610290543+400000000+trial*109),base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),actions=[],attempts=[];
 for(let a=0;a<A;a++){
  let T,n=0;do{
   R.assert(++n<=10000,'letter product rejection cap');T=R.ids(83);
   for(let j=0;j<m;j++){const x=r.below(83);let y=r.below(82);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];}
  }while(base.read.some(p=>base.S[T[p]]===base.read[a]));
  const U=T.map(p=>base.S[p]);R.eq(U.slice().sort((a,b)=>a-b),R.ids(83));actions.push(U);attempts.push(n);
 }
 return {...base,declared_family:'mixing_dial_'+m,actions,attempts};
}
function repeatMask(S,H){const mask=S.map(s=>s.map(()=>false));for(const h of H)for(let t=0;t<h.length;t++){mask[h.i][h.start+t]=true;mask[h.j][h.other_start+t]=true;}return mask;}
function packet(q){
 const p=q.dose&&q.dose!==1?M.generalizedEye(q.trial,q.dose):E.eyeVariant(q.trial);R.assert(p.status==='ok','source failed; no replacement');
 if(q.packing)return {...q,status:'ok',book:p.book,copies:p.events.length,motif_length:p.events[0].tokens.length};
 const key=makeKey(q.m,p.alphabet.length,q.trial),S=p.pt.map(s=>F.encode(key,s));
 S.forEach((s,i)=>R.eq(F.decode(key,s),p.pt[i]));R.eq(S.map(s=>s.length),R.LENGTHS);
 // Independent scalar physical replay, including the distinct full-XGAK convention.
 for(let i=0;i<9;i++){
  let deck=key.deck.slice();const out=[];
  for(const a of p.pt[i]){
   const U=key.actions[a],next=Array(83);for(let j=0;j<83;j++)next[j]=deck[U[j]];
   out.push(key.family==='near_class'?deck[key.read[a]]:next[0]);deck=next;
  }R.eq(out,S[i]);
 }
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 if(key.family==='near_class')for(let a=0;a<key.read.length;a++)R.assert(key.read.every(p=>key.actions[a][p]!==key.read[a]),'universal no-double');
 const out={...q,book:p.book,S,flatness:M.flatness(S),copy_count:p.events.length,roundtrip_characters:1027,rejection_attempts:key.attempts};
 if(q.detector){
  Object.assign(out,M.detectorFields(S));out.repeat_mask=repeatMask(S,out.H);
  const pairs=new Map();for(const h of out.H){const k=h.i+','+h.j;if(!pairs.has(k))pairs.set(k,new Set());pairs.get(k).add(h.offset);}
  out.pairs_ge4=[...pairs.values()].filter(s=>s.size>=4).length;out.extras_ratio=out.extras/Math.max(1,out.passages);
 }return out;
}
function eye(){
 const data=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json')).messages,S=R.NAMES.map(n=>data[n].values.slice(1));
 R.eq(S.map(s=>s.length),R.LENGTHS);
 const map=JSON.parse(fs.readFileSync(ROOT+'/results/repeat_map_20261029/EYE_REPEAT_MAP.json'));
 const mask=S.map(s=>s.map(()=>false));for(const c of map.passage_only.classes)for(const n of c)mask[n.body][n.position]=true;
 return {eye:true,S,repeat_mask:mask};
}
function run(){
 const jobs=JSON.parse(fs.readFileSync(process.argv[3])),dest=process.argv[4],deadline=+process.argv[5],fd=fs.openSync(dest,'wx');
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=deadline)throw Error('stage deadline');
  fs.writeSync(fd,JSON.stringify(mode==='eye'?eye():packet(jobs[i]))+'\n');
  if(i%128===0)process.stderr.write(JSON.stringify({mode,done:i,total:jobs.length})+'\n');
 }fs.closeSync(fd);
 const files=[...seen].filter(p=>!p.endsWith('.cjs')&&!p.endsWith('.js')).map(p=>path.relative(ROOT,p));
 fs.writeFileSync(dest.replace('_packets.jsonl','_IO.json'),JSON.stringify({mode,files},null,2)+'\n');
}
module.exports={makeKey,packet,repeatMask};if(require.main===module)run();
