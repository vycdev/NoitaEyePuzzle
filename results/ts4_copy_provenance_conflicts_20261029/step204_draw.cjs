'use strict';
const fs=require('fs'), P=require('./step204_source.cjs'),H=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/ts_frame_complete_screen_20261029/worker.cjs');
const [jobsFile,output,namespace]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobsFile));const out=fs.openSync(output,'wx');
for(const q of jobs){const p=P.source(q.trial,+namespace),z=H.packet(q,+namespace);if(JSON.stringify(p.pt)!==JSON.stringify(z.pt)||p.plans.length!==z.structural_attempts)throw Error('instrument mismatch');fs.writeSync(out,JSON.stringify({packet:z,provenance:p})+'\n');}fs.closeSync(out);
