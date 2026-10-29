// Independent alignment scanner; input and output are synthetic packets only.
'use strict';
const readline=require('readline');
function prefix(a,b){let n=0;while(n<Math.min(a.length,b.length)&&a[n]===b[n])n++;return n;}
function detect(S){
 const cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>prefix(a,b)))),hits=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const a=S[i],b=S[j];
  for(let d=1-a.length;d<b.length;d++){
   let left=Math.max(cuts[i],cuts[j]-d,0,-d), stop=Math.min(a.length,b.length-d);
   if(stop-left<24)continue;
   let right=left,prevEnd=-1, eq=0,distinct=0;
   let f=new Int16Array(83).fill(-1),g=new Int16Array(83).fill(-1),n=new Int16Array(83);
   for(let x=left;x<stop;x++){
    while(right<stop){const u=a[right],v=b[right+d];if((f[u]>=0&&f[u]!==v)||(g[v]>=0&&g[v]!==u))break;
     if(n[u]++===0){f[u]=v;g[v]=u;distinct++;}eq+=u===v;right++;
    }
    let length=right-x;
    if(right>prevEnd&&length>=24&&4*eq<=length&&length-distinct>=3){
     let arrows=[];for(let k=0;k<83;k++)if(f[k]>=0)arrows.push([k,f[k]]);
     hits.push({i,j,start:x,end:right,other_start:x+d,other_end:right+d,offset:d,length,strength:length-distinct,distinct,literal_equalities:eq,arrows});
    }
    prevEnd=right;
    const u=a[x],v=b[x+d];if(--n[u]===0){f[u]=-1;g[v]=-1;distinct--;}eq-=u===v;
   }
  }
 }
 return hits;
}
if(require.main===module){let rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});rl.on('line',line=>{if(!line)return;const q=JSON.parse(line);process.stdout.write(JSON.stringify({id:q.id,trial:q.trial,control:q.control??null,H:detect(q.S)})+'\n');});}
module.exports={detect,prefix};
