'use strict';
const assert=require('assert'),crypto=require('crypto');
function replay(k,values,decode){
 const n=k.deck.length,A=k.read.length,spare=Array.from({length:n},(_,i)=>i).find(i=>!k.read.includes(i));
 let deck=k.deck.slice(),history=k.id==='K0'?Array(12).fill(A):Array(3).fill(0),previous=-1;
 const output=[],states=[];
 for(const v of values){
  const offset=k.id==='K0'?0:history.reduce((a,b)=>a+b,0);
  const raw=k.read.map((_,a)=>k.id==='K0'?k.read[a]:k.read[((offset-a)%A+A)%A]);
  const pos=deck.indexOf(previous), bank=raw.includes(pos);
  const eff=raw.map(p=>bank&&p===pos?spare:p);
  const a=decode?eff.findIndex(p=>deck[p]===v):v;
  assert(a>=0&&a<A);const c=deck[eff[a]];assert(c!==previous);
  states.push({deck:deck.slice(),deck_hash:crypto.createHash('sha256').update(JSON.stringify(deck)).digest('hex'),history:history.slice(),previous,requested:k.read[a],raw:raw[a],effective:eff[a],bank,redirect:raw[a]!==eff[a],output:c});
  output.push(decode?a:c);deck=k.actions[a].map(p=>deck[p]);previous=c;
  history=history.concat(a).slice(k.id==='K0'?-12:-3);
 }
 return {output,states};
}
module.exports={replay};
