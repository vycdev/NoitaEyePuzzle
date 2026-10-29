'use strict';
// Step109: keyed two-class FIXED actions. Synthetic arm-A sources only.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),reads=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){let s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|return_anatomy_20261029|differential_rejoin_20261029|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('forbidden '+s);reads.add(s);}return original.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([109000000,...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function makeKey(q,A){
 const r=rand('key',q.m,q.level,q.trial),base=K.makeKey(q.m,A,q.trial),read=base.read.slice();
 const regionF=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(regionF),regionN=ids(83).filter(x=>!fset.has(x));
 const favorites=shuffle(ids(83),r).slice(0,41),favs=new Set(favorites),deck=[];
 shuffle(regionF,r).forEach((p,i)=>deck[p]=favorites[i]);shuffle(regionN,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!favs.has(x))[i]);
 if(q.level===0)return {...base,deck,favorites,regionF,regionN,trial:q.trial,m:q.m,c:'uniform',guard_universally_inactive:true};
 const S=ids(83),sf=shuffle(regionF,r),sn=shuffle(regionN,r);
 regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);
 const xf=shuffle(regionF,r),xn=shuffle(regionN,r),shuffleCross=[];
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

module.exports={makeKey};
