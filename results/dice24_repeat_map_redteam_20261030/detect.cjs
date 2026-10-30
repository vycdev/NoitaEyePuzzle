'use strict';
const fs=require('fs');
const D=require('../../scripts/marathon8b_detector_20261029.cjs');
const x=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(x.map(s=>D.detect(s).canonical)));
