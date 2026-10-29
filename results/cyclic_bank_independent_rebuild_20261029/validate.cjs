'use strict';
const fs=require('fs'),crypto=require('crypto');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const W=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/scripts/mixing_dial_confirmation_20261029.cjs');
const K=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),assert=(x,m)=>{if(!x)throw Error(m)},mod=x=>(x%83+83)%83;
function trace(k,plain,cipher){let states=[],h=k.h,prev=-1,token=0,last=0,second=0,queue=[];let pri=[];if(k.P)k.P.forEach((v,i)=>pri[v]=i);
 for(let t=0;t<plain.length;t++){
  let coords=Array.from({length:83},(_,i)=>i),blocked=new Set();
  for(let q of queue)if(q>=0){blocked.add(q);blocked.add((q+1)%8);blocked.add((q+7)%8)}
  if(k.id==='S01')coords.sort((a,b)=>Number(blocked.has(a%8))-Number(blocked.has(b%8))||pri[a]-pri[b]);
  if(k.id==='S02')coords=coords.map(i=>mod(i+token));
  if(k.id==='CH8')coords=k.order.map(i=>k.charts[last][i]);
  if(k.id==='CH9')coords=k.order.slice();
  let z=mod(h+(k.id==='S02'?token:k.id==='CH9'?7*last+11*second:0));
  let shift=k.id==='CH9'?mod(h+7*last+11*second):h;
  let raw=coords.map(i=>k.L[mod(i+shift)]),bank=raw.filter(x=>x!==prev).slice(0,k.A),a=plain[t];
  assert(bank[a]===cipher[t]&&bank.indexOf(cipher[t])===a,'independent physical');
  states.push({raw,bank,z,prev,token,last,second,queue:queue.slice(),y:cipher[t]});
  if(k.id==='S01'){let route=a%8;queue.push(blocked.has(route)?-1:route);if(queue.length>3)queue.shift();}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-1:1)*(1+a));
  h=mod(h+(k.step||k.weights)[a]);second=last;last=a;prev=cipher[t];
 }return states;
}
function validateRun(k,a,b,row){let inv=[];k.L.forEach((v,i)=>inv[v]=i);const d=(x,y)=>mod(y.z-x.z),map=(x,delta)=>x<0?-1:k.L[mod(inv[x]+delta)];
 function preds(x,y,delta){let rr=true,bb=true;for(let j=0;j<83;j++)if(map(x.raw[j],delta)!==y.raw[j])rr=false;for(let j=0;j<k.A;j++)if(map(x.bank[j],delta)!==y.bank[j])bb=false;return [rr,map(x.prev,delta)===y.prev,bb];}
 let entry=d(a[0],b[0]);assert(entry===row.delta,'entry');let F={},R={},af=null,bf=null,ctx=[],ir=[];
 for(let i=0;i<a.length;i++){let x=a[i],y=b[i],fixed=preds(x,y,entry),inst=preds(x,y,d(x,y));let context=k.id==='S01'?eq(x.queue,y.queue):k.id==='S02'?true:k.id==='CH8'?x.last===y.last:x.last===y.last&&x.second===y.second;
  let tick={raw:fixed[0],omission:fixed[1],bank:fixed[2],context,instantRaw:inst[0],instantOmission:inst[1],instantBank:inst[2],token:x.token===y.token,phase:x.z===y.z};assert(eq(tick,row.ticks[i]),'tick');ctx.push(context);ir.push(inst[0]);if(bf===null&&!fixed[2])bf=i;
  if(af===null&&((Object.hasOwn(F,x.y)&&F[x.y]!==y.y)||(Object.hasOwn(R,y.y)&&R[y.y]!==x.y)))af=i;F[x.y]=y.y;R[y.y]=x.y;
 }
 let suffix=f=>{for(let i=0;i<a.length;i++){let ok=true;for(let j=i;j<a.length;j++)if(!f(i,j)){ok=false;break}if(ok)return i}return null};
 assert(af===row.firstArrow&&bf===row.firstBank,'first failure');assert(suffix((i,j)=>ctx[j])===row.contextSuffix,'context suffix');assert(suffix((i,j)=>ir[j])===row.rawSuffix,'raw suffix');assert(suffix((i,j)=>preds(a[j],b[j],d(a[i],b[i]))[2])===row.bankSuffix,'bank suffix');
}
function checkFile(file,expected){let text=fs.readFileSync(file,'utf8');assert(text.endsWith('\n'),'truncated');let rows=text.trim().split('\n').map(JSON.parse);assert(rows.length===expected.length,'count');let seen=new Set(),total=0,ticks=0;
 for(let n=0;n<rows.length;n++){let x=rows[n],s=expected[n];assert(eq(x.identity,s),'identity/order');let id=[s.id,s.language,s.stage,s.trial].join('/');assert(!seen.has(id),'duplicate');seen.add(id);
  let source=W.totalEye(s.trial,.6),k=['S01','S02'].includes(s.id)?E.key(s.id,source.alphabet.length,s.trial):K.key(s.id,source.alphabet.length,s.trial,16);
  // Reconstruct ciphertext without consuming the exported result; use original packets only.
  let path=s.id==='CH9'?'/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/generated/pilot_packets.jsonl':s.id==='CH8'?'/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/generated/main_packets.jsonl':'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon8b_20261029/generated/b_main_packets.jsonl';
  if(!cache[path])cache[path]=fs.readFileSync(path,'utf8').trim().split('\n').map(JSON.parse);let p=cache[path].find(p=>p.id===s.id&&p.trial===s.trial);assert(p,'packet missing');let states=source.pt.map((pt,i)=>trace(k,pt,p.S[i]));
  let cuts=source.pt.map((v,i)=>Math.max(...source.pt.map((w,j)=>{let n=0;if(i!==j)while(n<v.length&&n<w.length&&v[n]===w[n])n++;return n}))),expectedRuns=[];
  for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let offset=cuts[j]-source.pt[i].length+1;offset<source.pt[j].length-cuts[i];offset++){let lo=Math.max(cuts[i],cuts[j]-offset),hi=Math.min(source.pt[i].length,source.pt[j].length-offset);for(let t=lo;t<hi;t++)if(source.pt[i][t]===source.pt[j][t+offset]&&(t===lo||source.pt[i][t-1]!==source.pt[j][t+offset-1])){let z=t;while(z<hi&&source.pt[i][z]===source.pt[j][z+offset])z++;if(z-t>=24)expectedRuns.push([i,j,offset,t,z-t]);}}
  assert(x.runs.length===expectedRuns.length,'run count '+id+' actual '+x.runs.length+' expected '+expectedRuns.length+' cuts '+cuts);for(let z=0;z<x.runs.length;z++){let r=x.runs[z];assert(eq([r.pair[0],r.pair[1],r.offset,r.start,r.length],expectedRuns[z]),'run identity');validateRun(k,states[r.pair[0]].slice(r.start,r.start+r.length),states[r.pair[1]].slice(r.start+r.offset,r.start+r.offset+r.length),r);total++;ticks+=r.length;}
 }return {packets:rows.length,runs:total,ticks,sha256:crypto.createHash('sha256').update(text).digest('hex'),bytes:Buffer.byteLength(text)};
}
const cache={};
if(require.main===module){let s=JSON.parse(fs.readFileSync('results/cyclic_label_bank_census_20261029/SELECTOR.json'));if(process.argv[3]==='pilot'){let n={};s=s.filter(x=>{let k=x.id+'/'+x.language;return (n[k]=(n[k]||0)+1)<=2});}console.log(JSON.stringify(checkFile(process.argv[2],s)));}
module.exports={checkFile,trace,validateRun};
