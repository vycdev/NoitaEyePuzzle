'use strict';
// New physical pull-deck implementation; no producer encoder or measurement imports.
function run(k, input, decode=false) {
 let deck=k.deck.slice(), q=Array(k.d).fill(null), hist=[], previous=null;
 const output=[], trace=[];
 for(const v of input){
  const A=k.read.length;
  const shift=k.kind==='K0'?0:k.kind==='LF4'?hist.reduce((a,b)=>a+b,0):q.reduce((a,b)=>a+(b===null?0:b+1),0);
  let sites=Array.from({length:A},(_,a)=>k.read[((k.kind==='LF4'?shift-a:shift+a)%A+A)%A]);
  let faces=sites.map(p=>deck[p]), gi=!k.guard||previous===null?-1:faces.indexOf(previous);
  if(k.guard&&gi>=0)faces[gi]=deck[k.spare];
  if(new Set(faces).size!==A)throw Error('invalid bank');
  const letter=decode?faces.indexOf(v):v;
  if(letter<0||letter>=A)throw Error('invalid input');
  const c=faces[letter]; output.push(decode?letter:c);
  const old=k.kind==='QT'?q.shift():letter;
  const pull=old===null?k.S:k.actions[old];
  deck=pull.map(i=>deck[i]);
  if(k.kind==='QT')q.push(letter);
  if(k.kind==='LF4')hist=hist.concat(letter).slice(-3);
  previous=c;
  trace.push([c,letter,gi>=0,gi===letter,deck.slice(),q.slice(),hist.slice()]);
 }
 return {out:output,trace};
}
module.exports={run};
