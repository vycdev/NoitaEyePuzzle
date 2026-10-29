'use strict';
// Step179: pure public functions only. No historical generated packet/key reads.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..');
process.env.NOITA_DATA_ROOT=ROOT;
const original=fs.readFileSync,reads=new Map();
const bookProtocol='results/fingerprint_catalogue_20261029/PROTOCOL.json';
const extraProtocols=new Set([bookProtocol,'results/selection_matched_families_20261028/PROTOCOL.json']);
const allowedScripts=new Set(["scripts/anomaly_scan_20261025.cjs", "scripts/card_redteam_20261029.cjs", "scripts/family_discrimination_20261027.cjs", "scripts/fingerprint_catalogue_20261029.cjs", "scripts/idea_marathon_5_20261028.cjs", "scripts/isomorph_selection_matched_20261028.cjs", "scripts/map_continuity_20261029.cjs", "scripts/marathon7_encoders_20261029.cjs", "scripts/matched_dose_redteam_20261029.cjs", "scripts/mixing_dial_confirmation_20261029.cjs", "scripts/mixing_dial_flatness_20261029.cjs", "scripts/near_class_hybrid_20261025.cjs", "scripts/near_class_hybrid_network_20261025.cjs", "scripts/post_divergence_returns_20261029.cjs", "scripts/related_text_models_20261025.cjs", "scripts/related_text_models_isomorph_20261025.cjs", "scripts/related_text_models_words_20261025.cjs", "scripts/repeat_map_20261029.cjs", "scripts/repeat_map_redteam_null_20261029.cjs", "scripts/repeat_map_redteam_synthetic_20261029.cjs", "scripts/repetition_structure_20261029.cjs", "scripts/s2_robust_null_20261029.cjs", "scripts/selection_matched_families_null_20261028.cjs", "scripts/selection_matched_families_plants_20261028.cjs"]);
const step123='results/known_text_deck_rung_20261029/';
const allowed123=new Set(['generate.cjs','JOBS.json','protocol.json','protocol.sha256','GENERATED_MANIFEST.json'].map(x=>step123+x));
const books=JSON.parse(original(path.join(ROOT,bookProtocol))).source.books;
const publicBooks=new Map(books.map(b=>[b.path,b]));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
fs.readFileSync=function(p,...args){
 if(typeof p!=='string')throw Error('non-path read');
 const absolute=path.resolve(p),rel=path.relative(ROOT,absolute);
 if(!(allowedScripts.has(rel)||allowed123.has(rel)||extraProtocols.has(rel)||publicBooks.has(rel)))throw Error('step179 read not allowlisted: '+rel);
 const bytes=original.call(this,absolute),digest=sha(bytes);
 if(publicBooks.has(rel)){const b=publicBooks.get(rel);if(digest!==b.sha256||bytes.length!==b.bytes)throw Error('book authentication '+rel);}
 reads.set(rel,{path:rel,bytes:bytes.length,sha256:digest});
 return args[0]?(typeof args[0]==='string'?bytes.toString(args[0]):args[0].encoding?bytes.toString(args[0].encoding):bytes):bytes;
};
const protocolBytes=fs.readFileSync(path.join(ROOT,step123+'protocol.json'));
const protocol=JSON.parse(protocolBytes);
if(sha(protocolBytes)!==fs.readFileSync(path.join(ROOT,step123+'protocol.sha256'),'utf8').split(/\s/)[0])throw Error('protocol authentication');
for(const pin of protocol.code_pins.filter(p=>p.path==='generate.cjs')){
 if(sha(fs.readFileSync(path.join(ROOT,step123+pin.path)))!==pin.sha256)throw Error('generator pin');
}
const jobs=JSON.parse(fs.readFileSync(path.join(ROOT,step123+'JOBS.json')));
if(jobs.length!==16 || jobs.filter(j=>j.stage==='pilot').length!==4 || jobs.filter(j=>j.stage==='main').length!==12)throw Error('sixteen jobs required');
const manifest=JSON.parse(fs.readFileSync(path.join(ROOT,step123+'GENERATED_MANIFEST.json')));
const G=require(path.join(ROOT,step123+'generate.cjs'));
const Q=require(path.join(ROOT,'scripts/s2_robust_null_20261029.cjs'));
const rows=[];
for(const q of jobs){
 const p=Q.source(q.trial,'A'),k=G.makeKey(q,p.alphabet.length);
 const known=p.pt.map(pt=>({pt,ct:G.encode(k,pt)}));
 const packet={id:q.id,N:83,A:p.alphabet.length,m:q.m,cell:q.cell,trial:q.trial,book:p.book,alphabet:p.alphabet,known:q.stage==='pilot'?known.slice(0,3):known};
 const bytes=Buffer.from(JSON.stringify(packet)+'\n'),name='generated/solver_worktree/'+q.id+'.packet.json';
 const historical=manifest.files.find(f=>f.path===name);
 if(!historical||historical.sha256!==sha(bytes)||historical.bytes!==bytes.length)throw Error('INPUT packet mismatch: '+q.id);
 rows.push({job:q,packet,key:{D:k.deck,r:k.read,U:k.actions,S:k.S,pairs:k.pairs||null},authentication:{id:q.id,path:name,bytes:bytes.length,sha256:sha(bytes),match:true}});
}
process.stdout.write(JSON.stringify({rows,reads:[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)),historical_protocol_sha256:sha(protocolBytes)})+'\n');
