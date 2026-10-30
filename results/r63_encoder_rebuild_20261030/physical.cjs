'use strict';
// Direct array-pull encryption; independently use card-to-site positions for inverse.
function encode(k,plain,mutant='') {
 let deck=k.deck.slice(),queue=Array(k.d).fill(-1),last=-1,out=[],guard=0;
 for(const a of plain){
  const shift=k.kind==='RAIL'?queue.reduce((z,x)=>z+(x<0?0:x+1),0):0;
  let sites=Array.from({length:k.read.length},(_,i)=>k.kind==='RAIL'?2*((i+shift)%Math.floor(deck.length/2)):k.read[i]);
  if(mutant==='reader') sites=sites.map(x=>(x+1)%deck.length);
  let labels=sites.map(x=>deck[x]),g=k.guard?labels.indexOf(last):-1;
  if(g>=0 && mutant!=='guard'){labels[g]=deck[k.spare];guard++;}
  const c=labels[a];if(c===undefined)throw Error('input');out.push(c);last=c;
  let committed=k.d?(mutant==='commit'?a:queue.shift()):a;
  if(k.d)queue.push(a);
  const pull=committed<0?k.S:k.actions[committed];deck=pull.map(i=>deck[i]);
 }
 return {out,guard};
}
function decode(k,cipher) {
 const size=k.deck.length, pos=Array(size);k.deck.forEach((x,i)=>pos[x]=i);
 const inv=[k.S,...k.actions].map(p=>{let a=Array(size);p.forEach((x,i)=>a[x]=i);return a});
 let history=[],last=-1,result=[];
 for(const c of cipher){
  let delta=k.kind==='RAIL'?history.reduce((z,x)=>z+x+1,0):0;
  let sites=k.read.map((_,a)=>k.kind==='RAIL'?2*((a+delta)%Math.floor(size/2)):k.read[a]);
  if(k.guard && last>=0){let idx=sites.indexOf(pos[last]);if(idx>=0)sites[idx]=k.spare;}
  let a=sites.indexOf(pos[c]);if(a<0)throw Error('cipher label absent');result.push(a);
  let action=k.d?(history.length===k.d?history.shift():-1):a;
  if(k.d)history.push(a);
  let mapping=inv[action+1];for(let x=0;x<size;x++)pos[x]=mapping[pos[x]];last=c;
 }
 return result;
}
module.exports={encode,decode};
