'use strict';
const fs=require('fs'), W=require('./generated/worker621.cjs'), M=W.M;
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), assert=(x,m)=>{if(!x)throw Error(m)}, ids=n=>Array.from({length:n},(_,i)=>i);
// Independent inverse map: location of each card, update by inverse action.
function inverse(k,seq,decode=false,mutant=''){
 let pos=ids(83); for(let i=0;i<83;i++)pos[k.deck[i]]=i;let q=Array(k.d).fill(-1),out=[],states=[];
 for(const v of seq){let shift=q.reduce((s,x)=>s+(x<0?0:x+1),0);if(mutant==='omit_history')shift=0;
  const bank=ids(k.read.length).map(a=>2*((a+shift)%41));let c,a;
  if(decode){c=v;a=bank.indexOf(pos[c]);assert(a>=0,'unreadable');}else {a=v;c=pos.indexOf(bank[a]);}
  let old=mutant==='premature'?a:q[0];if(mutant==='bad_shift'&&k.d>1)old=q[k.d-1];
  const U=old<0?k.S:k.actions[old],inv=ids(83);for(let i=0;i<83;i++)inv[U[i]]=i;
  states.push({q:q.slice(),reader:bank[a],emit:c,commit:old});out.push(decode?a:c);
  pos=pos.map(p=>inv[p]);q=q.slice(1).concat(a);
 }return {out,states,pos,q};
}
let result={legality:[],boundaries:[],covariance:0,mutants:{},physical:0};
for(const A of [27,30])for(const d of [1,2,3,4,5]){
 const k=W.key(`R_6_${d}`,{deck:ids(83)},A,654900000+A), rail=new Set(k.rail);
 assert(k.d===d && rail.size===41 && A<41,'domain');
 for(const U of [k.S,...k.actions])for(const p of rail)assert(!rail.has(U[p]),'ejection');
 for(const pairs of k.tapes){assert(pairs.length===6&&new Set(pairs.flat()).size===12,'pair disjoint');assert(pairs.every(([a,b])=>rail.has(a)===rail.has(b)),'rail preservation');}
 const seq=ids(120).map(i=>(i*i+7*i+3)%A),x=M.codec(k,seq),y=inverse(k,seq);
 assert(eq(x.out,y.out)&&eq(inverse(k,x.out,true).out,seq),'codec');assert(x.out.every((v,i)=>!i||v!==x.out[i-1]),'doubles');result.physical++;
 for(const m of ['premature','omit_history',...(d>1?['bad_shift']:[])]){let z=inverse(k,seq,false,m);assert(!eq(z.out,x.out),m);result.mutants[m]=(result.mutants[m]||0)+1;}
 let L=M.codec(k,[0,1,2,3]).state,R=M.codec(k,[0,2,1,4]).state;
 for(let i=0;i<d;i++){L=M.tick(k,L,i+5).state;R=M.tick(k,R,i+5).state;}
 assert(eq(L.q,R.q),'flush');let sigma=ids(83);for(let i=0;i<83;i++)sigma[L.D[i]]=R.D[i];
 for(let i=0;i<40;i++){let a=M.tick(k,L,(i*7+6)%A),b=M.tick(k,R,(i*7+6)%A);assert(b.value===sigma[a.value]&&a.state.D.every((v,j)=>b.state.D[j]===sigma[v]),'covariance');L=a.state;R=b.state;result.covariance++;}
 result.legality.push({A,d,rail:41,actions:A+1,all_eject:true});
}
// Fully specified fork witness: D identity, S +1; letter 0 swaps the reader
// at first affected emission with its next even rail neighbour, letter 1 is S.
for(let d=1;d<=5;d++){
 let site=2*((1+2*d)%41),other=(site+2)%82, S=ids(83).map(i=>(i+1)%83),acts=ids(27).map(()=>S.slice());let T=ids(83);[T[site],T[other]]=[T[other],T[site]];acts[0]=T.map(i=>S[i]);let k={d,deck:ids(83),read:ids(27),kind:'RAIL',guard:false,S,actions:acts};
 let a=[0,...Array(d+1).fill(1)],b=[1,...Array(d+1).fill(1)],x=inverse(k,a),y=inverse(k,b);
 // Each pre-commit emission deck is S^t, each reader is explicitly calculated.
 for(let t=0;t<=d;t++){let qa=t===0?Array(d).fill(-1):Array(d-t).fill(-1).concat(a.slice(0,t));let qb=t===0?Array(d).fill(-1):Array(d-t).fill(-1).concat(b.slice(0,t));let shift=q=>q.reduce((s,z)=>s+(z<0?0:z+1),0),ra=2*((a[t]+shift(qa))%41),rb=2*((b[t]+shift(qb))%41);
 assert(eq(x.states[t].q,qa)&&eq(y.states[t].q,qb)&&x.states[t].reader===ra&&y.states[t].reader===rb,'queue/reader');assert(x.out[t]===(ra+t)%83&&y.out[t]===(rb+t)%83,'blank deck');if(t>0)assert(x.out[t]!==y.out[t],'suppressed return');}
 assert(x.states[d].commit===0&&y.states[d].commit===1,'commit at emission d');assert(x.states[d+1].reader===site&&y.states[d+1].reader===site,'first common reader');assert(x.out[d+1]===(other+d+1)%83&&y.out[d+1]===(site+d+1)%83,'first affected');
 result.boundaries.push({d,expected_x:x.states,expected_y:y.states,last_suppressed_lag:d,commit_after_emission:d,first_affected_lag:d+1});
}
result.status='PASS';fs.writeFileSync(__dirname+'/CONTROLS_MECHANICAL.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({status:result.status,covariance:result.covariance,mutants:result.mutants}));
