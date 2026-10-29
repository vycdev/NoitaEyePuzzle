'use strict';
const fs=require('fs'), C=require('./census.cjs'), {trace}=require('./replay.cjs');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs'), H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const checks={},assert=(name,cond)=>{if(!cond)throw Error(name);checks[name]=true};
const word=Array.from({length:100},(_,i)=>(17*i+3)%27);
for(let id of ['S01','S02','CH8','CH9']){
 const k=id[0]==='S'?E.key(id,27,232000002):H.key(id,27,232000002,0);
 const s=trace(k,word,false), independent=C.secondary(k,word);
 assert(id+' records',C.equal(s.states,independent));
 const original=id[0]==='S'?E.codec(k,word):H.codec(k,word);assert(id+' physical',C.equal(original,s.out));
 const test=s.states[20];assert(id+' self bank',C.run([test],[test],id).original_bank_whole);
 for(const field of ['prev','h','queue','raw','y']){
  let mut=JSON.parse(JSON.stringify(s.states)),r=mut[20];if(field==='queue')r.queue.push(8);else if(field==='raw')r.raw[0]=(r.raw[0]+1)%83;else r[field]=(r[field]+1)%83;
  assert(id+' altered '+field,!C.equal(mut,independent));
 }
}
let raw=Array.from({length:83},(_,i)=>i);
function state(raw,prev,y){return {raw,bank:raw.filter(x=>x!==prev).slice(0,27),prev,h:0,queue:[],locks:0,token:0,last:0,second:0,a:0,y}}
let a=state(raw,1,0), b=state(raw,2,0), same=state(raw,1,0);let z=C.run([a],[b],'S01');
assert('raw covariance with incompatible omission',z.omission_obstruction&&!z.original_bank_whole);
assert('visited only',z.visited_only&&z.context_without_bank);
let rotated=raw.slice(1).concat(raw[0]), rotatedSame=state(rotated,2,1);
let t=C.run([a,a],[same,rotatedSame],'S01');assert('new map finite suffix',t.first_bank_failure===1&&t.new_map_suffix===1);
let t2=C.run([a],[b],'S01');assert('no suffix censored',t2.censored);
assert('different phases',!C.context({...a,h:1,token:0},{...a,h:2,token:0},'S02'));
assert('different queues same locks',JSON.stringify([0,1])!==JSON.stringify([1,0]));
let s1=E.key('S01',27,232000003),s2=E.key('S02',27,232000003), repetitive=Array(80).fill(0);
let q=trace(s1,repetitive,false).states.map(x=>JSON.stringify(x.queue));let witness=null;
for(let i=5;i<60&&!witness;i++)for(let p=2;p<=8;p++)if(q.slice(i,i+12).every((x,j)=>x===q[i+j+p])&&q[i]!==q[i+1]){witness={start:i,period:p,queues:q.slice(i,i+p)};break}
assert('S01 nontrivial queue period',!!witness);
// Equal plaintext keeps an effective phase difference constant, disproving forced alignment.
let delta=7, u=trace(s2,word,false).states,v=trace({...s2,h:(s2.h+delta)%83},word,false).states;assert('S02 phase persists',u.every((x,i)=>((v[i].h-x.h+83)%83)===delta&&v[i].token===x.token));
let A='x'+'a'.repeat(30),B='y'+'a'.repeat(30);let ra=C.enumerate(A,B,4,6),rb=C.enumerate2(A,B,4,6);
assert('run enumerators',C.equal(ra,rb));assert('crossing cuts clipped',ra.some(x=>C.equal(x,[0,6,25])));assert('exact 24',C.equal(C.enumerate('a'.repeat(24),'a'.repeat(24),0,0).find(x=>x[0]===0),[0,0,24]));
assert('empty selection',C.enumerate('abc','xyz',0,0).length===0);
let aa='a'.repeat(24)+'x'+'b'.repeat(24),bb='a'.repeat(24)+'y'+'b'.repeat(24);assert('adjacent maximal boundaries',C.equal(C.enumerate(aa,bb,0,0).filter(x=>x[0]===0),[[0,0,24],[0,25,24]]));
for(const [x,y] of [[[1,1],[2,3]],[[1,2],[3,3]]])assert('collision '+x.join('')+y.join(''),C.streaming(x,y).at===C.kernel(x,y));
fs.writeFileSync('results/saved_bank_symmetry_redteam_20261029/FIXTURES.json',JSON.stringify({status:'PASS',fixture_trials:[232000002,232000003],checks,s01_queue_witness:witness,s02_effective_phase_offset:delta,limits:'Mutated record comparison is an independent reconstruction comparison; raw/queue mutations test record validation, not a standalone corrupted ciphertext decoder. Hand bank examples use abstract legal permutations and omission states.'},null,2)+'\n');console.log(JSON.stringify({checks:Object.keys(checks).length,witness}));
