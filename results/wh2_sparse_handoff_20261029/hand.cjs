'use strict';
const E=require('./encoders.cjs'),ids=E.ids;
function fixtures(){
 const S=ids(83).map(i=>(i+1)%83),read=ids(5),base={deck:ids(83).reverse(),read,S,regionF:ids(41),regionN:ids(42).map(i=>i+41),pairs:read.map(a=>[[2*a,40+a]]),actions:read.map(a=>{const U=S.slice();[U[2*a],U[40+a]]=[U[40+a],U[2*a]];return U;})};
 const out=[];
 for(const [name,input,parities] of [['consecutive_space_dwell',ids(20).map(()=>4),[0,0]],['word_pair',ids(48).map(i=>[0,1,4,2,4,3,0,1,4,2,3,4][i%12]),[0,1]]]){
  const k={...E.key('WH8',base,180000001),parities};
  const z=E.codec(k,input,false,true),d=E.codec(k,z.out,true,true);
  if(JSON.stringify(d.out)!==JSON.stringify(input)||JSON.stringify(d.states)!==JSON.stringify(z.states))throw Error('hand');
  out.push({name,key:k,input,...z});
 }
 const deck=ids(83).map(i=>(i+1)%83),reference=ids(83),sites=ids(8),before=deck.slice(),swaps=E.restore(deck,reference,sites);
 out.push({name:'displacement_updated_inverse',before,reference,sites,deck,swaps});return out;
}
module.exports={fixtures};
