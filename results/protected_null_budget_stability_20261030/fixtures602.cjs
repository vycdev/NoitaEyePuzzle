'use strict';
const fs=require('fs'),vm=require('vm'),N=require('./null602.cjs'),D=__dirname;
const src=fs.readFileSync(D+'/generated/deps/results/marathon31_delayed_commit_20261030/block_null.cjs','utf8');
function fixture(P,cap,indices){let calls=[];
 let code=src.replaceAll('Array(83)','Array(3)').replaceAll('ids(83)','ids(3)').replaceAll('r.below(83)','r.below(3)').replaceAll('i<9','i<S.length')
   .replace('OPEN=[24,24,24,5,9,5,20,20,20]','OPEN=[-1,-1,-1]').replace('t<=opening[i]','t<=OPEN[i]').replaceAll('2048','0').replaceAll('100000',String(cap)).replace('let P=ids(3)','let P='+JSON.stringify(P));
 const m={exports:{}};vm.runInNewContext(code,{module:m,require(){return {rng(){return {below(n){const v=indices[calls.length]??0;calls.push([n,v]);return v;}};}};}});
 let result=null,error=null;try{result=m.exports.draw({trial:602900000,id:'fixture',S:[[0,1,0],[0,1,0],[0,1,0]],H:[{i:0,j:1,start:0,other_start:0,length:1}]});}catch(e){error=e.message;}
 return {result,error,calls};}
// Impossible base1?? has residual00: cap3; positive base0?? has legal010,
// but forced index1 leaves ascending pool01 ->001 and hits cap1.
const out={impossible:fixture([1,0,2],3,[0,0,0]),positive_cap:fixture([0,1,2],1,[1]),
 successful:fixture([0,1,2],1,[0,0,1,1])};
fs.writeFileSync(process.argv[2],JSON.stringify(out));
