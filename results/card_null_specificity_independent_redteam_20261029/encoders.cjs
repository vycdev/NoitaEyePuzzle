'use strict';
const OLD=require('../marathon18_late_resync_20261029/encoders.cjs'),SP=require('../sparse_delay_chart_20261029/encoders.cjs'),crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([304000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function key(id,b,trial){
 if(id==='TB3'||id==='K0')return SP.key(id,b,trial);
 const core=OLD.key('RA12',b,trial),H=/^LF[2-6]$/.test(id)?+id.slice(2)-1:3,k={...core,id,trial,H,coeff:Array(H).fill(1)};
 if(id==='LF4A')k.coeff=[1,1,-1];if(id==='LF4B')k.coeff=[1,-1,1];
 if(id==='LF4TC16')k.actions=b.actions;
 if(id==='LF4TC1')k.actions=core.core_pairs.map(ps=>{let T=ids(83);const[x,y]=ps[0];[T[x],T[y]]=[T[y],T[x]];return T.map(p=>b.S[p]);});
 return k;
}
function engine(k){
 const A=k.read.length,N=k.deck.length,spare=ids(N).find(p=>!k.read.includes(p)),latin=k.id.startsWith('LF');
 function codec(seq,decode=false,keep=false){let D=k.deck.slice(),h=Array(k.H||0).fill(0),last=-1,guards=0;const out=[],states=[];
  for(const v of seq){let Q=ids(N);if(latin){const g=h.reduce((s,a,j)=>s+k.coeff[j]*a,0);for(let a=0;a<A;a++)Q[k.read[a]]=k.read[((g-a)%A+A)%A];}
   const P=Q.map(p=>D[p]),p=P.indexOf(last);if(k.read.includes(p)){[P[p],P[spare]]=[P[spare],P[p]];guards++;}
   const a=decode?k.read.findIndex(p=>P[p]===v):v;if(a<0||a>=A)throw Error('decode');const c=P[k.read[a]];if(c===last)throw Error('double');out.push(decode?a:c);last=c;
   D=k.actions[a].map(p=>D[p]);if(latin)h=h.slice(1).concat(a);if(keep)states.push({D:D.slice(),h:h.slice(),last});
  }return {out,guards,states};
 }return {codec};
}
module.exports={key,engine,rng};
