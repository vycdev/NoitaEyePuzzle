process.stderr.write('784_FORMS_NODE_ENTRY\n');
'use strict';
const fs=require('fs'),Source=require('../marathon42_20261031/source781.cjs');
const hb=()=>{const c=process.cpuUsage();if(process.env.HEARTBEAT_PATH)fs.writeFileSync(process.env.HEARTBEAT_PATH,String((c.user+c.system)/1e6));};hb();
const [input,output]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(input)),fd=fs.openSync(output,'wx');
for(const job of jobs){let trial=job.trial,dropped=[];for(let attempt=0;;attempt++){
 if(attempt>=10000)throw Error('source cap');
 const s=Source.make('RECORD_LEMMA_FIELDS',trial),bad=Source.bad24(s.pt);
 if(!bad.length){fs.writeSync(fd,JSON.stringify({...s,index:job.index,attempts:attempt+1,dropped})+'\n');break;}
 dropped.push({trial,source_hash:s.source_hash,bad});trial+=9;
 }hb();}
fs.closeSync(fd);hb();
