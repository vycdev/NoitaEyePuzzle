'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),V=__dirname+'/vendor632/reused611/vendor';
const read=fs.readFileSync,seen=new Set();
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(!x.startsWith(__dirname+'/')||x.includes('/scratch/'))throw Error('outside650 closure '+x);seen.add(x);}return read.call(fs,p,...args);};
const old=V+'/results/marathon31_delayed_commit_20261030',T=require(old+'/source.cjs'),Core=require(old+'/core.cjs'),K=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),N=require(old+'/block_null.cjs'),C=require(old+'/detector.cjs'),M=require('./vendor632/reused611/machines599.cjs'),F=require('./vendor632/reused611/constructions599.cjs');
const D=require(V+'/scripts/marathon8b_detector_20261029.cjs'),R=require(V+'/scripts/related_text_models_20261025.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([650000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function canonical(S){const H=C.detect(S).H;if(!same(H,D.detect(S).canonical))throw Error('detector disagreement');return H;}
function reference(id,core,A,t){const kind=id==='K0'?'K0':id==='LF4_TC6'?'LF4':'QT',tape=kind==='K0'?'K0':'TC6',k=K.key(tape,core,t),d=kind==='QT'?3:0;return {...k,id,kind,tape,d,guard:true,spare:F.ids(83).find(p=>!k.read.includes(p)),output_class_F:k.regionF.map(p=>k.deck[p])};}
function key(id,core,A,t){
 if(id.startsWith('R_')){const [,dose,delay]=id.split('_'),k=F.make('SND',+delay,A,t,83,core.deck.slice());
  const orders=k.tapes.map((ps,a)=>{let x=F.shuffle(ps.slice(0,20),rand('rail-order',t,a,0)),y=F.shuffle(ps.slice(20),rand('rail-order',t,a,1)),out=[],nx=0,ny=0;for(let j=1;j<=41;j++){let isX=Math.round(20*j/41)>Math.round(20*(j-1)/41);out.push(isX?x[nx++]:y[ny++]);}return out;});
  k.tapes=orders.map(ps=>ps.slice(0,+dose));k.actions=k.tapes.map(ps=>{let z=F.ids(83);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return {...k,id,dose:+dose,pair_orders:orders};
 }
 if(id.startsWith('G_')){const dose=+id.split('_')[1],k=reference('K0',core,A,t);k.tapes=k.tapes.map((ps,a)=>{let used=new Set(ps.flat()),free=F.shuffle(F.ids(83).filter(x=>!used.has(x)),rand('guard-extend',t,a)),extra=[];for(let j=0;j+1<free.length;j+=2)extra.push([free[j],free[j+1]]);return ps.concat(extra.slice(0,dose-8));});k.actions=k.tapes.map(ps=>{let z=F.ids(83);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return {...k,id,dose};}
 return reference(id,core,A,t);
}
function base(trial,stage){const b=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage});return {base:b,core:Core.key('RA12',b.key,trial)};}
function packet(q,b,core){const k=key(q.id,core,b.key.read.length,q.trial),enc=b.pt.map(p=>M.codec(k,p)),S=enc.map(x=>x.out);for(let i=0;i<9;i++)if(!same(M.codec(k,S[i],true).out,b.pt[i]))throw Error('roundtrip');if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');return {...q,control:false,key:k,output_class_F:k.output_class_F,pt:b.pt,S,H:canonical(S),source_hash:sha(b.pt),key_hash:sha(k),book:b.book,language:q.trial%9<3?'en':'fi',guards:enc.reduce((s,x)=>s+x.guards,0),selected_guards:enc.reduce((s,x)=>s+x.selected_guards,0)};}
function run(src,dst,deadline){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let last=-1,b,core;for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');if(q.trial!==last){({base:b,core}=base(q.trial,q.stage));last=q.trial;}let p=packet(q,b,core);fs.writeSync(fd,JSON.stringify(p)+'\n');let n=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:n.S,H:canonical(n.S),null_receipt:n.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={key,canonical,packet,base,run,M,F,rand,same};if(require.main===module)run(...process.argv.slice(2));
