'use strict';
process.stderr.write('794_SUPPLIED_STREAM_REPLAY_ENTRY\n');
const fs=require('fs'),D=require('./seeded_decision794.cjs'),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const [input,output,receipt]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(input)),old=JSON.parse(fs.readFileSync(output));
let checked=0;
for(let i=0;i<jobs.length;i++){
 const q=jobs[i],r=old[i];if(q.kind!=='supplied_base')continue;
 const initial=D.seedForTrial(q.trial),budget=r.attempts.reduce((a,b)=>a+b,0),
       z=D.decideState(q.base,initial,{mode:'plain',proposalBudget:budget});
 if(z.status!=='SUCCESS_FOR_THIS_STATE'||!eq(z.tapes,r.tapes)||!eq(z.attempts,r.attempts))throw Error('supplied stream mismatch');
 checked++;
}
fs.writeFileSync(receipt,JSON.stringify({status:'PASS',supplied_streams:checked,
 additional_seeds:0,additional_proposals:0,new_supports:0,full_seed_space_exhausted:false,
 role:'validation of executable exact finite procedure against the already supplied constructor control; no new campaign'},null,2)+'\n');
