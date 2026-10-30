'use strict';
const fs=require('fs'),path=require('path'),D=require(path.resolve(__dirname,'generated/mirror/results/repeat_erased_total_coverage_calibration_20261030/detector.cjs'));
let packets=JSON.parse(fs.readFileSync(process.argv[2]));for(const p of packets)p.H=D.detect(p.S).H;
fs.writeFileSync(process.argv[3],JSON.stringify(packets));
