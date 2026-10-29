'use strict';
const assert=require('assert'),{classify}=require('./study.cjs'),{replay}=require('./physical_replay.cjs');
const LF=require('../lf_family_joint_card_20261029/encoders.cjs'),SP=require('../sparse_delay_chart_20261029/encoders.cjs');
const deck=[0,1,2,3,4,5,6],read=[0,1,2],actions=[[1,0,2,3,4,5,6],[0,2,1,3,4,5,6],[0,1,3,2,4,5,6]],key={deck,read,actions,H:3,coeff:[1,1,1]};
const a=actions[0].map(x=>actions[1][x]),b=actions[1].map(x=>actions[0][x]);assert.notDeepStrictEqual(a,b);
let bank=0,redirect=0,inactive=0;
for(let code=0;code<729;code++){
 let x=code,seq=[];for(let i=0;i<6;i++){seq.push(x%3);x=Math.floor(x/3)}
 for(const id of ['K0','LF4']){
  const k={...key,id,H:id==='K0'?12:3,chart_pairs:[[],[],[]]},r=replay(k,seq,false),d=replay(k,r.output,true),engine=id==='K0'?SP.engine(k):LF.engine(k);
  assert.deepStrictEqual(d.output,seq);assert.deepStrictEqual(r.output,engine.codec(seq).out);assert.deepStrictEqual(engine.codec(r.output,true).out,seq);
  for(const s of r.states){if(s.bank&&!s.redirect)bank++;if(s.redirect)redirect++;if(!s.bank)inactive++}
 }
}
assert(bank&&redirect&&inactive);
function test(a,b){const src={pt:[a,b],copy:[a.map(()=>null),b.map(()=>null)]},arms={};for(const id of ['K0','LF4'])arms[id]=src.pt.map(seq=>replay({...key,id,H:id==='K0'?12:3},seq,false));const z=classify(src,arms);for(const o of z.opps)for(const name of ['K0','LF4'])if(o.arms[name].eligible)assert(o.arms[name].lag>=1&&o.arms[name].lag<=32);return z}
const noD=test([0,1,2],[1,2,0]);assert.strictEqual(noD.opps.length,0);
const identical=test([0,1,2],[0,1,2]);assert.strictEqual(identical.opps.length,0);
const z=test([0,...Array(45).fill(1)],[0,...Array(34).fill(2)]);for(const p of z.pairs)assert.strictEqual(p.length,35);
assert(z.opps.length);assert(z.opps.every(o=>o.t<35));for(const n of [1,8,32])assert(z.opps.some(o=>o.arms.K0.eligible&&o.arms.K0.lag===n));
console.log(JSON.stringify({status:'PASS',carrier:'legal seven-site, artificial action law',sequences:1458,ticks:8748,guard_bank_without_redirect:bank,guard_redirect:redirect,guard_inactive:inactive,noncommuting_actions:true,no_positive_divergence:true,identical_no_divergence:true,unequal_lengths:true,lag_window_bounded:true}));
