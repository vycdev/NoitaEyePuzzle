'use strict';
// Informed reconstruction: inspected historical implementations; shared RNG only.
const crypto=require('crypto');
const R=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/related_text_models_20261025.cjs');
const range=n=>Array.from({length:n},(_,i)=>i);
function perm(xs,r){let v=xs.slice();for(let n=v.length;n>1;n--){let j=r.below(n),x=v[n-1];v[n-1]=v[j];v[j]=x;}return v;}
function baseKey(m,A,trial){
 let r=R.A.rng(202610290543+400000000+trial*109), sites=range(83);
 let read=perm(sites,r).slice(0,A), other=perm(sites.filter(x=>!read.includes(x)),r), rr=perm(read,r), gaps=perm(range(other.length),r).slice(0,A), inserts=new Map(gaps.map((x,i)=>[x,rr[i]])),cycle=[];
 other.forEach((x,i)=>{cycle.push(x);if(inserts.has(i))cycle.push(inserts.get(i));});
 let S=[];cycle.forEach((x,i)=>S[x]=cycle[(i+1)%83]);
 let deck=perm(sites,r),actions=[],enabled=[],perturbations=[];
 for(let a=0;a<A;a++){
  let on=r.below(100)<100,T,desc,n=0;
  do{if(++n>=10000)throw Error('base cap');T=range(83);desc=[];if(on){let p=perm(sites,r).slice(0,2);[T[p[0]],T[p[1]]]=[T[p[1]],T[p[0]]];desc.push(p);}}while(read.some(p=>S[T[p]]===read[a]));
  actions.push(T.map(p=>S[p]));enabled.push(on);perturbations.push(desc);
 }
 let attempts=[];actions=[];
 for(let a=0;a<A;a++){
  let T,n=0;do{if(++n>10000)throw Error('base action cap');T=range(83);for(let j=0;j<m;j++){let x=r.below(83),y=r.below(82);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];}}while(read.some(p=>S[T[p]]===read[a]));
  actions.push(T.map(p=>S[p]));attempts.push(n);
 }
 return {family:'near_class',declared_family:'mixing_dial_'+m,deck,read,S,actions,enabled,perturbations,attempts};
}
function factory(q,A,namespace){
 const seed=crypto.createHash('sha256').update(JSON.stringify([namespace,'key',q.m,q.level,q.trial])).digest().readUInt32LE(0),r=R.A.rng(seed),base=baseKey(q.m,A,q.trial),read=base.read.slice(),all=range(83);
 const regionF=read.concat(perm(all.filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(regionF),regionN=all.filter(x=>!fset.has(x));
 const favorites=perm(all,r).slice(0,41),fav=new Set(favorites),deck=[];
 perm(regionF,r).forEach((p,i)=>deck[p]=favorites[i]);perm(regionN,r).forEach((p,i)=>deck[p]=all.filter(x=>!fav.has(x))[i]);
 if(q.level===0)return {...base,deck,favorites,regionF,regionN,trial:q.trial,m:q.m,c:'uniform',guard_universally_inactive:true};
 let S=range(83),sf=perm(regionF,r),sn=perm(regionN,r);regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);
 let xf=perm(regionF,r),xn=perm(regionN,r),shuffleCross=[];
 for(let i=0;i<41;i++)if(r.below(1000000000)/1000000000<q.c){[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];shuffleCross.push([xf[i],xn[i]]);}
 let actions=[],pairs=[],attempts=[];
 for(let a=0;a<A;a++){let T,ps,n=0;do{if(++n>10000)throw Error('class action cap');T=range(83);ps=[];for(let j=0;j<q.m;j++){let x=r.below(83),cross=r.below(1000000000)/1000000000<q.c,region=fset.has(x)?(cross?regionN:regionF):(cross?regionF:regionN),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}}while(read.some(p=>S[T[p]]===read[a]));actions.push(T.map(p=>S[p]));pairs.push(ps);attempts.push(n);}
 return {family:'near_class',declared_family:'two_class_fixed',deck,read,S,actions,pairs,attempts,favorites,regionF,regionN,shuffleCross,trial:q.trial,m:q.m,c:q.c,guard_universally_inactive:true};
}
function physical(key,input,decode=false){let deck=key.deck.slice(),out=[],last=-1;for(let v of input){if(last>=0&&key.read.includes(deck.indexOf(last)))throw Error('guard');let a=decode?key.read.findIndex(p=>deck[p]===v):v;if(a<0||a>=key.read.length)throw Error('read');let c=deck[key.read[a]];out.push(decode?a:c);let next=Array(83);for(let p=0;p<83;p++)next[p]=deck[key.actions[a][p]];deck=next;last=c;}return {out,guards:0};}
module.exports={factory,physical};
