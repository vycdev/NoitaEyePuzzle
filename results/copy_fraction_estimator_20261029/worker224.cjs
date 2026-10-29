'use strict';
// One serial worker. Source history is imported read-only, all new work is owned.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const OUT=__dirname,ROOT=path.resolve(OUT,'../..'),GEN=path.join(OUT,'generated');
const oldRead=fs.readFileSync.bind(fs);
const access=JSON.parse(oldRead(path.join(OUT,'ACCESS.json'),'utf8'));
const allow=new Set(access.read_exact.map(p=>path.resolve(ROOT,p))),reads=new Set();
fs.readFileSync=function(p,...a){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||/EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('Forbidden input '+s);
  if(!s.startsWith(OUT+path.sep)&&!allow.has(s))throw Error('Undeclared read '+s);
  reads.add(s);
 }
 return oldRead(p,...a);
};
const checkWrite=p=>{if(typeof p==='string'&&!path.resolve(p).startsWith(OUT+path.sep))throw Error('Unowned write '+p);};
for(const name of ['writeFileSync','appendFileSync']){const orig=fs[name].bind(fs);fs[name]=function(p,...args){checkWrite(p);return orig(p,...args);};}
const oldOpen=fs.openSync.bind(fs);fs.openSync=function(p,flags,...args){if(typeof flags==='string'&&/[wa+]/.test(flags))checkWrite(p);return oldOpen(p,flags,...args);};
const L2='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const Q=require(L2+'/scripts/s2_robust_null_20261029.cjs');
const R=require(L2+'/scripts/related_text_models_20261025.cjs');
const Books=require(L2+'/scripts/repetition_structure_20261029.cjs');
const Hist=require(L2+'/results/tc_late_onset_20261029/worker.cjs');
const TC=require(L2+'/results/two_class_deck_20261029/worker.cjs');
const K=require(L2+'/scripts/mixing_dial_flatness_20261029.cjs');
const Det=require('./detector224.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),OPEN=[24,24,24,5,9,5,20,20,20],N=1027;
const sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('Unequal '+JSON.stringify([a,b]).slice(0,200));};
const assert=(x,s)=>{if(!x)throw Error(s);};
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function rng(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([224000000,...tags])).digest().readUInt32LE(0));}
function histRng(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([121000000,...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let j=a.length-1;j>0;j--){const k=r.below(j+1);[a[j],a[k]]=[a[k],a[j]];}return a;}
function clock(stage){
 const s=JSON.parse(fs.readFileSync(path.join(OUT,'START.json'))),now=Date.now(),elapsed=(now-Date.parse(s.utc))/1000;
 assert(elapsed<12600,'Hard time limit');
 const z={stage,utc:new Date(now).toISOString(),charged_seconds:elapsed,remaining_seconds:12600-elapsed};
 fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify(z)+'\n');process.stdout.write(JSON.stringify(z)+'\n');
}
function write(name,x){fs.writeFileSync(path.join(OUT,name),JSON.stringify(x,null,2)+'\n');}
function io(name){write(name,{read_exact:[...reads].sort(),writes_owned:OUT,one_serial_worker:true});}
function library(){
 const file=L2+'/results/tc_late_onset_20261029/generated/confirm_packets.jsonl',b=fs.readFileSync(file);
 assert(b.length===18910235&&crypto.createHash('sha256').update(b).digest('hex')==='5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3','Original121 library pin');
 const a=b.toString().trim().split('\n').map(JSON.parse).filter(q=>q.id==='TB3'&&!q.control);
 assert(a.length===256,'256 original TB3 library plans');return a;
}
function selected(){
 const a=library(),r=rng('source-selection',1),parts=['en','fi'].map(l=>shuffle(a.filter(q=>q.language===l).sort((a,b)=>a.trial-b.trial),r).slice(0,16));
 return ids(16).flatMap(j=>[parts[0][j],parts[1][j]]).map((q,j)=>({q,group:j,arm:'ABCDE'[j%5],trial:224000000+j,split:j<16?'train':'test'}));
}
function edited(q,arm){
 const base=Q.source(q.trial,arm),book=Books.load()[q.trial%9],r=histRng('source','TB3',q.trial),F=Hist.forks();
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=base.pt.map(s=>s.slice()),edits=[];
  for(const f of F){const members=f.children[r.below(f.children.length)],start=r.below(book.text.length-3+1),tokens=Array.from(book.text.slice(start,start+3),x=>book.alphabet.indexOf(x)),at=f.fork+1;
   for(const i of members)pt[i].splice(at,3,...tokens);edits.push({...f,members,L:3,at,start,tokens});
  }
  if(JSON.stringify(tree(pt))!==JSON.stringify(R.PREFIX))continue;
  return {pt,book:base.book,alphabet:base.alphabet,edits,attempts:attempt,baseline_events:base.events||[]};
 }throw Error('BE3 source structural cap');
}
function copyPlan(pt,k,group,arm){
 const r=rng('copy',group,arm,k),Kcopy=Math.floor(k*N/10+.5),lengths=[];let left=Kcopy;
 while(left){const L=Math.min(left,[24,32,40][r.below(3)]);lengths.push(L);left-=L;}
 // Descending bin packing always finishes at these generous capacities; a
 // whole-plan packing retry is recorded, independent of tokens or scores.
 let jobs,packing=0;
 for(;packing<10000;packing++){
  const cap=pt.map((s,i)=>i?s.length-OPEN[i]-1:0);jobs=pt.map(()=>[]);let ok=true;
  for(const L of [...lengths].sort((a,b)=>b-a)){const valid=ids(9).filter(i=>i&&cap[i]>=L);if(!valid.length){ok=false;break;}const i=valid[r.below(valid.length)];jobs[i].push(L);cap[i]-=L;}
  if(ok)break;
 }
 assert(packing<10000,'Packing cap');
 const out=pt.map(s=>s.slice()),events=[];
 for(let i=1;i<9;i++){
  const js=shuffle(jobs[i],r),slack=pt[i].length-OPEN[i]-1-js.reduce((a,b)=>a+b,0);
  const bars=shuffle(ids(slack+js.length),r).slice(0,js.length).sort((a,b)=>a-b);let last=-1,at=OPEN[i]+1;
  js.forEach((L,z)=>{
   at+=bars[z]-last-1;const src=r.below(i),start=r.below(out[src].length-L+1),tokens=out[src].slice(start,start+L);
   out[i].splice(at,L,...tokens);events.push({body:i,at,length:L,source_body:src,source_start:start,tokens});at+=L;last=bars[z];
  });
 }
 eq(tree(out),R.PREFIX);eq(out.map(s=>s.length),R.LENGTHS);
 for(let i=0;i<9;i++)eq(out[i].slice(0,OPEN[i]+1),pt[i].slice(0,OPEN[i]+1));
 const sites=new Set();
 for(const e of events){assert(e.source_body<e.body,'DAG');eq(out[e.body].slice(e.at,e.at+e.length),out[e.source_body].slice(e.source_start,e.source_start+e.length));for(let t=e.at;t<e.at+e.length;t++){const s=e.body+','+t;assert(!sites.has(s),'Unique destination');sites.add(s);}}
 assert(sites.size===Kcopy,'Exact K');
 return {pt:out,events,K:Kcopy,nominal_menu:[24,32,40],lengths,packing_attempts:packing+1,background_sha:sha(pt)};
}
function tcKey(trial,A){
 // Copy of original121/109 factory: only task RNG namespace changes. Reader
 // coordinates use the original unconditional layout prior at the fresh trial.
 const r=rng('TC-key',trial),base=K.makeKey(16,A,trial),read=base.read.slice();
 const F=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(F),NN=ids(83).filter(x=>!fset.has(x));
 const favorites=shuffle(ids(83),r).slice(0,41),fav=new Set(favorites),deck=[];
 shuffle(F,r).forEach((p,i)=>deck[p]=favorites[i]);shuffle(NN,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!fav.has(x))[i]);
 const S=ids(83),sf=shuffle(F,r),sn=shuffle(NN,r);F.forEach((p,i)=>S[p]=sf[i]);NN.forEach((p,i)=>S[p]=sn[i]);
 const xf=shuffle(F,r),xn=shuffle(NN,r);for(let i=0;i<41;i++)if(r.below(1e9)/1e9<.015673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
 const actions=[],attempts=[];
 for(let a=0;a<A;a++){
  let U,n=0;
  do{assert(++n<=10000,'TC legality cap');const T=ids(83);for(let j=0;j<16;j++){const x=r.below(83),cross=r.below(1e9)/1e9<.015673386,reg=fset.has(x)?(cross?NN:F):(cross?F:NN),ys=reg.filter(y=>y!==x),y=ys[r.below(ys.length)];[T[x],T[y]]=[T[y],T[x]];}U=T.map(p=>S[p]);}while(read.some(p=>U[p]===read[a]));
  actions.push(U);attempts.push(n);
 }
 return {id:'TC',deck,read,actions,S,regionF:F,regionN:NN,attempts,m:16,c:.015673386};
}
function inv41(a){for(let j=1;j<41;j++)if(a*j%41===1)return j;throw Error('inverse');}
function oinner(reg,r){
 const n=reg.length;let a;
 if(n===41){const u=1+r.below(40),v=r.below(41);a=ids(n).map(t=>(u*t+v)%41);}
 else {let u,v,w,x;do{[u,v,w,x]=ids(4).map(()=>r.below(41));}while((u*x-v*w+1681)%41===0);a=ids(n).map(t=>{if(t===41)return w===0?41:u*inv41(w)%41;const den=(w*t+x)%41;return den===0?41:(u*t+v)*inv41(den)%41;});}
 eq([...a].sort((a,b)=>a-b),ids(n));return a.map(i=>reg[i]);
}
function otherKey(id,base,trial){
 const r=rng('secondary-key',id,trial),F=base.regionF,NN=base.regionN,read=base.read;
 if(id==='Q4'){
  const Qs=shuffle(F.filter(p=>!read.includes(p)),r).slice(0,4),active=F.filter(p=>!Qs.includes(p)),S=ids(83);
  for(const reg of [active,NN]){const v=shuffle(reg,r);reg.forEach((p,i)=>S[p]=v[i]);}
  const xf=shuffle(active,r),xn=shuffle(NN,r);for(let i=0;i<active.length;i++)if(r.below(1e9)<15673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
  const actions=read.map(p=>{const U=S.slice(),j=S.indexOf(p);U[j]=Qs[0];for(let i=0;i<3;i++)U[Qs[i]]=Qs[i+1];U[Qs[3]]=p;return U;});
  return {...base,id,actions,S,quarantine:Qs};
 }
 const S=ids(83);for(const reg of [F,NN]){const v=shuffle(reg,r);reg.forEach((p,i)=>S[p]=v[i]);}
 const actions=[],attempts=[],crosses=[];
 for(let a=0;a<read.length;a++){
  let U,n=0,k;
  do{assert(++n<=10000,'O3 legality cap');const P=ids(83),pf=oinner(F,r),pn=oinner(NN,r);F.forEach((p,i)=>P[p]=pf[i]);NN.forEach((p,i)=>P[p]=pn[i]);
   const C=ids(83);k=r.below(1e9)/1e9<.854198803?1:0;const cf=shuffle(F,r),cn=shuffle(NN,r);for(let j=0;j<k;j++)[C[cf[j]],C[cn[j]]]=[C[cn[j]],C[cf[j]]];U=P.map(p=>S[C[p]]);
  }while(read.some(p=>U[p]===read[a]));actions.push(U);attempts.push(n);crosses.push(k);
 }
 return {...base,id,actions,S,attempts,crosses,cross_mean:.854198803};
}
function encode(key,word){let d=key.deck.slice(),out=[];for(const a of word){out.push(d[key.read[a]]);d=key.actions[a].map(p=>d[p]);}return out;}
function scatterDecode(k,word){
 let pos=Array(83),out=[],ui=k.actions.map(u=>{const v=[];u.forEach((x,p)=>v[x]=p);return v;});k.deck.forEach((x,p)=>pos[x]=p);
 for(const c of word){const a=k.read.indexOf(pos[c]);assert(a>=0,'Scatter decode');out.push(a);pos=pos.map(p=>ui[a][p]);}return out;
}
function graph(lengths,H){
 const start=[];let n=0;for(const L of lengths){start.push(n);n+=L;}const par=ids(n);
 const root=x=>{while(par[x]!==x){par[x]=par[par[x]];x=par[x];}return x;};
 for(const h of H)for(let t=0;t<h.length;t++){const x=start[h.i]+h.start+t,y=start[h.j]+h.other_start+t;par[root(y)]=root(x);}
 const sizes=new Map();for(let j=0;j<n;j++){const r=root(j);sizes.set(r,(sizes.get(r)||0)+1);}
 const ss=[...sizes.values()].filter(n=>n>1),Rr=ss.reduce((a,b)=>a+b,0);return {R:Rr,J:ss.length,rank:Rr-ss.length};
}
function lag(S){const hits=Array(64).fill(0),opp=Array(64).fill(0);
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){const d=R.lcp(S[i],S[j]),n=Math.min(S[i].length,S[j].length);if(!d||d>=n)continue;for(let k=1;k<=64&&d+k<n;k++){opp[k-1]++;if(S[i][d+k]===S[j][d+k])hits[k-1]++;}}
 const sum=(a,b)=>hits.slice(a,b).reduce((s,x)=>s+x,0),S32=sum(0,32);return {S32,opportunities32:opp.slice(0,32).reduce((a,b)=>a+b,0),lag_counts:[sum(0,4),sum(4,8),sum(8,16),sum(16,32),sum(32,64)]};
}
function packet(meta,p,k,score=true){
 for(let a=0;a<k.read.length;a++){eq([...k.actions[a]].sort((a,b)=>a-b),ids(83));assert(k.read.every(p=>k.actions[a][p]!==k.read[a]),'Universal no doubles');}
 const S=p.pt.map(s=>encode(k,s));S.forEach((s,i)=>eq(scatterDecode(k,s),p.pt[i]));eq(tree(S),R.PREFIX);eq(S.map(s=>s.length),R.LENGTHS);assert(S.every(s=>s.every((x,t)=>x>=0&&x<83&&(!t||x!==s[t-1]))),'range/double');
 const out={...meta,id:k.id,S,pt:p.pt,key:k,copy_events:p.events,K:p.K,copy_lengths:p.lengths,packing_attempts:p.packing_attempts,background_sha:p.background_sha,roundtrip_characters:N,doubles:0};
 if(score){const H=Det.detect(S).H,g=graph(R.LENGTHS,H),l=lag(S);out.score={...meta,id:k.id,...g,P:H.length,...l};out.H=H;}
 return out;
}
function precheck(){
 clock('stage2_before_library_replay_and_support_precheck');const selected32=selected(),replay=[];
 for(const s of selected32){const p=edited(s.q,'A');eq(p.pt,s.q.pt);eq(p.edits.map(e=>[e.members,e.at,e.tokens]),s.q.edits.map(e=>[e.members,e.at,e.tokens]));replay.push({trial:s.q.trial,sha:sha(p.pt),armA_exact:true});}
 write('SELECTION.json',selected32.map(s=>({group:s.group,trial:s.trial,source_trial:s.q.trial,language:s.q.language,book:s.q.book,arm:s.arm,split:s.split,source_sha:sha(s.q.pt)})));
 const fd=fs.openSync(path.join(GEN,'precheck_packets.jsonl'),'wx'),rows=[];
 for(const language of ['en','fi']){const q=selected32.find(s=>s.q.language===language).q;for(const arm of 'ABCDE'){
  const base=edited(q,arm),trial=224900000+rows.length,tc=tcKey(trial,base.alphabet.length),keys=[tc,otherKey('O3',tc,trial),otherKey('Q4',tc,trial)];
  for(let c=0;c<=5;c++){const p=copyPlan(base.pt,c,trial,arm);for(const k of keys){const z=packet({uid:`precheck|${language}|${arm}|${c}|${k.id}`,group:trial,arm,c,language,split:'precheck'},p,k);fs.writeSync(fd,JSON.stringify(z)+'\n');rows.push({language,arm,c,id:k.id,K:p.K,copy_count:p.events.length,rank:z.score.rank,P:z.score.P,roundtrip:true,zero_doubles:true,positive_hard_constraint_witness:true});}}
 }}fs.closeSync(fd);
 // Source support is constructive, not a finite minimum score/likelihood.
 write('PRECHECK.json',{status:'PASS',library_originals:256,source_replays:replay,packets:rows.length,roundtrip_characters:rows.length*N,hard_constraints:['lengths','all36 openings','alphabet/range','universal zero doubles','exact roundtrip','exact K distinct earlier-copy destinations'],score_constraints:'None; zero passages/returns/classes allowed, no zero-support source score',rows});
 io('PRECHECK_IO.json');clock('stage2_checkpoint_PASS');
}
function run(){
 clock('stage3_before_binding_pilot');const ss=selected(),fd=fs.openSync(path.join(GEN,'pilot_packets.jsonl'),'wx'),sf=fs.openSync(path.join(GEN,'pilot_scores.jsonl'),'wx');let count=0;
 for(const s of ss){const b=edited(s.q,s.arm),base=tcKey(s.trial,b.alphabet.length),keys=[base,otherKey('O3',base,s.trial),otherKey('Q4',base,s.trial)];
  for(let c=0;c<=5;c++){const p=copyPlan(b.pt,c,s.group,s.arm);for(const k of keys){const z=packet({uid:`${s.group}|${c}|${k.id}`,group:s.group,trial:s.trial,source_trial:s.q.trial,language:s.q.language,arm:s.arm,c,split:s.split},p,k);fs.writeSync(fd,JSON.stringify(z)+'\n');fs.writeSync(sf,JSON.stringify(z.score)+'\n');count++;}}
  if((s.group+1)%4===0)clock(`stage3_progress_${count}_of_576`);
 }fs.closeSync(fd);fs.closeSync(sf);assert(count===576,'576 packets');io('PILOT_IO.json');clock('stage3_packets_checkpoint_COMPLETE');
}
if(require.main===module){const mode=process.argv[2];if(mode==='precheck')precheck();else if(mode==='run')run();else throw Error('mode');}
module.exports={graph,lag,encode,scatterDecode,copyPlan,tcKey,otherKey};
