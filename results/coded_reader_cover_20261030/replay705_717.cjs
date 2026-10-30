'use strict';
// Read jobs before loading705's restrictive immutable read guard.
const fs=require('fs'),path=require('path');
const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src));
const C=require(path.resolve(__dirname,'../coded_input_deck_20261030/coded705.cjs'));
const fd=fs.openSync(dst,'wx');let last=-1,b,core;
for(const q of jobs){if(q.trial<705000000||q.trial>=706000000)throw Error('outside frozen namespace');if(q.trial!==last){({base:b,core}=C.B.base(q.trial,q.stage));last=q.trial;}const p=C.packet(q.id,q.trial,q.stage,b,core,q.unscaled);fs.writeSync(fd,JSON.stringify(p)+'\n');if(p.legal===false||!q.null)continue;const n=C.Null.draw(p);fs.writeSync(fd,JSON.stringify({id:q.id+'_NULL',parent_id:q.id,trial:q.trial,stage:q.stage,control:true,S:n.S,H:C.B.canonical(n.S),null_receipt:n.null_receipt,output_class_F:p.output_class_F,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}
fs.closeSync(fd);
