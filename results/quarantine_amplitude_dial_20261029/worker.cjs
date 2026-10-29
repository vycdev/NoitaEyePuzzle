'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json|step155|d66_redteam/.test(s))throw Error('forbidden '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('./encoders.cjs'),Old=require(ROOT+'/results/marathon13_20261029/worker.cjs'),TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs'),T121=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function source(trial){const p=Q.source(trial,'A'),b=Books.load()[trial%9],r=E.rng('source','TB3',trial);
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=p.pt.map(s=>s.slice()),edits=[];
  for(const f of T121.forks()){const members=f.children[r.below(f.children.length)],at=f.fork+1,L=3,start=r.below(b.text.length-L+1),tokens=Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x));for(const i of members)pt[i].splice(at,L,...tokens);edits.push({...f,members,at,L,start,tokens});}
  if(JSON.stringify(tree(pt))===JSON.stringify(R.PREFIX))return {...p,pt,edits,attempts:attempt};
 }throw Error('source cap');}
function packet(q){
 const p=source(q.trial),base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},p.alphabet.length);let k=E.key(q.id,base,q.trial);if(q.control)k=E.shuffled(k,q.trial);
 const S=[],trace=[];for(const input of p.pt){const z=E.codec(k,input);R.eq(E.codec(k,z.out,true).out,input);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 return {...q,S,pt:p.pt,key:k,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},H:D.detect(S).canonical,trace,source_hash:sha(p.pt),key_hash:sha(k),book:p.book,language:q.trial%9<3?'en':'fi',edits:p.edits,structural_attempts:p.attempts,rejections:{opening_tree:p.attempts-1,doubles:0}};
}
function main(){const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){R.assert(Date.now()/1000<+deadline,'deadline');const q=jobs[i];let z;
  if(mode==='saved'){
   z=q.saved_kind==='148'?Old.packet(q.job):T121.packet(q.job);
  }else z=packet(q);
  fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={packet,source};if(require.main===module)main();
