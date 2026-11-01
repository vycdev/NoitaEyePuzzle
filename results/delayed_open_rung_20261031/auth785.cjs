console.log('785_NODE_AUTH_ENTRY');
'use strict';
const fs=require('fs'),vm=require('vm'),path=require('path');
const D=__dirname,root=path.resolve(D,'../..'),F=require(root+'/results/action_strength_dose_v2_20261030/reused611/constructions599.cjs'),M=require(root+'/results/action_strength_dose_v2_20261030/reused611/machines599.cjs');
const src=fs.readFileSync(root+'/results/sparse_reader_dose_20261030/worker740.cjs','utf8');const ctx={crypto:require('crypto'),F,M,ids:F.ids};vm.createContext(ctx);vm.runInContext(src.slice(src.indexOf('function rng('),src.indexOf('function run(')),ctx);
const rows=[];
for(const N of [11,83])for(const A of (N===11?[3,4]:[27,30]))for(const law of ['R','I'])for(let z=0;z<32;z++){
 const trial=785070000+z,r=F.rng('785deck',trial,N,A),core={deck:F.shuffle(F.ids(N),r)};let k=ctx.key(law==='R'?'R_6_3':'IRREG_R6_3',core,A,trial,N);
 if(N===11){k.tapes=k.tapes.map(ps=>law==='R'?ps.slice(0,2):[ps.find(p=>k.read.includes(p[0])),ps.find(p=>!k.read.includes(p[0]))]);k.actions=k.tapes.map(ps=>{let t=F.ids(N);for(const[x,y]of ps)[t[x],t[y]]=[t[y],t[x]];return t.map(x=>k.S[x]);});}
 const word=F.ids(100).map(()=>r.below(A)),ct=ctx.codec(k,word).out,pt=ctx.codec(k,ct,true).out;if(JSON.stringify(pt)!==JSON.stringify(word))throw Error('node codec');rows.push({N,A,law,trial,key:k,word,ct});
}
fs.writeFileSync(D+'/generated/node_auth.json',JSON.stringify(rows));console.log('785_NODE_AUTH_DONE',rows.length,process.cpuUsage());
