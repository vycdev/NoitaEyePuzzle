'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..');
const T=require('./source.cjs'),Core=require('./core.cjs'),K=require('./k0.cjs'),E=require('./encoders.cjs'),N=require('./block_null.cjs'),M=require('./machines523.cjs'),Rail=require('./rail662.cjs'),F=require('./constructions662.cjs'),Tape=require('./tapes662.cjs'),Batch=require('./batch662.cjs');
const C=require('./detector.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const prototypes=JSON.parse(fs.readFileSync(__dirname+'/PROTOTYPES.json')).prototypes;
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function rng(...tags){return E.prng(crypto.createHash('sha256').update(JSON.stringify([662000000,...tags])).digest().readUInt32LE(0));}
function canonical(S){const H=C.detect(S).H;if(!same(H,D.detect(S).canonical))throw Error('detector disagreement');return H;}
function key(id,A,trial,core,replica){
 if(['DICE24','DP24','HARP83','LOCK18','DUET83'].includes(id)){
  const p=prototypes.find(p=>p.id===id&&p.A===A&&p.replica===replica);if(!p)throw Error('prototype');return {...p,trial,D:E.shuffle(ids(83),rng('output',id,trial))};
 }
 if(id==='K0')return K.key('K0',core,trial);
 if(id==='R_BATCH_SUM')return Batch.key(id,83,A,E.shuffle(ids(83),rng('output',id,trial)));
 if(id==='R_6_3'){
  const k=F.make('SND',3,A,trial,83,core.deck.slice());
  const orders=k.tapes.map((ps,a)=>{let x=F.shuffle(ps.slice(0,20),rng('rail-order',trial,a,0)),y=F.shuffle(ps.slice(20),rng('rail-order',trial,a,1)),out=[],nx=0,ny=0;for(let j=1;j<=41;j++)out.push(Math.round(20*j/41)>Math.round(20*(j-1)/41)?x[nx++]:y[ny++]);return out;});
  k.tapes=orders.map(ps=>ps.slice(0,6));k.actions=k.tapes.map(ps=>{let z=ids(83);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return {...k,id,dose:6,pair_orders:orders};
 }
 const kind=id==='LF4-TC6'?'LF4':'QT',k=Tape.key('TC6',core,trial);
 return {...k,id,kind,tape:'TC6',d:kind==='QT'?3:0,guard:true,spare:ids(83).find(p=>!k.read.includes(p))};
}
function codec(k,s,decode=false){return k.voices?M.codec(k,s,decode):k.id==='R_BATCH_SUM'?Batch.codec(k,s,decode):k.id==='K0'?K.codec(k,s,decode):Rail.codec(k,s,decode);}
function base(q){const b=T.packet({id:'TB3',trial:q.trial,source_trial:q.source_trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});return {b,core:Core.key('RA12',b.key,q.trial)};}
function packet(q,b,core,detect=true){
 const k=key(q.id,b.key.read.length,q.trial,core,q.replica),S=b.pt.map(pt=>codec(k,pt).out);
 for(let i=0;i<9;i++)if(!same(codec(k,S[i],true).out,b.pt[i]))throw Error('roundtrip');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');
 if(!S.every(s=>s.every((a,t)=>!t||a!==s[t-1])))throw Error('double');
 return {...q,key:k,S,H:detect?canonical(S):[],pt:b.pt,source_hash:sha(b.pt),key_hash:sha(k),book:b.book,language:q.trial%9<3?'en':'fi'};
}
function run(jobsfile,dest,mode,deadline){const jobs=JSON.parse(fs.readFileSync(jobsfile)),fd=fs.openSync(dest,'wx');let last=-1,b,core;
 for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');if(q.trial!==last){({b,core}=base(q));last=q.trial;}
  const p=packet(q,b,core,mode!=='reference');fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(mode!=='reference'&&q.id==='DP24'){
   try{const n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:'DP24_NULL',parent_id:'DP24',control:true,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language})+'\n');}
   catch(e){if(e.message!=='block-null rejection cap')throw e;fs.writeSync(fd,JSON.stringify({...q,id:'DP24_NULL',FAIL:true,reason:e.message,null_receipt:e.receipt,source_hash:p.source_hash,book:p.book,language:p.language})+'\n');}
  }
  if(q.id==='K0')process.stderr.write(JSON.stringify({stage:q.stage,trial:q.trial,done:true})+'\n');
 }fs.closeSync(fd);
}
module.exports={key,codec,base,packet,canonical,run};if(require.main===module)run(...process.argv.slice(2));
