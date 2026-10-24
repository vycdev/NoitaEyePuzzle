// Frozen source-law experiment. JavaScript ports checked against repository Python encoders.
'use strict';
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/prose_vs_command_streams_20261024');
const GEN=path.join(OUT,'generated'),DEADLINE=Date.parse('2026-10-24T19:07:15Z');
const NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];
const TRIMS=[0,24,24,2,5,5,9,20,20],FAMS=['class_shuffle','in_faro','move_to_front','finite_memory_gap'];
const get=n=>JSON.parse(fs.readFileSync(path.join(OUT,n),'utf8'));
function guard(){if(Date.now()>=DEADLINE)throw Error('Hard wall deadline');}
function put(n,x){guard();fs.writeFileSync(path.join(OUT,n),JSON.stringify(x)+'\n',{flag:'wx'});}
function assert(x,m='assertion'){if(!x)throw Error(m);}
function eq(a,b){assert(JSON.stringify(a)===JSON.stringify(b),'unequal');}
function encode(f,k,pt){
 let d=k.deck.slice(),o=[],mem=[0,0,0],prev=0;
 for(const a of pt){
  if(f==='class_shuffle'){o.push(d[k.read[a]]);d=k.shuffles[k.classes[a]].map(q=>d[q]);}
  else if(f==='in_faro'){d=k.actions[a].map(q=>d[q]);o.push(d[0]);}
  else if(f==='move_to_front'){const p=82-k.rank[a],c=d[p];d.splice(p,1);d.unshift(c);o.push(c);}
  else {let q=(a+mem[0]+mem[1]+mem[2]+k.offset)%82;prev=(prev+1+q)%83;o.push(prev);mem=[mem[1],mem[2],a];}
 }
 return o;
}
function decode(f,k,ct,A){
 let d=k.deck.slice(),o=[],mem=[0,0,0],prev=0;
 for(const c of ct){let a;
  if(f==='class_shuffle'){a=k.read.findIndex(q=>d[q]===c);assert(a>=0);d=k.shuffles[k.classes[a]].map(q=>d[q]);}
  else if(f==='in_faro'){a=k.actions.findIndex(s=>d[s[0]]===c);assert(a>=0);d=k.actions[a].map(q=>d[q]);}
  else if(f==='move_to_front'){let p=d.indexOf(c);a=k.rank.indexOf(82-p);assert(a>=0);d.splice(p,1);d.unshift(c);}
  else {let q=(c-prev-1+83)%83;assert(q<82);a=(q-mem[0]-mem[1]-mem[2]-k.offset+328)%82;assert(a<A);prev=c;mem=[mem[1],mem[2],a];}
  o.push(a);
 }
 return o;
}
function scan(S){
 let hits=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   let lo=Math.max(0,-off),hi=Math.min(x.length,y.length-off),e=lo,last=-1,distinct=0,ident=0;
   const map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let s=lo;s<hi;s++){
    while(e<hi){let u=x[e],v=y[e+off];if((map[u]!==-1&&map[u]!==v)||(rev[v]!==-1&&rev[v]!==u))break;
     if(cnt[u]===0){map[u]=v;rev[v]=u;distinct++;}cnt[u]++;ident+=(u===v);e++;
    }
    let L=e-s,ev=L-distinct;
    if(e>last){if(L>=24&&4*ident<=L)hits.push([i,s,e,j,s+off,e+off,ev,ident]);last=e;}
    let u=x[s],v=y[s+off];cnt[u]--;ident-=(u===v);if(cnt[u]===0){map[u]=-1;rev[v]=-1;distinct--;}
   }
  }
 }
 return hits;
}
function lcp(x,y){let i=0;while(i<Math.min(x.length,y.length)&&x[i]===y[i])i++;return i;}
function features(cts){
 const tail=cts.map(c=>c.slice(49));let ft=[],names=[],groups=[];
 function add(n,v,g){names.push(n);ft.push(v);groups.push(g);}
 for(let lag=2;lag<=20;lag++){
  let h=0,n=0;for(let c of tail)for(let t=lag;t<c.length;t++){n++;h+=(c[t]===c[t-lag]);}
  add('lag'+lag,h/n,0);
 }
 let bins=new Array(8).fill(0),den=0;
 for(const c of tail){let last=new Int16Array(83).fill(-1);for(let t=0;t<c.length;t++){
  let gap=last[c[t]]<0?Infinity:t-last[c[t]],b=gap===Infinity?7:gap<=2?0:gap===3?1:gap===4?2:gap<=8?3:gap<=16?4:gap<=32?5:6;
  bins[b]++;den++;last[c[t]]=t;
 }}
 bins.forEach((v,i)=>add('nearest_bin'+i,v/den,1));
 const hits=scan(cts.map((c,i)=>c.slice(TRIMS[i]))),iso=[Math.max(0,...hits.map(h=>h[6])),...[3,5,7].map(t=>hits.filter(h=>h[6]>=t).length)];
 add('iso_max_constraints',iso[0],2);[3,5,7].forEach((t,i)=>add('iso_count'+t,iso[i+1],2));
 let early=0,positions=0,isolated=0,runs4=0,maxeq=0,focus=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let x=cts[i],y=cts[j],cp=lcp(x,y),end=Math.min(x.length,y.length,cp+25),bits=[];
  for(let t=cp;t<end;t++)bits.push(x[t]===y[t]);
  let streak=0;
  for(let t=1;t<bits.length;t++){early+=bits[t];positions++;if(bits[t])streak++;else streak=0;maxeq=Math.max(maxeq,streak);
   if(t+1<bits.length&&!bits[t]&&bits[t-1]&&bits[t+1])isolated++;
  }
  for(let t=0;t<bits.length;){let u=t+1;while(u<bits.length&&bits[u]===bits[t])u++;if(!bits[t]&&u-t===4)runs4++;t=u;}
  if((i===0&&j===1)||(i===6&&j===8))focus+=bits.slice(1).filter(Boolean).length;
 }
 add('early_rejoin_rate',early/positions,3);add('early_isolated_mismatches',isolated,3);add('early_difference_runs4',runs4,3);add('early_max_equal_run',maxeq,3);add('focus_early_matches',focus,3);
 const freq=new Array(83).fill(0);let supports=[],doubles=0,adj=0;
 for(const c of cts){supports.push(new Set(c).size);for(let t=0;t<c.length;t++){freq[c[t]]++;if(t){adj++;doubles+=(c[t]===c[t-1]);}}}
 const n=freq.reduce((a,b)=>a+b,0),ent=-freq.filter(Boolean).reduce((s,v)=>s+(v/n)*Math.log(v/n),0)/Math.log(83);
 add('pooled_support',freq.filter(Boolean).length,4);add('mean_message_support',supports.reduce((a,b)=>a+b,0)/9,4);add('min_message_support',Math.min(...supports),4);add('entropy_fraction',ent,4);add('no_double_violation_rate',doubles/adj,5);
 return {features:ft,names,groups,iso};
}
function controls(){
 const data=get('generated/PUBLIC_INPUTS.json'),oracle=get('generated/PYTHON_ORACLES.json');let n=0;
 for(const o of oracle){let p=data.packets.find(p=>p.id===o.id&&p.source==='prose'),k=data.keys[o.id][o.family];
  let cts=p.plaintext.map(pt=>encode(o.family,k,pt));eq(cts,o.ciphertext);cts.forEach((ct,i)=>eq(decode(o.family,k,ct,p.alphabet.length),p.plaintext[i]));n++;
 }
 // Known isomorph plant: relabelled 34 positions with seven extra occurrences.
 const a=Array.from({length:27},(_,i)=>i),x=a.concat([0,1,2,3,4,5,6]),y=x.map(v=>(v+31)%83);
 const plant=scan([x,y]);assert(plant.some(h=>h[2]-h[1]===34&&h[6]===7));assert(scan([Array.from({length:34},(_,i)=>i),Array.from({length:34},(_,i)=>i+35)]).every(h=>h[6]===0));
 // Every supplied key has full83 support and universal no-double legality.
 let keys=0;
 for(const bank of Object.values(data.keys))for(const f of FAMS){let k=bank[f],A=f==='class_shuffle'?k.read.length:f==='in_faro'?k.actions.length:f==='move_to_front'?k.rank.length:30;
  if(f==='class_shuffle')for(let a=0;a<A;a++)for(let b=0;b<A;b++)assert(k.shuffles[k.classes[a]][k.read[b]]!==k.read[a]);
  if(f==='in_faro'){assert(new Set(k.actions.map(s=>s[0])).size===A);k.actions.forEach(s=>assert(s.every((v,i)=>v!==i)));}
  if(f==='move_to_front')assert(k.rank.every(v=>82-v>0));
  let sh=f==='class_shuffle'?k.shuffles:f==='in_faro'?k.actions:f==='move_to_front'?k.rank.map(rank=>{let s=Array.from({length:83},(_,i)=>i),q=82-rank;return [q,...s.slice(0,q),...s.slice(q+1)];}):null;
  if(sh){let reach=new Set(f==='class_shuffle'?k.read:f==='in_faro'?[0]:k.rank.map(v=>82-v));for(;;){let len=reach.size;for(let s of sh)for(let v of [...reach])reach.add(s[v]);if(reach.size===len)break;}assert(reach.size===83);}
  keys++;
 }
 put('JS_CONTROLS.json',{status:'PASS',created_utc:new Date().toISOString(),python_encoder_packet_parity:n,encoder_roundtrips:n*9,all_key_support_legality:keys,planted_strength7_detected:true,distinct_only_strength0:true});
 console.log(JSON.stringify({status:'PASS',oracle_packets:n,keys}));
}
function measure(f){
 guard();assert(get('JS_CONTROLS.json').status==='PASS');const data=get('generated/PUBLIC_INPUTS.json'),rows=[],checks=[];let start=Date.now();
 for(let i=0;i<data.packets.length;i++){
  guard();const p=data.packets[i],k=data.keys[p.id][f],cts=p.plaintext.map(pt=>encode(f,k,pt));
  cts.forEach((ct,j)=>{eq(decode(f,k,ct,p.alphabet.length),p.plaintext[j]);assert(ct.every((v,t)=>t===0||v!==ct[t-1]));});
  let m=features(cts);
  rows.push({id:p.id,language:p.language,regime:p.regime,trial:p.trial,split:p.split,source:p.source,family:f,features:m.features});
  if(p.trial===0&&p.source==='prose')checks.push({id:p.id,source:p.source,family:f,ciphertext:cts,iso:m.iso});
  if(i%200===0)console.log(JSON.stringify({family:f,completed:i,elapsed_s:(Date.now()-start)/1000}));
  if(i===0){let dest=path.join(OUT,'FEATURE_SCHEMA.json');if(!fs.existsSync(dest))put('FEATURE_SCHEMA.json',{names:m.names,groups:m.groups,group_names:['lag profile','nearest recurrence profile','isomorphs','early divergence/rejoin','support/frequency','no doubles']});}
 }
 put('generated/FEATURES_'+f+'.json',rows);put('generated/CHECKS_'+f+'.json',checks);
 put('MEASURE_'+f+'.json',{family:f,packets:rows.length,roundtrips:rows.length*9,elapsed_seconds:(Date.now()-start)/1000,completed_utc:new Date().toISOString()});
 console.log(JSON.stringify({family:f,status:'PASS',packets:rows.length,elapsed_seconds:(Date.now()-start)/1000}));
}
function combine(){
 let rows=[],checks=[];for(let f of FAMS){rows.push(...get('generated/FEATURES_'+f+'.json'));checks.push(...get('generated/CHECKS_'+f+'.json'));}
 put('generated/FEATURES.json',rows);put('generated/JS_CHECKS.json',checks);
}
function target(){
 assert(get('POWER.json').status==='COMPLETE');assert(get('VERIFICATION.json').status==='PASS');
 const crypto=require('crypto'),raw=fs.readFileSync(path.join(ROOT,'data/derived/messages.json'));
 assert(crypto.createHash('sha256').update(raw).digest('hex')==='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');
 let d=JSON.parse(raw).messages,cts=NAMES.map(n=>d[n].values.slice(1)),m=features(cts);
 eq(cts.map(c=>c.length),get('FREEZE.json').body_lengths);
 assert(m.iso[0]===7,'fresh statistic replay');
 put('EYE_FEATURES.json',{created_utc:new Date().toISOString(),input:'data/derived/messages.json',input_sha256:crypto.createHash('sha256').update(raw).digest('hex'),framing:'c0 external metadata; common reset before c1; header retained; source-specific prefix trim only for isomorph; late recurrence from original50',...m});
 console.log(JSON.stringify({status:'PASS',iso:m.iso,features:m.features}));
}
const [stage,arg]=process.argv.slice(2);guard();({controls,measure,combine,target}[stage]||(()=>{throw Error('stage')}))(arg);
