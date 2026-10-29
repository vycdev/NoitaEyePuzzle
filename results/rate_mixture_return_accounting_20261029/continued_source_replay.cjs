'use strict';
const fs=require('fs'), crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane14/results/tc_be3_rate_mixture_20261029';
const worker=require(root+'/worker.cjs');
const rows=fs.readFileSync(root+'/generated/pilot_packets.jsonl','utf8').trim().split('\n').map(JSON.parse);
let n=0;
for(const saved of rows){const job=Object.fromEntries(['id','trial','m','level','c','stage','rate'].map(k=>[k,saved[k]])); const replay=worker.packet(job);if(JSON.stringify(replay)!==JSON.stringify(saved))throw Error('mismatch '+saved.id+' '+saved.trial);n++;}
fs.writeFileSync('results/rate_mixture_return_accounting_20261029/CONTINUED_SOURCE_REPLAY.json',JSON.stringify({status:'PASS',saved_jobs_replayed:n,method:'exact deterministic replay of saved jobs; no new seed or rate'},null,2)+'\n');
