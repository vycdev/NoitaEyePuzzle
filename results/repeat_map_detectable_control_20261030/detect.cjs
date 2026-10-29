'use strict';
// Uses only the pinned selection-matched detector, not a 295 implementation.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const pins=JSON.parse(fs.readFileSync(path.join(__dirname,'INPUTS.json'))).paths;
for(const p of pins){const b=fs.readFileSync(p.path);if(b.length!==p.bytes||crypto.createHash('sha256').update(b).digest('hex')!==p.sha256)throw Error('pin '+p.path);}
const D=require('/Users/vycdev/code/NoitaEyePuzzle-lane10/scripts/marathon8b_detector_20261029.cjs');
const data=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(data.map(S=>D.detect(S).canonical)));
