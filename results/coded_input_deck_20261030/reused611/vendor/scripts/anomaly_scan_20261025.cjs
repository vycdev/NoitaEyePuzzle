// Supplied-key stateful ensembles and a fixed statistic battery. No key fitting.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/anomaly_scan_20261025'),GEN=path.join(OUT,'generated');
const DEADLINE=Date.parse('2026-10-25T17:07:55Z'),SEED=2026102513;
const NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];
const LENGTHS=[98,102,117,101,136,123,118,119,113];
const PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];
const FAMS=['full_xgak','shared_class','in_faro','cuts_swaps','recency','finite_memory','seeded_deck'];
const GROUPS=['frequency','lags','recurrence','isomorphs','divergence','rejoin','position','transitions','endpoints','drift','alignment','residues'];
const get=n=>JSON.parse(fs.readFileSync(path.join(OUT,n),'utf8'));
function assert(x,s='assertion'){if(!x)throw Error(s);}
function eq(a,b){assert(JSON.stringify(a)===JSON.stringify(b),'unequal');}
function guard(stage){assert(Date.now()<DEADLINE,'Hard wall deadline');if(stage)fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify({stage,utc:new Date().toISOString(),remaining_s:(DEADLINE-Date.now())/1000})+'\n');}
function put(n,x){fs.writeFileSync(path.join(OUT,n),JSON.stringify(x)+'\n',{flag:'wx'});}
function sha(b){return crypto.createHash('sha256').update(b).digest('hex');}
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const ids=n=>Array.from({length:n},(_,i)=>i);
const sample=(a,n,r)=>shuffle(a,r).slice(0,n);
function legacyRng(kind,seed){
 if(kind==='msvc'){let x=seed>>>0;return {below(n){x=(Math.imul(x,214013)+2531011)>>>0;return ((x>>>16)&32767)%n;}};}
 if(kind==='park_miller'){let x=seed%2147483646+1;return {below(n){x=(x*16807)%2147483647;return Math.floor(x/2147483647*n);}};}
 let a=new Uint32Array(624),i=624;a[0]=seed>>>0;for(let j=1;j<624;j++)a[j]=(Math.imul(1812433253,a[j-1]^(a[j-1]>>>30))+j)>>>0;
 return {below(n){if(i>=624){for(let j=0;j<624;j++){let y=(a[j]&0x80000000)|(a[(j+1)%624]&0x7fffffff);a[j]=(a[(j+397)%624]^(y>>>1)^((y&1)?0x9908b0df:0))>>>0;}i=0;}
 let y=a[i++];y^=y>>>11;y^=(y<<7)&0x9d2c5680;y^=(y<<15)&0xefc60000;y^=y>>>18;return (y>>>0)%n;}};
}
function key(f,A,r){
 let recipe=null;
 if(f==='seeded_deck'){
  const kinds=['msvc','park_miller','mt19937'],banks=['full_xgak','shared_class','in_faro'];
  recipe={rng:kinds[r.below(3)],bank:banks[r.below(3)],seed:(r.below(65536)*65536+r.below(65536))>>>0};
  r=legacyRng(recipe.rng,recipe.seed);f=recipe.bank;
 }
 let k={family:f,deck:shuffle(ids(83),r),recipe};
 if(f==='full_xgak'){
  let sites=sample(ids(82).map(x=>x+1),A,r);
  k.actions=sites.map(q=>[q,...shuffle(ids(83).filter(x=>x!==q),r)]);
 }else if(f==='shared_class'){
  k.read=sample(ids(83),A,r);k.classes=shuffle(ids(A).map(a=>a%3),r);k.shuffles=[];
  for(let c=0;c<3;c++){
   let banned=new Set(k.read.filter((_,a)=>k.classes[a]===c)),img=sample(ids(83).filter(x=>!banned.has(x)),A,r),s=new Array(83).fill(-1);
   k.read.forEach((p,a)=>s[p]=img[a]);let rest=shuffle(ids(83).filter(x=>!img.includes(x)),r),j=0;
   for(let p=0;p<83;p++)if(s[p]<0)s[p]=rest[j++];k.shuffles.push(s);
  }
 }else if(f==='in_faro'){
  const h=[];for(let j=0;j<41;j++)h.push(42+j,j);h.push(41);
  k.cuts=sample(ids(81),A,r);k.actions=k.cuts.map(q=>ids(83).map(p=>(h[(p+q)%83]+83-q)%83));
 }else if(f==='cuts_swaps'){
  k.swaps=1+r.below(3);k.cuts=sample(ids(82).map(x=>x+1),A,r);k.actions=[];
  for(let q of k.cuts){let s=ids(83).map(p=>(p+q)%83);for(let j=0;j<k.swaps;j++){let [u,v]=sample(ids(82).map(x=>x+1),2,r);[s[u],s[v]]=[s[v],s[u]];}k.actions.push(s);}
 }else if(f==='recency')k.read=shuffle([82,...sample(ids(81).map(x=>x+1),A-1,r)],r);
 else{
  k.width=[1,3,5][r.below(3)];k.rank=shuffle(ids(A),r);k.offset=r.below(82);k.weight=ids(k.width).map(()=>r.below(2)?1:r.below(82));
 }
 return k;
}
function encode(k,pt){
 let d=k.deck.slice(),o=[],mem=new Array(k.width||0).fill(0),state=0;
 for(let a of pt){
  if(k.family==='shared_class'){o.push(d[k.read[a]]);d=k.shuffles[k.classes[a]].map(p=>d[p]);}
  else if(k.family==='recency'){let c=d[k.read[a]];d.splice(k.read[a],1);d.unshift(c);o.push(c);}
  else if(k.family==='finite_memory'){let q=k.rank[a]+k.offset;for(let j=0;j<mem.length;j++)q+=mem[j]*k.weight[j];state=(state+1+q%82)%83;o.push(d[state]);mem.shift();mem.push(k.rank[a]);}
  else {d=k.actions[a].map(p=>d[p]);o.push(d[0]);}
 }
 return o;
}
function decode(k,ct){
 let d=k.deck.slice(),pt=[],mem=new Array(k.width||0).fill(0),state=0;
 for(let c of ct){let a;
  if(k.family==='shared_class'){a=k.read.findIndex(p=>d[p]===c);assert(a>=0);d=k.shuffles[k.classes[a]].map(p=>d[p]);}
  else if(k.family==='recency'){a=k.read.indexOf(d.indexOf(c));assert(a>=0);d.splice(k.read[a],1);d.unshift(c);}
  else if(k.family==='finite_memory'){let next=d.indexOf(c),q=(next-state+83)%83-1-k.offset;for(let j=0;j<mem.length;j++)q-=mem[j]*k.weight[j];q=((q%82)+82)%82;a=k.rank.indexOf(q);assert(a>=0);state=next;mem.shift();mem.push(q);}
  else{a=k.actions.findIndex(s=>d[s[0]]===c);assert(a>=0);d=k.actions[a].map(p=>d[p]);}
  pt.push(a);
 }
 return pt;
}
function lcp(a,b){let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;}
function source(c,r){
 let {text:s,alphabet:alpha,tree:t}=c,node=t.candidates[r.below(t.candidates.length)],a=node.a24[r.below(node.a24.length)],b=node.b20;
 function branches(ps,p,n){let gs={};for(let x of ps)(gs[s[x+p]]??=[]).push(x);return sample(Object.keys(gs).sort(),n,r).map(v=>gs[v][r.below(gs[v].length)]);}
 let p=[...branches(t.at24[a],24,3),...branches(node.b5,5,2),...branches(t.at20[b],20,3)];
 // Reorder the two short five-character leaves around the nine-character leaf.
 let positions=[...p.slice(0,3),p[3],node.b9[r.below(node.b9.length)],p[4],...p.slice(5)];
 let plaintext=positions.map((p,i)=>[...s.slice(p,p+LENGTHS[i])].map(x=>alpha.indexOf(x)));
 return {positions,plaintext};
}
function entropy(a){let n=a.reduce((x,y)=>x+y,0);return n?-a.reduce((s,v)=>s+(v?v/n*Math.log(v/n):0),0):0;}
function mean(a){return a.length?a.reduce((x,y)=>x+y,0)/a.length:0;}
function quant(a,p){if(!a.length)return 0;a=a.slice().sort((x,y)=>x-y);return a[Math.floor(p*(a.length-1))];}
function hist(s,n=83){let a=new Array(n).fill(0);for(let v of s)a[v]++;return a;}
function rank(a){
 a=a.map(r=>r.slice());let r=0,n=a.length;
 for(let col=0;col<n&&r<n;col++){
  let j=r;for(let t=r+1;t<n;t++)if(Math.abs(a[t][col])>Math.abs(a[j][col]))j=t;
  if(Math.abs(a[j][col])<1e-9)continue;[a[j],a[r]]=[a[r],a[j]];
  for(let t=r+1;t<n;t++){let q=a[t][col]/a[r][col];if(Math.abs(q)<1e-15)continue;for(let k=col+1;k<n;k++)a[t][k]-=q*a[r][k];a[t][col]=0;}
  r++;
 }return r;
}
function isomorphs(S){
 let maxev=0,maxlen=0,total=0,counts=[0,0,0,0],fraction=0;
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  let x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   let lo=Math.max(0,-off),hi=Math.min(x.length,y.length-off);if(hi-lo<24)continue;
   let e=lo,last=-1,distinct=0,ident=0,map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let s=lo;s<hi;s++){
    while(e<hi){let u=x[e],v=y[e+off];if((map[u]!==-1&&map[u]!==v)||(rev[v]!==-1&&rev[v]!==u))break;if(cnt[u]===0){map[u]=v;rev[v]=u;distinct++;}cnt[u]++;ident+=(u===v);e++;}
    let L=e-s,ev=L-distinct;
    if(e>last){if(L>=24&&4*ident<=L){maxev=Math.max(maxev,ev);if(ev>=3){maxlen=Math.max(maxlen,L);total+=ev;fraction=Math.max(fraction,ev/L);}for(let k=0;k<4;k++)counts[k]+=(ev>=[3,5,7,9][k]);}last=e;}
    let u=x[s],v=y[s+off];cnt[u]--;ident-=(u===v);if(cnt[u]===0){map[u]=-1;rev[v]=-1;distinct--;}
   }
  }
 }
 return [maxev,maxlen,...counts,total,fraction];
}
function features(S,only=null){
 let names=[],values=[],groups=[];const wanted=only?new Set(only):null;
 const add=(n,v,g)=>{if(!wanted||wanted.has(n)){assert(Number.isFinite(v),'nonfinite '+n);names.push(n);values.push(v);groups.push(g);}};
 const use=g=>!wanted||[...wanted].some(n=>n.startsWith(g+':'));
 let full=S.flat(),late=S.map(s=>s.slice(49)),freq=hist(full),n=full.length;
 if(use('frequency')){
  let sorted=freq.slice().sort((a,b)=>b-a),mu=n/83,sd=Math.sqrt(mean(freq.map(v=>(v-mu)**2))),supports=S.map(s=>new Set(s).size);
  for(let [k,v] of Object.entries({support:sorted.filter(Boolean).length,entropy:entropy(freq)/Math.log(83),maximum:sorted[0],minimum:sorted[82],cv:sd/mu,chi2:freq.reduce((s,v)=>s+(v-mu)**2/mu,0),top5:sorted.slice(0,5).reduce((a,b)=>a+b,0)/n,collision:freq.reduce((s,v)=>s+v*(v-1),0)/(n*(n-1)),skew:mean(freq.map(v=>((v-mu)/(sd||1))**3)),gini:freq.reduce((s,v)=>s+freq.reduce((t,w)=>t+Math.abs(v-w),0),0)/(2*83*n),message_support_mean:mean(supports),message_support_min:Math.min(...supports)}))add('frequency:'+k,v,0);
 }
 if(use('lags'))for(let [label,ss] of [['full',S],['late',late]])for(let lag=1;lag<=40;lag++){
  let h=0,d=0;for(let s of ss)for(let t=lag;t<s.length;t++){h+=(s[t]===s[t-lag]);d++;}add('lags:'+label+':'+lag,h/d,1);
 }
 if(use('recurrence'))for(let [label,ss] of [['full',S],['late',late]]){
  let bins=new Array(8).fill(0),gaps=[],den=0;
  for(let s of ss){let last=new Int16Array(83).fill(-1);for(let t=0;t<s.length;t++){let q=last[s[t]]<0?Infinity:t-last[s[t]],b=q===Infinity?7:q<=2?0:q<=4?1:q<=8?2:q<=16?3:q<=32?4:q<=64?5:6;bins[b]++;if(q<Infinity)gaps.push(q);last[s[t]]=t;den++;}}
  bins.forEach((v,i)=>add('recurrence:'+label+':bin'+i,v/den,2));add('recurrence:'+label+':mean_gap',mean(gaps),2);add('recurrence:'+label+':median_gap',quant(gaps,.5),2);
 }
 if(use('isomorphs')){
  let iso=isomorphs(S.map(s=>s.slice(25)));['max_strength','max_length_strength3','count3','count5','count7','count9','total_strength3','max_strength_fraction'].forEach((x,i)=>add('isomorphs:'+x,iso[i],3));
 }
 if(use('divergence')||use('rejoin')){
  let curves=ids(40).map(()=>[]),triples=[],runs=[],diff4=0,isolated=0,firsts=[],tripleruns=[];
  for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
   let cp=lcp(S[i],S[j]),bits=ids(Math.min(S[i].length,S[j].length)-cp).map(t=>S[i][t+cp]===S[j][t+cp]);
   for(let k=1;k<=40;k++)if(k<bits.length)curves[k-1].push(+bits[k]);
   if(([0,1,2].includes(i)&&[0,1,2].includes(j))||([6,7,8].includes(i)&&[6,7,8].includes(j)))triples.push(mean(bits.slice(1,41)));
   let first=bits.findIndex((v,t)=>t>0&&v);firsts.push(first<0?bits.length:first);
   for(let t=0;t<bits.length;){let u=t+1;while(u<bits.length&&bits[t]===bits[u])u++;if(bits[t]){runs.push(u-t);if(([0,1,2].includes(i)&&[0,1,2].includes(j))||([6,7,8].includes(i)&&[6,7,8].includes(j)))tripleruns.push(u-t);}else if(u-t===4)diff4++;t=u;}
   for(let t=1;t+1<bits.length;t++)isolated+=(!bits[t]&&bits[t-1]&&bits[t+1]);
  }
  curves.forEach((a,i)=>add('divergence:offset'+(i+1),mean(a),4));
  add('divergence:early1_10',mean(curves.slice(0,10).map(mean)),4);add('divergence:early11_25',mean(curves.slice(10,25).map(mean)),4);add('divergence:late26_40',mean(curves.slice(25).map(mean)),4);add('divergence:triple_mean1_40',mean(triples),4);
  for(let k of [2,3,5,8])add('rejoin:run_count'+k,runs.filter(v=>v>=k).length,5);
  add('rejoin:max_run',Math.max(0,...runs),5);add('rejoin:triple_max_run',Math.max(0,...tripleruns),5);add('rejoin:median_first',quant(firsts,.5),5);add('rejoin:mean_first',mean(firsts),5);add('rejoin:difference_runs4',diff4,5);add('rejoin:isolated_differences',isolated,5);
 }
 if(use('position'))for(let k=0;k<10;k++){
  let v=S.flatMap(s=>s.slice(Math.floor(s.length*k/10),Math.floor(s.length*(k+1)/10)));
  add('position:entropy_decile'+k,entropy(hist(v))/Math.log(83),6);add('position:mean_decile'+k,mean(v),6);
 }
 if(use('transitions')){
  let m=ids(83).map(()=>new Array(83).fill(0)),count=0;for(let s of late)for(let t=1;t<s.length;t++){m[s[t-1]][s[t]]++;count++;}
  let flat=m.flat(),rows=m.map(r=>r.reduce((a,b)=>a+b,0)),cols=ids(83).map(j=>m.reduce((s,r)=>s+r[j],0)),joint=entropy(flat),cond=joint-entropy(rows),reverse=0,asym=0,paired=0;
  for(let i=0;i<83;i++)for(let j=0;j<83;j++){reverse+=Math.min(m[i][j],m[j][i]);asym+=Math.abs(m[i][j]-m[j][i]);paired+=(m[i][j]>0&&m[j][i]>0);}
  add('transitions:rank',rank(m),7);add('transitions:joint_entropy',joint,7);add('transitions:conditional_entropy',cond,7);add('transitions:mutual_information',entropy(cols)-cond,7);add('transitions:support',flat.filter(Boolean).length,7);add('transitions:max_count',Math.max(...flat),7);add('transitions:reverse_mass',reverse/count,7);add('transitions:asymmetry',asym/(2*count),7);add('transitions:reciprocal_support',paired,7);
 }
 if(use('endpoints')){
  let first=S.map(s=>s[0]),last=S.map(s=>s.at(-1));add('endpoints:first_support',new Set(first).size,8);add('endpoints:last_support',new Set(last).size,8);add('endpoints:last_entropy',entropy(hist(last)),8);add('endpoints:first_mean',mean(first),8);add('endpoints:last_mean',mean(last),8);add('endpoints:first_last_equal',S.filter(s=>s[0]===s.at(-1)).length,8);add('endpoints:last_collisions',hist(last).reduce((s,v)=>s+v*(v-1)/2,0),8);add('endpoints:last_seen_before',S.filter(s=>s.slice(0,-1).includes(s.at(-1))).length,8);
 }
 if(use('drift')){
  let tv=[],de=[],dm=[],slopes=[];
  for(let s of S){let mid=Math.floor(s.length/2),a=hist(s.slice(0,mid)).map(v=>v/mid),b=hist(s.slice(mid)).map(v=>v/(s.length-mid));tv.push(a.reduce((t,v,i)=>t+Math.abs(v-b[i]),0)/2);de.push((entropy(b)-entropy(a))/Math.log(83));dm.push(mean(s.slice(mid))-mean(s.slice(0,mid)));let xmu=(s.length-1)/2,ymu=mean(s);slopes.push(s.reduce((v,y,i)=>v+(i-xmu)*(y-ymu),0)/s.reduce((v,_,i)=>v+(i-xmu)**2,0));}
  add('drift:mean_tv',mean(tv),9);add('drift:max_tv',Math.max(...tv),9);add('drift:mean_entropy_change',mean(de),9);add('drift:mean_abs_entropy_change',mean(de.map(Math.abs)),9);add('drift:mean_label_change',mean(dm),9);add('drift:mean_abs_label_change',mean(dm.map(Math.abs)),9);add('drift:mean_slope',mean(slopes),9);add('drift:mean_abs_slope',mean(slopes.map(Math.abs)),9);
 }
 if(use('alignment'))for(let off=-10;off<=10;off++){
  let h=0,d=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let t=Math.max(25,25-off);t<Math.min(S[i].length,S[j].length-off);t++){h+=(S[i][t]===S[j][t+off]);d++;}add('alignment:offset'+off,h/d,10);
 }
 if(use('residues'))for(let mod of [2,3,5,7]){
  let h=hist(full.map(v=>v%mod),mod),chi=0;for(let r=0;r<mod;r++){let expected=n*ids(83).filter(v=>v%mod===r).length/83;chi+=(h[r]-expected)**2/expected;}
  let same=0,adj=0;for(let s of late)for(let t=1;t<s.length;t++){same+=(s[t]%mod===s[t-1]%mod);adj++;}add('residues:chi2_mod'+mod,chi,11);add('residues:adjacent_same_mod'+mod,same/adj,11);
 }
 return {names,values,groups};
}
function declare(){
 guard('predeclare schema, priors and multiplicity before new Eye statistics');
 const dummy=LENGTHS.map(n=>ids(n).map(i=>i%83)),schema=features(dummy);
 put('SCHEMA.json',{names:schema.names,groups:schema.groups,group_names:GROUPS,statistics:schema.names.length});
 put('PROTOCOL.json',{created_utc:new Date().toISOString(),start_utc:'2026-10-25T13:37:55Z',deadline_utc:new Date(DEADLINE).toISOString(),seed:SEED,
  families:FAMS,discovery_per_family:1024,discovery_per_language:512,discovery_train_per_language:128,discovery_calibrate_per_language:128,discovery_test_per_language:256,
  fresh_per_family:16384,fresh_language_balance:[8192,8192],fresh_scope:'Only statistics beyond the empirical 1st/99th percentiles in all seven initial family mixtures are remeasured; all original battery columns remain in the correction. Fresh random keys and source-window draws. No retuning.',
  statistics:schema.names.length,framing:'c0 excluded as opaque metadata, all c1 events retained, independent common reset before each message. Known length and full 36-pair opening trie conditioned by genuine equal natural plaintext starts. No target/key selection.',
  sources:get('SOURCES.json'),
  key_laws:{full_xgak:'Independent random per-letter permutations conditional on distinct nonzero images at read slot0; random initial deck; emit after update. XGAK complete tail permutations, no repeated-output guarantee violations.',
   shared_class:'Random balanced three-way partition and distinct letter read slots; random class permutations conditional on all-pairs no-doubles; emit before class update; random initial deck.',
   in_faro:'83-card in42 permutation [42,0,43,1,...,82,40,41], conjugated by uniformly sampled distinct cuts0..80, excluding ambiguous read images81/82; random deck; post-update top emission.',
   cuts_swaps:'Distinct cuts1..82, followed by1/2/3 random tail transpositions per letter (number uniform per key); top unchanged by swaps; post-update top emission.',
   recency:'A distinct ranks from1..82 including82, uniform conditional subset, random letter assignment; emit selected card then move to front; random deck. Repairs prior far-read-only source limitation.',
   finite_memory:'Width uniform1/3/5; random plaintext rank permutation; weights independently half1/half uniform0..81; gap=1+(current_rank+weighted preceding ranks+offset)%82, advance mod83; random label permutation; reset zero memory/state.',
   seeded_deck:'Uniform nine recipes = MSVC15 modulo/Park-Miller scaled/MT19937 modulo x constrained full-XGAK/shared-class/in-faro; uniform32bit seed; descending Fisher-Yates for all key selections. Complete supplied-key generation, no seed search.'},
  statistics_definition:'Code and schema frozen by source hashes before Eye measurement. Full/late49 lags1..40; recurrence bins <=2,<=4,<=8,<=16,<=32,<=64,>64,unseen; isomorph windows after25, length>=24, numerical identity<=25%, maximal per diagonal, strength=length-distinct; post-fork curves and rejoin runs; normalized-position deciles; late49 transition rank/entropy; endpoints/drift; post25 alignments; residues with exact83-label expected proportions.',
  extremes:'Inclusive empirical lower/upper tails with add-one, doubled minimum for two-sided p. Initial screen requires either tail<=.01 in each family; family tails may differ, reported explicitly.',
  global_test:'For statistic j, p_global=max_f p_two_sided(j,f), an intersection-union test of being incompatible with every specified family-mixture law. Holm correction over all original battery columns; unselected columns have p=1. Fresh global adjusted p<=.05 and initial all-family screen => confirmed ensemble anomaly. No claim about all parameter choices or all source priors.',
  per_family:'Separate Holm across7*m tests for discovery family-specific tables; discovery resolution may preclude significance. Percentile counts remain descriptive.',
  fit:'Training first128/lang; each column training mean/SD (floor1e-9), z^2 capped100, average within12groups then average groups. Joint split-conformal p from next128/lang, heldout256/lang self-coverage; descriptive rank by joint p then distance. Also report within-family count of target columns outside central98%. No posterior family probabilities.',
  null_controls:'Fresh uniform no-hold Markov messages with exact opening trie produced by shared source indices; random common-label relabeling controls numeric features; detector plants and selected independent Python oracles before target. Existing known anomalies are not new independent discoveries.',
  no_unknown_key_fit:true,original_key_gate_credit:0,source_pins:{js:sha(fs.readFileSync(__filename)),python:sha(fs.readFileSync(path.join(ROOT,'scripts/anomaly_scan_20261025.py')))}});
 console.log(JSON.stringify({statistics:schema.names.length}));
}
function legal(k,A){
 if(k.family==='shared_class'){for(let a=0;a<A;a++)for(let b=0;b<A;b++)assert(k.shuffles[k.classes[a]][k.read[b]]!==k.read[a]);}
 else if(k.actions){assert(new Set(k.actions.map(q=>q[0])).size===A);assert(k.actions.every(q=>q[0]!==0&&new Set(q).size===83));}
 else if(k.family==='recency')assert(k.read.includes(82)&&Math.min(...k.read)>0&&new Set(k.read).size===A);
}
function controls(){
 guard('public generator, geometry, detector and battery controls');
 let corpora={en:get('generated/CORPUS_en.json'),fi:get('generated/CORPUS_fi.json')},rows=[],roundtrips=0,pairs=0;
 for(let lang of ['en','fi'])for(let f of FAMS){let c=corpora[lang],A=c.alphabet.length;
  for(let t=0;t<4;t++){
   let r=rng(SEED+100000+1000*FAMS.indexOf(f)+100*t+(lang==='fi'?1:0)),p=source(c,r),k=key(f,A,r);legal(k,A);let ct=p.plaintext.map(pt=>encode(k,pt));
   let cps=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cps.push(lcp(p.plaintext[i],p.plaintext[j]));eq(cps,PREFIX);
   eq(ct.map(x=>x.length),LENGTHS);let cc=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cc.push(lcp(ct[i],ct[j]));eq(cc,PREFIX);
   ct.forEach((x,j)=>{eq(decode(k,x),p.plaintext[j]);assert(x.every((v,t)=>!t||v!==x[t-1]));roundtrips++;});
   if(t===0)for(let a=0;a<A;a++)for(let b=0;b<A;b++){let x=encode(k,[a,b]);assert(x[0]!==x[1]);eq(decode(k,x),[a,b]);pairs++;}
   let ft=features(ct);eq(ft.names,get('SCHEMA.json').names);rows.push({lang,family:f,trial:t,source:p,key:k,ciphertext:ct,features:ft.values});
  }
 }
 let x=ids(27).concat([0,1,2,3,4,5,6]),y=x.map(v=>(v+31)%83);assert(isomorphs([x,y])[0]===7);assert(isomorphs([ids(34),ids(34).map(v=>v+35)])[0]===0);
 assert(rank(ids(83).map(i=>ids(83).map(j=>+(i===j))))===83);assert(rank(ids(83).map(()=>new Array(83).fill(1)))===1);
 put('generated/CONTROL_ORACLES.json',rows);put('JS_CONTROLS.json',{status:'PASS',created_utc:new Date().toISOString(),roundtrips,all_two_letter_pairs:pairs,source_and_ciphertext_geometry_pairs:rows.length*36,detector_plants:2,rank_plants:2,independent_python_required_before_target:true});
 console.log(JSON.stringify({status:'PASS',roundtrips,pairs,packets:rows.length}));
}
function measure(f,batch='discovery'){
 guard('simulate '+f+' '+batch);assert(get('PYTHON_CONTROLS.json').status==='PASS');let protocol=get('PROTOCOL.json');
 let fresh=batch==='fresh',selected=null;
 if(fresh&&!get('DISCOVERY.json').all_family_screen.length){put('FRESH_'+f+'.json',{status:'NOT_NEEDED_NO_ALL_FAMILY_SCREEN',sets:0});return;}
 let n=fresh?protocol.fresh_per_family:protocol.discovery_per_family,corpora={en:get('generated/CORPUS_en.json'),fi:get('generated/CORPUS_fi.json')},rows=[],checks=[],recipes={},start=Date.now();
 for(let t=0;t<n;t++){
  guard();let lang=t%2?'fi':'en',c=corpora[lang],r=rng(SEED+(fresh?1000000000:200000)+FAMS.indexOf(f)*1000000+t*17),p=source(c,r),k=key(f,c.alphabet.length,r),ct=p.plaintext.map(pt=>encode(k,pt));
  legal(k,c.alphabet.length);ct.forEach(x=>assert(x.every((v,t)=>!t||v!==x[t-1])));
  if(t<8){ct.forEach((x,j)=>eq(decode(k,x),p.plaintext[j]));checks.push({family:f,trial:t,lang,source:p,key:k,ciphertext:ct,features:features(ct,selected).values});}
  let ft=features(ct,selected);rows.push({trial:t,lang,values:ft.values});
  if(k.recipe){let s=k.recipe.rng+'/'+k.recipe.bank;recipes[s]=(recipes[s]||0)+1;}
  if(t%256===0)console.log(JSON.stringify({batch,family:f,completed:t,total:n,elapsed_s:(Date.now()-start)/1000}));
 }
 put('generated/'+batch.toUpperCase()+'_'+f+'.json',{names:get('SCHEMA.json').names,rows});put('generated/'+batch.toUpperCase()+'_CHECKS_'+f+'.json',checks);
 put(batch.toUpperCase()+'_'+f+'.json',{status:'COMPLETE',family:f,batch,sets:n,english:n/2,finnish:n/2,statistics:get('SCHEMA.json').statistics,recipes,elapsed_s:(Date.now()-start)/1000,completed_utc:new Date().toISOString()});
}
function nullControls(){
 guard('matched random-message and common-label controls before target');
 let corpus=get('generated/CORPUS_en.json'),schema=get('SCHEMA.json'),rows=[],maxerr=0;
 for(let trial=0;trial<128;trial++){
  let r=rng(SEED+400000000+trial*31),p=source(corpus,r),root={last:-1,children:new Map()},ct=[];
  for(let pt of p.plaintext){let node=root,o=[];for(let a of pt){if(!node.children.has(a)){let used=[...node.children.values()].map(x=>x.last),allowed=ids(83).filter(x=>x!==node.last&&!used.includes(x));node.children.set(a,{last:allowed[r.below(allowed.length)],children:new Map()});}node=node.children.get(a);o.push(node.last);}ct.push(o);}
  let cps=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cps.push(lcp(ct[i],ct[j]));eq(cps,PREFIX);
  let a=features(ct),perm=shuffle(ids(83),r),b=features(ct.map(s=>s.map(v=>perm[v])));
  for(let j=0;j<a.names.length;j++){
   let name=a.names[j],numeric=name.startsWith('residues:')||name.startsWith('position:mean_')||['endpoints:first_mean','endpoints:last_mean','drift:mean_label_change','drift:mean_abs_label_change','drift:mean_slope','drift:mean_abs_slope'].includes(name);
   if(!numeric){let err=Math.abs(a.values[j]-b.values[j]);assert(err<1e-8,'label-invariance '+name);maxerr=Math.max(maxerr,err);}
  }
  rows.push({trial,values:a.values});
 }
 put('generated/NULL_FEATURES.json',{names:schema.names,rows});put('NULL_CONTROLS.json',{status:'PASS',packets:rows.length,statistics:schema.statistics,law:'Uniform no-hold children, distinct at source-prefix forks; independent random trie histories; exact lengths and source opening trie.',common_label_permutations:rows.length,max_invariant_error:maxerr,created_utc:new Date().toISOString()});
 console.log(JSON.stringify({status:'PASS',packets:rows.length,max_invariant_error:maxerr}));
}
function target(){
 guard('single exposed all-nine target measurement');assert(get('PYTHON_CONTROLS.json').status==='PASS');
 let b=fs.readFileSync(path.join(ROOT,'data/derived/messages.json'));assert(sha(b)==='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');
 let d=JSON.parse(b).messages,S=NAMES.map(n=>d[n].values.slice(1));eq(S.map(s=>s.length),LENGTHS);let cps=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cps.push(lcp(S[i],S[j]));eq(cps,PREFIX);
 let ft=features(S);eq(ft.names,get('SCHEMA.json').names);put('EYE_FEATURES.json',{input:'data/derived/messages.json',sha256:sha(b),created_utc:new Date().toISOString(),values:ft.values});
 console.log(JSON.stringify({status:'PASS',statistics:ft.values.length}));
}
module.exports={source,key,encode,decode,features,isomorphs,rng,legacyRng,rank,legal,declare,controls,measure,target,nullControls};
if(require.main===module){let [stage,f,batch]=process.argv.slice(2);guard();({declare,controls,measure,target,nullControls}[stage]||(()=>{throw Error('stage')}))(f,batch);}
