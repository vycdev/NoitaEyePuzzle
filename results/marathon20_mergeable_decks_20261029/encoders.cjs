'use strict';
const crypto=require('crypto'),OLD=require('../marathon18_late_resync_20261029/encoders.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),clone=x=>JSON.parse(JSON.stringify(x));
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([317000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function derive(k){
 const N=k.deck.length,A=k.read.length;
 k.rank=ids(N).map(v=>k.deck.indexOf(v));k.window=k.read.concat(ids(N).filter(x=>!k.read.includes(x))).slice(0,Math.min(4,N));
 k.H=k.id.endsWith('L')||!['CG8','IS8'].includes(k.id)?3:0;
 k.spare=ids(N).find(p=>!k.read.includes(p));
 return k;
}
function key(id,b,trial){
 if(id==='K0'||id==='LF4')return require('../lf_family_joint_card_20261029/encoders.cjs').key(id,b,trial);
 const k=derive({...OLD.key('RA12',b,trial),id,trial});
 if(id.startsWith('CG8'))k.actions=k.actions.map((u,a)=>a%4===3?u:k.S.slice());
 if(id.startsWith('IS8')){
  const island=k.regionF.slice(0,12),rest=ids(83).filter(p=>!island.includes(p)),S=ids(83);
  for(const pool of [island,rest])pool.forEach((p,i)=>S[p]=pool[(i+1)%pool.length]);
  k.actions=k.core_pairs.map(ps=>{const T=ids(83);for(const[x,y] of ps){const p=island[x%12],q=island[y%12];[T[p],T[q]]=[T[q],T[p]];}return T.map(p=>S[p]);});k.island=island;k.S=S;
 }
 return k;
}
function toyKey(id,N,A){
 const S=ids(N);for(let a=0;a<A;a++)[S[a],S[a+A]]=[S[a+A],S[a]];
 const actions=ids(A).map(a=>{const p=S.slice();if(a%4===3){[p[0],p[A]]=[p[A],p[0]];}return p;});
 const k=derive({id,trial:317010000+N*10+A,deck:ids(N),read:ids(A),S,actions});
 if(!id.startsWith('CG8'))k.actions=ids(A).map(a=>{const p=ids(N),s=a%Math.min(3,N-1),t=(s+1)%3;[p[s],p[t]]=[p[t],p[s]];return p;});
 // The island has three positions in tiny models; its complement persists unchanged.
 if(id.startsWith('IS8'))k.island=[0,1,2];
 return k;
}
function initial(k){return {D:k.deck.slice(),B:ids(k.deck.length),h:Array(k.H||0).fill(0),last:-1};}
function bank(k,x){
 const A=k.read.length,P=k.id==='DD4'?x.B.map(p=>x.D[p]):x.D.slice();
 if(k.H){const z=x.h.reduce((s,a)=>s+a,0),Q=P.slice();for(let a=0;a<A;a++)Q[k.read[a]]=P[k.read[((z-a)%A+A)%A]];for(let i=0;i<P.length;i++)P[i]=Q[i];}
 const p=P.indexOf(x.last);if(k.read.includes(p))[P[p],P[k.spare]]=[P[k.spare],P[p]];
 return P;
}
function canon(k,D,mode){
 const w=k.window.slice(0,mode==='SC3'?3:4),v=w.map(p=>D[p]),rank=x=>k.rank[x];let q=v.slice();
 if(mode==='SC3')q.sort((a,b)=>rank(a)-rank(b));
 if(mode==='BP4')q=v.filter(x=>rank(x)%2===0).concat(v.filter(x=>rank(x)%2));
 if(mode==='OR4'){const j=v.reduce((b,x,i)=>rank(x)<rank(v[b])?i:b,0);q=v.slice(j).concat(v.slice(0,j));}
 if(mode==='PX4'){for(let i=0;i+1<q.length;i+=2)if(rank(q[i])>rank(q[i+1]))[q[i],q[i+1]]=[q[i+1],q[i]];}
 if(mode==='DH4'){
  const options=[];for(const z of [v,v.slice().reverse()])for(let i=0;i<z.length;i++)options.push(z.slice(i).concat(z.slice(0,i)));
  options.sort((a,b)=>{for(let i=0;i<a.length;i++)if(rank(a[i])!==rank(b[i]))return rank(a[i])-rank(b[i]);return 0;});q=options[0];
 }
 if(mode==='CD4'){q=v.filter(x=>rank(x)%2===0).reverse().concat(v.filter(x=>rank(x)%2));}
 const out=D.slice();w.forEach((p,i)=>out[p]=q[i]);return out;
}
function step(k,x,a){
 const P=bank(k,x),c=P[k.read[a]];if(c===x.last)throw Error('double');let D=k.actions[a].map(p=>x.D[p]),B=x.B.slice();
 if(k.id==='SC3'&&a===0)D=canon(k,D,'SC3');
 if(k.id==='BP4'&&a%2===0)D=canon(k,D,'BP4');
 if(k.id==='OR4'&&a===0)D=canon(k,D,'OR4');
 if(k.id==='PX4'&&a%2===1)D=canon(k,D,'PX4');
 if(k.id==='DH4'&&a===0)D=canon(k,D,'DH4');
 if(k.id==='RK0'&&a===0)D=k.deck.slice();
 if(k.id==='CD4'&&k.rank[c]%2===0)D=canon(k,D,'CD4');
 if(k.id==='DD4'){
  B=k.actions[a].map(p=>x.B[p]);if(a===0)B=canon(k,B,'BP4');
 }
 return {x:{D,B,h:k.H?x.h.slice(1).concat(a):[],last:c},c,guard:P[k.read[a]]!==raw(k,x,a)};
}
function raw(k,x,a){const p=k.read[k.H?((x.h.reduce((s,a)=>s+a,0)-a)%k.read.length+k.read.length)%k.read.length:a];return k.id==='DD4'?x.D[x.B[p]]:x.D[p];}
function engine(k){
 if(k.id==='K0'||k.id==='LF4')return require('../lf_family_joint_card_20261029/encoders.cjs').engine(k);
 function codec(seq,decode=false,keep=false){let x=initial(k),out=[],guards=0,states=[];
  for(const v of seq){const P=bank(k,x),a=decode?k.read.findIndex(p=>P[p]===v):v;if(a<0||a>=k.read.length)throw Error('decode');const z=step(k,x,a);out.push(decode?a:z.c);guards+=z.guard;x=z.x;if(keep)states.push(clone(x));}
  return {out,guards,states};
 }return {codec};
}
module.exports={key,toyKey,initial,bank,step,engine,rng,canon};
