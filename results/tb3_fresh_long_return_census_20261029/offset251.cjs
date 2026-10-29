'use strict';
const fs=require('fs'),readline=require('readline');
function brute(S){
 let cuts=S.map((a,i)=>Math.max(0,...S.slice(0,i).map(b=>{let k=0;while(k<Math.min(a.length,b.length)&&a[k]===b[k])k++;return k}))),H=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let a=S[i],b=S[j];for(let delta=1-a.length;delta<b.length;delta++){
   let begin=Math.max(cuts[i],cuts[j]-delta,0,-delta),end=Math.min(a.length,b.length-delta),prev=-1;if(end-begin<24)continue;
   for(let left=begin;left<=end-24;left++){
    let f=new Map(),g=new Map(),eq=0,right=left;
    while(right<end){let x=a[right],y=b[right+delta];if((f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x))break;f.set(x,y);g.set(y,x);eq+=x===y;right++}
    let len=right-left;if(right!==prev&&len>=24&&eq*4<=len&&len-f.size>=3){let arrows=[...f].sort((x,y)=>x[0]-y[0]);H.push({i,j,start:left,end:right,other_start:left+delta,other_end:right+delta,offset:delta,length:len,strength:len-f.size,distinct:f.size,literal_equalities:eq,arrows})}prev=right;
   }
  }
 }
 let sets={};for(let h of H)(sets[h.i+','+h.j]??=new Set()).add(h.offset);return {max_offsets:Math.max(0,...Object.values(sets).map(s=>s.size)),H};
}
async function main(){let [src,dst]=process.argv.slice(2),out=fs.openSync(dst,'wx'),n=0;for await(let line of readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity})){let r=JSON.parse(line);fs.writeSync(out,JSON.stringify({identity:r.uid,...brute(r.S)})+'\n');n++}fs.writeSync(out,JSON.stringify({footer:n})+'\n');fs.closeSync(out)}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1});module.exports={brute};
