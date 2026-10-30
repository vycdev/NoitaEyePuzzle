'use strict';
// Adapter runs the saved 701 factory functions, never its historical controllers.
const fs=require('fs'),path=require('path'),D=path.join(__dirname,'generated','replay2');
const W=require(D+'/reference701.cjs'),M=require(D+'/machines701.cjs'),N=require(D+'/reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs');
const crypto=require('crypto'),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const jobs=JSON.parse(fs.readFileSync(D+'/jobs.json'));const fd=fs.openSync(D+'/regenerated.jsonl','wx');let last=null,b,core,count=0;
for(const q of jobs){
 if(q.trial!==last){({base:b,core}=W.base(q.trial,q.stage));last=q.trial;}
 let p;
 if(q.id==='K0')p=W.packet(q,b,core);
 else {const key=M.key(q.id,83,b.key.read.length,q.trial,core.deck),S=b.pt.map(x=>M.codec(key,x).out);p={...q,control:false,key,output_class_F:key.deck.slice(0,41),pt:b.pt,S,H:W.canonical(S),source_hash:sha(b.pt),key_hash:sha(key),book:b.book,language:q.trial%9<3?'en':'fi',guards:0,selected_guards:0,A:q.A||{}};}
 if(p.source_hash!==q.source_hash)throw Error('source mismatch');fs.writeSync(fd,JSON.stringify(p)+'\n');
 const z=N.draw(p);let v={...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:z.S,H:W.canonical(z.S),null_receipt:z.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0,A:q.A||{}};
 fs.writeSync(fd,JSON.stringify(v)+'\n');count+=2;
}
fs.closeSync(fd);console.log('regenerated',count,'complete objects');
