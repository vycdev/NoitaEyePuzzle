'use strict';
// Literal expansion from every left endpoint, independent of sliding-strip detector.
const fs=require('fs'),readline=require('readline');
function discover(S){
 const prefix=(a,b)=>{let n=0;while(n<Math.min(a.length,b.length)&&a[n]===b[n])n++;return n;};
 const cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>prefix(a,b)))),H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const a=S[i],b=S[j];
  for(let shift=1-a.length;shift<b.length;shift++){
   const begin=Math.max(cuts[i],cuts[j]-shift,0,-shift),end=Math.min(a.length,b.length-shift);let prior=-1;
   for(let left=begin;left<end;left++){
    const f=new Map(),g=new Map();let right=left,equal=0;
    while(right<end){const x=a[right],y=b[right+shift];if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break;f.set(x,y);g.set(y,x);equal+=x===y;right++;}
    const n=right-left;if(right!==prior&&n>=24&&n-f.size>=3&&4*equal<=n)H.push({i,j,start:left,end:right,other_start:left+shift,other_end:right+shift,offset:shift,length:n,strength:n-f.size,distinct:f.size,literal_equalities:equal,arrows:[...f].sort((x,y)=>x[0]-y[0])});
    prior=right;
   }
  }
 }
 return H;
}
async function main(){const [src,dst,mode]=process.argv.slice(2),fd=fs.openSync(dst,'wx');
 for await(const line of readline.createInterface({input:fs.createReadStream(src)})){
  const q=JSON.parse(line);let S=q.S;
  if(mode==='sensitivity')S=S.map((a,i)=>i===8?a.map((x,t)=>t<35?(t%2?81:82):x):a.slice());
  fs.writeSync(fd,JSON.stringify({study:q.study,id:q.id,trial:q.trial,H:discover(S)})+'\n');
 }fs.closeSync(fd);
}
if(require.main===module)main().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1;});
module.exports={discover};
