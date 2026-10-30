'use strict';
const fs=require('fs');let [input,table]=process.argv.slice(2),stats=JSON.parse(fs.readFileSync(table)),tot={};
for(const line of fs.readFileSync(input,'utf8').trim().split('\n')){const z=JSON.parse(line).o;let v=[];
 for(const pair of z.outputs){let equal=pair[0].map((x,i)=>x===pair[1][i]),first=equal.indexOf(false,24),any=false,ret=false,run=0;for(let i=24;i<49;i++){run=equal[i]?run+1:0;if(run>=13){any=true;if(first>=0&&i-run+1>first)ret=true;}}let mask=equal.every((x,i)=>x===(i<24||(i>=28&&i<32)||i>=36));v.push([+any,+ret,+mask]);}
 for(let k=0;k<3;k++){let id=z.cell+'/'+z.reader+'/'+['any13','return13','mask'][k],lang=z.lang?'FI':'EN',key=id+'/'+lang;tot[key]??=[[0,0],[0,0]];tot[key][v[0][k]][v[1][k]]++;}
}
for(let [id,item] of Object.entries(stats.events))for(let lang of ['EN','FI'])if(JSON.stringify(item[lang].paired)!==JSON.stringify(tot[id+'/'+lang]))throw Error('paired '+id+'/'+lang);
console.log(JSON.stringify({paired_tables_checked:Object.keys(tot).length,discrepancies:0}));
