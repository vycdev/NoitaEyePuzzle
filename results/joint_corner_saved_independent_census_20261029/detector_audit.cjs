'use strict';
const fs=require('fs'),readline=require('readline'),{detect}=require('./detector.cjs');
(async()=>{
 const [packets,detector,idsPath,output]=process.argv.slice(2);
 const ids=new Set(JSON.parse(fs.readFileSync(idsPath,'utf8')));const expected=new Map();
 for(const line of fs.readFileSync(detector,'utf8').trim().split('\n')){const d=JSON.parse(line);if(ids.has(d.trial))expected.set(JSON.stringify([d.trial,d.id,d.control]),d.H);}
 let count=0;const problems=[];const inp=readline.createInterface({input:fs.createReadStream(packets),crlfDelay:Infinity});
 for await(const line of inp){const q=JSON.parse(line);if(!ids.has(q.trial))continue;const k=JSON.stringify([q.trial,q.id,q.control]),actual=detect(q.S).hits,want=expected.get(k);
  if(JSON.stringify(actual)!==JSON.stringify(want))problems.push(k);count++;
 }
 fs.writeFileSync(output,JSON.stringify({status:problems.length?'FAIL':'PASS',packets:count,mismatches:problems})+'\n',{flag:'wx'});
 if(problems.length||count!==ids.size*12)process.exitCode=1;else console.log(`PASS ${count} independently enumerated detector packets`);
})().catch(e=>{console.error(e);process.exitCode=1});
