'use strict';
const fs=require('fs'),M=require('./machines685.cjs'),B=require('./second685.cjs'),L=require('./locks685.cjs');
const ids=M.ids,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ARMS=['PORTAL41','LATIN_SAFE','EDGE_SUM','EDGE_FOLD'];
function covariance(k){let prefixes=L.words(2,3),tails=L.words(2,9).filter(w=>w.length===9),worst=0,cases=0,witness=null;
 for(const x of prefixes)for(const y of prefixes){const a=M.codec(k,x).state,b=M.codec(k,y).state;let maps=[new Map(),new Map()],back=[new Map(),new Map()],bad=[false,false];
  for(const w of tails){const A=M.codec(k,w,false,a).out,Bb=M.codec(k,w,false,b).out;
   for(let burn=0;burn<=1;burn++)for(let t=burn;t<w.length;t++){
    const u=A[t],v=Bb[t];if((maps[burn].has(u)&&maps[burn].get(u)!==v)||(back[burn].has(v)&&back[burn].get(v)!==u)){bad[burn]=true;if(!witness&&burn===0)witness={left:x,right:y,tail:w,t,u,v};}
    maps[burn].set(u,v);back[burn].set(v,u);
   }cases++;
  }worst=Math.max(worst,bad[0]?(bad[1]?2:1):0);
 }return {measured_s_up_to1:worst===2?'>1':worst,prefix_pairs:prefixes.length**2,common_word_cases:cases,s0_counterexample:witness};
}
function onset(k){let values=[],witnesses=[];
 if(k.actions){
  for(let a=0;a<k.A;a++)for(let b=0;b<k.A;b++)if(a!==b){const fixed=ids(k.n).filter(x=>k.actions[a][x]===k.actions[b][x]),dist=Array(k.n).fill(-1),paths=Array(k.n);let todo=[];
   for(let c=0;c<k.A;c++){dist[c]=0;paths[c]=[];todo.push(c);}
   for(let j=0;j<todo.length;j++){const x=todo[j];for(let c=0;c<k.A;c++){const y=k.actions[c][x];if(dist[y]<0){dist[y]=dist[x]+1;paths[y]=[c,...paths[x]];todo.push(y);}}}
   const candidates=fixed.filter(x=>dist[x]>=0).sort((x,y)=>dist[x]-dist[y]),ell=candidates.length?dist[candidates[0]]+1:'INF';values.push(ell);
   if(candidates.length){const z=candidates[0],w=paths[z],reader=ids(k.A).find(c=>{let x=c;for(const h of [...w].reverse())x=k.actions[h][x];return x===z;});witnesses.push({a,b,ell,fixed_site:z,word:w,reader});}
  }
 }else{
  for(let a=0;a<k.A;a++)for(let b=0;b<k.A;b++)if(a!==b){let A=M.codec(k,[a]).state,Bb=M.codec(k,[b]).state,todo=[[A.q,Bb.q,A.h,Bb.h,1]],seen=new Set(),ell='INF';
   for(let j=0;j<todo.length;j++){const[q,r,h,g,d]=todo[j],tag=[(r-q+k.n)%k.n,h,g].join(',');if(seen.has(tag))continue;seen.add(tag);
    if(q===r){ell=d;break;}for(let c=0;c<k.A;c++)todo.push([(q+c+M.fold(k,h)+1)%k.n,(r+c+M.fold(k,g)+1)%k.n,c,c,d+1]);
   }values.push(ell);
  }
 }return {onsets:values,minimum:values.includes('INF')&&values.every(x=>x==='INF')?'INF':Math.min(...values.filter(x=>x!=='INF')),witnesses};
}
function run(){
 const locks=[],cov=[],controls=[];
 // The lock checker is finished and saved before the covariance census.
 for(const id of ARMS)for(const n of [7,8,9])locks.push(L.arm(M.key(id,n,2,685000000)));
 // Positive controls use actual committed machines and full-size public prototypes.
 const Dice=require('./lock_controls/machines523.cjs'),protos=JSON.parse(fs.readFileSync(__dirname+'/lock_controls/PROTOTYPES.json')).prototypes;
 const dk={...protos.find(x=>x.id==='DICE24'&&x.A===30),D:ids(83)};
 const dicePartition=Array(83);for(const v of dk.voices)for(let x=0;x<v.mul.length;x++)dicePartition[v.offset+x]=v.offset;
 if(new Set(dicePartition).size<2)throw Error('DICE control partition');
 for(const step of dk.steps)for(let j=0;j<dk.voices.length;j++){const v=dk.voices[j];for(let x=0;x<v.mul.length;x++)if(dicePartition[v.offset+v.mul[x][step[j]]]!==v.offset)throw Error('not preserved');}
 const diceActions=dk.steps.map(step=>{let u=ids(83);dk.voices.forEach((v,j)=>{for(let x=0;x<v.mul.length;x++)u[v.offset+x]=v.offset+v.mul[x][step[j]];});return u;});
 const diceLock=L.preserves(diceActions,dicePartition);if(!diceLock)throw Error('FAILED_CONTROL DICE lock');
 const DiceP=L.periodicLock({n:83,A:dk.A},(_,w)=>Dice.codec(dk,w).out);
 controls.push({id:'DICE24',locked:diceLock,partition:dk.voices.map(v=>({offset:v.offset,size:v.mul.length})),periodic:DiceP});
 const Batch=require('./lock_controls/machines650.cjs'),bk=Batch.key('R_BATCH_SUM',83,30),bp=L.periodicLock({n:83,A:30},(_,w)=>Batch.codec(bk,w).out);
 if(!bp.locked||!bp.deficient.some(x=>x.p===2))throw Error('FAILED_CONTROL batch lock');controls.push({id:'R_BATCH_SUM',locked:true,periodic:bp});
 // K0 has no universal fixed right-action presentation because the guard moves
 // its output chart. Include every possible guard transposition in the block
 // instrument, and verify actual physical phase-support witnesses separately.
 const K=require('./reused611/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
 for(const n of [7,8,9]){
  const read=[0,1],spare=2,S=ids(n).map(x=>(x+1)%n),swap=ids(n);[swap[0],swap[1]]=[swap[1],swap[0]];
  const actions=[S,swap],deck=ids(n),k={id:'K0',H:0,n,A:2,read,spare,deck,actions};
  const fn=(k,w)=>K.codec(k,w).out,charts=[];
  for(const motif of L.words(2,4).filter(x=>x.length)){let D=deck.slice(),last=-1,w=ids(144).map(t=>motif[t%motif.length]),out=[];for(const a of w){let P=D.slice(),p=P.indexOf(last);if(read.includes(p))[P[p],P[spare]]=[P[spare],P[p]];charts.push(P);out.push(P[a]);last=P[a];D=actions[a].map(x=>D[x]);}if(!same(out,fn(k,w)))throw Error('K0 chart witness');}
  const block=L.partitionLock(charts,n),periodic=L.periodicLock(k,fn);
  if(block.locked||periodic.locked)throw Error('FAILED_CONTROL K0 lock');controls.push({id:'K0',N:n,locked:false,block,periodic,scope:'guarded K0 mechanism on explicitly declared toy action keys; full-size pinned K0 checked physically in next stage'});
 }
 fs.writeFileSync(__dirname+'/LOCK_CHECK.json',JSON.stringify({status:'PASS',rows:locks,controls},null,2)+'\n');
 for(const id of ARMS)for(const n of [7,8,9]){
  const k=M.key(id,n,2,685000000);let calls=0,characters=0;
  for(const w of L.words(2,9)){const z=M.codec(k,w),other=B.codec(k,w);if(!same(z.out,other)||!same(M.codec(k,z.out,true).out,w)||!same(B.codec(k,z.out,true),w))throw Error('encoder mismatch');if(z.out.some((x,t)=>t&&x===z.out[t-1]))throw Error('double');calls++;characters+=w.length;}
  cov.push({id,N:n,words:calls,characters,covariance:covariance(k),onset:onset(k),lock_barred:locks.find(x=>x.id===id&&x.N===n).barred});
 }
 const native=[];
 for(const id of ARMS)for(const A of [27,30]){const k=M.key(id,83,A,685000001);let g=ids(A).map(a=>(a+M.fold(k,a))%83);native.push({id,A,s_claim:id.startsWith('EDGE')?1:0,onset:k.actions?onset(k):{minimum:new Set(g).size===A?'INF':'claim_failed',g},no_double_by_all_adjacent_pairs:k.actions?k.actions.every((u,a)=>ids(A).every(b=>u[b]!==a)):ids(A).every(h=>ids(A).every(b=>(M.fold(k,h)+1+b)%83!==0)),group_no_block_proof:k.actions?'LATIN: relative action C, prime degree83; PORTAL: shift and portal connect every site, prime degree83':'all translations on prime83 have no nontrivial blocks; composite toy block failure retained'});}
 fs.writeFileSync(__dirname+'/COVARIANCE.json',JSON.stringify({status:'PASS',rows:cov,native},null,2)+'\n');
}
run();
