'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),original=fs.readFileSync,seen=new Set();
const closure=JSON.parse(original.call(fs,__dirname+'/INPUT_CLOSURE.json')),allow=new Set(closure.files.map(x=>path.resolve(x.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(s.includes('/scratch/')||(!s.startsWith(__dirname+'/')&&!allow.has(s)))throw Error('outside exact closure '+s);seen.add(s);}return original.call(this,p,...args);};
const PREV=require(ROOT+'/results/marathon22_s2_late_returns_20261030/encoders.cjs'),E=require('./encoders.cjs'),T=require('./source.cjs'),BASE=require(ROOT+'/results/marathon18_late_resync_20261029/encoders.cjs'),OLD=require(ROOT+'/results/marathon19_covariant_forgetting_20261029/encoders.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let previous=null,base=null,core=null;
for(let i=0;i<jobs.length;i++){
 const q=jobs[i];if(Date.now()/1000>=+deadline)throw Error('deadline');
 if(previous!==q.trial){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=BASE.key('RA12',base.key,q.trial);previous=q.trial;}
 const k=E.key(q.id,core,q.trial),S=[],trace=[];
 for(const pt of base.pt){const z=E.codec(k,pt);R.eq(E.codec(k,z.out,true).out,pt);S.push(z.out);trace.push({guards:z.guards});
  if(q.stage==='development' && ['TC4','LF4','K0'].includes(q.id)){const before=PREV.codec(PREV.key(q.id,core,q.trial),pt);R.eq(z.out,before.out);R.eq(z.guards,before.guards);}
  if(['LF4','K0'].includes(q.id)){const historical=OLD.engine(OLD.key(q.id,base.key,q.trial)).codec(pt);R.eq(z.out,historical.out);R.eq(z.guards,historical.guards);}
 }
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const z={...q,S,pt:base.pt,key:k,H:D.detect(S).canonical,trace,language:base.language,book:base.book,source_hash:sha(base.pt),base_key_hash:sha(base.key),shared_core_hash:sha(core),key_hash:sha(k),structural_attempts:base.structural_attempts,rejections:base.rejections,edits:base.edits};
 fs.writeSync(fd,JSON.stringify(z)+'\n');if(q.make_null){const n=require('./block_null.cjs').draw(z);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:D.detect(n.S).canonical,language:z.language,book:z.book,source_hash:z.source_hash,null_receipt:n.null_receipt})+'\n');}
 if((i+1)%6===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length,trial:q.trial})+'\n');
}
fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
