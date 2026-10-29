'use strict';
// Step214: finite decoded-context actions, no TC common-shuffle/swap transcript.
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([214000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,base,trial){return {id,trial,n:base.deck.length,H:id==='DP2'?2:3,deck:base.deck.slice(),read:base.read.slice(),F:(base.regionF||base.F).slice(),N:(base.regionN||base.N).slice(),pi:ids(base.read.length),c:.015673386};}
function shuffled(k,trial){
 if(k.actions){const pi=shuffle(ids(k.read.length),rng('null',trial));return {...k,read:pi.map(a=>k.read[a]),actions:pi.map(a=>k.actions[a]),shuffle_pi:pi};}
 return {...k,pi:shuffle(ids(k.read.length),rng('null',trial))};
}
function engine(k){
 const n=k.n||k.deck.length,A=k.read.length,charts=new Map(),tables=new Map(),attempts=[];
 const mod=x=>(x%n+n)%n;
 function chart(h){const tag=h.join(',');if(!charts.has(tag)){const p=shuffle(ids(n),rng('chart',k.id,k.trial,h));const v=ids(n);p.forEach((x,i)=>v[x]=i);charts.set(tag,{p,v});}return charts.get(tag);}
 function action(h,a){
  if(k.actions)return k.actions[a];
  const tag=h.join(',')+':'+a;if(tables.has(tag))return tables.get(tag);
  const r=rng('action',k.id,k.trial,h,a);let U;
  for(let attempt=1;attempt<=100000;attempt++){
   if(k.id==='AC3'||k.id==='DC3'){
    const {p,v}=chart(h),alpha=k.id==='AC3'?1+r.below(n-1):(r.below(2)?1:n-1),beta=r.below(n);
    U=ids(n).map(x=>p[mod(alpha*v[x]+beta)]);
   }else if(k.id==='DP2'){
    U=ids(n);const f=shuffle(k.F,r),g=shuffle(k.N,r);k.F.forEach((x,i)=>U[x]=f[i]);k.N.forEach((x,i)=>U[x]=g[i]);
    const xf=shuffle(k.F,r),xn=shuffle(k.N,r);
    for(let j=0;j<Math.min(xf.length,xn.length);j++)if(r.below(1000000000)/1e9<k.c)[U[xf[j]],U[xn[j]]]=[U[xn[j]],U[xf[j]]];
   }else throw Error('model '+k.id);
   if(k.read.some(p=>U[p]===k.read[a]))continue;
   tables.set(tag,U);attempts.push(attempt);return U;
  }throw Error('legal context-action cap '+k.id+' '+tag);
 }
 function codec(input,decode=false,trace=false,start=null){
  let deck=start?start.deck.slice():k.deck.slice(),h=start?start.h.slice():Array(k.H||0).fill(A);const out=[],states=[];
  for(let t=0;t<input.length;t++){
   const bank=k.pi?k.pi.map(a=>k.read[a]):k.read;
   const a=decode?bank.findIndex(p=>deck[p]===input[t]):input[t];if(a<0||a>=A)throw Error('invalid decode');
   const physical=k.pi?k.pi[a]:a,c=deck[k.read[physical]],U=action(h,physical);
   if(trace)states.push({t,a,c,h:h.slice(),deck:deck.slice(),U:U.slice()});
   if(!decode&&t&&c===out[t-1])throw Error('double');out.push(decode?a:c);deck=U.map(p=>deck[p]);
   if(k.H)h=h.slice(1).concat(physical);
  }
  return {out,states,end:{deck,h},guards:0};
 }
 return {action,codec,effort:()=>({tables:tables.size,charts:charts.size,attempts:attempts.reduce((a,b)=>a+b,0),max_attempts:Math.max(0,...attempts)})};
}
function codec(k,input,decode=false,trace=false){return engine(k).codec(input,decode,trace);}
function tinyKey(id){return key(id,{deck:[2,4,0,1,3],read:[0,2],regionF:[0,1,2],regionN:[3,4]},214001000);}
function hand(){return ['AC3','DP2','DC3'].map(id=>{const k=tinyKey(id),e=engine(k),input=ids(48).map(t=>(t*t+3*t+Math.floor(t/7))%2),z=e.codec(input,false,true);return {id,key:k,input,output:z.out,states:z.states};});}
module.exports={ids,rng,shuffle,key,shuffled,engine,codec,tinyKey,hand};
