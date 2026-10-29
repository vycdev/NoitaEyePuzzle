'use strict';
// Independent straightforward enumeration of maximal bijective windows; no detector import.
const fs=require('fs'),rl=require('readline');
function lcp(a,b){let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;}
function detect(S){
 const cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(v=>lcp(s,v)))), hits=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   const lo=Math.max(cuts[i],cuts[j]-off,0,-off),hi=Math.min(x.length,y.length-off);if(hi-lo<24)continue;
   let last=-1;
   for(let s=lo;s<hi;s++){
    let map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),distinct=0,ident=0,e=s;
    while(e<hi){const a=x[e],b=y[e+off];if((map[a]>=0&&map[a]!==b)||(rev[b]>=0&&rev[b]!==a))break;if(map[a]<0){map[a]=b;rev[b]=a;distinct++;}if(a===b)ident++;e++;}
    const L=e-s;
    if(e>last){if(L>=24&&4*ident<=L&&L-distinct>=3){const arrows=[];for(let a=0;a<83;a++)if(map[a]>=0)arrows.push([a,map[a]]);hits.push({i,j,start:s,end:e,other_start:s+off,other_end:e+off,offset:off,length:L,strength:L-distinct,distinct,literal_equalities:ident,arrows});}last=e;}
   }
  }
 }
 return hits;
}
(async()=>{let a=rl.createInterface({input:fs.createReadStream(process.argv[2]),crlfDelay:Infinity}),b=rl.createInterface({input:fs.createReadStream(process.argv[3]),crlfDelay:Infinity})[Symbol.asyncIterator](),n=0;for await(const line of a){let p=JSON.parse(line),q=JSON.parse((await b.next()).value);if(n<+process.argv[4]){const h=detect(p.S);if(JSON.stringify(h)!==JSON.stringify(q.H))throw Error('detector discrepancy '+n);n++;}else break;}console.log(JSON.stringify({status:'PASS',packets:n}));})();
