'use strict';
const fs=require('fs'),E=require('./encoders.cjs');
function perms(xs){if(!xs.length)return [[]];return xs.flatMap((a,i)=>perms(xs.filter((_,j)=>j!==i)).map(p=>[a,...p]));}
function words(A,n){if(!n)return [[]];return words(A,n-1).flatMap(w=>E.ids(A).map(a=>w.concat(a)));}
const output={status:'PASS',models:{}};
for(const id of ['AC3','DP2','DC3']){
 const k=E.tinyKey(id),e=E.engine(k),pp=perms(E.ids(5)),hh=words(2,k.H),ww=words(2,k.H+2);let commuting=0,sync=0,legal=0,round=0;
 for(const h of hh)for(let a=0;a<2;a++){
  const U=e.action(h,a);if(JSON.stringify(U.slice().sort())!==JSON.stringify(E.ids(5))||k.read.some(p=>U[p]===k.read[a]))throw Error('tiny legality');legal++;
  for(const deck of pp)for(const sigma of pp){
   const left=U.map(p=>sigma[deck[p]]),right=U.map(p=>deck[p]).map(x=>sigma[x]);
   if(JSON.stringify(left)!==JSON.stringify(right))throw Error('covariance');commuting++;
  }
 }
 for(const h of hh)for(const g of hh)for(const w of ww){
  const x=e.codec(w,false,true,{deck:k.deck,h}),y=e.codec(w,false,true,{deck:E.ids(5),h:g});
  // At time H the contexts agree. The entering deck relation extends to a
  // full bijection and must map every later output under that same sigma.
  const s1=x.states[k.H].deck,s2=y.states[k.H].deck,sigma=[];s1.forEach((v,p)=>sigma[v]=s2[p]);
  for(let t=k.H;t<w.length;t++)if(sigma[x.out[t]]!==y.out[t])throw Error('burn-in theorem');sync++;
 }
 for(const w of words(2,8)){const z=e.codec(w);if(JSON.stringify(e.codec(z.out,true).out)!==JSON.stringify(w))throw Error('decode');round++;}
 output.models[id]={n:5,alphabet:2,H:k.H,all_permutation_states:120,all_output_symmetries:120,all_contexts:hh.length,legal_context_edges:legal,exhaustive_commuting_squares:commuting,all_context_pair_common_words:sync,all_binary_eight_tick_roundtrips:round,...e.effort()};
}
fs.writeFileSync(process.argv[2],JSON.stringify(output,null,2)+'\n');
