'use strict';
// The only imported measurement component: the pinned canonical detector.
const readline=require('readline');
const D=require('../../scripts/marathon8b_detector_20261029.cjs');
const r=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
r.on('line',line=>{const q=JSON.parse(line); process.stdout.write(JSON.stringify(D.detect(q).canonical)+'\n')});
