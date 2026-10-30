'use strict';
// Only invoked from Stage5 after the disk gate and validation seal pass.
const fs=require('fs'),path=require('path'),D=require('./detector.cjs');
const gate=JSON.parse(fs.readFileSync(__dirname+'/POWER_GATE.json'));
const controls=JSON.parse(fs.readFileSync(__dirname+'/CONTROLS.json'));
if(gate.status!=='PASS'||controls.status!=='PASS')throw Error('Eye forbidden');
const raw=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../../data/derived/messages.json')));
const names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];
const S=names.map(n=>raw.messages[n].values.slice(1));
if(JSON.stringify(S.map(s=>s.length))!==JSON.stringify([98,102,117,101,136,123,118,119,113]))throw Error('Eye geometry');
fs.writeFileSync(process.argv[2],JSON.stringify({S,H:D.detect(S).H,raw_packet_reads:1,raw_packet_hashes:0}),{flag:'wx'});
