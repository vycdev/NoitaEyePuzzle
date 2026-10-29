'use strict';
const E=require('./encoders.cjs'),fs=require('fs'),path=require('path');
const arms=['SC3','BP4','OR4','PX4','DH4','RK0','CD4','DD4','CG8','CG8L','IS8','IS8L'],ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function* permutations(a,j=0){if(j===a.length){yield a.slice();return;}for(let i=j;i<a.length;i++){[a[i],a[j]]=[a[j],a[i]];yield*permutations(a,j+1);[a[i],a[j]]=[a[j],a[i]];}}
function words(A,n){if(!n)return [[]];return words(A,n-1).flatMap(w=>ids(A).map(a=>w.concat(a)));}
function relabel(x,p){return {...x,D:x.D.map(v=>p[v]),last:x.last<0?-1:p[x.last]};}
function template(A){return Array.from({length:32},(_,t)=>(t*t+Math.floor(t/3)+t)%A);}
function covariance(id,N,A){
 const k=E.toyKey(id,N,A),x=E.initial(k);let local=0,localBad=0,visited=0,bad=0,witness=null,shrinks=0,merges=0;
 for(const p of permutations(ids(N)))for(let a=0;a<A;a++){
  const y=relabel(x,p),l=E.step(k,x,a),r=E.step(k,y,a),lb=E.bank(k,l.x),rb=E.bank(k,r.x);local++;
  if(k.read.some(q=>p[lb[q]]!==rb[q]))localBad++;
 }
 if(N===6||['CG8','CG8L','IS8','IS8L'].includes(id)){
  const starts=words(A,2).map(w=>{let x=E.initial(k);for(const a of w)x=E.step(k,x,a).x;return {w,x};});
  // Fixed-action candidates commute with global face renaming. One relative
  // relabelling represents all N! identical visited-kernel outcomes exactly.
  const reduced=N!==6,perms=reduced?[ids(N)]:permutations(ids(N)),multiplicity=reduced?ids(N).reduce((s,_,i)=>s*(i+1),1):1;
  for(const p of perms)for(const left of starts)for(const right of starts){
   let l=left.x,r=relabel(right.x,p),f=new Map(),g=new Map(),conflict=false;const L=[],R=[];
   for(let t=0;t<32;t++){
    const a=template(A)[t],u=E.step(k,l,a),v=E.step(k,r,a);l=u.x;r=v.x;
    if(t<k.H)continue;L.push(u.c);R.push(v.c);
    if((f.has(u.c)&&f.get(u.c)!==v.c)||(g.has(v.c)&&g.get(v.c)!==u.c))conflict=true;
    f.set(u.c,v.c);g.set(v.c,u.c);
   }
   visited+=multiplicity;if(conflict){bad+=multiplicity;if(!witness)witness={permutation:p,left_prefix:left.w,right_prefix:right.w,L,R};}
  }
 }
 // Explicit small support-reduction and merger census under any ordered input pair.
 for(const p of permutations(ids(3)))for(let a=0;a<A;a++)for(let b=0;b<A;b++){
  let y={...x,D:p.concat(ids(N).slice(3))};const before=x.D.filter((v,i)=>v!==y.D[i]).length;
  const l=E.step(k,x,a).x,r=E.step(k,y,b).x,after=l.D.filter((v,i)=>v!==r.D[i]).length;
  if(after<before)shrinks++;if(before&&after===0)merges++;
 }
 return {N,A,local_cells:local,local_bank_mismatches:localBad,visited_template_cells:visited,visited_template_conflicts:bad,witness,support_shrink_cells:shrinks,deck_merger_cells:merges};
}
function registry(k,independent=false){
 const xs=[],map=new Map(),cache=[];
 function add(x){const s=JSON.stringify(x);if(map.has(s))return map.get(s);const j=xs.length;map.set(s,j);xs.push(x);cache.push([]);if(j>=1000000)throw Error('single-state million cap');return j;}
 const initial=add(E.initial(k));
 function tick(i,a){if(cache[i][a])return cache[i][a];const z=independent?require('./toy_inverse.cjs').step(k,xs[i],a):E.step(k,xs[i],a);const r={i:add(z.x),c:z.c};cache[i][a]=r;return r;}
 return {xs,initial,tick};
}
function dp(k,pattern,forced,independent=false){
 const reg=registry(k,independent),BASE=1000000;let d=new Map([[reg.initial*BASE+reg.initial,1n]]),den=1n,peak=1;
 for(let t=0;t<pattern.length;t++){
  const pairs=[];for(let a=0;a<k.read.length;a++)for(let b=0;b<k.read.length;b++)if((a!==b)===forced[t])pairs.push([a,b]);
  den*=BigInt(pairs.length);const out=new Map();
  for(const [pair,n] of d){const i=Math.floor(pair/BASE),j=pair%BASE;
   for(const[a,b] of pairs){const l=reg.tick(i,a),r=reg.tick(j,b);if(pattern[t]!==null&&(l.c===r.c)!==pattern[t])continue;const v=l.i*BASE+r.i;out.set(v,(out.get(v)||0n)+n);}
  }d=out;peak=Math.max(peak,d.size);if(d.size>3000000)throw Error('pair-state3million cap');
 }
 let num=0n,merge=0n;for(const[pair,n]of d){num+=n;const l=reg.xs[Math.floor(pair/BASE)],r=reg.xs[pair%BASE];if(same(l,r))merge+=n;}
 return {numerator:String(num),denominator:String(den),probability:Number(num)/Number(den),complete_state_merge_numerator:String(merge),peak_pair_states:peak,single_states:reg.xs.length};
}
function brute(k,pattern,forced){let numerator=0n,denominator=0n;
 function visit(t,l,r,live){if(t===pattern.length){denominator++;if(live)numerator++;return;}
  for(let a=0;a<k.read.length;a++)for(let b=0;b<k.read.length;b++)if((a!==b)===forced[t]){
   const u=require('./toy_inverse.cjs').step(k,l,a),v=require('./toy_inverse.cjs').step(k,r,b);visit(t+1,u.x,v.x,live&&(u.c===v.c)===pattern[t]);
  }
 }visit(0,E.initial(k),E.initial(k),true);return {numerator:String(numerator),denominator:String(denominator)};
}
function main(){
 const mode=process.argv[2],dst=process.argv[3],result=[];
 for(const id of arms){let rec={id};
  if(mode==='covariance')rec.cells=[[6,2],[7,3],[9,4]].map(([N,A])=>covariance(id,N,A));
  else if(mode==='probabilities'){
   const mask=[...Array(24).fill(true),...Array(4).fill(false),...Array(4).fill(true),...Array(4).fill(false),...Array(13).fill(true)],forced=mask.map(z=>!z);
   rec.cells=[];
   for(const[N,A]of [[6,2],[7,3],[9,4]]){
    const k=E.toyKey(id,N,A),full=dp(k,mask,forced),run=dp(k,[...Array(4).fill(null),...Array(13).fill(true)],[...Array(4).fill(true),...Array(13).fill(false)]);
    const check=dp(k,mask,forced,true);if(full.numerator!==check.numerator||full.denominator!==check.denominator)throw Error('full inverse mismatch');
    const run2=dp(k,[...Array(4).fill(null),...Array(13).fill(true)],[...Array(4).fill(true),...Array(13).fill(false)],true);if(run.numerator!==run2.numerator)throw Error('run inverse mismatch');
    rec.cells.push({N,A,mask:full,run13:run});
   }
   const k=E.toyKey(id,6,2),short=[true,true,false,true,false,true,true,true],fd=short.map(v=>!v),b=brute(k,short,fd),a=dp(k,short,fd);if(b.numerator!==a.numerator||b.denominator!==a.denominator)throw Error('brute mismatch');rec.independent_brute={...b,paths:256};
  }else throw Error('mode');
  result.push(rec);fs.writeFileSync(dst,JSON.stringify(result,null,2)+'\n');process.stderr.write(JSON.stringify({mode,arm:id,done:result.length})+'\n');
 }
}
if(require.main===module)main();module.exports={dp,brute,covariance};
