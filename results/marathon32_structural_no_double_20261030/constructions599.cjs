'use strict';
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([599000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function match(pool,r){const q=shuffle(pool,r),out=[];for(let j=0;j+1<q.length;j+=2)out.push([q[j],q[j+1]]);return out;}
function make(family,d,A,trial,N=83,deck=ids(N)){
 const m=Math.floor(N/2),F=ids(m).map(i=>2*i),B=ids(N).filter(i=>!F.includes(i)),S=ids(N).map(i=>(i+1)%N),r=rng('tape',family,trial,N,A),tapes=[];
 const shared=[match(F,r),match(B,r)];
 for(let a=0;a<A;a++){
  let ps;
  if(family==='SND')ps=[...match(F,r),...match(B,r)];
  else if(family==='BRIDGE'){
   // The unique allowed bridge endpoint is N-2 for odd N, N-1 for even N.
   // Even N has no spare bridge capacity; use the rail-maximal law there.
   if(N%2){const gate=N-2,x=F[r.below(F.length)];ps=[[x,gate],...match(F.filter(p=>p!==x),r),...match(B.filter(p=>p!==gate),r)];}
   else ps=[...match(F,r),...match(B,r)];
  }else if(family==='WEAVE'){
   // Eight disjoint base-edge switches per rail; two old edges -> a crossed pairing.
   ps=shared.flatMap(edges=>{const v=edges.map(e=>e.slice()),order=shuffle(ids(edges.length),r),n=Math.min(8,Math.floor(edges.length/2));
    for(let j=0;j<n;j++){const i=order[2*j],k=order[2*j+1],[x,y]=v[i],[z,w]=v[k];v[i]=[x,r.below(2)?z:w];v[k]=[y,v[i][1]===z?w:z];}return v;});
  }else if(family==='LIFT'){
   // A single keyed matching of rail addresses is lifted to both rails.
   const q=match(ids(m),r);ps=q.flatMap(([x,y])=>[[F[x],F[y]],[B[x],B[y]]]);
   // For odd N and odd m, pair the unmatched B address with its spare.
   const used=new Set(ps.flat());const rem=B.filter(x=>!used.has(x));if(rem.length===2)ps.push(rem);
  }else throw Error('family');
  const used=ps.flat();if(new Set(used).size!==used.length||ps.length!==Math.floor(N/2))throw Error('not maximal disjoint tape '+family+' '+N);
  const T=ids(N);for(const [x,y]of ps)[T[x],T[y]]=[T[y],T[x]];
  const U=T.map(p=>S[p]);if(F.some(x=>F.includes(U[x])))throw Error('structural no-double');tapes.push(ps);
 }
 return {id:family+'_'+d,kind:'RAIL',family,d,deck,read:ids(A).map(i=>F[i]),rail:F,S,tapes,actions:tapes.map(ps=>{const t=ids(N);for(const[x,y]of ps)[t[x],t[y]]=[t[y],t[x]];return t.map(p=>S[p]);}),guard:false,spare:N-1,output_class_F:F.map(x=>deck[x])};
}
module.exports={ids,rng,shuffle,match,make};
