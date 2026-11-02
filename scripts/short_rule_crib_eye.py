"""Stages3–5: commit-checked freeze, one Eye read for decoys, then admitted runs."""
from short_rule_crib_common import *
import short_rule_crib_check as independent
import ast

def source_models():
 """Rebuild917's unchanged T-only scorer without loading old runtime paths."""
 r917=ROOT/'results/small_key_longjob_20261102';out=G/'scorebooks';out.mkdir(exist_ok=True);sets={int(a):v for a,v in read(B/'BOOKS.json')['sets'].items()};books=read(B/'BOOKS.json')['rows'];provenance=[]
 for A in[27,30]:
  train=[]
  for bid in sets[A]['T']:
   row=next(r for r in books if r['book']==bid);src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/small_key_gate_20261102/generated')/f'text{bid}.txt';assert sha(src)==row['normalized_sha256'];txt=src.read_text();(out/f'text{bid}.txt').write_text(txt);train.append(arr(sequence(txt,A)));provenance.append(dict(book=bid,sha256=sha(src)))
  ns={};tree=ast.parse((B/'common902.py').read_text());fun=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='lm');exec(compile(ast.Module(body=[fun],type_ignores=[]),'lm902','exec'),dict(np=np),ns);np.save(out/f'lm{A}.npy',ns['lm'](train,A));write(out/f'lex{A}.json',sorted({w for bid in sets[A]['T']for w in(out/f'text{bid}.txt').read_text().split()}))
 m=types.ModuleType('source917');m.__dict__.update(globals());m.O=out;m.SETS=sets;m.MODELS={};m.D904=D
 tree=ast.parse((r917/'source917.py').read_text());funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in['models','features']];exec(compile(ast.Module(body=funcs,type_ignores=[]),'source917_functions','exec'),m.__dict__);sys.modules['source917']=m;score=load('readability923',r917/'readability917.py')
 frozen=(r917/'READABILITY_V3.md').read_text();rules=json.JSONDecoder().raw_decode(frozen[frozen.index('{',frozen.index('## Frozen calibrated rules')):])[0]['word_order'];write(R/'READABILITY_INPUTS.json',dict(T_books=provenance,source917_sha256=sha(r917/'source917.py'),v3_sha256=sha(r917/'READABILITY_V3.md')));return score,rules

