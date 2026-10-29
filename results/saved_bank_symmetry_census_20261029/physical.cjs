'use strict';
// Separate decoder and encoder: reconstruct each bank independently of trace records.
module.exports=function physical(k,values,decode){
 let phase=k.h,token=0,last=0,penultimate=0,previous=null,queue=[-1,-1,-1],out=[];
 const mod=x=>(x%83+83)%83, priority=[];if(k.P)for(let i=0;i<83;i++)priority[k.P[i]]=i;
 for(const v of values){let coords=[];for(let i=0;i<83;i++)coords.push(i);
  if(k.id==='S01'){
   let blocked=new Set();for(const q of queue)if(q>=0){blocked.add(q);blocked.add((q+1)%8);blocked.add((q+7)%8);}
   coords.sort((a,b)=>(+blocked.has(a%8))-(+blocked.has(b%8))||priority[a]-priority[b]);
  }else if(k.id==='S02') coords=coords.map(i=>mod(i+token));
  else if(k.id==='CH8')coords=k.order.map(x=>k.charts[last][x]);
  else if(k.id==='CH9')coords=k.order.slice();
  let shift=phase+(k.id==='CH9'?7*last+11*penultimate:0);let bank=[];for(const c of coords){const face=k.L[mod(c+shift)];if(face!==previous&&bank.length<k.A)bank.push(face);}
  let a=decode?bank.indexOf(v):v;if(a<0||a>=k.A)throw Error('physical illegal bank');let y=bank[a];out.push(decode?a:y);
  if(k.id==='S01'){let blocked=new Set();for(const q of queue)if(q>=0){blocked.add(q);blocked.add((q+1)%8);blocked.add((q+7)%8);}let r=a%8;queue.shift();queue.push(blocked.has(r)?-1:r);}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-1:1)*(a+1));
  phase=mod(phase+(k.step||k.weights)[a]);penultimate=last;last=a;previous=y;
 }return out;
};
