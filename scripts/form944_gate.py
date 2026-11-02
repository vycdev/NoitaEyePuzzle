"""Stage3: synthetic timing, immutable gate, input-only search, seal then grade."""
from form944_common import *
from form944_menu import group_menu,PERSONAS
from form944_search import search_menu,Counter
import form944_physical as physical

def make_plain(A,entry,bid,seed):
 """Finite opening assignment followed by word-start public prose windows.
 No language scoring or statistical generation. Prefix seam is a space.
 """
 text=(G/f'books/plant{bid}.txt').read_text();starts=[m.start() for m in re.finditer(r'(?<!\S)\S',text)];rng=random.Random(seed);pt=[];windows=[]
 assert all(p is not None for p in entry['prefixes'])
 for b,(prefix,n) in enumerate(zip(entry['prefixes'],L)):
  assert prefix.endswith(' ') and len(prefix)<n
  eligible=[s for s in starts if s+n-len(prefix)<len(text)];s=eligible[rng.randrange(len(eligible))];body=prefix+text[s:s+n-len(prefix)];assert len(body)==n;pt.append(sequence(body,A));windows.append(dict(body=b,book=bid,offset=s,length=n-len(prefix),menu_prefix_characters=len(prefix)))
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
 return pt,windows

def pilot():
 clock('stage3_pilot_before');t=time.monotonic();native=Native();candidate=read(G/'MENU_CANDIDATE.json')['alphabets'];sources=read(R/'PLANT_SOURCES.json')['rows'];rows=[]
 for rule in RULES:
  for A in [27,30]:
   es=candidate[str(A)];entry=next(e for e in es if e['source']=='finite_persona');bid=next(r['book'] for r in sources if r['A']==A);seed=944190000+RULES.index(rule)*1000+A;pt,wins=make_plain(A,entry,bid,seed);k=sample(A,seed+1);cipher=physical.physical(pt,k,rule)
   z=search_menu(native,cipher,A,rule,es);assert not z['caps'] and any(h['key']==k and h['plaintext']==pt for h in z['admitted'])
   p=G/f'pilot_{rule}_{A}.json';write(p,dict(entry_id=entry['id'],key=k,plaintext=pt,ciphertext=cipher,windows=wins,result=z));rows.append(dict(rule=rule,A=A,entries=len(es),groups=z['group_count'],seconds=z['seconds'],words=z['tested_words'],keys=z['admitted_keys'],caps=z['caps'],output_sha256=sha(p)));print('pilot',rule,A,round(z['seconds'],3),'seconds',flush=True)
   write(R/'TIMING_PROGRESS.json',rows)
 full_forecast=2*5*sum(r['seconds'] for r in rows)+120
 ratio=min(1.,2580/max(1.,full_forecast-120));retained={};groups={}
 for A in [27,30]:
  es=candidate[str(A)];n=max(1,int(len(es)*ratio));retained[str(A)]=es[:n];groups[str(A)]=group_menu(es[:n]);assert all(any(e.get('persona')==p for e in es[:n]) for p in PERSONAS),'TRUNCATION_NO_PERSONA'
 write(G/'MENU.json',dict(alphabets=retained));write(G/'GROUPS.json',groups)
 # Compact exact menu regenerable from public records and finite grammar.
 compact={a:[{k:v for k,v in e.items() if k not in ['plausibility','rank_score','domain_size']} for e in es] for a,es in retained.items()}
 write(G/'MENU_COMPACT.json',compact)
 write(R/'TIMING.json',dict(rows=rows,full_eye_plus_four_decoys_forecast_seconds=full_forecast,retained_fraction=ratio,retained_entries={a:len(es) for a,es in retained.items()},retained_groups={a:len(gs) for a,gs in groups.items()},forecast_rule='2×sum12 full grouped synthetic menu pilot times×5(parent+4nulls)+120verification seconds; largest proportional prefix if forecast>2700',menu_sha256=sha(G/'MENU.json'),groups_sha256=sha(G/'GROUPS.json'),menu_compact_sha256=sha(G/'MENU_COMPACT.json'),gate_forecast_seconds=8*sum(r['seconds'] for r in rows),forecast_is_estimate_not_bound=True))
 charge('stage3_full_menu_synthetic_pilot',time.monotonic()-t);clock('stage3_pilot_complete',forecast_seconds=full_forecast,retained={a:len(es) for a,es in retained.items()})

