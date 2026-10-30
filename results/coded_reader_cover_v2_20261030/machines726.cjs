'use strict';
const crypto=require('crypto'),O=require('./original_machines717.cjs');
const {ids,shuffle,inverse,compose,orbit,qsets,coverage,noDouble,cover1,codec,latin,transpositions,gapWitness}=O;
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([726000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function components(actions,n){const p=ids(n);function root(x){while(p[x]!==x){p[x]=p[p[x]];x=p[x];}return x;}for(const U of actions)for(let x=0;x<n;x++)p[root(x)]=root(U[x]);return ids(n).map(root);}
function key(shape,A,m,core,trial,n=83){
 const r=rng('key',shape,A,m,trial,n),read=core.read.slice(0,A),R=new Set(read),F=new Set(core.regionF),outside=ids(n).filter(x=>!R.has(x));
 const pools=[ids(n).filter(x=>F.has(x)),ids(n).filter(x=>!F.has(x))],candidates=shape==='COVERL'?32:1;
 const audit={attempts:0,valid:0,rejected:0,bridge_swaps:0,ordinary_swaps:0,reasons:{bad:0,noDouble:0,cover1:0,orbit:0,gapWitness:0}};
 let best=null,bestScore=null;
 function freePair(T,ps,frontier,S,Ts){
  const labels=components(Ts.map(t=>t.map(x=>S[x])),n),nc=new Set(labels).size;
  let xs=frontier?.filter(x=>!R.has(x))||outside,bridging=false;
  if(nc>1){
   const eligible=x=>outside.some(y=>labels[y]!==labels[x]);xs=xs.filter(eligible);
   if(!xs.length)xs=outside.filter(eligible);bridging=xs.length>0;
  }
  if(!xs.length)xs=outside;
  const x=xs[r.below(xs.length)],cross=r.below(1e9)/1e9<.015673386;
  const eligible=y=>!R.has(y)&&y!==x&&(!bridging||labels[y]!==labels[x]);
  const preferred=pools[+(F.has(x)===cross)].filter(eligible),ys=preferred.length?preferred:outside.filter(eligible),y=ys[r.below(ys.length)];
  if(y===undefined)throw Error('free pair absent');
  [T[x],T[y]]=[T[y],T[x]];ps.push([x,y]);audit[bridging?'bridge_swaps':'ordinary_swaps']++;
 }
 for(let attempt=0;audit.valid<candidates&&attempt<20000;attempt++){
  audit.attempts++;let S=core.S.slice(),Ts=[],tapes=[],square=null,frontier=null,bad=false;
  if(shape==='TOWER'){
   for(const x of read)if(R.has(S[x])){const ys=outside.filter(y=>!R.has(S[y])),y=ys[r.below(ys.length)];[S[x],S[y]]=[S[y],S[x]];}
   square=latin(A,r);
   for(let a=0;a<A;a++){const T=ids(n);read.forEach((x,j)=>T[x]=read[square[a][j]]);const ps=transpositions(T);if(ps.length>m)throw Error('tower dose');Ts.push(T);tapes.push(ps);}
  }else{
   const used=read.map(()=>new Set()),fixer=shuffle(ids(A),r);
   for(let a=0;a<A;a++){const T=ids(n),ps=[],taken=new Set();for(let j=0;j<A;j++)if(fixer[j]!==a){
    const x=read[j],cross=r.below(1e9)/1e9<.015673386,preferred=pools[+(F.has(x)===cross)].filter(y=>!R.has(y)&&!taken.has(y)&&!used[j].has(y)),ys=preferred.length?preferred:outside.filter(y=>!taken.has(y)&&!used[j].has(y));
    if(!ys.length){bad=true;break;}const y=ys[r.below(ys.length)];taken.add(y);used[j].add(y);[T[x],T[y]]=[T[y],T[x]];ps.push([x,y]);}
    Ts.push(T);tapes.push(ps);
   }
   frontier=[...new Set(read.concat(...Ts.map(T=>read.map(x=>S[T[x]]))))];
  }
  if(bad||m<A-1){audit.rejected++;audit.reasons.bad++;continue;}
  for(let a=0;a<A;a++)while(tapes[a].length<m)freePair(Ts[a],tapes[a],shape==='COVERL'?frontier:null,S,Ts);
  const actions=Ts.map(T=>T.map(x=>S[x])),k={id:shape,kind:'K0',A,n,d:0,guard:false,deck:core.deck.slice(),read,S,actions,tapes,regionF:core.regionF,regionN:core.regionN,trial,shape,m,latin:square,output_class_F:core.regionF.map(p=>core.deck[p])};
  const reason=!noDouble(k)?'noDouble':!cover1(k)?'cover1':orbit(actions,n)!==n?'orbit':shape==='TOWER'&&!gapWitness(k,2)?'gapWitness':null;
  if(reason){audit.rejected++;audit.reasons[reason]++;continue;}
  const cov=coverage(k),score=cov.slice(1).flatMap(x=>[x.min_fraction,x.mean_fraction]);audit.valid++;
  const better=!bestScore||score.some((x,i)=>x!==bestScore[i]&&score.slice(0,i).every((y,j)=>y===bestScore[j])&&x>bestScore[i]);
  if(better){best=k;bestScore=score;best.coverage=cov;}
 }
 if(!best||audit.valid!==candidates)throw Error('corrected constructive key cap '+shape+' '+A+' '+m+' '+trial+' '+JSON.stringify(audit));
 best.construction={...audit,candidates,selection:shape==='COVERL'?'lexicographic maximum of minimum then mean full-word coverage L2,L3,L4 among32 valid candidates':'first legal candidate',prior:'orbit-bridging free swaps; reader-conditioned biased construction; not uniform K0 conditioning'};
 if(shape==='TOWER')best.tower={H:1,onset:2,B0:read,B1:read.map(x=>best.S[x]),gap2_witness:gapWitness(best,2)};
 return best;
}
module.exports={ids,rng,shuffle,inverse,compose,orbit,qsets,coverage,noDouble,cover1,codec,key,latin,transpositions,gapWitness,components};
