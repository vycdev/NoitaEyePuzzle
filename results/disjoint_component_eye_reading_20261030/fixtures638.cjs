'use strict';
const fs=require('fs'),D=require('./detector.cjs'),M=require('./machines523.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function fixtureKey(sizes){let off=0;const voices=sizes.map(n=>{const g={n,offset:off,mul:ids(n).map(a=>ids(n).map(b=>(a+b)%n)),inv:ids(n).map(a=>(n-a)%n),readers:[0]};off+=n;return g;});return {id:'FIXTURE',A:sizes.length,N:83,voices,route:ids(sizes.length),read:sizes.map(()=>0),steps:sizes.map(()=>sizes.map(()=>1)),D:ids(83),initial:sizes.map(()=>0)};}
const handS=[ids(36).map(i=>i%2),ids(36).map(i=>2+i%2)];
const k=fixtureKey([41,42]);k.route=[1,0];const goodS=[[0,0],[0,1]].map(start=>M.codec(k,Array(126).fill(0),false,start).out);
const ck=fixtureKey([24,24,35]),crossS=[Array(72).fill(0),Array(72).fill(1)].map(pt=>M.codec(ck,pt).out);
fs.writeFileSync(process.argv[2],JSON.stringify(Object.fromEntries([['hand',handS],['guaranteed',goodS],['cross',crossS]].map(([name,S])=>[name,{S,H:D.detect(S).H}]))));
