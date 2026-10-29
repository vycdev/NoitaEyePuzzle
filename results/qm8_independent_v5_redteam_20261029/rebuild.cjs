'use strict';
// Informed independent implementation of the fixed QM8 action, gather forward and scatter inverse.
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...x){let s=crypto.createHash('sha256').update(JSON.stringify(x)).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n)}}}
function shuffle(a,r){let b=a.slice();for(let i=b.length-1;i>0;i--){let j=r.below(i+1);[b[i],b[j]]=[b[j],b[i]]}return b}
function key(base,trial){
 const r=rng(148000000,'extra-key','Q4',trial),F=base.regionF,N=base.regionN,read=base.read;
 const q=shuffle(F.filter(p=>!read.includes(p)),r).slice(0,4),active=F.filter(p=>!q.includes(p));
 if(active.length!==37||N.length!==42||q.length!==4||q.some(x=>read.includes(x)))throw Error('regions');
 const S=ids(83),sf=shuffle(active,r),sn=shuffle(N,r);active.forEach((p,i)=>S[p]=sf[i]);N.forEach((p,i)=>S[p]=sn[i]);
 const xf=shuffle(active,r),xn=shuffle(N,r);for(let i=0;i<active.length;i++)if(r.below(1000000000)<15673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
 const m=rng(156000000,'QM-mixing',trial),mixes=read.map(()=>[active,N].map(region=>ids(8).map(()=>{let x=m.below(region.length),y=m.below(region.length-1);if(y>=x)y++;return [region[x],region[y]]})));
 const actions=read.map((p,a)=>{let z=S.slice();for(const pairs of mixes[a])for(const [x,y] of pairs)[z[x],z[y]]=[z[y],z[x]];let j=z.indexOf(p);if(j<0||q.includes(j))throw Error('fifo insertion');z[j]=q[0];for(let i=0;i<3;i++)z[q[i]]=q[i+1];z[q[3]]=p;if(new Set(z).size!==83)throw Error('permutation');return z});
 return {id:'QM8',deck:base.deck,read,actions,S:base.S,pairs:base.pairs,F,N,quarantine:q,activeS:S,mix_count:8,mixes};
}
function control(k,trial){let pi=shuffle(ids(k.read.length),rng(156000000,'alphabet-key-shuffle',trial));return {...k,read:pi.map(i=>k.read[i]),actions:pi.map(i=>k.actions[i]),pairs:pi.map(i=>k.pairs[i]),shuffle_pi:pi,mixes:pi.map(i=>k.mixes[i])}}
function encode(k,text){let deck=k.deck.slice(),out=[];for(let a of text){let c=deck[k.read[a]];if(out.slice(-4).includes(c))throw Error('FIFO gap');out.push(c);deck=k.actions[a].map(i=>deck[i])}return out}
function decode(k,cipher){let positions=Array(83);k.deck.forEach((card,site)=>positions[card]=site);const out=[];for(let card of cipher){let a=k.read.indexOf(positions[card]);if(a<0)throw Error('decode');out.push(a);let inverse=Array(83);k.actions[a].forEach((source,destination)=>inverse[source]=destination);positions=positions.map(site=>inverse[site])}return out}
module.exports={key,control,encode,decode};
