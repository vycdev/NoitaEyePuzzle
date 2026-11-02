'use strict';
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'../..'),P=ROOT+'/results/eye_map_source_20261030',M=require(P+'/machine740.cjs'),V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030',TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs'),OLD=require(ROOT+'/results/k0_lawful_support_parity_20261102/keys866.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function build(b,trial,law,reader,delay){
 const o=OLD.order(b.S),R=new Set(b.read),F=new Set(b.regionF),P=o.out.filter(p=>R.has(p)&&R.has(b.S[p]));
 let WF;
 if(law==='K0Q'){
  let p=0,seen=new Set(),nf=0,walk=[];
  do{seen.add(p);walk.push(p);nf+=F.has(p);if(nf===14)break;p=b.S[p];}while(!seen.has(p));
  if(nf!==14||P.some(p=>!walk.includes(p)))throw Error('Q frame outside condition');
  WF=walk.filter(p=>F.has(p));
 }else WF=OLD.supports(b,'K0P').WF;
 const WN=o.out.filter(p=>b.regionN.includes(p)).slice(0,13),W=WF.concat(WN),rng=Core.rng('core8',trial),k={...b,actions:[],core_pairs:[],core_attempts:[]},crosses=[];
 for(let a=0;a<b.read.length;a++){
  let U,T,ps,attempt=0,cs;
  do{
   if(++attempt>100000)return {not_built:true,reason:'core8 cap',letter:a,trial,law,reader,delay,accepted_attempts:k.core_attempts};
   T=ids(83);ps=[];cs=[];
   for(let j=0;j<8;j++){
    const x=W[rng.below(W.length)],cross=rng.below(1e9)/1e9<.015673386,pool=WF.includes(x)?(cross?WN:WF):(cross?WF:WN),ys=pool.filter(y=>y!==x),y=ys[rng.below(ys.length)];
    [T[x],T[y]]=[T[y],T[x]];ps.push([x,y]);cs.push(cross);
   }
   U=T.map(p=>b.S[p]);
  }while(reader==='IRREG'?b.read.some(p=>b.read.includes(U[p])):b.read.some(p=>U[p]===b.read[a]));
  k.actions.push(U);k.core_pairs.push(ps);k.core_attempts.push(attempt);crosses.push(cs);
 }
 const z=M.key('K0',k,b.read.length,trial);z.id=law+'_'+reader+'_'+delay;z.kind=reader==='IRREG'?'IRREG':'K0';z.d=delay;
 z.dial={law,WF,WN,P,order:o.out,cycles:o.cycles,crosses,root:0,outcome_selected:false};return z;
}
function main(src,dst){
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(const q of jobs){
  const base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),core=Core.key('RA12',base,q.trial),keys={};
  const ir=M.key('IRREG_R6_3',core,q.A,q.trial),rng=Core.rng('870-irreg-regions',q.trial),extra=ids(83).filter(p=>!ir.read.includes(p));
  for(let i=extra.length-1;i>0;i--){const j=rng.below(i+1);[extra[i],extra[j]]=[extra[j],extra[i]];}
  const f=ir.read.concat(extra.slice(0,41-q.A));ir.regionF=f;ir.regionN=ids(83).filter(p=>!f.includes(p));
  if(!q.q_only){keys.base={IRREG_R6_3:ir};keys.K0P_FIXED=build(base,q.trial,'K0P','FIXED',0);keys.K0P_IRREG=build(ir,q.trial,'K0P','IRREG',0);keys.K0Q_IRREG=build(ir,q.trial,'K0Q','IRREG',0);}
  keys.K0Q_FIXED=build(q.frame,q.trial,'K0Q','FIXED',0);
  fs.writeSync(fd,JSON.stringify({trial:q.trial,index:q.index,keys})+'\n');
 }fs.closeSync(fd);
}
module.exports={build};if(require.main===module)main(...process.argv.slice(2));
