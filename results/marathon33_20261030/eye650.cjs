'use strict';
// Exactly one raw read. Persist starts/counts only, never S, labels or arrows.
const fs=require('fs'),path=require('path'),D=__dirname;
if(!fs.existsSync(D+'/EYE_STARTED.json')||fs.existsSync(D+'/EYE_RESIDUES.json'))throw Error('one-shot guard');
if(JSON.parse(fs.readFileSync(D+'/CONTROLS.json')).status!=='PASS')throw Error('controls');
const C=require('./vendor632/reused611/vendor/results/marathon31_delayed_commit_20261030/detector.cjs');
const Other=require('./vendor632/reused611/vendor/scripts/marathon8b_detector_20261029.cjs');
const raw=JSON.parse(fs.readFileSync(path.resolve(D,'../../data/derived/messages.json')));
const names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];
const S=names.map(n=>raw.messages[n].values.slice(1));
if(JSON.stringify(S.map(s=>s.length))!==JSON.stringify([98,102,117,101,136,123,118,119,113]))throw Error('geometry');
const H=C.detect(S).H;if(JSON.stringify(H)!==JSON.stringify(Other.detect(S).canonical))throw Error('detector');
const rows=H.map(h=>({i:h.i,j:h.j,start:h.start,other_start:h.other_start,length:h.length,difference:h.other_start-h.start,residue:((h.other_start-h.start)%4+4)%4}));
const counts=[0,1,2,3].map(r=>rows.filter(h=>h.residue===r).length);
fs.writeFileSync(process.argv[2],JSON.stringify({passages:H.length,counts,concentration:Math.max(...counts)/H.length,passage_rows:rows,raw_reads:1,raw_hashes:0,labels_saved:false,fit:false},null,2)+'\n',{flag:'wx'});
