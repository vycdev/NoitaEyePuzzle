'use strict';
const fs=require('fs'),{run}=require('./driver642.cjs');
let fd=fs.openSync(process.argv[2],'wx');
for(const n of [7,9])for(const r of [2,3]){
 const A=r+2, deck=Array.from({length:n},(_,i)=>i),read=deck.slice(0,A),spare=A;
 const actions=Array.from({length:A},(_,a)=>{let p=deck.slice();[p[a%n],p[(a+1)%n]]=[p[(a+1)%n],p[a%n]];return p});
 const k={deck,read,spare,actions};
 for(let len=0;len<=6;len++)for(let mask=0;mask<Math.pow(A,len);mask++){
  let v=mask,w=[];for(let i=0;i<len;i++){w.push(v%A);v=Math.floor(v/A)}
  let q=run(k,w,r);fs.writeSync(fd,JSON.stringify({k,w,r,...q})+'\n');
 }}fs.closeSync(fd);
