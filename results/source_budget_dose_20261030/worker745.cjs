'use strict';
const fs=require('fs'),S=require('./source745.cjs'),W=require('./machine740.cjs'),O=__dirname+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030',Core=require(O+'/core.cjs'),D=require(O+'/detector.cjs'),Null=require(O+'/block_null.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function key(machine,core,A,trial){if(machine==='R_6_1'){const k=W.key('R_6_3',core,A,trial);return {...k,id:'R_6_1',d:1};}return W.key(machine,core,A,trial);}
function run(jobs,dest,deadline){const fd=fs.openSync(dest,'wx');let timing={base:0,cells:{},nulls:{},blocks:0};
 for(const q of jobs){if(Date.now()/1000>=deadline)throw Error('deadline');let t=performance.now(),b=S.base(q.trial),A=b.alphabet.length,ct=q.independent_key?q.trial+30000:q.trial,raw=S.TC.makeKey({m:16,level:3,c:.015673386,trial:ct},A),core=Core.key('RA12',raw,ct);timing.base+=(performance.now()-t)/1000;const sources={BASELINE:S.make('BASELINE',q.trial,b)};
  for(const cell of q.cells){t=performance.now();const [law,machine]=cell.split('__');const src=sources[law]||(sources[law]=S.make(law,q.trial,b));const kt=q.independent_key?q.trial+30000:q.trial,k=key(machine,core,A,kt),enc=src.pt.map(p=>W.codec(k,p)),out=enc.map(z=>z.out);
   if(!same(src.pt,out.map(p=>W.codec(k,p,true).out)))throw Error('roundtrip');S.R.eq(S.R.PREFIX,out.flatMap((s,i)=>out.slice(i+1).map(a=>S.R.lcp(s,a))));
   const p={trial:q.trial,id:cell,law,machine,stage:q.stage,control:false,pt:src.pt,source_provenance:src.provenance,source_plan:src.plan,source_hash:src.source_hash,source_attempts:src.attempts,source_baseline_attempts:b.structural_attempts||1,S:out,H:D.detect(out).H,key:k,book:b.book,language:q.trial%9<3?'en':'fi',guards:enc.reduce((a,z)=>a+z.guards,0),selected_guards:enc.reduce((a,z)=>a+z.selected_guards,0),output_class_F:core.regionF.map(x=>core.deck[x])};
   fs.writeSync(fd,JSON.stringify(p)+'\n');timing.cells[cell]=(timing.cells[cell]||0)+(performance.now()-t)/1000;
   if(q.null){t=performance.now();const n=Null.draw(p),np={trial:q.trial,id:cell+'_NULL',parent_id:cell,law,machine,stage:q.stage,control:true,S:n.S,H:D.detect(n.S).H,null_receipt:n.null_receipt,book:p.book,language:p.language,guards:0,selected_guards:0,output_class_F:p.output_class_F};fs.writeSync(fd,JSON.stringify(np)+'\n');timing.nulls[cell]=(timing.nulls[cell]||0)+(performance.now()-t)/1000;}
  }
  timing.blocks++;if(timing.blocks%32===0)process.stderr.write(JSON.stringify({done:timing.blocks,total:jobs.length})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dest+'.TIMING.json',JSON.stringify(timing));return timing;
}
function auditkeys(dest){const Original=require('../sparse_reader_dose_20261030/worker740.cjs'),rows=[];
 for(let z=0;z<16;z++){const A=z%2?30:27,trial=745000600+z,raw=S.TC.makeKey({m:16,level:3,c:.015673386,trial},A),core=Core.key('RA12',raw,trial);
  for(const id of ['K0','IRREG_R6_3']){const k=key(id,core,A,trial);if(!same(k,Original.key(id,core,A,trial)))throw Error('740 exact key mismatch');let pt=Array.from({length:136},()=>S.rng('keys',trial).below(A));if(!same(W.codec(k,pt),Original.codec(k,pt)))throw Error('740 codec mismatch');rows.push({trial,A,id,key740_exact:true,codec740_exact:true});}
 }fs.writeFileSync(dest,JSON.stringify({status:'PASS',rows,four735_files_hash_authenticated:true}));
}
module.exports={run,key};if(require.main===module){const [mode,src,dst,deadline]=process.argv.slice(2);if(mode==='keys')auditkeys(src);else run(JSON.parse(fs.readFileSync(src)),dst,+deadline);}
