'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),original=fs.readFileSync,seen=new Set();
const closure=JSON.parse(original.call(fs,__dirname+'/INPUT_CLOSURE.json')),allow=new Set(closure.files.map(x=>path.resolve(x.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(s.includes('/scratch/')||s.includes('burst_reader_calibration_20261029')||(!s.startsWith(__dirname+'/')&&!allow.has(s)))throw Error('outside exact allowlist '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('./encoders.cjs'),T=require('./source.cjs'),L=require('./source_laws.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let prev=null,base=null,srcPrev=null,source=null;
for(let i=0;i<jobs.length;i++){
 const q=jobs[i];if(Date.now()/1000>=+deadline)throw Error('deadline');
 if(prev!==q.trial){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});prev=q.trial;srcPrev=null;}
 const [law,reader]=q.id.split('_');if(srcPrev!==law){source=L.make(law,base,q.trial);srcPrev=law;}
 const k=E.key(reader,base.key,q.trial),eng=E.engine(k),S=[],trace=[];
 for(const pt of source.pt){const z=eng.codec(pt);R.eq(eng.codec(z.out,true).out,pt);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const z={...q,...source,reader,S,key:k,H:D.detect(S).canonical,trace,language:base.language,book:base.book,source_hash:sha(source.pt),base_key_hash:sha(base.key),key_hash:sha(k)};
 fs.writeSync(fd,JSON.stringify(z)+'\n');if(q.make_null){const n=require('./block_null.cjs').draw(z);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:D.detect(n.S).canonical,language:z.language,book:z.book,source_hash:z.source_hash,null_receipt:n.null_receipt})+'\n');}
 process.stderr.write(JSON.stringify({done:i+1,total:jobs.length,id:q.id,trial:q.trial})+'\n');
}fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
