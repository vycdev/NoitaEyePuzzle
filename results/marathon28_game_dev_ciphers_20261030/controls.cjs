'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),ids=n=>Array.from({length:n},(_,i)=>i),out=[];
for(const id of ['SUM83','AFF83','HASH8','TAB83','LCG82'])for(let plant=0;plant<3;plant++){
 const A=plant===1?30:27,k=E.key(id,A,475000000+plant),r=E.rng('toy',plant),p=ids(19).map(()=>r.below(A)),q=ids(23).map(()=>r.below(A)),w=ids(160).map(()=>r.below(A));
 const a=E.codec(k,p).state,b=E.codec(k,q).state,c=E.codec(k,w,false,a).out,d=E.codec(k,w,false,b).out;
 // Exact paired-state fixed-injection recursion from the theorem; no score tuning.
 let x=a,y=b,first=w.length;const map=new Map(),rev=new Map();
 for(let j=0;j<w.length;j++){
  const v=w[j],cx=k.D[E.bank(k,x)[v]],cy=k.D[E.bank(k,y)[v]];
  if((map.has(cx)&&map.get(cx)!==cy)||(rev.has(cy)&&rev.get(cy)!==cx)){first=j;break;}
  map.set(cx,cy);rev.set(cy,cx);x=E.next(k,x,v,k.D.indexOf(cx));y=E.next(k,y,v,k.D.indexOf(cy));
 }
 if(['SUM83','AFF83'].includes(id)&&first!==w.length)throw Error('covariance');
 const all=p.concat(w),cipher=E.codec(k,all).out;if(JSON.stringify(E.codec(k,cipher,true).out)!==JSON.stringify(all))throw Error('inverse');
 if(cipher.some((v,j)=>j&&v===cipher[j-1]))throw Error('double');
 if(id==='AFF83')for(let a=0;a<A;a++)for(let b=0;b<A;b++)if(E.mod(k.alpha[a]*b+k.beta[a])===a)throw Error('legality');
 if(id==='TAB83')for(let x=0;x<83;x++)if(k.T[x].includes(x)||new Set(k.T[x]).size!==A)throw Error('row');
 if(id==='SUM83')for(let delta=0;delta<83;delta++)for(let j=0;j<c.length;j++)if(E.mod(k.D.indexOf(d[j])-k.D.indexOf(c[j]))!==E.mod(b.x-a.x))throw Error('translation');
 // A supplied global output relabelling is an exact symmetry for every arm.
 const kk={...k,D:k.D.map(z=>(z+17)%83)},paired=E.codec(kk,all).out;
 if(paired.some((v,j)=>v!==(cipher[j]+17)%83))throw Error('label equivariance');
 out.push({id,plant,k,p,q,w,c,d,predicted_survival:first,roundtrip:all,cipher,global_symmetry:paired});
}
fs.writeFileSync(process.argv[2],JSON.stringify(out)+'\n');
