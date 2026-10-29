'use strict';
// Step 278: synthetic-only independent physical and interval instrument.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const base='results/cyclic_label_bank_census_20261029/',out='results/cyclic_bank_independent_rebuild_20261029/';
const digest=x=>crypto.createHash('sha256').update(x).digest('hex'), sha=x=>digest(JSON.stringify(x));
const check=(v,m)=>{if(!v)throw Error(m)};
const files=['INPUTS.json','CODE_CLOSURE.json'];
for(const name of files) for(const x of JSON.parse(fs.readFileSync(base+name))) {let b=fs.readFileSync(x.path);check(digest(b)===x.sha256,'pin '+x.path);if(x.bytes)check(b.length===x.bytes,'size');}
const protocol='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/fingerprint_catalogue_20261029/PROTOCOL.json';
const books=JSON.parse(fs.readFileSync(protocol)).source.books;
for(const b of books){let p='/Users/vycdev/code/NoitaEyePuzzle/'+b.path,v=fs.readFileSync(p);check(v.length===b.bytes&&digest(v)===b.sha256,'book '+p);}
// Only the frozen public key/source factories are used; no saved driver is run.
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const W=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/scripts/mixing_dial_confirmation_20261029.cjs');
const K=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const mod=x=>(x%83+83)%83, ids=Array.from({length:83},(_,i)=>i);
function physical(k,values,decode=false){
 let h=k.h,prev=-1,last=0,second=0,token=0,queue=[],locks=0;const history=[],out=[];
 const pr=[];if(k.P) k.P.forEach((x,i)=>pr[x]=i);
 for(const v of values){
  let order;
  if(k.id==='S01') order=ids.slice().sort((a,b)=>Number(!!(locks&(1<<(a%8))))-Number(!!(locks&(1<<(b%8))))||pr[a]-pr[b]);
  else if(k.id==='S02') order=ids.slice().sort((a,b)=>mod(a-token)-mod(b-token));
  else if(k.id==='CH8')order=k.order.map(x=>k.charts[last][x]);
  else order=k.order.slice();
  let z=mod(h+(k.id==='CH9'?7*last+11*second:0));
  // S02 order rotates by token, yielding the effective phase h+token.
  const raw=order.map(x=>k.L[mod(x+z)]),bank=raw.filter(x=>x!==prev).slice(0,k.A);
  let a=decode?bank.indexOf(v):v;check(a>=0&&a<k.A,'physical decode');let y=bank[a];
  history.push({h,z:mod(z+(k.id==='S02'?token:0)),prev,last,second,token,queue:queue.slice(),raw,bank,y,a});out.push(decode?a:y);
  if(k.id==='S01'){let r=a%8;queue.push(locks&(1<<r)?-1:r);if(queue.length>3)queue.shift();locks=0;for(const q of queue)if(q>=0)locks|=(1<<q)|(1<<((q+1)%8))|(1<<((q+7)%8));}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-1:1)*(1+a));
  h=mod(h+(k.step||k.weights)[a]);second=last;last=a;prev=y;
 }
 return {out,history};
}
function cuts(pt){return pt.map((p,i)=>Math.max(...pt.map((q,j)=>{if(i===j)return 0;let n=0;while(n<Math.min(p.length,q.length)&&p[n]===q[n])n++;return n})));}
function intervalsA(a,b,ca,cb){let out=[];for(let off=cb-a.length+1;off<b.length-ca;off++){let lo=Math.max(ca,cb-off),hi=Math.min(a.length,b.length-off),i=lo;while(i<hi){if(a[i]!==b[i+off]){i++;continue}let s=i;while(i<hi&&a[i]===b[i+off])i++;if(i-s>=24)out.push([off,s,i-s]);}}return out;}
function intervalsB(a,b,ca,cb){let groups=new Map();for(let i=ca;i<a.length;i++)for(let j=cb;j<b.length;j++)if(a[i]===b[j]&&(i===ca||j===cb||a[i-1]!==b[j-1])){let n=0;while(i+n<a.length&&j+n<b.length&&a[i+n]===b[j+n])n++;if(n>=24){let off=j-i;if(!groups.has(off))groups.set(off,[]);groups.get(off).push([off,i,n]);}}return [...groups.keys()].sort((x,y)=>x-y).flatMap(x=>groups.get(x));}
function analyze(k,left,right){let inv=[];k.L.forEach((x,i)=>inv[x]=i);const delta=(a,b)=>mod(b.z-a.z);const map=(x,d)=>x===-1?-1:k.L[mod(inv[x]+d)];
 const raw=(a,b,d)=>a.raw.every((x,i)=>map(x,d)===b.raw[i]);
 const omission=(a,b,d)=>map(a.prev,d)===b.prev;
 const bank=(a,b,d)=>a.bank.every((x,i)=>map(x,d)===b.bank[i]);
 const context=(a,b)=> k.id==='S01'?JSON.stringify(a.queue)===JSON.stringify(b.queue):k.id==='S02'?true:k.id==='CH8'?a.last===b.last:a.last===b.last&&a.second===b.second;
 const d=delta(left[0],right[0]);let forward=new Map(),reverse=new Map(),firstArrow=null,firstBank=null,ticks=[];
 for(let i=0;i<left.length;i++){let a=left[i],b=right[i],di=delta(a,b);if(firstArrow===null&&((forward.has(a.y)&&forward.get(a.y)!==b.y)||(reverse.has(b.y)&&reverse.get(b.y)!==a.y)))firstArrow=i;forward.set(a.y,b.y);reverse.set(b.y,a.y);
  let fixedBank=bank(a,b,d);if(firstBank===null&&!fixedBank)firstBank=i;
  ticks.push({raw:raw(a,b,d),omission:omission(a,b,d),bank:fixedBank,context:context(a,b),instantRaw:raw(a,b,di),instantOmission:omission(a,b,di),instantBank:bank(a,b,di),token:a.token===b.token,phase:a.z===b.z});}
 const suffix=fn=>{for(let i=0;i<ticks.length;i++)if(fn(i))return i;return null};
 let cs=suffix(i=>ticks.slice(i).every(t=>t.context)),rs=suffix(i=>ticks.slice(i).every(t=>t.instantRaw));
 let bs=suffix(i=>{let dd=delta(left[i],right[i]);for(let j=i;j<ticks.length;j++)if(!bank(left[j],right[j],dd))return false;return true});
 return {delta:d,firstArrow,firstBank,contextSuffix:cs,rawSuffix:rs,bankSuffix:bs,ticks};
}
function select(){let s=JSON.parse(fs.readFileSync(base+'SELECTOR.json'));let chosen=new Map(s.map(x=>[[x.id,x.language,x.trial,x.stage].join('/'),x]));check(chosen.size===224,'selector duplicate');let found=new Map();for(const entry of JSON.parse(fs.readFileSync(base+'INPUTS.json')))for(const line of fs.readFileSync(entry.path,'utf8').trim().split('\n')){let p=JSON.parse(line),stage=p.stage||'main',key=[p.id,p.language,p.trial,stage].join('/');if(chosen.has(key)){check(!found.has(key),'duplicate packet');found.set(key,p);}}check(found.size===224,'missing packets');return s.map(x=>[x,found.get([x.id,x.language,x.trial,x.stage].join('/'))]);}
function runPacket(sel,p){let source=W.totalEye(p.trial,.6),key=['S01','S02'].includes(p.id)?E.key(p.id,source.alphabet.length,p.trial):K.key(p.id,source.alphabet.length,p.trial,16);check(sha(source.pt)===sel.source_hash&&sha(key)===sel.key_hash,'digest');let hs=[];
 for(let i=0;i<source.pt.length;i++){let f=physical(key,source.pt[i]);check(JSON.stringify(f.out)===JSON.stringify(p.S[i]),'encoding');let r=physical(key,p.S[i],true);check(JSON.stringify(r.out)===JSON.stringify(source.pt[i]),'decoding');check(sha(f.history)===sha(r.history),'history');hs.push(f.history);}
 let c=cuts(source.pt),runs=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let a=intervalsA(source.pt[i],source.pt[j],c[i],c[j]),b=intervalsB(source.pt[i],source.pt[j],c[i],c[j]);check(JSON.stringify(a)===JSON.stringify(b),'interval mismatch');for(const [offset,start,length] of a){let row=analyze(key,hs[i].slice(start,start+length),hs[j].slice(start+offset,start+offset+length));runs.push({pair:[i,j],offset,start,length,...row});}}
 return {identity:sel,stateDigests:hs.map(sha),runs};}
function execute(mode){let sel=select(),n={};let rows=mode==='pilot'?sel.filter(([s])=>{let k=s.id+'/'+s.language;return (n[k]=(n[k]||0)+1)<=2}):sel;check(rows.length===(mode==='pilot'?16:224),'count');let file=out+'generated/'+mode+'.jsonl',fd=fs.openSync(file,'w');try {for(const [s,p] of rows){let x=runPacket(s,p);fs.writeSync(fd,JSON.stringify(x)+'\n');console.log(s.id,s.language,s.trial,x.runs.length);}}finally{fs.closeSync(fd)}
 let expected=rows.map(x=>x[0]),v=require('./validate.cjs').checkFile(file,expected);fs.writeFileSync(out+'generated/'+mode+'_seal.json',JSON.stringify(v,null,2)+'\n');console.log('SEALED',JSON.stringify(v));}
if(require.main===module){if(['pilot','full'].includes(process.argv[2]))execute(process.argv[2]);else throw Error('usage: node rebuild.cjs pilot|full');}
module.exports={physical,intervalsA,intervalsB,analyze,cuts,execute};
