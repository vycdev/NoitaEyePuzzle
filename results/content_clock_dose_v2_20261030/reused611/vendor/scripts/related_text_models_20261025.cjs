// Random supplied-key related-document experiment. Never fits an Eye key.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const A=require('./anomaly_scan_20261025.cjs');
const ROOT=path.resolve(__dirname,'..'),OUT=path.resolve(ROOT,process.env.NOITA_RELATED_OUTPUT||'results/related_text_models_20261025'),GEN=path.join(OUT,'generated');
if(!OUT.startsWith(ROOT+path.sep))throw Error('Replay output must stay inside repository');
const START='2026-10-25T14:22:18Z',DEADLINE=Date.parse(START)+12600000,SEED=202610251422;
const NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];
const LENGTHS=[98,102,117,101,136,123,118,119,113];
const PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];
const FAMS=['full_xgak','shared_2','shared_3','shared_5','in_faro','cuts_swaps','recency_broad','recency_far','recency_pools','finite_gap','finite_local'];
const MODES=['char','word_equal','word_variable','indel','swap','semantic','mixed'];
const RATES=[.01,.04,.12];
const ids=n=>Array.from({length:n},(_,i)=>i);
function assert(v,m='assert'){if(!v)throw Error(m);}
function eq(x,y){assert(JSON.stringify(x)===JSON.stringify(y),'not equal');}
function read(p){return JSON.parse(fs.readFileSync(p,'utf8'));}
function get(n){return read(path.join(OUT,n));}
function put(n,x){const p=path.join(OUT,n);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});}
function sha(b){return crypto.createHash('sha256').update(b).digest('hex');}
function guard(stage){assert(Date.now()<DEADLINE,'Hard wall deadline; do not restart');if(stage)fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify({stage,utc:new Date().toISOString(),remaining_s:(DEADLINE-Date.now())/1000})+'\n');}
function shuffle(x,r){x=x.slice();for(let i=x.length-1;i>0;i--){let j=r.below(i+1);[x[i],x[j]]=[x[j],x[i]];}return x;}
function sample(x,n,r){return shuffle(x,r).slice(0,n);}
function lcp(x,y){let t=0;while(t<Math.min(x.length,y.length)&&x[t]===y[t])t++;return t;}
function poisson(mu,r){let p=1,n=0;const stop=Math.exp(-mu);do{n++;p*=Math.max(1e-12,(r.below(1000000000)+.5)/1000000000);}while(p>stop);return n-1;}
function cells(){let out=[];for(let genealogy of ['triples','all']){out.push({genealogy,mode:'none',rate:0});for(let mode of MODES)for(let rate of RATES)out.push({genealogy,mode,rate});}return out.map((x,i)=>({id:i,...x}));}
let CORPORA;
function corpora(){if(CORPORA)return CORPORA;CORPORA={};for(let lang of ['en','fi']){
 const c=read(path.join(ROOT,'results/anomaly_scan_20261025/generated/CORPUS_'+lang+'.json'));
 const words=c.text.match(/\S+/g);c.words=Array.from(new Set(words)).sort();c.bylen={};for(let w of c.words)(c.bylen[w.length]??=[]).push(w);
 const banks=lang==='en'?[['EAST','WEST','NORTH','SOUTH'],['FIRST','SECOND','THIRD','FOURTH'],['ONE','TWO','THREE','FOUR'],['HERE','THERE']]:[['ITÄ','LÄNSI','POHJOINEN','ETELÄ'],['ENSIMMÄINEN','TOINEN','KOLMAS','NELJÄS'],['YKSI','KAKSI','KOLME','NELJÄ'],['TÄÄLLÄ','SIELLÄ']];
 c.semantic=banks.map(b=>b.filter(w=>c.words.includes(w))).filter(b=>b.length>=2);assert(c.semantic.length,'semantic bank');CORPORA[lang]=c;
 }return CORPORA;}
