'use strict';
const fs=require('fs'),U=require('./united601.cjs');
const pt=Array.from({length:9},()=>Array(120).fill(0)),layout=JSON.parse(fs.readFileSync(__dirname+'/LAYOUT.json')).entries;
const capped=U.plan(pt,layout,'S',601999999,0);if(capped.status!=='UNKNOWN'||capped.certificate)throw Error('sampler cap must not imply impossible');
const c={equality:[{a:0,b:1},{a:1,b:2}],inequality:[{a:0,b:2}],fixed:[]},bad=U.solveGraph(pt,c);
fs.writeFileSync(process.argv[2],JSON.stringify({sampler:capped,impossible:{status:bad.status,c,certificate:bad.certificate}}));
