'use strict';
// Serial, synthetic-only generation. Read access is an exact pinned closure.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),original=fs.readFileSync,seen=new Set();
const closure=JSON.parse(original.call(fs,__dirname+'/INPUT_CLOSURE.json'));
const allow=new Set(closure.files.map(q=>path.resolve(ROOT,q.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(!s.startsWith(__dirname+'/')&&!allow.has(s))throw Error('outside exact closure '+s);
 if(s.includes('/scratch/'))throw Error('scratch forbidden');seen.add(s);
}return original.call(this,p,...args);};
const T=require('./source.cjs'),Core=require('./core.cjs'),E=require('./encoders.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Detector=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([461000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function geom(r){let n=1;while(r.below(8)!==0){n++;if(n>100000)throw Error('geometric cap');}return n;}
function power(g,e){const p=ids(g.length);for(let j=0;j<e;j++)for(let i=0;i<p.length;i++)p[i]=g[p[i]];return p;}
function leader(base,trial){const b=Books.load()[trial%9],r=rng('common-leader',trial),start=r.below(b.text.length-32),tokens=Array.from(b.text.slice(start,start+32),x=>b.alphabet.indexOf(x));return {start,tokens,pt:base.pt.map(s=>tokens.concat(s.slice(32)))};}
function plan(arm,base,trial){
 const empty=()=>ids(9).map(()=>[]);
 if(arm==='B0')return {pt:base.pt.map(s=>s.slice()),events:empty(),mechanism:{name:'conditioned-source'}};
 const z=leader(base,trial),r=rng(arm,trial),events=empty(),A=base.key.read.length,meta={name:arm,leader_start:z.start,leader_tokens:z.tokens};
 if(arm==='RI3'){
  const indicators=ids(9).map(()=>ids(3).map(()=>r.below(3))),times=[];let t=0;
  for(let j=0;j<3;j++){t+=geom(r);times.push(t);}
  for(let i=0;i<9;i++)for(let j=0;j<3;j++)if(times[j]<32){
   const prefix=indicators[i].slice(0,j+1),P=prefix[j]===0?ids(83):shuffle(ids(83),rng(arm,trial,'node',prefix));events[i].push({at:times[j],P,prefix});
  }
  Object.assign(meta,{indicators,times});
 }else if(arm==='STB'){
  const nodes=[];
  function split(members,parent){if(members.length<2)return;const t=parent+geom(r);
   if(t>=32){nodes.push({members,parent,at:t,censored:true});return;}
   const order=shuffle(members,r),cut=1+r.below(members.length-1),children=[order.slice(0,cut),order.slice(cut)],letters=shuffle(ids(A),r).slice(0,2);
   children.forEach((m,c)=>m.forEach(i=>z.pt[i][t]=letters[c]));nodes.push({members,parent,at:t,censored:false,children,letters});
   children.forEach(m=>split(m,t));
  }split(ids(9),0);meta.nodes=nodes;
 }else if(arm==='CGE'){
  const cycle=shuffle(ids(83),r),g=ids(83);cycle.forEach((a,j)=>g[a]=cycle[(j+1)%83]);
  const at=geom(r),exponents=ids(9).map(()=>r.below(83));
  if(at<32)for(let i=0;i<9;i++)events[i].push({at,P:power(g,exponents[i]),exponent:exponents[i]});
  Object.assign(meta,{at,g,exponents});
 }else throw Error('arm '+arm);
 return {pt:z.pt,events,mechanism:meta};
}
function codec(k,seq,events,decode=false){
 let D=k.deck.slice(),last=-1,guards=0;const out=[],spare=ids(83).find(p=>!k.read.includes(p));
 for(let t=0;t<seq.length;t++){
  for(const e of events)if(e.at===t)D=D.map(c=>e.P[c]);
  const bank=k.read.map(p=>D[p]),j=bank.indexOf(last);if(j>=0){bank[j]=D[spare];guards++;}
  const a=decode?bank.indexOf(seq[t]):seq[t];if(a<0||a>=bank.length)throw Error('invalid symbol');
  const c=bank[a];if(c===last||new Set(bank).size!==bank.length)throw Error('bank');
  out.push(decode?a:c);last=c;D=k.actions[a].map(p=>D[p]);
 }return {out,guards};
}
function packet(q,base,core){
 const k=E.key('K0',core,q.trial),p=plan(q.id,base,q.trial),S=[],trace=[];
 for(let i=0;i<9;i++){
  const z=codec(k,p.pt[i],p.events[i]);R.eq(codec(k,z.out,p.events[i],true).out,p.pt[i]);
  if(q.id==='B0'){const old=E.codec(k,p.pt[i]);R.eq(z.out,old.out);R.eq(z.guards,old.guards);}S.push(z.out);trace.push({guards:z.guards});
 }
 R.eq(S.map(s=>s.length),R.LENGTHS);
 if(q.id==='B0')R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {...q,S,pt:p.pt,key:k,events:p.events,mechanism:p.mechanism,H:Detector.detect(S).canonical,trace,
  language:base.language,book:base.book,source_hash:sha(p.pt),base_key_hash:sha(base.key),key_hash:sha(k),
  structural_attempts:base.structural_attempts,rejections:base.rejections,source_edits:base.edits};
}
function run(src,dst,deadline){
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let previous=-1,base,core;
 for(let i=0;i<jobs.length;i++){
  const q=jobs[i];if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==previous){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',base.key,q.trial);previous=q.trial;}
  const z=packet(q,base,core);fs.writeSync(fd,JSON.stringify(z)+'\n');
  if(q.make_null){const n=require('./block_null.cjs').draw(z);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:Detector.detect(n.S).canonical,language:z.language,book:z.book,null_receipt:n.null_receipt,source_hash:z.source_hash})+'\n');}
  if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={rng,plan,codec,packet};if(require.main===module)run(...process.argv.slice(2));
