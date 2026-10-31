'use strict';
const fs=require('fs'),readline=require('readline'),path=require('path'),P=__dirname,O=path.resolve(P,'../eye_map_source_20261030'),V=O+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030';
const W=require(O+'/worker747.cjs'),TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs'),D=require(V+'/detector.cjs'),Null=require(V+'/block_null.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function run(src,dst,deadline){
 const fd=fs.openSync(dst,'wx');let done=0,checks=0;
 const lines=readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity});
 for await(const line of lines){if(!line)continue;if(Date.now()/1000>=+deadline)throw Error('deadline');const q=JSON.parse(line),b=q.source,A=b.A,t=q.trial,raw=TC.makeKey({m:16,level:3,c:.015673386,trial:t},A),core=Core.key('RA12',raw,t);
 for(const id of q.machines){const k=W.key(id,core,A,t),enc=b.pt.map(w=>W.codec(k,w)),S=enc.map(x=>x.out);if(!same(b.pt,S.map(w=>W.codec(k,w,true).out)))throw Error('roundtrip');checks+=1027;
 const p={trial:t,id:q.cell_prefix+id,machine:id,w:b.w,s:b.s,realized_s:b.realized_s,sites:b.sites,plan_hash:b.plan_hash,placement:b.placement,variant:b.variant,kind:b.kind,stage:q.stage,control:false,pt:b.pt,S,H:D.detect(S).H,key:k,book:b.book,language:b.language,source_hash:b.source_hash,source_diagnostics:b.diagnostics,runs:b.runs,redraws:b.redraws,guards:enc.reduce((a,z)=>a+(z.guards||0),0),selected_guards:enc.reduce((a,z)=>a+(z.selected_guards||0),0)};
 fs.writeSync(fd,JSON.stringify(p)+'\n');
 if(q.null){const n=Null.draw(p);fs.writeSync(fd,JSON.stringify({...p,id:p.id+'_NULL',parent_id:p.id,control:true,S:n.S,H:D.detect(n.S).H,key:undefined,pt:undefined,null_receipt:n.null_receipt,guards:0,selected_guards:0})+'\n');}
 }
 if(++done%32===0)process.stderr.write(JSON.stringify({done})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.TIMING.json',JSON.stringify({source_jobs:done,roundtrip_characters:checks}));
}
module.exports={run};if(require.main===module)run(...process.argv.slice(2)).catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1;});
