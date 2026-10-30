'use strict';
// Brute-force independent maximal-window discovery: rebuild maps from each left edge.
const fs=require('fs');
function lcp(a,b){let k=0;while(k<a.length&&k<b.length&&a[k]===b[k])k++;return k}
function discover(S){
 let cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>lcp(s,t)))), H=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let a=S[i],b=S[j];
  for(let delta=1-a.length;delta<b.length;delta++){
   let begin=Math.max(cuts[i],cuts[j]-delta,0,-delta),end=Math.min(a.length,b.length-delta);if(end-begin<24)continue;
   let prev=-1;
   for(let left=begin;left<end;left++){
    let f=new Map(),g=new Map(),right=left,equal=0;
    while(right<end){let x=a[right],y=b[right+delta];if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break;f.set(x,y);g.set(y,x);equal+=x===y;right++;}
    let size=right-left,kinds=f.size;
    if(right!==prev&&size>=24&&equal*4<=size&&size-kinds>=3){
     let arrows=Array.from(f).sort((x,y)=>x[0]-y[0]);
     H.push({i,j,start:left,end:right,other_start:left+delta,other_end:right+delta,offset:delta,length:size,strength:size-kinds,distinct:kinds,literal_equalities:equal,arrows});
    }
    prev=right;
   }
  }
 }
 return H;
}
const lines=fs.readFileSync(process.argv[2],'utf8').trim().split('\n');let n=0;
for(const line of lines){const p=JSON.parse(line),h=discover(p.S);if(JSON.stringify(h)!==JSON.stringify(p.H))throw Error('discovery mismatch '+p.trial+' '+p.arm);n++;}
console.log(JSON.stringify({packets:n,independent_discovery:'PASS'}));