def freeze():
 checkpoint('stage3_before');t=time.monotonic();gates=read(R/'GATE.json');fore=read(R/'FRAMED_FORECASTS.json');remaining=5900-used()-180;eligible=[];deferred=[];costs={}
 for rule in RULES:
  if gates.get(rule,{}).get('label')!='CRIB_GATE_PASSES':continue
  cost=sum(r['eye_plus_four256_decoys_forecast_seconds']for r in fore[rule]);costs[rule]=cost
  if cost<=remaining:eligible.append(rule);remaining-=cost
  else:deferred.append(rule)
 paths=list((ROOT/'scripts').glob('short_rule_crib*'));paths=[p for p in paths if p.is_file()]+[G/'search923.dylib',G/'check923.dylib',G/'source923.dylib',G/'detect759.dylib',G/'counter923.dylib',G/'MENU.json',R/'GATE.json',R/'PINS.json',R/'FRAMED_FORECASTS.json']+[R/f'GATE923_{r}.md'for r in eligible]+[R/f'GATE_FREEZE_{r}.json'for r in eligible]
 paths += [ROOT/'results/small_key_longjob_20261102'/x for x in['READABILITY_V3.md','readability917.py','source917.py']]+[B/'common902.py',B/'BOOKS.json',D/'CALIBRATION.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json']
 write(R/'EYE_FREEZE923.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),eligible_rules=eligible,deferred_rules=deferred,rule_order=RULES,files={str(p.relative_to(ROOT)):sha(p)for p in paths},per_entry_cap_seconds=120,menu_sha256=sha(G/'MENU.json'),entries_per_alphabet=4096,shapes=['OPEN_6','OPEN_SHARED_6'],procedure='After this file is committed, read committed data/derived/messages.json once via git show. Require raw byte SHA equal repeat-map ciphertext_sha256. Use only to build eight904-kernel decoys until their per-rule controls pass. Four/alphabet with seeds923000000+100*A+i. Menu256 subsample seed923400000+100*A+i; exact frozen menu entries, same controls both shapes. Zero keys/caps required per rule, elseFAILED_CONTROL and no Eye fit. Then each eligible rule exactly one complete4096 menu peralphabet; derive OPEN_SHARED by exhaustive OPEN superset. Save all keys/full text, independently reencrypt, all other-body template openings checked,917 v3 A27 applied, Finnish word hits report-only vs decoys. If readable, stop further rules and quote full decryption. Stage5 separately written physical encoder and64 random zero entries/A/rule with independent counter. No cap ever zero; remaining-budget stop reports exact resolved fraction.',eye_file='data/derived/messages.json',eye_order='engine_id; values[1:] in committed data',eye_prior_exposure='All nine public lengths, opening tree, isomorph facts and921 literal menus already known; no held-out-message prediction claimed.',eye_ciphertext_reads_before_freeze=0,decoy_parent='ordered actual Eye ciphertext; unchanged904 kernel preserves each body histogram, exact opening values/forks, marked isomorph blocks, no adjacent doubles',forecast_seconds=costs,budget_remaining_seconds=5900-used(),labels=['RULE_MENU_EMPTY','EYE_CANDIDATE','RULE_GATE_FAILS','FAILED_CONTROL','BUILD_BLOCKED','DEFERRED','INCOMPLETE'],no_weights=True,single_eye_run=True))
 charge('stage3_freeze',time.monotonic()-t);checkpoint('stage3_freeze_written',eligible=eligible,deferred=deferred)

def certify(packet,parent):
 text=packet['ciphertext'];perm=packet['receipt']['permutation'];mask=packet['mask'];fixed=packet['fixed'];assert[len(b)for b in text]==L
 for b in range(9):
  assert collections.Counter(parent[b])==collections.Counter(text[b]);assert all(x!=y for x,y in zip(text[b],text[b][1:]))
  for t in range(L[b]):
   pos=OFF[b]+t
   if fixed[pos]:assert text[b][t]==parent[b][t]
   elif mask[pos]:assert text[b][t]==perm[parent[b][t]]
 for i,j,f in TREE:assert text[i][:f]==text[j][:f]and text[i][f]!=text[j][f]
 for b,n in enumerate([24,24,24,5,9,5,20,20,20]):assert text[b][:n+1]==parent[b][:n+1]
 return dict(lengths=True,per_body_histograms=True,opening_values=True,opening_tree=True,isomorph_block_map=True,no_adjacent_doubles=True,discovered_isomorphs=packet['receipt']['hits'],parent_sha256=digest(parent),ciphertext_sha256=digest(text),mask_positions=sum(mask),fixed_positions=sum(fixed))

def template_check(hit,entry,A,menu):
 pt=hit['plaintext'];refs=[r['template']for r in entry['provenance']if r['kind']=='template'];out=[]
 for tid in refs:
  template=next(t for t in menu['templates']if t['id']==tid);prefixes=template['witnesses'][str(A)]['body_prefixes'];header=template['witnesses'][str(A)]['header24'];spans=[24,24,24,5,9,5,20,20,20]
  # Only frozen fixed header spans are hypotheses; distinguishing blank-field
  # witness letters are examples, not claimed fixed words.
  matches=[pt[b][:n]==sequence(prefixes[b][:n],A)for b,n in enumerate(spans)];out.append(dict(template=tid,all_other_body_openings_match=all(matches[1:]),body_fixed_span_matches=matches))
 return out

def run():
 checkpoint('stage4_before');t=time.monotonic();freeze_path=R/'EYE_FREEZE923.json';frozen_bytes=subprocess.check_output(['git','show','HEAD:results/short_rule_crib_20261102/EYE_FREEZE923.json']);assert frozen_bytes==freeze_path.read_bytes(),'FREEZE_NOT_COMMITTED';freeze=read(freeze_path)
 for p,h in freeze['files'].items():assert sha(ROOT/p)==h,('FREEZE_PIN',p)
 assert not(R/'EYE_ACCESS.json').exists(),'EYE_READ_ONCE_ALREADY_USED'
 # The single authorized original-file read occurs only here, after commit.
 raw=subprocess.check_output(['git','show','HEAD:data/derived/messages.json']);raw_sha=hashlib.sha256(raw).hexdigest();assert raw_sha==read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['ciphertext_sha256'];messages=json.loads(raw)['messages'];del raw;names=sorted(messages,key=lambda n:messages[n]['engine_id']);parent=[messages[n]['values'][1:]for n in names];del messages;assert[len(b)for b in parent]==L and all(0<=c<83 for b in parent for c in b)
 write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_reads=1,committed_freeze_sha256=sha(freeze_path),committed_freeze_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),ciphertext_raw_sha256=raw_sha,initial_use='DECOY_CONSTRUCTION_ONLY',names=names));write(G/'EYE_PARENT.json',dict(ciphertext=parent,names=names,raw_sha256=raw_sha));menu=read(G/'MENU.json');null=kernel(filler());decoys=[]
 for A in[27,30]:
  for i in range(4):
   seed=923000000+100*A+i;packet=null.output759(dict(A=A,key=None,ciphertext=parent),seed);cert=certify(packet,parent);case=f'eye_decoy_{A}_{i}';write(G/(case+'.json'),packet);indices=random.Random(923400000+100*A+i).sample(range(4096),256);decoys.append(dict(A=A,i=i,seed=seed,case=case,menu_indices=indices,certificate=cert,input_sha256=sha(G/(case+'.json'))))
 write(R/'EYE_DECOYS.json',dict(parent_raw_sha256=raw_sha,rows=decoys,all_certified=True));charge('stage4_one_read_and_decoy_construction',time.monotonic()-t);checkpoint('stage4_decoys_built',packets=8)
 native=Native();statuses={};score=None;stop=False
 for rule in RULES:
  if rule not in freeze['eligible_rules']:continue
  if stop:statuses[rule]=dict(label='DEFERRED',reason='Readable candidate stopping rule');continue
  checkpoint('stage4_'+rule+'_decoys_before');t=time.monotonic();summaries=[];passed=True
  for d in decoys:
   q=read(G/(d['case']+'.json'));op=G/f'decoy_outputs/{rule}_{d["case"]}.jsonl';op.parent.mkdir(exist_ok=True);assert not op.exists();counts=collections.Counter()
   with op.open('w')as out:
    for j in d['menu_indices']:
     reserve(120+time.monotonic()-t);e=menu['alphabets'][str(d['A'])][j];z=native.search(q['ciphertext'],d['A'],rule,e['symbols']);z['menu_index']=j;out.write(canon(z)+'\n');counts['entries']+=1;counts['keys']+=z['count'];counts['shared_keys']+=z['shared_count'];counts['caps']+=z['capped'];counts['stage_'+z['rejection_stage']]+=1
     for hit in z['hits']:assert independent.physical(hit['plaintext'],hit['key'],rule)==q['ciphertext']
   summaries.append(dict(case=d['case'],A=d['A'],**dict(counts),output_sha256=sha(op)));passed &=not(counts['keys']or counts['caps'])
  write(R/f'DECOY_CONTROLS_{rule}.json',dict(passed=passed,rows=summaries,shapes=['OPEN_6','OPEN_SHARED_6'],conditional_parent_raw_sha256=raw_sha));charge('stage4_'+rule+'_decoy_controls',time.monotonic()-t);checkpoint('stage4_'+rule+'_decoys_complete',passed=passed)
  if not passed:statuses[rule]=dict(label='FAILED_CONTROL',decoys=summaries);write(R/'EYE_RESULTS.json',statuses);continue
  # Only now may this rule use the in-memory original parent as a fit target.
  checkpoint('stage4_'+rule+'_eye_before');t=time.monotonic();alphas={};candidates=[];incomplete=False
  for A in[27,30]:
   op=G/f'eye_outputs/{rule}_{A}.jsonl';op.parent.mkdir(exist_ok=True);assert not op.exists();counts=collections.Counter();zero_indices=[]
   with op.open('w')as out:
    for e in menu['alphabets'][str(A)]:
     if used()+time.monotonic()-t+125>5850:incomplete=True;break
     z=native.search(parent,A,rule,e['symbols']);z['menu_index']=e['index'];out.write(canon(z)+'\n');out.flush();counts['attempted']+=1;counts['resolved']+=not z['capped'];counts['keys']+=z['count'];counts['shared_keys']+=z['shared_count'];counts['caps']+=z['capped'];counts['stage_'+z['rejection_stage']]+=1
     if not z['count']and not z['capped']:zero_indices.append(e['index'])
     for hit in z['hits']:
      assert independent.physical(hit['plaintext'],hit['key'],rule)==parent
      if score is None:score,rules=source_models()
      features=score.features_v3(hit['plaintext'],A);accepted=score.accepts_v3(features,rules[str(A)],A);candidate=dict(rule=rule,A=A,entry=e,key=hit['key'],plaintext=hit['plaintext'],texts=[''.join(alphabet(A)[c]for c in b)for b in hit['plaintext']],v3_accepts=accepted if A==27 else None,finnish_v3_report_only=accepted if A==30 else None,finnish_word_hit_rate=(1-features['oov_chars']/max(1,features['closed_chars']))if A==30 else None,template_checks=template_check(hit,e,A,menu),reencrypts_exactly=True);candidates.append(candidate)
      # Readability acceptance is a mandatory stop signal, never a solution claim.
      if A==27 and accepted:stop=True
   alphas[str(A)]=dict(**dict(counts),OPEN_6=dict(resolved=counts['resolved'],admitted=counts['keys'],total=4096),OPEN_SHARED_6=dict(resolved=counts['resolved'],admitted=counts['shared_keys'],total=4096),zero_indices=zero_indices,output_sha256=sha(op))
  label='EYE_CANDIDATE'if candidates else'INCOMPLETE'if incomplete or any(a.get('caps',0)or a.get('resolved',0)!=4096 for a in alphas.values())else'RULE_MENU_EMPTY';statuses[rule]=dict(label=label,alphabets=alphas,candidates=candidates,readable_stop=stop,decoys_passed=True);write(R/'EYE_RESULTS.json',statuses);charge('stage4_'+rule+'_eye',time.monotonic()-t);checkpoint('stage4_'+rule+'_eye_complete',label=label,readable_stop=stop)
 checkpoint('stage4_complete',labels={k:v['label']for k,v in statuses.items()})

