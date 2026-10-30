'use strict';
const fs=require('fs'),W=require('./generated/worker621.cjs');
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=null,b,core;
for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');if(q.trial!==last){({base:b,core}=W.base(q.trial,q.stage));last=q.trial;}let p=W.packet(q,b,core);p.source_audit={edits:b.edits,rejections:b.rejections,rejected_plans:b.rejected_plans,baseline_events:b.baseline_events,baseline_source_hash:b.baseline_source_hash,structural_attempts:b.structural_attempts};fs.writeSync(fd,JSON.stringify(p)+'\n');}
fs.closeSync(fd);
