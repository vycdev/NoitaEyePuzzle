// Supplied random keys only. No Eye-key fitting or recovery-gate credit.
'use strict';
const fs=require('fs'),path=require('path'),R=require('./related_text_models_20261025.cjs'),W=require('./related_text_models_words_20261025.cjs'),I=require('./related_text_models_isomorph_20261025.cjs');
const ROOT=R.ROOT,OUT=path.join(ROOT,'results/near_class_hybrid_20261025'),GEN=path.join(OUT,'generated');
const START='2026-10-25T15:53:06Z',DEADLINE=Date.parse(START)+12600000,SEED=202610251553;
const {ids,assert,eq,sha,shuffle,sample}=R,A=R.A,PAIRS=W.PAIRS,CP=W.CP;
const FAMS=['shared_1','shared_2','shared_3','shared_5','full_xgak',...['swap1','swap2','swap3','cycle3','cycle4','cut'].flatMap(kind=>[50,100].map(active=>kind+'_'+active))];
const CELLS=[...R.cells().map(c=>({...c,source:'original',old_id:c.id})),...W.CELLS.map(c=>({...c,id:44+c.id,source:'equal_word_root',old_id:c.id,genealogy:'triples'}))];
function get(n){return R.read(path.join(OUT,n));}
function put(n,x){const p=path.join(OUT,n);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});}
function guard(stage){assert(Date.now()<DEADLINE,'Hard wall deadline; no research restart');if(stage)fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify({stage,utc:new Date().toISOString(),remaining_s:(DEADLINE-Date.now())/1000})+'\n');}
function source(cell,t,batch=0){const c=R.corpora()[t%2?'fi':'en'],rng=A.rng(SEED+100000000+batch*100000000+cell.id*100003+t*107);return {c,p:cell.source==='original'?R.source(c,R.cells()[cell.old_id],rng):W.source(c,W.CELLS[cell.old_id],rng)};}
function key(f,n,r,c){
 if(!f.includes('_50')&&!f.includes('_100'))return R.key(f,n,r,c);
 const [kind,active]=f.split('_'),base=R.key('shared_1',n,r,c),S=base.shuffles[0],actions=[],perturbations=[],enabled=[];
 for(let a=0;a<n;a++){
  const on=r.below(100)<+active;let T,description,attempts=0;
  do{
   assert(++attempts<10000,'Perturbation rejection cap');T=ids(83);description=[];
   if(on&&kind.startsWith('swap')){const sites=sample(ids(83),2*+kind.slice(4),r);for(let z=0;z<sites.length;z+=2){[T[sites[z]],T[sites[z+1]]]=[T[sites[z+1]],T[sites[z]]];description.push(sites.slice(z,z+2));}}
   else if(on&&kind.startsWith('cycle')){const sites=sample(ids(83),+kind.slice(5),r);sites.forEach((p,j)=>T[p]=sites[(j+1)%sites.length]);description=sites;}
   else if(on&&kind==='cut'){const q=1+r.below(82);T=T.map(p=>(p+q)%83);description=q;}
  }while(base.read.some(p=>S[T[p]]===base.read[a]));
  actions.push(T.map(p=>S[p]));perturbations.push(description);enabled.push(on);
 }
 return {family:'near_class',declared_family:f,deck:base.deck,read:base.read,S,actions,perturbations,enabled,composition:'U_a(p)=S(T_a(p)); D_next[p]=D[U_a(p)], emit D[r_a] BEFORE update'};
}
function encode(k,pt){if(k.family!=='near_class')return R.encode(k,pt);let d=k.deck.slice(),out=[];for(let a of pt){out.push(d[k.read[a]]);d=k.actions[a].map(p=>d[p]);}return out;}
function decode(k,ct){if(k.family!=='near_class')return R.decode(k,ct);let d=k.deck.slice(),out=[];for(let v of ct){const a=k.read.findIndex(p=>d[p]===v);assert(a>=0);out.push(a);d=k.actions[a].map(p=>d[p]);}return out;}
function masks(ct){return PAIRS.flatMap(([i,j],pi)=>ids(Math.min(ct[i].length,ct[j].length)-CP[pi]).map(t=>+(ct[i][t+CP[pi]]===ct[j][t+CP[pi]])));}
const BURST_NAMES=['different_run1','different_run2','different_run3','different_run4','different_run5_8','different_run9_16','different_run17plus','equal_run1','equal_run2','equal_run3_4','equal_run5_8','equal_run9plus','different_runs_bounded_by_equal','equal_fraction'];
function burst(bits){let out=new Array(14).fill(0),at=0;for(let pi=0;pi<6;pi++){const n=Math.min(R.LENGTHS[PAIRS[pi][0]],R.LENGTHS[PAIRS[pi][1]])-CP[pi],x=bits.slice(at,at+n);at+=n;let s=0;while(s<n){let e=s+1;while(e<n&&x[e]===x[s])e++;const L=e-s;if(!x[s]){out[L<=4?L-1:L<=8?4:L<=16?5:6]++;out[12]+=s>0&&e<n;}else out[7+(L===1?0:L===2?1:L<=4?2:L<=8?3:4)]++;s=e;}}out[13]=bits.reduce((a,b)=>a+b,0)/bits.length;return out;}
function extras(ct){const h=I.scan(ct),m=masks(ct);return {values:[...R.features(ct),...I.stats(ct,h),...burst(m)],masks:m,hits:h};}
function file(n,b){fs.writeFileSync(path.join(GEN,n),b,{flag:'wx'});return {path:path.relative(ROOT,path.join(GEN,n)).replaceAll('\\','/'),bytes:b.length,sha256:sha(b)};}
function prepare(){
 fs.mkdirSync(path.join(GEN,'tmp'),{recursive:true});fs.mkdirSync(path.join(GEN,'pip-cache'),{recursive:true});guard('scope, exact family and comparison declaration');
 const inputs=['AGENTS.md','notes/RELATED_TEXT_MODELS_20261025.md','notes/ANOMALY_SCAN_20261025.md','scripts/related_text_models_20261025.cjs','scripts/related_text_models_20261025.py','scripts/related_text_models_words_20261025.cjs','scripts/related_text_models_isomorph_20261025.cjs','scripts/related_text_models_hmm_20261025.py','scripts/anomaly_scan_20261025.cjs','scripts/anomaly_scan_20261025.py','scripts/lag4_isomorph_precision.py','results/related_text_models_20261025/SCHEMA.json','results/related_text_models_20261025/PHASE2_VALIDATION.json','results/related_text_models_20261025/SELECTION.json','results/related_text_models_20261025/COMPLETE_MASK_CHECK.json','results/related_text_models_20261025/SUMMARY.json','results/anomaly_scan_20261025/generated/CORPUS_en.json','results/anomaly_scan_20261025/generated/CORPUS_fi.json','data/derived/messages.json'];
 put('SCOPE.json',{start_utc:START,deadline_utc:new Date(DEADLINE).toISOString(),baseline:require('child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),tier:1,workers:1,subagents:0,authorization:'Owner/orchestrator requested near-class hybrid, bounded simulations and key-free checks, notes/ledger/map/artifact budget/commit/push.',input_allowlist:inputs,prior_exposure:'All nine messages and structural facts exposed; reused-data model comparison, no blind prediction.',owned_paths:['scripts/near_class_hybrid_20261025*','results/near_class_hybrid_20261025/','notes/NEAR_CLASS_HYBRID_20261025.md','notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'],historical_pins:Object.fromEntries(inputs.map(p=>{const b=fs.readFileSync(path.join(ROOT,p));return [p,{bytes:b.length,sha256:sha(b)}];})),restrictions:'Only repository writes; TEMP/TMP/pip cache task generated. No private fixture/historical answer/save access, broad results/raw/truth/scratch search, game/login/download/install/contact/external post/process intervention/power/event logs/settings. No Eye-key fit, original-key gate unchanged and zero credit.'});
 put('PROTOCOL.json',{created_utc:new Date().toISOString(),families:FAMS,cells:CELLS,main_sets_per_cell:384,split:{training:128,reference:128,calibration:128},fresh_sets_per_selected_family:4096,fresh_split:{calibration:2048,audit:2048},seed:SEED,seed_rule:'Source SEED+100000000+batch*100000000+cell*100003+t*107; key SEED+200000000+batch*100000000+familyIndex*900001+cell*100003+t*109. batch=0 main,1 fresh. Languages alternate EN/FI; sources coupled across families.',family:'83-card deck D maps slots to labels. Injective distinct letter read slots r. Emit D[r_a] before D<-D o U_a. U_a=S o T_a, explicitly U_a(p)=S(T_a(p)). One common random S; T is identity or a letter-specific perturbation fixed for the entire set of messages. It is NOT a separate random shuffle for every letter/class.',S_prior:'Choose random read slots R. Assign S(R) injectively into complement R; fill remaining permutation uniformly. Thus identity perturbations universally avoid doubles. This is the same common-shuffle construction as shared_1, a specified proper subset of all legal common shuffles.',perturbation_prior:'Active probability .5 or1 independently per letter. k=1/2/3 uniformly sampled disjoint transpositions; single oriented3/4-cycle uniformly sampled ordered distinct sites; or nonzero cut1..82. Redraw only that letter T until U_a(R) excludes r_a. This necessary/sufficient no-double condition is key-level, no ciphertext selection. Identity letters share S exactly. No target output rejection or fitting.',framing:{names:R.NAMES,lengths:R.LENGTHS,prefix:R.PREFIX,c0:'opaque metadata, excluded',reset:'one shared deck before c1; all headers/body ordinary letters; separate reset per message'},source:'Exactly44 existing edited-source cells and12 equal-length corpus-word-root cells; unchanged source functions and existing17EN/3FI natural opening roots. No output/mask selects source edits. Cropped lengths are censoring.',metrics:'Retain frozen532-column14-group clipped-z2 score, train128. Separately18 frozen isomorph zero/nonzero offset statistics and14 declared burst/run features. Six full masks (510bits) get the unchanged prior two-class HMM negative log likelihood, nearest8 training Hamming distance, and a Jeffreys-smoothed order3 Markov log loss per pair/8-position bin. Joint max z over six components, standardized on128 reference sets; calibrated on128 independent main sets, then2048 fresh sets. Independent2048 fresh self-audit. No score weights changed after results.',selection:'Per family select minimum original532-column distance cell, plus globally best joint-rank cell if distinct. Fresh draws preserve main metric/source/key law. Report all menu cells, all components and self-coverage; p-values are conditional predictive ranks, not intent probabilities or universal family exclusions. Compare historical frozen ranks descriptively and all baselines contemporaneously.',sparse_prediction:'A single substitution followed by identical continuation keeps whole-state discrepancy support constant. For k swaps per letter support<=4k, cycles of lengthm support<=2m; identity pairs support0. Equal output returns do not synchronize unequal states. Test exact support invariance and read mismatch incidence on fresh supplied-key one-edit controls; compare output-mask burst distribution with Eyes only conditionally, since real edits are unknown.',multiplicity:'Exploratory target-reused finite menu; no statistical SIGNAL from a selected unadjusted p. Report min-component Bonferroni diagnostics and calibrated joint score. No posterior probabilities, no claim to beat every imaginable prior.',source_sha256:sha(fs.readFileSync(__filename)),unknown_key_fit:false,original_key_gate_credit_or_change:0});
 const sc=R.schema();put('SCHEMA.json',{...sc,names:[...sc.names,...ids(18).map(i=>'offset:'+i),...BURST_NAMES.map(n=>'burst:'+n)],base_columns:532,offset_columns:18,burst_columns:14,groups:[...sc.groups,...new Array(18).fill(14),...new Array(14).fill(15)]});console.log(JSON.stringify({stage:'prepare',families:FAMS.length,cells:CELLS.length,sets:FAMS.length*CELLS.length*384,deadline:new Date(DEADLINE).toISOString()}));
}
function controls(){
 guard('public synthetic encoder and sparse-support preflight');let rows=[],roundtrips=0,twoletter=0;
 for(const [fi,f] of FAMS.entries())for(let lang=0;lang<2;lang++){
  const {c,p}=source(CELLS[2],lang+2*fi,7),k=key(f,c.alphabet.length,A.rng(SEED+fi*113+lang),c),ct=p.plaintext.map(x=>encode(k,x));
  for(let i=0;i<9;i++){eq(decode(k,ct[i]),p.plaintext[i]);assert(ct[i].every((v,t)=>!t||v!==ct[i][t-1]));roundtrips++;}
  eq(ct.flatMap((x,i)=>ct.slice(i+1).map(y=>R.lcp(x,y))),R.PREFIX);
  for(let a=0;a<c.alphabet.length;a++)for(let b=0;b<c.alphabet.length;b++){let out=encode(k,[a,b]);assert(out[0]!==out[1]);eq(decode(k,out),[a,b]);twoletter++;}
  rows.push({family:f,language:lang?'fi':'en',source:p,key:k,ciphertext:ct,...extras(ct)});
 }
 put('generated/CONTROL_ORACLES.json',rows);put('JS_CONTROLS.json',{status:'PASS',packets:rows.length,roundtrips,twoletter,created_utc:new Date().toISOString()});console.log(JSON.stringify(get('JS_CONTROLS.json')));
}
function simulate(f,batch='main',cellArg){
 guard('simulate '+f+' '+batch);assert(get('PYTHON_CONTROLS.json').status==='PASS');const selections=batch==='main'?CELLS:[CELLS[+cellArg]],N=batch==='main'?384:4096,D=564,fi=FAMS.indexOf(f),batchid=batch==='main'?0:1;assert(fi>=0);
 for(let cell of selections){
  const prefix=batch+'_'+f+'_'+cell.id;if(fs.existsSync(path.join(OUT,prefix+'.json')))continue;
  let b=Buffer.alloc(N*D*4),m=Buffer.alloc(N*510),checks=[],start=Date.now(),zeroDoubles=true,all83=0;
  for(let t=0;t<N;t++){
   if(t%32===0)guard();const {c,p}=source(cell,t,batchid),k=key(f,c.alphabet.length,A.rng(SEED+200000000+batchid*100000000+fi*900001+cell.id*100003+t*109),c),ct=p.plaintext.map(x=>encode(k,x)),v=extras(ct);
   zeroDoubles&&=ct.every(s=>s.every((v,t)=>!t||v!==s[t-1]));all83+=new Set(ct.flat()).size===83;
   for(let j=0;j<D;j++)b.writeFloatLE(v.values[j],(t*D+j)*4);for(let j=0;j<510;j++)m[t*510+j]=v.masks[j];
   if(t<1)checks.push({family:f,cell,trial:t,source:p,key:k,ciphertext:ct,...v});
  }
  assert(zeroDoubles);let manifest=[file(prefix+'.f32',b),file(prefix+'_masks.u8',m)];put('generated/'+prefix+'_CHECKS.json',checks);put(prefix+'.json',{status:'COMPLETE',family:f,cell,sets:N,features:D,zeroDoubles,all83,elapsed_s:(Date.now()-start)/1000,manifest,completed_utc:new Date().toISOString()});console.log(JSON.stringify({family:f,cell:cell.id,batch,sets:N,elapsed_s:(Date.now()-start)/1000}));
 }
}
function target(){guard('exposed Eye key-free features after independent controls');assert(get('PYTHON_CONTROLS.json').status==='PASS');let raw=fs.readFileSync(path.join(ROOT,'data/derived/messages.json'));eq(sha(raw),'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');let d=JSON.parse(raw).messages,ct=R.NAMES.map(n=>d[n].values.slice(1));put('EYE_FEATURES.json',{input:'data/derived/messages.json',sha256:sha(raw),...extras(ct)});console.log(JSON.stringify({stage:'target',features:564}));}
function single(){
 guard('fresh controlled single substitutions, state support and burst law');let recs=[],oracles=[];
 for(let [fi,f] of FAMS.entries()){
  const N=2048,L=128;let records=[],bits=Buffer.alloc(N*L),supports=[],stateRejoins=0,boundViolations=0;
  for(let t=0;t<N;t++){
   if(t%128===0)guard();let c=R.corpora()[t%2?'fi':'en'],r=A.rng(SEED+700000000+fi*900001+t*127),k=key(f,c.alphabet.length,r,c),start=r.below(c.text.length-400),pt=[...c.text.slice(start,start+160)].map(x=>c.alphabet.indexOf(x)),at=24,a=pt[at],b=r.below(c.alphabet.length);while(a===b)b=r.below(c.alphabet.length);let other=pt.slice();other[at]=b;
   let x=encode(k,pt),y=encode(k,other),m=ids(L).map(j=>+(x[at+j]===y[at+j]));m.forEach((v,j)=>bits[t*L+j]=v);
   let dl=k.deck.slice(),dr=k.deck.slice(),ss=[];
   function advance(d,a){if(k.family==='near_class')return k.actions[a].map(p=>d[p]);if(k.family==='shared_class')return k.shuffles[k.classes[a]].map(p=>d[p]);return k.actions[a].map(p=>d[p]);}
   for(let z=0;z<pt.length;z++){dl=advance(dl,pt[z]);dr=advance(dr,other[z]);if(z>=at)ss.push(dl.filter((v,j)=>v!==dr[j]).length);}
   assert(ss.every(n=>n===ss[0]));supports.push(ss[0]);stateRejoins+=ss[0]===0;
   let bound=f.startsWith('swap')?4*+f[4]:f.startsWith('cycle')?2*+f[5]:83;boundViolations+=ss[0]>bound;
   let first=m.slice(1).findIndex(v=>!v),different=m.slice(1).filter(v=>!v).length,runs=[],s=0;while(s<L){let e=s+1;while(e<L&&m[e]===m[s])e++;runs.push([m[s],e-s]);s=e;}
   records.push({support:ss[0],different,first_later_difference:first<0?128:first+1,runs});if(t===0)oracles.push({family:f,key:k,plaintext:pt,other,at,ciphertexts:[x,y],support:ss[0],bits:m});
  }
  assert(boundViolations===0);file('single_'+f+'_masks.u8',bits);put('generated/single_'+f+'.json',records);recs.push({family:f,sets:N,horizon:L,mean_support:supports.reduce((a,b)=>a+b,0)/N,stateRejoins,boundViolations,support_min:Math.min(...supports),support_max:Math.max(...supports)});console.log(JSON.stringify(recs.at(-1)));
 }
 put('generated/SINGLE_ORACLES.json',oracles);put('SINGLE_EDIT.json',{status:'COMPLETE',rows:recs,created_utc:new Date().toISOString(),claim:'Support invariant exact under common suffix. Output rejoin is not state synchronization. Observed editing history is unknown.'});
}
module.exports={ROOT,OUT,GEN,START,DEADLINE,SEED,FAMS,CELLS,PAIRS,CP,BURST_NAMES,get,put,guard,key,encode,decode,extras,masks,burst,source};
if(require.main===module){const [stage,...args]=process.argv.slice(2);({prepare,controls,simulate,target,single}[stage]||(()=>{throw Error('stage')}))(...args);}
