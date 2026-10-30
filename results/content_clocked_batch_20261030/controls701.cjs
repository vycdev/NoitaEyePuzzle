'use strict';
const fs=require('fs'),M=require('./machines701.cjs'),B=require('./second701.cjs'),L=require('./locks701.cjs');
const ids=M.ids,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ARMS=['UP_SUM24','DOWN_SUM24','UP_SUM2','DOWN_SUM2'];
function state(k,h,z){return {q:0,h,z};}
function memories(k,reachable){
 if(!reachable)return ids(k.A).flatMap(h=>ids(k.m).map(z=>state(k,h,z)));
 let out=[state(k,k.h0,k.z0)],seen=new Set([k.h0+','+k.z0]);
 for(let i=0;i<out.length;i++)for(let a=0;a<k.A;a++){let t=M.step(k,out[i],a),tag=t.h+','+t.z;if(!seen.has(tag)){seen.add(tag);out.push(state(k,t.h,t.z));}}
 return out;
}
function bounds(k,reachable){
 const ss=memories(k,reachable),memo=new Map(),active=new Set();let checked=0,witness=null;
 function depth(a,b){if(a.h===b.h&&a.z===b.z)return 0;let tag=[a.h,a.z,b.h,b.z].join(',');if(memo.has(tag))return memo.get(tag);if(active.has(tag))throw Error('nonsettling cycle');active.add(tag);let d=0;
  for(let x=0;x<k.A;x++){const u=M.step(k,a,x),v=M.step(k,b,x);d=Math.max(d,1+depth(u,v));}active.delete(tag);memo.set(tag,d);return d;}
 let max=0;for(const a of ss)for(const b of ss){let d=depth(a,b);checked++;if(d>max){max=d;witness=[a,b];}}
 return {states:ss.length,state_pairs:checked,maximum_s:max,claimed_B:k.A,violations_after_B:max>k.A?1:0,witness,memo_states:memo.size};
}
function onset(k){
 // Exact existence of an isolated-fork return, with reachable pre-fork memories.
 let checked=0,witness=null;
 for(const s of memories(k,true))for(let a=0;a<k.A;a++)for(let b=0;b<k.A;b++)if(a!==b){
  let u=M.step(k,s,a),v=M.step(k,s,b);checked++;
  if((u.q+u.h-v.q-v.h+k.n*2)%k.n===0&&!witness)witness={start:s,fork:[a,b],lag:1,common_input:0,states:[u,v]};
 }
 // A lag1 witness suffices for minimum1; toy absence is labelled not searched
 // beyond1, rather than falsely extrapolated as infinity.
 return {minimum:witness?1:'NOT_AT_1',lag1_cases:checked,witness};
}
function covariance(k){
 let count=0,violations=0,chars=0,words=0,doubles=0;
 for(const w of L.words(2,9))for(const s of memories(k,false)){
  const x=M.codec(k,w,false,s).out,y=B.codec(k,w,false,s);
  if(!eq(x,y)||!eq(B.codec(k,x,true,s),w)||!eq(M.codec(k,x,true,s).out,w))throw Error('codec mismatch');
  doubles+=x.slice(1).filter((v,i)=>v===x[i]).length;words++;chars+=w.length;
 }
 const common=L.words(2,7).filter(x=>x.length===7),ss=memories(k,false);
 for(const a of ss)for(const b of ss)for(const w of common){
  const X=M.codec(k,w,false,a),Y=M.codec(k,w,false,b),p=X.trace[k.A-1],q=Y.trace[k.A-1],delta=(q.q-p.q+k.n)%k.n;
  for(let j=k.A;j<w.length;j++)if((Y.out[j]-X.out[j]+k.n)%k.n!==delta)violations++;
  if(p.h!==q.h||p.z!==q.z)violations++;count++;
 }
 if(doubles||violations)throw Error('binding covariance/double claim');
 return {toy_words:words,characters:chars,doubles,cross_phase_cases:count,violations_after_B:violations,arbitrary_memories:bounds(k,false),reachable_memories:bounds(k,true),onset:onset(k)};
}
function mask(k){const reflect=x=>k.direction==='UP'?x:k.A-1-x,common=Array(24).fill(reflect(9)),u=[8,4,0,9].map(reflect),v=[7,3,2,9].map(reflect),middle=Array(4).fill(reflect(9)),tail=Array(13).fill(reflect(9));
 const x=common.concat(u,middle,u,tail),y=common.concat(v,middle,v,tail),a=M.codec(k,x).out,b=M.codec(k,y).out,pattern=a.map((z,i)=>z===b[i]?'1':'0').join(''),target='1'.repeat(24)+'0'.repeat(4)+'1'.repeat(4)+'0'.repeat(4)+'1'.repeat(13);
 if(pattern!==target||!eq(B.codec(k,x),a)||!eq(B.codec(k,y),b))throw Error('mask construction');
 return {A:k.A,key_unmodified:true,left:x,right:y,outputs:[a,b],mask:pattern};
}
function run(){let locks=[],controls=[],toys=[],native=[],constructive=[];
 for(const id of ARMS)for(const n of [7,11,8,9]){const k=M.key(id,n,2),block=L.partitionLock([ids(n).map(x=>(x+k.c)%n)],n),periodic=L.periodicLock(k,(k,w)=>M.codec(k,w).out);locks.push({id,N:n,binding:[7,11].includes(n),block,periodic,barred:block.locked||periodic.locked});}
 const Dice=require('./lock_controls/machines523.cjs'),protos=JSON.parse(fs.readFileSync(__dirname+'/lock_controls/PROTOTYPES.json')).prototypes,dk={...protos.find(x=>x.id==='DICE24'&&x.A===30),D:ids(83)},part=Array(83);
 for(const v of dk.voices)for(let x=0;x<v.mul.length;x++)part[v.offset+x]=v.offset;
 const acts=dk.steps.map(step=>{let u=ids(83);dk.voices.forEach((v,j)=>{for(let x=0;x<v.mul.length;x++)u[v.offset+x]=v.offset+v.mul[x][step[j]];});return u;});
 if(!L.preserves(acts,part))throw Error('FAILED_CONTROL DICE');controls.push({id:'DICE24',locked:true});
 const Batch=require('./lock_controls/machines650.cjs');for(const id of ['R_BATCH_SUM','R_BATCH_XOR','R_BATCH_MOMENT','D_BATCH_SUM']){let k=Batch.key(id,83,30),p=L.periodicLock(k,(_,w)=>Batch.codec(k,w).out);if(!p.locked)throw Error('FAILED_CONTROL batch');controls.push({id,locked:true,parity:p.deficient.filter(x=>x.p===2)});}
 const K=require('./reused611/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
 for(const n of [7,11]){let cyc=ids(n).map(x=>(x+1)%n),swap=ids(n);[swap[0],swap[1]]=[swap[1],swap[0]];const k={id:'K0',H:0,n,A:2,read:[0,1],spare:2,deck:ids(n),actions:[cyc,swap]},charts=[];
  for(const motif of L.words(2,4).filter(x=>x.length)){let D=ids(n),last=-1,out=[];for(let t=0;t<144;t++){const a=motif[t%motif.length],P=D.slice(),p=P.indexOf(last);if(k.read.includes(p))[P[p],P[2]]=[P[2],P[p]];charts.push(P);last=P[a];out.push(last);D=k.actions[a].map(x=>D[x]);}if(!eq(out,K.codec(k,ids(144).map(t=>motif[t%motif.length])).out))throw Error('K0 chart witness');}
  let block=L.partitionLock(charts,n),periodic=L.periodicLock(k,(_,w)=>K.codec(k,w).out);if(block.locked||periodic.locked)throw Error('FAILED_CONTROL K0');controls.push({id:'K0',N:n,locked:false,block,periodic});
 }
 fs.writeFileSync(__dirname+'/LOCK_CHECK.json',JSON.stringify({status:'PASS',rows:locks,controls,prime83_proof:'Constant0 translates by A; full83-cycle, hence prime-degree primitive; all-label phase witnesses at83 follow gcd(83,p)=1 for p<=12.'},null,2)+'\n');
 for(const id of ARMS)for(const n of [7,11])toys.push({id,N:n,...covariance(M.key(id,n,2))});
 for(const id of ARMS)for(const A of [27,30]){let k=M.key(id,83,A),all=bounds(k,false),reach=bounds(k,true),on=onset(k);if(all.maximum_s>A||!on.witness)throw Error('native claim failed');let safe=0;for(let h=0;h<A;h++)for(let a=0;a<A;a++)for(let g=0;g<k.m;g++){let d=k.c+g+a-h;if(d<=0||d>=83)throw Error('double bound');safe++;}native.push({id,A,arbitrary_memories:all,reachable_memories:reach,onset:on,adjacency_inequalities:safe,maximum_address_difference:2*A+k.m-2});constructive.push({id,...mask(k)});}
 fs.writeFileSync(__dirname+'/COVARIANCE.json',JSON.stringify({status:'PASS',toys,native},null,2)+'\n');fs.writeFileSync(__dirname+'/CONSTRUCTIVE_MASK.json',JSON.stringify({status:'PASS',rows:constructive},null,2)+'\n');
}
run();
