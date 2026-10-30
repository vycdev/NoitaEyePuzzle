'use strict';
// Complete packet with a known nonliteral isomorphic passage and redistributed returns.
const fs=require('fs'),path=require('path');const root=path.resolve(__dirname,'../..');
const detector=require(root+'/results/marathon31_delayed_commit_20261030/detector.cjs');
let seed=642921;function random(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;}
const lengths=[98,102,117,101,136,123,118,119,113];
let S=lengths.map((n,j)=>{let a=[j+1];while(a.length<n){let x=10+random(70);if(x!==a[a.length-1])a.push(x);}return a;});
S[1][0]=S[0][0]; S[1][1]=(S[0][1]+1)%83;
for(let i=40;i<80;i++)S[3][i]=(S[2][i]+17)%83;
let p=[S.map(a=>a.slice()),S.map(a=>a.slice())];
for(let k=1;k<=8;k++)p[0][1][1+k]=p[0][0][1+k];
for(let k=17;k<=24;k++)p[1][1][1+k]=p[1][0][1+k];
for(const s of p)fs.appendFileSync(process.argv[2],JSON.stringify({S:s,H:detector.detect(s).H})+'\n');
