'use strict';
const crypto=require('crypto');const ids=n=>Array.from({length:n},(_,i)=>i),I=ids(83);
const LAWS=['FRAME_SUM','FRAME_PRODUCT','SUFFIX_SHUTTER','DESCENT_SHUTTER','CAGE_COMMUTATOR'];
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([739000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){let a=xs.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function comp(p,q){return q.map(x=>p[x]);}function inv(p){let q=[];p.forEach((x,i)=>q[x]=i);return q;}
function key(id,A,trial,deck=null){let [law,c]=id.split('_c');c=+c;if(!LAWS.includes(law)||c<A||c>83-A)throw Error('invalid key');let r=rng('key',law,A,trial);let R=ids(A),B=I.slice(A);const cage=()=>shuffle(R,r).concat(shuffle(B,r));
 let k={id,law,A,n:83,c,trial,kind:'CAGE',deck:deck?deck.slice():shuffle(I,r),letter_map:shuffle(R,r),T:[I.slice(),cage(),cage()],P:[I.slice(),...ids(A-1).map(cage)],pair:[]};
 if(law==='DESCENT_SHUTTER')k.pair=R.map(h=>R.map(a=>h>a?cage():I.slice()));return k;}
function prepare(k){const C=I.map(x=>(x+k.c)%83);let tables=[];
 if(k.law==='DESCENT_SHUTTER')tables=k.pair.map(row=>row.map(v=>comp(C,v)));
 if(k.law==='CAGE_COMMUTATOR'){let Q=k.P.map(inv);tables=ids(k.A).map(h=>ids(k.A).map(a=>comp(C,comp(Q[h],comp(Q[a],comp(k.P[h],k.P[a]))))));}
 return {C,tables,T:k.T.map(v=>comp(C,v)),imap:inv(k.letter_map)};}
function codec(k,w,decode=false,start=null,prepared=null){let z=prepared||prepare(k),s=start?structuredClone(start):{D:k.deck.slice(),u:0,Q:I.slice(),h:[0,0,0],prev:0},out=[];
 for(let v of w){let a;if(decode){let j=s.D.slice(0,k.A).indexOf(v);if(j<0)throw Error('decode');a=j;out.push(z.imap[a]);}else{a=k.letter_map[v];if(a===undefined)throw Error('input');out.push(s.D[a]);}
  let U=z.C;
  if(k.law==='FRAME_SUM'){s.u=(s.u+a)%3;if(a===0){U=z.T[s.u];s.u=0;}}
  else if(k.law==='FRAME_PRODUCT'){if(a===0){U=comp(z.C,s.Q);s.Q=I.slice();}else s.Q=comp(s.Q,k.P[a]);}
  else if(k.law==='SUFFIX_SHUTTER'){if(a===0)U=z.T[(s.h[0]+2*s.h[1]+s.h[2])%3];s.h=s.h.slice(1).concat(a);}
  else U=z.tables[s.prev][a];
  s.D=U.map(p=>s.D[p]);s.prev=a;
 }return {out,state:s,guards:0,selected_guards:0};}
function gaps(S){let counts=ids(11).map(i=>{let g=i+2,n=0;for(let s of S)for(let t=0;t+g<s.length;t++)n+=s[t]===s[t+g];return n;}),O=counts.filter((_,i)=>i%2).reduce((a,b)=>a+b,0),V=counts.filter((_,i)=>!(i%2)).reduce((a,b)=>a+b,0);return {counts,O,V,Omega:O+V?O/(O+V):null};}
module.exports={ids,I,LAWS,rng,shuffle,comp,inv,key,prepare,codec,gaps};
