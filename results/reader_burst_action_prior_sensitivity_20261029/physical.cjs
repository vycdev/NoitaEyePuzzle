'use strict';
// Independent forward and inverse-location operations. The guard is temporary.
function execute(key, input, window, inverse=false){
 const A=key.read.length, deck=key.deck.slice(), history=Array(window-1).fill(0), out=[];
 let last=-1, guards=0;
 const spare=Array.from({length:83},(_,i)=>i).find(i=>!key.read.includes(i));
 for(const v of input){
  const visible=deck.slice(),position=visible.indexOf(last);
  if(position>=0&&key.read.includes(position)){[visible[position],visible[spare]]=[visible[spare],visible[position]];guards++;}
  const sum=history.reduce((a,b)=>a+b,0);
  let letter,site;
  if(inverse){site=key.read.findIndex(p=>visible[p]===v);if(site<0)throw Error('invalid ciphertext');letter=window===1?site:((sum-site)%A+A)%A;}
  else {letter=v;site=window===1?letter:((sum-letter)%A+A)%A;}
  const face=visible[key.read[site]];if(inverse&&face!==v)throw Error('inverse mismatch');out.push(inverse?letter:face);
  const next=key.actions[letter].map(p=>deck[p]);for(let i=0;i<83;i++)deck[i]=next[i];last=face;
  if(window>1){history.shift();history.push(letter);}
 }
 return {out,guards};
}
function counts(bits){
 if(bits.length!==49||/[^01]/.test(bits))throw Error('invalid mask');
 const post=bits.slice(24), first=post.indexOf('0');
 let runs=[],start=-1;
 for(let i=0;i<=post.length;i++){if(i<post.length&&post[i]==='0'){if(start<0)start=i;}else if(start>=0){runs.push({length:i-start,right_censored:i===post.length});start=-1;}}
 return {exact_mask:bits==='1'.repeat(24)+'0'.repeat(4)+'1'.repeat(4)+'0'.repeat(4)+'1'.repeat(13),any13:/1{13}/.test(post),return13:first>=0&&/1{13}/.test(post.slice(first+1)),complete:runs.filter(r=>!r.right_censored).map(r=>r.length),censored:runs.filter(r=>r.right_censored).map(r=>r.length)};
}
module.exports={execute,counts};
