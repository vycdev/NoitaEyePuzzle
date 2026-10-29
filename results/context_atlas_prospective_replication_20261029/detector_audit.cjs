'use strict';
const fs=require('fs'), detector=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_detector_20261029.cjs');
const p=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse),s=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(JSON.parse);
if(p.length!==s.length)throw Error('length');
for(let i=0;i<p.length;i++)if(JSON.stringify(detector.detect(p[i].S).canonical)!==JSON.stringify(s[i].H))throw Error('passage mismatch '+i);
console.log(JSON.stringify({status:'PASS',packets:p.length}));
