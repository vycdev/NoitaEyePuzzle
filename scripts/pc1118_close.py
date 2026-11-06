"""Independent literal replay, seeded recount and guarded PASSCORE closeout."""
from pc1118_builder import *
from pc1118_controls import literal,literal_inverse
import pc1118_readability as cards

def guards():
 p=read(R/'PILOT1118.json');assert p['status']=='PASSCORE_WALL'
 clock('stage4_before',prerequisite=p['status']);write(R/'STAGE4_GUARD1118.json',dict(status='NOT_RUN',reason='Stage3 did not end POWERED_AND_PRICED; actual packet access forbidden by task',Eye_reads=0,census_calls=0,unresolved_members=341,OPEN=0,DEAD=0,Eye_parent_nulls=0,FREEZE1118_issued=False));checkpoint('stage4 access guard remains closed')
 clock('stage5_before',prerequisite='no Eye census or consistent subset');write(R/'STAGE5_GUARD1118.json',dict(status='NOT_RUN',reason='No authorized Eye census or Eye-consistent subset; fresh gate and actual decode prerequisites absent',fresh_gate_plants=0,fresh_gate_nulls=0,gate_credit=0,Eye_decodes=0,readable_Eye_text=None));checkpoint('stage5 owner gate and decode remain closed')

def scalar_core(pt,h,rule):
 size=max(rule['min_length'],h['n']-2*rule['max_trim'])
 if size>h['n']:return False
 for left in range(rule['max_trim']+1):
  right=h['n']-size-left
  if not 0<=right<=rule['max_trim']:continue
  errors=0
  for t in range(size):errors+=pt[h['i']][h['s']+left+t]!=pt[h['j']][h['u']+left+t]
  if errors<=rule['breaks']:return True
 return False

