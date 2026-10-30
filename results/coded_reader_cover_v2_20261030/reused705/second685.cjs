'use strict';
// Independent encoder: scatter inverse positions instead of pulling faces.
function inv(p){let q=Array(p.length);p.forEach((x,i)=>q[x]=i);return q;}
function codec(k,w,decode=false,start=null){
 let pos=inv(start?.D||k.deck),h=start?.h??0,q=start?.q??0,out=[];
 if(k.kind==='EDGE')pos=pos.map(x=>(x-q+k.n)%k.n);
 const back=(k.actions||[]).map(inv);
 for(const x of w){const a=decode?pos[x]:x;if(a<0||a>=k.A)throw Error('decode');out.push(decode?a:pos.indexOf(a));
  if(k.kind==='EDGE'){const f=k.id==='EDGE_FOLD'&&k.A>=4?(2*h)%(2*k.A-7):h;pos=pos.map(y=>(y-a-f-1+3*k.n)%k.n);h=a;}
  else pos=pos.map(y=>back[a][y]);
 }return out;
}module.exports={codec,inv};
