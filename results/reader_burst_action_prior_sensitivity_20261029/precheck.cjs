'use strict';
const assert=require('assert'),{factory}=require('./factory.cjs'),{execute,counts}=require('./physical.cjs');
const wrong=require('./generated/reference_wrong.cjs'),core=require('./generated/reference_core.cjs');
const cases=[];
for(const A of [27,30])for(let t=0;t<16;t++){
 const trial=352000000+t,k=factory(trial,A),source=Array.from({length:49},(_,i)=>(i*i+7*t+3*i)%A);
 for(const [prior,ref] of [['wrong',wrong],['core',core]])for(const window of [1,3,4]){
  const key=k[prior],x=execute(key,source,window),y=execute(key,x.out,window,true);
  assert.deepStrictEqual(y.out,source);assert.deepStrictEqual(x.out,ref.run(ref.key(trial,A),source,window));
  assert.deepStrictEqual(execute(key,y.out,window).out,x.out);cases.push({A,trial,prior,window,guards:x.guards});
 }
}
let a=counts('1'.repeat(49));assert(a.any13&&!a.return13&&a.complete.length===0);
a=counts('1'.repeat(24)+'0'.repeat(4)+'1'.repeat(4)+'0'.repeat(4)+'1'.repeat(13));assert(a.exact_mask&&a.any13&&a.return13);assert.deepStrictEqual(a.complete,[4,4]);
a=counts('1'.repeat(24)+'0'.repeat(25));assert.deepStrictEqual(a.censored,[25]);assert.deepStrictEqual(a.complete,[]);
console.log(JSON.stringify({physical_examples:cases.length,cases,counter_controls:'all equal, exact mask, right censored'},null,2));
