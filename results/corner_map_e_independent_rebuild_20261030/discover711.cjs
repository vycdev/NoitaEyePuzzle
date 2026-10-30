'use strict';
// Standalone maximal partial-bijection windows. No producer imports.
const fs=require('fs'), readline=require('readline');
function common(a,b){let k=0;while(k<a.length&&k<b.length&&a[k]===b[k])k++;return k;}
function scan(S){
 const cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>common(a,b)))); const H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const A=S[i],B=S[j];
  for(let d=1-A.length;d<B.length;d++){
   const lo=Math.max(cuts[i],cuts[j]-d,0,-d),hi=Math.min(A.length,B.length-d);
   if(hi-lo<24)continue;
   const f=new Map(),g=new Map(),n=new Map(); let stop=lo,previous=-1,eq=0;
   for(let start=lo;start<hi;start++){
    while(stop<hi){let x=A[stop],y=B[stop+d];if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break;
     f.set(x,y);g.set(y,x);n.set(x,(n.get(x)||0)+1);eq+=+(x===y);stop++;
    }
    const length=stop-start;
    if(stop!==previous&&length>=24&&eq*4<=length&&length-f.size>=3){
     const arrows=Array.from(f.entries()).sort((a,b)=>a[0]-b[0]);
     H.push({i,j,start,end:stop,other_start:start+d,other_end:stop+d,offset:d,length,strength:length-f.size,distinct:f.size,literal_equalities:eq,arrows});
    }
    previous=stop; const x=A[start],y=B[start+d],count=n.get(x)-1;
    if(count===0){n.delete(x);f.delete(x);g.delete(y)}else n.set(x,count);eq-=+(x===y);
   }
  }
 }
 return H;
}
function slow(S){
 const cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>common(a,b))));const found=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let d=1-S[i].length;d<S[j].length;d++){
  const lo=Math.max(cuts[i],cuts[j]-d,0,-d),hi=Math.min(S[i].length,S[j].length-d);let prior=-1;
  for(let left=lo;left+24<=hi;left++){
   const f=new Map(),inv=new Map();let right=left,eq=0;
   while(right<hi){const x=S[i][right],y=S[j][right+d];if((f.has(x)&&f.get(x)!==y)||(inv.has(y)&&inv.get(y)!==x))break;f.set(x,y);inv.set(y,x);eq+=+(x===y);right++}
   const length=right-left;
   if(right!==prior&&length>=24&&4*eq<=length&&length-f.size>=3)found.push({i,j,start:left,end:right,other_start:left+d,other_end:right+d,offset:d,length,strength:length-f.size,distinct:f.size,literal_equalities:eq,arrows:[...f.entries()].sort((a,b)=>a[0]-b[0])});
   prior=right;
  }
 }
 return found;
}
function controls(){
 const a=Array.from({length:32},(_,i)=>i%9),b=a.map(x=>(x+1)%9);
 const h=scan([a,b]);if(!h.some(x=>x.start===0&&x.other_start===0&&x.length===32))throw Error('planted window');
 if(JSON.stringify(h)!==JSON.stringify(slow([a,b])))throw Error('slow mismatch');
 if(scan([a,a]).some(x=>x.offset===0))throw Error('opening exclusion');
 if(scan([a.slice(0,23),b.slice(0,23)]).length)throw Error('minimum length');
 const c=b.slice();c[20]=90;if(JSON.stringify(scan([a,c]))!==JSON.stringify(slow([a,c])))throw Error('conflict');
 return {planted:true,opening:true,minimum:true,conflict:true};
}
async function main(){
 if(process.argv[2]==='controls'){console.log(JSON.stringify(controls()));return}
 const input=process.argv[2],output=process.argv[3],slowMode=process.argv[4]==='slow';const fd=fs.openSync(output,'w');let n=0;
 for await(const line of readline.createInterface({input:fs.createReadStream(input),crlfDelay:Infinity})){
  const p=JSON.parse(line);fs.writeSync(fd,JSON.stringify({trial:p.trial,id:p.id,H:(slowMode?slow:scan)(p.S)})+'\n');n++;
 }
 fs.closeSync(fd);console.log(JSON.stringify({packets:n,slow:slowMode}));
}
main().catch(e=>{console.error(e.stack);process.exitCode=1});
