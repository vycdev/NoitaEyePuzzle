'use strict';
// Synthetic worker: exact523 sources/codecs. Outer allowlist applies to all imports.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),read=fs.readFileSync,seen=new Set();
const inputs=JSON.parse(read.call(fs,__dirname+'/INPUTS.json')),allow=new Set(inputs.files.map(q=>path.resolve(ROOT,q.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(x.includes('/scratch/')||(!x.startsWith(__dirname+'/')&&!allow.has(x)))throw Error('outside546 input closure '+x);seen.add(x);}return read.call(fs,p,...args);};
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),M=require('./machines523.cjs'),C=require('./detector.cjs'),F=require('./graph546.cjs');
const Original=require(ROOT+'/scripts/isomorph_selection_matched_20261028.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const prototypes=JSON.parse(fs.readFileSync(ROOT+'/results/marathon30_nondeck_machines_20261030/PROTOTYPES.json')).prototypes.concat(JSON.parse(fs.readFileSync(__dirname+'/FAMILY.json')).prototypes);
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function key(id,A,trial){const p=prototypes.find(p=>p.id===id&&p.A===A);if(!p)throw Error(id);
 const seed=crypto.createHash('sha256').update(JSON.stringify([523000000,'key',id,trial])).digest().readUInt32LE(0);
 return {...p,trial,D:E.shuffle(F.ids(83),E.prng(seed)),D_seed:seed};}
function packet(q,base,core){
 const k=q.id==='K0'?K.key('K0',core,q.trial):key(q.id,base.key.read.length,q.trial),fn=q.id==='K0'?K.codec:M.codec,S=base.pt.map(pt=>fn(k,pt).out);
 for(let i=0;i<9;i++)if(!F.same(fn(k,S[i],true).out,base.pt[i]))throw Error('roundtrip');
 if(!F.same(S.map(s=>s.length),R.LENGTHS)||!F.same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('geometry');
 if(S.some(s=>s.some((x,i)=>i&&x===s[i-1])))throw Error('double');
 if(q.id==='K0')for(const p of base.pt)if(K.codec(k,p).guards)throw Error('noncovariant guard');
 const H=C.detect(S).H;if(!F.same(H,Original.detect(S).canonical))throw Error('independent detector mismatch');
 const a=F.anatomy(k,base.pt,S,H),{details,...stats}=a;
 const p={...q,key:k,S,H,pt:base.pt,source_hash:sha(base.pt),key_hash:sha(k),packet_hash:sha(S),book:base.book,language:q.trial%9<3?'en':'fi',details};
 return {packet:p,score:{...q,language:p.language,book:p.book,source_hash:p.source_hash,key_hash:p.key_hash,packet_hash:p.packet_hash,...stats}};
}
function run(src,dst,deadline){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx'),scores=fs.openSync(dst+'.scores.jsonl','wx');let last=-1,base,core;
 for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==last){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',base.key,q.trial);last=q.trial;}
  const p=packet(q,base,core);fs.writeSync(fd,JSON.stringify(p.packet)+'\n');fs.writeSync(scores,JSON.stringify(p.score)+'\n');
  process.stderr.write(JSON.stringify({stage:q.stage,trial:q.trial,id:q.id,a:p.score.a,b:p.score.b,c:p.score.c})+'\n');
 }fs.closeSync(fd);fs.closeSync(scores);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={key,packet};if(require.main===module){
 if(process.argv[2]==='preflight'){
  // Load public books and record all code actually loaded, without any packet.
  require(ROOT+'/scripts/repetition_structure_20261029.cjs').load();
  const files=[...new Set([...seen,...Object.keys(require.cache)])].sort().map(p=>{const b=read.call(fs,p);return {path:path.relative(ROOT,p),bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};});
  fs.writeFileSync(process.argv[3],JSON.stringify({files},null,2)+'\n',{flag:'wx'});
 }else run(...process.argv.slice(2));
}
