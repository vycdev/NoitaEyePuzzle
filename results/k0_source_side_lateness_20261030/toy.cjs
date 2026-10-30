'use strict';
// Finite legal K0 actions, no production corpus or Eye data imports.
const fs=require('fs'),E=require('./encoders.cjs'),ids=n=>Array.from({length:n},(_,i)=>i);
function permutations(a){if(a.length===0)return [[]];let z=[];for(let j=0;j<a.length;j++)for(const tail of permutations(a.filter((_,k)=>k!==j)))z.push([a[j],...tail]);return z;}
function key(N,A,r,legal){return {deck:ids(N),read:ids(A),actions:ids(A).map(a=>legal[a][r.below(legal[a].length)])};}
function gather(k,seq){let d=k.deck.slice(),out=[];for(const a of seq){out.push(d[k.read[a]]);d=k.actions[a].map(p=>d[p]);}return {out,d};}
function scatter(k,seq){let loc=ids(k.deck.length),out=[];for(const a of seq){out.push(loc.indexOf(k.read[a]));const inv=ids(loc.length);k.actions[a].forEach((p,j)=>inv[p]=j);loc=loc.map(p=>inv[p]);}return out;}
function fixedGap(k,g,r){const left=[0,0],right=[0,1];for(let j=0;j<g;j++){const a=r.below(k.read.length);let b=r.below(k.read.length-1);if(b>=a)b++;left.push(a);right.push(b);}const x=gather(k,left),y=gather(k,right);return {left,right,x,y};}
function law(k,z,g){
 const N=k.deck.length,A=k.read.length;let f=z.x.d.map((v,p)=>+(v===z.y.d[p])),rho=ids(N).map(p=>k.read.includes(p)?1/A:0),R=Array(32).fill(0);
 for(let L=1;L<=g&&L<=32;L++)R[L-1]=+(z.x.out[1+L]===z.y.out[1+L]);
 for(let L=g+1;L<=32;L++){
  R[L-1]=f.reduce((s,x,p)=>s+x*rho[p],0);
  // f_new(p)=mean_a f(U_a(p)); exactly the shared-input transfer operator.
  f=ids(N).map(p=>k.actions.reduce((s,U)=>s+f[U[p]],0)/A);
 }
 return R;
}
function simulator(k,z,g,r,reps){let R=Array(32).fill(0),support=0,fullsupport=0,ticks=0;
 for(let rep=0;rep<reps;rep++){
  const word=ids(64).map(()=>r.below(k.read.length)),s=gather(k,z.left.concat(word)).out,t=gather(k,z.right.concat(word)).out;
  for(let L=1;L<=32;L++)R[L-1]+=+(s[1+L]===t[1+L]);
  const start=2+g;support+=new Set(s.slice(start,start+Math.max(0,32-g))).size;fullsupport+=new Set(s.slice(start,start+64)).size;ticks+=2*s.length;
 }
 return {R:R.map(x=>x/reps),support:support/reps,fullsupport:fullsupport/reps,ticks};
}
const out=process.argv[2],result={formula:'R_L=B_L for L<s; R_L=f_s^T M^(L-s) rho for L>=s; mixtures sum over Q(s). E8=sum(R_1..R_8)/sum(R_1..R_32).',assumptions:'One final common run, iid common letters with known rho, supplied legal key/boundary agreement vector f; Q alone does not determine f or the read-path transfer M. The formula predicts a pooled ratio of expectations, not the mean of dependent packet ratios.',cells:[],controls:{},witness:null};
let totalTicks=0;
for(const N of [5,6,7])for(const A of [2,3,4]){
 const perms=permutations(ids(N)),legal=ids(A).map(a=>perms.filter(U=>ids(A).every(p=>U[p]!==a)));
 for(const g of [0,3,9,17]){
  let predicted=Array(32).fill(0),measured=Array(32).fill(0),support=0,fullsupport=0;
  for(let n=0;n<256;n++){
   const r=E.rng('toy-heldout',N,A,g,n),k=key(N,A,r,legal),z=fixedGap(k,g,r),p=law(k,z,g),v=simulator(k,z,g,E.rng('independent-simulation',N,A,g,n),128);
   for(let j=0;j<32;j++){predicted[j]+=p[j];measured[j]+=v.R[j];}support+=v.support;fullsupport+=v.fullsupport;totalTicks+=v.ticks;
  }
  const ratio=x=>x.slice(0,8).reduce((s,v)=>s+v,0)/x.reduce((s,v)=>s+v,0),p=ratio(predicted),m=ratio(measured);
  result.cells.push({N,A,gap:g,banks:256,suffix_draws_per_bank:128,Q_start:g+1,predicted_E8:p,measured_E8:m,absolute_error:Math.abs(p-m),predicted_counts:predicted.map(x=>x/256),measured_counts:measured.map(x=>x/256),support_first32:support/256,support_64:fullsupport/256});
 }
 process.stderr.write(JSON.stringify({N,A,complete:true})+'\n');
}
// All 72^2 legal action banks at N5/A2, all binary words through length 5.
const N=5,A=2,perms=permutations(ids(N)),legal=ids(A).map(a=>perms.filter(U=>ids(A).every(p=>U[p]!==a)));let keys=0,paths=0,maxDifference=0;
for(const U of legal[0])for(const V of legal[1]){
 const k={deck:ids(N),read:[0,1],actions:[U,V]};keys++;
 for(let mask=0;mask<32;mask++){const seq=ids(5).map(j=>(mask>>j)&1);const x=gather(k,seq).out,y=scatter(k,seq);if(JSON.stringify(x)!==JSON.stringify(y))throw Error('physical');if(x.some((v,j)=>j&&v===x[j-1]))throw Error('double');paths++;}
 const words=[Array(32).fill(0),ids(32).map(j=>j%2)],stats=words.map(w=>{const x=gather(k,[0,0,...w]).out,y=gather(k,[0,1,...w]).out,R=ids(32).map(j=>+(x[j+2]===y[j+2])),s=R.reduce((a,b)=>a+b,0);return {R,S2:s,E8:s?R.slice(0,8).reduce((a,b)=>a+b,0)/s:null};});
 if(stats.every(s=>s.E8!==null)&&Math.abs(stats[0].E8-stats[1].E8)>maxDifference){maxDifference=Math.abs(stats[0].E8-stats[1].E8);result.witness={key:k,words,stats,Q_both:'one common run starts at lag1 forever',E8_difference:maxDifference};}
}
result.controls={exhaustive_keys:keys,exhaustive_words_per_key:32,independent_physical_paths:paths,all_action_permutation_counts:{N5A2:legal.map(x=>x.length)},same_Q_counterexample:maxDifference>.1};
result.ticks=totalTicks;result.maximum_heldout_error=Math.max(...result.cells.map(c=>c.absolute_error));result.kernel_pass=result.maximum_heldout_error<=.05;result.Q_only_sufficient=false;
fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');
