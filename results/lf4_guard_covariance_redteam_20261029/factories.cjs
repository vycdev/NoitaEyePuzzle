'use strict';
// Definition-only excerpts from pinned completed factories. No inherited engine/counter/source invoked.
const crypto=require('crypto');
const assert=(x,s='assert')=>{if(!x)throw Error(s);}; const eq=(a,b)=>assert(JSON.stringify(a)===JSON.stringify(b));
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const ids=n=>Array.from({length:n},(_,i)=>i);
const sample=(a,n,r)=>shuffle(a,r).slice(0,n);
function cyclebase(n,r){let read=sample(ids(83),n,r),out=shuffle(ids(83).filter(x=>!read.includes(x)),r),rr=shuffle(read,r),gaps=sample(ids(out.length),n,r),insert=new Map(gaps.map((x,i)=>[x,rr[i]])),cy=[];out.forEach((x,i)=>{cy.push(x);if(insert.has(i))cy.push(insert.get(i));});let S=[];cy.forEach((x,i)=>S[x]=cy[(i+1)%83]);return {family:'shared_class',read,deck:shuffle(ids(83),r),classes:new Array(n).fill(0),shuffles:[S]};}
function familyKey(f,n,r,c){
 if(!f.startsWith('generic_')&&!f.startsWith('cycle83_'))return R.key(f,n,r,c);
 const [mode,kind,active]=f.split('_'),base=mode==='generic'?R.key('shared_1',n,r,c):cyclebase(n,r),S=base.shuffles[0],Q=ids(83).map(p=>S.indexOf(p));
 if(kind==='anchor'){
  const outside=ids(83).filter(p=>!base.read.includes(p));
  const target=f.endsWith('_site')?base.read.map(p=>sample(outside.filter(x=>x!==Q[p]),1,r)[0]):ids(83).map(()=>sample(outside.filter(x=>!base.read.map(p=>Q[p]).includes(x)),1,r)[0]);
  return {family:'anchor',variant:f.endsWith('_site')?'site':'card',declared_family:f,deck:base.deck,read:base.read,S,Q,target};
 }
 let actions=[],enabled=[],perturbations=[];
 for(let a=0;a<n;a++){let on=r.below(100)<+active,T,desc,attempt=0;do{assert(++attempt<10000);T=ids(83);desc=[];
  if(on&&kind.startsWith('swap')){const p=sample(ids(83),2*+kind.slice(4),r);for(let j=0;j<p.length;j+=2){[T[p[j]],T[p[j+1]]]=[T[p[j+1]],T[p[j]]];desc.push(p.slice(j,j+2));}}
  else if(on&&kind.startsWith('cycle')){let p=sample(ids(83),+kind.slice(5),r);p.forEach((x,j)=>T[x]=p[(j+1)%p.length]);desc=p;}
  else if(on&&kind==='cut'){let q=1+r.below(82);T=T.map(p=>(p+q)%83);desc=q;}
 }while(base.read.some(p=>S[T[p]]===base.read[a]));actions.push(T.map(p=>S[p]));enabled.push(on);perturbations.push(desc);}
 return {family:'near_class',declared_family:f,deck:base.deck,read:base.read,S,actions,enabled,perturbations};
}

const R={A:{rng},ids,shuffle,sample,assert,eq,key:()=>{throw Error('unneeded key branch')}}; const F={key:familyKey};
function dialKey(m,A,trial){
 if(m==='cycle3'||m==='full')return P.makeKey(B.cells[m==='cycle3'?3:4],A,trial+3000000);
 const r=R.A.rng(202610290543+400000000+trial*109),base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),actions=[],attempts=[];
 for(let a=0;a<A;a++){
  let T,n=0;do{
   R.assert(++n<=10000,'letter product rejection cap');T=R.ids(83);
   for(let j=0;j<m;j++){const x=r.below(83);let y=r.below(82);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];}
  }while(base.read.some(p=>base.S[T[p]]===base.read[a]));
  const U=T.map(p=>base.S[p]);R.eq(U.slice().sort((a,b)=>a-b),R.ids(83));actions.push(U);attempts.push(n);
 }
 return {...base,declared_family:'mixing_dial_'+m,actions,attempts};
}

const K={makeKey:dialKey};
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([109000000,...tags])).digest().readUInt32LE(0));}
function tcShuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function makeKey(q,A){
 const r=rand('key',q.m,q.level,q.trial),base=K.makeKey(q.m,A,q.trial),read=base.read.slice();
 const regionF=read.concat(tcShuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(regionF),regionN=ids(83).filter(x=>!fset.has(x));
 const favorites=tcShuffle(ids(83),r).slice(0,41),favs=new Set(favorites),deck=[];
 tcShuffle(regionF,r).forEach((p,i)=>deck[p]=favorites[i]);tcShuffle(regionN,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!favs.has(x))[i]);
 if(q.level===0)return {...base,deck,favorites,regionF,regionN,trial:q.trial,m:q.m,c:'uniform',guard_universally_inactive:true};
 const S=ids(83),sf=tcShuffle(regionF,r),sn=tcShuffle(regionN,r);
 regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);
 const xf=tcShuffle(regionF,r),xn=tcShuffle(regionN,r),shuffleCross=[];
 for(let i=0;i<41;i++)if(r.below(1000000000)/1000000000<q.c){[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];shuffleCross.push([xf[i],xn[i]]);}
 const actions=[],pairs=[],attempts=[];
 for(let a=0;a<A;a++){
  let T,ps,n=0;
  do{
   R.assert(++n<=10000,'fixed key rejection cap');T=ids(83);ps=[];
   for(let j=0;j<q.m;j++){
    const x=r.below(83),cross=r.below(1000000000)/1000000000<q.c,region=fset.has(x)?(cross?regionN:regionF):(cross?regionF:regionN),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];
    ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];
   }
  }while(read.some(p=>S[T[p]]===read[a]));
  const U=T.map(p=>S[p]);R.eq(U.slice().sort((a,b)=>a-b),ids(83));actions.push(U);pairs.push(ps);attempts.push(n);
 }
 return {family:'near_class',declared_family:'two_class_fixed',deck,read,S,actions,pairs,attempts,favorites,regionF,regionN,shuffleCross,trial:q.trial,m:q.m,c:q.c,guard_universally_inactive:true};
}
function chartRng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([271000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function chartShuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function chartKey(id,b,trial){
 const k={...b,id,trial,H:['RP16','FA16'].includes(id)?16:12},A=b.read.length;
 if(id==='TB3'){k.H=0;return k;}
 if(id==='RA12'){
  const r=chartRng('core8',trial),F=b.regionF,N=b.regionN; k.actions=[];k.core_pairs=[];k.core_attempts=[];
  for(let a=0;a<A;a++){
   let U,T,ps,attempt=0;
   do{if(++attempt>100000)throw Error('core8 cap');T=ids(83);ps=[];
    for(let j=0;j<8;j++){const x=r.below(83),cross=r.below(1e9)/1e9<.015673386,pool=F.includes(x)?(cross?N:F):(cross?F:N),ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}
    U=T.map(p=>b.S[p]);
   }while(b.read.some(p=>U[p]===b.read[a]));
   k.actions.push(U);k.core_pairs.push(ps);k.core_attempts.push(attempt);
  }
 }
 if(id==='FA16'){const r=chartRng('affine',trial);k.alpha=ids(A).map(()=>1+r.below(82));k.beta=ids(A).map(()=>r.below(83));}
 return k;
}

function key8(trial,A){return chartKey('RA12',makeKey({m:16,level:3,c:.015673386,trial},A),trial);}
module.exports={key8,rng};
