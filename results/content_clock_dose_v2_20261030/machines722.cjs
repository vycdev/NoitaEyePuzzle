'use strict';
// Non-deck, content-clocked frame sums; static secret output naming only.
const ids=n=>Array.from({length:n},(_,i)=>i);
function key(id,n=83,A=30,trial=0,deck=ids(n)){
 if(!/^(UP|DOWN)_SUM(24|2|3|4|6|8|12)$/.test(id))throw Error('arm');
 const requested=Number(id.split('SUM')[1]),m=Math.min(requested,n-2*A+1);
 if(m<2)throw Error('insufficient safe gap');
 return {id,n,A,trial,deck:deck.slice(),kind:'CONTENT_BATCH',direction:id.startsWith('UP')?'UP':'DOWN',m,c:A,q0:0,h0:0,z0:0};
}
function close(k,h,a){return k.direction==='UP'?a>=h:a<=h;}
function step(k,s,a){const z=(s.z+a)%k.m,fire=close(k,s.h,a);return {q:(s.q+k.c+(fire?z:0))%k.n,h:a,z:fire?0:z};}
function codec(k,input,decode=false,start=null){
 let s=start?{...start}:{q:k.q0,h:k.h0,z:k.z0};const out=[],trace=[];
 for(const v of input){const bank=ids(k.A).map(a=>k.deck[(s.q+s.h+a)%k.n]),a=decode?bank.indexOf(v):v;
  if(a<0||a>=k.A)throw Error('token');out.push(decode?a:bank[a]);s=step(k,s,a);trace.push({...s});}
 return {out,state:s,trace};
}
module.exports={ids,key,close,step,codec};
