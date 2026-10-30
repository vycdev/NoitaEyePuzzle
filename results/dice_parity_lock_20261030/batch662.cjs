'use strict';
// BATCH_CLOCK: emissions are sequential; persistent writes occur only at p=3.
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([650000000,...tags])).digest().readUInt32LE(0);return{below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(x,r){x=x.slice();for(let j=x.length-1;j>0;j--){const i=r.below(j+1);[x[j],x[i]]=[x[i],x[j]];}return x;}
function key(id,n=83,A=30,L=ids(n)){
 const m=Math.floor(n/2),tapes=[];
 if(id==='D_BATCH_SUM')for(let h=0;h<m;h++){
  const u=ids(n);for(let b=0;b<2;b++){
   const v=shuffle(ids(m),rng('public-batch-tape',n,h,b));
   for(let x=0;x<m;x++)u[2*x+b]=2*v[x]+b;
  }tapes.push(u);
 }
 return {id,n,A,m,L:L.slice(),tapes,public_tapes:true,phase0:0};
}
function signature(id,b,m){
 if(id==='R_BATCH_XOR')return b.reduce((s,x)=>s^(x%2),0);
 if(id==='R_BATCH_MOMENT')return (b[0]+2*b[1]+2*b[2]+b[3])%m;
 return b.reduce((s,x)=>s+x,0)%m;
}
function address(k,a,q){
 if(k.id!=='R_BATCH_XOR')return (a+q)%k.m;
 return q&&((a^1)<k.m)?(a^1):a;
}
function codec(k,input,decode=false,start={}){
 let D=k.L.slice(),q=start.q||0,p=start.phase||0,b=Array(p).fill(0);const out=[];
 for(const x of input){
  const bank=Array.from({length:k.A},(_,a)=>k.id==='D_BATCH_SUM'?D[2*a+p%2]:k.L[2*address(k,a,q)+p%2]);
  const a=decode?bank.indexOf(x):x;if(a<0||a>=k.A)throw Error('invalid token');
  out.push(decode?a:bank[a]);b.push(a);
  if(p===3){const h=signature(k.id,b,k.m);
   if(k.id==='D_BATCH_SUM')D=k.tapes[h].map(j=>D[j]);
   else if(k.id==='R_BATCH_XOR')q^=h;
   else q=(q+h)%k.m;
   b=[];
  }p=(p+1)%4;
 }
 return {out,state:{D,q,phase:p,b}};
}
module.exports={key,codec,rng,ids,shuffle,signature};
