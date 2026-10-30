'use strict';
const fs=require('fs'),readline=require('readline'),path=require('path');
const root=path.resolve(__dirname,'generated/mirror/results/repeat_erased_total_coverage_calibration_20261030');
const W=require(root+'/worker489.cjs'),D=require(root+'/detector.cjs'),R=require(path.resolve(root,'../../scripts/related_text_models_20261025.cjs'));
(async()=>{let n=0;for await(const line of readline.createInterface({input:fs.createReadStream(process.argv[2])})){const p=JSON.parse(line);W.physical(p.key,p.pt,p.S);if(JSON.stringify(D.detect(p.S).H)!==JSON.stringify(p.H))throw Error('detector');if(JSON.stringify(p.pt.flatMap((s,i)=>p.pt.slice(i+1).map(t=>R.lcp(s,t))))!==JSON.stringify(R.PREFIX))throw Error('tree');n++}console.log(JSON.stringify({n,physical:true,detector:true,tree:true}));})().catch(e=>{console.error(e);process.exit(1)});
