'use strict';
const fs=require('fs'),D=require('./detector.cjs');
const rows=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
let n=0;for(const r of rows)if(!r.null){if(JSON.stringify(D.detect(r.S).canonical)!==JSON.stringify(r.H))throw Error('detector mismatch');n++;}
console.log(JSON.stringify({originals:n,detector_rebuilt:true}));
