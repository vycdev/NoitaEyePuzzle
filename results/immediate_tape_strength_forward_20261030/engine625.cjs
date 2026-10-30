'use strict';
// Independent physical deck implementation; action is a pull permutation.
function run(k, seq, decode=false, mutation='') {
 let cards=Array.from(k.deck), previous=null, out=[],trace=[];
 const apply=(a)=>Array.from(a,position=>cards[position]);
 for (const v of seq) {
  const before=cards.slice();
  if(mutation==='timing'&&!decode) cards=apply(k.actions[v]);
  const faces=k.read.map(site=>cards[site]);
  const guard=previous===null ? -1 : faces.findIndex(face=>face===previous);
  if(guard!==-1) faces[guard]=cards[k.spare];
  const a=decode ? faces.findIndex(face=>face===v) : v;
  if(a<0||a>=faces.length) throw Error('invalid symbol');
  const c=faces[a]; out.push(decode?a:c);
  if(mutation!=='timing') cards=apply(mutation==='empty'?k.S:k.actions[a]);
  previous=c;trace.push({c,a,guard:guard!==-1,selected:guard===a,deck:cards.slice(),before});
 }
 return {out,trace};
}
module.exports={run};
