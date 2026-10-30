'use strict';
// Logical lock instruments, no population statistics or Eye inputs.
const M=require('./machines701.cjs'),B=require('./second701.cjs');
function words(A,max){let out=[[]],level=[[]];for(let d=1;d<=max;d++){let next=[];for(const w of level)for(let a=0;a<A;a++)next.push(w.concat(a));out.push(...next);level=next;}return out;}
function partitionLock(actions,n){
 let label=Array(n).fill(0),found=null,cases=0;
 function test(k){if(k===1||k===n)return;cases++;
  for(const u of actions){let image=Array(k).fill(-1),used=new Set();for(let x=0;x<n;x++){const a=label[x],b=label[u[x]];if(image[a]>=0&&image[a]!==b)return;image[a]=b;}for(const y of image){if(used.has(y))return;used.add(y);}}
  if(!found)found=label.slice();
 }
 function visit(i,high){if(i===n){test(high+1);return;}for(let a=0;a<=high+1;a++){label[i]=a;visit(i+1,Math.max(high,a));}}
 visit(1,0);return {locked:!!found,partition:found,partitions_checked:cases};
}
function preserves(actions,partition){
 return actions.every(u=>{let image=new Map(),used=new Set();for(let x=0;x<u.length;x++){const a=partition[x],b=partition[u[x]];if(image.has(a)&&image.get(a)!==b)return false;image.set(a,b);}for(const b of image.values()){if(used.has(b))return false;used.add(b);}return true;});
}
function periodicLock(k,fn){
 // Explicit finite words are witnesses that each phase can emit every label.
 const support=Array.from({length:12},(_,i)=>Array.from({length:i+1},()=>new Set()));
 for(const motif of words(Math.min(k.A,3),8).filter(w=>w.length)){
  const w=Array.from({length:144},(_,t)=>motif[t%motif.length]),S=fn(k,w);
  for(let t=0;t<S.length;t++)for(let p=1;p<=12;p++)support[p-1][t%p].add(S[t]);
  if(support.every(v=>v.every(s=>s.size===k.n)))break;
 }
 const bad=[];support.forEach((ss,j)=>ss.forEach((s,r)=>{if(s.size<k.n)bad.push({p:j+1,residue:r,size:s.size,labels:[...s].sort((a,b)=>a-b)});}));
 return {locked:bad.length>0,deficient:bad,complete_witnesses:support.every(v=>v.every(s=>s.size===k.n))};
}
function scalarGenerators(k){return [M.ids(k.n).map(x=>(x+1)%k.n)];}
function arm(k){
 const block=partitionLock(k.actions||scalarGenerators(k),k.n),periodic=periodicLock(k,(k,w)=>M.codec(k,w).out);
 return {id:k.id,N:k.n,A:k.A,block,periodic,barred:block.locked||periodic.locked};
}
module.exports={words,partitionLock,periodicLock,arm,preserves};
