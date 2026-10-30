'use strict';
const fs=require('fs'),readline=require('readline'),path=require('path');
const root=path.resolve(__dirname,'generated/mirror'),T=require(root+'/results/repeat_erased_total_coverage_calibration_20261030/source.cjs');
const O=[24,24,24,5,9,5,20,20,20];
(async()=>{let n=0;for(let file of process.argv.slice(2))for await(let line of readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity})){if(!line)continue;let p=JSON.parse(line),t=p.trial,b=T.packet({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386,stage:'489'});for(let i=0;i<9;i++)for(let j=0;j<=O[i];j++)if(p.erased[i][j]!==b.pt[i][j])throw Error('protected source changed '+t);if(JSON.stringify(b.book)!==JSON.stringify(p.book)||b.language!==p.language)throw Error('source allocation');if(++n%256===0)console.error(n)}console.log(JSON.stringify({packets:n,protected_source_preserved:true,status:'PASS'}))})().catch(e=>{console.error(e);process.exit(1)});
