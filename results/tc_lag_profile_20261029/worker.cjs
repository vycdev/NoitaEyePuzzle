'use strict';
// Step140: task-local source arms; historical TC key/codec/source untouched.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),orig=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json|flat_hazard_theory|tc_flat_hazard/.test(s))throw Error('forbidden '+s);seen.add(s);}return orig.call(this,p,...args);};
const TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const forks=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs').forks;
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([140000000,...tags])).digest().readUInt32LE(0));}
function editedSource(q){
 const source=Q.source(q.trial,'A'),book=Books.load()[q.trial%9],r=rand('source',q.id,q.trial),F=forks();
 const protectedSites=R.ids(9).map(()=>new Set());
 for(const e of source.events||[])for(let t=e.at;t<e.at+e.tokens.length;t++)protectedSites[e.body].add(t);
 const rejects={opening_tree:0,doubles:0};
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=source.pt.map(s=>s.slice()),edits=[];
  for(const f of F){
   const members=f.children[r.below(f.children.length)],L=q.id==='B1'||q.id==='SP3'?1:q.id==='B2'?2:q.id==='MX'?(r.below(2)?12:1):q.id==='P12'?12:3;
   const offsets=q.id==='SP3'?[1,9,17]:[q.id==='D4'?5:1];
   for(const offset of offsets){
    const at=f.fork+offset,start=r.below(book.text.length-L+1),tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));
    let changed=0,masked=0;
    for(let k=0;k<L;k++){
     const t=at+k;if(q.id==='P12'&&members.some(i=>protectedSites[i].has(t))){masked++;continue;}
     for(const i of members){changed+=pt[i][t]!==tokens[k];pt[i][t]=tokens[k];}
    }
    edits.push({...f,members,L,at,start,tokens,changed,masked});
   }
  }
  if(!same(tree(pt),R.PREFIX)){rejects.opening_tree++;continue;}
  return {...source,pt,edits,structural_attempts:attempt,rejections:rejects,baseline_source_hash:sha(source.pt),baseline_events:source.events};
 }throw Error('source structural cap');
}
function packet(q){
 const p=editedSource(q),key=TC.makeKey(q,p.alphabet.length),S=[],trace=[];
 for(const input of p.pt){const z=TC.codec(key,input);R.eq(TC.codec(key,z.out,true).out,input);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 const qout={...q,S,pt:p.pt,key,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},key_hash:sha(key),source_hash:sha(p.pt),book:p.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0,H:D.detect(S).canonical,trace,edits:p.edits,structural_attempts:p.structural_attempts,rejections:p.rejections,baseline_events:p.baseline_events,baseline_source_hash:p.baseline_source_hash};
 if(q.id==='P12'){qout.protected_motifs_intact=(p.baseline_events||[]).every(e=>same(p.pt[e.body].slice(e.at,e.at+e.tokens.length),e.tokens));R.assert(qout.protected_motifs_intact,'motif mask');}
 return qout;
}
function main(){const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort()},null,2)+'\n');}
module.exports={packet,editedSource};if(require.main===module)main();
