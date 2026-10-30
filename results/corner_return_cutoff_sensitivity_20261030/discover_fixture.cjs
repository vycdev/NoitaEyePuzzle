'use strict';
const W=require('./worker617.cjs'),fs=require('fs');
let state=640; function rnd(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return state%n;}
const schedule={1:4,2:2,5:4,6:4,9:4,10:4,11:4,12:4,13:4,14:4,15:4,16:3};
let S=Array.from({length:9},()=>[0]),expected=[];
for(let p=1;p<40;p++){
 let col; do {let pool=Array.from({length:83},(_,i)=>i);for(let i=82;i>0;i--){let j=rnd(i+1);[pool[i],pool[j]]=[pool[j],pool[i]];}col=pool.slice(0,9);let n=schedule[p-1]||0;for(let t=0;t<n;t++)col[2*t+1]=col[2*t];} while(col.some((x,i)=>x===S[i][p-1]));
 for(let i=0;i<9;i++)S[i].push(col[i]);let n=schedule[p-1]||0;for(let t=0;t<n;t++)expected.push([2*t,2*t+1,p-1]);
}
let H=W.canonical(S);fs.writeFileSync(process.argv[2],JSON.stringify({S,H,expected}));
