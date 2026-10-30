'use strict';
const fs=require('fs'),W=require('./reference701.cjs');
const L=[98,102,117,101,136,123,118,119,113], P=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];
let seed=731;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%83;}function lcp(a,b){let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;}
let S=L.map(n=>{let a=[];for(let t=0;t<n;t++){let x=rand();while(t&&x===a[t-1])x=rand();a.push(x);}return a;});
for(let i=1;i<9;i++)for(let t=0;t<2;t++)S[i][t]=S[0][t];
for(let i of [1,2])for(let t=2;t<24;t++)S[i][t]=S[0][t];
for(let i of [4,5,6,7,8])for(let t=2;t<5;t++)S[i][t]=S[3][t];
for(let i of [6,7,8])for(let t=5;t<9;t++)S[i][t]=S[4][t];
for(let i of [7,8])for(let t=9;t<20;t++)S[i][t]=S[6][t];
for(let i=0;i<9;i++)for(let t=1;t<L[i];t++)if(S[i][t]===S[i][t-1])S[i][t]=(S[i][t]+1)%83;
let ps=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)ps.push(lcp(S[i],S[j]));if(JSON.stringify(ps)!==JSON.stringify(P))throw Error('prefix');
let shifted=S.map(s=>s.slice());for(let t=45;t<75;t++)shifted[1][t]=(S[0][t]+11)%83;for(let t=29;t<42;t++)shifted[1][t]=S[0][t];
for(const s of [...S,...shifted])if(s.some((v,i)=>i&&v===s[i-1]))throw Error('double');
for(const [id,x] of [['base',S],['shift',shifted]])fs.writeFileSync(process.argv[2]+'/'+id+'.json',JSON.stringify({S:x,H:W.canonical(x)})+'\n');
