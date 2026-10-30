'use strict';
const fs=require('fs'),assert=require('assert');
const D=require('/Users/vycdev/code/NoitaEyePuzzle/results/marathon31_delayed_commit_20261030/detector.cjs');
const {detectMasked,trace,calcMask}=require('./recount596.cjs');
const q=JSON.parse(fs.readFileSync(__dirname+'/generated/physical_plant.json'));let S=q.S,T=q.pt.map((p,i)=>{let z=trace(q.key,p);assert.deepStrictEqual(z.out,S[i]);return z.T}),cache=new Map(),stats={early:0};
for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let d=1-S[i].length;d<S[j].length;d++){let n=S[i].length;cache.set(`${i},${j},${d}`,{F:new Uint8Array(n),G:new Uint8Array(n)});}
assert.deepStrictEqual(detectMasked(S,cache,'union'),D.detect(S).H);
let x=calcMask(q.pt,T,q.key,0,1,0,stats);assert.deepStrictEqual(Array.from(x.F).map((v,i)=>v?i:-1).filter(i=>i>=14&&i<20),[14,15,16]);
// The wrong d+1 timing makes 17 flush, contradicting the frozen boundary.
let mutant={...q.key,d:q.key.d+1};let rejected=false;try{let z=calcMask(q.pt,T,mutant,0,1,0,{early:0});rejected=z.F[17]!==x.F[17]}catch(e){rejected=true}assert(rejected);
let boundary=calcMask(q.pt,T,q.key,0,1,7,{early:0});assert(boundary.Un.slice(q.pt[1].length-7).every(v=>v===0));
const out={alignment_range_censor:true,unmasked_redetection_equal:true,timing_mutation_caught:true,zero_data:detectMasked([],new Map(),'union').length,physical_characters:S.reduce((s,x)=>s+x.length,0)};
fs.writeFileSync(__dirname+'/generated/harness.json',JSON.stringify(out)+'\n');
