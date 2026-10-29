'use strict';
const fs=require('fs');const old=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/worker.cjs'),tc=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/worker.cjs');
for(const j of JSON.parse(fs.readFileSync(process.argv[2])))process.stdout.write(JSON.stringify(j.kind==='Q4'?old.packet(j.job):tc.packet(j.job))+'\n');
