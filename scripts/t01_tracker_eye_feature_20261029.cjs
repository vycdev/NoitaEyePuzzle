// Conditional single-read adapter. Invoked only after the frozen power gate.
'use strict';
const fs=require('fs'),path=require('path');
const D=require('./isomorph_selection_matched_20261028.cjs');
const root=path.resolve(__dirname,'..'),out=path.join(root,'results/t01_tracker_followup_20261029');
const power=JSON.parse(fs.readFileSync(path.join(out,'FEATURE_POWER.json')));
if(power.status!=='PASS')throw Error('Eye access forbidden: power gate failed');
const dest=process.argv[2];if(fs.existsSync(dest))throw Error('single Eye read already sealed');
const names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];
const raw=JSON.parse(fs.readFileSync(path.join(root,'data/derived/messages.json'),'utf8')).messages;
const S=names.map(n=>raw[n].values.slice(1)),H=D.detect(S).canonical;
fs.writeFileSync(dest,JSON.stringify({S,H})+'\n',{flag:'wx'});
