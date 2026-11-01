'use strict';
console.log('795_NODE_ENTRY');
const fs=require('fs'),vm=require('vm'),path=require('path'),D=__dirname;
const F=require(D+'/constructions795.cjs'),M=require(D+'/machines795.cjs');
const src=fs.readFileSync(D+'/worker740_template795.cjs','utf8'),ctx={crypto:require('crypto'),F,M,ids:F.ids};
vm.createContext(ctx);vm.runInContext(src.slice(src.indexOf('function rng('),src.indexOf('function run(')),ctx);
const out=[];
for(const law of ['R','I'])for(let z=0;z<16;z++){
 const N=11,A=4,trial=795025000+z,r=F.rng('795_auth',trial,law),core={deck:F.shuffle(F.ids(N),r)};
 let k=ctx.key(law==='R'?'R_6_3':'IRREG_R6_3',core,A,trial,N);
 k.tapes=k.tapes.map(ps=>law==='R'?ps.slice(0,2):[ps.find(p=>k.read.includes(p[0])),ps.find(p=>!k.read.includes(p[0]))]);
 k.actions=k.tapes.map(ps=>{const t=F.ids(N);for(const[x,y]of ps)[t[x],t[y]]=[t[y],t[x]];return t.map(x=>k.S[x]);});
 const text=F.ids(48).map(()=>r.below(A)),ct=ctx.codec(k,text).out;
 if(JSON.stringify(ctx.codec(k,ct,true).out)!==JSON.stringify(text))throw Error('roundtrip');
 out.push({law,trial,key:k,text,ct});
}
fs.writeFileSync(D+'/generated/node_auth.json',JSON.stringify(out));console.log('795_NODE_DONE',out.length,process.cpuUsage());
