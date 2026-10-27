'use strict';
// Read-only import of the frozen 248-statistic implementation. No old producer
// or guard is invoked. All new writes belong to marathon3/generated.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/rapid_fire_marathon_3_20261027'),GEN=path.join(OUT,'generated');
const old=require('./anomaly_scan_20261025.cjs');
const ID=process.argv[2],SEED=2026102719,TRAIN=128;
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const write=(p,x)=>fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});
const assert=(x,s='assert')=>{if(!x)throw Error(s);};
const mean=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0;
const sd=a=>Math.sqrt(mean(a.map(x=>(x-mean(a))**2)));
const eq=(x,y)=>assert(JSON.stringify(x)===JSON.stringify(y),'unequal');
const begin=Date.now();
function guard(){assert(Date.now()-begin<550000,'per-idea wall cap');}
function pin(p){let b=fs.readFileSync(p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const ids=n=>Array.from({length:n},(_,i)=>i);
function pm(seed){let x=seed%2147483646+1;return {below(n){x=(x*16807)%2147483647;return -Math.trunc(n*x*-4.656612875e-10);}};}
function standardize(target,reference,samples){
 const mu=target.map((_,j)=>mean(reference.map(x=>x[j]))),ss=target.map((_,j)=>sd(reference.map(x=>x[j])));
 const zrow=row=>row.map((x,j)=>ss[j]>1e-12?Math.abs((x-mu[j])/ss[j]):Math.abs(x-mu[j])<1e-12?0:1e12);
 const z=zrow(target),value=Math.max(...z),scores=samples.map(x=>Math.max(...zrow(x))),ge=scores.filter(x=>x>=value-1e-10).length;
 return {score:value,p:(ge+1)/(scores.length+1),ge,draws:scores.length,winning_column:z.indexOf(value),target,reference_mean:mu,reference_sd:ss,null_score_mean:mean(scores),null_score_max:Math.max(...scores),zero_variance_columns:ss.flatMap((s,j)=>s<=1e-12?[j]:[])};
}
function transform(S){
 if(ID==='C1')return S.map(s=>s.slice().reverse());
 if(ID==='S1')return S.map((s,i)=>i%2===0?s.slice().reverse():s.slice());
 if(ID==='C2'){let out=[];for(let i=0;i<8;i+=2)out.push([...S[i],...S[i+1]],[...S[i+1],...S[i]]);out.push(S[8].slice());return out;}
 throw Error(ID);
}
function batteries(p){
 let target=old.features(transform(p.S));assert(target.names.length===248);
 const vals=p.nulls.map((S,i)=>{if(i%16===0)guard();let f=old.features(transform(S));eq(f.names,target.names);return f.values;});
 const stat=standardize(target.values,vals.slice(0,TRAIN),vals.slice(TRAIN));
 stat.winning_name=target.names[stat.winning_column];
 write(path.join(GEN,ID+'_FEATURES.json'),{names:target.names,groups:target.groups,target:target.values,nulls:vals});
 return {statistic:stat,detail:{features:248,streams:transform(p.S).length,winning_feature:stat.winning_name,zero_variance_columns:stat.zero_variance_columns.length},null:'Exact conditional Euler, transformed identically'};
}
function build(seed,A){
 let r=pm(seed),deck=shuffle(ids(83),r),ranks=shuffle(ids(82).map(x=>x+1),r).slice(0,A);
 return {r,deck,ranks};
}
function encode(seed,A,pt,decode=false){
 let {r,deck:d,ranks}=build(seed,A),state=0,out=[];
 for(let value of pt){
  let a;
  if(ID==='P1'){
   const q=r.below(82);
   if(decode){let next=d.indexOf(value),step=(next-state+83)%83;assert(step!==0,'zero step');a=((step-1-q)%82+82)%82;assert(a<A,'invalid input');state=next;out.push(a);}
   else{state=(state+1+(value+q)%82)%83;out.push(d[state]);}
  }else{
   if(decode){a=ranks.indexOf(d.indexOf(value));assert(a>=0,'invalid input');out.push(a);}else{a=value;out.push(d[ranks[a]]);}
   [d[0],d[ranks[a]]]=[d[ranks[a]],d[0]];
   // Tail shuffle leaves the just emitted card at top; every next read is >0.
   for(let i=82;i>1;i--){let j=1+r.below(i);[d[i],d[j]]=[d[j],d[i]];}
  }
 }
 return out;
}
function nohold(plaintext,r){
 let root={children:new Map(),value:-1};
 for(let pt of plaintext){let n=root;for(let a of pt){if(!n.children.has(a))n.children.set(a,{children:new Map(),value:-1});n=n.children.get(a);}}
 function assign(n){let used=new Set([n.value]);for(let child of n.children.values()){let v;do{v=r.below(83);}while(used.has(v));used.add(v);child.value=v;assign(child);}}
 assign(root);return plaintext.map(pt=>{let n=root;return pt.map(a=>{n=n.children.get(a);return n.value;});});
}
function groupDistance(target,train,schema){
 let mu=target.map((_,j)=>mean(train.map(v=>v[j]))),ss=target.map((_,j)=>sd(train.map(v=>v[j])));
 return row=>{let groups=ids(12).map(()=>[]);row.forEach((x,j)=>groups[schema.groups[j]].push(Math.min(100,ss[j]>1e-9?((x-mu[j])/ss[j])**2:Math.abs(x-mu[j])<1e-9?0:100)));return mean(groups.map(mean));};
}
function simulations(p){
 let r=old.rng(SEED+(ID==='P1'?1:2)),rows=[],nulls=[],controls=0,events=0,pins=[];
 const corpus=['en','fi'].map(lang=>{let file=path.join('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle',`results/near_class_replication_20261025/generated/CORPUS_${lang}.json`);pins.push(pin(file));return read(file);});
 // Supplied-key exact decoding and replay before any target comparison.
 for(let trial=0;trial<16;trial++){
  let A=trial%2?30:27,seed=1+r.below(2147483645),pt=ids(136).map(()=>r.below(A)),ct=encode(seed,A,pt);
  eq(encode(seed,A,ct,true),pt);eq(encode(seed,A,encode(seed,A,ct,true)),ct);assert(ct.every((v,i)=>!i||v!==ct[i-1]));controls++;events+=pt.length;
 }
 let target=old.features(p.S);
 for(let trial=0;trial<128;trial++){
  guard();let c=corpus[trial%2],pt=old.source(c,r).plaintext,A=c.alphabet.length,seed=1+r.below(2147483645),ct=pt.map(x=>encode(seed,A,x)),nn=nohold(pt,r);
  for(let i=0;i<9;i++){eq(encode(seed,A,ct[i],true),pt[i]);eq(encode(seed,A,pt[i]),ct[i]);assert(ct[i].every((v,j)=>!j||v!==ct[i][j-1]));events+=pt[i].length;}
  let f=old.features(ct),g=old.features(nn);eq(f.names,target.names);eq(g.names,target.names);rows.push(f.values);nulls.push(g.values);
 }
 const distance=groupDistance(target.values,rows.slice(0,64),target),obs=distance(target.values),cal=rows.slice(64).map(distance),ge=cal.filter(x=>x>=obs).length,joint=(ge+1)/65;
 const nd=groupDistance(target.values,nulls.slice(0,64),target),no=nd(target.values),nc=nulls.slice(64).map(nd),np=(nc.filter(x=>x>=no).length+1)/65;
 const focus=['frequency:chi2','frequency:entropy','isomorphs:max_strength','isomorphs:max_length_strength3','rejoin:max_run','divergence:triple_mean1_40','lags:full:1'];
 let diagnostics=focus.map(name=>{let j=target.names.indexOf(name);assert(j>=0,name);let v=rows.map(x=>x[j]).sort((a,b)=>a-b);return {name,target:target.values[j],mean:mean(v),range:[v[0],v.at(-1)],central98:[v[1],v[126]],less_equal:v.filter(x=>x<=target.values[j]).length,greater_equal:v.filter(x=>x>=target.values[j]).length};});
 let plausible=joint>.05&&diagnostics.every(x=>x.target>=x.central98[0]&&x.target<=x.central98[1]);
 write(path.join(GEN,ID+'_SIMULATIONS.json'),{source_pins:pins,names:target.names,groups:target.groups,rows,nulls,target:target.values});
 return {summary:`128 EN/FI packets;0 doubles;${events} replayed characters; joint p=${joint.toFixed(6)}, ordinary no-hold p=${np.toFixed(6)};${diagnostics.filter(x=>x.target<x.central98[0]||x.target>x.central98[1]).length}/7 target diagnostics outside central98%`,plausible,
  detail:{packets:128,language_counts:[64,64],supplied_key_controls:controls,exact_replay_events:events,joint_score:obs,joint_p:joint,nohold_joint_score:no,nohold_joint_p:np,focus:diagnostics,source_pins:pins},
  null:'128 natural-opening-tree uniform no-hold packets;64 training and64 calibration per law; finite split-conformal descriptive comparison, not a family exclusion'};
}
function literal(p){
 const alpha=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '];
 function table(seed){return shuffle(ids(83),pm(seed));}
 function enc(text,deck,alphabet,map,timing){return [...text].map((c,t)=>deck[(((map==='ordinal'?alphabet.indexOf(c):c.codePointAt(0))+t+timing)%83)]);}
 function dec(ct,deck,alphabet,map,timing){
  let book=[...alphabet].map(c=>(map==='ordinal'?alphabet.indexOf(c):c.codePointAt(0))%83),out=[];
  assert(new Set(book).size===book.length,'injective book');
  for(let t=0;t<ct.length;t++){let q=(deck.indexOf(ct[t])-t-timing)%83;q=(q+83)%83;let i=book.indexOf(q);if(i<0)return {text:out.join(''),valid:out.length,complete:false};out.push(alphabet[i]);}
  return {text:out.join(''),valid:out.length,complete:true};
 }
 let controls=0;
 for(let alphabet of alpha)for(let map of ['ordinal','codepoint'])for(let timing of [0,1]){
  const text='FOLLOW THE EYES TO THE NEXT CLUE',deck=table(12345),ct=enc(text,deck,alphabet,map,timing),got=dec(ct,deck,alphabet,map,timing);assert(got.complete&&got.text===text);eq(enc(got.text,deck,alphabet,map,timing),ct);controls++;
 }
 const rows=[];let complete=0,joint=0,replay=0;
 for(let alphabet of alpha)for(let map of ['ordinal','codepoint'])for(let timing of [0,1])for(let frame of ['c1','body16'])for(let seedRule of ['c0','header_sum']){
  let messages=p.S.map((s,i)=>{let ct=frame==='c1'?s:s.slice(15),h=p.headers[i],seed=seedRule==='c0'?h[0]:h.reduce((a,b)=>a+b,0),deck=table(seed),got=dec(ct,deck,alphabet,map,timing);
   if(got.complete){eq(enc(got.text,deck,alphabet,map,timing),ct);complete++;replay+=ct.length;}return {valid:got.valid,complete:got.complete,text:got.text};});
  if(messages.every(x=>x.complete))joint++;
  rows.push({A:alphabet.length,map,timing,frame,seedRule,messages});
 }
 write(path.join(GEN,ID+'_TRIALS.json'),rows);
 return {summary:`32 literal settings/288 message-prefix trials;${complete} complete messages/${joint} joint settings;longest prefix${Math.max(...rows.flatMap(x=>x.messages.map(x=>x.valid)))};${controls} supplied-text controls`,complete_messages:complete,joint_settings:joint,detail:{settings:rows.length,prefix_trials:rows.length*9,complete_messages:complete,joint_settings:joint,replayed_target_events:replay,supplied_text_controls:controls},null:'Literal exact-domain necessary condition, with supplied readable roundtrip controls; no statistical selection claim'};
}
let packet=read(path.join(GEN,'PACKETS.json')),value;
if(['C1','C2','S1'].includes(ID))value=batteries(packet);
else if(['P1','P2'].includes(ID))value=simulations(packet);
else if(ID==='P3')value=literal(packet);
else throw Error(ID);
write(path.join(GEN,ID+'_RESULT.json'),value);console.log(JSON.stringify({id:ID,wall_seconds:(Date.now()-begin)/1000,summary:value.summary,p:value.statistic?.p}));
