'use strict';
const M=require('./machines701.cjs'), assert=require('assert');
let count=0, maxWait=0;
for(const A of [3,27,30]) for(const n of [A===3?19:83]) for(const d of ['UP','DOWN']) for(const m of [3,4,6,8,12]) {
 const k=M.key(`${d}_SUM${m}`,n,A);assert.equal(k.m,m);
 let x=731;function rnd(z){x=(Math.imul(x,1664525)+1013904223)>>>0;return x%z;}
 for(let test=0;test<2000;test++){
  let s={q:rnd(n),h:rnd(A),z:rnd(m)},t={q:rnd(n),h:rnd(A),z:rnd(m)},startOffset=null,first=null;
  for(let i=0;i<2*A+10;i++){
   let a=rnd(A), f=M.close(k,s.h,a),g=M.close(k,t.h,a);
   s=M.step(k,s,a);t=M.step(k,t,a);
   if(f&&g&&first===null){first=i;startOffset=(s.q-t.q+n)%n;assert.equal(s.h,t.h);assert.equal(s.z,t.z);}
   if(first!==null){assert.equal((s.q-t.q+n)%n,startOffset);assert.equal(s.h,t.h);assert.equal(s.z,t.z);}
  }
  assert(first!==null && first<A);maxWait=Math.max(maxWait,first+1);count++;
 }
}
console.log(JSON.stringify({status:'PASS',cases:count,maximum_ticks_to_shared_trigger:maxWait,scope:'deterministic pseudorandom states and common words; independent constant-input and inverse controls in PRIMITIVE_CONTROLS'},null,2));
