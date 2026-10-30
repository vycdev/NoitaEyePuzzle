'use strict';
// Input factory only. Solver never imports this file or reads answer packets.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),D=__dirname,G=D+'/generated',V=G+'/vendor';
const original=fs.readFileSync,seen=new Set();
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||/EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('forbidden target access');seen.add(s);
}return original.call(this,p,...args);};
const K=require(V+'/results/marathon26_return_timing_20261030/keys437.cjs');
const T=require(V+'/results/marathon31_delayed_commit_20261030/source.cjs');
const TC=require(V+'/results/marathon31_delayed_commit_20261030/tc109.cjs');
const Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs');
const K0=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
const Null=require(V+'/results/marathon31_delayed_commit_20261030/block_null.cjs');
const Det=require(V+'/scripts/marathon8b_detector_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),inv=p=>{let q=[];p.forEach((x,i)=>q[x]=i);return q;};
function geometry(){return K.FAMILIES.flatMap(f=>[0,1].flatMap(A=>[0,1].map(B=>({id:f+A+B,actions:ids(41).map(a=>{
 const g=K.geom(f,83,a,A,B),h=inv(g),S=p=>p.map(x=>(x+1)%83);
 if(a<3)return [S(a===0||f==='RF'&&a===2?ids(83):a===1?g:h),S(a===0||f==='RF'&&a===2?ids(83):a===1?g:h)];
 return f==='RF'?[S(ids(83)),S(g)]:[S(g),S(h)];
})}))));}
function encode(k,s){let d=k.deck.slice();return s.map(a=>{let c=d[k.read[a]];d=k.actions[a].map(x=>d[x]);return c;});}
function packet(q){
 const spec={id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.role};
 const b=T.editedSource(spec);let key;
 if(q.kind==='K0'){
   const tc=TC.makeKey(spec,b.alphabet.length),core=Core.key('RA12',tc,q.trial);key=K0.key('K0',core,q.trial);
 }else key=K.make(q.geometry||'WF11',b.alphabet.length,q.trial);
 const S=b.pt.map(s=>encode(key,s));
 const p={...q,alphabet:b.alphabet,pt:b.pt,key,S,book:b.book,structural_attempts:b.structural_attempts,language:q.trial%9<3?'en':'fi'};
 if(q.kind==='protected'){let n=Null.draw({...p,id:'WF11',H:Det.detect(S).canonical});p.S=n.S;p.null_receipt=n.null_receipt;p.original=S;}
 return p;
}
const [mode,input,output]=process.argv.slice(2);
if(mode==='geometry')fs.writeFileSync(input,JSON.stringify(geometry())+'\n');
else if(mode==='packets'){
 const jobs=JSON.parse(fs.readFileSync(input));const ans=[],pack=[];
 for(const q of jobs){const p=packet(q);ans.push(p);pack.push({id:q.id,role:q.role,S:p.S});}
 fs.writeFileSync(output,JSON.stringify(ans)+'\n');fs.writeFileSync(output+'.inputs.json',JSON.stringify(pack)+'\n');
 fs.writeFileSync(output+'.IO.json',JSON.stringify([...seen].sort())+'\n');
}else if(mode==='short'){
 const jobs=JSON.parse(fs.readFileSync(input));fs.writeFileSync(output,JSON.stringify(jobs.map(q=>{const key=K.make(q.geometry,q.A,q.trial);return {...q,key,S:q.pt.map(s=>encode(key,s))};}))+'\n');
}else throw Error('mode');
