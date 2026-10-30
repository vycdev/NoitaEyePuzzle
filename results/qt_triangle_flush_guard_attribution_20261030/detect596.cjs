'use strict';
const fs=require('fs');
const detector=require('/Users/vycdev/code/NoitaEyePuzzle/results/marathon31_delayed_commit_20261030/detector.cjs');
const [src,dst]=process.argv.slice(2), q=JSON.parse(fs.readFileSync(src));
fs.writeFileSync(dst,JSON.stringify(detector.detect(q.S))+'\n');
