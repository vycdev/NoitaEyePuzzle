'use strict';
const fs=require('fs'),path=require('path'),F=require('./factory691.cjs');
const a=fs.readFileSync(path.join(__dirname,'generated/replay661.jsonl'),'utf8').trim().split('\n').map(JSON.parse);let n=0;
for(const x of a){if(!['K0','R_8_0'].includes(x.id))continue;let p=F.packet(x.id,x.trial,661000000,x.stage);if(x.source_hash!==p.source_hash||x.key_hash!==p.key_hash||JSON.stringify(x.S)!==JSON.stringify(p.S)||JSON.stringify(x.H)!==JSON.stringify(p.H))throw Error('factory replay mismatch');n++;}if(n!==32)throw Error('incomplete replay');console.log(JSON.stringify({status:'PASS',packets:n,source_key_ciphertext_canonical_passages:'exact'}));
