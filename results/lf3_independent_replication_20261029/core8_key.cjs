'use strict';
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([271000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,b,trial){
 const k={...b,id,trial,H:['RP16','FA16'].includes(id)?16:12},A=b.read.length;
 if(id==='TB3'){k.H=0;return k;}
 if(id==='RA12'){
  const r=rng('core8',trial),F=b.regionF,N=b.regionN; k.actions=[];k.core_pairs=[];k.core_attempts=[];
  for(let a=0;a<A;a++){
   let U,T,ps,attempt=0;
   do{if(++attempt>100000)throw Error('core8 cap');T=ids(83);ps=[];
    for(let j=0;j<8;j++){const x=r.below(83),cross=r.below(1e9)/1e9<.015673386,pool=F.includes(x)?(cross?N:F):(cross?F:N),ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}
    U=T.map(p=>b.S[p]);
   }while(b.read.some(p=>U[p]===b.read[a]));
   k.actions.push(U);k.core_pairs.push(ps);k.core_attempts.push(attempt);
  }
 }
 if(id==='FA16'){const r=rng('affine',trial);k.alpha=ids(A).map(()=>1+r.below(82));k.beta=ids(A).map(()=>r.below(83));}
 return k;
}

module.exports={key};