def replay():
 clock('stage6_before');assert read(R/'CONTROLS1118.json')['status']=='PASS';cards.prepare();rule=read(R/'CORERULE1118.json')['rule'];members={m['name']:m for m in read(R/'MEMBERS1118.json')};phase_recounts=[];literal_characters=0;source_replays=[];null_replays=[];output_witnesses=0;readable=[]
 for c in read(R/'CONTROLS1118.json')['full']:
  x=read(ROOT/c['artifact']['path']);assert literal(x['member'],x['plaintext'],x['naming'])==x['ciphertext']and literal_inverse(x['member'],x['ciphertext'],x['naming'])==x['plaintext'];literal_characters+=sum(L)
 for phase in ['calibration','pilot']:
  cases=read(R/f'BUILDER1118_{phase}.json')['cases']
  for c in cases:
   x=read(ROOT/c['answer']['path']);assert literal(x['member'],x['plaintext'],x['naming'])==x['ciphertext']and literal_inverse(x['member'],x['ciphertext'],x['naming'])==x['plaintext'];literal_characters+=sum(L);again=plant(x['member'],x['seed'],x['book']);assert again==x
   source_replays.append(dict(phase=phase,case=c['case'],seed=x['seed'],exact_replay=True,qualified=x['qualification']['qualified']))
   if 'null'in c:
    child,cert=strict_null(x['ciphertext'],c['null_seed']);old=read(ROOT/c['null']['path'])['ciphertext'];assert child==old and json.loads(json.dumps(cert))==read(ROOT/c['null_certificate']['path']);original=x['ciphertext'];checks=dict(lengths=list(map(len,child))==L,histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(original,child)),first49_mask=[a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK,opening_tree=all(lcp(child[i],child[j])==k for i,j,k in TREE),no_doubles=not any(a==b for row in child for a,b in zip(row,row[1:])),locked_cells=all(child[b][t]==original[b][t]for b,ts in enumerate(cert['fixed_positions'])for t in ts),changed_pattern=pattern(sum(child,[]))!=pattern(sum(original,[])),changed_cells=sum(a!=b for a,b in zip(sum(original,[]),sum(child,[])))>=30)
    assert sum(a!=b for a,b in zip(sum(original,[]),sum(child,[])))==cert['changes']and all(checks.values());null_replays.append(dict(phase=phase,case=c['case'],seed=c['null_seed'],exact_replay=True,changes=cert['changes'],checks=checks))
  rows=read(R/('CALIBRATION1118.json'if phase=='calibration'else'PILOT_OUTPUT_SEAL1118.json'))['rows'];recounts=[]
  for row in rows:
   assert sha(ROOT/row['output']['path'])==row['output']['sha256'];out=read(ROOT/row['output']['path']);assert out['key_count']==row['key_count']==len(out['witnesses'])and out['count_exact']==row['count_exact'];ct=read(ROOT/row['input']['path'])['ciphertext'];hits=independent_detect(ct)
   for w in out['witnesses']:
    assert literal(members[row['member']],w['text'],w['naming'])==ct and literal_inverse(members[row['member']],ct,w['naming'])==w['text'];assert sum(scalar_core(w['text'],h,rule)for h in hits)>=max(1,math.ceil(rule['floor_fraction']*len(hits)));literal_characters+=sum(L);output_witnesses+=1
    if cards.features(w['text'])['accepted_v3']:readable.append(dict(phase=phase,case=row['case'],kind=row['kind'],output=row['output'],text=[''.join(ABC[a]for a in body)for body in w['text']]))
   recounts.append(out['key_count'])
  assert len(rows)==(252 if phase=='calibration'else 168)
  phase_recounts.append(dict(phase=phase,calls=len(rows),key_count=sum(recounts),complete=sum(r['count_exact']for r in rows),statuses=dict(collections.Counter(r['status']for r in rows))))
  # Supplied-key witnesses are diagnostics only, never ciphertext-only recovery.
  for c in cases:
   p=G/f"outputs/{phase}_supplied{c['case']}.json"
   if not p.exists():continue
   x=read(ROOT/c['answer']['path']);o=read(p)
   for w in o['witnesses']:
    assert literal(x['member'],w['text'],w['naming'])==x['ciphertext']and literal_inverse(x['member'],x['ciphertext'],w['naming'])==w['text'];literal_characters+=sum(L)
 timing=read(R/'TIMING1118.json');calcases=read(R/'BUILDER1118_calibration.json')['cases']
 for row in timing['rows']:
  assert sha(ROOT/row['output']['path'])==row['output']['sha256'];out=read(ROOT/row['output']['path']);c=calcases[row['case']];ct=read(ROOT/c['input'if row['kind']=='plant'else'null']['path'])['ciphertext'];hits=independent_detect(ct);assert len(out['witnesses'])==row['key_count']
  for w in out['witnesses']:
   assert literal(members[row['member']],w['text'],w['naming'])==ct and literal_inverse(members[row['member']],ct,w['naming'])==w['text'];assert sum(scalar_core(w['text'],h,rule)for h in hits)>=max(1,math.ceil(rule['floor_fraction']*len(hits)));literal_characters+=sum(L);output_witnesses+=1
   if cards.features(w['text'])['accepted_v3']:readable.append(dict(phase='training_timing',case=row['case'],kind=row['kind'],output=row['output'],text=[''.join(ABC[a]for a in body)for body in w['text']]))
 if readable:write(R/'READABLE_SYNTHETIC1118.json',dict(status='SYNTHETIC_ONLY_NOT_EYE',outputs=readable))
 write(R/'VALIDATION1118.json',dict(status='PASS',literal_characters=literal_characters,unknown_search_witnesses=output_witnesses,readable_unknown_outputs=len(readable),timing_probe_recounts=len(timing['rows']),source_seed_replays=source_replays,null_seed_replays=null_replays,recounts=phase_recounts,reported_keys_all_literal_reencrypted=True,independent_core_predicate=True,Eye_reads=0))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and p.name!='close.log':manifest.append(pin(p))
 write(R/'GENERATED_MANIFEST1118.json',dict(root=str(G.relative_to(ROOT)),excluded_live_logs=['generated/pc1118/close.log'],files=manifest,bytes=sum(x['bytes']for x in manifest),regeneration=[PY+' scripts/pc1118_stage0.py',PY+' scripts/pc1118_builder.py',PY+' scripts/pc1118_experiment.py calibrate',PY+' scripts/pc1118_readability.py',PY+' scripts/pc1118_controls.py',PY+' scripts/pc1118_experiment.py calibration',PY+' scripts/pc1118_timing.py',PY+' scripts/pc1118_experiment.py seal',PY+' scripts/pc1118_experiment.py run',PY+' scripts/pc1118_close.py'],launch_environment=dict(PYTHONDONTWRITEBYTECODE='1'),qualification='Network catalogue versions and reserved cohort IDs are pinned in receipts; exact regeneration uses those saved IDs. All bulk, caches and temporary files repository-local. No Eye input in generated tree.',dependencies=dict(python=sys.version,max_workers=2,CP_SAT_workers_per_process=1),seeds=read(R/'RESERVATIONS1118.json')['seeds']))
 clock('stage6_validation_complete',literal_characters=literal_characters,plant_replays=len(source_replays),null_replays=len(null_replays));return phase_recounts

def report():
 from pc1118_report import render
 render();clock('stage6_report_complete');checkpoint('stage6 independent replay manifest and PASSCORE wall closeout')

if __name__=='__main__':guards();replay();report()
