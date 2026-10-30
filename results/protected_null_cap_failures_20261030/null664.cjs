'use strict';
// Frozen block-null principles generalized to this packet's synthetic isomorphs.
// Preserve openings/fork sites, every detected block kernel, per-body histograms,
// and no doubles. Common block-label permutation plus residual position shuffle.
const E=require('./encoders.cjs'),ids=n=>Array.from({length:n},(_,i)=>i),OPEN=[24,24,24,5,9,5,20,20,20];
function shuffle(x,r){x=x.slice();for(let j=x.length-1;j>0;j--){let t=r.below(j+1);[x[j],x[t]]=[x[t],x[j]];}return x;}
function histogram(s){const q=Array(83).fill(0);for(const a of s)q[a]++;return q;}
function draw(packet){
 const {S,H}=packet,raw=E.rng('block-null',packet.trial,packet.id),trace=require('crypto').createHash('sha256'); let calls=0; const r={below(n){const v=raw.below(n);calls++;trace.update(n+':'+v+';');return v;}}; const started=process.hrtime.bigint(); const bodyStats=[];
 const lcp=(a,b)=>{let t=0;while(t<Math.min(a.length,b.length)&&a[t]===b[t])t++;return t;};
 const opening=S.map((s,i)=>Math.max(0,...S.filter((_,j)=>j!==i).map(t=>lcp(s,t))));
 const fixed=S.map((s,i)=>s.map((_,t)=>t<=opening[i])),block=S.map(s=>s.map(()=>false)),total=S.map(histogram);
 for(const h of H)for(let t=0;t<h.length;t++){block[h.i][h.start+t]=true;block[h.j][h.other_start+t]=true;}
 const must=new Set();for(let i=0;i<9;i++)for(let t=0;t<S[i].length;t++)if(block[i][t]&&fixed[i][t])must.add(S[i][t]);
 let P=ids(83),accepted=0;
 function bases(P){const T=S.map((s,i)=>s.map((v,t)=>fixed[i][t]?v:block[i][t]?P[v]:null));
  for(let i=0;i<9;i++){
   const remain=total[i].slice();for(const a of T[i])if(a!==null)remain[a]--;if(remain.some(n=>n<0))return null;
   if(T[i].some((a,t)=>t&&a!==null&&T[i][t-1]!==null&&a===T[i][t-1]))return null;
  }return T;
 }
 // Same symmetric random-transposition proposal, feasibility-conditioned.
 for(let j=0;j<2048;j++){
  const a=r.below(83),b=r.below(83);if(a===b||must.has(a)||must.has(b))continue;
  const C=P.slice();[C[a],C[b]]=[C[b],C[a]];if(bases(C)){P=C;accepted++;}
 }
 const T=bases(P),attempts=[];let free_count=0;
 for(let i=0;i<9;i++){
  const remain=total[i].slice(),free=[];for(let t=0;t<T[i].length;t++)if(T[i][t]===null)free.push(t);else remain[T[i][t]]--;
  const bodyStart=process.hrtime.bigint(); const pool=[];remain.forEach((n,a)=>{for(let j=0;j<n;j++)pool.push(a);});free_count+=free.length;
  let good=false;
  for(let attempt=1;attempt<=100000;attempt++){
   const v=shuffle(pool,r),out=T[i].slice();free.forEach((t,j)=>out[t]=v[j]);
   if(out.every((a,t)=>!t||a!==out[t-1])){T[i]=out;attempts.push(attempt);bodyStats.push({body:i,free:free.length,protected:T[i].length-free.length,attempts:attempt,seconds:Number(process.hrtime.bigint()-bodyStart)/1e9});good=true;break;}
  }if(!good){bodyStats.push({body:i,free:free.length,protected:T[i].length-free.length,attempts:100000,seconds:Number(process.hrtime.bigint()-bodyStart)/1e9,residual:remain.filter(n=>n>0).sort((a,b)=>b-a)});const e=Error('block-null rejection cap');e.receipt={proposals:2048,accepted,attempts:attempts.concat([100000]),failed_body:i,P};e.instrument={calls,trajectory:trace.digest('hex'),seconds:Number(process.hrtime.bigint()-started)/1e9,bodyStats};throw e;}
 }
 for(let i=0;i<9;i++){
  if(JSON.stringify(histogram(S[i]))!==JSON.stringify(histogram(T[i])))throw Error('null histogram');
  for(let t=0;t<S[i].length;t++)if(fixed[i][t]&&T[i][t]!==S[i][t])throw Error('null opening');
 }
 for(const h of H)for(const [body,start]of [[h.i,h.start],[h.j,h.other_start]])for(let t=0;t<h.length;t++)if(T[body][start+t]!==P[S[body][start+t]])throw Error('null block');
 return {instrument:{calls,trajectory:trace.digest('hex'),seconds:Number(process.hrtime.bigint()-started)/1e9,bodyStats},S:T,null_receipt:{method:'synthetic detected blocks, frozen common-label block permutation + histogram-conditioned residual shuffle;2048 feasible transposition proposals, not a mixing-certified stationary sample',P,accepted,proposals:2048,free_positions:free_count,attempts,protected_blocks:H.length,changed:S.reduce((s,row,i)=>s+row.filter((a,t)=>T[i][t]!==a).length,0)}};
}
module.exports={draw};
