'use strict';
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i),I=ids(83);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([741000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){let a=xs.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const comp=(p,q)=>q.map(x=>p[x]);function inv(p){let q=[];p.forEach((x,i)=>q[x]=i);return q;}
const ARMS=[...[1,2,3,5,8,12,'A'].map(m=>'FRAME_PRODUCT_m'+m),...[2,4,8].map(k=>'DEBT_CHART_k'+k)];
function key(id,A,trial,deck=null){if(!ARMS.includes(id)||![27,30].includes(A))throw Error('illegal arm');let r=rng('base-product-key',A,trial),R=ids(A),B=I.slice(A),cage=()=>shuffle(R,r).concat(shuffle(B,r)),m=id.startsWith('FRAME')?id.split('_m')[1]:1,k=id.startsWith('DEBT')?+id.split('_k')[1]:1;
 let z={id,kind:'FRAME741',law:k>1?'DEBT_CHART':'FRAME_PRODUCT',A,n:83,c:32,m:m==='A'?A:+m,k,trial,deck:deck?deck.slice():shuffle(I,r),letter_map:shuffle(R,r),P:[I.slice(),...ids(A-1).map(cage)]};
 if(k>1){let h=rng('debt-chart',A,trial,k);z.residues=[0,...ids(A-1).map(()=>h.below(k))];z.charts=ids(k).map(()=>shuffle(R,h));}else{z.residues=Array(A).fill(0);z.charts=[R];}return z;
}
function codec(k,w,decode=false,start=null,trace=false){let s=start?structuredClone(start):{D:k.deck.slice(),Q:I.slice(),h:0},out=[],history=[];let im=inv(k.letter_map),chartInv=k.charts.map(inv);
 for(let v of w){let a;if(decode){let site=s.D.indexOf(v);if(site<0||site>=k.A)throw Error('decode reader');a=chartInv[s.h][site];out.push(im[a]);}else{a=k.letter_map[v];if(a===undefined)throw Error('input');out.push(s.D[k.charts[s.h][a]]);}
  if(trace)history.push({D:s.D.slice(),a,h:s.h});let V=I;
  if(a<k.m){V=comp(s.Q,k.P[a]);s.Q=I.slice();s.h=0;}else{s.Q=comp(s.Q,k.P[a]);s.h=(s.h+k.residues[a])%k.k;}
  s.D=V.map(x=>s.D[(x+32)%83]);
 }return {out,state:s,history,guards:0,selected_guards:0};}
function trace(p){return p.pt.map(w=>codec(p.key,w,false,null,true).history);}
module.exports={ids,I,rng,shuffle,comp,inv,ARMS,key,codec,trace};
