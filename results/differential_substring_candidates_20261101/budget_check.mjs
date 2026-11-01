// Independently written closed integer arithmetic. No scientific imports/data.
import fs from 'node:fs';
const root=new URL('.',import.meta.url);
const tinyWords=1+3+9+27, tinyEvents=3+18+81;
const rows=2*4*tinyWords+2*2*4*6;
const offsets=2*4*tinyWords*3+2*4*6*27+2*4*6*30;
const weighted=2*4*tinyEvents*3+2*4*11*27+2*4*11*30;
const cat={occ:6*offsets+2*rows,coord:1600000,transitions:100000,grammar:150000,pairs:10000,incidences:50000,parser:1500000,bytes:30000000};
const small={occ:12000,coord:3000000,transitions:200000,grammar:100000,pairs:20000,incidences:100000,parser:3000000,bytes:60000000};
const oracle={occ:2*2*4*40*3,coord:200000,transitions:10000,grammar:10000,pairs:0,incidences:10000,parser:100000,bytes:5000000};
const delivery={occ:5000,coord:1000000,transitions:100000,grammar:100000,pairs:10000,incidences:100000,parser:1000000,bytes:100000000};
const compare={occ:0,coord:500000,transitions:0,grammar:0,pairs:0,incidences:0,parser:1000000,bytes:60000000};
const caps={occ:400000,coord:32000000,transitions:2000000,grammar:3000000,pairs:200000,incidences:1200000,parser:32000000,bytes:1000000000};
const expected={occ:387048,coord:31300000,transitions:1910000,grammar:2610000,pairs:190000,incidences:1010000,parser:31100000,bytes:825000000};
let totals={},pass=rows===416&&offsets===3696&&weighted===7464;
for(const k of Object.keys(cat)){totals[k]=16*cat[k]+small[k]+oracle[k]+delivery[k]+3*compare[k];pass&&=totals[k]===expected[k]&&totals[k]<=caps[k];}
const rec={utc:new Date().toISOString(),rows,offsets,weighted,totals,caps,cpu:16*20+20+20+3*20+300+20+3,pass_gate:pass};
if(process.argv[2]==='forecast'){
 const forecast=JSON.parse(fs.readFileSync(new URL('FORECAST.json',root)));
 let independent={};
 for(const k of Object.keys(cat))independent[k]=forecast.actual[k]+2*(2*cat[k]+compare[k])+8*cat[k]+delivery[k];
 rec.forecast=independent;
 rec.pass_gate&&=Object.keys(cat).every(k=>independent[k]===forecast.projected[k]&&independent[k]<=caps[k]);
 rec.pass_gate&&=forecast.pass_gate;
}
console.log(JSON.stringify(rec));
if(!rec.pass_gate)process.exitCode=1;
