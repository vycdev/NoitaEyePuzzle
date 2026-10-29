'use strict';
// Owned I/O adapter; calls only the sealed pure generation functions.
const fs=require('fs'), crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle/results/marathon18_late_resync_20261029';
const T=require(root+'/source.cjs'), E=require(root+'/encoders.cjs');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])); const fd=fs.openSync(process.argv[3],'wx');
for(const trial of jobs){const base=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'step285'});
 for(const id of ['TB3','RP16','FA16','SR12']){const key=E.key(id,base.key,trial), engine=E.engine(key), S=[],trace=[];
 for(const p of base.pt){let x=engine.codec(p); if(JSON.stringify(engine.codec(x.out,true).out)!==JSON.stringify(p))throw Error('roundtrip'); S.push(x.out);trace.push({guards:x.guards});}
 fs.writeSync(fd,JSON.stringify({id,trial,language:base.language,book:base.book,pt:base.pt,S,key,trace,source_hash:hash(base.pt),base_key_hash:hash(base.key)})+'\n');}}
fs.closeSync(fd);
