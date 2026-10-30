'use strict';
// New coupling/trace adapter; the reference source is never edited.
const fs=require('fs'),crypto=require('crypto'),vm=require('vm'),path=require('path');
const D=__dirname,DEP=path.join(D,'generated/deps');
const source=fs.readFileSync(DEP+'/results/marathon31_delayed_commit_20261030/block_null.cjs','utf8');
const detector=require(DEP+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function hash(x){return crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');}
function rng(trial,id,state=null){let s=state===null?crypto.createHash('sha256').update(JSON.stringify([370000000,'block-null',trial,id])).digest().readUInt32LE(0):state;const calls=[];
 return {calls,state:()=>s>>>0,clone:()=>rng(trial,id,s>>>0),below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;const v=Math.floor(((t^t>>>14)>>>0)/4294967296*n);calls.push([n,v]);return v;}};}
function hist(s){const h=Array(83).fill(0);for(const a of s)h[a]++;return h;}
function masks(p){const {S,H}=p;const lcp=(a,b)=>{let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;};
 const opening=S.map((s,i)=>Math.max(0,...S.filter((_,j)=>j!==i).map(t=>lcp(s,t))));
 const fixed=S.map((s,i)=>s.map((_,t)=>t<=opening[i])),block=S.map(s=>s.map(()=>false));
 for(const h of H)for(let t=0;t<h.length;t++){block[h.i][h.start+t]=true;block[h.j][h.other_start+t]=true;}
 const must=new Set();for(let i=0;i<S.length;i++)for(let t=0;t<S[i].length;t++)if(fixed[i][t]&&block[i][t])must.add(S[i][t]);
 return {fixed,block,must,total:S.map(hist),opening};}
function bases(p,m,P){const T=p.S.map((s,i)=>s.map((v,t)=>m.fixed[i][t]?v:m.block[i][t]?P[v]:null));
 for(let i=0;i<T.length;i++){const remain=m.total[i].slice();for(const a of T[i])if(a!==null)remain[a]--;if(remain.some(n=>n<0)||T[i].some((a,t)=>t&&a!==null&&T[i][t-1]!==null&&a===T[i][t-1]))return null;}return T;}
function completion(p,m,P,r,cap=100000){const T=bases(p,m,P),attempts=[];let free_count=0;
 for(let i=0;i<T.length;i++){const remain=m.total[i].slice(),free=[];for(let t=0;t<T[i].length;t++)if(T[i][t]===null)free.push(t);else remain[T[i][t]]--;
  const pool=[];remain.forEach((n,a)=>{for(let j=0;j<n;j++)pool.push(a);});free_count+=free.length;let good=false;
  for(let attempt=1;attempt<=cap;attempt++){const v=pool.slice();for(let j=v.length-1;j>0;j--){const t=r.below(j+1);[v[j],v[t]]=[v[t],v[j]];}
   const out=T[i].slice();free.forEach((t,j)=>out[t]=v[j]);if(out.every((a,t)=>!t||a!==out[t-1])){T[i]=out;attempts.push(attempt);good=true;break;}}
  if(!good)return {status:'FAIL',S:null,attempts,failed_body:i,failed_attempts:cap,free_positions:free_count};
 }return {status:'SUCCESS',S:T,attempts,failed_body:null,failed_attempts:0,free_positions:free_count};}
function reference(p,h,seedId,config=null){const r=rng(p.trial,seedId),m={exports:{}};let s=source.replaceAll('2048',String(h));
 if(config)s=s.replaceAll('100000',String(config.cap));
 vm.runInNewContext(s,{module:m,require(name){if(name!=='./encoders.cjs')throw Error(name);return {rng:()=>r};}});
 let result=null,error=null;try{result=m.exports.draw(p);}catch(e){error=e.message;}
 return {result,error,calls:r.calls,state:r.state()};}
function coupled(p,stream,horizons=[512,2048,8192,32768]){const seedId='602:budget:stream:'+stream,r=rng(p.trial,seedId),initial_state=r.state(),m=masks(p);let P=ids(83),at=0;
 const ticks={accepted:0,self:0,must:0,rejected:0},outputs=[];const completion_traces=[];
 for(const h of horizons){for(;at<h;at++){const a=r.below(83),b=r.below(83);if(a===b){ticks.self++;continue;}if(m.must.has(a)||m.must.has(b)){ticks.must++;continue;}
   const C=P.slice();[C[a],C[b]]=[C[b],C[a]];if(bases(p,m,C)){P=C;ticks.accepted++;}else ticks.rejected++;}
  const cr=r.clone(),placement_state=r.state(),z=completion(p,m,P.slice(),cr),ref=reference(p,h,seedId);
  if(!same(ref.calls,r.calls.concat(cr.calls))||ref.state!==cr.state())throw Error('from-start call continuation mismatch');
  if(z.status==='SUCCESS'){
   if(ref.error||!same(ref.result.S,z.S)||!same(ref.result.null_receipt.P,P)||ref.result.null_receipt.accepted!==ticks.accepted||!same(ref.result.null_receipt.attempts,z.attempts)||ref.result.null_receipt.free_positions!==z.free_positions)throw Error('from-start original mismatch');
  }else if(ref.error!=='block-null rejection cap')throw Error('FAIL mismatch');
  const out={trial:p.trial,family:p.id,language:p.language,book:p.book,stream,h,seed_id:seedId,initial_state,placement_state,completion_state:cr.state(),P:P.slice(),ticks:{...ticks},...z,H:z.S?detector.detect(z.S).H:null,
   from_start_verified:true,placement_calls:2*h,completion_calls:cr.calls.length,placement_trace_hash:hash(r.calls),completion_trace_hash:hash(cr.calls),packet_hash:z.S?hash(z.S):null};outputs.push(out);
  completion_traces.push({h,calls:cr.calls});
 }
 return {outputs,trace:{trial:p.trial,family:p.id,stream,seed_id:seedId,initial_state,placement:r.calls,completion:completion_traces}};}
function run(src,dst,traceDst,deadline){const originals=fs.readFileSync(src,'utf8').trim().split('\n').map(JSON.parse),o=fs.openSync(dst,'wx'),t=fs.openSync(traceDst,'wx');
 for(const p of originals)for(let stream=0;stream<4;stream++){if(Date.now()/1000>=+deadline)throw Error('deadline');const z=coupled(p,stream);for(const row of z.outputs)fs.writeSync(o,JSON.stringify(row)+'\n');fs.writeSync(t,JSON.stringify(z.trace)+'\n');process.stderr.write(JSON.stringify({trial:p.trial,family:p.id,stream})+'\n');}
 fs.closeSync(o);fs.closeSync(t);}
module.exports={rng,hist,masks,bases,completion,reference,coupled,hash,detector};
if(require.main===module)run(...process.argv.slice(2));
