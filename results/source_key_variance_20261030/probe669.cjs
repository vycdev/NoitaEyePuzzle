'use strict';
// Executed only from the authenticated, ignored, owned factory mirror.
const fs=require('fs'),crypto=require('crypto');
const W=require('./worker621.cjs'),V=__dirname+'/reused611/vendor';
const T=require(V+'/results/marathon31_delayed_commit_20261030/source.cjs');
const TC=require(V+'/results/marathon31_delayed_commit_20261030/tc109.cjs');
const Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs');
const R=require(V+'/scripts/related_text_models_20261025.cjs');
const Books=require(V+'/scripts/repetition_structure_20261029.cjs');
const plan=JSON.parse(fs.readFileSync(__dirname+'/PLAN.json'));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const write=(name,x)=>fs.writeFileSync(__dirname+'/'+name,JSON.stringify(x)+'\n',{flag:'wx'});
const scientific=k=>Object.fromEntries(plan.scientific_fields.map(f=>[f,k[f]]));
const sources=plan.diagnostic_sources.map(q=>{
 const p=T.editedSource({id:'TB3',trial:q.seed,source_trial:q.seed});
 if(p.book.id!==Books.load()[q.book_index].book)throw Error('book quota');
 if(!W.same(p.pt.map(x=>x.length),R.LENGTHS))throw Error('length');
 if(!W.same(p.pt.flatMap((s,i)=>p.pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX))throw Error('opening');
 return {q,source:p,source_hash:sha(p.pt),source_metadata_hash:sha({...p,pt:undefined}),
         alphabet:p.alphabet,A:p.alphabet.length,used:[...new Set(p.pt.flat())].sort((a,b)=>a-b)};
});
const keys=plan.diagnostic_keys.map(q=>{
 const base=TC.makeKey({id:'TB3',trial:q.seed,m:16,level:3,c:.015673386},q.A);
 const core=Core.key('RA12',base,q.seed);
 const arms=Object.fromEntries(plan.arm_order.map(id=>[id,W.key(id,core,q.A,q.seed)]));
 for(const k of Object.values(arms))if(!W.same(k.deck,core.deck)||k.read.length!==q.A||k.actions.length!==q.A)throw Error('core/key domain');
 return {q,base,core,core_hash:sha(core),common_deck_hash:sha(core.deck),arms,
         hashes:Object.fromEntries(plan.arm_order.map(id=>[id,sha(scientific(arms[id]))]))};
});
write('sources.json',sources);write('keys.json',keys);
const cells=[],packets=[];
for(const s of sources)for(const k of keys)for(const id of plan.arm_order){
 const key=k.arms[id],bad=s.source.pt.flatMap((b,i)=>b.flatMap((a,t)=>a<0||a>=key.read.length?[{body:i,position:t,token:a}]:[]));
 const legal=s.A===key.read.length;
 const status=legal?'LEGAL_MATCHED_DOMAIN':bad.length?'TOKEN_OUT_OF_DOMAIN':'OFF_LAW_KEY_DIMENSION';
 const c={row:s.q.row,column:k.q.column,id,source_seed:s.q.seed,key_seed:k.q.seed,
          source_hash:s.source_hash,scientific_key_hash:k.hashes[id],key_metadata_hash:sha(key),
          source_A:s.A,key_A:key.read.length,status,invalid_token_count:bad.length,first_invalid:bad[0]||null};
 if(status==='TOKEN_OUT_OF_DOMAIN'){
  let caught=false;try{W.M.codec(key,s.source.pt[bad[0].body]);}catch(e){if(e.message!=='symbol')throw e;caught=true;}
  if(!caught)throw Error('out-of-domain codec mutant not rejected');c.production_error='symbol';
 }
 if(legal){
  const enc=s.source.pt.map(p=>W.M.codec(key,p)),S=enc.map(x=>x.out);
  if(!S.every((b,i)=>W.same(W.M.codec(key,b,true).out,s.source.pt[i])))throw Error('roundtrip');
  if(S.some(b=>b.some((x,t)=>t&&x===b[t-1])))throw Error('double');
  if(!W.same(S.flatMap((b,i)=>S.slice(i+1).map(t=>R.lcp(b,t))),R.PREFIX))throw Error('opening');
  packets.push({...c,pt:s.source.pt,S,key,guards:enc.reduce((v,x)=>v+x.guards,0),
                selected_guards:enc.reduce((v,x)=>v+x.selected_guards,0)});
 }
 cells.push(c);
}
write('admission.json',cells);write('legal_packets.json',packets);
const counts=Object.fromEntries([...new Set(cells.map(c=>c.status))].map(x=>[x,cells.filter(c=>c.status===x).length]));
write('probe_summary.json',{status:'ILLEGAL_CROSSING',sources:sources.length,cores:keys.length,arm_keys:keys.length*2,
  admission_cells:cells.length,counts,physically_encoded_legal_diagnostic_packets:packets.length,
  main_sources_generated:0,main_keys_generated:0,main_cells:0,statistics_measured:false,
  EN_alphabet:Books.load()[0].alphabet,FI_alphabet:Books.load()[3].alphabet,
  library_modules:Object.keys(require.cache).filter(p=>p.startsWith(__dirname+'/')).sort()});
console.log(JSON.stringify({status:'ILLEGAL_CROSSING',counts,legal_packets:packets.length}));
