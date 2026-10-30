'use strict';
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i),cache=new WeakMap();
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([710000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(x,r){x=x.slice();for(let i=x.length-1;i>0;i--){let j=r.below(i+1);[x[i],x[j]]=[x[j],x[i]];}return x;}
function inv(p){let q=Array(p.length);p.forEach((x,i)=>q[x]=i);return q;}
function compose(p,q){return q.map(x=>p[x]);}
function key(id,n,A,trial,deck=ids(n)){
 const R=ids(A),Z=ids(n).slice(A),k={id,kind:'PAIR',n,A,trial,deck,shift:Math.floor(n/2),h0:0};
 function pairs(tag,zero){if(zero)return [];const r=rng('swaps',id,n,A,trial,tag),ps=[];for(let j=0;j<8;j++){let pool=r.below(n)<A?R:Z,x=pool[r.below(pool.length)],ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);}return ps;}
 if(id==='PAIR_CAGE')k.pairs=ids(A).map(h=>ids(A).map(a=>pairs([h,a],!h&&!a)));
 else if(id==='PAIR_HINGE'){
  k.pairs=ids(A).map(a=>pairs(a,!a));k.charts=ids(A).map(h=>{let P=ids(n);if(h){let r=rng('chart',n,A,trial,h);for(const pool of [R,Z]){let v=shuffle(pool,r);pool.forEach((x,i)=>P[x]=v[i]);}}return P;});
 }else throw Error('id');return k;
}
function actions(k){if(cache.has(k))return cache.get(k);let out=[];for(let h=0;h<k.A;h++){let row=[];for(let a=0;a<k.A;a++){
 let T=ids(k.n);for(const[x,y]of(k.id==='PAIR_CAGE'?k.pairs[h][a]:k.pairs[a]))[T[x],T[y]]=[T[y],T[x]];
 if(k.id==='PAIR_HINGE'){let P=k.charts[h];T=compose(inv(P),compose(T,P));}
 row.push(T.map(x=>(x+k.shift)%k.n));}out.push(row);}cache.set(k,out);return out;}
function codec(k,w,decode=false,start=null,fault=null){let D=(start?.D||k.deck).slice(),h=start?.h??k.h0,out=[];const U=actions(k);
 for(const v of w){let a=decode?D.slice(0,k.A).indexOf(v):v;if(a<0||a>=k.A)throw Error('decode');out.push(decode?a:D[a]);if(fault!=='identity_update')D=U[h][a].map(x=>D[x]);if(fault!=='stale_context')h=a;}
 return {out,D,h};}
function words(A,max){let out=[[]],level=[[]];for(let d=1;d<=max;d++){let q=[];for(const w of level)for(let a=0;a<A;a++)q.push([...w,a]);out.push(...q);level=q;}return out;}
function mapping(a,b){let f=new Map(),g=new Map();for(let i=0;i<a.length;i++){if((f.has(a[i])&&f.get(a[i])!==b[i])||(g.has(b[i])&&g.get(b[i])!==a[i]))return false;f.set(a[i],b[i]);g.set(b[i],a[i]);}return true;}
function transform(w,id){let v=w.slice();if(id==='BLOCK3_OVERLAP'){for(let t=0;t<v.length-2;t++)[v[t],v[t+2]]=[v[t+2],v[t]];return v;}
 const b=id==='BLOCK3_REVERSE'?3:5,p=b===3?[2,1,0]:[0,2,4,3,1];let out=[];for(let t=0;t<v.length;t+=b){let chunk=v.slice(t,t+b),order=p.filter(i=>i<chunk.length);out.push(...order.map(i=>chunk[i]));}return out;}
module.exports={ids,rng,shuffle,inv,compose,key,actions,codec,words,mapping,transform};
