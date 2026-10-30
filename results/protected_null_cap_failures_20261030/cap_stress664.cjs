'use strict';const fs=require('fs');const forced=require('./generated/forced_cap.cjs');
const lines=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
const rows=[];for(const p of lines.filter(x=>[646100001,646100002,646100047].includes(x.trial)&&x.id==='DICE24')){try{forced.draw(p);throw Error('cap mutation escaped')}catch(e){if(e.message!=='block-null rejection cap')throw e;if(e.receipt.failed_body!==0||e.receipt.attempts[0]!==100000)throw Error('off by one');rows.push({trial:p.trial,seconds:e.instrument.seconds,free:e.instrument.bodyStats[0].free,attempts:e.receipt.attempts,calls:e.instrument.calls});}}
fs.writeFileSync(process.argv[3],JSON.stringify(rows,null,2)+'\n');
