'use strict';
const fs=require('fs'),{run}=require('./engine607.cjs'),root=require('path').resolve(__dirname,'../..'),historical=require(root+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
const fd=fs.openSync(process.argv[2],'wx');let ncases=0;
for(let n=7;n<=9;n++)for(let guard of [false,true])for(let size=0;size<=8;size++)for(let bits=0;bits<2**size;bits++){
 let S=Array.from({length:n},(_,i)=>(i+1)%n),actions=[2,3].map(j=>{let a=Array.from({length:n},(_,i)=>i);[a[0],a[j]]=[a[j],a[0]];return a.map(i=>S[i]);});
 let k={deck:Array.from({length:n},(_,i)=>i),read:[0,1],spare:2,S,actions,id:'K0',H:0};let word=Array.from({length:size},(_,i)=>(bits>>i)&1);
 if(!guard){/* make previous never a bank face using an unguarded variant below */}
 // Exhaust guarded historical K0; compare independently in Python.
 if(!guard)continue;
 let z=run(k,word),s=historical.initial(k);for(let i=0;i<word.length;i++){let t=historical.tick(k,s,word[i]);if(t.value!==z.trace[i].c||JSON.stringify(t.state.D)!==JSON.stringify(z.trace[i].deck))throw Error('historical');s=t.state;}
 fs.writeSync(fd,JSON.stringify({k,word,out:z.out,trace:z.trace})+'\n');ncases++;
}fs.closeSync(fd);console.log(ncases);
