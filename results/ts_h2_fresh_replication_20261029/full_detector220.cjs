'use strict';
// Independent maximal bijection enumeration: recompute each candidate from its
// left boundary, discard any window whose right boundary did not advance.
const fs=require('fs');
const packets=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
function lcp(a,b){let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;}
function detect(S){
 const cut=S.map((x,i)=>Math.max(0,...S.slice(0,i).map(y=>lcp(x,y))));const hits=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  let x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   const lo=Math.max(cut[i],cut[j]-off,0,-off),hi=Math.min(x.length,y.length-off);if(hi-lo<24)continue;
   let last=-1;
   for(let s=lo;s<hi-23;s++){
    const f=new Map(),r=new Map();let ident=0,e=s;
    while(e<hi){let a=x[e],b=y[e+off];if((f.has(a)&&f.get(a)!==b)||(r.has(b)&&r.get(b)!==a))break;f.set(a,b);r.set(b,a);ident+=a===b;e++;}
    const L=e-s;if(e>last&&L>=24&&4*ident<=L&&L-f.size>=3)hits.push({i,j,start:s,end:e,other_start:s+off,other_end:e+off,offset:off,length:L,strength:L-f.size,distinct:f.size,literal_equalities:ident,arrows:[...f.entries()].sort((a,b)=>a[0]-b[0])});
    last=Math.max(last,e);
   }
  }
 }
 return hits;
}
for(const q of packets){let h=detect(q.S);if(JSON.stringify(h)!==JSON.stringify(q.H))throw Error('detector mismatch trial='+q.trial+' H='+q.h);}
fs.writeFileSync(process.argv[3],JSON.stringify({packets:packets.length,complete_detection:'exact canonical windows and bijections match'})+'\n',{flag:'wx'});
