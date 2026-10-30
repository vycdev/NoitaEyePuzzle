'use strict';
// Pull-deck machine. Decoder and encoder both reset state on each invocation.
function run(key, input, guard, decode=false, fault='') {
 let deck=key.deck.slice(), history=[], last=null, out=[], trace=[];
 for (const value of input) {
  let A=key.read.length, shift=history.reduce((a,b)=>a+b,0), sites=Array.from({length:A},(_,i)=>key.read[((shift-i)%A+A)%A]);
  let bank=sites.map(p=>deck[p]), g=(guard||fault==='retained')&&last!==null?bank.indexOf(last):-1;
  if(g>=0) bank[g]=deck[key.spare];
  let letter=decode?bank.indexOf(value):value;
  if(letter<0||letter>=A) throw Error('unencodable symbol');
  if(fault==='early') deck=key.actions[letter].map(p=>deck[p]);
  let face=fault==='early'?deck[sites[letter]]:bank[letter];
  if(fault==='persistent'&&g>=0){let p=sites[g],q=key.spare;[deck[p],deck[q]]=[deck[q],deck[p]];}
  if(fault!=='early')deck=key.actions[letter].map(p=>deck[p]);
  history=history.concat(letter).slice(-3);last=face;out.push(decode?letter:face);
  trace.push({face,letter,guard:g>=0,selected:g===letter,deck:deck.slice(),history:history.slice(),site:sites[letter],spare:key.spare});
 }
 return {out,trace};
}
module.exports={run};