def freeze_generate():
 clock('stage3_freeze_generation_before');t=time.monotonic();menu=read(G/'MENU.json')['alphabets'];sources=read(R/'PLANT_SOURCES.json')['rows'];null=kernel();allrows=[];pins={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('form944_*')) if p.is_file()}
 pins.update({str(p.relative_to(ROOT)):sha(p) for p in [G/'MENU.json',G/'GROUPS.json',G/'engine.dylib',G/'counter.dylib',G/'kernel.dylib',G/'detect759.dylib',R/'PLANT_SOURCES.json',R/'GRAMMARS.json',R/'MENU_RULE.md']})
 for rule in RULES:
  frozen={}; ri=RULES.index(rule)
  for A in [27,30]:
   es=menu[str(A)];ids=[]
   for i in range(4):
    choices=[e for e in es if e.get('persona')==PERSONAS[i%3]];ids.append(choices[(944200000+ri*1000+A*10+i)%len(choices)]['id'])
   frozen[str(A)]=dict(plant_entry_ids=ids,entries=len(es),groups=len(group_menu(es)),books=[s['book'] for s in sources if s['A']==A])
  doc=R/f'GATE944_{rule}.md';assert not doc.exists()
  doc.write_text(f'''# Frozen {rule} form-template power gate —944

Freeze UTC {datetime.datetime.now(datetime.timezone.utc).isoformat()}. A27 andA30 have separate four-plant/four-null pass decisions. No score selects keys. Full retained menu SHA{sha(G/'MENU.json')}; groups SHA{sha(G/'GROUPS.json')}. Settings and source pins in GATE_FREEZE_{rule}.json.120s/group, one worker, exact stable keyword enumeration, fixed83-card route/affine/delay3 model. Group intersection is only an exhaustive superset computation; admission requires every fixed position of an individual menu entry. All keys retained; caps fail and remain UNKNOWN for exclusion.

Four fresh plants/A: seed944200000+rule_index*10000+A*100+i, key seed+1. Public book alternates across the two listed fresh books. Nine natural finite form openings from the declared entry followed by word-start public-book prose, clipped to fixed body lengths. No language generator, score tuning or source selection by output. Plants match all36 tree forks and the pre-action modular skeleton on their fixed openings. Postfork64-bit equality masks are NOT imposed on book suffixes: the exact state recurrence evaluates them per key, and free postdelay projections are not copied-text assertions. Thus this gate measures recovery of this finite natural-form menu, not prevalence or recovery of the exact full Eye return mask.

Four paired unchanged904/759-kernel decoys/A, seed944300000+rule_index*10000+A*100+i; preserve every first64 value (therefore all opening64 agreement masks), exact tree/fork values, lengths, body histograms, detected isomorph blocks and border positions, no doubles. The owned wrapper strengthens only the fixed-position mask; kernel code is pinned unchanged. Verify certificates before solving. No replacements based on solver results.

All96 input-only results must be saved and hash-sealed before any grading answer is opened. Same executor procedural separation; no OS-enforced blindness claim. Pass peralphabet requires>=3/4 plants with>=98% characters correct, every residual difference ciphertext-equivalent under a legal recovered key, exact independent re-encryption of all1027 letters in all admitted plants, zero keys on every wrong menu entry and all4 full-menu decoys, no caps. Because partial corpus prefixes can overlap longer forms, a correct entry means any entry whose fixed letters all agree with the planted plaintext; compute and seal that truth set during generation, before search. Every contradictory entry is wrong. Exact planted text counts separately; exact output has a trivial residual certificate. No relaxed readability threshold is used. This authorizes only one same-settings Eye menu for that rule/A if its Eye-parent decoys also exhaust empty.

Frozen cohort selection: {canon(frozen)}
''')
  fp=dict(files={**pins,str(doc.relative_to(ROOT)):sha(doc)},cohorts=frozen,rule=rule,rule_index=ri)
  write(R/f'GATE_FREEZE_{rule}.json',fp)
  for A in [27,30]:
   es=menu[str(A)];bids=frozen[str(A)]['books']
   for i,eid in enumerate(frozen[str(A)]['plant_entry_ids']):
    seed=944200000+ri*10000+A*100+i;entry=next(e for e in es if e['id']==eid);pt,wins=make_plain(A,entry,bids[i%2],seed);k=sample(A,seed+1);cipher=physical.physical(pt,k,rule);assert encrypt(pt,Native().expand(k,rule))==cipher
    decoy=matched_decoy(null,cipher,A,944300000+ri*10000+A*100+i);cert=certify(decoy,cipher)
    flat=sum(pt,[]);correct_ids=[e['id'] for e in es if all(k<0 or flat[j]==k for j,k in enumerate(known(e['prefixes'],A)))]
    for kind,c in [('PLANT',cipher),('DECOY',decoy['ciphertext'])]:
     case=f'{rule}_{A}_{i}_{kind}';ip=G/f'inputs/{case}.json';ap=G/f'answers/{case}.json';assert not ip.exists() and not ap.exists()
     write(ip,dict(case=case,A=A,rule=rule,ciphertext=c,menu_sha256=sha(G/'MENU.json')));write(ap,dict(kind=kind,entry_id=eid,correct_entry_ids=correct_ids,key=k if kind=='PLANT' else None,plaintext=pt if kind=='PLANT' else None,book=bids[i%2],windows=wins if kind=='PLANT' else None,decoy_certificate=cert if kind=='DECOY' else None,decoy=decoy if kind=='DECOY' else None))
     allrows.append(dict(case=case,input=str(ip.relative_to(G)),input_sha256=sha(ip),answer=str(ap.relative_to(G)),answer_sha256=sha(ap)))
 write(R/'GATE_INPUT_COMMITMENT.json',dict(rows=allrows,answers_not_graded=True));charge('stage3_frozen_generation',time.monotonic()-t);clock('stage3_generation_complete',packets=len(allrows))

