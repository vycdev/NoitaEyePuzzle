'use strict';
const fs=require('fs');const data=JSON.parse(fs.readFileSync(process.argv[2]));
for(const z of data){for(let i=0;i<9;i++){
 const k=z.key,pt=z.pt[i];let out=[];
 if(z.law==='T_v2'){
  let v=Array.from({length:2},(_,j)=>({p:k.notes[j%k.A],age:j,amp:1})),h=k.initial,prev=-1;
  const priority=Array(83);k.priority.forEach((x,j)=>priority[x]=j);const mod=x=>(x%83+83)%83;
  pt.forEach((a,t)=>{let scores=Array.from({length:83},(_,x)=>v.reduce((q,w)=>q+(w.amp+1)*(41-Math.min(mod(x-w.p),mod(w.p-x))),0));let order=Array.from({length:83},(_,x)=>x).sort((a,b)=>scores[b]-scores[a]||priority[a]-priority[b]);let pool=order.map(x=>k.lab[mod(x+h)]).filter(x=>x!==prev);let y=pool[a];out.push(y);v.forEach(w=>w.age++);let release=a===k.A-1, j=release?(v[1].age>v[0].age?1:0):t%2;v[j]={p:k.notes[a],age:0,amp:release?0:1+a%7};h=mod(h+k.steps[a]);prev=y;});
 }else{let d=k.deck.slice();for(const a of pt){out.push(d[k.read[a]]);d=k.actions[a].map(p=>d[p]);}}
 if(JSON.stringify(out)!==JSON.stringify(z.S[i]))throw Error('independent forward mismatch '+z.law+' '+z.trial);
}}
