'use strict';
// All four study arms have a fixed read bank. No face/history-dependent reader.
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i),inv=p=>{let q=[];p.forEach((x,i)=>q[x]=i);return q;};
const compose=(p,q)=>q.map(x=>p[x]); // pull: (D p) q = D compose(p,q)
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([386000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){let a=xs.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function pull(n,pairs){let p=ids(n);for(let [x,y] of pairs)[p[x],p[y]]=[p[y],p[x]];return p;}
function key(id,core,trial){
 if(!['K0','LF4','AS8','LC8','EQ8','CW8'].includes(id))throw Error('arm');
 return {...core,id,trial,H:id==='K0'?0:id==='LF4'?3:8,tapes:core.core_pairs,added_secret_bits:0};
}
// This is a positional ACTION completion, never a reader exclusion. It depends
// on the decoded current semantic letter and raw permutation, not any face.
function eject(k,u,a){
 let v=u.slice(),r=k.read[a],origins=new Set(k.read.map(p=>v[p]));
 if(origins.has(r)){const z=ids(v.length).find(p=>!origins.has(p));v=v.map(p=>p===r?z:p===z?r:p);}
 if(k.read.some(p=>v[p]===r))throw Error('ejection completion');return v;
}
const derived=new WeakMap();
function action(k,h,a){
 if(['K0','LF4'].includes(k.id))return k.actions[a];
 const N=k.deck.length,A=k.read.length;let data=derived.get(k);if(!data){data={T:k.tapes.map(ps=>pull(N,ps)),cache:new Map()};derived.set(k,data);}
 const tag=h.join(',')+':'+a;if(data.cache.has(tag))return data.cache.get(tag);const T=data.T;let u;
 if(k.id==='AS8')u=k.actions[(a+h.reduce((s,b)=>s+b,0))%A];
 if(k.id==='EQ8'){
  // Equality-pattern quotient: distance to the newest token's prior occurrence;
  // no occurrence contributes zero. Numeric names never enter this quotient.
  let d=0;if(h.length)for(let j=h.length-2;j>=0;j--)if(h[j]===h[h.length-1]){d=h.length-1-j;break;}
  u=k.actions[(a+d)%A];
 }
 if(k.id==='LC8'){
  const b=h.length===8?h[0]:null,G=b===null?ids(N):T[b];
  u=compose(compose(inv(G),k.actions[a]),G);
 }
 if(k.id==='CW8'){
  let X=ids(N),Y=ids(N),p=Array(8-h.length).fill(null).concat(h);
  for(const b of p.slice(0,4))if(b!==null)X=compose(X,T[b]);
  for(const b of p.slice(4))if(b!==null)Y=compose(Y,T[b]);
  const comm=compose(compose(compose(inv(X),inv(Y)),X),Y);
  u=compose(k.actions[a],comm);
 }
 const out=eject(k,u,a);data.cache.set(tag,out);return out;
}
function initial(k){return {D:k.deck.slice(),h:[],last:-1};}
function tick(k,s,v,decode=false){
 let sites=k.read.slice(),D=s.D,guard=0;
 if(k.id==='LF4'){
  const A=k.read.length,g=s.h.reduce((x,a)=>x+a,0);sites=ids(A).map(a=>k.read[(g-a+A*9)%A]);
  const at=D.indexOf(s.last);if(sites.includes(at)){D=D.slice();const e=ids(D.length).find(p=>!k.read.includes(p));[D[e],D[at]]=[D[at],D[e]];guard=1;}
 }
 const a=decode?sites.findIndex(p=>D[p]===v):v;
 if(a<0||a>=sites.length)throw Error('decode');const c=D[sites[a]];
 if(c===s.last)throw Error('double');
 const U=action(k,s.h,a);
 return {value:decode?a:c,guard,state:{D:U.map(p=>s.D[p]),h:k.H?s.h.concat(a).slice(-k.H):[],last:c}};
}
function codec(k,seq,decode=false,start=null){let s=start||initial(k),out=[],guards=0;for(let v of seq){let z=tick(k,s,v,decode);out.push(z.value);guards+=z.guard;s=z.state;}return {out,guards,state:s};}
module.exports={ids,inv,compose,rng,shuffle,pull,key,eject,action,initial,tick,codec};
