'use strict';
// Fixed-reader immediate right actions and two non-deck edge accumulators.
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i),mod=(x,n)=>(x%n+n)%n;
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([685000000,...tags])).digest().readUInt32LE(0);return{below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let j=a.length-1;j>0;j--){const i=r.below(j+1);[a[j],a[i]]=[a[i],a[j]];}return a;}
function key(id,n=83,A=30,trial=0,deck=ids(n)){
 const k={id,n,A,trial,deck:deck.slice(),read:ids(A),kind:id.startsWith('EDGE_')?'EDGE':'DECK',q0:0,h0:0,guard:false};
 if(id.startsWith('PORTAL')){
  const m=n===83?(id==='PORTAL39'?39:41):Math.floor((n-1)/2),S=ids(n),cycle=[m-1,m,2*m-1,...ids(n-2*m).map(x=>x+2*m)];
  for(let j=0;j<cycle.length;j++)S[cycle[j]]=cycle[(j+1)%cycle.length];
  k.m=m;k.S=S;k.actions=ids(A).map(a=>ids(n).map(x=>S[x<2*m?Math.floor(x/m)*m+(x%m+a+1)%m:x]));
 }else if(id==='LATIN_SAFE'){
  const r=rng('latin-safe',n,A,trial),allowed=ids(n).map(x=>shuffle(ids(n).filter(y=>!ids(A).some(a=>y===a&&ids(A).some(b=>(b+a)%n===x))),r)),at=Array(n).fill(-1);
  function augment(x,seen){for(const y of allowed[x])if(!seen[y]){seen[y]=true;if(at[y]<0||augment(at[y],seen)){at[y]=x;return true;}}return false;}
  for(const x of shuffle(ids(n),r))if(!augment(x,Array(n).fill(false)))throw Error('Latin safe matching does not exist');
  const S=ids(n);at.forEach((x,y)=>S[x]=y);k.S=S;k.actions=ids(A).map(a=>ids(n).map(x=>S[(x+a)%n]));
 }else if(!id.startsWith('EDGE_'))throw Error('arm '+id);
 if(k.actions)for(let a=0;a<A;a++)for(let b=0;b<A;b++)if(k.actions[a][b]===a)throw Error('unsafe adjacency '+id);
 return k;
}
function fold(k,h){return k.id==='EDGE_FOLD'&&k.A>=4?(2*h)%(2*k.A-7):h;}
function codec(k,input,decode=false,start=null){
 let D=start?.D?.slice()||k.deck.slice(),q=start?.q??k.q0,h=start?.h??k.h0,out=[];
 for(const v of input){
  const bank=ids(k.A).map(a=>k.kind==='EDGE'?k.deck[(q+a)%k.n]:D[a]);
  const a=decode?bank.indexOf(v):v;if(a<0||a>=k.A)throw Error('decode '+k.id);
  out.push(decode?a:bank[a]);
  if(k.kind==='EDGE'){q=(q+a+fold(k,h)+1)%k.n;h=a;}else D=k.actions[a].map(x=>D[x]);
 }return {out,state:{D,q,h}};
}
module.exports={ids,mod,rng,shuffle,key,codec,fold};
