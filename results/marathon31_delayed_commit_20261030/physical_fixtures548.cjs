'use strict';
const fs=require('fs'),W=require('./worker548.cjs'),M=require('./machines548.cjs'),N=require('./block_null.cjs'),T=require('./source.cjs'),R=require('../../scripts/related_text_models_20261025.cjs');
const names=['WB1','WB4','PIPE2','PIPE4','PIPE6'],L=[98,102,117,101,136,123,118,119,113],A=27;
const shared=Array.from({length:136},(_,t)=>(t*t+7*t+11)%A),pt=L.map(n=>shared.slice(0,n));
for(const f of T.forks())for(let j=0;j<f.children.length;j++)for(const i of f.children[j])pt[i][f.fork]=(shared[f.fork]+j)%A;
const out=[];
for(const id of names){const trial=548009000+names.indexOf(id),key=W.key(id,A,trial),S=pt.map(p=>M.codec(key,p).out);
 const p={id,trial,stage:'physical_fixture',control:false,language:'en',book:0,key,pt,S,H:W.canonical(S)};out.push(p);
 const n=N.draw(p);out.push({id:id+'_NULL',parent_id:id,trial,stage:p.stage,control:true,language:'en',book:0,S:n.S,H:W.canonical(n.S),null_receipt:n.null_receipt});}
fs.writeFileSync(process.argv[2],out.map(q=>JSON.stringify(q)).join('\n')+'\n');
