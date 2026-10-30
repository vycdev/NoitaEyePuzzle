'use strict';
const fs=require('fs'),crypto=require('crypto'),W=require('./reference701.cjs'),M=require('./machines701.cjs');
const N=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs');
const R=require('./reused611/vendor/scripts/related_text_models_20261025.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function packet(q,b,core){
 if(['K0','R_6_3','K0_INDEPENDENT'].includes(q.id)){
  if(q.id==='K0_INDEPENDENT'){let own=W.base(q.trial+9000000,q.stage);return {...W.packet({...q,id:'K0'},b,own.core),id:q.id};}
  return W.packet(q,b,core);
 }
 const k=M.key(q.id,83,b.key.read.length,q.trial,core.deck);if(k.m!==Number(q.id.split('SUM')[1]))throw Error('clamped m');const S=b.pt.map(s=>M.codec(k,s).out);
 for(let i=0;i<9;i++)if(!same(M.codec(k,S[i],true).out,b.pt[i]))throw Error('roundtrip');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');
 return {...q,control:false,key:k,output_class_F:k.deck.slice(0,41),pt:b.pt,S,H:W.canonical(S),source_hash:sha(b.pt),key_hash:sha(k),book:b.book,language:q.trial%9<3?'en':'fi',guards:0,selected_guards:0,A:q.A||{}};
}
function run(src,dst,deadline){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let prev=-1,b,core,done=0,source_ms=0,original_ms=0,null_ms=0,blocks=0,nulls=0;
 for(const q of jobs){if(Date.now()/1000>Number(deadline))throw Error('deadline');let tick=performance.now();if(q.trial!==prev){({base:b,core}=W.base(q.trial,q.stage));prev=q.trial;source_ms+=performance.now()-tick;blocks++;}
  tick=performance.now();const p=packet(q,b,core);if(q.source_hash&&p.source_hash!==q.source_hash)throw Error('source prepass mismatch');fs.writeSync(fd,JSON.stringify(p)+'\n');original_ms+=performance.now()-tick;
  if(q.null){tick=performance.now();const z=N.draw(p),v={...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:z.S,H:W.canonical(z.S),null_receipt:z.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0,A:q.A||{}};fs.writeSync(fd,JSON.stringify(v)+'\n');null_ms+=performance.now()-tick;nulls++;}
  if(++done%256===0)process.stderr.write(JSON.stringify({done,total:jobs.length,utc:new Date().toISOString()})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.TIMING.json',JSON.stringify({source_seconds:source_ms/1000,original_seconds:original_ms/1000,null_seconds:null_ms/1000,blocks,originals:jobs.length,nulls},null,2)+'\n');
}
module.exports={packet,run};if(require.main===module)run(...process.argv.slice(2));
