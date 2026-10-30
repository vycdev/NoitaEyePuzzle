'use strict';
// Shared authenticated factories/discovery; this driver factors source and key draws.
const fs=require('fs'),crypto=require('crypto');
const W=require('./worker621.cjs'),V=__dirname+'/reused611/vendor';
const T=require(V+'/results/marathon31_delayed_commit_20261030/source.cjs');
const TC=require(V+'/results/marathon31_delayed_commit_20261030/tc109.cjs');
const Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs');
const Books=require(V+'/scripts/repetition_structure_20261029.cjs');
const R=require(V+'/scripts/related_text_models_20261025.cjs');
const folder=process.argv[2],plan=JSON.parse(fs.readFileSync(folder+'/PLAN.json'));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const write=(name,x)=>fs.writeFileSync(folder+'/'+name,JSON.stringify(x)+'\n',{flag:'wx'});
const scientific=k=>Object.fromEntries(plan.scientific_fields.map(f=>[f,k[f]]));
const sources=[],keys=[],failures=[];
for(const [language,p]of Object.entries(plan.specs)){
 for(const q of p.sources){
  try{
   const source=T.editedSource({id:'TB3',trial:q.seed,source_trial:q.seed});
   if(source.book.id!==Books.load()[q.book_index].book||source.alphabet!==p.alphabet)throw Error('source domain/book');
   if(!W.same(source.pt.map(x=>x.length),R.LENGTHS))throw Error('length');
   if(!W.same(source.pt.flatMap((s,i)=>source.pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening');
   sources.push({q,source,source_hash:sha({pt:source.pt,alphabet:source.alphabet}),complete_source_hash:sha(source),status:'ACCEPTED'});
  }catch(e){failures.push({type:'source',q,error:e.message});write('failures.json',failures);throw e;}
 }
 for(const q of p.keys){
  try{
   const base=TC.makeKey({id:'TB3',trial:q.seed,m:16,level:3,c:.015673386},q.A);
   const core=Core.key('RA12',base,q.seed);
   const arms=Object.fromEntries(plan.arm_order.map(id=>[id,W.key(id,core,q.A,q.seed)]));
   for(const k of Object.values(arms))if(!W.same(k.deck,core.deck)||k.read.length!==q.A||k.actions.length!==q.A)throw Error('core/key domain');
   keys.push({q,base,core,core_hash:sha(core),common_deck_hash:sha(core.deck),arms,
      hashes:Object.fromEntries(plan.arm_order.map(id=>[id,sha(scientific(arms[id]))])),
      complete_key_hashes:Object.fromEntries(plan.arm_order.map(id=>[id,sha(arms[id])])),status:'ACCEPTED'});
  }catch(e){failures.push({type:'key',q,error:e.message});write('failures.json',failures);throw e;}
 }
}
write('sources.json',sources);write('keys.json',keys);
const cells=[],fd=fs.openSync(folder+'/packets.jsonl','wx');
for(const s of sources)for(const k of keys.filter(k=>k.q.language===s.q.language)){
 if(plan.selected_cells&&!plan.selected_cells[s.q.language].some(c=>c.row===s.q.row&&c.column===k.q.column))continue;
 for(const arm of plan.arm_order){
  const key=k.arms[arm],scientific_source={pt:s.source.pt,alphabet:s.source.alphabet};
  if(key.read.length!==s.source.alphabet.length)throw Error('language-domain mixing');
  const c={language:s.q.language,row:s.q.row,column:k.q.column,arm,source_label:s.q.label,key_label:k.q.label,
    source_seed:s.q.seed,key_seed:k.q.seed,source_hash:sha(scientific_source),
    complete_source_hash:sha(s.source),scientific_key_hash:sha(scientific(key)),complete_key_hash:sha(key),
    core_hash:sha(k.core),common_deck_hash:sha(key.deck),status:'ACCEPTED'};
  if(c.source_hash!==s.source_hash||c.scientific_key_hash!==k.hashes[arm])throw Error('reuse');
  const enc=s.source.pt.map(p=>W.M.codec(key,p)),S=enc.map(x=>x.out);
  if(!S.every((b,i)=>W.same(W.M.codec(key,b,true).out,s.source.pt[i])))throw Error('roundtrip');
  if(S.some(b=>b.some((x,t)=>t&&x===b[t-1])))throw Error('double');
  if(!W.same(S.flatMap((b,i)=>S.slice(i+1).map(t=>R.lcp(b,t))),R.PREFIX))throw Error('opening');
  const H=W.canonical(S);
  fs.writeSync(fd,JSON.stringify({...c,pt:s.source.pt,S,H,key,guards:enc.reduce((n,z)=>n+z.guards,0),
     selected_guards:enc.reduce((n,z)=>n+z.selected_guards,0)})+'\n');cells.push(c);
 }
}
fs.closeSync(fd);write('cells.json',cells);write('failures.json',failures);
write('closure.json',Object.keys(require.cache).filter(p=>p.startsWith(__dirname+'/')).sort());
console.log(JSON.stringify({stage:plan.stage,sources:sources.length,cores:keys.length,arm_keys:2*keys.length,packets:cells.length,failures:failures.length}));
