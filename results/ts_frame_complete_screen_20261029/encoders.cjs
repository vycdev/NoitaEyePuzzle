'use strict';
// Four causal supplied-key machines. No source or target reads.
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
let namespace=178000000;
function setNamespace(n){namespace=n;}
function rng(...x){let s=crypto.createHash('sha256').update(JSON.stringify([namespace,...x])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,base,trial){
 const r=rng('extra-key',id,trial),k={id,deck:base.deck,read:base.read,actions:base.actions,S:base.S,pairs:base.pairs,F:base.regionF,N:base.regionN};
 if(id==='Q4'){
  // Four F sites outside all readers form a FIFO; 37 active F,42 N.
  k.quarantine=shuffle(k.F.filter(p=>!k.read.includes(p)),r).slice(0,4);
  const activeF=k.F.filter(p=>!k.quarantine.includes(p)),S=ids(83),sf=shuffle(activeF,r),sn=shuffle(k.N,r);
  activeF.forEach((p,i)=>S[p]=sf[i]);k.N.forEach((p,i)=>S[p]=sn[i]);
  const xf=shuffle(activeF,r),xn=shuffle(k.N,r);
  for(let i=0;i<activeF.length;i++)if(r.below(1000000000)<15673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
  k.actions=k.read.map(p=>{const U=S.slice(),j=S.indexOf(p),q=k.quarantine;U[j]=q[0];U[q[0]]=q[1];U[q[1]]=q[2];U[q[2]]=q[3];U[q[3]]=p;return U;});
  k.activeS=S;
 }
 if(id==='TS4')k.fast=k.read.map(()=>{const z=ids(83),sf=shuffle(k.F,r);k.F.forEach((p,i)=>z[p]=sf[i]);return z;});
 return k;
}
function shuffled(k,trial){
 const pi=shuffle(ids(k.read.length),rng('alphabet-key-shuffle',k.id,trial));
 const z={...k,read:pi.map(i=>k.read[i]),actions:pi.map(i=>k.actions[i]),pairs:pi.map(i=>k.pairs[i]),shuffle_pi:pi};
 if(k.fast)z.fast=pi.map(i=>k.fast[i]);return z;
}
function bankSites(k,h){
 let sites=k.read.slice();
 if(k.id==='TS4')for(const a of h)sites=sites.map(p=>k.fast[a][p]);
 return sites;
}
let frameLength=4;
function setFrameLength(h){if(![2,3,4,6].includes(h))throw Error('frame');frameLength=h;}
function codec(k,input,decode=false,trace=false){
 let deck=k.deck.slice(),history=[],pending=Array(4).fill(-1),recent=[],guards=0;const out=[],states=[];
 for(let t=0;t<input.length;t++){
  const sites=bankSites(k,history),sset=new Set(sites),banned=k.id==='HG4'?recent:recent.slice(-1);
  // Move each banned face to first nonreader not already holding a banned face.
  for(const c of banned){const p=deck.indexOf(c);if(sset.has(p)){const j=ids(83).find(j=>!sset.has(j)&&!banned.includes(deck[j]));[deck[p],deck[j]]=[deck[j],deck[p]];guards++;}}
  const a=decode?sites.findIndex(p=>deck[p]===input[t]):input[t];if(a<0||a>=k.read.length)throw Error('decode');const c=deck[sites[a]];
  if(recent.includes(c)&&k.id==='HG4')throw Error('history guard');
  if(trace)states.push({t,a,c,sites,deck:deck.slice(),pending:pending.slice(),history:history.slice()});
  out.push(decode?a:c);
  if(k.id==='D4'){
   deck=k.S.map(p=>deck[p]);const delayed=pending.shift();pending.push(a);
   if(delayed>=0)for(const [x,y] of k.pairs[delayed])[deck[x],deck[y]]=[deck[y],deck[x]];
  }else deck=k.actions[a].map(p=>deck[p]);
  history.push(a);if(history.length>frameLength)history.shift();recent.push(c);if(recent.length>4)recent.shift();
 }
 if(k.id==='Q4'&&guards)throw Error('Q4 guard must be universally inactive');return {out,guards,...(trace?{states}:{})};
}
module.exports={ids,rng,shuffle,key,shuffled,codec,bankSites,setFrameLength,setNamespace};
