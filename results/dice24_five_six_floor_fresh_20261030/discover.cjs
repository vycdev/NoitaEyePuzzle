'use strict';
// Independent exhaustive interval enumerator. The maximal right endpoint for each
// left endpoint is found by rebuilding equality constraints from scratch.
function detect(S,minlen=24,strength=3) {
 const cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>{let k=0;while(k<Math.min(a.length,b.length)&&a[k]===b[k])k++;return k}))),H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++) {
  let a=S[i],b=S[j];
  for(let d=1-a.length;d<b.length;d++) {
   const begin=Math.max(cuts[i],cuts[j]-d,0,-d),end=Math.min(a.length,b.length-d); if(end-begin<minlen)continue;
   let prev=-1;
   for(let left=begin;left<end;left++) {
    const f=new Map(),g=new Map();let right=left,eq=0;
    while(right<end){const x=a[right],y=b[right+d];if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break; f.set(x,y);g.set(y,x);eq+=x===y;right++;}
    const n=right-left;
    if(right!==prev&&n>=minlen&&eq*4<=n&&n-f.size>=strength){
      const arrows=[...f].sort((x,y)=>x[0]-y[0]); H.push({i,j,start:left,end:right,other_start:left+d,other_end:right+d,offset:d,length:n,strength:n-f.size,distinct:f.size,literal_equalities:eq,arrows});
    }
    prev=right;
   }
  }
 }
 return {cuts,H};
}
module.exports={detect};
if(require.main===module){const fs=require('fs'),q=JSON.parse(fs.readFileSync(process.argv[2]));fs.writeFileSync(process.argv[3],JSON.stringify(q.map(x=>detect(x.S))));}
