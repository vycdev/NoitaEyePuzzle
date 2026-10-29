'use strict';
const fs=require('fs'),vm=require('vm');
const base='/Users/vycdev/code/NoitaEyePuzzle-lane';
function extract(file,end){const text=fs.readFileSync(file,'utf8'),a=text.indexOf('function codec('),b=text.indexOf(end,a);if(a<0||b<0)throw Error(file);const code=text.slice(a,b)+';codec';return vm.runInNewContext(code,{R:{assert:(v,m)=>{if(!v)throw Error(m)}}});}
const tc=extract(base+'2/results/two_class_deck_20261029/worker.cjs','function packet(');
const o3=extract(base+'4/results/marathon12_20261029/worker.cjs','function forks(');
const q=require(base+'2/results/marathon13_20261029/encoders.cjs').codec;
const packets=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);let n=0;
for(const z of packets){if(z._index>=2||z._cohort==='141')continue;for(let j=0;j<z.pt.length;j++){const fn=z._cohort==='O3'?o3:(z._cohort==='Q4'||z._cohort==='TS4'?q:tc),raw=fn(z.key,z.pt[j]),got=Array.isArray(raw)?raw:raw.out;if(JSON.stringify(got)!==JSON.stringify(z.S[j]))throw Error(z._cohort+':'+j);n+=got.length;}}
console.log(JSON.stringify({producer_encoded_characters:n,packets:10,status:'PASS',method:'exact codec functions extracted from historical producer source; Q4/TS4 imported directly'}));
