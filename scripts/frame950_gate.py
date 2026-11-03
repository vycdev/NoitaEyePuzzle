"""Frozen input-only whole-key gates, durable output seals, then grading."""
from frame950_native import *
from frame950_sources import natural,BIDS
from frame950_parents import standin,structural

def freeze():
 cost=read(R/'COST.json');rows=[]
 for c in cost['selected']:
  v=V[c['variant']];rule=c['rule'];vi=VARIANTS.index(v);ri=RULES.index(rule);base=950100000+vi*50000+ri*5000
  config=dict(c,A=27,books=BIDS,seedbase=base,cases=[dict(kind='PLANT'if j<4 else'NULL',index=j,seed=base+j*100,book=BIDS[j]if j<4 else None)for j in range(8)],supplied_symbols=0,acceptance='V3'if rule=='B2'else'LEGALITY',select='lexicographically first (six word values,multiplier,affine offset,framing advances) among accepted keys; frozen before generation',success='>=3/4 selected texts at >=98% accuracy, all residuals in certified ciphertext-equivalence class, independent exact reencryption. Four nulls must have zero legal keys. Every case must finish; caps INCOMPLETE. Unique plaintext must be exact.',solver_sha256=sha(ROOT/'scripts/frame950_engine.cpp'),adapter_sha256=sha(ROOT/'scripts/frame950_native.py'),independent_sha256=sha(ROOT/'scripts/frame950_independent.cpp'),menu_sha256=sha(R/'MENU_FREEZE.json'),source_sha256=sha(R/'SOURCES.json'),all_outputs_sealed_before_answers=True)
  p=R/f'GATE950_{rule}_{v["id"]}.md';p.write_text(f'# Gate950 {rule} / {v["id"]}\n\nFrozen before case generation. Four fresh public-book word-aligned prose plants; each body is one verbatim window, with no solver-based source selection. Four matched synthetic-parent nulls use the same nine-body shape and framing; copied942/904/759 kernel preserves histogram, opening/fork faces, detected isomorphs and borders, and no doubles. No Eye array enters generation. All six keyword symbols are unknown. Legal keys are enumerated exactly; '+('B2 retains the exact946 v3 thresholds and full-text acceptance.'if rule=='B2'else'Acceptance is reader legality only.')+'\n\nAll eight outputs are sealed before any answer is graded. At least3/4 selected texts must reach98% with exact independent ciphertext-equivalence certificates for every residual. Each key must re-encrypt all characters; nulls must have zero legal keys. Selection is lexicographic, no planted answer preference. Every search has a '+str(c['case_cap_seconds'])+'-second cap inside the120-machine-minute aggregate cap; capped cases are INCOMPLETE.\n\n```json\n'+json.dumps(config,sort_keys=True,indent=2)+'\n```\n')
  write(R/f'GATE_CONFIG950_{rule}_{v["id"]}.json',config);rows.append(dict(rule=rule,variant=v['id'],config_sha256=sha(R/f'GATE_CONFIG950_{rule}_{v["id"]}.json'),protocol_sha256=sha(p)))
 scientific=['common.py','native.py','engine.cpp','independent.cpp','model.py','sources.py','parents.py','null759.cpp','detect759.cpp','v3.py','gate.py']
 files={str((ROOT/f'scripts/frame950_{n}').relative_to(ROOT)):sha(ROOT/f'scripts/frame950_{n}')for n in scientific};files.update({str(p.relative_to(ROOT)):sha(p)for p in (G/'v3').glob('*')if p.is_file()});files.update({str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'results/a27_speed_20261102/CALIBRATION.json',ROOT/'results/a27_speed_20261102/READABILITY_FREEZE.json',ROOT/'results/a27_speed_20261102/READABILITY_V3.md']})
 write(R/'GATE_FREEZE.json',dict(scientific_files=files,cells=rows,gate_script_sha256=sha(Path(__file__)),frozen_before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def run():
 assert all(sha(ROOT/p)==h for p,h in read(R/'GATE_FREEZE.json')['scientific_files'].items()),'FROZEN_SOURCE_CHANGED'
 e=Engine();ind=Independent();seals=[];run_start=time.monotonic()
 for row in read(R/'GATE_FREEZE.json')['cells']:
  v=V[row['variant']];rule=row['rule'];ident=f'{rule}_{v["id"]}';cfg=read(R/f'GATE_CONFIG950_{ident}.json');outputs=[]
  for case in cfg['cases']:
   name=ident+f'_{case["kind"]}{case["index"]}';clock('stage4_'+name);seed=case['seed'];ip=G/f'gate/inputs/{name}.json';ap=G/f'gate/answers/{name}.json';op=G/f'gate/outputs/{name}.json'
   if not ip.exists():
    if case['kind']=='PLANT':
     pt,provenance=natural(case['book'],seed,v);k=key(seed+1);rng=random.Random(seed+2)
     advance=(rng.randrange(2),)*len(v['groups'])if v['offsets']=='common'else tuple(rng.randrange(2)for _ in v['groups'])if v['offsets']=='independent'else(0,)*len(v['groups']);ct=ind.run(pt,k,rule,v,advance)[0];answer=dict(key=k,plaintext=pt,advance=advance,provenance=provenance)
    else:parent=standin(seed,v);ct,cert=structural(parent,seed+1,v);answer=dict(certificate=cert,parent=parent)
    labels,ls=e.labels(ct,rule,v);write(ip,dict(ciphertext=ct,labels=labels,rule=rule,variant=v['id'],label_stats=ls));write(ap,answer)
   inp=read(ip)
   if not op.exists():
    # The planned cap is fixed. Do not start a case lacking aggregate room.
    cap=cfg['case_cap_seconds'];assert used()+time.monotonic()-run_start+cap+120<7200,'AGGREGATE_NUMERICAL_CAP'
    result=e.search(inp['ciphertext'],inp['labels'],rule,v,cap=cap)
    if rule=='B2':
     from frame950_v3 import accepted
     for h in result['hits']:h['accepted_v3']=accepted(h['plaintext'])
    write(op,result)
   sr=dict(cell=ident,case=name,kind=case['kind'],input_sha256=sha(ip),answer_sha256=sha(ap),output_sha256=sha(op),input=str(ip.relative_to(R)),answer=str(ap.relative_to(R)),output=str(op.relative_to(R)));outputs.append(sr)
  write(R/f'GATE_SEAL950_{ident}.json',dict(outputs=outputs,all_eight_outputs_sealed_before_grade=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));seals+=outputs
 write(R/'GATE_SEAL.json',dict(outputs=seals,all_outputs_sealed_before_any_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def grade():
 allrows=[];cells=[];ind=Independent()
 for row in read(R/'GATE_FREEZE.json')['cells']:
  v=V[row['variant']];rule=row['rule'];ident=f'{rule}_{v["id"]}';seal=read(R/f'GATE_SEAL950_{ident}.json');rr=[]
  for sr in seal['outputs']:
   assert sha(R/sr['output'])==sr['output_sha256']and sha(R/sr['answer'])==sr['answer_sha256'];out=read(R/sr['output']);answer=read(R/sr['answer']);inp=read(R/sr['input'])
   for h in out['hits']:assert ind.run(h['plaintext'],h['key'],rule,v,h['advance'])[0]==inp['ciphertext']
   candidates=[h for h in out['hits']if h.get('accepted_v3',True)];candidates.sort(key=lambda h:(h['key'],h['advance']));selected=candidates[0]if candidates else None
   r=dict(case=sr['case'],kind=sr['kind'],capped=bool(out['stats']['capped']),keys=len(out['hits']),accepted_keys=len(candidates),texts=len({digest(h['plaintext'])for h in out['hits']}),seconds=out['seconds'],output_sha256=sr['output_sha256'])
   if sr['kind']=='PLANT':
    right=sum(a==b for a,b in zip(sum(selected['plaintext'],[]),sum(answer['plaintext'],[])))if selected else 0;total=sum(map(len,answer['plaintext']));r.update(correct=right,total=total,accuracy=right/total,planted_key_retained=any(h['key']==answer['key']and h['advance']==answer['advance']for h in out['hits']),residual_ciphertext_equivalence=bool(selected),exact=right==total,passed=bool(selected)and right/total>=.98)
   else:r['passed']=not out['hits']and not r['capped']
   rr.append(r);allrows.append(dict(cell=ident,**r))
  plants=[r for r in rr if r['kind']=='PLANT'];nulls=[r for r in rr if r['kind']=='NULL'];passes=sum(r['passed']for r in plants)
  label='INCOMPLETE'if any(r['capped']for r in rr)else'NULL_ACCEPTS'if any(r['keys']for r in nulls)else'GATE_PASSES'if passes>=3 else'GATE_FAILS'
  cells.append(dict(rule=rule,variant=v['id'],cell=ident,label=label,plants_passed=passes,plants_exact=sum(r['exact']for r in plants),plants_correct=[r['correct']for r in plants],null_keys=[r['keys']for r in nulls],seconds=sum(r['seconds']for r in rr),rows=rr))
 write(R/'GATE_RESULTS.json',dict(cells=cells,rows=allrows,all_sealed_before_grade=True,no_eye_access=True))
if __name__=='__main__':stage('stage4_'+sys.argv[1],{'freeze':freeze,'run':run,'grade':grade}[sys.argv[1]])
