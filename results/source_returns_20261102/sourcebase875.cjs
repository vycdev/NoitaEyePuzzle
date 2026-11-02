'use strict';
// Prefix-only provider for the unchanged781 recipe. No repeat/site receipts.
const fs=require('fs'),assert=require('assert'),crypto=require('crypto');
const B=JSON.parse(fs.readFileSync('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json'));
const L=[98,102,117,101,136,123,118,119,113],OPEN=[24,24,24,5,9,5,20,20,20];
const fork=(i,j)=>i<3&&j<3?24:i<3?2:i>=6?20:[4,6,7,8].includes(i)&&[4,6,7,8].includes(j)?9:5;
const PREFIX=L.flatMap((_,i)=>L.slice(i+1).map((_,k)=>fork(i,i+k+1)));
const R={eq:(a,b)=>assert.deepStrictEqual(a,b),PREFIX,lcp:(a,b)=>{let k=0;while(k<Math.min(a.length,b.length)&&a[k]===b[k])k++;return k;}};
function base(trial){const b=B[trial%9],A=b.alphabet.length;let v=crypto.createHash('sha256').update('875-prefix'+trial).digest().readUInt32LE(0);const r=n=>{v=(Math.imul(v,1664525)+1013904223)>>>0;return v%n;};let pt=L.map(n=>Array.from({length:n},()=>r(A)));
 for(let t=0;t<25;t++){let colors=Array.from({length:A},(_,i)=>i);for(let k=A-1;k;k--){let j=r(k+1);[colors[k],colors[j]]=[colors[j],colors[k]];}let roots=[];for(let i=0;i<9;i++){let root=i;for(let j=0;j<i;j++)if(t<fork(j,i)){root=roots[j];break;}roots[i]=root;pt[i][t]=colors[root];}}
 return {pt,A,book:b.book};}
module.exports={base,R,Books:{load:()=>B}};
