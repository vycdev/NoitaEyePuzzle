'use strict';
const fs=require('fs'),D=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_detector_20261029.cjs');
const p=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
const s=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(JSON.parse);
if(p.length!==s.length)throw Error('row count');
let n=0;
for(let i=0;i<p.length;i++){
 const a=D.detect(p[i].S).canonical,b=s[i].H;
 if(JSON.stringify(a)!==JSON.stringify(b))throw Error('detector disagreement '+i);
 n++;
}
console.log(JSON.stringify({status:'PASS',packets:n}));
