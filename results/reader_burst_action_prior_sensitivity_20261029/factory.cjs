'use strict';
// Paired action factories, independently expressed from the published laws.
const crypto=require('crypto');
const range=n=>Array.from({length:n},(_,i)=>i);
function random(seed){let state=seed>>>0;return n=>{state=(state+0x6d2b79f5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return Math.floor(((t^(t>>>14))>>>0)/4294967296*n);};}
function stream(...tags){return random(crypto.createHash('sha256').update(JSON.stringify(tags)).digest().readUInt32LE());}
function permute(input,r){let a=input.slice();for(let i=a.length-1;i>0;i--){const j=r(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function factory(trial,A){
 const all=range(83),read=permute(all,random(202610290543+400000000+109*trial)).slice(0,A);
 const r=stream(109000000,'key',16,3,trial);
 const F=read.concat(permute(all.filter(x=>!read.includes(x)),r).slice(0,41-A)), fs=new Set(F), N=all.filter(x=>!fs.has(x));
 const fav=permute(all,r).slice(0,41),favset=new Set(fav),deck=[];
 permute(F,r).forEach((p,i)=>deck[p]=fav[i]);permute(N,r).forEach((p,i)=>deck[p]=all.filter(x=>!favset.has(x))[i]);
 const S=all.slice(),sf=permute(F,r),sn=permute(N,r);F.forEach((p,i)=>S[p]=sf[i]);N.forEach((p,i)=>S[p]=sn[i]);
 const xf=permute(F,r),xn=permute(N,r);for(let i=0;i<41;i++)if(r(1e9)/1e9<.015673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
 function recipe(r, count){const T=all.slice(),pairs=[];for(let j=0;j<count;j++){const x=r(83),cross=r(1e9)/1e9<.015673386,region=fs.has(x)?(cross?N:F):(cross?F:N),ys=region.filter(y=>y!==x),y=ys[r(ys.length)];pairs.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}return {T,pairs};}
 function build(r,count,truncated){const actions=[],provenance=[];for(let a=0;a<A;a++){let item,attempts=0;do{if(++attempts>100000)throw Error('rejection cap');item=recipe(r,count);}while(read.some(p=>S[item.T[p]]===read[a]));const T=all.slice();for(const [x,y] of item.pairs.slice(0,truncated))[T[x],T[y]]=[T[y],T[x]];actions.push(T.map(p=>S[p]));provenance.push({attempts,pairs:item.pairs});}return {read,deck,actions,provenance};}
 return {wrong:build(r,16,8),core:build(stream(271000000,'core8',trial),8,8),S,F,N};
}
module.exports={factory};
