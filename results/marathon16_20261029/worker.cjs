'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
const access=JSON.parse(original.call(fs,path.join(__dirname,'ACCESS.json'))),allowed=new Set(access.read_files),gen=path.join(__dirname,'generated')+path.sep;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!allowed.has(s)&&!s.startsWith(gen))throw Error('undeclared input '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('./encoders.cjs'),TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs'),T121=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs'),Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function baseline(trial,stage){return T121.packet({id:'TB3',trial,m:16,level:3,c:.015673386,stage});}
function build(base,q){
 let k=q.id==='TB3'?{...base.key,id:'TB3'}:E.key(q.id,base.key,q.trial);if(q.control)k=E.shuffled(k,q.trial);
 const S=[],trace=[],eng=E.engine(k);for(const p of base.pt){const z=eng.codec(p);R.eq(eng.codec(z.out,true).out,p);S.push(z.out);trace.push({guards:0});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 return {...q,S,pt:base.pt,key:k,H:D.detect(S).canonical,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},source_hash:sha(base.pt),key_hash:sha(k),language:base.language,book:base.book,edits:base.edits,structural_attempts:base.structural_attempts,trace,effort:eng.effort()};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let prior=null,base=null;
 for(let i=0;i<jobs.length;i++){
   if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];let z;
   if(mode==='hand'){for(const h of E.hand())fs.writeSync(fd,JSON.stringify(h)+'\n');break;}
   else if(mode==='replay')z=T121.packet(q);
   else if(mode==='fixture')z=build(q.base,q.job);
   else if(mode==='draw'){if(q.trial!==prior){base=baseline(q.trial,q.stage);prior=q.trial;}z=build(base,q);}
   else throw Error('mode');
   fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={baseline,build};if(require.main===module)main();
