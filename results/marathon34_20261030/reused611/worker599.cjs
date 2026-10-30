'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),V=__dirname+'/vendor';
const read=fs.readFileSync,seen=new Set();
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(!x.startsWith(__dirname+'/')||x.includes('/scratch/'))throw Error('outside611 closure '+x);seen.add(x);}return read.call(fs,p,...args);};
const old=V+'/results/marathon31_delayed_commit_20261030',T=require(old+'/source.cjs'),Core=require(old+'/core.cjs'),K=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),N=require(old+'/block_null.cjs'),C=require(old+'/detector.cjs'),M=require('./machines599.cjs'),F=require('./constructions599.cjs');
const D=require(V+'/scripts/marathon8b_detector_20261029.cjs'),R=require(V+'/scripts/related_text_models_20261025.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function canonical(S){const H=C.detect(S).H;if(!same(H,D.detect(S).canonical))throw Error('detector disagreement');return H;}
function key(id,core,A,t){
 if(/^(SND|BRIDGE|WEAVE|LIFT)_/.test(id)){const [family,delay]=id.split('_');return {...F.make(family,+delay,A,t,83,core.deck.slice()),id};}
 const kind=id==='K0'?'K0':id==='LF4_TC6'?'LF4':'QT',tape=kind==='K0'?'K0':'TC6',k=K.key(tape,core,t),d=kind==='QT'?3:0;
 return {...k,id,kind,tape,d,guard:id!=='QT_TC6_3_NG',spare:F.ids(83).find(p=>!k.read.includes(p)),output_class_F:k.regionF.map(p=>k.deck[p])};
}
function packet(q,base,core){const k=key(q.id,core,base.key.read.length,q.trial),enc=base.pt.map(p=>M.codec(k,p)),S=enc.map(x=>x.out);
 for(let i=0;i<9;i++)if(!same(M.codec(k,S[i],true).out,base.pt[i]))throw Error('roundtrip');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');
 return {...q,control:false,key:k,output_class_F:k.output_class_F,pt:base.pt,S,H:canonical(S),source_hash:sha(base.pt),key_hash:sha(k),book:base.book,language:q.trial%9<3?'en':'fi',guards:enc.reduce((s,x)=>s+x.guards,0),selected_guards:enc.reduce((s,x)=>s+x.selected_guards,0)};
}
function run(src,dst,deadline,withNull=true){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=-1,base,core;
 for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==last){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});core=Core.key('RA12',base.key,q.trial);last=q.trial;}
  const p=packet(q,base,core);fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(withNull && q.id!=='QT_TC6_3_NG'){const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={key,canonical,packet,run};if(require.main===module)run(...process.argv.slice(2));
