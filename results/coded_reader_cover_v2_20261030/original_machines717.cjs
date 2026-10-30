'use strict';
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([717000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let j=a.length-1;j;j--){const i=r.below(j+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function inverse(p){const z=[];p.forEach((v,i)=>z[v]=i);return z;}
function compose(p,q){return q.map(x=>p[x]);}
function support(p,q){return p.map((x,i)=>x!==q[i]);}
function orbit(U,n){let seen=new Set([0]),todo=[0];while(todo.length){let x=todo.pop();for(const p of U)if(!seen.has(p[x])){seen.add(p[x]);todo.push(p[x]);}}return seen.size;}
function qsets(k,L=4){let q=new Set(k.read),out=[new Set(q)];for(let j=1;j<L;j++){let next=new Set(q);for(const U of k.actions)for(const x of q)next.add(U[x]);q=next;out.push(q);}return out;}
function coverage(k){const qs=qsets(k),out=qs.map((Q,i)=>{let counts=[];for(let a=0;a<k.read.length;a++)for(let b=0;b<a;b++)counts.push([...Q].filter(x=>k.actions[a][x]!==k.actions[b][x]).length);return {L:i+1,Q:Q.size,min:Math.min(...counts),sum:counts.reduce((s,x)=>s+x,0),pairs:counts.length,min_fraction:Math.min(...counts)/Q.size,mean_fraction:counts.reduce((s,x)=>s+x,0)/(Q.size*counts.length)};});return out;}
function noDouble(k){return k.actions.every((p,a)=>k.read.every(x=>p[x]!==k.read[a]));}
function cover1(k){return k.read.every(x=>new Set(k.actions.map(p=>p[x])).size===k.read.length);}
function codec(k,seq,decode=false){let D=k.deck.slice(),out=[];for(const x of seq){const a=decode?k.read.findIndex(p=>D[p]===x):x;if(a<0||a>=k.read.length)throw Error('digit decode');out.push(decode?a:D[k.read[a]]);D=k.actions[a].map(p=>D[p]);}return out;}
function transpositions(p){let v=ids(p.length),out=[];for(let i=0;i<p.length;i++)if(v[i]!==p[i]){const j=v.indexOf(p[i]);out.push([i,j]);[v[i],v[j]]=[v[j],v[i]];}return out;}
function permutations(a){if(!a.length)return [[]];let out=[];for(let i=0;i<a.length;i++)for(const p of permutations(a.filter((_,j)=>j!==i)))out.push([a[i],...p]);return out;}
const PERMS=new Map();
function latin(A,r){if(!PERMS.has(A))PERMS.set(A,permutations(ids(A)));const ps=PERMS.get(A),rows=[];function go(){if(rows.length===A)return true;for(const p of shuffle(ps,r))if(p.every((x,j)=>rows.every(q=>q[j]!==x))){rows.push(p);if(go())return true;rows.pop();}return false;}if(!go())throw Error('Latin construction');return rows;}
function gapWitness(k,g){let found=null;function go(v){if(found)return;if(v.length===g){let P=ids(k.deck.length);for(const a of v)P=compose(P,k.actions[a]);for(let b=0;b<k.read.length;b++)if(P[k.read[b]]===k.read[v[0]]){found={actions:v.slice(),last_digit:b};return;}return;}for(let a=0;a<k.read.length;a++)go(v.concat(a));}go([]);return found;}
function key(shape,A,m,core,trial,n=83){
 const r=rng('key',shape,A,m,trial,n),read=core.read.slice(0,A),R=new Set(read),F=new Set(core.regionF),outside=ids(n).filter(x=>!R.has(x));
 const pools=[ids(n).filter(x=>F.has(x)),ids(n).filter(x=>!F.has(x))];
 let rejected=0,best=null,bestScore=null,valid=0;const candidates=shape==='COVERL'?32:1;
 function freePair(T,ps,frontier){let xs=frontier?.filter(x=>!R.has(x))||outside;const x=xs[r.below(xs.length)],cross=r.below(1e9)/1e9<.015673386,preferred=pools[+(F.has(x)===cross)].filter(y=>!R.has(y)&&y!==x),ys=preferred.length?preferred:outside.filter(y=>y!==x),y=ys[r.below(ys.length)];[T[x],T[y]]=[T[y],T[x]];ps.push([x,y]);}
 for(let attempt=0;valid<candidates&&attempt<20000;attempt++){
  let S=core.S.slice(),Ts=[],tapes=[],square=null;
  if(shape==='TOWER'){
   // Condition the common shuffle so R and S(R) are disjoint; swap images only.
   for(const x of read)if(R.has(S[x])){const ys=outside.filter(y=>!R.has(S[y]));const y=ys[r.below(ys.length)];[S[x],S[y]]=[S[y],S[x]];}
   square=latin(A,r);
   for(let a=0;a<A;a++){let T=ids(n);read.forEach((x,j)=>T[x]=read[square[a][j]]);let ps=transpositions(T);if(ps.length>m)throw Error('tower dose');while(ps.length<m)freePair(T,ps,null);Ts.push(T);tapes.push(ps);}
  }else{
   // One action fixes each reader; the other A-1 give it distinct outside images.
   const used=read.map(()=>new Set()),fixer=shuffle(ids(A),r);let bad=false;
   for(let a=0;a<A;a++){let T=ids(n),ps=[],taken=new Set();for(let j=0;j<A;j++)if(fixer[j]!==a){
     const x=read[j],cross=r.below(1e9)/1e9<.015673386,preferred=pools[+(F.has(x)===cross)].filter(y=>!R.has(y)&&!taken.has(y)&&!used[j].has(y)),ys=preferred.length?preferred:outside.filter(y=>!taken.has(y)&&!used[j].has(y));
     if(!ys.length){bad=true;break;}const y=ys[r.below(ys.length)];taken.add(y);used[j].add(y);[T[x],T[y]]=[T[y],T[x]];ps.push([x,y]);}
    Ts.push(T);tapes.push(ps);
   }
   if(bad||m<A-1){rejected++;continue;}
   const frontier=[...new Set(read.concat(...Ts.map(T=>read.map(x=>S[T[x]]))))];
   Ts.forEach((T,a)=>{while(tapes[a].length<m)freePair(T,tapes[a],shape==='COVERL'?frontier:null);});
  }
  const actions=Ts.map(T=>T.map(x=>S[x])),k={id:shape,kind:'K0',A,n,d:0,guard:false,deck:core.deck.slice(),read,S,actions,tapes,regionF:core.regionF,regionN:core.regionN,trial,shape,m,latin:square,output_class_F:core.regionF.map(p=>core.deck[p])};
  if(!noDouble(k)||!cover1(k)||orbit(actions,n)!==n){rejected++;continue;}
  if(shape==='TOWER'&&!gapWitness(k,2)){rejected++;continue;}
  const cov=coverage(k),score=cov.slice(1).flatMap(x=>[x.min_fraction,x.mean_fraction]);valid++;
  const better=!bestScore||score.some((x,i)=>x!==bestScore[i]&&score.slice(0,i).every((y,j)=>y===bestScore[j])&&x>bestScore[i]);
  if(better){best=k;bestScore=score;best.coverage=cov;}
 }
 if(!best)throw Error('constructive key cap '+shape+' '+A+' '+m+' '+trial);
 best.construction={candidates,valid,rejected,selection:shape==='COVERL'?'lexicographic maximum of minimum then mean full-word coverage at L2,L3,L4 among32 valid constructive keys':'first legal constructive key',prior:'reader-conditioned construction; biased subset of sequential-transposition K0 support, not uniform rejection-conditioned K0'};
 if(shape==='TOWER')best.tower={H:1,onset:2,B0:read,B1:read.map(x=>best.S[x]),gap2_witness:gapWitness(best,2)};
 return best;
}
module.exports={ids,rng,shuffle,inverse,compose,orbit,qsets,coverage,noDouble,cover1,codec,key,latin,transpositions,gapWitness};
