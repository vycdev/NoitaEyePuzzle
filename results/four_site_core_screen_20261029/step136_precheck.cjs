'use strict';
const fs=require('fs'),W=require('./step136_worker.cjs'),D=require('../../scripts/marathon8b_detector_20261029.cjs');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);let a=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').slice(0,16).map(JSON.parse);
for(const q of a)if(!eq(D.detect(q.S).canonical,q.H))throw Error('saved detector mismatch');
let checked=0,broken=false;
for(const id of ['C0','C1','C2'])for(const A of [27,30]){
 let k=W.makeKey({id,trial:136000001+A,cross_mean:.854198803,space:A-1,e:4},A),K=k.core;
 function legal(U){return U.every(u=>u.length===83&&new Set(u).size===83)&&k.read.every((r,a)=>k.read.every(p=>U[a][p]!==r))}
 if(!legal(k.actions))throw Error('legality');
 function corecheck(U){return U.every(u=>K.every((p,i)=>u[p]===K[(i+1)%4])&&u.every((v,p)=>K.includes(p)===K.includes(v)))}
 if(!corecheck(k.actions))throw Error('core');
 if(K.length){let x=k.actions.map(u=>u.slice());[x[0][K[0]],x[0][K[1]]]=[x[0][K[1]],x[0][K[0]]];if(corecheck(x))throw Error('broken core accepted');broken=true;
  for(let t=0;t<4;t++)for(let x=0;x<3**t;x++){let deck=k.deck.slice(),z=x;for(let j=0;j<t;j++){let u=k.actions[z%3];deck=u.map(p=>deck[p]);z=Math.floor(z/3)} for(let i=0;i<4;i++)if(deck[K[i]]!==k.deck[K[(i+t)%4]])throw Error('clock');checked++;}}
 let pt=Array.from({length:100},(_,i)=>(i*7+3)%A),ct=W.codec(k,pt),dec=W.codec(k,ct,true);if(!eq(pt,dec))throw Error('roundtrip');
}
console.log(JSON.stringify({saved_detector_packets:a.length,clock_words:checked,broken_core_rejected:broken,mechanics:'PASS'}));
