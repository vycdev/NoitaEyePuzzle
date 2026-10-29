// Single authorized detector rerun; imports no synthetic source/scalar collector.
'use strict';
const fs=require('fs'),path=require('path');
const D=require('./isomorph_selection_matched_20261028.cjs');
const root=path.resolve(__dirname,'..');
const out=path.join(root,'results/tracker_cyclic_embedding_20261029');
const power=JSON.parse(fs.readFileSync(path.join(out,'PILOT_POWER.json')));
const conf=JSON.parse(fs.readFileSync(path.join(out,'CONFIRMATION.json')));
if(power.status!=='PASS'||conf.status!=='COMPLETE')throw Error('Eye gate closed');
const dest=process.argv[2];
if(fs.existsSync(dest)||fs.existsSync(path.join(out,'EYE_SEALED.json')))throw Error('Eye already read');
const names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];
const raw=JSON.parse(fs.readFileSync(path.join(root,'data/derived/messages.json'),'utf8')).messages;
const S=names.map(n=>raw[n].values.slice(1)),H=D.detect(S).canonical;
fs.writeFileSync(dest,JSON.stringify({S,H})+'\n',{flag:'wx'});
