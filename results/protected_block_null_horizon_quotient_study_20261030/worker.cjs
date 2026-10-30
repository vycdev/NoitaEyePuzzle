'use strict';
// Exact pinned factory closure. Own runner changes only null proposal horizon.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),vm=require('vm');
const ROOT=path.resolve(__dirname,'../..'),rawRead=fs.readFileSync;
const pins=JSON.parse(rawRead(__dirname+'/SOURCE_PINS.json'));
const closure=JSON.parse(rawRead(__dirname+'/INPUT_CLOSURE.json'));
const all=[...Object.values(pins.pins),...pins.static_import_closure];
for(const q of all){const b=rawRead(q.path);if(b.length!==q.bytes||crypto.createHash('sha256').update(b).digest('hex')!==q.sha256)throw Error('pin '+q.path);}
const allow=new Set(all.map(q=>q.path));
const books=closure.files.filter(q=>q.path.endsWith('.txt')).map(q=>'/Users/vycdev/code/NoitaEyePuzzle/'+q.path);books.forEach(p=>allow.add(p));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(__dirname+'/')&&!allow.has(s))throw Error('outside closure '+s);if(s.includes('/scratch/'))throw Error('scratch forbidden');}return rawRead.call(this,p,...args);};
process.env.NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle';process.env.EDIT_NAMESPACE='271000000';
const T=require('./source.cjs'),Core=require('./core.cjs'),E=require('./encoders.cjs');
const Detector=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
function original(trial){
 const base=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'step506'});
 const core=Core.key('RA12',base.key,trial),key=E.key('K0',core,trial),zs=base.pt.map(s=>E.codec(key,s)),S=zs.map(z=>z.out);
 return {schema:'original506/v1',trial,id:'K0',language:base.language,book:base.book,S,H:Detector.detect(S).canonical,pt:base.pt,key,trace:zs.map(z=>({guards:z.guards})),source_hash:crypto.createHash('sha256').update(JSON.stringify(base.pt)).digest('hex')};
}
function draw(packet,horizon,cap=100000){
 const trace={calls:[],endpoint:null};
 let src=rawRead(__dirname+'/block_null_pinned.cjs','utf8');
 if((src.match(/j<2048/g)||[]).length!==1||(src.match(/proposals:2048/g)||[]).length!==1)throw Error('template');
 src=src.replace('j<2048','j<'+horizon).replace('proposals:2048','proposals:'+horizon);
 if(cap!==100000)src=src.replace('attempt<=100000','attempt<='+cap);
 src=src.replace('const T=bases(P),attempts=[];',"trace.endpoint={P:P.slice(),accepted,fill_start_call:trace.calls.length};const T=bases(P),attempts=[];");
 const mod={exports:{}},context={module:mod,trace,require(name){if(name!=='./encoders.cjs')throw Error(name);return {rng(...tags){const r=E.rng(...tags);return {below(n){const v=r.below(n);trace.calls.push([n,v]);return v;}};}};}};
 vm.runInNewContext(src,context,{filename:'pinned393-horizon-'+horizon});
 try{const n=mod.exports.draw(packet);return {schema:'null506/v1',trial:packet.trial,id:packet.id,language:packet.language,horizon,status:'OK',S:n.S,H:Detector.detect(n.S).canonical,null_receipt:n.null_receipt,trace,cap};}
 catch(e){if(e.message!=='block-null rejection cap')throw e;return {schema:'null506/v1',trial:packet.trial,id:packet.id,language:packet.language,horizon,status:'CAP',trace,cap};}
}
if(require.main===module){
 const [jobsPath,dest]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobsPath));const fd=fs.openSync(dest,'wx');
 for(const j of jobs){if(Date.now()/1000>j.deadline)throw Error('deadline');const p=original(j.trial);const nulls=[2048,8192].map(h=>draw(p,h));fs.writeSync(fd,JSON.stringify({schema:'group506/v1',original:p,nulls})+'\n');}
 fs.closeSync(fd);
}
module.exports={original,draw};
