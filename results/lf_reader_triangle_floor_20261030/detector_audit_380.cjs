'use strict';
const fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..');
const D=require(ROOT+'/results/structure_floor_corruption_sensitivity_20261029/detector_282.cjs');
const qs=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
for(const q of qs){const H=D.detect(q.S).H;if(JSON.stringify(H)!==JSON.stringify(q.H))throw Error('independent detector '+q.trial+' '+q.id);}
fs.writeFileSync(process.argv[3],JSON.stringify({status:'PASS',packets:qs.length,canonical_passage_arrays_identical:true,independent_detector:'282 aligned-strip builtins implementation, unchanged; corpus and producer encoders not imported'},null,2)+'\n');