def check():
 checkpoint('stage5_before');t=time.monotonic();from short_rule_crib_counter import Counter
 counter=Counter();results=read(R/'EYE_RESULTS.json');parent=read(G/'EYE_PARENT.json')['ciphertext'];menu=read(G/'MENU.json');native=Native();rows=[];witnesses=0
 for rule in RULES:
  result=results.get(rule)
  if not result or result['label']in['FAILED_CONTROL','DEFERRED']:continue
  for A in[27,30]:
   output=G/f'eye_outputs/{rule}_{A}.jsonl';assert sha(output)==result['alphabets'][str(A)]['output_sha256'];zs={}
   counts=collections.Counter()
   for line in output.read_text().splitlines():
    z=json.loads(line);j=z['menu_index'];counts['attempted']+=1;counts['resolved']+=not z['capped'];counts['keys']+=z['count'];counts['shared_keys']+=z['shared_count'];counts['caps']+=z['capped'];assert z['count']==len(z['hits']);assert z['capped']or z['tested_words']==z['expected_words'];assert z['expected_words']==sum(routewords(A,r)for r,_,_ in z['labels'])
    if not z['count']and not z['capped']:zs[j]=z
    for hit in z['hits']:assert independent.physical(hit['plaintext'],hit['key'],rule)==parent;witnesses+=1
   for k,v in counts.items():assert v==result['alphabets'][str(A)][k]
   picks=random.Random(923500000+RULES.index(rule)*1000+A).sample(sorted(zs),min(64,len(zs)))
   for j in picks:
    reserve(10+time.monotonic()-t);e=menu['alphabets'][str(A)][j];r=counter.zero(parent,A,rule,e['symbols']);assert r['exhaustive'],'INDEPENDENT_RECOUNT_INCOMPLETE';rows.append(dict(rule=rule,A=A,menu_index=j,**r))
 write(R/'RECHECK.json',dict(passed=True,independent_eye_zero_entries=len(rows),rows=rows,physical_eye_key_reencryptions=witnesses,all_counts_rebuilt=True));charge('stage5_independent_recheck',time.monotonic()-t);checkpoint('stage5_complete',passed=True,independent_zero_entries=len(rows))
if __name__=='__main__':{'freeze':freeze,'run':run,'check':check}[sys.argv[1]]()
