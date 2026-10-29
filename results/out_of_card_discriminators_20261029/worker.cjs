'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const HOME='/Users/vycdev/code/NoitaEyePuzzle',OWN=__dirname,seen=new Set(),rawRead=fs.readFileSync;
fs.readFileSync=function(p,...a){if(typeof p==='string'){let s=path.resolve(p);if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json'))throw Error('forbidden '+s);seen.add(s);}return rawRead.call(this,p,...a);};
for(const method of ['writeFileSync','appendFileSync','openSync']){const old=fs[method];fs[method]=function(p,...a){if(method!=='openSync'||String(a[0]).match(/[wa+]/)){if(typeof p==='string'&&!path.resolve(p).startsWith(OWN+path.sep))throw Error('foreign write '+p);}return old.call(this,p,...a);};}
const E=require(HOME+'/results/marathon19_covariant_forgetting_20261029/encoders.cjs'),F=require(HOME+'/results/marathon18_late_resync_20261029/encoders.cjs'),T=require(HOME+'/results/marathon18_late_resync_20261029/source.cjs'),Q=require(HOME+'/scripts/s2_robust_null_20261029.cjs'),W=require(HOME+'/scripts/mixing_dial_confirmation_20261029.cjs'),R=require(HOME+'/scripts/related_text_models_20261025.cjs'),B=require(HOME+'/scripts/repetition_structure_20261029.cjs'),C=require('./counters.cjs');
const original=Q.source;let heavy=false;Q.source=(t,a)=>heavy?W.totalEye(t,.9):original(t,a);
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function io(dest){const files=[...seen].sort().map(p=>{const b=rawRead.call(fs,p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};});fs.writeFileSync(dest,JSON.stringify({files},null,2)+'\n',{flag:'wx'});}
if(process.argv[2]==='inputs'){B.load();io(process.argv[3]);process.exit(0);}
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let trial=null,base=null,source90=null;
for(let i=0;i<jobs.length;i++){
 const q=jobs[i];if(Date.now()/1000>=+deadline)throw Error('deadline');
 if(trial!==q.trial){heavy=false;base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386});heavy=true;source90=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386});heavy=false;trial=q.trial;R.eq(base.key,source90.key);}
 const p=q.id==='TB3-S90'?source90:base,id=q.id==='TB3-S90'?'TB3':q.id;
 const k=['FA16','SR12'].includes(id)?F.key(id,p.key,q.trial):E.key(id,p.key,q.trial),engine=['FA16','SR12'].includes(id)?F.engine(k):E.engine(k),S=[],trace=[];
 for(const text of p.pt){const z=engine.codec(text);R.eq(engine.codec(z.out,true).out,text);S.push(z.out);trace.push({guards:z.guards});}
 if(id==='TB3')R.eq(S,p.S);
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,j)=>S.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const stats=C.count(S,q.which),z={...q,S,pt:p.pt,key:k,trace,statistics:stats,source_hash:sha(p.pt),key_hash:sha(k),language:q.trial%9<3?'en':'fi',book:p.book,source_edits:p.edits,source_events:p.baseline_events,physical_roundtrip_characters:1027};
 fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%12===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
}fs.closeSync(fd);io(dst+'.IO.json');
