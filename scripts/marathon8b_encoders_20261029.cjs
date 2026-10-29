'use strict';
// Synthetic-only, causal exact codecs. Never calls a historical research CLI.
const R=require('./related_text_models_20261025.cjs');
const K=require('./marathon8b_deckkeys_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),mod=(x,n=83)=>(x%n+n)%n;
function deckCodec(k,input,decode=false){
 let deck=k.deck.slice(),out=[];
 for(const v of input){let a=v;
  if(decode){a=-1;for(let j=0;j<k.actions.length;j++){
   const p=k.family==='near_class'?k.read[j]:k.actions[j][0];
   if(deck[p]===v){if(a>=0)throw Error('ambiguous bank');a=j;}
  }if(a<0)throw Error('invalid bank');}
  const g=k.actions[a],y=k.family==='near_class'?deck[k.read[a]]:deck[g[0]];
  out.push(decode?a:y);deck=g.map(p=>deck[p]);
 }return out;
}
function notation(r){
 // One place, with adjacent pairs swapped independently on either side.
 const p=r.below(83),g=ids(83);
 for(let j=0;j+1<p;j+=2)[g[j],g[j+1]]=[g[j+1],g[j]];
 for(let j=p+1;j+1<83;j+=2)[g[j],g[j+1]]=[g[j+1],g[j]];
 return g;
}
function key(id,A,trial){
 if(['C01','C02'].includes(id))return {id,A,inner:K.makeKey(id==='C01'?8:'full',A,trial+870001)};
 const r=R.A.rng(202610298701+trial*193+Number(id.charCodeAt(0))*100003+Number(id.slice(1))*997);
 const k={id,A,L:R.shuffle(ids(83),r),P:R.shuffle(ids(83),r),step:ids(A).map(()=>1+r.below(82)),h:r.below(83),seed:1+r.below(0x7ffffffe),warp:ids(83).map(()=>r.below(256)),punch:ids(A).map(()=>1+r.below(255)),init:r.below(256)};
 if(id==='B01'){
  k.family='near_class';k.deck=k.L;k.read=R.sample(ids(83),A,r);k.actions=[];k.notations=[];
  for(let a=0;a<A;a++){
   let g,rows,tries=0;
   do{if(++tries>10000)throw Error('place notation legality cap');g=ids(83);rows=[];
    for(let j=0;j<24;j++){let z=notation(r);rows.push(z);g=z.map(x=>g[x]);}
    // A common hunt lead moves the short-range notation through all bells.
    const shift=1+r.below(82);g=ids(83).map(x=>g[mod(x+shift)]);rows.push(shift);
   }while(k.read.some(q=>g[q]===k.read[a]));
   k.actions.push(g);k.notations.push(rows);
  }
 }
 return k;
}
const MORSE=['.-','-...','-.-.','-..','.','..-.','--.','....','..','.---','-.-','.-..','--','-.','---','.--.','--.-','.-.','...','-','..-','...-','.--','-..-','-.--','--..','.-.-','---.','.--.-','/'];
const pc=x=>{let c=0;while(x){c+=x&1;x>>>=1;}return c;};
function codec(k,input,decode=false){
 const {id,A}=k;
 if(id==='B01')return deckCodec(k,input,decode);
 if(id==='C01'||id==='C02'){
  const encoded=decode?deckCodec(k.inner,input,true):input,history=[],innov=[],out=[];
  for(let t=0;t<encoded.length;t++){
   const pred=id==='C01'?(history[t-30]??0):(t<5?0:history[5*Math.floor(t/5)-1-t%5]);
   const a=decode?mod(encoded[t]+pred,A):encoded[t];
   innov.push(mod(a-pred,A));history.push(a);out.push(a);
  }
  return decode?out:deckCodec(k.inner,innov);
 }
 let h=k.h,prev=-1,t=0,bells=ids(83),stroke=0,lift=k.init,second=0,shift=k.init,marks=0,gaps=0,rng=k.seed>>>0,locks=0,queue=[],token=0,last=0,word=0;
 const out=[],prio=[];k.P.forEach((x,i)=>prio[x]=i);
 const next=x=>(Math.imul(1664525,x)+1013904223)>>>0;
 for(const value of input){
  let order=ids(83),after=rng;
  if(id==='B02')order=bells.slice();
  else if(id==='T01')order.sort((x,y)=>(((x^(x>>>1))^shift)&127)-(((y^(y>>>1))^shift)&127)||prio[x]-prio[y]);
  else if(id==='T02')order.sort((x,y)=>mod(x*(2*(marks%41)+1)+gaps)-mod(y*(2*(marks%41)+1)+gaps)||prio[x]-prio[y]);
  else if(id==='G01'){
   // A deterministic rejection tape supplies distinct nonzero increments.
   const chosen=[],seen=new Set();while(chosen.length<82){after=next(after);const x=1+((after>>>8)%82);if(!seen.has(x)){seen.add(x);chosen.push(x);}}
   const base=prev<0?0:k.L.indexOf(prev);order=chosen.map(x=>mod(base+x));
  }
  else if(id==='G02'){
   // Reconstruct a stateless permutation from the current RNG word.
   order=R.shuffle(order,R.A.rng(rng));
  }
  else if(id==='J01')order.sort((x,y)=>pc(k.warp[x]&lift)-pc(k.warp[y]&lift)||prio[x]-prio[y]);
  else if(id==='J02')order.sort((x,y)=>(pc(k.warp[x]^lift)+2*pc(k.warp[x]&second))-(pc(k.warp[y]^lift)+2*pc(k.warp[y]&second))||prio[x]-prio[y]);
  else if(id==='S01')order.sort((x,y)=>Number(!!(locks&(1<<(x%8))))-Number(!!(locks&(1<<(y%8))))||prio[x]-prio[y]);
  else if(id==='S02')order.sort((x,y)=>mod(x-token)-mod(y-token)||prio[x]-prio[y]);
  else throw Error('unknown encoder '+id);
  // G01 already uses coordinates relative to the last output, hence no phase.
  const bank=order.map(x=>k.L[mod(x+(id==='G01'?0:h))]).filter(x=>x!==prev);
  const a=decode?bank.slice(0,A).indexOf(value):value;
  R.assert(a>=0&&a<A,'ciphertext outside legal bank '+id);const y=bank[a];out.push(decode?a:y);
  if(id==='B02'){
   for(let c=0;c<1+a%7;c++){const parity=stroke++%2;for(let j=parity;j+1<83;j+=2)[bells[j],bells[j+1]]=[bells[j+1],bells[j]];}
  }else if(id==='T01'){
   const code=a===A-1?'/':MORSE[a];for(const v of code){shift=((shift<<1)|(v==='-'?1:0))&127;marks+=v==='-'?3:1;}gaps+=a===A-1?7:3;
  }else if(id==='T02'){marks=(marks+pc(a+1))%83;gaps=(gaps+5-pc(a+1))%83;}
  else if(id==='G01'){rng=after;for(let j=0;j<1+a%5;j++)rng=next(rng);}
  else if(id==='G02'){
   // Exact inverse modulo 2^32 of 1664525 is 4276115653.
   rng=a===A-1?Math.imul(4276115653,(rng-1013904223)>>>0)>>>0:next(rng);
   for(let j=0;j<a%3;j++)rng=next(rng);
  }else if(id==='J01'){lift^=k.punch[a];lift=((lift<<1)|(lift>>>7))&255;}
  else if(id==='J02'){[lift,second]=[second^k.punch[a],lift];}
  else if(id==='S01'){
   const route=a%8;queue.push((locks&(1<<route))?-1:route);if(queue.length>3)queue.shift();locks=0;
   for(const q of queue)if(q>=0)locks|=(1<<q)|(1<<((q+1)%8))|(1<<((q+7)%8));
  }else if(id==='S02'){token=mod(token+(a===A-1?-1:1)*(1+a));word+=a===A-1;}
  h=mod(h+k.step[a]);prev=y;last=a;t++;
 }
 return out;
}
module.exports={key,codec,deckCodec,notation,mod};
