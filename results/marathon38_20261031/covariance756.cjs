'use strict';
const fs=require('fs'),M=require('./machines756.cjs'),N=7,A=2,I=M.ids(N),suffixes=M.ids(256).map(u=>M.ids(8).map(i=>(u>>i)&1)),prefixes=[[],...[0,1,2,3,4,5,6,7].map(u=>M.ids(3).map(i=>(u>>i)&1))];
function iso(x,y){let f=new Map(),g=new Map();for(let i=0;i<x.length;i++){if((f.has(x[i])&&f.get(x[i])!==y[i])||(g.has(y[i])&&g.get(y[i])!==x[i]))return false;f.set(x[i],y[i]);g.set(y[i],x[i]);}return true;}
let laws={},checks=0;
for(const id of M.LAWS){let witness=null,passed=0;for(let z=0;z<2&&!witness;z++){let k=M.key(id,{deck:I.slice()},A,756040000+z,N),states=prefixes.map(w=>M.codec(k,w).state);
 for(let i=0;i<states.length&&!witness;i++)for(let j=i+1;j<states.length&&!witness;j++)for(const w of suffixes){let x=M.codec(k,w,false,states[i]).out.slice(3),y=M.codec(k,w,false,states[j]).out.slice(3);checks++;if(!iso(x,y)){witness={N,A,key:k,prefixes:[prefixes[i],prefixes[j]],common_word:w,discarded:3,outputs:[x,y]};break;}passed++;}}
 laws[id]={checks:passed+(witness?1:0),bounded_three_suffix_witness:witness,scope:witness?'Explicit reachable-state counterexample after3 common inputs':'Finite checks only; proof remains in CATALOG, scalar absence is not a proof.'};}
fs.writeFileSync(process.argv[2],JSON.stringify({status:'LATE_DESCRIPTIVE',checks,laws,selection_influence:false},null,2)+'\n');
