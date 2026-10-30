'use strict';
// Independent brute-force window discovery, rebuilding maps for every left endpoint.
const fs=require('fs');
function discover(S){
 const cuts=S.map((x,i)=>Math.max(0,...S.slice(0,i).map(y=>{let n=0;while(n<Math.min(x.length,y.length)&&x[n]===y[n])n++;return n;})));
 let H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const x=S[i],y=S[j];
  for(let d=1-x.length;d<y.length;d++){
   let start=Math.max(cuts[i],cuts[j]-d,0,-d),end=Math.min(x.length,y.length-d),previous=-1;
   if(end-start<24)continue;
   for(let a=start;a<end;a++){
    let f=new Map(),g=new Map(),b=a,equal=0;
    for(;b<end;b++){
     let u=x[b],v=y[b+d];if((f.has(u)&&f.get(u)!==v)||(g.has(v)&&g.get(v)!==u))break;
     f.set(u,v);g.set(v,u);if(u===v)equal++;
    }
    const length=b-a,distinct=f.size;
    if(b!==previous && length>=24 && equal*4<=length && length-distinct>=3){
     let arrows=[...f].sort((a,b)=>a[0]-b[0]);
     H.push({i,j,start:a,end:b,other_start:a+d,other_end:b+d,offset:d,length,strength:length-distinct,distinct,literal_equalities:equal,arrows});
    }
    previous=b;
   }
  }
 }return H;
}
const lines=fs.readFileSync(process.argv[2],'utf8').trim().split('\n');let out=fs.openSync(process.argv[3],'wx');for(let line of lines){let q=JSON.parse(line);let H=discover(q.S);if(JSON.stringify(H)!==JSON.stringify(q.H))throw Error('passage mismatch '+q.trial+' '+q.id);fs.writeSync(out,JSON.stringify({trial:q.trial,id:q.id,H})+'\n');}fs.closeSync(out);console.log('independent discovery '+lines.length+' packets PASS');
