'use strict';
// Step248: SG4 only. The key distribution and action order are frozen in238.
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([248000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const perms=n=>{if(!n)return [[]];return ids(n).flatMap(a=>perms(n-1).map(p=>[a,...p.map(x=>x>=a?x+1:x)]));};
function key(id,base,trial){
 if(id==='TB3')return {...base,id,H:0,pi:ids(base.read.length)};
 if(id!=='SG4')throw Error('SG4 only');
 const F=(base.regionF||base.F).slice(),N=(base.regionN||base.N).slice(),A=base.read.length,n=base.deck.length,r=rng('core8',trial),actions=[],attempts=[],pairs=[];
 for(let a=0;a<A;a++){
  if(base.tiny){actions.push(base.actions[a].slice());attempts.push(0);pairs.push([]);continue;}
  let U,T,ps,attempt=0;
  do{if(++attempt>100000)throw Error('core cap');T=ids(n);ps=[];
   for(let j=0;j<8;j++){const x=r.below(n),cross=r.below(1000000000)/1e9<.015673386,region=F.includes(x)?(cross?N:F):(cross?F:N),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}
   U=T.map(p=>base.S[p]);
  }while(base.read.some(p=>U[p]===base.read[a]));
  actions.push(U);attempts.push(attempt);pairs.push(ps);
 }
 const nonF=F.filter(x=>!base.read.includes(x)),nonN=N.filter(x=>!base.read.includes(x)),q=rng('quenched',trial),blockF=shuffle(nonF,q).slice(0,3),blockN=shuffle(nonN,q).slice(0,3);
 // Retain the238 PRNG consumption before drawing weights and offsets.
 shuffle(ids(A),q);
 return {id,trial,H:4,n,deck:base.deck.slice(),read:base.read.slice(),F,N,nonF,nonN,blockF,blockN,actions,core_pairs:pairs,core_attempts:attempts,weights:ids(4).map(()=>1+q.below(5)),offsetF:q.below(6),offsetN:q.below(6),pi:ids(A)};
}
function engine(k){
 const A=k.read.length,n=k.deck.length,cache=new Map();
 function action(h,a){
  if(k.id==='TB3')return k.actions[a];
  if(k.id!=='SG4')throw Error('SG4 only');
  const tag=h.join(',');let V=cache.get(tag);
  if(!V){V=ids(n);const z=h.reduce((s,a,i)=>s+k.weights[i]*a,0)%6;
   for(const [block,offset] of [[k.blockF,k.offsetF],[k.blockN,k.offsetN]]){const pp=perms(block.length),p=pp[(z+offset)%pp.length];block.forEach((x,i)=>V[x]=block[p[i]]);}
   cache.set(tag,V);
  }return V.map(p=>k.actions[a][p]);
 }
 function codec(input,decode=false,trace=false,start=null){
  let deck=start?start.deck.slice():k.deck.slice(),h=start?start.h.slice():Array(k.H).fill(A);const out=[],states=[];
  for(let t=0;t<input.length;t++){
   const a=decode?k.read.findIndex(p=>deck[p]===input[t]):input[t];if(a<0||a>=A)throw Error('decode');
   const c=deck[k.read[a]],U=action(h,a);
   if(trace)states.push({deck:deck.slice(),h:h.slice(),a,physical:a,c,U:U.slice()});
   if(!decode&&t&&c===out[t-1])throw Error('double');out.push(decode?a:c);deck=U.map(p=>deck[p]);if(k.H)h=h.slice(1).concat(a);
  }return {out,states,end:{deck,h}};
 }
 return {codec,action,alias:()=>ids(A),effort:()=>({context_tables:cache.size,core_attempts:(k.core_attempts||[]).reduce((a,b)=>a+b,0)})};
}
function tinyKey(id){return key(id,{tiny:true,deck:[2,4,0,1,3],read:[0,2],regionF:[0,1,2],regionN:[3,4],actions:[[1,0,3,2,4],[1,0,3,2,4]]},248001000);}
module.exports={ids,rng,shuffle,key,engine,tinyKey,perms};
