'use strict';
const fs=require('fs');const {machine}=require('./machine629.cjs');
const detector=require('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/marathon31_delayed_commit_20261030/detector.cjs');
const base='/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030/generated/';
const read=p=>fs.readFileSync(p,'utf8').trim().split('\n').map(JSON.parse),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let n=0,chars=0,faults={queue_not_shifted:0,persistent_guard:0};
for(const q of read(base+'toys.jsonl')){let a=machine(q.k,q.word);if(!same(a.out,q.out)||!same(a.trace,q.trace)||!same(machine(q.k,a.out,true).out,q.word))throw Error('toy mismatch');n++;chars+=q.word.length;
 for(const f of Object.keys(faults)){try{if(!same(machine(q.k,q.word,false,f).out,q.out))faults[f]++;}catch(e){faults[f]++;}}
}
let packets=0,ticks=0;
for(const q of read(base+'archive_packets.jsonl'))if(q.id==='K0'||q.id==='QT_TC6_3'){
 for(let i=0;i<9;i++){let a=machine(q.key,q.pt[i]);if(!same(a.out,q.S[i])||!same(machine(q.key,q.S[i],true).out,q.pt[i]))throw Error('archive mismatch');ticks+=q.pt[i].length;}packets++;
}
if(!faults.queue_not_shifted||!faults.persistent_guard)throw Error('fault escaped');
let lengths=[98,102,117,101,136,123,118,119,113], seed=629987;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%83;}
let a=lengths.map((n,j)=>{let s=[j+1];while(s.length<n){let v=rand();if(v!==s[s.length-1])s.push(v);}return s});a[0][0]=a[1][0]=0;a[1][1]=(a[0][1]+1)%83;
for(let lag=1;lag<=8;lag++)a[1][1+lag]=a[0][1+lag];
let b=a.map(x=>x.slice());for(let lag=1;lag<=8;lag++)b[1][1+lag]=(a[0][1+lag]+17)%83;for(let lag=17;lag<=24;lag++)b[1][1+lag]=b[0][1+lag];
let plant=[a,b].map(S=>({id:'PLANT',trial:0,language:'en',book:'plant',S,H:detector.detect(S).H}));
fs.writeFileSync(process.argv[2],JSON.stringify({status:'PASS',toy_words:n,toy_characters:chars,archive_packets:packets,archive_characters:ticks,fault_detections:faults,plant})+'\n');
