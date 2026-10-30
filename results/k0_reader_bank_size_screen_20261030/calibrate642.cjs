'use strict';
const fs=require('fs'),path=require('path');const root=path.resolve(__dirname,'../..');const detector=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
const lens=[98,102,117,101,136,123,118,119,113];let seed=642987;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n}
let base=lens.map((n,j)=>{let a=[j+1];for(let t=1;t<n;t++){let v;do{v=j===0?10+rand(20):j===1?40+rand(20):10+rand(73)}while(v===a[t-1]);a.push(v)}return a});base[0][0]=base[1][0]=0;
for(let lag=1;lag<=8;lag++)base[1][1+lag]=base[0][1+lag];let late=base.map(x=>x.slice());for(let lag=1;lag<=8;lag++)late[1][1+lag]=40+lag;for(let lag=17;lag<=24;lag++)late[1][1+lag]=late[0][1+lag];
fs.writeFileSync(process.argv[2],JSON.stringify([base,late].map(S=>({S,H:detector.detect(S).H})))+'\n');
