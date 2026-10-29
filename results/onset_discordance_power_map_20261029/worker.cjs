'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT='/Users/vycdev/code/NoitaEyePuzzle',seen=new Set(),original=fs.readFileSync;
const access=JSON.parse(original.call(fs,path.join(ROOT,'results/joint_corner_encoder_20261029/ACCESS.json'))),allowed=new Set(access.read_files),gen=path.join(__dirname,'generated')+path.sep;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!allowed.has(s)&&!s.startsWith(gen))throw Error('undeclared input '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require(ROOT+'/results/joint_corner_encoder_20261029/encoders.cjs'),TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs'),T121=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs'),Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require(ROOT+'/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),OPEN=[24,24,24,5,9,5,20,20,20];
const originalSource=Q.source;
function source1(trial){
 const p=originalSource(trial,'A'),pt=p.pt.map(s=>s.slice()),first=p.events[0],events=p.events.map(e=>({...e}));
 const r=R.A.rng(crypto.createHash('sha256').update(JSON.stringify([229000000,'second-copy-opportunity',trial])).digest().readUInt32LE(0));
 let optional=0;
 for(let i=0;i<9;i++)if(r.below(1000000)<600000){
  optional++;const at=OPEN[i]+1+r.below(pt[i].length-OPEN[i]-p.original_motif_length);
  if(![1,2].includes(i)){const e={phrase:0,body:i,at,source:first.source,tokens:first.tokens,copy_pass:2};events.push(e);pt[i].splice(at,e.tokens.length,...e.tokens);}
 }
 R.eq(tree(pt),R.PREFIX);return {...p,pt,events,second_optional_count:optional};
}
function baseline(trial,level,stage){
 if(level==='S1')Q.source=(t,arm)=>{R.assert(t===trial&&arm==='A','source call');return source1(t);};
 try{return T121.packet({id:'TB3',trial,m:16,level:3,c:.015673386,stage});}finally{Q.source=originalSource;}
}
function copying(base){
 const mask=base.pt.map(p=>p.map(()=>false)),last=base.pt.map(p=>p.map(()=>null));
 for(const e of base.baseline_events)for(let k=0;k<e.tokens.length;k++){mask[e.body][e.at+k]=true;last[e.body][e.at+k]=e.tokens[k];}
 const source_union=mask.flat().filter(Boolean).length;
 for(const e of base.edits)for(const i of e.members)for(let k=0;k<e.L;k++)mask[i][e.at+k]=false;
 let tokens=0;for(let i=0;i<9;i++)for(let t=0;t<base.pt[i].length;t++)if(mask[i][t]){R.eq(base.pt[i][t],last[i][t]);tokens++;}
 return {definition:'union of motif-copy destinations whose provenance survives BE3 writes; excludes inherited background/header',total_tokens:1027,copied_tokens:tokens,fraction:tokens/1027,source_union_tokens:source_union,source_union_fraction:source_union/1027,events:base.baseline_events.length,optional_events:base.baseline_events.filter(e=>![1,2].includes(e.body)).length,fixed_events:4,attempted_event_tokens:base.baseline_events.reduce((n,e)=>n+e.tokens.length,0)};
}
function build(base,q){
 let k=E.key(q.mechanism,base.key,q.trial);if(q.control)k=E.shuffled(k,q.trial);
 const S=[],eng=E.engine(k);for(const p of base.pt){const z=eng.codec(p);R.eq(eng.codec(z.out,true).out,p);S.push(z.out);}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 return {...q,S,pt:base.pt,key:k,H:D.detect(S).canonical,values:{...Q.measure(S),...B.measure(S,{open:OPEN},['C6'])},source_hash:sha(base.pt),base_key_hash:sha(base.key),key_hash:sha(k),language:base.language,book:base.book,edits:base.edits,baseline_events:base.baseline_events,copy:copying(base),structural_attempts:base.structural_attempts,effort:eng.effort()};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let prior=null,base=null;
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];let z;
  if(mode==='replay121')z=T121.packet(q);
  else if(mode==='fixture')z=build(q.base,q.job);
  else if(mode==='draw'){const tag=q.trial+q.source_level;if(tag!==prior){base=baseline(q.trial,q.source_level,q.stage);prior=tag;}z=build(base,q);}
  else throw Error('mode');
  fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
}
module.exports={baseline,build,copying,source1};if(require.main===module)main();
