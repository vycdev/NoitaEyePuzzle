'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),ids=n=>Array.from({length:n},(_,i)=>i),same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
function* words(A,L,p=[]){if(!L){yield p;return;}for(let a=0;a<A;a++)yield*words(A,L-1,p.concat(a));}
function* perms(x,p=[]){if(!x.length){yield p;return;}for(let i=0;i<x.length;i++)yield*perms(x.slice(0,i).concat(x.slice(i+1)),p.concat(x[i]));}
function toyKey(id){const A=id==='GC4'?4:2,N=id==='GC4'?7:5,U=ids(N);[U[N-2],U[N-1]]=[U[N-1],U[N-2]];
 const k=E.attach({id,trial:295020000+E.CLASSES.indexOf(id),H:id==='LF4'||id==='GC4'?3:8,deck:ids(N),read:ids(A),actions:ids(A).map(()=>U.slice()),regionF:ids(N),regionN:[]});
 return k;
}
function state(k,w){let s={D:k.deck.slice(),last:-1,z:E.initial(k)};for(const a of w)s=E.tick(k,s,a).state;return s;}
function covariance(k){
 const starts=[...words(k.read.length,2)].map(w=>state(k,w));let checks=0,errors=0;
 for(const sigma of perms(ids(k.deck.length)))for(const s of starts)for(let a=0;a<k.read.length;a++){
  const t={D:s.D.map(v=>sigma[v]),last:sigma[s.last],z:structuredClone(s.z)},x=E.tick(k,s,a),y=E.tick(k,t,a);checks++;
  if(y.value!==sigma[x.value]||!same(y.state.D,x.state.D.map(v=>sigma[v]))||y.state.last!==sigma[x.state.last]||!same(y.state.z,x.state.z))errors++;
 }
 return {checks,errors,scope:'Every label permutation and every common next input at every state reachable by a two-input prefix; general positional equivariance proved separately, not an all83-key enumeration.'};
}
function returns(k){
 const A=k.read.length,starts=[...words(A,3)].map(w=>({w,s:state(k,w)}));let pair=null;
 outer:for(let i=0;i<starts.length;i++)for(let j=i+1;j<starts.length;j++)if(!same(starts[i].s.z,starts[j].s.z)&&ids(A).some(a=>E.tick(k,starts[i].s,a).value!==E.tick(k,starts[j].s,a).value)){pair=[starts[i],starts[j]];break outer;}
 if(!pair)return {pass:false,reason:'No output-distinct reader-state pair at declared reachable prefix length3'};
 let live=new Map([[JSON.stringify(pair.map(x=>x.s)),{s:pair.map(x=>x.s),count:1}]]),den=1;const profile=[];
 for(let lag=1;lag<=12;lag++){
  const next=new Map();let eq=0,merged=0,reg=0;
  for(const {s,count}of live.values())for(let a=0;a<A;a++){
   const x=E.tick(k,s[0],a),y=E.tick(k,s[1],a),p=[x.state,y.state],key=JSON.stringify(p);
   if(x.value===y.value)eq+=count;if(same(x.state,y.state))merged+=count;if(same(x.state.z,y.state.z))reg+=count;
   if(next.has(key))next.get(key).count+=count;else next.set(key,{s:p,count});
  }
  den*=A;profile.push({lag,equal:eq,merged,register_equal:reg,denominator:den,return_probability:eq/den,full_state_merger_probability:merged/den,states:next.size});live=next;
 }
 const early=profile.slice(0,4).reduce((s,x)=>s+x.return_probability,0)/4,late=profile.slice(8,12).reduce((s,x)=>s+x.return_probability,0)/4;
 const monotone=profile.every((x,i)=>!i||x.full_state_merger_probability>=profile[i-1].full_state_merger_probability);
 return {pass:late>early&&monotone&&profile.at(-1).merged>0,starting_words:pair.map(x=>x.w),starting_states:pair.map(x=>x.s),law:'Uniform iid common input; every one of A^12 continuations counted exactly by integer state-pair DP; fixed lexicographically first output-distinct reachable prefix pair. This is a conditional existence test, not a natural-source forecast.',profile,early_mean:early,late_mean:late,merger_monotone:monotone};
}
function main(){const result={utc:new Date().toISOString(),cells:{},survivors:[],dropped:[]};for(const id of E.CLASSES){const k=toyKey(id),c=covariance(k),r=returns(k);result.cells[id]={N:k.deck.length,A:k.read.length,key:k,covariance:c,returns:r};if(!c.errors&&r.pass)result.survivors.push(id);else result.dropped.push({id,reason:c.errors?'covariance claim failed':'no declared rising-return witness'});process.stderr.write(JSON.stringify({id,checks:c.checks,errors:c.errors,early:r.early_mean,late:r.late_mean,pass:!c.errors&&r.pass})+'\n');}result.status=result.survivors.length>=3?'PASS':'FEWER THAN THREE SURVIVORS';fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2)+'\n',{flag:'wx'});}
if(require.main===module)main();module.exports={toyKey,state,covariance,returns};
