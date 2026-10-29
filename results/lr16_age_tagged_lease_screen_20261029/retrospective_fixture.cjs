'use strict';
const fs=require('fs'),w=require(process.argv[2]);const input=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(JSON.parse);const rows=input.filter(x=>x.id==='EX16').slice(0,32);if(rows.length!==32)throw Error('missing rows');
const Q=require(process.argv[4]+'/scripts/s2_robust_null_20261029.cjs');let out=[];
for(const p of rows){let a=w.key('LR16',p.key.A,p.trial),b=w.key('EX16',p.key.A,p.trial);let L=p.pt.map(s=>w.codec(a,s).out),E=p.pt.map(s=>w.codec(b,s).out);out.push({trial:p.trial,lr:Q.measure(L).S2,ex:Q.measure(E).S2});}
const k=w.key('LR16',rows[0].key.A,rows[0].trial);let witness=null;for(let a=0;a<k.A&&!witness;a++)for(let b=a+1;b<k.A&&!witness;b++){let x=k.T[a].map(p=>k.T[b][p]),y=k.T[b].map(p=>k.T[a][p]);if(x.some((v,i)=>v!==y[i]))witness={a,b,site:x.findIndex((v,i)=>v!==y[i])};}if(!witness)throw Error('no noncommuting actions');console.log(JSON.stringify({pairs:out,noncommuting:witness}));
