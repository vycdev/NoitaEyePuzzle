'use strict';
// Five non-deck implementations. K0 lives separately in k0.cjs.
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i),mod=(x,n=83)=>(x%n+n)%n;
function prng(seed){let s=seed>>>0;return {below(n){s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function rng(...tags){return prng(crypto.createHash('sha256').update(JSON.stringify([475000000,...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let j=a.length-1;j>0;j--){const i=r.below(j+1);[a[j],a[i]]=[a[i],a[j]];}return a;}
function key(id,A,trial){
 const seed=crypto.createHash('sha256').update(JSON.stringify([475000000,'key',id,trial])).digest().readUInt32LE(0),r=prng(seed);
 const k={id,A,seed,D:shuffle(ids(83),r),x:r.below(83),u:1+r.below(82),v:r.below(83),x32:r.below(4294967296)};
 if(id==='SUM83')k.step=shuffle(ids(82).map(x=>x+1),r).slice(0,A);
 if(id==='AFF83'){
  k.alpha=ids(A).map(()=>1+r.below(82));
  k.beta=ids(A).map(a=>{const bad=new Set(ids(A).map(b=>mod(a-k.alpha[a]*b))),pool=ids(83).filter(b=>!bad.has(b));return pool[r.below(pool.length)];});
 }
 if(id==='TAB83')k.T=ids(83).map(x=>shuffle(ids(83).filter(y=>y!==x),rng('row',seed,x)).slice(0,A));
 if(!['SUM83','AFF83','HASH8','TAB83','LCG82'].includes(id))throw Error('id');
 return k;
}
function initial(k){return {x:k.x,u:k.u,v:k.v,x32:k.x32,last:-1,h:[]};}
function bank(k,s){
 if(k.id==='SUM83')return k.step.map(z=>mod(s.x+z));
 if(k.id==='AFF83')return ids(k.A).map(a=>mod(s.u*a+s.v));
 if(k.id==='TAB83')return k.T[s.x].slice();
 if(k.id==='LCG82')return ids(k.A).map(a=>{let j=(a+(s.x32>>>16))%82;return s.last<0?j:j+(j>=s.last);});
 if(k.id==='HASH8'){
  const h=s.h.reduce((x,a)=>mod(31*x+a+1),0),b=ids(k.A).map(a=>mod(h+2*a)),j=b.indexOf(s.last);
  if(j>=0)b[j]=ids(83).find(x=>!b.includes(x));return b;
 }throw Error('bank');
}
function next(k,s,a,c){
 const z={...s,last:c};
 if(k.id==='SUM83'||k.id==='TAB83')z.x=c;
 if(k.id==='AFF83'){z.u=mod(s.u*k.alpha[a]);z.v=mod(s.v+s.u*k.beta[a]);}
 if(k.id==='HASH8')z.h=s.h.concat(a).slice(-(k.window||8));
 if(k.id==='LCG82')z.x32=(Math.imul(1664525,s.x32)+1013904223+a)>>>0;
 return z;
}
function codec(k,seq,decode=false,start=null){
 let s=start||initial(k);const out=[];
 for(const v of seq){const b=bank(k,s),a=decode?b.findIndex(c=>k.D[c]===v):v;if(a<0||a>=k.A||new Set(b).size!==k.A)throw Error('invalid bank/symbol');
  const c=b[a];if(c===s.last)throw Error('double');out.push(decode?a:k.D[c]);s=next(k,s,a,c);
 }return {out,state:s};
}
function trigram(c){return [Math.floor(c/25),Math.floor(c/5)%5,c%5];}
module.exports={rng,prng,shuffle,key,initial,bank,next,codec,trigram,mod};
