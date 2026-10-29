'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname,seen=new Map(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);if(s.includes('/scratch/')||s.includes('/static_label_bias_20261029/')||s.includes('/differential_rejoin_20261029/')||/sole_eye|EYE_REPEAT_MAP|EYE_INPUT|\/eye_packets\.jsonl|\/MAPS\.json/.test(s)||s.endsWith('/data/derived/messages.json'))throw Error('forbidden '+s);
 const b=original.call(this,p);seen.set(s,{path:s,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')});}return original.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require(ROOT+'/scripts/b_decomposition_20261029.cjs'),Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){const h=crypto.createHash('sha256').update(JSON.stringify([189000000,...tags])).digest();return R.A.rng(h.readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,A,trial){const base=K.makeKey(16,A,trial),inv=[];base.S.forEach((p,i)=>inv[p]=i);const r=rand('extra',id,trial);
 return {id,A,trial,base,T:base.actions.map(U=>U.map(p=>inv[p])),salt:r.below(4294967296),taps:ids(id==='CF20'?83:A).map(()=>r.below(1048576)),extra:id==='SD'?[ids(A).map(()=>r.below(2048)),ids(A).map(()=>r.below(8388608))]:id==='MW'?ids(3).map(()=>ids(A).map(()=>r.below(1048576))):[]};}
function guard(d,read,last){if(last<0)return 0;const p=d.indexOf(last);if(!read.includes(p))return 0;let j=0;while(read.includes(j))j++;[d[p],d[j]]=[d[j],d[p]];return 1;}
function restore(d,target,sites){for(const p of sites){const j=d.indexOf(target[p]);[d[p],d[j]]=[d[j],d[p]];}}
function codec(k,input,decode=false){const {id,A,base}=k,read=base.read;let deck=base.deck.slice(),clock=base.deck.slice(),history=[],slots=Array(16).fill(null),last=-1,h=0,states=id==='SD'?[0,0]:[0,0,0],repairs=0,expired=0,collisions=0,refreshes=0,out=[];
 for(let t=0;t<input.length;t++){
  let bank;
  if(['LD20','CF20','SD','MW'].includes(id)){
   const bankState=id==='SD'?states[t%2]:id==='MW'?((states[0]&states[1])|(states[0]&states[2])|(states[1]&states[2])):h;
   const r=R.A.rng((bankState^k.salt^Math.imul(t+1,2654435761))>>>0);bank=shuffle(base.deck,r).filter(x=>x!==last).slice(0,A);
  }else if(id==='LR16'){
   slots=slots.map(v=>{if(v&&v.expiry<=t){expired++;return null}return v});let local=clock.slice();for(const v of slots.filter(Boolean).sort((x,y)=>x.time-y.time||x.slot-y.slot))local=k.T[v.a].map(p=>local[p]);repairs+=guard(local,read,last);bank=read.map(p=>local[p]);
  }else if(id==='EX16'||(id==='DL'&&t%4!==0)){
   let local=clock.slice();for(const a of history)local=k.T[a].map(p=>local[p]);repairs+=guard(local,read,last);bank=read.map(p=>local[p]);
  }else {repairs+=guard(deck,read,last);bank=read.map(p=>deck[p]);}
  const a=decode?bank.indexOf(input[t]):input[t];if(a<0||a>=A)throw Error('illegal ciphertext');const c=bank[a];out.push(decode?a:c);
  if(id==='LD20'||id==='CF20')h=(((h<<1)^k.taps[id==='LD20'?a:c])&1048575)>>>0;
  if(id==='SD'||id==='MW')states=states.map((v,i)=>((v<<1)^k.extra[i][a]) & (id==='SD'?(i?8388607:2047):1048575));
  if(['SW4','AS','DL','ER','REF'].includes(id))deck=base.actions[a].map(p=>deck[p]);
  clock=base.S.map(p=>clock[p]);
  if(id==='SW4')restore(deck,clock,ids(4).map(j=>(4*t+j)%83));
  if(id==='ER'){let pos=Array(83);deck.forEach((v,p)=>pos[v]=p);for(let p=t%4;p<83;p+=4){let j=pos[clock[p]],x=deck[p],y=deck[j];deck[p]=y;deck[j]=x;pos[x]=j;pos[y]=p;}}
  if(id==='AS'&&a===A-1)deck=clock.slice();
  if(id==='LR16'){let old=slots[a%16];if(old){if(old.a===a)refreshes++;else collisions++}slots[a%16]={a,time:t,expiry:t+16,slot:a%16};}history.push(a);if(history.length>16)history.shift();last=c;
 }return {out,repairs,expired,collisions,refreshes};}
function valid(S){R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(v=>R.lcp(s,v))),R.PREFIX);R.assert(S.flat().every(x=>Number.isInteger(x)&&x>=0&&x<83),'range');R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'doubles');}
function packet(q){const p=Q.source(q.trial,'A'),k=key(q.id,p.alphabet.length,q.trial),S=[],repairs=[],lease=[];
 for(const pt of p.pt){let z=codec(k,pt);R.eq(codec(k,z.out,true).out,pt);S.push(z.out);repairs.push(z.repairs);lease.push({expired:z.expired,collisions:z.collisions,refreshes:z.refreshes});}valid(S);
 const H=q.detect?D.detect(S).canonical:[],values={...Q.measure(S),...B.measure(S,{open:OPEN},['C6'])};R.eq(values.opportunities32,1152);
 return {...q,S,H,pt:p.pt,key:k,values,book:p.book,language:q.trial%9<3?'en':'fi',key_hash:sha(k),source_hash:sha(p.pt),roundtrip_characters:1027,doubles:0,repairs,lease};}
