'use strict';
const fs=require('fs');
const D=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_detector_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const Q=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/s2_robust_null_20261029.cjs');
const data=fs.readFileSync(process.argv[2],'utf8').trim().split('\n');const fd=fs.openSync(process.argv[3],'wx');
for (const line of data){const q=JSON.parse(line);q.H=D.detect(q.S).canonical;q.values={...Q.measure(q.S),...B.measure(q.S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])};fs.writeSync(fd,JSON.stringify(q)+'\n');}fs.closeSync(fd);
