'use strict';
// Two physical representations and a brute-force equality kernel. No corpus IO.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..');
const E=require(ROOT+'/results/marathon22_s2_late_returns_20261030/encoders.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function assert(x,m){if(!x)throw Error(m);}
function words(A,L){let out=[[]];for(let l=0;l<L;l++)out=out.flatMap(w=>ids(A).map(a=>w.concat(a)));return out;}
function inverse(D){let p=Array(D.length);D.forEach((x,i)=>p[x]=i);return p;}
function key(N,A,law,id){
  const actions=ids(A).map(a=>{
    let u=ids(N).map(p=>(p+(law?2*a+1:a+1))%N);
    if(law)[u[a%N],u[(a+1)%N]]=[u[(a+1)%N],u[a%N]];
    return u;
  });
  return {id,deck:ids(N),read:ids(A),actions,H:id==='K0'?0:3,N,A,law};
}
function initialB(k){return {pos:ids(k.N),history:[],previous:null};}
function tickB(k,s,a){
  const sites=k.id==='K0'?k.read.slice():ids(k.A).map(v=>k.read[((s.history.reduce((x,y)=>x+y,0)-v)%k.A+k.A)%k.A]);
  const temp=s.pos.slice();let guard=0;
  if(s.previous!==null&&sites.includes(s.pos[s.previous])){
    const face=temp.indexOf(k.A);[temp[face],temp[s.previous]]=[temp[s.previous],temp[face]];guard=1;
  }
  const c=temp.indexOf(sites[a]),inv=inverse(k.actions[a]);
  assert(c!==s.previous,'double B');
  return {out:c,guard,state:{pos:s.pos.map(p=>inv[p]),history:k.H?s.history.concat(a).slice(-3):[],previous:c}};
}
function run(k,seq){let a=E.initial(k),b=initialB(k),out=[],ticks=0;
  for(const v of seq){const z=E.tick(k,a,v),q=tickB(k,b,v);assert(z.value===q.out&&z.guard===q.guard,'physical tick');a=z.state;b=q.state;assert(same(inverse(a.D),b.pos)&&same(a.h,b.history)&&a.last===b.previous,'physical state');out.push(z.value);ticks++;}
  assert(same(E.codec(k,out,true).out,seq),'inverse');return {out,state:a,ticks};
}
function map(a,b){let f=Array(7).fill(-1),r=Array(7).fill(-1);for(let i=0;i<a.length;i++){if(f[a[i]]>=0&&f[a[i]]!==b[i]||r[b[i]]>=0&&r[b[i]]!==a[i])return null;f[a[i]]=b[i];r[b[i]]=a[i];}return f;}
function kernel(a,b){for(let i=0;i<a.length;i++)for(let j=0;j<a.length;j++)if((a[i]===a[j])!==(b[i]===b[j]))return false;return true;}
function perms(a){if(!a.length)return [[]];return a.flatMap((x,i)=>perms(a.filter((_,j)=>i!==j)).map(t=>[x,...t]));}
function covariance(k){let checks=0;for(const sigma of perms(ids(k.N)))for(const previous of [k.deck[0],k.deck[k.A],-1]){
  const x={D:k.deck.slice(),h:k.H?[1%k.A,0,1%k.A]:[],last:previous},y={D:x.D.map(v=>sigma[v]),h:x.h.slice(),last:previous<0?-1:sigma[previous]};
  for(let a=0;a<k.A;a++){
    const p=E.tick(k,x,a),q=E.tick(k,y,a);assert(q.value===sigma[p.value]&&same(q.state.D,p.state.D.map(v=>sigma[v]))&&same(p.state.h,q.state.h)&&q.state.last===sigma[p.state.last],'covariance');checks++;
  }
}return checks;}
function offOverlap(outs,prefixes,w){
  if(w.length<3)return null;
  for(let p=0;p<outs.length;p++)for(let q=0;q<outs.length;q++)for(let r=0;r<outs.length;r++){
    const X=outs[p],Y=outs[q],Z=outs[r];
    for(let t=0;t<w.length;t++)for(let u=0;u<w.length;u++)for(let v=0;v<w.length;v++)if(t!==u&&u!==v&&t!==v&&X[t]===X[v]&&Y[t]===Y[u]&&Z[u]!==Z[v])
      return {prefixes:[prefixes[p],prefixes[q],prefixes[r]],word:w,outputs:[X,Y,Z],singleton_intervals:[[t,t+1],[u,u+1],[v,v+1]],offsets:[0,0,0],arrows:{AB:[X[t],Y[t]],BC:[Y[u],Z[u]],AC:[X[v],Z[v]]},composition:[X[t],Z[u]],direct:[X[v],Z[v]],common_overlap:[]};
  }return null;
}
const cells=[],hash=crypto.createHash('sha256');let allTriples=0,allTicks=0,allPairs=0,allLive=0,allCov=0;
for(const N of [5,6,7])for(const A of [2,3])for(const law of [0,1])for(const arm of ['LF4','K0']){
 const k=key(N,A,law,arm),prefixes=words(A,2),byLength=[];let witness=null,ticks=0,pairs=0,triples=0,live=0,offTrials=0;
 const cov=covariance(k);allCov+=cov;
 for(let L=0;L<=6;L++){
  let lp=0,lt=0,ll=0;
  for(const w of words(A,L)){
   const outputs=prefixes.map(p=>{const z=run(k,p.concat(w));ticks+=z.ticks;return z.out.slice(2);});
   if(!witness&&L===6&&offTrials++<16)witness=offOverlap(outputs,prefixes,w);
   const maps=outputs.map(x=>outputs.map(y=>{const f=map(x,y);assert(!!f===kernel(x,y),'kernel mismatch');lp++;return f;}));
   for(let p=0;p<prefixes.length;p++)for(let q=0;q<prefixes.length;q++)for(let r=0;r<prefixes.length;r++){
    lt++;const f=maps[p][q],g=maps[q][r],h=maps[p][r];if(!f||!g||!h)continue;ll++;
    for(let t=0;t<L;t++){const x=outputs[p][t];assert(h[x]===g[f[x]],'THEORY COUNTEREXAMPLE');assert(h[x]===outputs[r][t]&&f[x]===outputs[q][t],'independent positional counter');}
   }
   hash.update(JSON.stringify([N,A,law,arm,w,outputs])+'\n');
  }
  byLength.push({length:L,words:A**L,ordered_prefix_pairs:lp,ordered_prefix_triples:lt,all_three_isomorphs:ll});pairs+=lp;triples+=lt;live+=ll;
 }
 allTicks+=ticks;allPairs+=pairs;allTriples+=triples;allLive+=live;
 const cell={N,A,law,arm,key:k,by_length:byLength,physical_ticks:ticks,pair_kernel_checks:pairs,ordered_triples:triples,composable_triples:live,composition_conflicts:0,covariance_checks:cov,off_overlap_witness_search_max_words:16,off_overlap_physical_witness:witness};cells.push(cell);
 process.stdout.write(JSON.stringify({N,A,law,arm,ticks,triples,live})+'\n');
}
const result={status:'PASS',bounds:{N:[5,6,7],A:[2,3],laws:2,arms:['LF4','K0'],prefix_length:2,common_word_lengths:[0,1,2,3,4,5,6],initial_decks:'identity representatives; all other initial face namings are exactly conjugate by the proved complete-state label symmetry',all_keys:false},cells,totals:{physical_ticks:allTicks,pair_kernel_checks:allPairs,ordered_triples:allTriples,composable_triples:allLive,covariance_checks:allCov,composition_conflicts:0,engine_discrepancies:0,kernel_discrepancies:0},scientific_stream_sha256:hash.digest('hex'),claim:'Composition on genuine realized closing overlaps holds universally; off-overlap witnesses refute only unrestricted map-composition claims. No unconditional history-only settling claim.'};
fs.writeFileSync(path.join(__dirname,'TOY.json'),JSON.stringify(result,null,2)+'\n');
