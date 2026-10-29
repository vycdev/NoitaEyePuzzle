'use strict';
// Step320 uses the published312 packet path. All foreign IO is read-only.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),OWN=__dirname,HOME='/Users/vycdev/code/NoitaEyePuzzle',raw=fs.readFileSync;
const access=JSON.parse(raw(OWN+'/ACCESS.json')),allow=new Set(access.read_only_factory_and_corpus_allowlist),seen=new Set();
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(OWN+'/')&&!allow.has(s))throw Error('undeclared read '+s);seen.add(s);}return raw.call(this,p,...args);};
for(const name of ['writeFileSync','appendFileSync','openSync']){const orig=fs[name];fs[name]=function(p,...args){if(name!=='openSync'||/[wa+]/.test(String(args[0]))){if(typeof p==='string'&&!path.resolve(p).startsWith(OWN+'/'))throw Error('foreign write '+p);}return orig.call(this,p,...args);};}
const E=require(HOME+'/results/marathon19_covariant_forgetting_20261029/encoders.cjs'),F=require(HOME+'/results/marathon18_late_resync_20261029/encoders.cjs'),L=require(HOME+'/results/lf_family_joint_card_20261029/encoders.cjs'),T=require(HOME+'/results/marathon18_late_resync_20261029/source.cjs'),Q=require(HOME+'/scripts/s2_robust_null_20261029.cjs'),W=require(HOME+'/scripts/mixing_dial_confirmation_20261029.cjs'),R=require(HOME+'/scripts/related_text_models_20261025.cjs'),B=require(HOME+'/scripts/repetition_structure_20261029.cjs');
const original=Q.source;let heavy=false;Q.source=(t,a)=>heavy?W.totalEye(t,.9):original(t,a);
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function io(dest){fs.writeFileSync(dest,JSON.stringify({files:[...seen].sort().map(p=>{const b=raw(p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};})},null,2)+'\n',{flag:'wx'});}
if(process.argv[2]==='inputs'){B.load();io(process.argv[3]);process.exit(0);}
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let trial=null,base,source90;
for(let i=0;i<jobs.length;i++){
 const q=jobs[i];if(Date.now()/1000>=+deadline)throw Error('deadline');
 const actual=q.id==='K0-independent'?q.trial+9000000:q.trial;
 if(trial!==actual){heavy=false;base=T.packet({id:'TB3',trial:actual,source_trial:actual,key_trial:actual,m:16,level:3,c:.015673386});heavy=true;source90=T.packet({id:'TB3',trial:actual,source_trial:actual,key_trial:actual,m:16,level:3,c:.015673386});heavy=false;trial=actual;R.eq(base.key,source90.key);}
 let p=q.id==='TB3-S90'?source90:base;const id=q.id==='TB3-S90'?'TB3':q.id==='K0-independent'?'K0':q.id;
 let keyBase=p.key,keyTrial=actual;
 if(q.factor){const paired=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386});if(q.factor==='same_source')p={...p,pt:paired.pt,book:paired.book};else if(q.factor==='same_key'){keyBase=paired.key;keyTrial=q.trial;}else throw Error('factor');}
 const factory=id==='LF3'?L:['FA16','SR12'].includes(id)?F:E,k=factory.key(id,keyBase,keyTrial),engine=factory.engine(k),S=[],trace=[];
 for(const text of p.pt){const z=engine.codec(text);R.eq(engine.codec(z.out,true).out,text);S.push(z.out);trace.push({guards:z.guards});}
 if(id==='TB3')R.eq(S,p.S);
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,j)=>S.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const H=require(HOME+'/scripts/marathon8b_detector_20261029.cjs').detect(S).canonical;
 fs.writeSync(fd,JSON.stringify({...q,S,H,pt:p.pt,key:k,trace,source_hash:sha(p.pt),key_hash:sha(k),language:actual%9<3?'en':'fi',book:p.book})+'\n');
 if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
}fs.closeSync(fd);io(dst+'.IO.json');
