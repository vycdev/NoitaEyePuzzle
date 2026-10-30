'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),O=require('./original_encoders.cjs'),N=require('./block_null.cjs'),C=require('./detector.cjs'),D=require('./closure/scripts/marathon8b_detector_20261029.cjs'),R=require('./closure/scripts/related_text_models_20261025.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function detect(S){let h=C.detect(S).H;if(!same(h,D.detect(S).canonical))throw Error('detectors disagree');return h;}
function run(jobs,dst){let fd=fs.openSync(dst,'wx');for(const q of jobs){let t=q.trial,base=T.packet({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386,stage:q.stage}),core=Core.key('RA12',base.key,t), hash=E.key('HASH8',base.key.read.length,t);
 for(const w of [0,4,6,8,12,16]){let id=w?'W'+w:'K0',key=w?{...hash,window:w}:K.key('K0',core,t),f=w?E.codec:K.codec,S=base.pt.map(p=>f(key,p).out);
 if(w===8)for(let p of base.pt)if(!same(E.codec(key,p).out,O.codec(hash,p).out))throw Error('w8 fidelity');
 for(let i=0;i<9;i++)if(!same(f(key,S[i],true).out,base.pt[i]))throw Error('inverse');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(x=>R.lcp(s,x))),R.PREFIX))throw Error('prefix');
 let p={id,trial:t,stage:q.stage,control:false,key,pt:base.pt,S,H:detect(S),source_hash:sha(base.pt),key_hash:sha(key),language:base.language,book:base.book};fs.writeSync(fd,JSON.stringify(p)+'\n');
 let n=N.draw(p);fs.writeSync(fd,JSON.stringify({id:id+'_NULL',parent_id:id,trial:t,stage:q.stage,control:true,S:n.S,H:detect(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,language:p.language,book:p.book})+'\n');
 } }fs.closeSync(fd);}
if(require.main===module)run(JSON.parse(fs.readFileSync(process.argv[2])),process.argv[3]);
