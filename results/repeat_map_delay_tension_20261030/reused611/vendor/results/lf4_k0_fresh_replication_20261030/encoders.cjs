'use strict';
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([370000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){let a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function pull(n,pairs){const t=ids(n);for(const [x,y]of pairs)[t[x],t[y]]=[t[y],t[x]];return t;}
function code(a){const b=ids(5).map(j=>(a>>j)&1);return b.concat(b[0]^b[1]^b[3],b[0]^b[2]^b[4],b[1]^b[2]^b[3]^b[4]);}
function key(id,core,trial){
 const k={...core,id,trial,H:id==='K0'?0:3},N=core.deck.length,A=core.read.length,r=rng('shared-key',trial),pools=[core.regionF,core.regionN];
 let tapes=core.core_pairs.map(p=>p.map(x=>x.slice()));
 if(/^TC[4567]$/.test(id))tapes=tapes.map(ps=>ps.slice(0,Number(id.slice(2))));
 else if(id==='IP8')for(let a=1;a<A;a+=2)tapes[a]=tapes[a-1].slice().reverse();
 else if(id==='NT8'){
  const shared=ids(8).map(()=>{const pool=pools[r.below(2)],x=r.below(pool.length),y=r.below(pool.length-1);return [pool[x],pool[y>=x?y+1:y]];});
  k.shared_pairs=shared;tapes=ids(A).map(a=>shared.slice(0,a%9));
 }else if(id==='DP8'){
  const shared=[];for(const pool of pools){const z=shuffle(pool,r);for(let j=0;j<Math.min(8,z.length-1);j+=2)shared.push([z[j],z[j+1]]);}
  k.shared_pairs=shared;tapes=ids(A).map(a=>shared.filter((p,j)=>code(a)[j]));
 }else if(!['K0','LF4'].includes(id))throw Error('arm '+id);
 k.tapes=tapes;
 if(!['LF4','K0'].includes(id))k.actions=tapes.map(ps=>pull(N,ps).map(p=>core.S[p]));
 return k;
}
function initial(k){return {D:k.deck.slice(),h:[],last:-1};}
function bank(k,s){const A=k.read.length,g=s.h.reduce((v,a)=>v+a,0),sites=ids(A).map(a=>k.read[k.id==='K0'?a:(g-a%A+A*4)%A]);
 const faces=sites.map(p=>s.D[p]),j=faces.indexOf(s.last),spare=ids(s.D.length).find(p=>!k.read.includes(p));if(j>=0)faces[j]=s.D[spare];
 if(new Set(faces).size!==A||faces.includes(s.last))throw Error('bank');return {faces,sites,guard:j>=0};}
function tick(k,s,v,decode=false){const b=bank(k,s),a=decode?b.faces.indexOf(v):v;if(a<0||a>=k.read.length)throw Error('decode');const c=b.faces[a];
 return {value:decode?a:c,guard:+b.guard,state:{D:k.actions[a].map(p=>s.D[p]),h:k.H?s.h.concat(a).slice(-k.H):[],last:c}};}
function codec(k,seq,decode=false,start=null){let s=start||initial(k),out=[],guards=0;for(const v of seq){const z=tick(k,s,v,decode);out.push(z.value);guards+=z.guard;s=z.state;}return {out,guards,state:s};}
module.exports={rng,shuffle,pull,code,key,initial,bank,tick,codec};
