'use strict';
const fs=require('fs'),path=require('path');
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const root=path.resolve(__dirname,'../..'),old=root+'/results/action_strength_dose_v2_20261030';
const W=require('./worker649.cjs');
const N=require(old+'/reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs');
const fd=fs.openSync(process.argv[3],'wx');let trial=null,b,core;
for(const q of jobs){if(trial!==q.trial){({base:b,core}=W.base(q.trial,q.stage));trial=q.trial;}const p=W.packet(q,b,core);fs.writeSync(fd,JSON.stringify(p)+'\n');const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:n.S,H:W.canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}
fs.closeSync(fd);
