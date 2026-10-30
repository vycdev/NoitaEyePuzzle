'use strict';
function machine(key,inputs,decode=false,fault='') {
 let cards=key.deck.slice(), queue=Array(key.d).fill(null), previous=null, result=[], ticks=[];
 for(const value of inputs){
  const n=key.read.length, shift=key.kind==='K0'?0:queue.reduce((a,v)=>a+(v===null?0:v+1),0);
  const sites=key.read.map((_,j)=>key.read[(j+shift)%n]);
  let faces=sites.map(i=>cards[i]);
  const guarded=key.guard&&previous!==null?faces.indexOf(previous):-1;
  if(guarded>=0){faces[guarded]=cards[key.spare];if(fault==='persistent_guard')cards[sites[guarded]]=cards[key.spare];}
  const symbol=decode?faces.indexOf(value):value;
  if(symbol<0||symbol>=n) throw Error('invalid symbol');
  const out=faces[symbol]; result.push(decode?symbol:out);
  const committed=key.kind==='K0'?symbol:(fault==='queue_not_shifted'?queue[0]:queue.shift());
  if(key.kind==='QT'){if(fault==='queue_not_shifted')queue[queue.length-1]=symbol;else queue.push(symbol);}
  cards=(committed===null?key.S:key.actions[committed]).map(i=>cards[i]);
  previous=out; ticks.push([out,symbol,guarded>=0,guarded===symbol,cards.slice(),queue.slice(),[]]);
 }
 return {out:result,trace:ticks};
}
module.exports={machine};
