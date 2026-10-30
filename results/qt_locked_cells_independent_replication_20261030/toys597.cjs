'use strict';
const fs=require('fs'),{run}=require('./encoder597.cjs');
function words(n){return Array.from({length:1<<n},(_,v)=>Array.from({length:n},(_,i)=>(v>>i)&1));}
function key(n,d,guard){let S=Array.from({length:n},(_,i)=>(i+1)%n), actions=[0,1].map(a=>{let p=Array.from({length:n},(_,i)=>i),j=a?3:2;[p[0],p[j]]=[p[j],p[0]];return p.map(i=>S[i]);});return {deck:Array.from({length:n},(_,i)=>i),read:[0,1],spare:2,S,actions,kind:'QT',d,guard};}
const fd=fs.openSync(process.argv[2],'wx');
for(let n=7;n<=9;n++)for(let d of [2,3])for(let guard of [false,true]){
 const k=key(n,d,guard);
 for(let m=0;m<=8;m++)for(const word of words(m)){
  const z=run(k,word),rev={...k,deck:k.deck.map(v=>n-1-v)},rz=run(rev,word);
  if(JSON.stringify(rz.out)!==JSON.stringify(z.out.map(v=>n-1-v)))throw Error('equivariance');
  fs.writeSync(fd,JSON.stringify({k,word,out:z.out,trace:z.trace})+'\n');
 }
}
fs.closeSync(fd);
