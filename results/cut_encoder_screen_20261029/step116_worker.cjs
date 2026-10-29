'use strict';
const fs=require('fs'),path=require('path'),root=path.resolve(__dirname,'../..');
const E=require(root+'/results/marathon9_20261029/marathon9_worker.cjs'),W=require(root+'/scripts/mixing_dial_confirmation_20261029.cjs'),B=require(root+'/scripts/b_decomposition_20261029.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){const p=E.packet(q,26.62280701754386),source=W.totalEye(q.trial,.6),key=E.key(q.id,source.alphabet.length,q.trial,26.62280701754386);const v=B.measure(p.S,{open:[24,24,24,5,9,5,20,20,20]},['C6']);fs.writeSync(fd,JSON.stringify({packet:p,serialized:JSON.stringify(p),plaintext:source.pt,key,C6:v.C6})+'\n');}fs.closeSync(fd);
