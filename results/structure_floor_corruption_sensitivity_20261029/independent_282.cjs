'use strict';
// Exhaustive independent rebuild for every start on each aligned strip.
const fs=require('fs');
function detect(S){
 const cp=(a,b)=>{let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i};
 const cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>cp(s,t)))),H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let d=1-S[i].length;d<S[j].length;d++){
  const lo=Math.max(cuts[i],cuts[j]-d,0,-d),hi=Math.min(S[i].length,S[j].length-d);let last=-1;
  for(let l=lo;l<hi;l++){
   let a=new Map(),b=new Map(),equal=0,r=l;
   for(;r<hi;r++) {let x=S[i][r],y=S[j][r+d];if((a.has(x)&&a.get(x)!==y)||(b.has(y)&&b.get(y)!==x))break;a.set(x,y);b.set(y,x);if(x===y)equal++}
   let len=r-l;if(r!==last&&len>=24&&equal*4<=len&&len-a.size>=3){let arrows=[...a.entries()].sort((x,y)=>x[0]-y[0]);H.push({i,j,start:l,end:r,other_start:l+d,other_end:r+d,offset:d,length:len,strength:len-a.size,distinct:a.size,literal_equalities:equal,arrows});}last=r;
  }
 }
 return {cuts,H};
}
let [src,dst]=process.argv.slice(2),q=fs.readFileSync(src,'utf8').trim().split('\n').map(JSON.parse);fs.writeFileSync(dst,q.map((v,i)=>JSON.stringify({uid:i,...detect(v.S)})).join('\n')+'\n');
