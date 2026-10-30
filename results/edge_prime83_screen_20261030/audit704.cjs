'use strict';
// Literal reconstruction: rebuild maps for each proposed left boundary.
const fs=require('fs'),P=require('./physical704.cjs');
const stable=x=>JSON.stringify(x,(key,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
function literal(S){
 const cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>P.lcp(s,t)))),H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let off=1-S[i].length;off<S[j].length;off++){
  const lo=Math.max(0,-off,cuts[i],cuts[j]-off),hi=Math.min(S[i].length,S[j].length-off);if(hi-lo<24)continue;
  for(let left=lo;left<=hi-24;left++){
   const f=new Map(),g=new Map();let right=left,equal=0;
   while(right<hi){let a=S[i][right],b=S[j][right+off];if(f.has(a)&&f.get(a)!==b||g.has(b)&&g.get(b)!==a)break;f.set(a,b);g.set(b,a);equal+=+(a===b);right++;}
   const length=right-left;if(length<24||4*equal>length||length-f.size<3)continue;
   if(left>lo){let a=S[i][left-1],b=S[j][left-1+off];if((!f.has(a)||f.get(a)===b)&&(!g.has(b)||g.get(b)===a))continue;}
   H.push({i,j,start:left,end:right,other_start:left+off,other_end:right+off,offset:off,length,strength:length-f.size,distinct:f.size,literal_equalities:equal,arrows:[...f].sort((a,b)=>a[0]-b[0])});
  }
 }
 return H;
}
function run(src,dst){const packets=fs.readFileSync(src,'utf8').trim().split('\n').map(JSON.parse),out=[];for(const p of packets){if(p.status!=='SUCCESS')continue;const H=literal(p.S);if(stable(H)!==stable(p.H))throw Error('literal discovery mismatch '+p.trial+'/'+p.id);out.push({trial:p.trial,id:p.id,H});}fs.writeFileSync(dst,JSON.stringify(out)+'\n');}
module.exports={literal};if(require.main===module)run(...process.argv.slice(2));
