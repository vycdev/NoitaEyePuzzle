'use strict';
const fs=require('fs'),path=require('path');
const D=require(path.resolve(__dirname,'../../scripts/marathon8b_detector_20261029.cjs'));
let q=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));q.H=D.detect(q.S).canonical;fs.writeFileSync(process.argv[3],JSON.stringify(q)+'\n');
