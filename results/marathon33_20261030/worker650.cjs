'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const D=__dirname,ROOT=path.resolve(D,'../..');
process.env.EDIT_NAMESPACE='650000000';process.env.NOITA_DATA_ROOT=D+'/generated/public';
const old=D+'/vendor632/reused611/vendor/results/marathon31_delayed_commit_20261030';
const M=require('./machines650.cjs'),W=require('./reference650.cjs'),Null=require(old+'/block_null.cjs');
const Det=require(old+'/detector.cjs'),Other=require('./vendor632/reused611/vendor/scripts/marathon8b_detector_20261029.cjs');
const RefSecond=require('./second650.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function canonical(S){const a=Det.detect(S).H,b=Other.detect(S).canonical;if(!same(a,b))throw Error('detector mismatch');return a;}
function physical(q,b,core){
 if(['K0','QT_TC6_3','R_6_3'].includes(q.id))return W.packet(q,b,core);
 const k=M.key(q.id,83,b.key.read.length,core.deck),S=b.pt.map(p=>M.codec(k,p).out);
 for(let i=0;i<9;i++)if(!same(M.codec(k,S[i],true).out,b.pt[i])||!same(RefSecond.codec(k,b.pt[i]),S[i])||!same(RefSecond.codec(k,S[i],true),b.pt[i]))throw Error('physical mismatch');
 return {...q,key:k,pt:b.pt,S,H:canonical(S),control:false,book:b.book,language:q.trial%9<3?'en':'fi',guards:0,selected_guards:0,output_class_F:M.ids(41).map(i=>k.L[2*i])};
}
function run(jobs,out,deadline){
 const list=JSON.parse(fs.readFileSync(jobs)),fd=fs.openSync(out,'wx');let t=-1,b,core;
 for(const q of list){
  if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==t){({base:b,core}=W.base(q.trial,q.stage));t=q.trial;}
  const p=physical(q,b,core);p.H=canonical(p.S);fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(q.nulls!==false){const n=Null.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,book:p.book,language:p.language,guards:0,selected_guards:0,output_class_F:p.output_class_F})+'\n');}
 }
 fs.closeSync(fd);
}
if(require.main===module)run(...process.argv.slice(2));
module.exports={physical,canonical,run};
