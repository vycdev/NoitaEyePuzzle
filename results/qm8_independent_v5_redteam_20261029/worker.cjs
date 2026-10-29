'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const reads=new Set(),read=fs.readFileSync;fs.readFileSync=function(p,...args){if(typeof p==='string')reads.add(path.resolve(p));return read.call(this,p,...args)};
process.on('exit',()=>{if(process.env.STEP173_IO)fs.writeFileSync(process.env.STEP173_IO,JSON.stringify({reads:[...reads].sort(),modules:Object.keys(require.cache).sort()},null,2))});
const root='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const source=require(root+'/results/quarantine_amplitude_dial_20261029/worker.cjs').source;
const TC=require(root+'/results/two_class_deck_20261029/worker.cjs');
const Q=require(root+'/scripts/s2_robust_null_20261029.cjs'),R=require(root+'/scripts/related_text_models_20261025.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs'),B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const I=require('./rebuild.cjs'),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function packet(q){let p=source(q.trial),base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},p.alphabet.length),k=I.key(base,q.trial);if(q.control)k=I.control(k,q.trial);let S=p.pt.map(t=>I.encode(k,t));for(let i=0;i<9;i++)R.eq(I.decode(k,S[i]),p.pt[i]);R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);return {...q,S,pt:p.pt,key:k,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},H:D.detect(S).canonical,trace:S.map(()=>({guards:0})),source_hash:sha(p.pt),key_hash:sha(k),book:p.book,language:q.trial%9<3?'en':'fi',edits:p.edits,structural_attempts:p.attempts,rejections:{opening_tree:p.attempts-1,doubles:0}}}
if(require.main===module){const jobs=JSON.parse(fs.readFileSync(process.argv[2]));for(const j of jobs)process.stdout.write(JSON.stringify(packet(j))+'\n')}
module.exports={packet};
