'use strict';
// TC109 factory law reproduced from its definition; independent guarded codec.
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);}};}
function tagged(...x){return rng(crypto.createHash('sha256').update(JSON.stringify(x)).digest().readUInt32LE());}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(trial,A){
 const base=rng(202610290543+400000000+trial*109), read=shuffle(ids(83),base).slice(0,A);
 const r=tagged(109000000,'key',16,3,trial), regionF=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A));
 const fset=new Set(regionF),regionN=ids(83).filter(x=>!fset.has(x)),favorites=shuffle(ids(83),r).slice(0,41),favs=new Set(favorites), deck=[];
 shuffle(regionF,r).forEach((p,i)=>deck[p]=favorites[i]);shuffle(regionN,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!favs.has(x))[i]);
 const S=ids(83), sf=shuffle(regionF,r),sn=shuffle(regionN,r);regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);
 const xf=shuffle(regionF,r),xn=shuffle(regionN,r);for(let i=0;i<41;i++)if(r.below(1e9)/1e9<.015673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
 const actions=[];for(let a=0;a<A;a++){let T, pairs;do{T=ids(83);pairs=[];for(let j=0;j<16;j++){let x=r.below(83),cross=r.below(1e9)/1e9<.015673386,region=fset.has(x)?(cross?regionN:regionF):(cross?regionF:regionN),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];pairs.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}}while(read.some(p=>S[T[p]]===read[a]));
 T=ids(83);for(const [x,y] of pairs.slice(0,8))[T[x],T[y]]=[T[y],T[x]];actions.push(T.map(p=>S[p]));}
 // Post-seal correction: distinct step271 core8 RNG and rejection law.
 const core=tagged(271000000,'core8',trial), fixed=[];
 for(let a=0;a<A;a++){let U;do{let T=ids(83);for(let j=0;j<8;j++){let x=core.below(83),cross=core.below(1e9)/1e9<.015673386,region=fset.has(x)?(cross?regionN:regionF):(cross?regionF:regionN),ys=region.filter(y=>y!==x),y=ys[core.below(ys.length)];[T[x],T[y]]=[T[y],T[x]];} U=T.map(p=>S[p]);}while(read.some(p=>U[p]===read[a]));fixed.push(U);}
 return {read,deck,actions:fixed};
}
function run(k,word,w,decode=false){let d=k.deck.slice(), hist=Array(Math.max(0,w-1)).fill(0),last=-1,out=[];const A=k.read.length, spare=ids(83).find(i=>!k.read.includes(i));
 for(const v of word){let guarded=d.slice(), pos=guarded.indexOf(last);if(pos>=0 && k.read.includes(pos))[guarded[pos],guarded[spare]]=[guarded[spare],guarded[pos]];
 let a;if(decode){let q=k.read.findIndex(p=>guarded[p]===v);if(q<0)throw Error('decode missing face');a=w===1?q:((hist.reduce((x,y)=>x+y,0)-q)%A+A)%A;}else a=v;
 const q=w===1?a:((hist.reduce((x,y)=>x+y,0)-a)%A+A)%A,c=guarded[k.read[q]];out.push(decode?a:c);
 const old=d;d=k.actions[a].map(p=>old[p]);last=c;if(w>1){hist.shift();hist.push(a);}
 }return out;}
module.exports={key,run,rng,tagged,shuffle};
