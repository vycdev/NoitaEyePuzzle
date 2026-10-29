'use strict';
// Independently written sliding bijection windows, one canonical direction.
const fs=require('fs');
function prefix(a,b){let t=0;while(t<a.length&&t<b.length&&a[t]===b[t])t++;return t;}
function detect(S){
 const cut=S.map((v,i)=>Math.max(0,...S.slice(0,i).map(w=>prefix(v,w))));const ans=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const x=S[i],y=S[j];
  for(let offset=1-x.length;offset<y.length;offset++){
   const lo=Math.max(cut[i],cut[j]-offset,0,-offset),hi=Math.min(x.length,y.length-offset);if(hi-lo<24)continue;
   let end=lo,last=-1,equal=0,distinct=0;const f=new Map(),g=new Map(),counts=new Map();
   for(let start=lo;start<hi;start++){
    while(end<hi){const a=x[end],b=y[end+offset];if((f.has(a)&&f.get(a)!==b)||(g.has(b)&&g.get(b)!==a))break;
     if(!counts.has(a)){f.set(a,b);g.set(b,a);distinct++;}counts.set(a,(counts.get(a)||0)+1);equal+=a===b;end++;}
    let length=end-start;
    if(end>last&&length>=24&&4*equal<=length&&length-distinct>=3){let arrows=[...f.entries()].sort((a,b)=>a[0]-b[0]);ans.push({i,j,start,end,other_start:start+offset,other_end:end+offset,offset,length,strength:length-distinct,distinct,literal_equalities:equal,arrows});}
    last=Math.max(last,end);const a=x[start],b=y[start+offset],n=counts.get(a)-1;equal-=a===b;
    if(n===0){counts.delete(a);f.delete(a);g.delete(b);distinct--;}else counts.set(a,n);
   }
  }
 }return ans;
}
const input=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(input.map(detect)));
