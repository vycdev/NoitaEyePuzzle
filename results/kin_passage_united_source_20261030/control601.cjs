'use strict';
const fs=require('fs'),U=require('./united601.cjs');
const p=Array.from({length:9},()=>Array(120).fill(0));
const cases=[];
function run(name,equality,inequality,fixed){const c={equality,inequality,fixed},g=U.solveGraph(p,c);cases.push({name,c,status:g.status,certificate:g.certificate,groups:g.groups?[...g.groups.values()].filter(x=>x.length>1):undefined});}
run('overlap_transitive_duplicate',[{a:0,b:1},{a:1,b:2},{a:0,b:1}],[],[]);
run('inequality_path',[{a:0,b:1},{a:1,b:2}],[{a:0,b:2}],[]);
run('fixed_value_path',[{a:0,b:1}],[],[{at:0,value:1},{at:1,value:2}]);
run('fixed_inequality',[{a:0,b:1},{a:2,b:3}],[{a:1,b:2}],[{at:0,value:1},{at:3,value:1}]);
fs.writeFileSync(process.argv[2],JSON.stringify(cases));
