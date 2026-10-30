'use strict';
// Shared canonical step-632 detector, used only for discovery, never counters.
const fs=require('fs'),readline=require('readline');
const D=require('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/reused611/vendor/results/marathon31_delayed_commit_20261030/detector.cjs');
(async()=>{let [src,dst]=process.argv.slice(2);let fd=fs.openSync(dst,'wx');for await(const s of readline.createInterface({input:fs.createReadStream(src)})){let x=JSON.parse(s);let h=D.detect(x.S).H;fs.writeSync(fd,JSON.stringify({trial:x.trial,id:x.id,H:h})+'\n')}fs.closeSync(fd)})().catch(e=>{console.error(e.stack);process.exitCode=1});
