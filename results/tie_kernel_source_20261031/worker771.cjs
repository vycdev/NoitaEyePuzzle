process.stderr.write('771_NODE_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),readline=require('readline');
const ROOT=path.resolve(__dirname,'../..'),P=ROOT+'/results/whole_window_source_20261031',X=require(P+'/source757.cjs');
const S=X.S,M=require(P+'/generated/pinned745/machine740.cjs'),TC=require(X.O+'/tc109.cjs'),Core=require(X.O+'/core.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let n=crypto.createHash('sha256').update(JSON.stringify([771000000,...tags])).digest().readUInt32LE(0);return{below(k){if(k<=0)throw Error('rng');n=n+0x6D2B79F5|0;let t=Math.imul(n^n>>>15,1|n);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*k);}};}
function shuffled(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const cache=new Map();function words(book){if(!cache.has(book.book))cache.set(book.book,[...book.text.matchAll(/[^ ]+ */g)].map(m=>({at:m.index,text:m[0]})));return cache.get(book.book);}
const TREE=[[0,1,2],[3,4,5,6,7,8],[4,6,7,8],[6,7,8]],BLOCKS=[[0,1,2],[4,6,7,8]];
function fork(i,j){return Math.max(...[[[0,1,2,3,4,5,6,7,8],2],[[0,1,2],24],[[3,4,5,6,7,8],5],[[4,6,7,8],9],[[6,7,8],20]].filter(([g])=>g.includes(i)&&g.includes(j)).map(x=>x[1]));}
const PACKS=new Map();
function combinations(a,n){if(!n)return[[]];if(a.length<n)return[];return combinations(a.slice(1),n-1).map(v=>[a[0],...v]).concat(combinations(a.slice(1),n));}
function packs(dial){
 if(PACKS.has(dial.id))return PACKS.get(dial.id);
 let prototypes=dial.lengths.map((n,j)=>({kind:'quotation',length:n,segment:j,choices:j===0?[BLOCKS[0]]:combinations(BLOCKS[1],dial.copies[j])}));
 if(dial.shape==='OVERLAP')prototypes=[{kind:'quotation',length:dial.L+24,segment:0,overlap:[0,24],choices:[BLOCKS[0]]},{kind:'quotation',length:dial.L,segment:1,internal_lag:40,choices:[BLOCKS[1]]}];
 let profiles=[];function enumerate(j,qs){if(j<prototypes.length){let p=prototypes[j];for(let members of p.choices)enumerate(j+1,qs.concat([{...p,members:members.slice(),choices:undefined}]));return;}profiles.push(qs);}enumerate(0,[]);
 let feasible=[],capacities=[];
 for(let original of profiles){
  // Enumeration shares prefix objects; each realized profile owns its state.
  let specs=JSON.parse(JSON.stringify(original));
  let busy=S.L.map((n,i)=>Array.from({length:n},(_,t)=>t<=S.OPEN[i])),valid=true;
  for(let q of specs){q.starts=Array(q.members.length).fill(0);q.copies=[];if(q.internal_lag)q.internal_body=q.members.reduce((a,b)=>S.L[a]>S.L[b]?a:b);}
  for(let i=0;i<9;i++){
   let jobs=specs.filter(q=>q.members.includes(i)),total=jobs.reduce((a,q)=>a+q.length+(dial.shape==='NEAR_INDEL'?1:0)+(q.internal_body===i?q.internal_lag:0),0)+Math.max(0,jobs.length-1),slack=S.L[i]-S.OPEN[i]-1-total;
   if(slack<0){valid=false;break;}let at=S.OPEN[i]+1+slack;
   for(let q of jobs){q.starts[q.members.indexOf(i)]=at;let n=q.length+(dial.shape==='NEAR_INDEL'?1:0);busy[i].fill(true,at,at+n);if(q.internal_body===i){q.internal_start=at+q.internal_lag;busy[i].fill(true,q.internal_start,q.internal_start+n);at+=q.internal_lag;}at+=n+1;}
  }
  if(!valid)continue;
  if(dial.tile){
   let schedule=[],groups=dial.k===3?[[0,1,2]]:[[0,1,2],[6,7,8]];
   for(let members of groups){let t=fork(members[0],members[1])+dial.h+1,n=dial.t;
    if(!members.every(i=>t>S.OPEN[i]&&t+n<S.L[i]&&!busy[i].slice(t-1,t+n+1).some(Boolean))){valid=false;break;}
    schedule.push({t,n,members});for(let i of members)busy[i].fill(true,t,t+n);
   }
   if(valid)feasible.push({specs,busy,tileSchedule:schedule});continue;
  }
  let tiles=[],dp=[new Set([0])];
  for(let t=2;t<=56;t+=3){
   let candidates=[];
   for(let mask=1;mask<512;mask++){
    let members=[];for(let i=0;i<9;i++)if(mask>>i&1)members.push(i);
    // Short six-way tiles are legal: separators prevent a 24-letter class.
    // The <=5 condition is checked on final long-window components separately.
    if(members.length<2||!TREE.some(g=>members.every(i=>g.includes(i))))continue;
    if(!members.every(i=>t>=S.OPEN[i]+dial.h+1&&t+2<S.L[i]&&!busy[i].slice(t-1,t+3).some(Boolean)))continue;
    if(members.some(i=>members.some(j=>i<j&&t+1>fork(i,j)+32)))continue;
    candidates.push({mask,members,cost:members.length*(members.length-1)/2});
   }
   let options=new Map();function part(mask,cost,groups){if(mask===511){if(!options.has(cost))options.set(cost,groups);return;}let i=0;while(mask>>i&1)i++;part(mask|1<<i,cost,groups);for(let q of candidates)if(q.mask>>i&1&&!(q.mask&mask))part(mask|q.mask,cost+q.cost,groups.concat([q.members]));}part(0,0,[]);
   tiles.push({t,options});let nxt=new Set();for(let old of dp.at(-1))for(let c of options.keys())nxt.add(old+c);dp.push(nxt);
  }
  capacities.push({members:specs.map(q=>q.members),attainable:[...dp.at(-1)].map(x=>2*x).sort((a,b)=>a-b)});
  if(dp.at(-1).has(dial.B/2))feasible.push({specs,busy,tiles,dp});
 }
 let result={feasible,profiles:profiles.length,capacities};PACKS.set(dial.id,result);return result;
}
function make(law,trial,attempt=0){
 const b=S.base(trial),book=S.Books.load()[trial%9];
 if(law==='BASELINE')return{...b,A:book.alphabet.length,alphabet:book.alphabet,law,trial,source_hash:sha(b.pt),language:book.language};
 const dial=JSON.parse(fs.readFileSync(__dirname+'/SETTINGS.json')).settings.find(x=>x.id===law);if(!dial)throw Error('law');
 const r=attempt===0?rng('source',law,trial):rng('source',law,trial,'validity_retry',attempt),ww=words(book),A=book.alphabet.length,used=new Set(),plans=[];
 function donor(n){for(let z=0;z<100000;z++){let w=ww[r.below(ww.length)],at=Math.min(w.at,book.text.length-n);if(Array.from({length:n},(_,k)=>book.book+':'+(at+k)).some(x=>used.has(x)))continue;for(let k=0;k<n;k++)used.add(book.book+':'+(at+k));return{at,tokens:[...book.text.slice(at,at+n)].map(c=>book.alphabet.indexOf(c)),provenance:Array.from({length:n},(_,k)=>book.book+':'+(at+k))};}throw Error('donor exhaustion');}
 const pack=packs(dial);if(!pack.feasible.length)return{status:'CAPACITY_INFEASIBLE',law,trial,B:dial.B,profile_count:pack.profiles,capacities:pack.capacities,scope:'All right-stacked quote membership profiles and exact three-clock tile-grid partitions; no global arbitrary-placement impossibility claim'};
 const chosen=pack.feasible[r.below(pack.feasible.length)],specs=JSON.parse(JSON.stringify(chosen.specs)),busy=chosen.busy.map(s=>s.slice()),tiles=chosen.tiles,dp=chosen.dp,target=dial.B/2;
 let left=target;
 if(dial.tile){for(let q of chosen.tileSchedule)plans.push({kind:'same_clock',members:q.members,starts:q.members.map(()=>q.t),length:q.n,separator:q.t+q.n});}
 else
 for(let j=tiles.length-1;j>=0;j--){let q=tiles[j],choices=[...q.options.keys()].filter(c=>dp[j].has(left-c)),c=choices[r.below(choices.length)];for(let members of q.options.get(c)){plans.push({kind:'same_clock',members,starts:members.map(()=>q.t),length:2,separator:q.t+2});for(let i of members)busy[i].fill(true,q.t,q.t+2);}left-=c;}
 let v=b.pt.map((s,i)=>s.map((a,t)=>({a,p:'protected:'+i+':'+t}))),fill=[];
 for(let i=0;i<9;i++)for(let t=S.OPEN[i]+1;t<S.L[i];t++)if(!busy[i][t]){
  let z;
  do{if(!fill.length){let w=ww[r.below(ww.length)];fill=[...w.text].map((c,k)=>({a:book.alphabet.indexOf(c),p:book.book+':'+(w.at+k)}));}z=fill.shift();}while(used.has(z.p));used.add(z.p);v[i][t]=z;
 }
 for(let q of specs){
  const d=donor(q.length);Object.assign(q,d);q.book=book.book;
  for(let k=0;k<q.members.length;k++){
   let tokens=q.tokens.slice(),provenance=q.provenance.slice(),edits=[];
   if(dial.shape==='NEAR_SUB'){
    let positions=shuffled(Array.from({length:Math.floor(q.length*3/4)-Math.ceil(q.length/4)},(_,z)=>z+Math.ceil(q.length/4)),r).slice(0,dial.e).sort((a,b)=>a-b);
    for(let at of positions){let a;do{a=r.below(A);}while(a===tokens[at]||a===tokens[at-1]||a===tokens[at+1]);edits.push({kind:'substitution',at,old:tokens[at],value:a});tokens[at]=a;provenance[at]='edit:'+q.segment+':'+k+':'+at;}
   }else if(dial.shape==='NEAR_INDEL'){
    let at=Math.ceil(q.length/4)+r.below(Math.floor(q.length*3/4)-Math.ceil(q.length/4)),a;do{a=r.below(A);}while(a===tokens[at-1]||a===tokens[at]);tokens.splice(at,0,a);provenance.splice(at,0,'insert:'+q.segment+':'+k);edits.push({kind:'insertion',at,value:a});
   }
   let i=q.members[k],at=q.starts[k];for(let z=0;z<tokens.length;z++)v[i][at+z]={a:tokens[z],p:provenance[z]};q.copies.push({body:i,start:at,tokens,provenance,edits});
  }
  plans.push(q);
  if(q.internal_lag){let i=q.internal_body,at=q.internal_start;for(let z=0;z<q.length;z++)v[i][at+z]={a:q.tokens[z],p:q.provenance[z]};q.copies.push({body:i,start:at,tokens:q.tokens.slice(),provenance:q.provenance.slice(),edits:[],internal:true});}
 }
 for(let q of plans.filter(q=>q.kind==='same_clock')){
  const d=donor(q.length);Object.assign(q,d);q.book=book.book;
  for(let i of q.members)for(let z=0;z<q.length;z++)v[i][q.starts[0]+z]={a:d.tokens[z],p:d.provenance[z]};
 }
 // Pairwise untied separators are drawn as public one-letter windows. They
 // are never inside a quotation or tile; whole reserved windows are immutable.
 const neq=new Map();
 for(let q of plans.filter(q=>q.kind==='same_clock'))for(let t of[q.starts[0]-1,q.separator]){
  if(!neq.has(t))neq.set(t,[]);neq.get(t).push(q.members);
 }
 for(let[t,groups]of neq){let assigned=new Map();for(let i of new Set(groups.flat())){let forbidden=new Set(groups.filter(g=>g.includes(i)).flat().filter(j=>j!==i&&assigned.has(j)).map(j=>assigned.get(j)));let d;do{d=donor(1);}while(forbidden.has(d.tokens[0]));v[i][t]={a:d.tokens[0],p:d.provenance[0]};assigned.set(i,d.tokens[0]);}}
 const pt=v.map(s=>s.map(x=>x.a));const out={trial,law,A,alphabet:book.alphabet,language:book.language,book:b.book,pt,source_hash:sha(pt),provenance:v.map(s=>s.map(x=>x.p)),plan:{dial,windows:plans,tie_pair_sites:dial.B,retained_inherited_postfork_coordinates:0,packing:'enumerate every public-block member profile; right-stack whole quotes; enumerate exact tile partitions and budget DP; seeded feasible profile/path; no stochastic rejection',profiles:pack.profiles,feasible_profiles:pack.feasible.length,base_hash:sha(b.pt)},attempts:1};
 require(P+'/generated/pinned745/source743.cjs').audit(out,b);return out;
}
function keys(A,trial){let c=Core.key('RA12',TC.makeKey({m:16,level:3,c:.015673386,trial},A),trial);return Object.fromEntries(['K0','R_6_3','IRREG_6_1'].map(id=>[id,M.key(id,c,A,trial)]));}
async function main(){for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){let q=JSON.parse(line),out;
 if(q.mode==='keys')out=keys(q.A,q.trial);
 else if(q.mode==='low')out=require(ROOT+'/results/flat_arm_redteam_20261030/factory751.cjs').low(q.A,q.language,q.trial);
 else if(q.mode==='source')out=make(q.law,q.trial,q.attempt||0);
 else if(q.mode==='books')out=S.Books.load().map(b=>({book:b.book,language:b.language,alphabet:b.alphabet,normalized_hash:sha(b.text),characters:b.text.length}));
 else throw Error('mode');process.stdout.write(JSON.stringify(out)+'\n');}}
main();
