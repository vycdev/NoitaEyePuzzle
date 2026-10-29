'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const root=path.resolve(__dirname,'../..');
const A=require(root+'/results/tc_late_onset_20261029/worker.cjs'),TC=require(root+'/results/two_class_deck_20261029/worker.cjs'),R=require(root+'/scripts/related_text_models_20261025.cjs'),Q=require(root+'/scripts/s2_robust_null_20261029.cjs'),Books=require(root+'/scripts/repetition_structure_20261029.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs'),B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function pair(q){
 let base=A.packet({...q,id:'TB3'});const book=Books.load()[q.trial%9];const seed=crypto.createHash('sha256').update(JSON.stringify([186000000,'refrain',q.trial])).digest().readUInt32LE(0),r=R.A.rng(seed),start=r.below(book.text.length-7),tokens=Array.from(book.text.slice(start,start+8),x=>book.alphabet.indexOf(x));
 let pt=base.pt.map(x=>x.slice()),spans=[];
 for(let i=0;i<9;i++)for(const at of [32,64,96])if(at+8<=pt[i].length){let old=pt[i].slice(at,at+8);pt[i].splice(at,8,...tokens);spans.push({body:i,at,old,changed:old.filter((x,k)=>x!==tokens[k]).length,motif_overlap:(base.baseline_events||[]).filter(e=>e.body===i&&e.at<at+8&&e.at+e.tokens.length>at).length,be_overlap:base.edits.filter(e=>e.members.includes(i)&&e.at<at+8&&e.at+e.L>at).length});}
 let S=[],trace=[];for(const p of pt){let z=TC.codec(base.key,p);R.eq(TC.codec(base.key,z.out,true).out,p);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 let alt={...base,id:'REFRAIN',pt,S,trace,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},H:D.detect(S).canonical,source_hash:sha(pt),refrain:{start,tokens,seed,spans}};return [base,alt];
}
const [mode,src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(const q of jobs){const v=mode==='replay'?[A.packet(q)]:pair(q);for(const x of v)fs.writeSync(fd,JSON.stringify(x)+'\n');}fs.closeSync(fd);
