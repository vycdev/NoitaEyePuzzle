'use strict';
const fs=require('fs');
const detector=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/canonical_saved_card_census_20261029/detector.cjs');
const rows=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
fs.writeFileSync(process.argv[3],JSON.stringify(rows.map(q=>detector.detect(q.ct).H))+'\n');