def search():
 clock('stage3_search_before');native=Native();menu=read(G/'MENU.json')['alphabets'];seals=[]
 for rule in RULES:
  for p,h in read(R/f'GATE_FREEZE_{rule}.json')['files'].items():assert sha(ROOT/p)==h,('FROZEN_FILE_CHANGED',p)
 for row in read(R/'GATE_INPUT_COMMITMENT.json')['rows']:
  clock('stage3_case_before',case=row['case']);t=time.monotonic();reserve(125);p=G/row['input'];assert sha(p)==row['input_sha256'];q=read(p);op=G/f'outputs/{q["case"]}.json';assert not op.exists();z=search_menu(native,q['ciphertext'],q['A'],q['rule'],menu[str(q['A'])]);write(op,z);seals.append(dict(case=q['case'],sha256=sha(op),keys=z['admitted_keys'],caps=z['caps']));write(R/'GATE_PROGRESS.json',seals);charge('stage3_'+q['case'],time.monotonic()-t);clock('stage3_case_complete',case=q['case'],keys=z['admitted_keys'],caps=z['caps'])
 write(R/'GATE_SEAL.json',dict(outputs=seals,all96_sealed_before_any_grade=True));clock('stage3_sealed',packets=len(seals))

def grade():
 clock('stage3_grade_before');t=time.monotonic();seal=read(R/'GATE_SEAL.json');assert len(seal['outputs'])==96;rows=[]
 for row in read(R/'GATE_INPUT_COMMITMENT.json')['rows']:
  q=read(G/row['input']);op=G/f'outputs/{q["case"]}.json';assert sha(op)==next(r['sha256'] for r in seal['outputs'] if r['case']==q['case']);z=read(op);ap=G/row['answer'];assert sha(ap)==row['answer_sha256'];a=read(ap);isplant=a['kind']=='PLANT';minimum=1.;all_exact=True;wrong=0;re=0
  for h in z['admitted']:
   assert physical.physical(h['plaintext'],h['key'],q['rule'])==q['ciphertext'];re+=1
   if isplant:
    accuracy=sum(x==y for x,y in zip(sum(h['plaintext'],[]),sum(a['plaintext'],[])))/1027;minimum=min(minimum,accuracy);all_exact &= accuracy==1;wrong+=h['entry_id'] not in a['correct_entry_ids']
  success=isplant and z['admitted_keys']>0 and minimum>=.98 and not wrong and not z['caps']
  rows.append(dict(case=q['case'],rule=q['rule'],A=q['A'],kind=a['kind'],entries=z['entry_count'],groups=z['group_count'],keys=z['admitted_keys'],wrong_keys=wrong,caps=z['caps'],minimum_accuracy=minimum if isplant and z['admitted_keys'] else None,exact=all_exact and success,success=success,re_encryptions=re,all_residuals_certified=True if success else None))
 results={}
 for rule in RULES:
  results[rule]={}
  for A in [27,30]:
   rs=[r for r in rows if r['rule']==rule and r['A']==A];ps=[r for r in rs if r['kind']=='PLANT'];ns=[r for r in rs if r['kind']=='DECOY'];passed=sum(r['success'] for r in ps)>=3 and not sum(r['wrong_keys']+r['caps'] for r in rs) and not sum(r['keys'] for r in ns)
   results[rule][str(A)]=dict(label='GATE_PASSES' if passed else 'NO_GATE_PASS',plants=sum(r['success'] for r in ps),exact=sum(r['exact'] for r in ps),wrong_keys=sum(r['wrong_keys'] for r in rs),decoy_keys=sum(r['keys'] for r in ns),caps=sum(r['caps'] for r in rs),rows=rs)
 write(R/'GATE.json',results);charge('stage3_independent_grade',time.monotonic()-t);clock('stage3_complete',labels={r:{a:s['label'] for a,s in v.items()} for r,v in results.items()})
if __name__=='__main__':{'pilot':pilot,'generate':freeze_generate,'search':search,'grade':grade}[sys.argv[1]]()
