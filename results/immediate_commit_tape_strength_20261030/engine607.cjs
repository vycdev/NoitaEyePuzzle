'use strict';
// Physical pull-deck: no queue, history, or producer codec.
function run(k,seq,decode=false,mutation='') {
 let deck=k.deck.slice(),last=null, out=[],trace=[];
 for(const v of seq){
  const prior=deck.slice();
  if(mutation==='timing'&&!decode)deck=k.actions[v].map(i=>deck[i]);
  const bank=k.read.map(i=>deck[i]);const gi=last===null?-1:bank.indexOf(last);
  if(gi>=0)bank[gi]=deck[k.spare];
  const a=decode?bank.indexOf(v):v;if(a<0||a>=bank.length)throw Error('invalid symbol');
  const c=bank[a];out.push(decode?a:c);
  if(mutation!=='timing') deck=(mutation==='empty'?k.S:k.actions[a]).map(i=>deck[i]);
  last=c;trace.push({c,a,guard:gi>=0,selected:gi===a,deck:deck.slice(),before:prior});
 }return {out,trace};
}
module.exports={run};
