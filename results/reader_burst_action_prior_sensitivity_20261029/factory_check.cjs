'use strict';
const {factory}=require('./factory.cjs');
const wrong=require('./generated/reference_wrong.cjs'),core=require('./generated/reference_core.cjs');
const assert=require('assert');
const rows=[];
for(const A of [27,30])for(let i=0;i<16;i++){
 const trial=352000000+i,p=factory(trial,A);
 for(const [name,ref] of [['wrong',wrong],['core',core]]){
  const v=p[name],expected=ref.key(trial,A);
  for(const field of ['read','deck','actions'])assert.deepStrictEqual(v[field],expected[field],`${name}/${A}/${trial}/${field}`);
  rows.push({A,trial,prior:name,attempts:v.provenance.reduce((s,x)=>s+x.attempts,0),guard_unsafe_actions:v.actions.filter((U,a)=>v.read.some(pos=>U[pos]===v.read[a])).length});
 }
 assert.deepStrictEqual(p.wrong.read,p.core.read);assert.deepStrictEqual(p.wrong.deck,p.core.deck);
}
console.log(JSON.stringify({comparisons:rows.length,full_keys_per_language:16,rows},null,2));
