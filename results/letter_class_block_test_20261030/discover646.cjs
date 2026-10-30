'use strict';
// Independent interval sweep: extend a bijection independently from each start.
const fs=require('fs');
function scan(B,minimum=24,minStrength=3){
 const cuts=B.map((s,i)=>{let best=0;for(let j=0;j<i;j++){let k=0;while(k<Math.min(s.length,B[j].length)&&s[k]===B[j][k])k++;best=Math.max(best,k)}return best}); let H=[];
 for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){
  const A=B[i],C=B[j];
  for(let d=1-A.length;d<C.length;d++){
   const lo=Math.max(0,-d,cuts[i],cuts[j]-d),hi=Math.min(A.length,C.length-d);let lastEnd=-1;
   if(hi-lo<minimum)continue;
   for(let start=lo;start<hi;start++){
    let f=new Map(),r=new Map(),end=start,eq=0;
    while(end<hi){let a=A[end],b=C[end+d];if(f.has(a)&&f.get(a)!==b||r.has(b)&&r.get(b)!==a)break;f.set(a,b);r.set(b,a);eq+=a===b;end++}
    const n=end-start;
    if(end!==lastEnd && n>=minimum && n-f.size>=minStrength && eq*4<=n){H.push({i,j,start,end,other_start:start+d,other_end:end+d,offset:d,length:n,strength:n-f.size,distinct:f.size,literal_equalities:eq,arrows:[...f].sort((a,b)=>a[0]-b[0])})}
    lastEnd=end;
   }
  }
 }
 return {cuts,H};
}
if(process.argv[2]==='small'){
 const vm=require('vm'), text=fs.readFileSync(__dirname+'/detector.cjs','utf8'); let m={exports:{}}; vm.runInNewContext(text.replaceAll('24','3').replace('size-kinds>=3','size-kinds>=1'),{require,module:m,exports:m.exports,process:{argv:[]},console});
 let cases=0;
 for(let x=0;x<64;x++)for(let y=0;y<64;y++){
  const a=Array.from({length:6},(_,i)=>(x>>i)&1),b=Array.from({length:6},(_,i)=>(y>>i)&1);
  for(let l=0;l<6;l++)for(let end=l;end<=6;end++){
   let pattern=true;for(let p=l;p<end;p++)for(let q=l;q<p;q++)if((a[p]===a[q])!==(b[p]===b[q]))pattern=false;
   let f=new Map(),r=new Map(),mapping=true;for(let k=l;k<end;k++){if(f.has(a[k])&&f.get(a[k])!==b[k]||r.has(b[k])&&r.get(b[k])!==a[k])mapping=false;f.set(a[k],b[k]);r.set(b[k],a[k])}
   if(pattern!==mapping)throw Error('equality pattern mismatch');
  }
  if(JSON.stringify(scan([a,b],3,1))!==JSON.stringify(m.exports.detect([a,b])))throw Error('short span discovery mismatch'); cases++;
 }
 console.log(JSON.stringify({pairs:cases,status:'PASS'}));
}else{const inp=JSON.parse(fs.readFileSync(process.argv[2]));fs.writeFileSync(process.argv[3],JSON.stringify(inp.map(x=>scan(x.S))))}
