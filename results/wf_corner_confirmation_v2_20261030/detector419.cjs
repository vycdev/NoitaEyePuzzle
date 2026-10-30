'use strict';
const fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..'),D=require(ROOT+'/results/structure_floor_corruption_sensitivity_20261029/detector_282.cjs');
const qs=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
for(const q of qs)if(JSON.stringify(D.detect(q.S).H)!==JSON.stringify(q.H))throw Error('independent detector '+q.id+' '+q.trial);
fs.writeFileSync(process.argv[3],JSON.stringify({status:'PASS',packets:qs.length,canonical172_vs_independent282:true},null,2)+'\n');
