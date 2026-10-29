// Step141: frozen detector functions reused verbatim; local lcp only.
'use strict';
const fs=require('fs');
const R={lcp(a,b){let t=0;while(t<Math.min(a.length,b.length)&&a[t]===b[t])t++;return t;}};
function trimStarts(S){return S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>R.lcp(s,t))));}
function detect(S){
 // The original report removes c0, then each message's longest prefix in an earlier
 // message. Enumerate ALL ordered distinct pairs, all offsets, and two-sided
 // maximal bijective windows. Reversal copies remain in the raw receipt.
 const cuts=trimStarts(S),hits=[];
 for(let i=0;i<S.length;i++)for(let j=0;j<S.length;j++)if(i!==j){
  const x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   const lo=Math.max(cuts[i],cuts[j]-off,0,-off),hi=Math.min(x.length,y.length-off);if(hi-lo<24)continue;
   let e=lo,last=-1,distinct=0,ident=0,map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let s=lo;s<hi;s++){
    while(e<hi){const a=x[e],b=y[e+off];if((map[a]>=0&&map[a]!==b)||(rev[b]>=0&&rev[b]!==a))break;if(!cnt[a]){map[a]=b;rev[b]=a;distinct++;}cnt[a]++;ident+=a===b;e++;}
    const L=e-s,strength=L-distinct;
    if(e>last){if(L>=24&&4*ident<=L&&strength>=3){
     const arrows=Array.from(map, (v,k)=>[k,v]).filter(([k,v])=>v>=0);
     hits.push({i,j,start:s,end:e,other_start:s+off,other_end:e+off,offset:off,length:L,strength,distinct,literal_equalities:ident,arrows});
    }last=e;}
    const a=x[s],b=y[s+off];cnt[a]--;ident-=a===b;if(!cnt[a]){map[a]=-1;rev[b]=-1;distinct--;}
   }
  }
 }
 return {cuts,hits,canonical:hits.filter(h=>h.i<h.j)};
}

const [src,dst]=process.argv.slice(2);
const fd=fs.openSync(dst,'wx');
let done=0;
for(const line of fs.readFileSync(src,'utf8').trim().split('\n')){
 const p=JSON.parse(line),z=detect(p.S);
 fs.writeSync(fd,JSON.stringify({id:p.id,trial:p.trial,H:z.canonical,cuts:z.cuts})+'\n');
 if(++done%32===0)process.stderr.write(JSON.stringify({detected:done})+'\n');
}
fs.closeSync(fd);
