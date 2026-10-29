'use strict';
// Step252: historical packet components, source-mask intervention only.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
const forbidden=['sg4_context_gate_test_20261029'];
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s)||forbidden.some(x=>s.includes(x)))throw Error('forbidden '+s);seen.add(s);
}return original.call(this,p,...args);};
const TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs');
const Old=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const P=require(ROOT+'/scripts/post_divergence_returns_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require(ROOT+'/scripts/b_decomposition_20261029.cjs');
const X=require(ROOT+'/scripts/repeat_map_20261029.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([252000000,...tags])).digest().readUInt32LE(0));}
function maskSource(trial,cell){
 // Original .12 substitutions are replaced; all original motif placements and
 // tokens remain in both arms. Required fork letters and shared headers remain.
 const old=Q.source(trial,'A'),p=P.substitutionSource(trial,0),book=Books.load()[trial%9],pt=p.pt.map(s=>s.slice()),mask=[],replacement=[],details=[];
 R.eq(p.book,old.book);
 for(let i=0;i<9;i++){
  const r=rand('mask',trial,i),rr=rand('replacement',trial,i),start=rr.below(book.text.length-pt[i].length);
  const tape=Array.from(book.text.slice(start,start+pt[i].length),x=>book.alphabet.indexOf(x));replacement.push({body:i,start});
  let state=false,previous=cell.e;const bits=Array(pt[i].length).fill(false),eligible=pt[i].length-OPEN[i]-1;
  for(let k=0;k<eligible;k++){
   const t=OPEN[i]+1+k,target=cell.e*(1+cell.d*k/Math.max(1,eligible-1));
   if(!k)state=r.below(1000000000)/1e9<target;
   else {
    const enter=(target-previous*(1-1/cell.L))/(1-previous);
    R.assert(enter>=-1e-12&&enter<=1+1e-12,'impossible Markov occupancy/run specification');
    const u=r.below(1000000000)/1e9;state=state?u>=1/cell.L:u<enter;
   }
   previous=target;bits[t]=state;if(state)pt[i][t]=tape[t];
  }
  mask.push(bits);details.push({body:i,eligible,mask_edits:bits.filter(Boolean).length});
 }
 // Last-write-wins historical copy layer is retained. It is part of the packet
 // builder, not a newly tuned source motif or post-scoring repair.
 for(const e of old.events)for(let k=0;k<e.tokens.length;k++)pt[e.body][e.at+k]=e.tokens[k];
 R.eq(tree(pt),R.PREFIX);
 return {old,p:{...old,pt},mask,replacement,details,template:p.book};
}
function bePair(trial,cell){
 const z=maskSource(trial,cell),r=rand('BE3',trial),book=Books.load()[trial%9],forks=Old.forks(),rejects={opening_tree:0};
 for(let attempt=1;attempt<=100000;attempt++){
  const arrays=[z.p.pt.map(s=>s.slice()),z.old.pt.map(s=>s.slice())],edits=[];
  for(const f of forks){
   const members=f.children[r.below(f.children.length)],L=3,at=f.fork+1,start=r.below(book.text.length-L+1),tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));
   for(const pt of arrays)for(const i of members)pt[i].splice(at,L,...tokens);
   edits.push({...f,members,L,at,start,tokens});
  }
  if(arrays.some(pt=>!same(tree(pt),R.PREFIX))){rejects.opening_tree++;continue;}
  return {...z,pt:arrays[0],baseline:arrays[1],edits,structural_attempts:attempt,rejections:rejects};
 }throw Error('BE3 source structural cap');
}
function encode(q,pt,key,arm,extra){
 const S=pt.map(s=>{const z=TC.codec(key,s);R.eq(TC.codec(key,z.out,true).out,s);return z.out;});
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 const H=D.detect(S).canonical,g=X.graph(R.LENGTHS,H).summary;
 return {...q,arm,pt,key,S,H,values:{...Q.measure(S),...B.measure(S,{open:OPEN},['C6'])},repeat_map:g,roundtrip_characters:1027,doubles:0,source_hash:sha(pt),key_hash:sha(key),...extra};
}
function pair(q){
 const z=bePair(q.trial,q.cell),key=TC.makeKey({id:'TB3',trial:q.trial,m:16,level:3,c:.015673386},z.p.alphabet.length);
 const extra={book:z.p.book,language:q.trial%9<3?'en':'fi',edits:z.edits,baseline_events:z.old.events,mask:z.mask,replacement:z.replacement,mask_details:z.details,template:z.template,structural_attempts:z.structural_attempts,rejections:z.rejections};
 return [encode(q,z.pt,key,'candidate',extra),encode(q,z.baseline,key,'TB3-S0',{...extra,mask:undefined})];
}
function main(){
 const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'deadline');for(const q of pair(jobs[i]))fs.writeSync(fd,JSON.stringify(q)+'\n');
  if((i+1)%8===0)process.stderr.write(JSON.stringify({groups:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),groups:jobs.length},null,2)+'\n');
}
module.exports={pair,maskSource,inputs:()=>{Books.load();require(ROOT+'/scripts/marathon7_encoders_20261029.cjs');require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');return [...seen].sort();}};if(require.main===module)main();
