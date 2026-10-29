'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),L=require('./laws.cjs'),P=require('./public_readers.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),cat=JSON.parse(fs.readFileSync(__dirname+'/CATALOG.json')).laws;
function inv(p){const z=[];p.forEach((v,i)=>z[v]=i);return z;}
function key(N,A,j,reader){const r=E.rng('toy-bank',N,A,j),S=ids(N);for(let t=N-1;t>0;t--){let u=r.below(t+1);[S[t],S[u]]=[S[u],S[t]];}
 const actions=[],tapes=[];for(let a=0;a<A;a++){let T=ids(N),ps=[];for(let z=0;z<8;z++){let x=r.below(N),y=r.below(N-1);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];ps.push([x,y]);}actions.push(T.map(p=>S[p]));tapes.push(ps);}
 return {id:reader,deck:ids(N),read:ids(A),H:reader==='LF4'?3:0,coeff:[1,1,1],actions,S,tapes};}
function inverseCodec(k,word){let loc=inv(k.deck),h=ids(k.H).fill(0),last=-1,out=[],U=k.actions.map(inv);const A=k.read.length,spare=A;
 for(const a of word){const q=k.id==='LF4'?((h.reduce((s,v)=>s+v,0)-a)%A+A)%A:a;
  let face=loc.indexOf(q);if(face===last)face=loc.indexOf(spare);out.push(face);last=face;loc=loc.map(p=>U[a][p]);if(k.H)h=h.slice(1).concat(a);
 }return {out,D:inv(loc),h,last};}
function event(a,b){let first=a.findIndex((v,i)=>v!==b[i]),run=0,hit=false;for(let i=first+1;first>=0&&i<a.length;i++){run=a[i]===b[i]?run+1:0;if(run>=13)hit=true;}
 let mask=true;for(let i=0;i<49;i++){const want=i<24||(i>=28&&i<32)||i>=36;if((a[i]===b[i])!==want)mask=false;}return {run:hit,mask};}
function* words(A){for(let i=0;i<A**4;i++){let n=i,w=[];for(let j=0;j<4;j++){w.push(n%A);n=Math.floor(n/A);}yield w;}}
function* perms(a,n=0){if(n===a.length){yield a.slice();return;}for(let i=n;i<a.length;i++){[a[n],a[i]]=[a[i],a[n]];yield*perms(a,n+1);[a[n],a[i]]=[a[i],a[n]];}}
function fromState(k,x,word){const A=k.read.length,spare=A;let D=x.D.slice(),h=x.h.slice(),last=x.last,out=[];for(const a of word){const q=k.id==='LF4'?((h.reduce((s,v)=>s+v,0)-a)%A+A)%A:a;let c=D[q];if(c===last)c=D[spare];out.push(c);last=c;D=k.actions[a].map(p=>D[p]);if(k.H)h=h.slice(1).concat(a);}return {D,h,last,out};}
let rows=[],paths=0,ticks=0,mismatches=0,cov=0,covMis=0;
for(let N=5;N<=7;N++)for(let A=2;A<=4;A++)for(const reader of ['K0','LF4']){
 const sums=Object.fromEntries(cat.map(c=>[c.id,{mask:0,run13:0,count:0,nonidentity_run13:0}]));
 for(let j=0;j<32;j++){
 const k=key(N,A,j,reader),eng=P.engine(k);
 for(const c of cat)for(const w of words(A)){
  const pair=L.toyPair(c.id,w,A);if(!pair)continue;const zs=[];
  for(const word of pair){const a=eng.codec(word,false,true),b=inverseCodec(k,word),end=a.states.at(-1);if(!same(a.out,b.out)||!same(end.D,b.D)||!same(end.h,b.h)||end.last!==b.last)mismatches++;zs.push(a);paths++;ticks+=word.length;}
  const e=event(zs[0].out,zs[1].out),z=sums[c.id];z.count++;z.mask+=e.mask;z.run13+=e.run;z.nonidentity_run13+=e.run&&!same(zs[0].states.at(-1).D,zs[1].states.at(-1).D);
 }
 }
 for(const c of cat){const z=sums[c.id];rows.push({N,A,reader,law:c.id,...z,mask_probability:z.count?z.mask/z.count:null,run_probability:z.count?z.run13/z.count:null});}
 const k=key(N,A,0,reader);
 for(const sigma of perms(ids(N)))for(let boundary=0;boundary<32;boundary++){
  const h=ids(k.H).map(t=>(boundary+t)%A),D=ids(N).map(i=>(i+boundary)%N),last=boundary%(N+1)-1;
  const x={D,h,last},y={D:D.map(v=>sigma[v]),h,last:last<0?-1:sigma[last]},word=ids(16).map(t=>(boundary+t*t+t)%A);
  const a=fromState(k,x,word),b=fromState(k,y,word);cov++;if(!same(a.out.map(v=>sigma[v]),b.out)||!same(a.D.map(v=>sigma[v]),b.D)||b.last!==sigma[a.last])covMis++;
 }
 process.stderr.write(JSON.stringify({N,A,reader,paths,cov})+'\n');
}
const kill=cat.map(c=>({law:c.id,mask_mass_cells:rows.filter(r=>r.law===c.id&&r.mask>0).length,run_mass_cells:rows.filter(r=>r.law===c.id&&r.run13>0).length,killed:covMis>0||!rows.some(r=>r.law===c.id&&(r.mask||r.run13))}));
const surviving=cat.filter(c=>!kill.find(z=>z.law===c.id).killed),selected=surviving.filter(c=>c.screen_priority).slice(0,6).map(c=>c.id);
fs.writeFileSync(__dirname+'/TOY.json',JSON.stringify({status:mismatches||covMis?'FAIL':'PASS',representations:2,paths,ticks,mismatches,covariance_cases:cov,covariance_mismatches:covMis,rows,kill,selected},null,2)+'\n');if(mismatches||covMis)throw Error('toy failed');
