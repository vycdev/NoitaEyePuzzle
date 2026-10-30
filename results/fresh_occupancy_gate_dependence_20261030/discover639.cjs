'use strict';
const fs=require('fs'),path=require('path');
const detector=require(path.resolve(__dirname,'../../results/marathon31_delayed_commit_20261030/detector.cjs'));
const packets=JSON.parse(fs.readFileSync(process.argv[2]));
fs.writeFileSync(process.argv[3],JSON.stringify(packets.map(S=>({S,H:detector.detect(S).H})))+'\n');
