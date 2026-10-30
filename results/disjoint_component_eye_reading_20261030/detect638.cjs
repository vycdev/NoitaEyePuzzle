'use strict';
const fs=require('fs'),D=require('./detector.cjs');
const ref=require('../../scripts/isomorph_selection_matched_20261028.cjs');
const rows=JSON.parse(fs.readFileSync(process.argv[2]));
const out=rows.map(q=>{const H=D.detect(q.S).H;if(JSON.stringify(H)!==JSON.stringify(ref.detect(q.S).canonical))throw Error('independent detector');return {id:q.id,trial:q.trial,H};});
fs.writeFileSync(process.argv[3],JSON.stringify(out));
