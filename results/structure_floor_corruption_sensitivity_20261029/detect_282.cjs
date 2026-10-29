'use strict';
const fs=require('fs'),D=require('./detector_282.cjs');
const [src,dst]=process.argv.slice(2),lines=fs.readFileSync(src,'utf8').trim().split('\n');
fs.writeFileSync(dst,lines.map(x=>{let q=JSON.parse(x);return JSON.stringify({uid:q.uid,...D.detect(q.S)})}).join('\n')+'\n');