function nullPacket(q){const p=q.packet,S=p.S,r=rand('null',q.trial,p.id),frozen=S.map((s,i)=>s.map((_,t)=>t<=OPEN[i]));
 for(const h of p.H)for(let t=0;t<h.length;t++){frozen[h.i][h.start+t]=true;frozen[h.j][h.other_start+t]=true;}
 const rejections=[],T=S.map((s,i)=>{const free=ids(s.length).filter(t=>!frozen[i][t]),pool=free.map(t=>s[t]);
  for(let attempt=0;attempt<100000;attempt++){const order=shuffle(pool,r),v=s.slice();free.forEach((t,j)=>v[t]=order[j]);
   if(v.every((x,t)=>!t||x!==v[t-1])){rejections.push(attempt);return v;}}
  throw Error('null rejection cap');});valid(T);
 const hist=s=>ids(83).map(x=>s.filter(a=>a===x).length);R.eq(T.map(hist),S.map(hist));
 for(let i=0;i<9;i++)for(let t=0;t<S[i].length;t++)if(frozen[i][t])R.eq(T[i][t],S[i][t]);
 return {id:p.id,stage:'null',parent_trial:p.trial,trial:q.trial,S:T,H:D.detect(T).canonical,values:{...Q.measure(T),...B.measure(T,{open:OPEN},['C6'])},frozen_positions:frozen.flat().filter(Boolean).length,changed:T.reduce((n,s,i)=>n+s.filter((x,t)=>x!==S[i][t]).length,0),rejections,all_blocks_exact:true,all_histograms_exact:true,doubles:0};}
function io(dst,n){fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen.values()],packets:n},null,2)+'\n');}
function main(){const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='preflight'){Books.load();fs.writeFileSync(dst,JSON.stringify({lengths:R.LENGTHS,prefix:R.PREFIX,books:Books.load().map(b=>({id:b.id,language:b.language}))})+'\n');io(dst,0);return;}
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){if(Date.now()/1000>=+deadline)throw Error('deadline');let z;
  if(mode==='null')z=nullPacket(jobs[i]);else if(mode==='rescore')z={id:jobs[i].id,trial:jobs[i].trial,values:{...Q.measure(jobs[i].S),...B.measure(jobs[i].S,{open:OPEN},['C6'])}};
  else if(mode==='validate'){try{z=packet(jobs[i]);}catch(e){z={...jobs[i],KILL:e.message};}}else z=packet(jobs[i]);
  fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}
 fs.closeSync(fd);io(dst,jobs.length);}
module.exports={codec,key,packet,nullPacket};if(require.main===module)main();
