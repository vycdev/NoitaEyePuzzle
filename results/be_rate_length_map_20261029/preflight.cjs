'use strict';
const W=require('./worker.cjs'),fs=require('fs');let fail=0;
for(const f of [()=>W.measure(null),()=>W.measure([[]]),()=>W.writeRows('/nonexistent/step226/out',[]),()=>fs.readFileSync('/nonexistent/step226/input')]){try{f();}catch(e){fail++;}}
if(fail!==4)throw Error('malformed or missing path did not fail');
let t=process.hrtime.bigint();for(let trial of W.alloc(226010000,8))W.group(trial,[[0,1],[0,12],[1,1],[1,3],[1,6],[1,12]]);let sec=Number(process.hrtime.bigint()-t)/1e9;let forecast=sec*32/8*17/7*2;fs.writeFileSync(process.argv[2],JSON.stringify({replayed_pilot_seconds:sec,conservative_main_seconds:forecast,formula:'pilot elapsed * 32/8 * 17/7 * 2',malformed_missing_export_failures:fail})+'\n',{flag:'wx'});if(forecast>10000)throw Error('forecast exceeds remaining cap');
