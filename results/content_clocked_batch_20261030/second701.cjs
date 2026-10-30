'use strict';
// Separately written physical moving chart, no first-encoder calls.
function codec(k,input,decode=false,start=null){
 let at=Array(k.n);k.deck.forEach((face,p)=>at[face]=(p-(start?.q??k.q0)+k.n)%k.n);
 let last=start?.h??k.h0,pending=start?.z??k.z0,out=[];
 for(const v of input){let a=decode?(at[v]-last+k.n)%k.n:v;if(a<0||a>=k.A)throw Error('inverse token');
  out.push(decode?a:at.indexOf((last+a)%k.n));pending=(pending+a)%k.m;
  const trigger=k.direction==='UP'?last<=a:last>=a;let shift=k.c;
  if(trigger){shift+=pending;pending=0;}at=at.map(x=>(x-shift+2*k.n)%k.n);last=a;
 }return out;
}
module.exports={codec};
