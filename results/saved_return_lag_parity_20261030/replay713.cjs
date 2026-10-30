'use strict';
// The historical worker's read guard only permits its own closure. Read the
// owned allocation before loading it; write output via inherited stdout.
const fs=require('fs');const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const root='/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030';
const W=require(root+'/worker621.cjs');const N=require(root+'/reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs');
let trial=null,b,core;
for(const q of jobs){if(q.trial!==trial){({base:b,core}=W.base(q.trial,q.stage));trial=q.trial;}let p=W.packet(q,b,core);process.stdout.write(JSON.stringify(p)+'\n');if(q.null!==false){let n=N.draw(p);process.stdout.write(JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:n.S,H:W.canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}}
