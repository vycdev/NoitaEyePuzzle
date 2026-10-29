'use strict';
const fs=require('fs');const w=require(process.argv[2]);const rows=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(JSON.parse);const out=[];
for(const id of ['SD','MW','ER','REF']) for(const p of rows.slice(0,4)){
 const k=w.key(id,p.key.A,p.trial),S=p.pt.map(s=>w.codec(k,s).out);
 for(let i=0;i<9;i++){const a=w.codec(k,S[i],true).out;if(JSON.stringify(a)!==JSON.stringify(p.pt[i]))throw Error('roundtrip');if(S[i].some((x,t)=>t&&x===S[i][t-1]))throw Error('double');}
 out.push({id,trial:p.trial,key:k,pt:p.pt,S});
}
fs.writeFileSync(process.argv[4],out.map(JSON.stringify).join('\n')+'\n');
