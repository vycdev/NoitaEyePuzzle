'use strict';
const fs=require('fs'),P=require('./physical.cjs'),W=require('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/worker621.cjs');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), jobs=JSON.parse(process.argv[2]),dest=process.argv[3],end=+process.argv[4],fd=fs.openSync(dest,'wx');
for(const trial of jobs){
 if(Date.now()/1000>=end)throw Error('deadline');const {base,core}=W.base(trial,'step663');
 for(const id of ['R_6_3','K0']){
  const q=W.packet({id,trial,stage:'step663'},base,core);let enc=q.pt.map(s=>P.encode(q.key,s).out),dec=q.S.map(s=>P.decode(q.key,s));
  const discrepancies=[];for(let i=0;i<9;i++){if(!eq(enc[i],q.S[i]))discrepancies.push('encode:'+i);if(!eq(dec[i],q.pt[i]))discrepancies.push('decode:'+i);}
  q.independent_S=enc;q.independent_plaintext=dec;q.discrepancies=discrepancies;
  fs.writeSync(fd,JSON.stringify(q)+'\n');
 }
}
fs.closeSync(fd);
