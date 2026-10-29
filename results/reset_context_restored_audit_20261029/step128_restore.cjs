'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert');
const base=path.join(__dirname,'generated/factory/scripts');
const Q=require(base+'/s2_robust_null_20261029.cjs'), K=require(base+'/mixing_dial_flatness_20261029.cjs'),D=require(base+'/marathon8b_detector_20261029.cjs');
function scatterDecode(key,ct){let deck=key.deck.slice(),pt=[];for(const symbol of ct){const a=key.read.findIndex(site=>deck[site]===symbol);assert(a>=0);pt.push(a);let next=Array(83);for(let j=0;j<83;j++){let p=key.actions[a].indexOf(j);next[p]=deck[j];}deck=next;}return pt;}
const [m,limit,out]=process.argv.slice(2);const folder='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/b_s2_source_sweep_20261029/generated';
const jobs=JSON.parse(fs.readFileSync(`${folder}/main_m${m}_B_jobs.json`));const rows=fs.readFileSync(`${folder}/main_m${m}_B_packets.jsonl`,'utf8').trim().split('\n').map(JSON.parse); const fd=fs.openSync(out,'wx');let start=Date.now();
for(let i=0;i<Math.min(+limit,jobs.length);i++){
 const q=jobs[i],src=Q.source(q.trial,q.arm),key=K.makeKey(+m,src.alphabet.length,q.key_trial); const p=Q.packet(q); p.H=D.detect(p.S).canonical;
 assert.deepStrictEqual(p,rows[i]); if(i<16)for(let j=0;j<9;j++)assert.deepStrictEqual(scatterDecode(key,p.S[j]),src.pt[j]);
 fs.writeSync(fd,JSON.stringify({index:i,job:q,plaintext:src.pt,key,alphabet:src.alphabet})+'\n');
}
fs.closeSync(fd);console.log(JSON.stringify({m,records:Math.min(+limit,jobs.length),roundtrip_records:Math.min(16,+limit),seconds:(Date.now()-start)/1000,all_archived_fields_exact:true}));
