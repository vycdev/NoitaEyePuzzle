'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),RT=path.resolve(__dirname,'generated/runtime');
const W=require(RT+'/results/marathon13_20261029/worker.cjs'), TC=require(RT+'/results/two_class_deck_20261029/worker.cjs'), Q=require(RT+'/scripts/s2_robust_null_20261029.cjs'), B=require(RT+'/scripts/b_decomposition_20261029.cjs'), D=require(RT+'/scripts/marathon8b_detector_20261029.cjs'), R=require(RT+'/scripts/related_text_models_20261025.cjs'),I=require('./rebuild.cjs');
function packet(trial,id,ctrl){const p=W.source(trial),base=TC.makeKey({m:16,level:3,c:.015673386,trial},p.alphabet.length), k0=I.construct(base,trial),k=id==='TS4'?(ctrl?I.control(k0,trial):k0):base;let S=[],trace=[];
 for(const pt of p.pt){const z=id==='TS4'?I.encode(k,pt):TC.codec(k,pt);let dec=id==='TS4'?I.decode(k,z.out):TC.codec(k,z.out,true);R.eq(dec.out,pt);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 return {id,trial,control:ctrl,S,pt:p.pt,key:k,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},H:D.detect(S).canonical,trace,book:p.book,language:trial%9<3?'en':'fi',edits:p.edits,structural_attempts:p.attempts};}
if(require.main===module){let jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');for(const q of jobs)fs.writeSync(fd,JSON.stringify(packet(q.trial,q.id,q.control))+'\n');fs.closeSync(fd);fs.writeFileSync(process.argv[3]+'.imports.json',JSON.stringify(Object.keys(require.cache).sort(),null,2));}
module.exports={packet};
