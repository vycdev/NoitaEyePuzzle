'use strict';
const fs=require('fs'),crypto=require('crypto'),P=__dirname,V=P+'/generated/closure/vendor',O=V+'/results/marathon31_delayed_commit_20261030';
const W=require('./machine740.cjs'),TC=require(O+'/tc109.cjs'),Core=require(O+'/core.cjs'),D=require(O+'/detector.cjs'),Null=require(O+'/block_null.cjs'),F=require(P+'/generated/closure/constructions599.cjs'),M=require(P+'/generated/closure/machines599.cjs'),UP=require('./machines701.cjs'),Frame=require('./machines739.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
// This R80 constructor is the verbatim632 key branch and RNG, with F supplied
// from the authenticated745 closure; the step-specific path guard is omitted.
function rand(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([632000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function r80(core,A,t){const id='R_8_0',dose=8,delay=0,k=F.make('SND',delay,A,t,83,core.deck.slice());
 const orders=k.tapes.map((ps,a)=>{let x=F.shuffle(ps.slice(0,20),rand('rail-order',t,a,0)),y=F.shuffle(ps.slice(20),rand('rail-order',t,a,1)),out=[],nx=0,ny=0;for(let j=1;j<=41;j++){let isX=Math.round(20*j/41)>Math.round(20*(j-1)/41);out.push(isX?x[nx++]:y[ny++]);}return out;});
 k.tapes=orders.map(ps=>ps.slice(0,dose));k.actions=k.tapes.map(ps=>{let z=F.ids(83);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return {...k,id,dose,pair_orders:orders};}
function key(id,core,A,t){if(id==='R_8_0')return r80(core,A,t);if(id==='UP_SUM3')return UP.key(id,83,A,t,core.deck);if(id==='FRAME_PRODUCT_c32')return Frame.key(id,A,t,core.deck);return W.key(id,core,A,t);}
function codec(k,w,decode=false){if(k.kind==='CONTENT_BATCH')return UP.codec(k,w,decode);if(k.kind==='CAGE')return Frame.codec(k,w,decode);return W.codec(k,w,decode);}
function run(src,dst,deadline){
 const fd=fs.openSync(dst,'wx'),lines=fs.readFileSync(src,'utf8').trim().split('\n');let done=0,checks=0;
 for(const line of lines){if(Date.now()/1000>=+deadline)throw Error('deadline');const q=JSON.parse(line),b=q.source,A=b.A,t=q.trial,raw=TC.makeKey({m:16,level:3,c:.015673386,trial:t},A),core=Core.key('RA12',raw,t);
  for(const id of q.machines){const k=key(id,core,A,t),enc=b.pt.map(w=>codec(k,w)),S=enc.map(x=>x.out);if(!same(b.pt,S.map(w=>codec(k,w,true).out)))throw Error('roundtrip');checks+=1027;
   const p={trial:t,id:q.cell_prefix+id,machine:id,s:b.s,realized_s:b.realized_s,placement:b.placement,variant:b.variant,kind:b.kind,stage:q.stage,control:false,pt:b.pt,S,H:D.detect(S).H,key:k,book:b.book,language:b.language,source_hash:b.source_hash,source_diagnostics:b.diagnostics,runs:b.runs,redraws:b.redraws,guards:enc.reduce((a,z)=>a+(z.guards||0),0),selected_guards:enc.reduce((a,z)=>a+(z.selected_guards||0),0)};
   fs.writeSync(fd,JSON.stringify(p)+'\n');
   if(q.null){const n=Null.draw(p);fs.writeSync(fd,JSON.stringify({...p,id:p.id+'_NULL',parent_id:p.id,control:true,S:n.S,H:D.detect(n.S).H,key:undefined,pt:undefined,null_receipt:n.null_receipt,guards:0,selected_guards:0})+'\n');}
  }
  if(++done%32===0)process.stderr.write(JSON.stringify({done,total:lines.length})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.TIMING.json',JSON.stringify({source_jobs:done,roundtrip_characters:checks}));
}
module.exports={key,codec,r80};if(require.main===module)run(...process.argv.slice(2));
