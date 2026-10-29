'use strict';
const fs=require('fs'),{detect}=require('./detector.cjs');
const q=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const found=S=>detect(S).hits.some(h=>h.start===0&&h.other_start===0&&h.length===40);
if(!found(q.preserved)||found(q.broken))throw Error('physical detector fixture failed');
console.log('PASS legal physical preserving/breaking detector control');
