'use strict';
// Task-owned replay of the frozen TB3 source/key recipe. Historical modules are
// used as pinned factories and measurements; no historical driver is executed.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('forbidden '+s);seen.add(s);}return read.call(this,p,...args)};
const root='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const factory=require(root+'/results/two_class_deck_20261029/worker.cjs');
const source=require(root+'/scripts/s2_robust_null_20261029.cjs');
const related=require(root+'/scripts/related_text_models_20261025.cjs');
const books=require(root+'/scripts/repetition_structure_20261029.cjs');
const detector=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const scalar=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const tree=seq=>seq.flatMap((a,i)=>seq.slice(i+1).map(b=>related.lcp(a,b)));
function branches(){
 const lookup=Array.from({length:9},()=>Array(9).fill(0));let idx=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)lookup[i][j]=lookup[j][i]=related.PREFIX[idx++];
 const output=[];
 for(let t=0;t<=24;t++){
  const visited=new Set();
  for(let i=0;i<9;i++)if(!visited.has(i)){
   const parent=Array.from({length:9},(_,j)=>j).filter(j=>i===j||lookup[i][j]>=t);parent.forEach(j=>visited.add(j));
   const taken=new Set(),children=[];
   for(const j of parent)if(!taken.has(j)){const child=parent.filter(k=>j===k||lookup[j][k]>t);child.forEach(k=>taken.add(k));children.push(child)}
   if(children.length>1)output.push({fork:t,parent,children});
  }
 }
 return output;
}
function build(q){
 if(q.id!=='TB3')throw Error('only frozen TB3 supported');
 const base=source.source(q.source_trial,'A'),book=books.load()[q.source_trial%9];
 const seed=crypto.createHash('sha256').update(JSON.stringify([254000000,'source',q.id,q.trial])).digest().readUInt32LE(0),rng=related.A.rng(seed);
 let pt,edits,rejected=[],attempt=0;
 do{
  attempt++;if(attempt>100000)throw Error('source cap');pt=base.pt.map(a=>a.slice());edits=[];
  for(const branch of branches()){
   const members=branch.children[rng.below(branch.children.length)],L=3,at=branch.fork+1,start=rng.below(book.text.length-L+1),tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));let changed=0;
   for(const i of members){changed+=tokens.reduce((n,x,k)=>n+(pt[i][at+k]!==x),0);pt[i].splice(at,L,...tokens)}
   edits.push({...branch,members,L,at,start,tokens,changed,masked:0});
  }
  if(!same(tree(pt),related.PREFIX))rejected.push({attempt,reason:'opening_tree',edits});else break;
 }while(true);
 const key=factory.makeKey({...q,trial:q.key_trial},base.alphabet.length),S=[],trace=[];
 for(const seq of pt){const out=factory.codec(key,seq);S.push(out.out);trace.push({guards:out.guards});}
 const values={...source.measure(S),...scalar.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])};
 return {...q,S,pt,baseline_pt:base.pt,key,values,key_hash:hash(key),source_hash:hash(pt),book:base.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0,H:detector.detect(S).canonical,trace,edits,structural_attempts:attempt,rejections:{opening_tree:rejected.length,doubles:0},baseline_events:base.events,baseline_source_hash:hash(base.pt),rejected_plans:rejected};
}
const [jobsPath,outPath,limit]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobsPath,'utf8'));
const fd=fs.openSync(outPath,'wx');try{for(const q of jobs){if(Date.now()/1000>Number(limit))throw Error('deadline');fs.writeSync(fd,JSON.stringify(build(q))+'\n')}}finally{fs.closeSync(fd)}
fs.writeFileSync(outPath+'.reads.json',JSON.stringify([...seen].sort(),null,2)+'\n');
