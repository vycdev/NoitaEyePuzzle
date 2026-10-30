'use strict';
const fs=require('fs'),crypto=require('crypto'),M=require('./machines741.cjs'),W=require('./reference739.cjs'),Old=require('./worker739.cjs'),A=require('./anatomy741.cjs'),N=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs'),R=require('./reused611/vendor/scripts/related_text_models_20261025.cjs'),F=require('./fixture_worker739.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function anatomy(p){if(p.key.kind==='FRAME741')return A.split(p,M.trace(p));return A.split(p);}
function packet(q,b,core,fixture=false){let p;
 if(!M.ARMS.includes(q.id)){p=fixture?F.packet(q):Old.packet(q,b,core);}
 else {let pt=fixture?F.plaintext(q.trial%9<3?27:30,q.trial,q.fixture_case):b.pt,Aa=fixture?(q.trial%9<3?27:30):b.key.read.length,k=M.key(q.id,Aa,q.trial,fixture?null:core.deck);
 if(fixture&&q.identity){k.P=k.P.map(()=>M.I.slice());k.charts=k.charts.map(()=>M.ids(k.A));}
 let S=pt.map(s=>M.codec(k,s).out);for(let i=0;i<9;i++)if(!same(M.codec(k,S[i],true).out,pt[i]))throw Error('roundtrip');
 if(!same(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening tree');
 p={...q,control:false,key:k,pt,S,H:W.canonical(S),source_hash:sha(pt),key_hash:sha(k),book:fixture?{id:'SYNTHETIC_PRIMITIVE'}:b.book,language:q.trial%9<3?'en':'fi',output_class_F:k.deck.slice(0,41),guards:0,selected_guards:0};}
 p.anatomy=anatomy(p);return p;
}
function run(src,dst,deadline=Infinity){let jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx'),last=-1,b,core,done=0,times={source:0,original:0,null:0};for(let q of jobs){if(Date.now()/1000>+deadline)throw Error('deadline');let t=performance.now(),fixture=q.stage.includes('fixture');if(!fixture&&q.trial!==last){({base:b,core}=W.base(q.trial,q.stage));last=q.trial;times.source+=performance.now()-t;}
 t=performance.now();let p=packet(q,b,core,fixture);fs.writeSync(fd,JSON.stringify(p)+'\n');times.original+=performance.now()-t;
 if(q.null){t=performance.now();let z=N.draw(p),an=anatomy({...p,S:z.S});fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,output_class_F:p.output_class_F,S:z.S,H:W.canonical(z.S),null_receipt:z.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language,guards:0,selected_guards:0,anatomy:an})+'\n');times.null+=performance.now()-t;}
 if(++done%128===0)process.stderr.write(JSON.stringify({done,total:jobs.length,utc:new Date().toISOString()})+'\n');}
 fs.closeSync(fd);fs.writeFileSync(dst+'.TIMING.json',JSON.stringify(times,null,2)+'\n');}
module.exports={run,packet,anatomy};if(require.main===module)run(...process.argv.slice(2));
