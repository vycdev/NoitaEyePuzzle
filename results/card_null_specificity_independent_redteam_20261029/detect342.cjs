'use strict';
const fs=require('fs'),path=require('path');
const D=require(path.resolve(__dirname,'../../scripts/marathon8b_detector_20261029.cjs'));
const rows=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
for(const q of rows){if(JSON.stringify(D.detect(q.S).canonical)!==JSON.stringify(q.H))throw Error('detector mismatch '+q.trial+' '+q.id);}
console.log(JSON.stringify({packets:rows.length,detector:'pinned shared canonical detector',ok:true}));
