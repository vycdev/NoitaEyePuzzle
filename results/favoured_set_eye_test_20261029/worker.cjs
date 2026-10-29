'use strict';
// Step149 source/key generation only. Synthetic input guard is always active.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('forbidden '+s);
 seen.add(s);
}return original.call(this,p,...args);};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs');
const O3=require(ROOT+'/results/marathon12_20261029/worker.cjs');
const BE=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const F=require(ROOT+'/scripts/family_discrimination_20261027.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const rand=(...tags)=>R.A.rng(crypto.createHash('sha256').update(JSON.stringify([149000000,...tags])).digest().readUInt32LE(0));
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function source(q){
 const base=Q.source(q.trial,q.source==='E'?'E':'A');
 if(q.source!=='BE3')return {...base,edits:[],structural_attempts:1};
 const r=rand('BE3',q.trial),book=Books.load()[q.trial%9];
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=base.pt.map(s=>s.slice()),edits=[];
  for(const f of BE.forks()){
   const members=f.children[r.below(f.children.length)],start=r.below(book.text.length-3+1);
   const tokens=Array.from(book.text.slice(start,start+3),x=>book.alphabet.indexOf(x)),at=f.fork+1;
   for(const i of members)pt[i].splice(at,3,...tokens);
   edits.push({fork:f.fork,members,at,start,tokens});
  }
  if(JSON.stringify(tree(pt))===JSON.stringify(R.PREFIX))return {...base,pt,edits,structural_attempts:attempt};
 }throw Error('BE3 opening-tree cap');
}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
// Step119 factory law, same disclosed step105 favourites domain and legal pairs.
function hbKey(trial,A){
 const m=20,k=K.makeKey(m,A,trial),r=R.A.rng(202610290543+400000000+trial*109);
 const base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),pairs=[];
 for(let a=0;a<A;a++){
  let T,ps;
  do{T=ids(83);ps=[];for(let j=0;j<m;j++){const x=r.below(83);let y=r.below(82);if(y>=x)y++;ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}}
  while(base.read.some(p=>base.S[T[p]]===base.read[a]));
  R.eq(T.map(p=>base.S[p]),k.actions[a]);pairs.push(ps);
 }
 const seed=crypto.createHash('sha256').update(JSON.stringify([105000000,'favorites',trial])).digest().readUInt32LE(0);
 return {...k,pairs,favorites:shuffle(ids(83),R.A.rng(seed)).slice(0,41),trial,m};
}
function packet(q){
 const p=source(q),A=p.alphabet.length;
 const key=q.family==='TC'?TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},A):
           q.family==='O3'?O3.makeKey({id:'O3',trial:q.trial,cross_mean:.854198803},A):
           q.family==='Hb'?hbKey(q.trial,A):K.makeKey(16,A,q.trial);
 if(q.family==='Hb')return {...q,pt:p.pt,key,book:p.book,language:q.trial%9<3?'en':'fi',
                             source_hash:sha(p.pt),key_hash:sha(key),edits:p.edits,structural_attempts:p.structural_attempts};
 const S=p.pt.map(row=>TC.codec(key,row).out);
 S.forEach((row,i)=>R.eq(TC.codec(key,row,true).out,p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);
 R.assert(S.every(s=>s.every((a,t)=>!t||a!==s[t-1])),'adjacent double');
 key.actions.forEach((u,a)=>R.assert(key.read.every(r=>u[r]!==key.read[a]),'universal no double'));
 return {...q,S,pt:p.pt,key,book:p.book,language:q.trial%9<3?'en':'fi',
         source_hash:sha(p.pt),key_hash:sha(key),edits:p.edits,structural_attempts:p.structural_attempts,
         roundtrip_characters:1027,doubles:0};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='pins'){
  Books.load();
  fs.writeFileSync(dst,JSON.stringify({files:[...new Set([...seen,...Object.keys(require.cache)])].sort()},null,2)+'\n',{flag:'wx'});return;
 }
 R.assert(mode==='batch','mode');const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
  if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort()},null,2)+'\n',{flag:'wx'});
}
if(require.main===module)main();
