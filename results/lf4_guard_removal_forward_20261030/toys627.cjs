'use strict';
const fs=require('fs'),m=require('./physical627.cjs');
let f=fs.openSync(process.argv[2],'wx');
for(let n=5;n<=7;n++){
 let k={deck:Array.from({length:n},(_,i)=>(i*2)%n),read:[0,1,2],spare:3,actions:[]};
 if(new Set(k.deck).size!==n)k.deck=Array.from({length:n},(_,i)=>i);
 for(let a=0;a<3;a++){let x=Array.from({length:n},(_,i)=>i);[x[a],x[(a+2)%n]]=[x[(a+2)%n],x[a]];k.actions.push(x);}
 for(let len=0;len<=8;len++)for(let bits=0;bits<2**len;bits++){
  let word=Array.from({length:len},(_,i)=>(bits>>i)&1);
  for(let g of [false,true]){
   let p=m.run(k,word,g);let faults={};for(let fault of ['retained','persistent','early'])faults[fault]=m.run(k,word,g,false,fault);
   fs.writeSync(f,JSON.stringify({k,word,g,p,faults})+'\n');
  }
 }
}
fs.closeSync(f);
