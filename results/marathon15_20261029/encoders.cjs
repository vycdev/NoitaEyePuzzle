'use strict';
// Step199. All entropy is consumed at key time. Online action depends only on letter.
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([199000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,base,trial){
 const r=rng('key',id,trial),read=base.read.slice(),F=base.regionF.slice(),N=base.regionN.slice(),c=.015673386;
 const k={id,deck:base.deck.slice(),read,F,N,S:base.S.slice(),actions:[],pairs:[],attempts:[],c};
 const fset=new Set(F),fRing=shuffle(F,r),nRing=shuffle(N,r);
 const rings=[fRing,nRing],ringOf=ids(83).map(p=>fset.has(p)?0:1),next=ids(83),prev=ids(83);
 for(const ring of rings)ring.forEach((p,i)=>{next[p]=ring[(i+1)%ring.length];prev[p]=ring[(i+ring.length-1)%ring.length];});
 let chambers=[],chamberOf=ids(83),cross=[];
 if(id==='SR'){
   k.S=next.slice();const xf=shuffle(F,r),xn=shuffle(N,r);
   for(let i=0;i<41;i++)if(r.below(1000000000)/1e9<c){[k.S[xf[i]],k.S[xn[i]]]=[k.S[xn[i]],k.S[xf[i]]];cross.push([xf[i],xn[i]]);}
   k.rings=rings;k.shuffleCross=cross;
 }
 if(id==='PC'){
   chambers=[fRing.slice(0,13),fRing.slice(13,27),fRing.slice(27),nRing.slice(0,14),nRing.slice(14,28),nRing.slice(28)];
   k.S=ids(83);for(let b=0;b<chambers.length;b++){const room=chambers[b],q=shuffle(room,r);room.forEach((p,i)=>{k.S[p]=q[i];chamberOf[p]=b;});}
   const portals=chambers.map(room=>room[r.below(room.length)]),old=portals.map(p=>k.S[p]);portals.forEach((p,i)=>k.S[p]=old[(i+1)%6]);
   k.chambers=chambers;k.portals=portals;
 }
 for(let a=0;a<read.length;a++){
   let accepted=false;
   for(let attempt=1;attempt<=100000;attempt++){
     const T=ids(83),ps=[];let tip=r.below(83);
     for(let j=0;j<16;j++){
       const x=id==='DW'?tip:r.below(83),global=r.below(1000000000)/1e9<c;let y;
       if(id==='DW'){
         const region=fset.has(x)?(global?N:F):(global?F:N),eligible=region.filter(p=>p!==x);y=eligible[r.below(eligible.length)];tip=y;
       }else if(id==='SR'){
         if(global){const region=ringOf[x]===0?N:F;y=region[r.below(region.length)];}
         else y=r.below(2)?next[x]:prev[x];
       }else if(id==='PC'){
         const region=global?ids(83).filter(p=>chamberOf[p]!==chamberOf[x]):chambers[chamberOf[x]].filter(p=>p!==x);y=region[r.below(region.length)];
       }else throw Error('unknown '+id);
       ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];
     }
     const U=T.map(p=>k.S[p]);
     if(read.some(p=>U[p]===read[a]))continue;
     k.actions.push(U);k.pairs.push(ps);k.attempts.push(attempt);accepted=true;break;
   }
   if(!accepted)throw Error('legal fixed-action key cap '+id+' '+trial+' '+a);
 }
 return k;
}
function shuffled(k,trial){
 const pi=shuffle(ids(k.read.length),rng('alphabet-key-shuffle',trial));
 return {...k,read:pi.map(a=>k.read[a]),actions:pi.map(a=>k.actions[a]),pairs:pi.map(a=>k.pairs[a]),attempts:pi.map(a=>k.attempts[a]),shuffle_pi:pi};
}
function codec(k,input,decode=false,trace=false){
 let deck=k.deck.slice();const out=[],states=[];
 for(let t=0;t<input.length;t++){
   const a=decode?k.read.findIndex(p=>deck[p]===input[t]):input[t];if(a<0||a>=k.read.length)throw Error('invalid decode');
   const c=deck[k.read[a]];if(trace)states.push({t,a,c,deck:deck.slice()});
   if(!decode&&t&&c===out[t-1])throw Error('double');out.push(decode?a:c);deck=k.actions[a].map(p=>deck[p]);
 }
 return {out,guards:0,states};
}
function legal(k){
 const target=JSON.stringify(ids(83));
 if(JSON.stringify(k.deck.slice().sort((a,b)=>a-b))!==target)throw Error('deck');
 if(new Set(k.read).size!==k.read.length)throw Error('reader collision');
 k.actions.forEach((U,a)=>{if(JSON.stringify(U.slice().sort((a,b)=>a-b))!==target||k.read.some(p=>U[p]===k.read[a]))throw Error('action invariant');});return true;
}
function hand(){
 const base={deck:ids(83),read:[0,3,8,19,31],regionF:ids(41),regionN:ids(42).map(p=>p+41),S:ids(83)};
 base.S=ids(83).map(p=>p<41?(p+7)%41:41+(p-41+11)%42);
 const input=ids(48).map(t=>(t*t+3*t+Math.floor(t/7))%5);
 return ['DW','SR','PC'].map((id,j)=>{const k=key(id,base,199001000+j);legal(k);const z=codec(k,input,false,true);return {id,key:k,input,output:z.out,states:z.states};});
}
module.exports={ids,rng,shuffle,key,shuffled,codec,legal,hand};