function wordEnd(s,p){let j=s.indexOf(' ',p);return j<0?s.length:j;}
function editTail(tail,c,cell,r,semanticSlot){
 let words=tail.trim().split(' '),events=[],mode=cell.mode,leading=tail.startsWith(' ')?' ':'';
 if(mode==='semantic'){
  let bank=c.semantic[semanticSlot.bank],at=Math.min(semanticSlot.word,words.length-1);
  const before=words[at];words[at]=bank[r.below(bank.length)];events.push({op:'semantic_slot',word:at,before,after:words[at],bank});
 }
 let text=words.join(' '),meanSize=(mode==='char'?1:mode==='indel'?3:5),n=mode==='none'?0:poisson(cell.rate*Math.min(110,text.length)/meanSize,r);
 for(let event=0;event<n;event++){
  let op=mode==='mixed'?MODES[r.below(MODES.length-1)]:mode;
  if(op==='char'){
   let at=r.below(Math.min(130,text.length)),old=text[at],a=c.alphabet[r.below(c.alphabet.length)];while(a===old)a=c.alphabet[r.below(c.alphabet.length)];
   text=text.slice(0,at)+a+text.slice(at+1);events.push({op,at,before:old,after:a});continue;
  }
  if(op==='indel'){
   let at=r.below(Math.min(130,text.length)),n=1+r.below(8),insert=!!r.below(2),fragment;
   if(insert){let w=c.words[r.below(c.words.length)];fragment=(' '+w+' ').slice(0,n);text=text.slice(0,at)+fragment+text.slice(at);}
   else{fragment=text.slice(at,at+n);text=text.slice(0,at)+text.slice(at+n);}
   events.push({op:insert?'insert':'delete',at,size:fragment.length,fragment});continue;
  }
  words=text.split(' ');let upto=Math.min(words.length-1,Math.max(1,words.findIndex((_,i)=>words.slice(0,i).join(' ').length>125))),at=r.below(Math.max(1,upto));
  if(op==='swap'){let next=Math.min(words.length-1,at+1+r.below(3));[words[at],words[next]]=[words[next],words[at]];events.push({op,word:at,other:next});}
  else if(op==='semantic'){let bank=c.semantic[r.below(c.semantic.length)],before=words[at];words[at]=bank[r.below(bank.length)];events.push({op,word:at,before,after:words[at],bank});}
  else{
   let before=words[at],bank=op==='word_equal'?(c.bylen[before.length]||[]):c.words;
   if(bank.length<2)continue;let after=bank[r.below(bank.length)];while(after===before)after=bank[r.below(bank.length)];words[at]=after;events.push({op,word:at,before,after});
  }
  text=words.join(' ');
 }
 return {text:leading+text,events};
}
function source(c,cell,r){
 const natural=A.source(c,r),pos=natural.positions,cp=[24,24,24,5,9,5,20,20,20],groups=[[0,1,2],[3],[4],[5],[6,7,8]],baseFor=ids(9),bases=[];
 for(let group of groups){let b=group[r.below(group.length)];for(let i of group)baseFor[i]=b;bases.push({members:group,source_position:pos[b]});}
 if(cell.genealogy==='all'){let b=r.below(9);baseFor.fill(b);bases.splice(0,bases.length,{members:ids(9),source_position:pos[b]});}
 let slots={};for(let b of new Set(baseFor))slots[b]={bank:r.below(c.semantic.length),word:r.below(18)};
 let plaintext=[],texts=[],edits=[],prefixEnds=[];
 for(let i=0;i<9;i++){
  let p=pos[i],b=pos[baseFor[i]],end=wordEnd(c.text,p+cp[i]),bend=wordEnd(c.text,b+cp[baseFor[i]]),prefix,tail;
  if(cell.mode==='char'&&cell.genealogy==='triples'&&[0,1,2,6,7,8].includes(i)){
   prefix=c.text.slice(p,p+cp[i]+1);tail=c.text.slice(b+cp[i]+1,b+700);
  }else{prefix=c.text.slice(p,end);tail=c.text.slice(bend,b+700);}
  // Every forced fork is before edits; no ciphertext, mask or key enters this function.
  let e=editTail(tail,c,cell,r,slots[baseFor[i]]),text=(prefix+e.text).slice(0,LENGTHS[i]);
  assert(text.length===LENGTHS[i]);texts.push(text);prefixEnds.push(prefix.length+(tail.startsWith(' ')?1:0));edits.push(e.events);plaintext.push([...text].map(x=>c.alphabet.indexOf(x)));
 }
 let cps=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cps.push(lcp(plaintext[i],plaintext[j]));eq(cps,PREFIX);
 assert(plaintext.flat().every(x=>x>=0));return {plaintext,texts,edits,bases,natural_positions:pos,prefixEnds};
}
function key(f,Aa,r,c){
 let k;
 if(f.startsWith('shared_')){
  let C=+f.split('_')[1];k={family:'shared_class',deck:shuffle(ids(83),r),read:sample(ids(83),Aa,r),classes:shuffle(ids(Aa).map(a=>a%C),r),shuffles:[]};
  for(let cl=0;cl<C;cl++){
   let banned=new Set(k.read.filter((_,a)=>k.classes[a]===cl)),img=sample(ids(83).filter(x=>!banned.has(x)),Aa,r),s=new Array(83).fill(-1);
   k.read.forEach((p,a)=>s[p]=img[a]);let rest=shuffle(ids(83).filter(x=>!img.includes(x)),r),j=0;for(let p=0;p<83;p++)if(s[p]<0)s[p]=rest[j++];k.shuffles.push(s);
  }
 }else if(f==='recency_broad'||f==='recency_far'){
  k=A.key('recency',Aa,r);if(f==='recency_far')k.read=shuffle(ids(Aa).map(x=>82-x),r);
 }else if(f==='recency_pools'){
  let perm=shuffle(ids(83),r),sizes=new Array(Aa).fill(2),freq=c.letterCounts||(c.letterCounts=ids(Aa).map(a=>c.text.split(c.alphabet[a]).length-1));
  for(let j=2*Aa;j<83;j++){let q=r.below(freq.reduce((x,y)=>x+y,0));let a=0;while(q>=freq[a])q-=freq[a++];sizes[a]++;}
  let at=0,pools=sizes.map(n=>{let x=perm.slice(at,at+n);at+=n;return x;});
  k={family:'recency_pools',pools,seeds:ids(Aa).map(()=>r.below(4294967296)),depth:1};
 }else if(f==='finite_gap')k=A.key('finite_memory',Aa,r);
 else if(f==='finite_local')k={family:'finite_local',deck:shuffle(ids(83),r),rank:shuffle(ids(Aa),r),width:[1,3,5][r.below(3)],seed:r.below(4294967296)};
 else k=A.key(f,Aa,r);
 k.declared_family=f;return k;
}
function contextHash(mem,seed){let q=seed>>>0;for(let a of mem){q=Math.imul(q^(a+1),16777619)>>>0;q^=q>>>13;}return (q>>>0)%82;}
function encode(k,pt){
 if(k.family==='recency_pools'){
  let last=new Array(k.pools.length).fill(-1),rngs=k.seeds.map(s=>A.rng(s));return pt.map(a=>{let pool=k.pools[a].filter(v=>v!==last[a]),v=pool[rngs[a].below(pool.length)];last[a]=v;return v;});
 }
 if(k.family==='finite_local'){
  let mem=new Array(k.width).fill(-1),prev=82,o=[];for(let a of pt){let q=(k.rank[a]+contextHash(mem,k.seed))%82,v=q+(q>=prev);o.push(k.deck[v]);prev=v;mem.shift();mem.push(a);}return o;
 }
 return A.encode(k,pt);
}
function decode(k,ct){
 if(k.family==='recency_pools'){let owner=new Array(83);k.pools.forEach((p,a)=>p.forEach(v=>owner[v]=a));return ct.map(v=>owner[v]);}
 if(k.family==='finite_local'){
  let mem=new Array(k.width).fill(-1),prev=82,o=[];for(let v of ct){let z=k.deck.indexOf(v);assert(z!==prev);let q=z-(z>prev),rank=(q-contextHash(mem,k.seed)+82)%82,a=k.rank.indexOf(rank);assert(a>=0);o.push(a);prev=z;mem.shift();mem.push(a);}return o;
 }return A.decode(k,ct);
}
function network(S){
 let agg=[0,0,0,0,0,0,0,0],pairs=[],matrix=ids(9).map(()=>new Array(9).fill(0));
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let v=A.isomorphs([S[i].slice(25),S[j].slice(25)]);pairs.push(v[0],v[3],v[4]);matrix[i][j]=matrix[j][i]=v[0];
  agg[0]=Math.max(agg[0],v[0]);agg[1]=Math.max(agg[1],v[1]);for(let t=2;t<7;t++)agg[t]+=v[t];agg[7]=Math.max(agg[7],v[7]);
 }
 let motifs=[];for(let th of [3,5,7]){let edges=0,wedges=0,triangles=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){edges+=matrix[i][j]>=th;for(let k=j+1;k<9;k++){let n=+(matrix[i][j]>=th)+ +(matrix[i][k]>=th)+ +(matrix[j][k]>=th);wedges+=n===2;triangles+=n===3;}}motifs.push(edges,wedges,triangles);}
 return {agg,pairs,motifs,matrix};
}
let SCHEMA;
function schema(){
 if(SCHEMA)return SCHEMA;const old=read(path.join(ROOT,'results/anomaly_scan_20261025/SCHEMA.json')),names=old.names.slice(),groups=old.groups.slice();
 for(let [i,j] of [[0,1],[6,8]])for(let t=(i===0?24:20);t<Math.min(LENGTHS[i],LENGTHS[j]);t++){names.push('mask:'+NAMES[i]+':'+NAMES[j]+':'+t);groups.push(12);}
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let n of ['max_strength','count5','count7']){names.push('network:'+NAMES[i]+':'+NAMES[j]+':'+n);groups.push(13);}
 for(let th of [3,5,7])for(let n of ['edges','open_triangles','closed_triangles']){names.push('network:threshold'+th+':'+n);groups.push(13);}
 SCHEMA={names,groups,group_names:[...old.group_names,'focus pair equality masks','pair isomorph network'],conditioned_prefixes:PREFIX,geometry_not_scored:true};return SCHEMA;
}
function features(S){
 const old=readSchemaOld(),ft=A.features(S,old.names.filter(n=>!n.startsWith('isomorphs:'))),net=network(S),by={};ft.names.forEach((n,i)=>by[n]=ft.values[i]);
 old.names.filter(n=>n.startsWith('isomorphs:')).forEach((n,i)=>by[n]=net.agg[i]);let values=old.names.map(n=>by[n]);
 for(let [i,j] of [[0,1],[6,8]])for(let t=(i===0?24:20);t<Math.min(S[i].length,S[j].length);t++)values.push(+(S[i][t]===S[j][t]));values.push(...net.pairs,...net.motifs);assert(values.length===schema().names.length);return values;
}
let OLD;function readSchemaOld(){return OLD||(OLD=read(path.join(ROOT,'results/anomaly_scan_20261025/SCHEMA.json')));}
function prepare(){
 guard('scope and frozen edit/key/statistic menu');let cp=corpora(),pins={};
 const historical=['scripts/anomaly_scan_20261025.cjs','scripts/anomaly_scan_20261025.py','results/anomaly_scan_20261025/SCHEMA.json','results/anomaly_scan_20261025/SOURCES.json','notes/ANOMALY_SCAN_20261025.md','notes/DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md','notes/LAG4_AND_ISOMORPH_PRECISION_20261024.md'];
 for(let p of historical){let b=fs.readFileSync(path.join(ROOT,p));pins[p]={bytes:b.length,sha256:sha(b)};}
 put('SCOPE.json',{start_utc:START,deadline_utc:new Date(DEADLINE).toISOString(),baseline:'6763160678cf23cf65d6d784f10add63b1c08743',tier:1,authorization:'Owner/orchestrator related-text task, documentation, artifact budget, commit/push; unsandboxed writes only inside repository or named scratchpad.',workers:1,subagents:0,prior_exposure:'All nine messages and known structural facts already exposed. Reused-data predictive comparison; no blindness or held-out message claim.',owned_paths:['scripts/related_text_models_20261025*','results/related_text_models_20261025/','notes/RELATED_TEXT_MODELS_20261025.md','notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'],input_allowlist:[...historical,'data/derived/messages.json','results/anomaly_scan_20261025/generated/CORPUS_en.json','results/anomaly_scan_20261025/generated/CORPUS_fi.json','data/reference_texts/kalevala_english_pg5186.txt','data/raw/gutenberg_45046_finnish.txt','Task-owned files and exact repository scripts/notes/map used for overlap and closeout; generator source only from named week-one recency controls'],forbidden:['Private fixture and historical answer contents','Broad recursive raw/results/scratch/truth content searches','Save contents, game execution, login, contact, external posting','Other-process changes, power/event logs, system/tool/persistent settings','Writes outside repository/named scratchpad; global installs'],historical_pins:pins,unknown_key_fit:false,original_key_gate_credit_or_change:0,temp_and_cache:'results/related_text_models_20261025/generated/{tmp,pip-cache}'});
 put('SCHEMA.json',schema());
 put('PROTOCOL.json',{created_utc:new Date().toISOString(),seed:SEED,families:FAMS,cells:cells(),n_per_cell:384,split:{training:128,calibration:128,audit:128},language:'Alternating English/Finnish; random keys and edit draws per replicate. Source draws coupled across encoder families to reduce comparison noise.',framing:{names:NAMES,lengths:LENGTHS,pair_prefixes:PREFIX,c0:'Opaque metadata excluded; all c1 events ordinary input from shared reset. Exact opening geometry conditioned, not independent evidence.'},source_law:'Existing pinned normalized public English/Finnish corpora and natural opening tree. One randomly selected corpus base per opening triple plus independent singleton bases, or one shared body for all9. Natural source prefixes continue through the fork word; splice the shared base continuation at a word boundary. Char mode instead makes exactly the required fork-letter changes within triples. Other edits start strictly after each fork word. Final lengths are observation censoring, never interpreted as terminal insertions/deletions.',edits:{modes:MODES,rates:RATES,additional_events:'Poisson(rate*min(110,mutable_tail_length)/mean_size), mean_size=1 char,3 indel,5 other; event locations uniform in first130 mutable characters / corresponding words. Independent across variants. Required opening substitutions are additional. Rates are opportunity rates, not posterior inferred edit fractions.',char:'Uniform different alphabet character, including space.',word_equal:'Uniform distinct source word with equal character length; skip unsupported singleton bank.',word_variable:'Uniform distinct source word, all lengths.',indel:'Equal probability insert/delete1..8 characters; inserted fragment from a public source word with spaces.',swap:'Swap a word with one of the next1..3 words.',semantic:'One mandatory uniformly located source-vocabulary direction/ordinal/number/location word slot per variant, plus optional semantic word replacements. Available banks pinned in SOURCES; no Eye-position selection.',mixed:'Equal mixture char/equal-word/variable-word/indel/swap; semantic has separate cell.',genealogies:['Related within opening triples; singleton continuations independent','Related common continuation across all nine, with conditioned natural opening prefixes']},key_laws:{full_xgak:'Prior anomaly scan constrained full random per-letter permutations.',in_faro:'Prior distinct0..80 cut-conjugate in42 actions.',cuts_swaps:'Prior random distinct cuts plus1..3 tail swaps.',shared:'Balanced random2/3/5 letter classes; distinct read slots; full class permutations universally avoiding doubles.',recency_broad:'Distinct positive ranks including82; move selected card to front.',recency_far:'Diagnostic historical far-read ranks82 down to83-A. Known recurrence limitation is preserved.',recency_back:'Deck reflection of broad/front with reflected ranks is an exact alias; verified, no second independent simulation credit.',recency_pools:'Week-one static disjoint pools, >=2 labels per letter plus corpus-frequency weighted extra allocations. Per-letter seeded deterministic random choice excluding its preceding label, reset per message; identical opening histories share choices. This is one explicit deterministic member of the depth-one random replacement class, not every selector.',finite_gap:'Prior cumulative gap law, width1/3/5 and mixed unit/random weights.',finite_local:'New explicit local-history representative: width1/3/5 hash of preceding plaintext; current rank+hash mod82 indexes fixed label order excluding preceding output. Injective, universal no-double, deterministic reset; may synchronize. Declared before new target measurement.'},joint_score:'Training means/SD (floor1e-9); squared z clipped100, average within each of14 groups, then equally across groups. Geometry verified independently and conditioned. Every original248 column retained, plus167 focus mask bits and117 network columns. Split-conformal upper rank with inclusive ties and add-one; per-cell self-audit on independent128 packets. Ranking is descriptive after cell selection. No posterior family probabilities. Best cells are independently resimulated with frozen metric for uncertainty and inference.',multiplicity:'No unadjusted cell p is treated as a discovered cipher. Model incompatibility over finite menu uses maximum cell p (intersection-union). Report all cells; independent best-cell validation is selected-model predictive checking, with explicit reused-target caveat.',inference_plan:'Train key-free ciphertext-feature edit estimator only on simulated known plaintext pairs; split by complete nine-message replicate. Canonical minimum-edit alignments with terminal gaps censored, report substitution/indel/size and uncertainty. Validate on untouched simulations and a source/key mixture stress test before applying to Eyes. Report abstention if high-confidence accuracy is inadequate. No plaintext letters or Eye keys inferred or optimized.',no_target_tailoring:true,original_key_gate_credit_or_change:0,source_sha256:sha(fs.readFileSync(__filename))});
 put('SOURCES.json',{corpora:Object.fromEntries(Object.entries(cp).map(([l,c])=>[l,{...c.metadata,semantic_banks:c.semantic,unique_words:c.words.length}])),source_pins:read(path.join(ROOT,'results/anomaly_scan_20261025/SOURCES.json')),limitations:'Natural root pool reused (17 EN,3 FI); body/text and word-replacement priors are corpus-conditioned, not all language or authored puzzle instructions. Prefix splices are declared template edits, not untouched corpus windows.'});
 console.log(JSON.stringify({stage:'prepare',cells:cells().length,families:FAMS.length,main_sets:cells().length*FAMS.length*384,statistics:schema().names.length}));
}
function controls(){
 guard('public-source edits, encoder roundtrips and all opening geometry before target');let rows=[],enc=0,pairs=0,counts={};
 for(let lang of ['en','fi'])for(let cell of cells()){
  let c=corpora()[lang],r=A.rng(SEED+cell.id*71+(lang==='fi'?1:0)),p=source(c,cell,r);counts[cell.mode]=(counts[cell.mode]||0)+p.edits.flat().length;
  for(let f of FAMS){let k=key(f,c.alphabet.length,A.rng(SEED+cell.id*171+FAMS.indexOf(f)*173+(lang==='fi'?2:0)),c),ct=p.plaintext.map(x=>encode(k,x)),cps=[];
   for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cps.push(lcp(ct[i],ct[j]));eq(cps,PREFIX);
   ct.forEach((s,i)=>{eq(decode(k,s),p.plaintext[i]);assert(s.every((v,t)=>!t||v!==s[t-1]));enc++;});
   if(cell.id===0){for(let a=0;a<c.alphabet.length;a++)for(let b=0;b<c.alphabet.length;b++){let z=encode(k,[a,b]);assert(z[0]!==z[1]);eq(decode(k,z),[a,b]);pairs++;}}
   if(cell.id%11===0)rows.push({lang,cell,family:f,source:p,key:k,ciphertext:ct,features:features(ct)});
  }
 }
 // Exact front/back reflection alias, independently implemented array operations.
 let aliases=0;for(let t=0;t<32;t++){let c=corpora().en,r=A.rng(SEED+t),k=key('recency_broad',27,r,c),pt=ids(150).map(()=>r.below(27)),ct=encode(k,pt),d=k.deck.slice().reverse(),o=[];for(let a of pt){let q=82-k.read[a],v=d.splice(q,1)[0];d.push(v);o.push(v);}eq(ct,o);aliases++;}
 put('generated/CONTROL_ORACLES.json',rows);put('JS_CONTROLS.json',{status:'PASS',encoded_message_roundtrips:enc,two_letter_checks:pairs,geometry_pairs:enc/9*36,front_back_reflection_aliases:aliases,oracle_packets:rows.length,additional_event_counts:counts,created_utc:new Date().toISOString()});console.log(JSON.stringify(get('JS_CONTROLS.json')));
}
function simulate(f,nArg){
 guard('main supplied-key ensemble '+f);assert(FAMS.includes(f));assert(get('PYTHON_CONTROLS.json').status==='PASS');const n=nArg?+nArg:get('PROTOCOL.json').n_per_cell,D=schema().names.length,receipt=[];
 for(let cell of cells()){
  guard('simulate '+f+' cell'+cell.id);const file='MAIN_'+f+'_'+cell.id,bin=path.join(GEN,file+'.f32');assert(!fs.existsSync(bin),'already produced');let b=Buffer.alloc(n*D*4),start=Date.now(),checks=[];
  for(let t=0;t<n;t++){
   if(t%32===0)guard();let lang=t%2?'fi':'en',c=corpora()[lang],p=source(c,cell,A.rng(SEED+2000000+cell.id*300001+t*37)),k=key(f,c.alphabet.length,A.rng(SEED+4000000+FAMS.indexOf(f)*9000001+cell.id*300001+t*41),c),ct=p.plaintext.map(x=>encode(k,x));
   if(t<1){ct.forEach((s,i)=>eq(decode(k,s),p.plaintext[i]));checks.push({lang,cell,family:f,source:p,key:k,ciphertext:ct,features:features(ct)});}
   let v=features(ct);for(let j=0;j<D;j++)b.writeFloatLE(v[j],(t*D+j)*4);
  }
  fs.writeFileSync(bin,b,{flag:'wx'});put('generated/'+file+'_CHECKS.json',checks);receipt.push({cell:cell.id,sets:n,features:D,path:path.relative(ROOT,bin).replaceAll('\\','/'),bytes:b.length,sha256:sha(b),elapsed_s:(Date.now()-start)/1000});
  put('CELL_'+f+'_'+cell.id+'.json',receipt.at(-1));console.log(JSON.stringify({family:f,cell:cell.id,mode:cell.mode,rate:cell.rate,genealogy:cell.genealogy,sets:n,elapsed_s:receipt.at(-1).elapsed_s}));
 }
 put('MAIN_'+f+'.json',{status:'COMPLETE',family:f,cells:receipt.length,sets:receipt.length*n,receipts:receipt,completed_utc:new Date().toISOString()});
}
function target(){
 guard('new target features after controls and frozen main simulation');assert(get('PYTHON_CONTROLS.json').status==='PASS');const raw=fs.readFileSync(path.join(ROOT,'data/derived/messages.json'));eq(sha(raw),'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');
 let d=JSON.parse(raw).messages,S=NAMES.map(n=>d[n].values.slice(1)),cps=[];eq(S.map(s=>s.length),LENGTHS);for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cps.push(lcp(S[i],S[j]));eq(cps,PREFIX);
 put('EYE_FEATURES.json',{input:'data/derived/messages.json',sha256:sha(raw),created_utc:new Date().toISOString(),values:features(S),prefixes:cps,network:network(S)});console.log(JSON.stringify({stage:'target',statistics:schema().names.length}));
}
module.exports={ROOT,OUT,GEN,START,DEADLINE,SEED,FAMS,NAMES,LENGTHS,PREFIX,MODES,RATES,A,ids,assert,eq,read,get,put,sha,guard,shuffle,sample,lcp,cells,corpora,source,key,encode,decode,features,schema,network};
if(require.main===module){let [stage,...args]=process.argv.slice(2);({prepare,controls,simulate,target}[stage]||(()=>{throw Error('stage')}))(...args);}
