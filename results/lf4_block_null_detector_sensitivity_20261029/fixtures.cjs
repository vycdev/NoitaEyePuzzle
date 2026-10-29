'use strict';
const assert=require('assert'),D=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_detector_20261029.cjs'),B=require('/Users/vycdev/code/NoitaEyePuzzle/results/marathon19_covariant_forgetting_20261029/block_null.cjs'),{oracle,coords,validate,tax,hash}=require('./pilot.cjs');
function check(S){assert.deepStrictEqual(coords(D.detect(S).canonical),oracle(S));}
// Exhaust all pairs of binary strings through length 7; min 24 means no hits,
// but exercises trim, offsets and endpoint scanning. Longer nontrivial carriers follow.
for(let n=1;n<=7;n++)for(let a=0;a<2**n;a++)for(let b=0;b<2**n;b++)check([Array.from({length:n},(_,i)=>(a>>i)&1),Array.from({length:n},(_,i)=>(b>>i)&1)]);
for(let a=0;a<64;a++)for(let b=0;b<64;b++)check([Array.from({length:24},(_,i)=>(a>>(i%6))&1),Array.from({length:24},(_,i)=>(b>>(i%6))&1)]);
let S=Array.from({length:9},(_,i)=>Array.from({length:120},(_,t)=>(t*17+i*7+Math.floor(t/9)*i)%83));
// One pair carries a repeated equality pattern under distinct labels, beyond cuts.
let pattern=Array.from({length:30},(_,t)=>(t*7+Math.floor(t/3))%17);for(let t=0;t<30;t++){S[0][45+t]=pattern[t];S[1][60+t]=pattern[t]+30;}
check(S);let h=D.detect(S).canonical;assert(h.some(x=>x.i===0&&x.j===1&&x.start<=45&&x.end>=75));let hit=h.find(x=>x.i===0&&x.j===1&&x.start<=45&&x.end>=75);assert(tax([], [hit]).outside===1);assert(tax([hit],[hit]).inherited===1);let shifted={...hit,start:hit.start-1,length:hit.length+1};assert(tax([hit],[shifted]).overlap===1);
let broken=S.map(x=>x.slice());broken[1][70]=broken[1][60];check(broken);assert(!D.detect(broken).canonical.some(x=>x.i===0&&x.j===1&&x.start<=45&&x.end>=75));
let relabeled=S.map(x=>x.map(v=>(v+20)%83));check(relabeled);
let short=Array.from({length:9},(_,i)=>[i,(i+1)%83]);let z=B.draw({trial:309000000,id:'nofree',S:short,H:[]});validate(short,z.S,[],z.null_receipt);assert.equal(z.null_receipt.free_positions,0);
let bad=short.map(x=>x.slice());bad[0]=Array.from({length:25},(_,i)=>i%2).concat([0,0]);assert.throws(()=>B.draw({trial:309000001,id:'cap',S:bad,H:[]}),/rejection cap/);
let corrupt=z.S.map(x=>x.slice());corrupt[0][0]=82;let validHash=hash(corrupt);assert.equal(validHash,hash(corrupt));assert.throws(()=>validate(short,corrupt,[],z.null_receipt));
console.log(JSON.stringify({binary_pairs:21844, periodic_length24_pairs:4096,positive_hits:h.length,positive:hit,broken:true,relabeled:true,no_free:z.null_receipt.free_positions,rejection_cap:true,valid_hash_semantic_corruption_rejected:true}));
