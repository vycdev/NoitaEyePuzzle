'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
const closure=JSON.parse(original.call(fs,ROOT+'/results/marathon20_mergeable_decks_20261029/INPUT_CLOSURE.json'));
const allowed=new Set(closure.files.map(x=>path.resolve(x.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/')||s.includes('reader_window_bursts_20261029')||(!s.startsWith(__dirname+'/')&&!allowed.has(s)))throw Error('outside exact input allowlist '+s);
 seen.add(s);
}return original.call(this,p,...args);};
const E=require('./encoders.cjs'),T=require('./source.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let previous=null,base=null;
for(let i=0;i<jobs.length;i++){
 if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];
 if(previous!==q.trial){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});previous=q.trial;}
 const k=E.key(q.id,base.key,q.trial),eng=E.engine(k),S=[],trace=[];
 if(!['LF4','K0'].includes(k.id)){k.guard_universally_inactive=false;k.guard_policy='ephemeral previous-face exclusion; shared S may require guard';}
 for(const pt of base.pt){const z=eng.codec(pt);R.eq(eng.codec(z.out,true).out,pt);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const z={...q,S,pt:base.pt,key:k,H:D.detect(S).canonical,trace,language:base.language,book:base.book,source_hash:sha(base.pt),base_key_hash:sha(base.key),key_hash:sha(k),edits:base.edits,structural_attempts:base.structural_attempts};
 fs.writeSync(fd,JSON.stringify(z)+'\n');
 if(q.make_null){const n=require('./block_null.cjs').draw(z);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:D.detect(n.S).canonical,language:z.language,book:z.book,source_hash:z.source_hash,null_receipt:n.null_receipt})+'\n');}
 process.stderr.write(JSON.stringify({done:i+1,total:jobs.length,id:q.id,trial:q.trial})+'\n');
}
fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
