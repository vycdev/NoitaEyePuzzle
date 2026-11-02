'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),P='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030',M=require(P+'/machine740.cjs'),V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030',TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
// 788's exact cycle order, changing its root to the task's literal site 0.
function order(S){let seen=new Set(),out=[],cycles=[];for(const root of ids(S.length)){if(seen.has(root))continue;let c=[],v=root;do{seen.add(v);c.push(v);out.push(v);v=S[v];}while(v!==root);cycles.push(c);}return {out,cycles};}
function supports(b,law){
 const o=order(b.S),R=new Set(b.read),F=new Set(b.regionF),N=new Set(b.regionN),P=o.out.filter(p=>R.has(p)&&R.has(b.S[p]));
 let WF=[];
 if(law==='K0P'){
  let w=new Set(P);for(const p of o.out)if(F.has(p)&&w.size<Math.max(P.length,14))w.add(p);
  WF=o.out.filter(p=>w.has(p));
 }else{
  // Circular arc in the F-filtered canonical order, including multicycle frames.
  let w=new Set(),cyc=o.out.filter(p=>F.has(p)),best=null;
  for(let start=0;start<cyc.length;start++){
   let have=new Set(),arc=[];for(let j=0;j<cyc.length;j++){let p=cyc[(start+j)%cyc.length];arc.push(p);if(P.includes(p))have.add(p);if(have.size===P.length){if(P.length&&(!best||arc.length<best.length))best=arc.slice();break;}}
  }if(best)for(const p of best)w.add(p);
  // 794 requires both pools >=2 on every branch. A zero/single-P boundary is
  // padded by the earliest F sites (never outcome dependent).
  for(const p of o.out)if(F.has(p)&&w.size<2)w.add(p);
  WF=o.out.filter(p=>w.has(p));
 }
 return {WF,WN:o.out.filter(p=>N.has(p)).slice(0,13),P,order:o.out,cycles:o.cycles,root:0,law,outcome_selected:false};
}
function build(b,trial,law){
 const dial=supports(b,law),WF=dial.WF,WN=dial.WN,W=WF.concat(WN),r=Core.rng('core8',trial),k={...b,id:law,actions:[],core_pairs:[],core_attempts:[]},crosses=[];
 for(let a=0;a<b.read.length;a++){
  let U,T,ps,attempt=0,draws=[];
  do{if(++attempt>100000)return {not_built:true,reason:'core8 cap',letter:a,trial,attempt,dial,accepted_attempts:k.core_attempts};
   T=ids(83);ps=[];draws=[];
   for(let j=0;j<8;j++){
    const x=W[r.below(W.length)],cross=r.below(1e9)/1e9<.015673386,pool=WF.includes(x)?(cross?WN:WF):(cross?WF:WN),ys=pool.filter(y=>y!==x),y=ys[r.below(ys.length)];
    ps.push([x,y]);draws.push(cross);[T[x],T[y]]=[T[y],T[x]];
   }U=T.map(p=>b.S[p]);
  }while(b.read.some(p=>U[p]===b.read[a]));
  k.actions.push(U);k.core_pairs.push(ps);k.core_attempts.push(attempt);crosses.push(draws);
 }
 dial.sizes=[WF.length,WN.length];dial.crosses=crosses;
 const z=M.key('K0',k,b.read.length,trial);z.id=law;z.dial=dial;return z;
}
function main(src,dst,pins){
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(const q of jobs){
  const base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),keys={};
  if(!q.support_only){const core=Core.key('RA12',base,q.trial);for(const a of ['K0','R_6_3','IRREG_R6_3'])keys[a]=M.key(a,core,q.A,q.trial);}
  keys.K0P=build(base,q.trial,'K0P');if(q.pc)keys.K0PC=build(base,q.trial,'K0PC');
  fs.writeSync(fd,JSON.stringify({...q,keys})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(pins,JSON.stringify(Object.keys(require.cache).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')})),null,2)+'\n');
}
module.exports={order,supports,build,TC};if(require.main===module)main(...process.argv.slice(2));
