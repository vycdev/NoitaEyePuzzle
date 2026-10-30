'use strict';
// Independent construction from disclosed 339/271 definitions, step 378.
const crypto=require('crypto');
const seq=n=>[...Array(n).keys()];
function random(seed){let s=seed>>>0;return n=>{s=(s+0x6d2b79f5)>>>0;let t=Math.imul(s^(s>>>15),s|1);t^=t+Math.imul(t^(t>>>7),t|61);return Math.floor(((t^(t>>>14))>>>0)/4294967296*n)};}
function tag(...a){return random(crypto.createHash('sha256').update(JSON.stringify(a)).digest().readUInt32LE(0));}
function perm(a,r){let b=Array.from(a);for(let i=b.length-1;i>0;--i){let j=r(i+1),v=b[i];b[i]=b[j];b[j]=v;}return b;}
function factory(trial,A){
 const all=seq(83), read=perm(all,random(202610290543+400000000+trial*109)).slice(0,A);
 const r=tag(109000000,'key',16,3,trial), have=new Set(read);
 const f=read.concat(perm(all.filter(x=>!have.has(x)),r).slice(0,41-A)), F=new Set(f), n=all.filter(x=>!F.has(x));
 const fav=perm(all,r).slice(0,41), vf=new Set(fav),deck=Array(83);
 perm(f,r).forEach((p,i)=>deck[p]=fav[i]);perm(n,r).forEach((p,i)=>deck[p]=all.filter(x=>!vf.has(x))[i]);
 let shuffle=Array(83);let ff=perm(f,r),nn=perm(n,r);f.forEach((p,i)=>shuffle[p]=ff[i]);n.forEach((p,i)=>shuffle[p]=nn[i]);
 ff=perm(f,r);nn=perm(n,r);for(let i=0;i<41;i++)if(r(1000000000)<.015673386*1000000000){let x=ff[i],y=nn[i];[shuffle[x],shuffle[y]]=[shuffle[y],shuffle[x]];}
 function actions(r,count,truncate){let out=[],attempts=[],recipes=[],trials=[];for(let a=0;a<A;a++){let swaps,T,tries=0,allTrials=[];do{tries++;T=seq(83);swaps=[];for(let j=0;j<count;j++){let x=r(83),cross=r(1000000000)<.015673386*1000000000,group=F.has(x)?(cross?n:f):(cross?f:n),opts=group.filter(y=>y!==x),y=opts[r(opts.length)];swaps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}allTrials.push(swaps);}while(read.some(p=>shuffle[T[p]]===read[a]));trials.push(allTrials);attempts.push(tries);recipes.push(swaps);T=seq(83);for(const [x,y] of swaps.slice(0,truncate))[T[x],T[y]]=[T[y],T[x]];out.push(T.map(p=>shuffle[p]));}return {out,attempts,recipes,trials};}
 const wrong=actions(r,16,8),core=actions(tag(271000000,'core8',trial),8,8);
 return {read,deck,shuffle,f,n,wrong,core};
}
function gather(k,word,w,decode=false){let d=k.deck.slice(),h=Array(w-1).fill(0),last=-1,spare=seq(83).find(x=>!k.read.includes(x)),out=[],states=[],guards=0;for(let v of word){let z=d.slice(),p=z.indexOf(last);if(k.read.includes(p)){[z[p],z[spare]]=[z[spare],z[p]];guards++;}let a=decode?((w===1?k.read.findIndex(p=>z[p]===v):((h.reduce((x,y)=>x+y,0)-k.read.findIndex(p=>z[p]===v))%k.read.length+k.read.length)%k.read.length)):v;if(a<0)throw Error('invalid face');let q=w===1?a:((h.reduce((x,y)=>x+y,0)-a)%k.read.length+k.read.length)%k.read.length;let c=z[k.read[q]];out.push(decode?a:c);if(c===last)throw Error('double');states.push(d.join(','));d=k.act[a].map(i=>d[i]);last=c;if(w>1){h.shift();h.push(a);}}return {out,states,guards};}
function inverse(k,word,w){let at=Array(83);k.deck.forEach((v,p)=>at[v]=p);let h=Array(w-1).fill(0),last=-1,spare=seq(83).find(x=>!k.read.includes(x)),out=[],states=[],guards=0;for(let a of word){let deck=Array(83);at.forEach((p,v)=>deck[p]=v);states.push(deck.join(','));let q=w===1?a:((h.reduce((x,y)=>x+y,0)-a)%k.read.length+k.read.length)%k.read.length,site=k.read[q],p=last<0?-1:at[last],face;if(k.read.includes(p)){guards++;face=deck[site===p?spare:site===spare?p:site];}else face=deck[site];if(face===last)throw Error('double inverse');out.push(face);let rev=Array(83);k.act[a].forEach((v,p)=>rev[v]=p);at=at.map(p=>rev[p]);last=face;if(w>1){h.shift();h.push(a);}}return {out,states,guards};}
module.exports={random,tag,perm,factory,gather,inverse};
