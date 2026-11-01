'use strict';
// Extracted arithmetic only: no historical modules, key constructor or mains.
process.stderr.write('800_NATIVE_SEMANTICS_ENTRY\n');
const fs=require('fs'),crypto=require('crypto');
const q=JSON.parse(fs.readFileSync(0,'utf8'));
function step(s){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return [s>>>0,(t^t>>>14)>>>0];}
function init(trial){return crypto.createHash('sha256').update(JSON.stringify([271000000,'core8',trial])).digest().readUInt32LE(0);}
process.stdout.write(JSON.stringify({steps:q.states.map(step),initial:q.trials.map(init),cross_boundary:[67316680,67316681].map(u=>Math.floor(u/4294967296*1e9)/1e9<.015673386)}));
