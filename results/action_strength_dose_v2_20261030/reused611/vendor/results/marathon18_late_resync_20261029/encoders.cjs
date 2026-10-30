'use strict';
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([271000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,b,trial){
 const k={...b,id,trial,H:['RP16','FA16'].includes(id)?16:12},A=b.read.length;
 if(id==='TB3'){k.H=0;return k;}
 if(id==='RA12'){
  const r=rng('core8',trial),F=b.regionF,N=b.regionN; k.actions=[];k.core_pairs=[];k.core_attempts=[];
  for(let a=0;a<A;a++){
   let U,T,ps,attempt=0;
   do{if(++attempt>100000)throw Error('core8 cap');T=ids(83);ps=[];
    for(let j=0;j<8;j++){const x=r.below(83),cross=r.below(1e9)/1e9<.015673386,pool=F.includes(x)?(cross?N:F):(cross?F:N),ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}
    U=T.map(p=>b.S[p]);
   }while(b.read.some(p=>U[p]===b.read[a]));
   k.actions.push(U);k.core_pairs.push(ps);k.core_attempts.push(attempt);
  }
 }
 if(id==='FA16'){const r=rng('affine',trial);k.alpha=ids(A).map(()=>1+r.below(82));k.beta=ids(A).map(()=>r.below(83));}
 return k;
}
function engine(k){
 const A=k.read.length,cache=new Map();
 function chart(tag){const s=JSON.stringify(tag);if(cache.has(s))return cache.get(s);const r=rng('chart',k.id,k.trial,tag),p=ids(83);
  for(const pool of [k.regionF,k.regionN]){const z=shuffle(pool,r);pool.forEach((x,i)=>p[x]=z[i]);}cache.set(s,p);return p;
 }
 function provisional(D,h){
  if(k.id==='TB3')return D.slice();
  if(k.id==='RA12')return chart(h).map(p=>D[p]);
  if(k.id==='RP16'){let v=k.deck.slice();for(const a of h)v=k.actions[a].map(p=>v[p]);return v;}
  if(k.id==='FA16'){let alpha=1,beta=0;for(const a of h){beta=(alpha*k.beta[a]+beta)%83;alpha=alpha*k.alpha[a]%83;}return ids(83).map(p=>k.deck[(alpha*p+beta)%83]);}
  if(k.id==='SR12'){const z=h.reduce((s,a,i)=>(s+(2**i)*a)%83,0);return chart(z).map(p=>k.deck[p]);}
  throw Error('arm');
 }
 function codec(seq,decode=false){
  let D=k.deck.slice(),h=['RP16','FA16','TB3'].includes(k.id)?[]:Array(k.H).fill(A),last=-1;const out=[];let guards=0;
  const spare=ids(83).find(x=>!k.read.includes(x));
  for(const v of seq){let P=provisional(D,h),pos=P.indexOf(last);
   if(k.read.includes(pos)){[P[pos],P[spare]]=[P[spare],P[pos]];guards++;}
   const a=decode?k.read.findIndex(p=>P[p]===v):v;if(a<0||a>=A)throw Error('decode');const c=P[k.read[a]];
   if(c===last)throw Error('double');out.push(decode?a:c);last=c;
   if(k.id==='TB3'||k.id==='RA12')D=k.actions[a].map(p=>D[p]);
   if(k.H)h=h.concat(a).slice(-k.H);
  }return {out,guards};
 }
 return {codec,provisional};
}
module.exports={key,engine,rng,shuffle};
